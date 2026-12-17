"""Check extractor output against the codebook and the sources.

For every field of every unit in an extractor file:
  missing_key      requested key absent
  bad_value        value is not an allowed level / wrong type
  quote_missing    a positive value without a quote
  quote_not_found  the quote does not occur in the source (paper text or code)
  wrong_location   quote found, but not in the file named in `location`
  ok

Quotes are compared after removing everything except letters and digits, so
line breaks, hyphenation and spacing do not matter; words and order do.

Usage:  uv run --no-project --with pyyaml python -I scripts/12_check_extraction.py <dir with *.json> [more dirs]
Writes  <dir>/_check.csv  (one row per field) and prints a summary per extractor.
"""
import csv, glob, json, os, re, sys, unicodedata
from collections import Counter, defaultdict
import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ALWAYS = {"not_reported", "not_applicable", "unclear"}
ABSENT = {"not_reported", "not_applicable", "none", "no", "false", "unclear", ""}
HOLISTIC = {"structure", "paradigm", "input_data", "style_framework", "template_origin", "parameters",
            "readme_purpose", "readme_install", "readme_run", "readme_inputs", "readme_outputs", "readme_citation"}
TEXT_EXT = (".r", ".rmd", ".qmd", ".md", ".txt", ".csv", ".yml", ".yaml", ".json", ".cpp", ".h", ".hpp", ".c",
            ".py", ".jl", ".stan", ".bug", ".jags", ".rnw", ".tex", ".html", ".toml", ".lock", ".cff", ".rd", ".sh", "")


def squash(s):
    s = unicodedata.normalize("NFKD", s or "").lower()
    return re.sub(r"[^a-z0-9]+", "", s)


def read_text(p, limit=3_000_000):
    try:
        if os.path.getsize(p) > limit:
            return ""
        with open(p, encoding="utf-8", errors="replace") as f:
            return f.read()
    except Exception:
        return ""


class Sources:
    def __init__(self):
        self.cache = {}

    def paper(self, pu):
        key = ("p", pu["text"])
        if key not in self.cache:
            texts = {pu["text"]: squash(read_text(os.path.join(ROOT, pu["text"])))}
            raw = pu["text"][:-4] + ".raw.txt"      # same paper in reading order, for quotes that span lines of a two-column page
            if os.path.exists(os.path.join(ROOT, raw)):
                texts[raw] = squash(read_text(os.path.join(ROOT, raw)))
            for s in pu.get("supplement_texts", []):
                texts[s] = squash(read_text(os.path.join(ROOT, s)))
            self.cache[key] = texts
        return self.cache[key]

    def repo_file(self, ru, relpath):
        p = os.path.join(ROOT, ru["primary"], relpath)
        key = ("f", p)
        if key not in self.cache:
            self.cache[key] = squash(read_text(p)) if os.path.isfile(p) else None
        return self.cache[key]

    def repo_all(self, ru):
        key = ("r", ru["primary"])
        if key not in self.cache:
            texts, total = {}, 0
            for d in ru.get("document_texts", []):
                texts[d] = squash(read_text(os.path.join(ROOT, d)))
            base = os.path.join(ROOT, ru["primary"])
            for dirpath, dirnames, files in os.walk(base):
                dirnames[:] = [d for d in dirnames if d not in (".git", "renv", "node_modules", "packrat")]
                for fn in files:
                    if os.path.splitext(fn)[1].lower() in TEXT_EXT:
                        p = os.path.join(dirpath, fn)
                        if os.path.getsize(p) <= 1_500_000 and total < 150_000_000:
                            t = read_text(p)
                            total += len(t)
                            texts[os.path.relpath(p, base).replace("\\", "/")] = squash(t)
            self.cache[key] = texts
        return self.cache[key]


def norm_value(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, list):
        return sorted(str(x).strip().lower() for x in v)
    return str(v).strip().lower()


def check_value(spec, v):
    t = spec["type"]
    levels = [str(l).lower() for l in spec.get("levels", [])]
    nv = norm_value(v)
    if isinstance(nv, str) and nv in ALWAYS:
        return True
    if t == "boolean":
        return nv in ("true", "false")
    if t == "integer":
        return isinstance(v, int) or (isinstance(v, str) and v.strip().isdigit())
    if t == "number":
        try:
            float(v)
            return True
        except Exception:
            return False
    if t == "text":
        return isinstance(v, str) and len(v) > 0
    if t == "single":
        return isinstance(nv, str) and (nv in levels or not levels)
    if t == "multi":
        vals = nv if isinstance(nv, list) else [nv]
        return bool(vals) and all((x in levels or x in ALWAYS or not levels) for x in vals)
    return True


