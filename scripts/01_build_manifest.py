"""Build the record manifest from the Covidence export.

Reads  data/raw/review_757586_included_csv_*.csv
       data/manifest/merges.csv          (curated: duplicate records folded into another)
       data/manifest/classes.csv         (curated: framework packages; everything else is a model)
       data/raw/covidence_fulltext/covidence_fulltext_index.json
       data/manifest/code_links.csv      (curated: record -> code location)
       data/manifest/paper_links.csv     (curated: record -> paper)
Writes data/manifest/records.csv        (one row per Covidence record, 88 rows)
       studies/<folder>/record.json     (per-record metadata, no reviewer names)

Run:   python -I scripts/01_build_manifest.py
"""
import csv
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "data", "raw")
MAN = os.path.join(ROOT, "data", "manifest")
STUDIES = os.path.join(ROOT, "studies")


def slug(s, n=60):
    s = s.encode("ascii", "ignore").decode()
    s = re.sub(r"[^A-Za-z0-9]+", "_", s).strip("_")
    return s[:n]


def norm_doi(s):
    s = (s or "").strip()
    m = re.search(r"(10\.\d{4,9}/\S+)", s)
    return m.group(1).rstrip(".;,") if m else ""


def read_csv(path):
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def main():
    src = sorted(glob.glob(os.path.join(RAW, "review_757586_included_csv_*.csv")))[-1]
    with open(src, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))

    idx_path = os.path.join(RAW, "covidence_fulltext", "covidence_fulltext_index.json")
    cov = {}
    if os.path.exists(idx_path):
        for m in json.load(open(idx_path, encoding="utf-8"))["meta"]:
            cid = m["header"].split(" ")[0].lstrip("#")
            cov[cid] = m

    code = {}
    for r in read_csv(os.path.join(MAN, "code_links.csv")):
        code.setdefault(r["covidence_id"], []).append(r)
    papers = {}
    for r in read_csv(os.path.join(MAN, "paper_links.csv")):
        papers.setdefault(r["covidence_id"], []).append(r)

    merged_into = {m["merged_id"]: m["into_id"] for m in read_csv(os.path.join(MAN, "merges.csv"))}
    absorbed = {}
    for k, v in merged_into.items():
        absorbed.setdefault(v, []).append(k)

    klass = {c["covidence_id"]: c["record_class"] for c in read_csv(os.path.join(MAN, "classes.csv"))}

    out = []
    for x in rows:
        cid = x["Covidence #"].lstrip("#")
        if cid in merged_into:
            continue  # folded into another record; see merges.csv
        doi_field = x["DOI"].strip()
        is_repo = "github.com" in doi_field or "gitlab.com" in doi_field
        is_zenodo_code = (not doi_field) and x["Title"].lower().startswith(
            ("accompanying code", "code accompanying")
        )
        rtype = "repo" if is_repo else ("code_archive" if is_zenodo_code else "paper")
        if rtype == "repo":
            owner, name = doi_field.rstrip("/").split("/")[-2:]
            folder = f"{int(cid):04d}_{slug(owner)}_{slug(name)}"
        else:
            folder = f"{int(cid):04d}_{slug(x['Study'])}"
        notes = x["Notes"]
        # strip reviewer names + timestamps from notes: "Name (2026-..)(Select): text; "
        clean_notes = re.sub(
            r"(?:^|(?<=; ))[^;()]{3,60} \(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d\)\(Select\): ",
            "",
            notes,
        ).strip().rstrip(";").strip()
        c = cov.get(cid, {})
        rec = {
            "covidence_id": cid,
            "folder": folder,
            "record_type": rtype,
            "record_class": klass.get(cid, "model"),  # model | framework (general-purpose package)
            "study_label": x["Study"],
            "title": x["Title"],
            "authors": x["Authors"],
            "year": x["Published Year"],
            "journal": x["Journal"],
            "doi": norm_doi(doi_field) if rtype == "paper" else "",
            "pmid": x["Ref"] if rtype == "paper" else "",
            "record_url": doi_field if rtype == "repo" else "",
            "zenodo_record": x["Ref"] if rtype == "code_archive" else "",
            "merged_covidence_ids": ";".join(sorted(absorbed.get(cid, []), key=int)),
            "tags": x["Tags"],
            "covidence_reference_urls": " | ".join(c.get("referenceUrls", [])),
            "covidence_files": " | ".join(c.get("files", [])),
            "n_code_links": len(code.get(cid, [])),
            "n_paper_links": len(papers.get(cid, [])),
            "screening_notes": clean_notes,
        }
        out.append(rec)
        d = os.path.join(STUDIES, folder)
        os.makedirs(os.path.join(d, "papers"), exist_ok=True)
        os.makedirs(os.path.join(d, "repo"), exist_ok=True)
        meta = dict(rec)
        # abstracts are publisher copyright: kept in the raw export only, not in committed files
        meta["code_links"] = code.get(cid, [])
        meta["paper_links"] = papers.get(cid, [])
        with open(os.path.join(d, "record.json"), "w", encoding="utf-8") as f:
            json.dump(meta, f, indent=1, ensure_ascii=False)

    out.sort(key=lambda r: int(r["covidence_id"]))
    with open(os.path.join(MAN, "records.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
        w.writeheader()
        w.writerows(out)
    types = {}
    for r in out:
        types[r["record_type"]] = types.get(r["record_type"], 0) + 1
    print(f"{len(out)} records -> {os.path.relpath(os.path.join(MAN, 'records.csv'), ROOT)}; types: {types}")
    print("no code link:", [r["covidence_id"] for r in out if r["n_code_links"] == 0])
    print("no paper link:", [r["covidence_id"] for r in out if r["n_paper_links"] == 0])


if __name__ == "__main__":
    sys.exit(main())
