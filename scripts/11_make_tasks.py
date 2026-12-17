"""Write one task file per extraction job into extraction/tasks/.

A base task covers a record's first paper and its code unit; further papers of
the same record go into tasks of up to three papers (<id>_p2, <id>_p3, ...).
Fields come from extraction/codebook.yaml (routes ai and script+ai).

Run:   uv run --no-project --with pyyaml python -I scripts/11_make_tasks.py
"""
import csv, glob, json, os, sys
import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAN = os.path.join(ROOT, "data", "manifest")
TXT = os.path.join(ROOT, "data", "cache", "text")
OUT = os.path.join(ROOT, "extraction", "tasks")


def rel(p):
    return os.path.relpath(p, ROOT).replace("\\", "/")


def read(name):
    with open(os.path.join(MAN, name), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def main():
    cb = yaml.safe_load(open(os.path.join(ROOT, "extraction", "codebook.yaml"), encoding="utf-8"))
    def keys(unit):
        out = []
        for f in cb["fields"]:
            units = f["unit"] if isinstance(f["unit"], list) else [f["unit"]]
            if unit in units and f["route"] in ("ai", "script+ai"):
                out.append(f["key"])
        return out
    paper_fields, repo_fields = keys("paper"), keys("repo")

    recs = read("records.csv")
    plinks, clinks = read("paper_links.csv"), read("code_links.csv")
    os.makedirs(OUT, exist_ok=True)
    for old in glob.glob(os.path.join(OUT, "*.json")):
        os.remove(old)
    n = 0
    for r in recs:
        cid, folder = r["covidence_id"], r["folder"]
        papers = []
        for l in sorted([l for l in plinks if l["covidence_id"] == cid and l["file"]], key=lambda l: int(l["paper_no"])):
            d = os.path.basename(l["dir"])
            text = os.path.join(TXT, folder, "papers", d, "main.txt")
            if not os.path.exists(text):
                continue
            papers.append({"id": d, "doi": l["doi"], "role": l["role"], "pdf_version": l["pdf_version"],
                           "text": rel(text),
                           "supplement_texts": sorted(rel(p) for p in glob.glob(os.path.join(TXT, folder, "papers", d, "supplement", "*.txt")))})
        repo_dir = os.path.join(ROOT, "studies", folder, "repo")
        dirs = sorted(d for d in os.listdir(repo_dir) if os.path.isdir(os.path.join(repo_dir, d)) and os.listdir(os.path.join(repo_dir, d)))
        repo_unit = None
        if dirs:
            prim = None
            for l in [l for l in clinks if l["covidence_id"] == cid and l["status"] == "downloaded"]:
                if l["host"] == "github" and l["url"]:
                    name = "__".join(l["url"].rstrip("/").removesuffix(".git").split("/")[-2:])
                    hit = next((d for d in dirs if d.lower() == name.lower()), None)
                    if hit and (l["role"] == "primary" or prim is None):
                        prim = hit
                        if l["role"] == "primary":
                            break
            prim = prim or next((d for d in dirs if not d.startswith(("zenodo_", "cran_"))), None) or dirs[0]
            if not any(l["covidence_id"] == cid and l["role"] == "primary" and l["host"] == "github" and l["status"] == "downloaded" for l in clinks):
                prim = next((d for d in dirs if d.startswith(("zenodo_", "cran_", "supplement_code", "stanford_", "website_"))), prim)
            repo_unit = {"id": prim, "primary": rel(os.path.join(repo_dir, prim)),
                         "other_dirs": [rel(os.path.join(repo_dir, d)) for d in dirs if d != prim],
                         "document_texts": sorted(rel(p) for p in glob.glob(os.path.join(TXT, folder, "repo", "**", "*.txt"), recursive=True))}
        base = {"task": f"{int(cid):04d}", "covidence_id": cid, "folder": "studies/" + folder,
                "record_class": r["record_class"], "title": r["title"],
                "paper_units": papers[:1], "repo_unit": repo_unit,
                "paper_fields": paper_fields if papers else [], "repo_fields": repo_fields if repo_unit else []}
        if papers or repo_unit:
            json.dump(base, open(os.path.join(OUT, base["task"] + ".json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
            n += 1
        rest = papers[1:]
        for i in range(0, len(rest), 3):
            t = dict(base, task=f"{int(cid):04d}_p{i // 3 + 2}", paper_units=rest[i:i + 3], repo_unit=None, repo_fields=[], paper_fields=paper_fields)
            json.dump(t, open(os.path.join(OUT, t["task"] + ".json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
            n += 1
    print(n, "tasks;", len(paper_fields), "paper fields;", len(repo_fields), "repo fields")


if __name__ == "__main__":
    sys.exit(main())
