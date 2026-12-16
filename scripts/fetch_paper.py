"""Fetch one paper by DOI into a study folder, if an open-access copy exists.

    python -I scripts/fetch_paper.py --doi 10.1371/journal.pone.0246674 \
        --dest studies/2370_mclements_microsimulation/papers/01_Karlsson_2021

Looks the DOI up in OpenAlex (and Crossref as fallback for metadata), tries every
open-access PDF location plus Europe PMC, and writes:
    <dest>/main.pdf      only if a real PDF was retrieved
    <dest>/paper.json    bibliographic metadata + where the PDF came from
Prints one JSON line with the outcome. Exit code 0 = PDF saved, 2 = metadata
only (paywalled or blocked), 3 = DOI not found.

No e-mail address or other personal data is sent; only the DOI.
"""
import argparse
import json
import os
import re
import sys
import urllib.parse
import urllib.request

UA = "Mozilla/5.0 (compatible; research-review-fetcher/1.0)"


def get(url, accept=None, timeout=40):
    h = {"User-Agent": UA}
    if accept:
        h["Accept"] = accept
    req = urllib.request.Request(url, headers=h)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read(), r.headers.get("Content-Type", ""), r.geturl()


def get_json(url):
    try:
        b, _, _ = get(url, "application/json")
        return json.loads(b.decode("utf-8", "replace"))
    except Exception:
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--doi", required=True)
    ap.add_argument("--dest", required=True)
    a = ap.parse_args()
    doi = re.sub(r"^https?://(dx\.)?doi\.org/", "", a.doi.strip(), flags=re.I).rstrip(".")
    os.makedirs(a.dest, exist_ok=True)

    meta = {"doi": doi}
    cands = []
    oa = get_json("https://api.openalex.org/works/https://doi.org/" + urllib.parse.quote(doi, safe="/"))
    if oa:
        meta.update(
            title=oa.get("title"),
            year=oa.get("publication_year"),
            journal=((oa.get("primary_location") or {}).get("source") or {}).get("display_name"),
            authors=[x["author"]["display_name"] for x in oa.get("authorships", [])],
            type=oa.get("type"),
            openalex_id=oa.get("id"),
            oa_status=(oa.get("open_access") or {}).get("oa_status"),
            pmid=(oa.get("ids") or {}).get("pmid"),
            pmcid=(oa.get("ids") or {}).get("pmcid"),
        )
        rank = {"publishedVersion": 0, "acceptedVersion": 1, "submittedVersion": 2}
        locs = [l for l in (oa.get("locations") or []) if l and l.get("pdf_url")]
        locs.sort(key=lambda l: rank.get(l.get("version"), 3))
        if meta.get("pmcid"):
            pmc = meta["pmcid"].rstrip("/").split("/")[-1]
            cands.append((f"https://europepmc.org/backend/ptpmcrender.fcgi?accid={pmc}&blobtype=pdf", "publishedVersion"))
        for loc in locs:
            cands.append((loc["pdf_url"], loc.get("version") or "unknown"))
    else:
        cr = get_json("https://api.crossref.org/works/" + urllib.parse.quote(doi, safe="/"))
        if not cr:
            print(json.dumps({"doi": doi, "status": "doi_not_found"}))
            return 3
        m = cr["message"]
        meta.update(
            title=(m.get("title") or [""])[0],
            year=(m.get("issued", {}).get("date-parts") or [[None]])[0][0],
            journal=(m.get("container-title") or [""])[0],
            authors=[f"{x.get('given', '')} {x.get('family', '')}".strip() for x in m.get("author", [])],
            type=m.get("type"),
        )
    epmc = get_json(
        "https://www.ebi.ac.uk/europepmc/webservices/rest/search?format=json&resultType=lite&query=DOI:%22"
        + urllib.parse.quote(doi, safe="") + "%22"
    )
    for r in ((epmc or {}).get("resultList") or {}).get("result", []):
        if r.get("pmcid"):
            meta.setdefault("pmcid", r["pmcid"])
            cands.insert(0, (f"https://europepmc.org/backend/ptpmcrender.fcgi?accid={r['pmcid']}&blobtype=pdf", "publishedVersion"))
        if r.get("pmid"):
            meta.setdefault("pmid", r["pmid"])

    seen, tried, saved, version = set(), [], None, None
    for url, ver in cands:
        if url in seen:
            continue
        seen.add(url)
        try:
            b, ctype, final = get(url, "application/pdf,*/*")
            if b[:5] == b"%PDF-" and len(b) > 20000:
                with open(os.path.join(a.dest, "main.pdf"), "wb") as f:
                    f.write(b)
                saved, version = final, ver
                tried.append({"url": url, "result": "pdf", "bytes": len(b)})
                break
            tried.append({"url": url, "result": "not_pdf:" + ctype[:40]})
        except Exception as e:  # noqa: BLE001
            tried.append({"url": url, "result": "error:" + str(e)[:80]})

    meta["pdf_source"] = saved
    meta["pdf_version"] = version  # submittedVersion = preprint: replace with the version of record
    meta["pdf_attempts"] = tried
    meta["status"] = "have_pdf" if saved else "no_oa_pdf"
    with open(os.path.join(a.dest, "paper.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=1, ensure_ascii=False)
    print(json.dumps({"doi": doi, "status": meta["status"], "title": meta.get("title"),
                      "year": meta.get("year"), "journal": meta.get("journal"),
                      "oa_status": meta.get("oa_status"), "pdf_version": version,
                      "pdf_source": (saved or "")[:120]}, ensure_ascii=False))
    return 0 if saved else 2


if __name__ == "__main__":
    sys.exit(main())
