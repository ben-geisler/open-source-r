"""Read the human check back in: the shared workbook and the website exports.

    extraction/review/decisions.csv   one row per decision
    (printed)                         progress, and values decided differently by two sources

Inputs are a copy of verification.xlsx downloaded from SharePoint and the
folder of CSV files exported from the site's Review page. Nothing in
extraction/values.csv is changed: corrections are applied by the review lead.

Run:   uv run --no-project --with openpyxl python -I scripts/18_import_review.py <verification.xlsx> [<website_exports folder>]
"""
import csv, glob, json, os, sys
from collections import Counter, defaultdict
from openpyxl import load_workbook

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIELDS = ["record", "unit", "unit_id", "key", "extracted_value", "decision", "corrected_value", "comment", "reviewer", "decided_at", "source"]


def flat(v):
    try:
        v = json.loads(v)
    except Exception:
        pass
    if isinstance(v, list):
        return "; ".join(map(str, v))
    return "yes" if v is True else "no" if v is False else str(v)


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    values = list(csv.DictReader(open(os.path.join(ROOT, "extraction", "values.csv"), encoding="utf-8", newline="")))
    known = {(v["covidence_id"], v["unit"], v["unit_id"], v["key"]): flat(v["value"]) for v in values}
    out, problems = [], []

    ws = load_workbook(sys.argv[1], read_only=True, data_only=True)["Values"]
    it = ws.iter_rows(values_only=True)
    head = list(next(it))
    col = {h: head.index(h) for h in ("Record", "Extracted value", "YOUR DECISION", "Corrected value", "Your comment", "Checked by", "Paper or code", "key", "unit_id")}
    for row in it:
        get = lambda h: "" if row[col[h]] is None else str(row[col[h]]).strip()
        if not get("YOUR DECISION"):
            if get("Corrected value") or get("Your comment"):
                problems.append(f"workbook: record {get('Record')} {get('key')}: text entered but no decision")
            continue
        out.append({"record": get("Record"), "unit": "paper" if get("Paper or code") == "Paper" else "repo", "unit_id": get("unit_id"), "key": get("key"),
                    "extracted_value": get("Extracted value"), "decision": get("YOUR DECISION").lower(), "corrected_value": get("Corrected value"),
                    "comment": get("Your comment"), "reviewer": get("Checked by"), "decided_at": "", "source": "excel"})

    if len(sys.argv) > 2:
        for path in sorted(glob.glob(os.path.join(sys.argv[2], "*.csv"))):
            latest = {}
            for r in csv.DictReader(open(path, encoding="utf-8-sig", newline="")):
                latest[(r["record"], r["unit"], r["unit_id"], r["key"])] = r
            for r in latest.values():
                out.append({**{k: r.get(k, "") for k in FIELDS}, "source": "website:" + os.path.basename(path)})

    # the same value exported twice by the same person: keep the latest; decided by two people or routes: report
    best = {}
    for d in out:
        k = (d["record"], d["unit"], d["unit_id"], d["key"], d["reviewer"].lower(), d["source"].split(":")[0])
        if k not in best or d["decided_at"] >= best[k]["decided_at"]:
            best[k] = d
    out = sorted(best.values(), key=lambda d: (int(d["record"]), d["unit"], d["unit_id"], d["key"]))
    by_value = defaultdict(list)
    for d in out:
        k = (d["record"], d["unit"], d["unit_id"], d["key"])
        by_value[k].append(d)
        if k not in known:
            problems.append(f"{d['source']}: record {d['record']} {d['unit_id']} {d['key']} is not in values.csv")
        elif d["extracted_value"] != known[k] and d["source"] == "excel":
            problems.append(f"workbook: record {d['record']} {d['key']}: the extracted value shown differs from values.csv (workbook is out of date?)")
        if d["decision"] not in ("right", "wrong", "unsure"):
            problems.append(f"{d['source']}: record {d['record']} {d['key']}: decision '{d['decision']}'")
        if d["decision"] == "wrong" and not d["corrected_value"]:
            problems.append(f"{d['source']}: record {d['record']} {d['key']}: marked wrong without a corrected value")
        if not d["reviewer"]:
            problems.append(f"{d['source']}: record {d['record']} {d['key']}: no initials")
    twice = {k: ds for k, ds in by_value.items() if len(ds) > 1}
    differ = {k: ds for k, ds in twice.items() if len({(d["decision"], d["corrected_value"]) for d in ds}) > 1}

    dest = os.path.join(ROOT, "extraction", "review", "decisions.csv")
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(out)
    print(f"{len(out)} decisions on {len(by_value)} of {len(known)} values ({100 * len(by_value) / len(known):.1f}%)")
    print("by decision:", dict(Counter(d["decision"] for d in out)), "| by route:", dict(Counter(d["source"].split(":")[0] for d in out)))
    print(f"records with every value decided: {sum(1 for rec in {k[0] for k in known} if all(k in by_value for k in known if k[0] == rec))} of {len({k[0] for k in known})}")
    print(f"values decided more than once: {len(twice)}, of which decided differently: {len(differ)}")
    for k, ds in list(differ.items())[:20]:
        print("  differs:", *k, "->", "; ".join(f"{d['reviewer']} ({d['source'].split(':')[0]}): {d['decision']} {d['corrected_value']}".strip() for d in ds))
    print(f"problems: {len(problems)}")
    for p in problems[:30]:
        print("  " + p)
    print("written", os.path.relpath(dest, ROOT))


if __name__ == "__main__":
    sys.exit(main())
