"""Compare the pilot extractors (two Haiku runs h1 h2, two Sonnet runs s1 s2).

Step 1   python -I scripts/13_pilot_compare.py groups
         Writes extraction/pilot/disagreements.csv: every field on which the four
         runs do not all give the same value, with the distinct values labelled
         A, B, C ... The labels hide which extractor gave which value, so the
         adjudicator judges values, not models. The mapping is kept in
         extraction/pilot/_groups.json.

Step 2   The adjudicator fills extraction/pilot/adjudication.csv:
         task,unit,unit_id,key,correct   (correct = letters of every acceptable
         group, e.g. "A" or "AB"; "-" if none is right), plus a `reference`
         value and a `comment`.

Step 3   python -I scripts/13_pilot_compare.py score
         Accuracy per extractor and model (unanimous fields count as correct for
         all four), agreement within and between models, quote-check failures.
         Writes extraction/pilot/pilot_scores.json.
"""
import csv, glob, json, os, sys
from collections import Counter, defaultdict
from itertools import combinations

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PIL = os.path.join(ROOT, "extraction", "pilot")
EXT = ["h1", "h2", "s1", "s2"]


def norm(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, list):
        return "; ".join(sorted(str(x).strip().lower() for x in v))
    s = str(v).strip().lower().rstrip(".")
    return " ".join(s.split())


def load():
    data = defaultdict(dict)   # (task, unit, unit_id, key) -> {ext: field}
    for jf in sorted(glob.glob(os.path.join(PIL, "raw", "*__*.json"))):
        name = os.path.basename(jf)[:-5]
        task, ext = name.split("__")
        try:
            j = json.load(open(jf, encoding="utf-8"))
        except Exception:
            continue
        tdef = json.load(open(os.path.join(ROOT, "extraction", "tasks", task + ".json"), encoding="utf-8"))
        ids = {"paper": [p["id"] for p in tdef["paper_units"]], "repo": [tdef["repo_unit"]["id"]] if tdef["repo_unit"] else []}
        for u in j.get("units", []):
            unit = u.get("unit")
            uid = u.get("id")
            if uid not in ids.get(unit, []) and len(ids.get(unit, [])) == 1:
                uid = ids[unit][0]
            for k, f in (u.get("fields") or {}).items():
                if isinstance(f, dict) and "value" in f:
                    data[(task, unit, uid, k)][ext] = f
    return data


