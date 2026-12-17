"""Merge Covidence records that describe the same model (data/manifest/merges.csv).

For every row (merged_id -> into_id):
  - repositories and papers of the merged record move into the surviving folder
    (duplicates by repository name or DOI are dropped, papers are renumbered)
  - the merged record's record.json is kept as merged_record_<id>.json
  - code_links.csv and paper_links.csv are re-keyed to the surviving record and
    keep the original number in `source_record`
The merged Covidence numbers stay on record in merges.csv and in records.csv
(column merged_covidence_ids, written by 01_build_manifest.py).

Run:   python -I scripts/07_merge_records.py      (idempotent)
"""
import csv, glob, json, os, re, shutil, stat, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAN = os.path.join(ROOT, "data", "manifest")


def rmtree(p):
    def onerr(func, path, _):
        os.chmod(path, stat.S_IWRITE)
        func(path)
    shutil.rmtree(p, onexc=onerr)


def read(name):
    with open(os.path.join(MAN, name), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write(name, rows, fields):
    with open(os.path.join(MAN, name), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in fields})


def paper_doi(pdir, links_by_file):
    pj = os.path.join(pdir, "paper.json")
    if os.path.exists(pj):
        return (json.load(open(pj, encoding="utf-8")).get("doi") or "").lower()
    rel = os.path.relpath(os.path.join(pdir, "main.pdf"), ROOT).replace("\\", "/")
    return (links_by_file.get(rel) or "").lower()


def main():
    merges = read("merges.csv")
    folders = {os.path.basename(p).split("_")[0].lstrip("0"): p for p in glob.glob(os.path.join(ROOT, "studies", "*")) if os.path.isdir(p)}
    plinks, clinks = read("paper_links.csv"), read("code_links.csv")
    pfields = list(plinks[0].keys()) + [k for k in ("dir", "source_record") if k not in plinks[0]]
    cfields = list(clinks[0].keys()) + ([] if "source_record" in clinks[0] else ["source_record"])
    by_file = {l["file"]: l["doi"] for l in plinks if l.get("file")}

    for m in merges:
        src_id, dst_id = m["merged_id"], m["into_id"]
        src, dst = folders.get(src_id), folders[dst_id]
        moved = {}  # old relative paper dir -> new relative paper dir ('' = dropped as duplicate)
        if src and os.path.isdir(src):
            for d in sorted(glob.glob(os.path.join(src, "repo", "*"))):
                target = os.path.join(dst, "repo", os.path.basename(d))
                if os.path.exists(target):
                    rmtree(d) if os.path.isdir(d) else os.remove(d)
                else:
                    shutil.move(d, target)
            have = {paper_doi(p, by_file): p for p in glob.glob(os.path.join(dst, "papers", "*")) if os.path.isdir(p)}
            n = len(have)
            for p in sorted(glob.glob(os.path.join(src, "papers", "*"))):
                if not os.path.isdir(p):
                    continue
                rel_old = os.path.relpath(p, ROOT).replace("\\", "/")
                doi = paper_doi(p, by_file)
                if doi and doi in have:
                    tgt = have[doi]
                    if os.path.exists(os.path.join(p, "main.pdf")) and not os.path.exists(os.path.join(tgt, "main.pdf")):
                        shutil.move(os.path.join(p, "main.pdf"), os.path.join(tgt, "main.pdf"))
                        if os.path.exists(os.path.join(p, "paper.json")):
                            shutil.copy2(os.path.join(p, "paper.json"), os.path.join(tgt, "paper.json"))
                    moved[rel_old] = "DUP:" + os.path.relpath(tgt, ROOT).replace("\\", "/")
                    rmtree(p)
                else:
                    n += 1
                    name = f"{n:02d}_" + re.sub(r"^\d+_", "", os.path.basename(p))
                    tgt = os.path.join(dst, "papers", name)
                    shutil.move(p, tgt)
                    have[doi or name] = tgt
                    moved[rel_old] = os.path.relpath(tgt, ROOT).replace("\\", "/")
            if os.path.exists(os.path.join(src, "record.json")):
                shutil.move(os.path.join(src, "record.json"), os.path.join(dst, f"merged_record_{src_id}.json"))
            rmtree(src)

        # re-key the link tables
        for l in clinks:
            if l["covidence_id"] == src_id:
                l["source_record"] = l.get("source_record") or src_id
                l["covidence_id"] = dst_id
                if l["role"] == "primary":
                    l["role"] = "merged"  # the surviving record keeps exactly one primary code location
        for l in plinks:
            if l["covidence_id"] == src_id:
                l["source_record"] = l.get("source_record") or src_id
                l["covidence_id"] = dst_id
                l["role"] = "uses_code" if l["role"] in ("candidate", "") else l["role"]
                old = l.get("dir") or (os.path.dirname(l["file"]) if l.get("file") else "")
                new = moved.get(old, "")
                if new.startswith("DUP:"):
                    new = new[4:]
                if new:
                    l["dir"] = new
                    l["file"] = new + "/main.pdf" if os.path.exists(os.path.join(ROOT, new, "main.pdf")) else ""

    # de-duplicate
    seen, cl = set(), []
    for l in sorted(clinks, key=lambda l: bool(l.get("source_record"))):
        key = (l["covidence_id"], (l["url"] or l["comment"]).lower().rstrip("/"))
        if key in seen:
            continue
        seen.add(key)
        cl.append(l)
    seen, pl = {}, []
    for l in sorted(plinks, key=lambda l: (int(l["covidence_id"]), 0 if l.get("file") else 1, 0 if l.get("dir") else 1, int(l["paper_no"]))):
        key = (l["covidence_id"], l["doi"].lower()) if l["doi"] else (l["covidence_id"], l["citation"].lower(), l["paper_no"])
        if key in seen:
            if l.get("source_record") and l["source_record"] not in (seen[key].get("source_record") or ""):
                seen[key]["source_record"] = ";".join(x for x in [seen[key].get("source_record", ""), l["source_record"]] if x)
            continue
        seen[key] = l
        pl.append(l)
    # renumber papers per record: primary first, then by current folder number
    out = []
    for cid in sorted({l["covidence_id"] for l in pl}, key=int):
        rows = [l for l in pl if l["covidence_id"] == cid]
        for l in rows:
            m = re.match(r"(\d+)_", os.path.basename(l.get("dir") or ""))
            l["paper_no"] = int(m.group(1)) if m else 90 + int(l["paper_no"])
        rows.sort(key=lambda l: l["paper_no"])
        out += rows
    write("paper_links.csv", out, pfields)
    write("code_links.csv", sorted(cl, key=lambda l: int(l["covidence_id"])), cfields)
    print(len(merges), "merges applied;", len({l["covidence_id"] for l in out}), "records in paper_links")


if __name__ == "__main__":
    sys.exit(main())
