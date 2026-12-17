"""Pairwise similarity of normalised R code between code units (items 49, 50).

Normalisation: comments removed, string literals -> S, numbers -> N, whitespace
collapsed; the code is then cut into overlapping 6-token shingles.
  jaccard      |A and B| / |A or B|
  containment  |A and B| / min(|A|, |B|)   (finds a small script copied into a larger code base)

Template references for item 49: the DARTH tutorial repositories that are
themselves included (records 218, 221, 306, 387) and the vignettes of heemod
and hesim. The script reports how much of each unit is contained in each
reference; a person confirms the label.

Writes extraction/scripted/code_similarity_pairs.csv   (all pairs with containment >= 0.05)
       extraction/scripted/code_similarity_matrix.csv  (jaccard, units x units)
       extraction/scripted/template_origin.csv

Run:   python -I scripts/23_code_similarity.py
"""
import csv, glob, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "extraction", "scripted")
K = 6
TOKEN = re.compile(r"[A-Za-z_.][A-Za-z0-9_.]*|\d+\.?\d*(?:[eE][-+]?\d+)?|<<-|<-|->|%[^%\s]*%|\|>|[=!<>]=|&&|\|\||::|[^\sA-Za-z0-9_]")


def strip(line):
    out, q, i = [], None, 0
    while i < len(line):
        ch = line[i]
        if q:
            if ch == "\\":
                i += 2
                continue
            if ch == q:
                q = None
                out.append(" S ")
        elif ch in "\"'":
            q = ch
        elif ch == "#":
            break
        else:
            out.append(ch)
        i += 1
    return "".join(out)


def shingles(paths, chunked=False):
    toks = []
    for p in paths:
        try:
            if os.path.getsize(p) > 2_000_000:
                continue
            text = open(p, encoding="utf-8", errors="replace").read()
        except Exception:
            continue
        if chunked:  # Rmd/qmd: only the R chunks
            lines, inside = [], False
            for ln in text.splitlines():
                s = ln.strip()
                if re.match(r"^```+\s*\{\s*r\b", s, re.I):
                    inside = True
                    continue
                if inside and s.startswith("```"):
                    inside = False
                    continue
                if inside:
                    lines.append(ln)
        else:
            lines = text.splitlines()
        for ln in lines:
            for t in TOKEN.findall(strip(ln)):
                toks.append("N" if t[0].isdigit() else t)
        toks.append("\n")
    toks = [t for t in toks if t != "\n"]
    return {hash(tuple(toks[i:i + K])) for i in range(len(toks) - K + 1)}


def main():
    units = json.load(open(os.path.join(OUT, "repo_metrics.json"), encoding="utf-8"))
    sets = {}
    for u in units:
        s = shingles(u.get("r_code_files", []))
        if len(s) >= 50:
            sets[u["covidence_id"]] = s
    ids = sorted(sets, key=int)
    pairs = []
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            inter = len(sets[a] & sets[b])
            if not inter:
                continue
            jac = inter / len(sets[a] | sets[b])
            con = inter / min(len(sets[a]), len(sets[b]))
            if con >= 0.05:
                pairs.append({"a": a, "b": b, "jaccard": round(jac, 4), "containment": round(con, 4),
                              "shingles_a": len(sets[a]), "shingles_b": len(sets[b]), "shared": inter})
    pairs.sort(key=lambda r: -r["containment"])
    with open(os.path.join(OUT, "code_similarity_pairs.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(pairs[0].keys()))
        w.writeheader()
        w.writerows(pairs)
    with open(os.path.join(OUT, "code_similarity_matrix.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow([""] + ids)
        for a in ids:
            w.writerow([a] + [round(len(sets[a] & sets[b]) / len(sets[a] | sets[b]), 4) if a != b else 1 for b in ids])

    # ---- template references
    def study(pattern):
        return glob.glob(os.path.join(ROOT, "studies", pattern), recursive=True)
    refs = {
        "darth": set().union(*[sets.get(c, set()) for c in ("218", "221", "306", "387")]),
        "heemod_vignette": shingles(study("2385_*/repo/pierucci__heemod/vignettes/*.Rmd"), chunked=True),
        "hesim_vignette": shingles(study("2383_*/repo/hesim-dev__hesim/vignettes/*.Rmd"), chunked=True),
    }
    by = {u["covidence_id"]: u for u in units}
    rows = []
    for c in ids:
        u = by[c]
        r = {"covidence_id": c, "shingles": len(sets[c])}
        for name, ref in refs.items():
            mine = sets[c]
            r[name + "_containment"] = round(len(mine & ref) / len(mine), 3) if ref and not (name == "darth" and c in ("218", "221", "306", "387")) else ""
        loc = max(1, u["size"]["code_lines"])
        r["darth_markers_per_100_lines"] = round(100 * u.get("darth_markers", 0) / loc, 2)
        r["heemod_calls"] = u.get("heemod_markers", 0)
        r["hesim_calls"] = u.get("hesim_markers", 0)
        cand = []
        if c in ("218", "221", "306", "387"):
            cand.append("darth (is a DARTH tutorial)")
        elif (r["darth_containment"] or 0) >= 0.10 or r["darth_markers_per_100_lines"] >= 2:
            cand.append("darth")
        if (r["heemod_vignette_containment"] or 0) >= 0.10:
            cand.append("heemod_vignette")
        if (r["hesim_vignette_containment"] or 0) >= 0.10:
            cand.append("hesim_vignette")
        r["template_origin_script"] = "; ".join(cand) or "none"
        rows.append(r)
    with open(os.path.join(OUT, "template_origin.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(len(ids), "units;", len(pairs), "pairs with containment >= 0.05")
    for p in pairs[:14]:
        print("  ", p)
    from collections import Counter
    print(Counter(r["template_origin_script"] for r in rows))


if __name__ == "__main__":
    sys.exit(main())
