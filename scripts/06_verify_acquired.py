"""Verify what the acquisition agents produced and merge it into the manifests.

Reads   data/cache/acquire/<covidence_id>.json   (written by subagents)
        data/manifest/merges.csv                  (agent output of a merged record
                                                   is credited to the surviving record)
Checks  every claimed file exists and is what it claims to be:
          - main.pdf starts with %PDF and its first pages contain the title
          - the DOI in paper.json equals the DOI the agent reported
          - downloaded "code" is not an HTML error page
Writes  data/manifest/paper_links.csv   (one row per record x paper)
        data/manifest/code_links.csv    (status / url of code locations)
        data/manifest/acquire_issues.csv  (everything that failed a check)

Safe to re-run: rows are keyed by record + DOI (papers) and record + URL (code).

Run:    python -I scripts/06_verify_acquired.py
"""
import csv, glob, json, os, re, subprocess, sys, unicodedata
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAN = os.path.join(ROOT, "data", "manifest")
ACQ = os.path.join(ROOT, "data", "cache", "acquire")
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
STOP = set("a an the of for in on and or to with by from using versus vs at as is are its into".split())
PFIELDS = ["covidence_id", "paper_no", "role", "doi", "citation", "evidence", "status", "dir", "file", "comment",
           "paper_type", "pdf_version", "paper_names_repo", "repo_names_paper", "source_record"]


