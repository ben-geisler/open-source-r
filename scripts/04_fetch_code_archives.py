"""Download code that is not on GitHub: Zenodo records and CRAN source packages.

Reads data/manifest/code_links.csv rows with host = zenodo | cran and writes
    studies/<folder>/repo/zenodo_<record id>/...
    studies/<folder>/repo/cran_<package>_<version>/...
plus a SOURCE.json in each directory (url, version/date, licence, files, sha256).
Archives are unpacked next to the downloaded file. Nothing is executed.

Run:   python -I scripts/04_fetch_code_archives.py
"""
import csv, hashlib, json, os, re, sys, tarfile, urllib.request, zipfile, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAN = os.path.join(ROOT, "data", "manifest")
UA = {"User-Agent": "research-review-fetcher/1.0"}


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
        return r.read(), r.geturl()


def unpack(path, dest):
    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as z:
            z.extractall(dest)
    elif tarfile.is_tarfile(path):
        with tarfile.open(path) as t:
            t.extractall(dest, filter="data")


def save(dest, name, data):
    os.makedirs(dest, exist_ok=True)
    p = os.path.join(dest, os.path.basename(name))
    with open(p, "wb") as f:
        f.write(data)
    return p, hashlib.sha256(data).hexdigest()


def main():
    folder = {r["covidence_id"]: r["folder"] for r in csv.DictReader(open(os.path.join(MAN, "records.csv"), encoding="utf-8", newline=""))}
    links = list(csv.DictReader(open(os.path.join(MAN, "code_links.csv"), encoding="utf-8", newline="")))
    for l in links:
        base = os.path.join(ROOT, "studies", folder[l["covidence_id"]], "repo")
        if l["host"] == "zenodo":
            url = l["url"]
            if "doi.org" in url:
                _, url = get(url)  # DOI -> record page
            rid = re.search(r"(\d{5,})", url.rstrip("/").split("/")[-1]).group(1)
            j = json.loads(get(f"https://zenodo.org/api/records/{rid}")[0])
            rid = str(j["id"])
            dest = os.path.join(base, f"zenodo_{rid}")
            files = []
            for f in j.get("files", []):
                data, _ = get(f["links"]["self"])
                p, h = save(dest, f["key"], data)
                files.append({"name": f["key"], "bytes": len(data), "sha256": h})
                unpack(p, os.path.join(dest, os.path.splitext(os.path.basename(p))[0] + "_unpacked"))
            m = j["metadata"]
            src = {"host": "zenodo", "record": rid, "doi": j.get("doi"), "conceptdoi": j.get("conceptdoi"),
                   "title": m.get("title"), "publication_date": m.get("publication_date"),
                   "version": m.get("version"), "license": (m.get("license") or {}).get("id"),
                   "related_identifiers": m.get("related_identifiers", []), "files": files,
                   "accessed": datetime.date.today().isoformat()}
        elif l["host"] == "cran":
            pkg = l["url"].rstrip("/").split("=")[-1].split("/")[-1]
            html = get(f"https://cran.r-project.org/web/packages/{pkg}/index.html")[0].decode("utf-8", "replace")
            tar = re.search(rf"({pkg}_[0-9.\-]+\.tar\.gz)", html).group(1)
            data, _ = get(f"https://cran.r-project.org/src/contrib/{tar}")
            dest = os.path.join(base, "cran_" + tar.replace(".tar.gz", ""))
            p, h = save(dest, tar, data)
            unpack(p, dest)
            src = {"host": "cran", "package": pkg, "tarball": tar, "sha256": h,
                   "accessed": datetime.date.today().isoformat()}
        else:
            continue
        json.dump(src, open(os.path.join(dest, "SOURCE.json"), "w", encoding="utf-8"), indent=1)
        print(l["covidence_id"], l["host"], os.path.relpath(dest, ROOT))


if __name__ == "__main__":
    sys.exit(main())
