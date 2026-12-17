"""Compare the two independent extractors and prepare adjudication.

For every field the Haiku (h) and Sonnet (s) extractor answered:
  agreed        same value after normalisation (text fields: same after removing
                punctuation and case, or one contained in the other)
  disputed      different values, or the same value but neither passed the quote check
A disputed field goes to an adjudicator, who sees the two answers as A and B
(which extractor is A is derived from a hash, so the label carries no information).

Usage:  uv run --no-project --with pyyaml python -I scripts/14_compare_extractors.py
Reads   extraction/raw/<task>__h.json, <task>__s.json, extraction/raw/_check.csv (run 12 first)
Writes  extraction/adjudication/<task>.json    disputed fields per task
        extraction/compare_summary.csv          one row per field with its status
"""
import csv, glob, hashlib, json, os, re, sys, unicodedata
from collections import Counter
import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "extraction", "raw")
ADJ = os.path.join(ROOT, "extraction", "adjudication")
KEYS = os.path.join(ROOT, "data", "cache", "adjudication_keys")


def norm(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, list):
        return "; ".join(sorted(str(x).strip().lower() for x in v))
    return " ".join(str(v).strip().lower().rstrip(".").split())


def squash(s):
    return re.sub(r"[^a-z0-9]+", "", unicodedata.normalize("NFKD", str(s)).lower())


def same(spec, a, b):
    na, nb = norm(a), norm(b)
    if na == nb:
        return True
    if spec["type"] == "text":
        sa, sb = squash(na), squash(nb)
        if sa == sb:
            return True
        if min(len(sa), len(sb)) >= 6 and (sa in sb or sb in sa) and min(len(sa), len(sb)) / max(len(sa), len(sb)) >= 0.5:
            return True
    if spec["type"] == "integer":
        return squash(na) == squash(nb)
    return False


def load(task, ext):
    p = os.path.join(RAW, f"{task}__{ext}.json")
    if not os.path.exists(p):
        return None
    try:
        return json.load(open(p, encoding="utf-8"))
    except Exception:
        return None


def fields_of(j, tdef):
    """{(unit, unit_id): {key: field}} with unit ids repaired when unambiguous."""
    ids = {"paper": [p["id"] for p in tdef["paper_units"]], "repo": [tdef["repo_unit"]["id"]] if tdef["repo_unit"] else []}
    out = {}
    for u in (j or {}).get("units", []):
        unit, uid = u.get("unit"), u.get("id")
        if uid not in ids.get(unit, []) and len(ids.get(unit, [])) == 1:
            uid = ids[unit][0]
        out[(unit, uid)] = u.get("fields") or {}
    return out


def main():
    cb = yaml.safe_load(open(os.path.join(ROOT, "extraction", "codebook.yaml"), encoding="utf-8"))
    spec = {f["key"]: f for f in cb["fields"]}
    check = {}
    cp = os.path.join(RAW, "_check.csv")
    if os.path.exists(cp):
        for r in csv.DictReader(open(cp, encoding="utf-8", newline="")):
            check[(r["task"], r["extractor"], r["unit"], r["unit_id"], r["key"])] = r["status"]
    os.makedirs(ADJ, exist_ok=True)
    for old in glob.glob(os.path.join(ADJ, "*.json")):
        if not old.endswith("__adj.json"):
            os.remove(old)
    summary, n_tasks = [], 0
    for tf in sorted(glob.glob(os.path.join(ROOT, "extraction", "tasks", "*.json"))):
        tdef = json.load(open(tf, encoding="utf-8"))
        task = tdef["task"]
        h, s = load(task, "h"), load(task, "s")
        fh, fs = fields_of(h, tdef), fields_of(s, tdef)
        want = [("paper", p["id"], tdef["paper_fields"]) for p in tdef["paper_units"]]
        if tdef["repo_unit"]:
            want.append(("repo", tdef["repo_unit"]["id"], tdef["repo_fields"]))
        disputed = []
        for unit, uid, keys in want:
            for k in keys:
                a, b = fh.get((unit, uid), {}).get(k), fs.get((unit, uid), {}).get(k)
                ca = check.get((task, "h", unit, uid, k), "missing_key")
                cs = check.get((task, "s", unit, uid, k), "missing_key")
                ok_a, ok_b = ca in ("ok", "note_only", "wrong_location"), cs in ("ok", "note_only", "wrong_location")
                has_a, has_b = isinstance(a, dict) and "value" in a, isinstance(b, dict) and "value" in b
                if has_a and has_b and same(spec[k], a["value"], b["value"]) and (ok_a or ok_b):
                    status = "agreed"
                elif not has_a and not has_b:
                    status = "missing"
                else:
                    status = "disputed"
                summary.append({"task": task, "covidence_id": tdef["covidence_id"], "unit": unit, "unit_id": uid, "key": k,
                                "status": status, "h_value": norm(a["value"]) if has_a else "", "s_value": norm(b["value"]) if has_b else "",
                                "h_check": ca, "s_check": cs})
                if status != "agreed":
                    flip = int(hashlib.sha1(f"{task}|{unit}|{uid}|{k}".encode()).hexdigest(), 16) % 2
                    pair = [("h", a, ca), ("s", b, cs)]
                    if flip:
                        pair.reverse()
                    disputed.append({"unit": unit, "unit_id": uid, "key": k,
                                     **{L: ({"value": x["value"], "quote": x.get("quote", ""), "location": x.get("location", ""),
                                             "note": x.get("note", ""), "quote_check": c} if isinstance(x, dict) and "value" in x else None)
                                        for L, (_, x, c) in zip("AB", pair)},
                                     "_A_is": pair[0][0]})
        if disputed:
            n_tasks += 1
            pub = [{k: v for k, v in d.items() if k != "_A_is"} for d in disputed]
            json.dump({"task": task, "task_file": f"extraction/tasks/{task}.json", "disputed": pub},
                      open(os.path.join(ADJ, task + ".json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
            os.makedirs(KEYS, exist_ok=True)   # kept away from the adjudicators
            json.dump({f"{d['unit']}|{d['unit_id']}|{d['key']}": d["_A_is"] for d in disputed},
                      open(os.path.join(KEYS, task + ".json"), "w", encoding="utf-8"))
    with open(os.path.join(ROOT, "extraction", "compare_summary.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(summary[0].keys()))
        w.writeheader()
        w.writerows(summary)
    c = Counter(r["status"] for r in summary)
    n = len(summary)
    print(f"{n} fields: " + ", ".join(f"{k} {v} ({100 * v / n:.1f}%)" for k, v in c.most_common()) + f"; {n_tasks} tasks need adjudication")
    top = Counter(r["key"] for r in summary if r["status"] == "disputed").most_common(12)
    print("most disputed keys:", top)


if __name__ == "__main__":
    sys.exit(main())
