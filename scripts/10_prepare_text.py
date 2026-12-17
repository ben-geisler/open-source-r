"""Convert papers, supplements and code printed in documents to plain text.

The extractors quote from these text files, and the checker looks the quotes
up in them, so every value can be traced to a page.

  studies/<folder>/papers/<paper>/main.pdf            -> data/cache/text/<folder>/papers/<paper>/main.txt
  studies/<folder>/papers/<paper>/supplement/*         -> .../papers/<paper>/supplement/<name>.txt
  studies/<folder>/repo/**/*.{pdf,docx}                -> .../repo/<same relative path>.txt
PDF pages are separated by lines of the form  ===== page N =====

Run:   python -I scripts/10_prepare_text.py
"""
import glob, os, re, subprocess, sys, zipfile
from xml.etree import ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "cache", "text")
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def pdf_text(path):
    p = subprocess.run(["pdftotext", "-layout", path, "-"], capture_output=True, timeout=300)
    pages = p.stdout.decode("utf-8", "replace").split("\f")
    return "\n".join(f"===== page {i} =====\n{t}" for i, t in enumerate(pages, 1) if t.strip())


def docx_text(path):
    with zipfile.ZipFile(path) as z:
        root = ET.fromstring(z.read("word/document.xml"))
    out = []
    for para in root.iter(W + "p"):
        s = ""
        for el in para.iter():
            if el.tag == W + "t":
                s += el.text or ""
            elif el.tag in (W + "tab",):
                s += "\t"
            elif el.tag in (W + "br", W + "cr"):
                s += "\n"
        out.append(s)
    return "\n".join(out)


def convert(src, dst):
    if os.path.exists(dst) and os.path.getmtime(dst) >= os.path.getmtime(src):
        return False
    try:
        low = src.lower()
        text = pdf_text(src) if low.endswith(".pdf") else docx_text(src) if low.endswith(".docx") else None
    except Exception as e:  # noqa: BLE001
        print("FAILED", os.path.relpath(src, ROOT), str(e)[:80])
        return False
    if text is None:
        return False
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with open(dst, "w", encoding="utf-8") as f:
        f.write(text)
    return True


def main():
    n = 0
    for folder in sorted(os.listdir(os.path.join(ROOT, "studies"))):
        base = os.path.join(ROOT, "studies", folder)
        for pdf in glob.glob(os.path.join(base, "papers", "*", "main.pdf")):
            rel = os.path.relpath(pdf, base)
            n += convert(pdf, os.path.join(OUT, folder, rel[:-4] + ".txt"))
            # reading-order text (columns not interleaved): used only to verify quotes that span lines
            raw = os.path.join(OUT, folder, rel[:-4] + ".raw.txt")
            if not os.path.exists(raw) or os.path.getmtime(raw) < os.path.getmtime(pdf):
                p = subprocess.run(["pdftotext", pdf, "-"], capture_output=True, timeout=300)
                open(raw, "w", encoding="utf-8").write(p.stdout.decode("utf-8", "replace"))
        for f in glob.glob(os.path.join(base, "papers", "*", "supplement", "*")):
            if f.lower().endswith((".pdf", ".docx")):
                n += convert(f, os.path.join(OUT, folder, os.path.relpath(f, base) + ".txt"))
        # code that only exists inside documents (supplements, archives); skip git clones
        for d in glob.glob(os.path.join(base, "repo", "*")):
            if os.path.isdir(os.path.join(d, ".git")):
                continue
            for f in glob.glob(os.path.join(d, "**", "*"), recursive=True):
                if f.lower().endswith((".pdf", ".docx")) and os.path.getsize(f) < 30e6:
                    n += convert(f, os.path.join(OUT, folder, os.path.relpath(f, base) + ".txt"))
    print(n, "files converted")


if __name__ == "__main__":
    sys.exit(main())
