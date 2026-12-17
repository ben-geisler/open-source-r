"""Merge the two extractions and the adjudication into one table of values.

status of a value
  agreed        both extractors gave the same value; evidence from the one whose quote passed the check
  adjudicated   the extractors disagreed and an adjudicator decided (decision A, B, both or neither)
  unresolved    the adjudicator could not decide, or no adjudication exists yet; a person must look
  single        only one extractor answered and no adjudication exists

Reads   extraction/compare_summary.csv, extraction/raw/*.json, extraction/adjudication/<task>__adj.json,
        data/cache/adjudication_keys/<task>.json
Writes  extraction/values.csv          long table, one row per record x unit x field
        extraction/values_papers.csv   wide, one row per paper
        extraction/values_code.csv     wide, one row per code unit

Run:    uv run --no-project --with pyyaml python -I scripts/15_merge_values.py
"""
import csv, glob, importlib.util, json, os, re, sys
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
EXT = os.path.join(ROOT, "extraction")

spec = importlib.util.spec_from_file_location("chk", os.path.join(ROOT, "scripts", "12_check_extraction.py"))
chk = importlib.util.module_from_spec(spec)
spec.loader.exec_module(chk)


def load(path):
    try:
        return json.load(open(path, encoding="utf-8"))
    except Exception:
        return None


def fields_of(j, tdef):
    ids = {"paper": [p["id"] for p in tdef["paper_units"]], "repo": [tdef["repo_unit"]["id"]] if tdef["repo_unit"] else []}
    out = {}
    for u in (j or {}).get("units", []):
        unit, uid = u.get("unit"), u.get("id")
        if uid not in ids.get(unit, []) and len(ids.get(unit, [])) == 1:
            uid = ids[unit][0]
        out[(unit, uid)] = u.get("fields") or {}
    return out


def quote_ok(src, tdef, unit, uid, quote):
    """True if the quote occurs in the unit's sources (same normalisation as the checker)."""
    q = chk.squash(quote or "")
    if not q:
        return True
    if unit == "paper":
        pu = next(p for p in tdef["paper_units"] if p["id"] == uid)
        return any(q in t for t in src.paper(pu).values())
    return any(q in t for t in src.repo_all(tdef["repo_unit"]).values())


def main():
    summary = list(csv.DictReader(open(os.path.join(EXT, "compare_summary.csv"), encoding="utf-8", newline="")))
    src = chk.Sources()
    cache, out = {}, []
    bad_adj_quotes = 0
    for r in summary:
        task = r["task"]
        if task not in cache:
            tdef = load(os.path.join(EXT, "tasks", task + ".json"))
            adj = load(os.path.join(EXT, "adjudication", task + "__adj.json")) or {}
            cache[task] = {
                "tdef": tdef,
                "h": fields_of(load(os.path.join(EXT, "raw", f"{task}__h.json")), tdef),
                "s": fields_of(load(os.path.join(EXT, "raw", f"{task}__s.json")), tdef),
                "adj": {(d.get("unit"), d.get("unit_id"), d.get("key")): d for d in adj.get("decisions", [])},
                "adj_units": {(d.get("unit"), d.get("key")): d for d in adj.get("decisions", [])},
            }
        c = cache[task]
        unit, uid, key = r["unit"], r["unit_id"], r["key"]
        fh, fs = c["h"].get((unit, uid), {}).get(key), c["s"].get((unit, uid), {}).get(key)
        row = {"covidence_id": r["covidence_id"], "task": task, "unit": unit, "unit_id": uid, "key": key,
               "h_value": r["h_value"], "s_value": r["s_value"], "decided_by": ""}
        ok = ("ok", "note_only", "wrong_location")
        if r["status"] == "agreed":
            best = fs if (r["s_check"] in ok and isinstance(fs, dict)) else fh
            row.update(value=best["value"], quote=best.get("quote", ""), location=best.get("location", ""),
                       note=best.get("note", ""), status="agreed", decided_by="h+s")
        else:
            d = c["adj"].get((unit, uid, key))
            if d is None and sum(1 for p in c["tdef"]["paper_units"]) <= 1:
                d = c["adj_units"].get((unit, key))      # adjudicator used a slightly different unit id
            if d and d.get("decision") in ("A", "B", "both", "neither") and "value" in d:
                q_ok = quote_ok(src, c["tdef"], unit, uid, d.get("quote", ""))
                bad_adj_quotes += not q_ok
                row.update(value=d["value"], quote=d.get("quote", "") if q_ok else "", location=d.get("location", ""),
                           note=(d.get("reason", "") + ("" if q_ok else " [adjudicator's quote was not found in the source and was dropped]")).strip(),
                           status="adjudicated", decided_by="adjudicator:" + d["decision"])
            elif d:
                row.update(value=d.get("value", fs["value"] if isinstance(fs, dict) and "value" in fs else ""), quote="", location="",
                           note="Adjudicator could not decide: " + (d.get("reason", "") or ""), status="unresolved", decided_by="adjudicator:unresolved")
            else:
                best = fs if isinstance(fs, dict) and "value" in fs else fh
                if not isinstance(best, dict) or "value" not in best:
                    continue
                only_one = not (isinstance(fs, dict) and "value" in fs and isinstance(fh, dict) and "value" in fh)
                row.update(value=best["value"], quote=best.get("quote", ""), location=best.get("location", ""),
                           note=best.get("note", ""), status="single" if only_one else "unresolved", decided_by="none")
        # the codebook writes "none" when nothing is declared; extractors sometimes wrote not_reported for the same thing
        if key in ("declared_origin", "calibration") and str(row.get("value")).strip().lower() == "not_reported":
            row["value"] = "none"
        out.append(row)

    cols = ["covidence_id", "task", "unit", "unit_id", "key", "value", "quote", "location", "note", "status", "decided_by", "h_value", "s_value"]
    with open(os.path.join(EXT, "values.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in out:   # author e-mail addresses quoted from papers are masked in the committed table
            rec = {k: EMAIL.sub("[e-mail address]", str(r.get(k, ""))) for k in cols}
            rec["value"] = EMAIL.sub("[e-mail address]", json.dumps(r["value"], ensure_ascii=False))
            w.writerow(rec)

    def flat(v):
        return "; ".join(map(str, v)) if isinstance(v, list) else ("yes" if v is True else "no" if v is False else v)
    for unit, name in (("paper", "values_papers.csv"), ("repo", "values_code.csv")):
        rows, keys = {}, []
        for r in out:
            if r["unit"] != unit:
                continue
            k = (r["covidence_id"], r["unit_id"])
            rows.setdefault(k, {"covidence_id": r["covidence_id"], "unit_id": r["unit_id"]})[r["key"]] = flat(r["value"])
            rows[k][r["key"] + "__status"] = r["status"]
            if r["key"] not in keys:
                keys.append(r["key"])
        with open(os.path.join(EXT, name), "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["covidence_id", "unit_id"] + [x for k in keys for x in (k, k + "__status")])
            w.writeheader()
            for k in sorted(rows, key=lambda k: (int(k[0]), k[1])):
                w.writerow(rows[k])
    c = Counter(r["status"] for r in out)
    n = len(out)
    print(f"{n} values: " + ", ".join(f"{k} {v} ({100 * v / n:.1f}%)" for k, v in c.most_common()))
    print("adjudicator quotes not found in source (dropped):", bad_adj_quotes)


if __name__ == "__main__":
    sys.exit(main())
