"""Clone every GitHub repository listed in data/manifest/code_links.csv.

Each repo goes to studies/<folder>/repo/<owner>__<name>/ with full commit
history but only the blobs of the checked-out commit (--filter=blob:none).
The analysed commit hash and access date are written to
data/manifest/repo_snapshots.csv (extraction item 54).

Run:   python -I scripts/02_clone_repos.py
Re-running skips repos that are already cloned.
"""
import csv
import datetime
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAN = os.path.join(ROOT, "data", "manifest")


def git(args, cwd=None):
    return subprocess.run(
        ["git", "-c", "core.longpaths=true", "-c", "core.autocrlf=false", *args],
        cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace",
    )


def main():
    with open(os.path.join(MAN, "records.csv"), encoding="utf-8", newline="") as f:
        folder = {r["covidence_id"]: r["folder"] for r in csv.DictReader(f)}
    with open(os.path.join(MAN, "code_links.csv"), encoding="utf-8", newline="") as f:
        links = [r for r in csv.DictReader(f) if r["host"] == "github" and r["url"]]

    out = []
    for r in links:
        owner, name = r["url"].rstrip("/").removesuffix(".git").split("/")[-2:]
        dest = os.path.join(ROOT, "studies", folder[r["covidence_id"]], "repo", f"{owner}__{name}")
        row = {"covidence_id": r["covidence_id"], "role": r["role"], "repo": f"{owner}/{name}",
               "path": os.path.relpath(dest, ROOT).replace("\\", "/")}
        if not os.path.isdir(os.path.join(dest, ".git")):
            p = git(["clone", "--filter=blob:none", "--no-tags", f"https://github.com/{owner}/{name}.git", dest])
            if p.returncode != 0:
                row.update(status="clone_failed", error=p.stderr.strip().splitlines()[-1][:200] if p.stderr.strip() else "")
                out.append(row)
                print("FAIL", row["repo"], row["error"], flush=True)
                continue
        head = git(["rev-parse", "HEAD"], dest).stdout.strip()
        date = git(["log", "-1", "--format=%cI"], dest).stdout.strip()
        n = git(["rev-list", "--count", "HEAD"], dest).stdout.strip()
        first = git(["log", "--reverse", "--format=%cI"], dest).stdout.strip().splitlines()
        branch = git(["rev-parse", "--abbrev-ref", "HEAD"], dest).stdout.strip()
        row.update(status="ok", commit=head, branch=branch, last_commit_date=date,
                   first_commit_date=first[0] if first else "", n_commits=n,
                   accessed=datetime.date.today().isoformat(), error="")
        out.append(row)
        print("ok  ", row["repo"], head[:10], n, "commits", flush=True)

    fields = ["covidence_id", "role", "repo", "path", "status", "commit", "branch",
              "first_commit_date", "last_commit_date", "n_commits", "accessed", "error"]
    with open(os.path.join(MAN, "repo_snapshots.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for row in out:
            w.writerow({k: row.get(k, "") for k in fields})
    print(sum(r["status"] == "ok" for r in out), "ok of", len(out))


if __name__ == "__main__":
    sys.exit(main())
