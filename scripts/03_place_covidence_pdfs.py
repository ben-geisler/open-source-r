"""Copy the full texts exported from Covidence into the study folders.

Source: data/raw/covidence_fulltext/<covidence_id>/NN__<original name>.pdf
Target: studies/<folder>/papers/01_<study label>/main.pdf
        studies/<folder>/papers/01_<study label>/supplement/NN__<original name>
Updates data/manifest/paper_links.csv (status, file).

Run:   python -I scripts/03_place_covidence_pdfs.py
"""
import csv, glob, os, re, shutil, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAN = os.path.join(ROOT, "data", "manifest")
SRC = os.path.join(ROOT, "data", "raw", "covidence_fulltext")


def slug(s):
    s = s.encode("ascii", "ignore").decode()
    return re.sub(r"[^A-Za-z0-9]+", "_", s).strip("_")[:50]


def main():
    recs = {r["covidence_id"]: r for r in csv.DictReader(open(os.path.join(MAN, "records.csv"), encoding="utf-8", newline=""))}
    path = os.path.join(MAN, "paper_links.csv")
    links = list(csv.DictReader(open(path, encoding="utf-8", newline="")))
    fields = list(links[0].keys())
    n = 0
    for l in links:
        cid = l["covidence_id"]
        if l["role"] != "primary" or l["paper_no"] != "1":
            continue
        files = sorted(glob.glob(os.path.join(SRC, cid, "*.pdf")))
        if not files:
            continue
        rec = recs[cid]
        pdir = os.path.join(ROOT, "studies", rec["folder"], "papers", "01_" + slug(rec["study_label"]))
        os.makedirs(pdir, exist_ok=True)
        shutil.copy2(files[0], os.path.join(pdir, "main.pdf"))
        for extra in files[1:]:
            os.makedirs(os.path.join(pdir, "supplement"), exist_ok=True)
            shutil.copy2(extra, os.path.join(pdir, "supplement", os.path.basename(extra)))
        l["status"] = "have_pdf"
        l["file"] = os.path.relpath(os.path.join(pdir, "main.pdf"), ROOT).replace("\\", "/")
        l["evidence"] = "record+covidence_upload"
        n += 1
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(links)
    print(n, "papers placed")


if __name__ == "__main__":
    sys.exit(main())
