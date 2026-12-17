"""Scripted repository items (no judgement, nothing executed).

Reads the primary code unit of every record (the same directory the AI
extractors get: extraction/tasks/<id>.json -> repo_unit.primary) and writes

    extraction/scripted/repo_metrics.json   full detail per record
    extraction/scripted/repo_metrics.csv    one row per record, flat

Covers codebook keys: repo_created, repo_last_commit, contributors, stars,
forks, packages, he_packages, data_idiom, performance, other_languages,
interface, declared_versions, dependency_health, license, environment,
workflow, tests_ci, documentation, releases_citation, anti_patterns,
fork_parent, commit, archive, size, structure (script part), paradigm (class
systems only), psa / seed_set / voi (script part of the script+ai items).

Run:   python -I scripts/20_repo_metrics.py            (uses the GitHub CLI and CRAN index; results cached)
"""
import csv, glob, json, os, re, subprocess, sys, urllib.request
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "data", "cache")
OUT = os.path.join(ROOT, "extraction", "scripted")
SKIP_DIRS = {".git", "renv", "packrat", "node_modules", ".Rproj.user", "__MACOSX"}
CODE_EXT = {".r", ".rmd", ".qmd", ".rnw"}
HE = ["heemod", "hesim", "dampack", "darthtools", "BCEA", "survHE", "flexsurv", "voi", "simmer"]
HE_MORE = ["survival", "flexsurvcure", "mstate", "msm", "rdecision", "descem", "WARDEN", "EVSI", "missingHE",
           "heRomod", "microsimulation", "SAVI", "ceaplot", "hero", "survminer", "IPDfromKM", "DES", "deSolve"]
BASE = set("base stats utils methods graphics grDevices datasets tools parallel compiler grid splines stats4 tcltk "
           "MASS lattice Matrix nlme survival boot class cluster codetools foreign KernSmooth mgcv nnet rpart spatial".split())
TIDY = {"tidyverse", "dplyr", "tidyr", "purrr", "tibble", "magrittr", "stringr", "readr", "forcats"}


