"""Completeness report: does every record have at least one paper and code?

Reads the study folders (what is actually on disk) and data/manifest/*.csv and
writes data/manifest/status.csv and data/manifest/status.md.

Run:   python -I scripts/05_status.py
"""
import csv, glob, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAN = os.path.join(ROOT, "data", "manifest")


def main():
    recs = list(csv.DictReader(open(os.path.join(MAN, "records.csv"), encoding="utf-8", newline="")))
    rows = []
    for r in recs:
        d = os.path.join(ROOT, "studies", r["folder"])
        pdirs = sorted(p for p in glob.glob(os.path.join(d, "papers", "*")) if os.path.isdir(p))
        with_pdf = [p for p in pdirs if os.path.exists(os.path.join(p, "main.pdf"))]
        preprint = 0
        for p in with_pdf:
            pj = os.path.join(p, "paper.json")
            if os.path.exists(pj) and json.load(open(pj, encoding="utf-8")).get("pdf_version") == "submittedVersion":
                preprint += 1
        code = sorted(os.path.basename(p) for p in glob.glob(os.path.join(d, "repo", "*")) if os.path.isdir(p) and os.listdir(p))
        rows.append({
            "covidence_id": r["covidence_id"], "folder": r["folder"], "record_type": r["record_type"],
            "papers_listed": len(pdirs), "papers_with_pdf": len(with_pdf), "papers_missing_pdf": len(pdirs) - len(with_pdf),
            "pdf_is_preprint": preprint, "code_dirs": len(code), "code": "; ".join(code),
            "complete": "yes" if with_pdf and code else "no",
        })
    with open(os.path.join(MAN, "status.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    n = len(rows)
    comp = sum(r["complete"] == "yes" for r in rows)
    lines = ["# Acquisition status", "",
             f"- Records: {n}",
             f"- Complete (at least one paper PDF and code on disk): {comp}",
             f"- Without any paper PDF: {sum(r['papers_with_pdf'] == 0 for r in rows)}",
             f"- Without code: {sum(r['code_dirs'] == 0 for r in rows)}",
             f"- Papers listed: {sum(r['papers_listed'] for r in rows)}, with PDF: {sum(r['papers_with_pdf'] for r in rows)}, "
             f"of which preprint only: {sum(r['pdf_is_preprint'] for r in rows)}",
             "", "## Incomplete records", "",
             "| Covidence # | Folder | Papers with PDF / listed | Code |", "|---|---|---|---|"]
    for r in rows:
        if r["complete"] == "no":
            lines.append(f"| {r['covidence_id']} | {r['folder']} | {r['papers_with_pdf']} / {r['papers_listed']} | {r['code'] or 'none'} |")
    open(os.path.join(MAN, "status.md"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("\n".join(lines[:8]))


if __name__ == "__main__":
    sys.exit(main())
