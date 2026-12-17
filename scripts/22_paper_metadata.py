"""Scripted paper and record items (bibliographic metadata, no judgement).

For every paper in data/manifest/paper_links.csv that has a DOI, fetch the
OpenAlex record (cached in data/cache/openalex/) and write

    extraction/scripted/paper_metadata.csv   one row per record x paper:
        citation fields, publication date, n_authors, countries and
        institution types of the authors, cited_by_count              (items 4, 52)
    extraction/scripted/record_links.csv     one row per record:
        commits after publication, link integrity, later reuse         (items 6, 51, 56)
    extraction/scripted/recurring_authors.csv  authors behind two or more records (item 5)

Only DOIs are sent to OpenAlex. Run:  python -I scripts/22_paper_metadata.py
"""
import csv, glob, json, os, re, sys, urllib.parse, urllib.request
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAN = os.path.join(ROOT, "data", "manifest")
CACHE = os.path.join(ROOT, "data", "cache", "openalex")
OUT = os.path.join(ROOT, "extraction", "scripted")
TXT = os.path.join(ROOT, "data", "cache", "text")


def read(name):
    with open(os.path.join(MAN, name), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def openalex(doi):
    os.makedirs(CACHE, exist_ok=True)
    f = os.path.join(CACHE, re.sub(r"[^A-Za-z0-9.]+", "_", doi.lower()) + ".json")
    if os.path.exists(f):
        return json.load(open(f, encoding="utf-8"))
    url = "https://api.openalex.org/works/https://doi.org/" + urllib.parse.quote(doi, safe="/")
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "research-review-fetcher/1.0"}), timeout=40) as r:
            j = json.loads(r.read().decode("utf-8", "replace"))
    except Exception:
        j = None
    json.dump(j, open(f, "w", encoding="utf-8"))
    return j


def squash(s):
    return re.sub(r"[^a-z0-9]+", "", (s or "").lower())