def groups():
    data = load()
    out, mapping = [], {}
    for key in sorted(data):
        fields = data[key]
        vals = {e: norm(fields[e]["value"]) for e in EXT if e in fields}
        distinct = sorted(set(vals.values()), key=lambda v: (-list(vals.values()).count(v), v))
        if len(distinct) == 1 and len(vals) == len(EXT):
            continue
        letters = {v: chr(65 + i) for i, v in enumerate(distinct)}
        mapping["|".join(key)] = {e: letters[v] for e, v in vals.items()}
        row = {"task": key[0], "unit": key[1], "unit_id": key[2], "key": key[3], "n_answers": len(vals)}
        for v in distinct:
            L = letters[v]
            ex = next(e for e in EXT if vals.get(e) == v)
            f = fields[ex]
            row[f"{L}_value"] = v
            row[f"{L}_n"] = list(vals.values()).count(v)
            row[f"{L}_quote"] = (f.get("quote") or "")[:220]
            row[f"{L}_loc"] = f.get("location") or ""
            row[f"{L}_note"] = (f.get("note") or "")[:220]
        out.append(row)
    cols = ["task", "unit", "unit_id", "key", "n_answers"] + [f"{L}_{x}" for L in "ABCD" for x in ("value", "n", "quote", "loc", "note")]
    with open(os.path.join(PIL, "disagreements.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in out:
            w.writerow({c: r.get(c, "") for c in cols})
    json.dump(mapping, open(os.path.join(PIL, "_groups.json"), "w", encoding="utf-8"), indent=0)
    print(len(data), "fields;", len(out), "not unanimous;", Counter(r["unit"] for r in out))


def score():
    data = load()
    mapping = json.load(open(os.path.join(PIL, "_groups.json"), encoding="utf-8"))
    adj = {}
    with open(os.path.join(PIL, "adjudication.csv"), encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            adj["|".join([r["task"], r["unit"], r["unit_id"], r["key"]])] = r["correct"].strip().upper()
    checks = defaultdict(Counter)
    with open(os.path.join(PIL, "raw", "_check.csv"), encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            checks[r["extractor"]][r["status"]] += 1
            checks[r["extractor"]]["__" + r["unit"] + "_" + r["status"]] += 1
    res = {e: {"paper": [0, 0], "repo": [0, 0]} for e in EXT}
    unadjudicated = 0
    for key, fields in data.items():
        k = "|".join(key)
        for e in EXT:
            if e not in fields:
                res[e][key[1]][1] += 1      # a missing answer is a wrong answer
                continue
            if k not in mapping:
                ok = True                   # unanimous
            elif k in adj:
                ok = mapping[k].get(e, "?") in adj[k]
            else:
                unadjudicated += 1
                continue
            res[e][key[1]][0] += ok
            res[e][key[1]][1] += 1
    def pct(a):
        return round(100 * a[0] / a[1], 1) if a[1] else None
    out = {"per_extractor": {}, "per_model": {}, "agreement": {}, "checks": {}, "unadjudicated_answers": unadjudicated}
    for e in EXT:
        tot = [res[e]["paper"][0] + res[e]["repo"][0], res[e]["paper"][1] + res[e]["repo"][1]]
        out["per_extractor"][e] = {"paper": pct(res[e]["paper"]), "repo": pct(res[e]["repo"]), "all": pct(tot), "n": tot[1]}
        n = sum(v for k2, v in checks[e].items() if not k2.startswith("__"))
        out["checks"][e] = {k2: round(100 * v / n, 1) for k2, v in checks[e].items() if not k2.startswith("__")}
    for m, pair in (("haiku", ("h1", "h2")), ("sonnet", ("s1", "s2"))):
        agg = {u: [sum(res[e][u][0] for e in pair), sum(res[e][u][1] for e in pair)] for u in ("paper", "repo")}
        out["per_model"][m] = {"paper": pct(agg["paper"]), "repo": pct(agg["repo"]),
                               "all": pct([agg["paper"][0] + agg["repo"][0], agg["paper"][1] + agg["repo"][1]])}
    for a, b in combinations(EXT, 2):
        same = n = 0
        for key, fields in data.items():
            if a in fields and b in fields:
                n += 1
                same += norm(fields[a]["value"]) == norm(fields[b]["value"])
        out["agreement"][f"{a}-{b}"] = round(100 * same / n, 1) if n else None
    # what dual extraction would deliver: the pair agrees and is right / agrees and is wrong / disagrees
    for m, (a, b) in (("haiku", ("h1", "h2")), ("sonnet", ("s1", "s2")), ("mixed_h1_s1", ("h1", "s1"))):
        c = Counter()
        for key, fields in data.items():
            k = "|".join(key)
            if a not in fields or b not in fields:
                c["disagree_or_missing"] += 1
                continue
            if norm(fields[a]["value"]) != norm(fields[b]["value"]):
                c["disagree_or_missing"] += 1
            elif k not in mapping or (k in adj and mapping[k][a] in adj[k]):
                c["agree_correct"] += 1
            elif k in adj:
                c["agree_wrong"] += 1
        n = sum(c.values())
        out.setdefault("dual", {})[m] = {k2: round(100 * v / n, 1) for k2, v in c.items()}
    json.dump(out, open(os.path.join(PIL, "pilot_scores.json"), "w", encoding="utf-8"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    {"groups": groups, "score": score}[sys.argv[1]]()