def toks(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    return {t for t in re.findall(r"[a-z0-9]+", s) if t not in STOP and len(t) > 2}


def overlap(a, b):
    a, b = toks(a), toks(b)
    return len(a & b) / max(1, len(a))


def pdf_head(path, pages=2):
    try:
        p = subprocess.run(["pdftotext", "-l", str(pages), path, "-"], capture_output=True, timeout=60)
        return p.stdout.decode("utf-8", "replace")
    except Exception:
        return ""


def looks_html(path):
    try:
        with open(path, "rb") as f:
            h = f.read(400).lstrip().lower()
        return h.startswith(b"<!doctype html") or h.startswith(b"<html")
    except Exception:
        return False


def read(name):
    p = os.path.join(MAN, name)
    if not os.path.exists(p):
        return []
    with open(p, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write(name, rows, fields):
    with open(os.path.join(MAN, name), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in rows:  # no e-mail addresses in committed files
            w.writerow({k: EMAIL.sub("[address on the linked page]", str(r.get(k, ""))) for k in fields})


def rel(p):
    return os.path.relpath(p, ROOT).replace("\\", "/")


def main():
    recs = {r["covidence_id"]: r for r in read("records.csv")}
    merged_into = {m["merged_id"]: m["into_id"] for m in read("merges.csv")}
    plinks = read("paper_links.csv")
    for l in plinks:
        if not l.get("dir") and l.get("file"):
            l["dir"] = os.path.dirname(l["file"])
    clinks = read("code_links.csv")
    cfields = list(clinks[0].keys()) + ([] if "source_record" in clinks[0] else ["source_record"])
    issues = []

    def issue(cid, what, detail):
        issues.append({"covidence_id": cid, "check": what, "detail": detail})

    # ---- collect agent output per surviving record
    agent_papers, agent_code = {}, {}
    for jf in sorted(glob.glob(os.path.join(ACQ, "*.json")), key=lambda p: int(re.sub(r"\D", "", os.path.basename(p)) or 0)):
        src = os.path.basename(jf)[:-5]
        try:
            j = json.load(open(jf, encoding="utf-8"))
        except Exception as e:  # noqa: BLE001
            issue(src, "json_invalid", str(e)[:120])
            continue
        cid = merged_into.get(src, src)
        if cid not in recs:
            issue(src, "unknown_record", "")
            continue
        for p in j.get("papers") or []:
            agent_papers.setdefault(cid, []).append((src, p))
        for c in j.get("code") or []:
            agent_code.setdefault(cid, []).append((src, c))
        if j.get("problems"):
            issue(src, "agent_note", str(j["problems"])[:500])

    # ---- papers
    for cid, items in agent_papers.items():
        folder = recs[cid]["folder"]
        base = os.path.join(ROOT, "studies", folder, "papers")
        by_doi = {}
        for pj in glob.glob(os.path.join(base, "*", "paper.json")):
            try:
                by_doi[(json.load(open(pj, encoding="utf-8")).get("doi") or "").lower()] = os.path.dirname(pj)
            except Exception:
                pass
        existing = [l for l in plinks if l["covidence_id"] == cid]
        own = [l for l in existing if l["role"] == "primary" and l.get("evidence", "").startswith("record")]
        rows = {("doi", l["doi"].lower()) if l["doi"] else ("own", l["paper_no"]): l for l in own}
        for src, p in items:
            doi = (p.get("doi") or "").strip()
            title = p.get("title") or ""
            key = ("doi", doi.lower()) if doi else ("title", " ".join(sorted(toks(title or p.get("comment", "")))[:12]))
            if key in rows:
                r = rows[key]
                if src != cid and src not in (r.get("source_record") or "").split(";"):
                    r["source_record"] = ";".join(x for x in [r.get("source_record", ""), src] if x)
                for k in ("paper_type", "paper_names_repo", "repo_names_paper"):
                    if not r.get(k) and p.get(k):
                        r[k] = p[k]
                continue
            dest = (p.get("dest") or "").replace("\\", "/").rstrip("/")
            d = by_doi.get(doi.lower()) if doi else None
            if not d and dest and src == cid and os.path.isdir(os.path.join(ROOT, dest)):
                d = os.path.join(ROOT, dest)
            status = p.get("status") or "unresolved"
            file_rel, version = "", p.get("pdf_version") or ""
            if d:
                if not rel(d).startswith(f"studies/{folder}/papers/"):
                    issue(src, "dest_outside_record", rel(d))
                pj = os.path.join(d, "paper.json")
                if os.path.exists(pj):
                    meta = json.load(open(pj, encoding="utf-8"))
                    if doi and (meta.get("doi") or "").lower() != doi.lower():
                        issue(src, "doi_mismatch", f"agent {doi} vs paper.json {meta.get('doi')}")
                    if title and meta.get("title") and overlap(title, meta["title"]) < 0.6:
                        issue(src, "title_mismatch", f"agent '{title[:60]}' vs registry '{meta['title'][:60]}'")
                    title = meta.get("title") or title
                    version = version or meta.get("pdf_version") or ""
                pdf = os.path.join(d, "main.pdf")
                if os.path.exists(pdf):
                    if open(pdf, "rb").read(5) != b"%PDF-":
                        issue(src, "not_a_pdf", rel(pdf))
                        status = "bad_file"
                    elif title and overlap(title, pdf_head(pdf)) < 0.6:
                        issue(src, "pdf_title_not_found", f"'{title[:70]}' not on first pages of {rel(pdf)}")
                        status, file_rel = "have_pdf_unverified", rel(pdf)
                    else:
                        status, file_rel = "have_pdf", rel(pdf)
                elif status == "have_pdf":
                    issue(src, "claimed_pdf_missing", rel(d))
                    status = "no_oa_pdf"
            elif doi and status != "unresolved":
                issue(src, "no_paper_folder", f"doi {doi} dest {dest or '(none)'}")
            cit = f"{p.get('first_author') or ''} {p.get('year') or ''}. {title}. {p.get('journal') or ''}".strip()
            rows[key] = {"covidence_id": cid, "paper_no": "", "role": "uses_code" if (own or recs[cid]["record_type"] == "repo") else "primary",
                         "doi": doi, "citation": cit, "evidence": p.get("source") or "note", "status": status,
                         "dir": rel(d) if d else "", "file": file_rel, "comment": (p.get("comment") or "")[:300],
                         "paper_type": p.get("paper_type") or "", "pdf_version": version,
                         "paper_names_repo": p.get("paper_names_repo") or "", "repo_names_paper": p.get("repo_names_paper") or "",
                         "source_record": src if src != cid else ""}
        plinks = [l for l in plinks if l["covidence_id"] != cid] + list(rows.values())

    # ---- reconcile every paper row with what is on disk
    for cid, rec in recs.items():
        base = os.path.join(ROOT, "studies", rec["folder"], "papers")
        by_doi = {}
        for pj in glob.glob(os.path.join(base, "*", "paper.json")):
            try:
                by_doi[(json.load(open(pj, encoding="utf-8")).get("doi") or "").lower()] = os.path.dirname(pj)
            except Exception:
                pass
        rows = [l for l in plinks if l["covidence_id"] == cid]
        for l in rows:
            d = os.path.join(ROOT, l["dir"]) if l.get("dir") else by_doi.get(l["doi"].lower() if l["doi"] else "-")
            if d and os.path.isdir(d):
                l["dir"] = rel(d)
                pdf = os.path.join(d, "main.pdf")
                if os.path.exists(pdf) and open(pdf, "rb").read(5) == b"%PDF-":
                    l["file"] = rel(pdf)
                    if l["status"] in ("todo", "no_oa_pdf", "unresolved", ""):
                        l["status"] = "have_pdf"
                else:
                    l["file"] = ""
                    if l["status"] in ("todo", "", "have_pdf"):
                        l["status"] = "no_oa_pdf"
                pj = os.path.join(d, "paper.json")
                if os.path.exists(pj):   # paper.json is updated when a better copy is filed
                    l["pdf_version"] = json.load(open(pj, encoding="utf-8")).get("pdf_version") or l.get("pdf_version", "")
            elif l["status"] in ("todo", ""):
                l["status"] = "no_oa_pdf" if l["doi"] else "unresolved"
            m = re.match(r"(\d+)_", os.path.basename(l.get("dir") or ""))
            l["_n"] = int(m.group(1)) if m else 900
        rows.sort(key=lambda l: (l["_n"], l["citation"]))
        nxt = max([l["_n"] for l in rows if l["_n"] < 900] or [0])
        for l in rows:
            if l["_n"] == 900:
                nxt += 1
                l["_n"] = nxt
            l["paper_no"] = l["_n"]
    plinks.sort(key=lambda l: (int(l["covidence_id"]), int(l["paper_no"])))

    # ---- code
    def norm(u):
        return (u or "").lower().rstrip("/").removesuffix(".git")

    for cid, items in agent_code.items():
        mine = [l for l in clinks if l["covidence_id"] == cid]
        for n, (src, c) in enumerate(items):
            dest = (c.get("dest") or "").replace("\\", "/").rstrip("/")
            dest = re.split(r" \(| and ", dest)[0]
            absd = os.path.join(ROOT, dest) if dest else ""
            st = c.get("status") or "not_found"
            if st == "downloaded":
                if absd and os.path.isfile(absd):
                    files = [absd]
                elif absd and os.path.isdir(absd):
                    files = [f for f in glob.glob(os.path.join(absd, "**", "*"), recursive=True) if os.path.isfile(f)]
                else:
                    files = []
                if not files:
                    issue(src, "claimed_code_missing", dest)
                    st = "not_found"
                bad = [rel(f) for f in files if not f.lower().endswith((".html", ".htm")) and looks_html(f)]
                for b in bad:
                    issue(src, "html_saved_as_file", b)
                if files and len(bad) == len(files):
                    st = "blocked"
            url = c.get("url") or ""
            row = next((l for l in mine if url and norm(l["url"]) == norm(url)), None)
            if row is None and n == 0:
                row = next((l for l in mine if l["role"] == "primary" and (l["status"] == "todo" or l["evidence"].startswith("agent:"))), None)
            if row is None:
                row = {k: "" for k in cfields}
                row.update(covidence_id=cid, role="additional")
                clinks.append(row)
                mine.append(row)
            row.update(host=c.get("host") or row["host"], url=url or row["url"],
                       evidence="agent:" + (c.get("evidence") or "")[:160], status=st,
                       comment=(c.get("comment") or row["comment"] or "")[:300])

    snaps = {(merged_into.get(s["covidence_id"], s["covidence_id"]), s["repo"].lower()): s for s in read("repo_snapshots.csv")}
    for l in clinks:
        if l["status"] != "todo":
            continue
        if l["host"] == "github" and l["url"]:
            key = "/".join(norm(l["url"]).split("/")[-2:])
            s = snaps.get((l["covidence_id"], key))
            l["status"] = "downloaded" if s and s["status"] == "ok" else "dead_link"
        elif l["host"] in ("zenodo", "cran"):
            d = os.path.join(ROOT, "studies", recs[l["covidence_id"]]["folder"], "repo")
            l["status"] = "downloaded" if any(n.startswith(l["host"]) for n in os.listdir(d)) else "todo"
    seen, cl = set(), []
    for l in sorted(clinks, key=lambda l: l["role"] == "additional"):  # one row per record x location
        key = (l["covidence_id"], norm(l["url"])) if l["url"] else (l["covidence_id"], l["role"], l["host"], l["comment"])
        if key not in seen:
            seen.add(key)
            cl.append(l)
    cl.sort(key=lambda l: int(l["covidence_id"]))

    write("paper_links.csv", plinks, PFIELDS)
    write("code_links.csv", cl, cfields)
    write("acquire_issues.csv", issues, ["covidence_id", "check", "detail"])
    print("paper rows:", len(plinks), dict(Counter(l["status"] for l in plinks)))
    print("code rows:", len(cl), dict(Counter(l["status"] for l in cl)))
    print("issues:", dict(Counter(i["check"] for i in issues)))


if __name__ == "__main__":
    sys.exit(main())