def main():
    os.makedirs(OUT, exist_ok=True)
    recs = {r["covidence_id"]: r for r in read("records.csv")}
    plinks = read("paper_links.csv")
    clinks = read("code_links.csv")
    metrics = {m["covidence_id"]: m for m in json.load(open(os.path.join(OUT, "repo_metrics.json"), encoding="utf-8"))} \
        if os.path.exists(os.path.join(OUT, "repo_metrics.json")) else {}

    prow, authors_by_record, first_pub = [], defaultdict(dict), {}
    for l in plinks:
        cid = l["covidence_id"]
        oa = openalex(l["doi"]) if l["doi"] else None
        row = {"covidence_id": cid, "paper_no": l["paper_no"], "role": l["role"], "doi": l["doi"], "has_pdf": bool(l["file"]),
               "pdf_version": l["pdf_version"], "paper_type_acquisition": l["paper_type"]}
        if oa:
            auths = oa.get("authorships", [])
            insts = [i for a in auths for i in a.get("institutions", [])]
            corr = [a for a in auths if a.get("is_corresponding")]
            row.update(
                title=oa.get("title") or "", year=oa.get("publication_year"), publication_date=oa.get("publication_date") or "",
                journal=((oa.get("primary_location") or {}).get("source") or {}).get("display_name") or "",
                first_author=(auths[0]["author"]["display_name"] if auths else ""),
                n_authors=len(auths), work_type=oa.get("type") or "", oa_status=(oa.get("open_access") or {}).get("oa_status") or "",
                cited_by_count=oa.get("cited_by_count"), openalex_id=oa.get("id") or "",
                author_countries="; ".join(sorted({c for a in auths for c in a.get("countries", [])})),
                corresponding_countries_openalex="; ".join(sorted({c for a in corr for c in a.get("countries", [])})),
                institution_types="; ".join(sorted({i.get("type") or "" for i in insts} - {""})),
            )
            if l["role"] in ("primary",) or int(l["paper_no"]) == 1:
                for a in auths:
                    aid = (a["author"].get("id") or "").split("/")[-1]
                    if aid:
                        authors_by_record[cid][aid] = (a["author"]["display_name"], a["author"].get("orcid") or "")
            d = oa.get("publication_date") or ""
            if d and (cid not in first_pub or d < first_pub[cid]):
                first_pub[cid] = d
        else:
            row.update(title=l["citation"], n_authors="", publication_date="")
        prow.append(row)
    cols = ["covidence_id", "paper_no", "role", "doi", "title", "first_author", "year", "publication_date", "journal", "work_type",
            "n_authors", "author_countries", "corresponding_countries_openalex", "institution_types", "oa_status",
            "cited_by_count", "has_pdf", "pdf_version", "paper_type_acquisition", "openalex_id"]
    with open(os.path.join(OUT, "paper_metadata.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in prow:
            w.writerow({c: r.get(c, "") for c in cols})

    # ---- recurring authors (first paper of each record)
    seen = defaultdict(list)
    for cid, auths in authors_by_record.items():
        for aid, (name, orcid) in auths.items():
            seen[aid].append((cid, name, orcid))
    rec_rows = []
    for aid, lst in seen.items():
        if len({c for c, _, _ in lst}) >= 2:
            rec_rows.append({"openalex_author": aid, "name": lst[0][1], "orcid": lst[0][2],
                             "n_records": len({c for c, _, _ in lst}), "records": "; ".join(sorted({c for c, _, _ in lst}, key=int))})
    rec_rows.sort(key=lambda r: (-r["n_records"], r["name"]))
    with open(os.path.join(OUT, "recurring_authors.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["openalex_author", "name", "orcid", "n_records", "records"])
        w.writeheader()
        w.writerows(rec_rows)
    # groups = connected components of records that share at least one author
    parent = {c: c for c in recs}
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for aid, lst in seen.items():
        cs = sorted({c for c, _, _ in lst})
        for c in cs[1:]:
            parent[find(c)] = find(cs[0])
    comp = defaultdict(list)
    for c in recs:
        comp[find(c)].append(c)
    group_of = {}
    for i, (root, members) in enumerate(sorted(((r, m) for r, m in comp.items() if len(m) > 1), key=lambda x: -len(x[1])), 1):
        for c in members:
            group_of[c] = f"G{i:02d}"

    # ---- per record: commits after publication, link integrity, later reuse
    lrow = []
    for cid, r in recs.items():
        m = metrics.get(cid, {})
        pub = first_pub.get(cid, "")
        dates = m.get("commit_dates", [])
        after = sum(1 for d in dates if pub and d > pub) if dates else ""
        prim = next((l for l in clinks if l["covidence_id"] == cid and l["role"] == "primary"), None)
        url = (prim or {}).get("url", "")
        repo_name = url.rstrip("/").split("/")[-1] if "github.com" in url else ""
        # paper -> repo: the repository URL or name occurs in a paper of this record
        ptexts = [open(p, encoding="utf-8", errors="replace").read() for p in glob.glob(os.path.join(TXT, r["folder"], "papers", "*", "main.txt"))]
        key = squash(url.split("github.com/")[-1]) if "github.com" in url else squash(url.split("//")[-1])
        paper_links_repo = bool(key) and any(key in squash(t) for t in ptexts)
        paper_names_repo = bool(repo_name) and any(squash(repo_name) in squash(t) for t in ptexts)
        # repo -> paper: a DOI or the title of one of the record's papers occurs in README / CITATION / DESCRIPTION
        repo_cites = ""
        if m.get("primary"):
            base = os.path.join(ROOT, m["primary"])
            blob = ""
            for pat in ("README*", "readme*", "CITATION*", "DESCRIPTION", "inst/CITATION", "*.md", "*.Rmd", "*.org"):
                for p in glob.glob(os.path.join(base, pat)):
                    if os.path.isfile(p) and os.path.getsize(p) < 2_000_000:
                        blob += open(p, encoding="utf-8", errors="replace").read()
            sb = squash(blob)
            mine = [l for l in plinks if l["covidence_id"] == cid]
            titles = [squash(x.get("title", ""))[:60] for x in prow if x["covidence_id"] == cid and len(squash(x.get("title", ""))) > 30]
            repo_cites = any(l["doi"] and squash(l["doi"]) in sb for l in mine) or any(t and t in sb for t in titles)
        lrow.append({"covidence_id": cid, "first_publication_date": pub, "repo_created": m.get("repo_created", ""),
                     "repo_last_commit": m.get("repo_last_commit", ""), "n_commits": m.get("n_commits", ""),
                     "commits_after_publication": after,
                     "paper_links_repo": paper_links_repo, "paper_names_repo": paper_names_repo, "repo_cites_paper": repo_cites,
                     "link_resolves": (prim or {}).get("status", "") == "downloaded" if prim else "",
                     "primary_code_url": url, "forks": m.get("forks", ""), "stars": m.get("stars", ""),
                     "cited_by_count_first_paper": next((x.get("cited_by_count", "") for x in prow if x["covidence_id"] == cid), ""),
                     "author_group": group_of.get(cid, "")})
    with open(os.path.join(OUT, "record_links.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(lrow[0].keys()))
        w.writeheader()
        w.writerows(lrow)
    print(len(prow), "papers;", sum(1 for r in prow if r.get("openalex_id")), "with OpenAlex record;",
          len(rec_rows), "recurring authors;", len(set(group_of.values())), "author groups covering", len(group_of), "records")


if __name__ == "__main__":
    sys.exit(main())