def sh(args, cwd=None):
    p = subprocess.run(args, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return p.stdout.strip() if p.returncode == 0 else ""


def gh_json(path, cache_name):
    f = os.path.join(CACHE, "github_api", cache_name)
    if os.path.exists(f):
        return json.load(open(f, encoding="utf-8"))
    out = sh(["gh", "api", path])
    try:
        j = json.loads(out)
    except Exception:
        j = None
    os.makedirs(os.path.dirname(f), exist_ok=True)
    json.dump(j, open(f, "w", encoding="utf-8"))
    return j


def cran_sets():
    f = os.path.join(CACHE, "cran_index.json")
    if os.path.exists(f):
        j = json.load(open(f, encoding="utf-8"))
        return set(j["current"]), set(j["archived"])
    ua = {"User-Agent": "research-review-fetcher/1.0"}
    cur = urllib.request.urlopen(urllib.request.Request("https://cran.r-project.org/src/contrib/PACKAGES", headers=ua), timeout=120).read().decode("utf-8", "replace")
    current = sorted(set(re.findall(r"^Package: (\S+)", cur, re.M)))
    arch = urllib.request.urlopen(urllib.request.Request("https://cran.r-project.org/src/contrib/Archive/", headers=ua), timeout=120).read().decode("utf-8", "replace")
    archived = sorted(set(re.findall(r'href="([A-Za-z0-9.]+)/"', arch)))
    json.dump({"current": current, "archived": archived}, open(f, "w", encoding="utf-8"))
    return set(current), set(archived)


def walk(base):
    for dp, dn, fn in os.walk(base):
        dn[:] = [d for d in dn if d not in SKIP_DIRS]
        for f in fn:
            yield os.path.join(dp, f)


def unpack_archives(base, task):
    """Zip files inside a code unit are unpacked to data/cache/unpacked/<task>/ (the clone is left untouched)."""
    import zipfile
    out = []
    for z in [f for f in walk(base) if f.lower().endswith(".zip") and os.path.getsize(f) < 300e6]:
        dest = os.path.join(CACHE, "unpacked", task, os.path.splitext(os.path.relpath(z, base))[0])
        if not os.path.isdir(dest):
            try:
                with zipfile.ZipFile(z) as zf:
                    zf.extractall(dest)
            except Exception:
                continue
        out.append(dest)
    return out


def looks_like_r(path):
    """R code saved without an .R extension (plain text supplements, files without extension)."""
    if os.path.splitext(path)[1].lower() not in ("", ".txt") or os.path.getsize(path) > 1_500_000:
        return False
    if os.path.basename(path).lower().startswith(("readme", "license", "licence", "description", "namespace", "citation")):
        return False
    t = read(path)
    return len(re.findall(r"<-", t)) >= 5 and bool(re.search(r"\bfunction\s*\(|\blibrary\s*\(|\bc\s*\(", t))


def read(p, limit=3_000_000):
    try:
        if os.path.getsize(p) > limit:
            return ""
        return open(p, encoding="utf-8", errors="replace").read()
    except Exception:
        return ""


def r_code_lines(path, text):
    """Code lines of an R file, or the lines inside R chunks of an Rmd/qmd/Rnw document."""
    lines = text.splitlines()
    if path.lower().endswith(".r"):
        return lines
    out, inside = [], False
    for ln in lines:
        s = ln.strip()
        if re.match(r"^```+\s*\{\s*r\b", s, re.I) or re.match(r"^<<.*>>=\s*$", s):
            inside = True
            continue
        if inside and (s.startswith("```") or s == "@"):
            inside = False
            continue
        if inside:
            out.append(ln)
    return out


def strip_comment(ln):
    # good enough: cut at the first # that is not inside quotes
    q = None
    for i, ch in enumerate(ln):
        if q:
            if ch == q and ln[i - 1] != "\\":
                q = None
        elif ch in "\"'":
            q = ch
        elif ch == "#":
            return ln[:i]
    return ln


def licence_class(spdx, text):
    s = (spdx or "").lower()
    t = (text or "").lower()
    if any(k in s for k in ("gpl", "agpl", "lgpl", "mpl", "eupl")) or "gnu general public" in t or "gnu lesser" in t:
        return "copyleft"
    if s.startswith("cc") or "creative commons" in t:
        return "creative_commons"
    if any(k in s for k in ("mit", "apache", "bsd", "isc", "unlicense")) or "permission is hereby granted" in t or "apache license" in t:
        return "permissive"
    if "mit + file" in t or re.search(r"\bmit\b", t[:300]):
        return "permissive"
    return "none" if not (spdx or text) else "other"


def analyse(task):
    ru = task["repo_unit"]
    base = os.path.join(ROOT, ru["primary"])
    files = list(walk(base))
    unpacked = unpack_archives(base, task["task"])
    for d in unpacked:
        files += [f for f in walk(d) if not f.lower().endswith(".zip")]
    relfiles = [os.path.relpath(f, base).replace("\\", "/") for f in files]
    low = [f.lower() for f in relfiles]
    ext = Counter(os.path.splitext(f)[1].lower() for f in low)
    m = {"covidence_id": task["covidence_id"], "task": task["task"], "unit_id": ru["id"], "primary": ru["primary"]}

    # ---- git and GitHub
    is_git = os.path.isdir(os.path.join(base, ".git"))
    owner_repo = ru["id"].replace("__", "/", 1) if is_git else ""
    api = gh_json(f"repos/{owner_repo}", ru["id"] + ".json") if is_git else None
    if is_git:
        m["commit"] = sh(["git", "rev-parse", "HEAD"], base)
        m["repo_last_commit"] = sh(["git", "log", "-1", "--format=%cI"], base)[:10]
        first = sh(["git", "log", "--reverse", "--format=%cI"], base).splitlines()
        m["first_commit"] = first[0][:10] if first else ""
        m["n_commits"] = int(sh(["git", "rev-list", "--count", "HEAD"], base) or 0)
        m["contributors"] = len(set(sh(["git", "log", "--format=%aN"], base).splitlines()))
        m["commit_dates"] = [d[:10] for d in sh(["git", "log", "--format=%cI"], base).splitlines()]
    if api:
        m.update(repo_created=api["created_at"][:10], stars=api["stargazers_count"], forks=api["forks_count"],
                 fork_parent=(api.get("parent") or {}).get("full_name", "") if api.get("fork") else "",
                 github_archived=api.get("archived", False), default_branch=api.get("default_branch", ""))
        tags = gh_json(f"repos/{owner_repo}/tags?per_page=100", ru["id"] + "__tags.json") or []
        rels = gh_json(f"repos/{owner_repo}/releases?per_page=100", ru["id"] + "__releases.json") or []
        m["n_tags"], m["n_releases"] = len(tags), len(rels)
    else:
        srcj = os.path.join(base, "SOURCE.json")
        if os.path.exists(srcj):
            s = json.load(open(srcj, encoding="utf-8"))
            m["repo_created"] = s.get("publication_date", "")
            m["archive_doi"] = s.get("doi", "")

    # ---- code text
    code_files = [f for f in files if os.path.splitext(f)[1].lower() in CODE_EXT]
    r_like = [f for f in files if f not in code_files and looks_like_r(f)]
    code_files += r_like
    m["notes"] = ([f"{len(unpacked)} zip archive(s) unpacked for analysis"] if unpacked else []) + \
                 ([f"{len(r_like)} file(s) without .R extension treated as R code"] if r_like else [])
    doc_code = []
    for d in ru.get("document_texts", []):      # code printed inside Word/PDF supplements
        doc_code.append((d, read(os.path.join(ROOT, d))))
    lines_all, n_code, n_comment, n_blank = [], 0, 0, 0
    per_file = {}
    for f in code_files:
        ls = read(f).splitlines() if f in r_like else r_code_lines(f, read(f))
        per_file[os.path.relpath(f, base).replace("\\", "/")] = len(ls)
        for ln in ls:
            s = ln.strip()
            if not s:
                n_blank += 1
            elif s.startswith("#"):
                n_comment += 1
            else:
                n_code += 1
                lines_all.append(strip_comment(ln))
    # file list for the R-side metrics (scripts/21_r_metrics.R): R files as they are, chunks of Rmd/qmd as extracted R
    rlist = []
    chunk_dir = os.path.join(CACHE, "r_chunks", task["task"])
    for i, f in enumerate(code_files):
        if f.lower().endswith(".r") or f in r_like:
            rlist.append(f)
        else:
            ls = r_code_lines(f, read(f))
            if ls:
                os.makedirs(chunk_dir, exist_ok=True)
                cf = os.path.join(chunk_dir, f"{i:04d}_" + re.sub(r"[^A-Za-z0-9.]+", "_", os.path.basename(f)) + ".R")
                open(cf, "w", encoding="utf-8").write("\n".join(ls) + "\n")
                rlist.append(cf)
    m["r_code_files"] = [os.path.relpath(p, ROOT).replace("\\", "/") for p in rlist]   # relative to the repository root; 21_r_metrics.R runs from there
    code_in_documents_only = not code_files and bool(doc_code)
    if code_in_documents_only:
        for _, t in doc_code:
            for ln in t.splitlines():
                if ln.strip().startswith("#"):
                    n_comment += 1
                elif ln.strip() and not ln.strip().startswith("====="):
                    n_code += 1            # upper bound: the document also holds prose
                    lines_all.append(strip_comment(ln))
    code = "\n".join(lines_all)
    m["size"] = {"r_files": sum(1 for f in code_files if f.lower().endswith(".r") or f in r_like),
                 "rmd_qmd_files": sum(1 for f in code_files if not f.lower().endswith(".r") and f not in r_like),
                 "code_lines": n_code, "comment_lines": n_comment,
                 "comment_ratio": round(n_comment / (n_code + n_comment), 3) if n_code + n_comment else None,
                 "code_in_documents_only": code_in_documents_only}

    # ---- packages
    pk = Counter()
    for mm in re.finditer(r"\b(?:library|require|requireNamespace|loadNamespace)\s*\(\s*['\"]?([A-Za-z][A-Za-z0-9.]+)", code):
        pk[mm.group(1)] += 1
    for mm in re.finditer(r"\b([A-Za-z][A-Za-z0-9.]+):::?[A-Za-z_.]", code):
        pk[mm.group(1)] += 1
    for mm in re.finditer(r"p_load\s*\(([^)]*)\)", code):
        for name in re.findall(r"[A-Za-z][A-Za-z0-9.]+", mm.group(1)):
            if name not in ("character", "only", "TRUE", "FALSE", "install", "update"):
                pk[name] += 1
    desc = read(os.path.join(base, "DESCRIPTION"))
    desc_pkgs = []
    if desc:
        for field in ("Imports", "Depends", "LinkingTo", "Suggests"):
            mm = re.search(rf"^{field}:(.*?)(?=^\S|\Z)", desc, re.M | re.S)
            if mm:
                for name in re.findall(r"([A-Za-z][A-Za-z0-9.]+)\s*(?:\([^)]*\))?\s*(?:,|$)", mm.group(1), re.M):
                    if name != "R":
                        desc_pkgs.append((field, name))
        for field, name in desc_pkgs:
            if field != "Suggests":
                pk[name] += 1
    lock = read(os.path.join(base, "renv.lock"))
    lock_pkgs = []
    if lock:
        try:
            lock_pkgs = sorted(json.loads(lock).get("Packages", {}).keys())
        except Exception:
            pass
    pk.pop("R", None)
    packages = sorted(pk, key=str.lower)
    m["packages"] = packages
    m["packages_suggested"] = sorted({n for f, n in desc_pkgs if f == "Suggests"})
    m["he_packages"] = [p for p in HE if p.lower() in {x.lower() for x in packages}]
    m["he_packages_other"] = [p for p in HE_MORE if p.lower() in {x.lower() for x in packages} and p not in ("survival",)]
    cur, arch = cran_sets()
    nonbase = [p for p in packages if p not in BASE]
    m["dependency_health"] = {"archived_from_cran": sorted(p for p in nonbase if p not in cur and p in arch),
                              "never_on_cran": sorted(p for p in nonbase if p not in cur and p not in arch)}

    # ---- idioms and tooling
    tidy = len(re.findall(r"%>%|\|>", code)) + len(re.findall(r"\b(?:mutate|filter|select|group_by|summari[sz]e|left_join|pivot_longer|pivot_wider|map_dfr|map_dbl)\s*\(", code))
    dt = len(re.findall(r"\bdata\.table\s*\(|:=|\bfread\s*\(|\bsetDT\s*\(|\.SD\b|\bsetkey\s*\(", code))
    basec = len(re.findall(r"\b(?:apply|lapply|sapply|vapply|mapply|merge|aggregate|subset|rbind|cbind|matrix|array)\s*\(|\bfor\s*\(", code))
    tot = tidy + dt + basec
    if tot == 0:
        idiom = "not_applicable"
    else:
        shares = {"tidyverse": tidy / tot, "data_table": dt / tot, "base_r": basec / tot}
        big = [k for k, v in shares.items() if v >= 0.2]
        idiom = "mixed" if len(big) > 1 else max(shares, key=shares.get)
    m["data_idiom"] = idiom
    m["data_idiom_counts"] = {"tidyverse": tidy, "data_table": dt, "base_r": basec}
    pl = {p.lower() for p in packages}
    perf = [k for k, cond in (("rcpp", "rcpp" in pl or "rcpparmadillo" in pl or any(f.endswith(".cpp") for f in low) and "Rcpp" in " ".join(read(f, 200000) for f in files if f.lower().endswith(".cpp"))[:2_000_000]),
                              ("parallel", "parallel" in pl or "doparallel" in pl or "snow" in pl or "snowfall" in pl),
                              ("future", bool(pl & {"future", "furrr", "future.apply", "dofuture"})),
                              ("foreach", "foreach" in pl)) if cond]
    m["performance"] = perf or ["none"]
    other = []
    if ext[".xlsx"] + ext[".xls"] + ext[".xlsm"] or pl & {"readxl", "openxlsx", "xlsx", "writexl"}:
        other.append("excel_inputs")
    if ext[".cpp"] + ext[".c"] + ext[".h"] + ext[".hpp"]:
        other.append("cpp")
    if ext[".stan"] + ext[".bug"] + ext[".jags"] or pl & {"rstan", "rjags", "r2jags", "cmdstanr", "r2openbugs", "brms", "runjags", "nimble"}:
        other.append("stan_or_jags")
    if ext[".py"] + ext[".ipynb"] or "reticulate" in pl:
        other.append("python")
    if ext[".jl"]:
        other.append("julia")
    for e2, name in ((".sas", "sas"), (".do", "stata"), (".m", "matlab"), (".js", "javascript")):
        if ext[e2]:
            other.append(name)
    m["other_languages"] = other or ["none"]
    iface = []
    if "shiny" in pl or any(os.path.basename(f) in ("app.r", "ui.r", "server.r") for f in low):
        iface.append("shiny")
    if ext[".rmd"] + ext[".qmd"]:
        iface.append("rmarkdown_or_quarto")
    m["interface"] = iface or ["none"]

    # ---- versions, environment, workflow, tests, docs, releases
    readme_path = next((f for f in files if os.path.basename(f).lower().startswith("readme") and os.path.dirname(f) == base), None)
    readme = read(readme_path) if readme_path else ""
    m["has_readme"] = bool(readme_path)
    r_ver = bool(re.search(r"Depends:.*\bR\s*\(", desc, re.S)) or bool(re.search(r"\bR (?:version )?\d\.\d", readme)) or bool(lock)
    pkg_ver = bool(lock) or bool(re.search(r"\(\s*[>=]=?\s*\d", re.sub(r"\bR\s*\([^)]*\)", "", desc))) or any("sessioninfo" in f for f in low) \
        or bool(re.search(r"sessionInfo\(\)|session_info\(\)", code))
    m["declared_versions"] = "r_and_packages" if r_ver and pkg_ver else "r_only" if r_ver else "packages_only" if pkg_ver else "none"
    env = [k for k, c in (("renv_lockfile", bool(lock)), ("description", bool(desc)),
                          ("docker", any(os.path.basename(f) in ("dockerfile", "docker-compose.yml") for f in low))) if c]
    m["environment"] = env or ["none"]
    wf = [k for k, c in (("targets", any(os.path.basename(f) == "_targets.r" for f in low) or "targets" in pl),
                         ("make", any(os.path.basename(f) in ("makefile", "gnumakefile") for f in low))) if c]
    m["workflow"] = wf or ["none"]
    tc = [k for k, c in (("testthat", any("tests/testthat" in f for f in low) or "testthat" in pl),
                         ("tinytest", any("inst/tinytest" in f for f in low) or "tinytest" in pl),
                         ("github_actions", any(f.startswith(".github/workflows/") for f in low)),
                         ("other_ci", any(os.path.basename(f) in (".travis.yml", ".gitlab-ci.yml", "appveyor.yml", "azure-pipelines.yml") or f.startswith(".circleci/") for f in low))) if c]
    m["tests_ci"] = tc or ["none"]
    docs = [k for k, c in (("roxygen", "RoxygenNote" in desc or bool(re.search(r"^\s*#'\s*@(param|return|export)", "\n".join(read(f, 400000) for f in code_files[:400]), re.M))),
                           ("vignette", any(f.startswith("vignettes/") for f in low))) if c]
    m["documentation"] = docs or ["none"]
    relc = [k for k, c in (("tags", m.get("n_tags", 0) > 0), ("releases", m.get("n_releases", 0) > 0),
                           ("citation_cff", any(os.path.basename(f) == "citation.cff" for f in low)),
                           ("codemeta", any(os.path.basename(f) == "codemeta.json" for f in low)),
                           ("r_citation_file", any(f in ("inst/citation", "citation") for f in low))) if c]
    m["releases_citation"] = relc or ["none"]
    lic_file = next((f for f in files if re.match(r"^(licen[sc]e|copying)(\.|$)", os.path.basename(f).lower()) and os.path.dirname(f) == base), None)
    lic_text = read(lic_file, 200000) if lic_file else ""
    desc_lic = (re.search(r"^License:\s*(.+)$", desc, re.M) or [None, ""])[1] if desc else ""
    spdx = ((api or {}).get("license") or {}).get("spdx_id") or ""
    if spdx == "NOASSERTION":
        spdx = ""
    m["license_spdx"] = spdx or desc_lic
    m["license"] = licence_class(spdx or desc_lic, lic_text or desc_lic)
    zen = re.findall(r"10\.5281/zenodo\.\d+", readme + read(os.path.join(base, ".zenodo.json")) + read(os.path.join(base, "CITATION.cff")))
    m["archive"] = (["zenodo_doi"] if zen or m.get("archive_doi", "").startswith("10.5281") else []) or ["none"]
    m["zenodo_dois"] = sorted(set(zen))

    # ---- anti-patterns (outside comments)
    ap = {"setwd": len(re.findall(r"\bsetwd\s*\(", code)),
          "absolute_paths": len(re.findall(r"""["'](?:[A-Za-z]:[\\/]|/Users/|/home/|~/|\\\\)[^"']*["']""", code)),
          "rm_list_ls": len(re.findall(r"\brm\s*\(\s*list\s*=\s*ls\s*\(", code)),
          "install_packages": len(re.findall(r"\binstall\.packages\s*\(|\binstall_github\s*\(", code))}
    m["anti_patterns_counts"] = ap
    m["anti_patterns"] = [k for k, v in ap.items() if v] or ["none"]

    # ---- structure and class systems
    n_r = m["size"]["r_files"]
    n_doc = m["size"]["rmd_qmd_files"]
    if desc and any(f.startswith("r/") for f in low):
        structure = "package"
    elif "targets" in wf or "make" in wf:
        structure = "pipeline"
    elif n_doc and sum(v for k, v in per_file.items() if not k.lower().endswith(".r")) > sum(v for k, v in per_file.items() if k.lower().endswith(".r")):
        structure = "quarto_or_rmarkdown"
    elif n_r + n_doc <= 1:
        structure = "single_script"
    else:
        structure = "several_scripts"
    m["structure_script"] = structure
    m["class_systems"] = [k for k, pat in (("R6", r"\bR6Class\s*\("), ("S4", r"\bsetClass\s*\(|\bsetGeneric\s*\("),
                                           ("RC", r"\bsetRefClass\s*\("), ("S3", r"\bUseMethod\s*\(")) if re.search(pat, code)]

    # ---- script part of the script+ai items
    samp = len(re.findall(r"\b(?:rnorm|rbeta|rgamma|rlnorm|runif|rdirichlet|rbinom|rtriangle|rweibull|mvrnorm|rmvnorm|rtruncnorm)\s*\(", code))
    m["psa_script"] = {"sampling_calls": samp,
                       "mentions_psa": bool(re.search(r"\bpsa\b|probabilistic", code, re.I)),
                       "iteration_candidates": sorted(set(re.findall(r"\b(?:n_?sims?|n\.sims?|n_?psa|n_?iter(?:ations)?|nsamples?|n_?samp(?:les)?|n_?runs?)\s*(?:<-|=)\s*(\d[\d_e+]*)", code, re.I)))[:8]}
    m["seed_set_script"] = "yes" if re.search(r"\bset\.seed\s*\(", code) else "no"
    voi = [k for k, pat in (("evpi", r"\bevpi\b"), ("evppi", r"\bevppi\b"), ("evsi", r"\bevsi\b")) if re.search(pat, code, re.I)]
    m["voi_script"] = voi or ["none"]
    m["darth_markers"] = len(re.findall(r"\b(?:v_names_states|v_n\b|m_M\b|a_P\b|m_P\b|l_params_all|n_cycles|v_dwc|v_dwe|n_states|v_names_str|gen_wcc|darthtools)\b", code))
    m["heemod_markers"] = len(re.findall(r"\b(?:define_transition|define_strategy|define_state|run_model|define_parameters)\s*\(", code))
    m["hesim_markers"] = len(re.findall(r"\b(?:hesim_data|create_IndivCtstmTrans|create_CohortDtstm|create_PsmCurves|define_model|tparams_transprobs)\s*\(", code))
    return m


def main():
    os.makedirs(OUT, exist_ok=True)
    res = []
    for tf in sorted(glob.glob(os.path.join(ROOT, "extraction", "tasks", "*.json"))):
        t = json.load(open(tf, encoding="utf-8"))
        if "_p" in t["task"] or not t["repo_unit"]:
            continue
        try:
            res.append(analyse(t))
        except Exception as e:  # noqa: BLE001
            res.append({"covidence_id": t["covidence_id"], "task": t["task"], "error": repr(e)[:200]})
            print("ERROR", t["task"], repr(e)[:200])
    json.dump(res, open(os.path.join(OUT, "repo_metrics.json"), "w", encoding="utf-8"), indent=1)
    flat = []
    for m in res:
        row = {}
        for k, v in m.items():
            if k in ("commit_dates", "r_code_files"):
                continue
            if isinstance(v, dict):
                for k2, v2 in v.items():
                    row[f"{k}.{k2}"] = "; ".join(map(str, v2)) if isinstance(v2, list) else v2
            elif isinstance(v, list):
                row[k] = "; ".join(map(str, v))
            else:
                row[k] = v
        flat.append(row)
    cols = []
    for r in flat:
        for k in r:
            if k not in cols:
                cols.append(k)
    with open(os.path.join(OUT, "repo_metrics.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(flat)
    print(len(res), "code units;", sum("error" in m for m in res), "errors")


if __name__ == "__main__":
    sys.exit(main())
