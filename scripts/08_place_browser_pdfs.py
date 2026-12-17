"""File PDFs that a person (or the logged-in browser) saved with institutional access.

Drop files named  osr__<DOI with "/" replaced by "_">.pdf  into
data/cache/browser_downloads/ and run this script. Every paper_links row with
that DOI gets the file as main.pdf (replacing a preprint if one was there), and
paper.json records that it is the version of record.

Run:   python -I scripts/08_place_browser_pdfs.py   then   python -I scripts/06_verify_acquired.py
"""
import csv, glob, json, os, re, shutil, subprocess, sys, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "data", "cache", "browser_downloads")


STOP = set("a an the of for in on and or to with by from using versus vs at as is are its into".split())


def toks(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    return {t for t in re.findall(r"[a-z0-9]+", s) if t not in STOP and len(t) > 2}


def title_found(pdf, title):
    """True if most title words appear on the first three pages (guards against a wrong file)."""
    head = subprocess.run(["pdftotext", "-l", "3", pdf, "-"], capture_output=True).stdout.decode("utf-8", "replace")
    a = toks(title)
    return not a or len(a & toks(head)) / len(a) >= 0.7


def main():
    rows = list(csv.DictReader(open(os.path.join(ROOT, "data", "manifest", "paper_links.csv"), encoding="utf-8", newline="")))
    n = 0
    for f in sorted(glob.glob(os.path.join(SRC, "osr__*.pdf"))):
        key = os.path.basename(f)[5:-4].lower()
        if open(f, "rb").read(5) != b"%PDF-":
            print("NOT A PDF:", os.path.basename(f))
            continue
        hits = [r for r in rows if r["doi"] and r["doi"].lower().replace("/", "_") == key and r["dir"]]
        if not hits:
            print("no manifest row for", os.path.basename(f))
            continue
        for r in hits:
            d = os.path.join(ROOT, r["dir"])
            old = os.path.join(d, "main.pdf")
            pj = os.path.join(d, "paper.json")
            meta = json.load(open(pj, encoding="utf-8")) if os.path.exists(pj) else {"doi": r["doi"]}
            title = meta.get("title") or r["citation"].split(". ", 1)[-1]
            if not title_found(f, title):
                print("WRONG FILE? title not found in", os.path.basename(f), "->", title[:70])
                break
            if os.path.exists(old) and meta.get("pdf_version") == "submittedVersion":
                shutil.move(old, os.path.join(d, "preprint.pdf"))
            shutil.copy2(f, old)
            meta.update(pdf_version="publishedVersion", pdf_source="publisher site via institutional access (browser)", status="have_pdf")
            json.dump(meta, open(pj, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
            n += 1
            print("placed", r["covidence_id"], r["paper_no"], r["dir"])
    print(n, "files placed")


if __name__ == "__main__":
    sys.exit(main())