def is_absent(v):
    nv = norm_value(v)
    if isinstance(nv, list):
        return all(x in ABSENT for x in nv)
    return nv in ABSENT


def main():
    dirs = sys.argv[1:]
    cb = yaml.safe_load(open(os.path.join(ROOT, "extraction", "codebook.yaml"), encoding="utf-8"))
    spec = {f["key"]: f for f in cb["fields"]}
    src = Sources()
    for d in dirs:
        rows = []
        for jf in sorted(glob.glob(os.path.join(d, "*.json"))):
            name = os.path.basename(jf)[:-5]
            try:
                j = json.load(open(jf, encoding="utf-8"))
            except Exception as e:  # noqa: BLE001
                rows.append({"file": name, "task": name.split("__")[0], "extractor": name.split("__")[-1], "unit": "", "unit_id": "",
                             "key": "", "status": "invalid_json", "value": "", "detail": str(e)[:100]})
                continue
            task_id = str(j.get("task") or name.split("__")[0])
            tf = os.path.join(ROOT, "extraction", "tasks", name.split("__")[0] + ".json")
            task = json.load(open(tf, encoding="utf-8"))
            ext = j.get("extractor") or name.split("__")[-1]
            want = [("paper", pu["id"], pu, task["paper_fields"]) for pu in task["paper_units"]]
            if task["repo_unit"]:
                want.append(("repo", task["repo_unit"]["id"], task["repo_unit"], task["repo_fields"]))
            got = {(u.get("unit"), u.get("id")): u.get("fields", {}) for u in j.get("units", [])}
            for unit, uid, udef, keys in want:
                fields = got.get((unit, uid))
                if fields is None:  # tolerate a wrong id when there is only one unit of that kind
                    same = [f for (u, _), f in got.items() if u == unit]
                    fields = same[0] if len(same) == 1 and sum(1 for w in want if w[0] == unit) == 1 else {}
                for k in keys:
                    f = fields.get(k)
                    row = {"file": name, "task": task_id, "extractor": ext, "unit": unit, "unit_id": uid, "key": k,
                           "status": "ok", "value": "", "detail": ""}
                    if not isinstance(f, dict) or "value" not in f:
                        row["status"] = "missing_key"
                        rows.append(row)
                        continue
                    v = f["value"]
                    row["value"] = json.dumps(norm_value(v), ensure_ascii=False)
                    quote = (f.get("quote") or "").strip()
                    if not check_value(spec[k], v):
                        row["status"] = "bad_value"
                    elif not quote:
                        if not is_absent(v):
                            # holistic judgements (structure, paradigm, ...) may cite files in the note instead
                            row["status"] = "note_only" if k in HOLISTIC and (f.get("note") or "").strip() else "quote_missing"
                    else:
                        q = squash(quote)
                        if unit == "paper":
                            texts = src.paper(udef)
                            if not any(q in t for t in texts.values()):
                                row["status"] = "quote_not_found"
                        else:
                            loc = (f.get("location") or "").strip()
                            relpath = re.sub(r"\s*[:,]?\s*(?:lines?\s*)?\d+(\s*-\s*\d+)?\s*$", "", loc) if loc else ""
                            t = src.repo_file(udef, relpath) if relpath else None
                            docs = {os.path.basename(d): d for d in udef.get("document_texts", [])}
                            dkey = next((d for b, d in docs.items() if b in loc or b.replace(".txt", "") in loc), None)
                            if t is not None and q in t:
                                pass
                            elif dkey and q in src.repo_all(udef).get(dkey, ""):
                                pass
                            else:
                                allt = src.repo_all(udef)
                                hits = [p for p, tx in allt.items() if q in tx]
                                if hits:
                                    row["status"] = "wrong_location"
                                    row["detail"] = "found in " + hits[0]
                                else:
                                    row["status"] = "quote_not_found"
                        if row["status"] == "quote_not_found":
                            row["detail"] = quote[:160]
                    rows.append(row)
        with open(os.path.join(d, "_check.csv"), "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=["file", "task", "extractor", "unit", "unit_id", "key", "status", "value", "detail"])
            w.writeheader()
            w.writerows(rows)
        by = defaultdict(Counter)
        for r in rows:
            by[r["extractor"]][r["status"]] += 1
        print(os.path.relpath(d, ROOT))
        for e in sorted(by):
            n = sum(by[e].values())
            print(f"  {e}: {n} fields | " + ", ".join(f"{k} {v} ({100 * v / n:.1f}%)" for k, v in by[e].most_common()))


if __name__ == "__main__":
    sys.exit(main())
