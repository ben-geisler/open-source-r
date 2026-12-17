"""Build the JSON the website is generated from.

Reads only committed, non-copyrighted data (manifests, codebook, extraction
values, scripted metrics) and writes

    site/src/data/models.json      one light row per record for the catalogue
    site/src/data/details.json     everything shown on a model page, keyed by Covidence number
    site/src/data/codebook.json    fields with labels, exhibits, levels and rules
    site/src/data/corpus.json      aggregates for the charts and the methods page

Run:   uv run --no-project --with pyyaml --with openpyxl python -I scripts/30_build_site_data.py
"""
import csv, json, os, re, sys
from collections import Counter, defaultdict
import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAN = os.path.join(ROOT, "data", "manifest")
EXT = os.path.join(ROOT, "extraction")
OUT = os.path.join(ROOT, "site", "src", "data")


def rows(path):
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8", newline="") as f:
        # a Windows checkout turns line breaks inside quoted fields into CRLF; keep the output the same everywhere
        return [{k: v.replace("\r\n", "\n") if isinstance(v, str) else v for k, v in r.items()} for r in csv.DictReader(f)]


def jload(path, default):
    return json.load(open(path, encoding="utf-8")) if os.path.exists(path) else default


def surname(name):
    name = re.sub(r"\s+(Jr\.?|III|II)$", "", (name or "").strip())
    parts = name.split()
    if not parts:
        return ""
    if len(parts) >= 2 and parts[-2].lower() in ("van", "de", "der", "den", "von", "di", "da", "le", "la", "ten"):
        return " ".join(parts[-2:])
    return parts[-1]


def val(v):
    try:
        return json.loads(v)
    except Exception:
        return v


def main():
    os.makedirs(OUT, exist_ok=True)
    recs = rows(os.path.join(MAN, "records.csv"))
    plinks, clinks = rows(os.path.join(MAN, "paper_links.csv")), rows(os.path.join(MAN, "code_links.csv"))
    queries, merges = rows(os.path.join(MAN, "queries.csv")), rows(os.path.join(MAN, "merges.csv"))
    snaps = rows(os.path.join(MAN, "repo_snapshots.csv"))
    pmeta = {(r["covidence_id"], r["paper_no"]): r for r in rows(os.path.join(EXT, "scripted", "paper_metadata.csv"))}
    rlinks = {r["covidence_id"]: r for r in rows(os.path.join(EXT, "scripted", "record_links.csv"))}
    rmet = {m["covidence_id"]: m for m in jload(os.path.join(EXT, "scripted", "repo_metrics.json"), [])}
    rmetR = {r["covidence_id"]: r for r in rows(os.path.join(EXT, "scripted", "r_metrics.csv"))}
    tmpl = {r["covidence_id"]: r for r in rows(os.path.join(EXT, "scripted", "template_origin.csv"))}
    sim = rows(os.path.join(EXT, "scripted", "code_similarity_pairs.csv"))
    values = rows(os.path.join(EXT, "values.csv"))
    cb = yaml.safe_load(open(os.path.join(EXT, "codebook.yaml"), encoding="utf-8"))

    # ---- codebook with exhibit names from the item sheet
    exhibits = {}
    try:
        import openpyxl
        ws = openpyxl.load_workbook(os.path.join(ROOT, "data", "raw", "extraction_items.xlsx")).active
        for r in ws.iter_rows(min_row=2, values_only=True):
            if r[0]:
                exhibits[int(r[0])] = {"exhibit": r[1], "item": r[2], "definition": r[3]}
    except Exception:
        pass
    fields = []
    for f in cb["fields"]:
        ex = exhibits.get(f["item"], {})
        fields.append({"key": f["key"], "item": f["item"], "label": f.get("label", f["key"]),
                       "exhibit": ex.get("exhibit", ""), "item_name": ex.get("item", ""),
                       "unit": f["unit"] if isinstance(f["unit"], list) else [f["unit"]], "route": f["route"], "type": f["type"],
                       "levels": [str(l) for l in f.get("levels", [])], "rule": " ".join(str(f.get("rule", "")).split())})
    json.dump({"version": cb["version"], "conventions": " ".join(cb.get("conventions", "").split()), "fields": fields},
              open(os.path.join(OUT, "codebook.json"), "w", encoding="utf-8"), indent=0, ensure_ascii=False)

    income = rows(os.path.join(EXT, "scripted", "income_groups.csv"))
    vby = defaultdict(lambda: defaultdict(dict))        # cid -> (unit, unit_id) -> key -> value record
    for v in values:
        vby[v["covidence_id"]][(v["unit"], v["unit_id"])][v["key"]] = {
            "value": val(v["value"]), "quote": v.get("quote", ""), "location": v.get("location", ""),
            "note": v.get("note", ""), "status": v.get("status", "")}

    for g in income:
        if g["value"]:
            vby[g["covidence_id"]][("paper", g["unit_id"])][g["key"]] = {
                "value": g["value"], "quote": "", "location": "", "status": "computed",
                "note": ("World Bank classification as of December 2026 for " + g["country"] + ". " + g["note"]).strip()}
    models, details = [], {}
    for r in sorted(recs, key=lambda r: int(r["covidence_id"])):
        cid = r["covidence_id"]
        papers = []
        for l in sorted([l for l in plinks if l["covidence_id"] == cid], key=lambda l: int(l["paper_no"])):
            m = pmeta.get((cid, l["paper_no"]), {})
            pid = os.path.basename(l["dir"]) if l["dir"] else ""
            papers.append({"no": int(l["paper_no"]), "id": pid, "role": l["role"], "doi": l["doi"],
                           "title": m.get("title") or l["citation"], "first_author": surname(m.get("first_author", "")),
                           "year": m.get("year", ""), "journal": m.get("journal", ""), "n_authors": m.get("n_authors", ""),
                           "date": m.get("publication_date", ""), "oa": m.get("oa_status", ""), "cited_by": m.get("cited_by_count", ""),
                           "have_text": bool(l["file"]), "version": l["pdf_version"], "status": l["status"],
                           "fields": vby[cid].get(("paper", pid), {})})
        code = []
        for l in [l for l in clinks if l["covidence_id"] == cid]:
            repo = "/".join(l["url"].rstrip("/").removesuffix(".git").split("/")[-2:]) if "github.com" in l["url"] else ""
            s = next((s for s in snaps if s["repo"].lower() == repo.lower() and s["status"] == "ok"), None) if repo else None
            code.append({"role": l["role"], "host": l["host"], "url": l["url"], "repo": repo, "status": l["status"],
                         "commit": s["commit"] if s else "", "accessed": s["accessed"] if s else "", "comment": l["comment"]})
        m, mr, rl = rmet.get(cid, {}), rmetR.get(cid, {}), rlinks.get(cid, {})
        p1 = papers[0] if papers else {}
        prim = next((c for c in code if c["role"] == "primary"), code[0] if code else {})
        if r["record_type"] == "repo" and prim.get("repo"):
            label = prim["repo"].split("/")[-1]
        else:
            # the year the review team records for the paper (issue year), not the online-first year
            label = f"{p1.get('first_author') or r['study_label'].split()[0]} {r['year'] or p1.get('year')}".strip()
        title = p1.get("title") or r["title"]
        repo_fields = next((f for (u, _), f in vby[cid].items() if u == "repo"), {})
        pf = p1.get("fields", {})
        def g(d, k):
            x = d.get(k, {}).get("value", "")
            return "; ".join(map(str, x)) if isinstance(x, list) else ("" if x is None else str(x))
        readme = sum(1 for k in ("readme_purpose", "readme_install", "readme_run", "readme_inputs", "readme_outputs", "readme_citation")
                     if repo_fields.get(k, {}).get("value") is True)
        size = m.get("size", {})
        row = {"id": cid, "label": label, "title": title, "cls": r["record_class"], "type": r["record_type"],
               "year": (r["year"] if r["record_type"] != "repo" else "") or p1.get("year") or r["year"], "journal": p1.get("journal", "") or r["journal"],
               "n_papers": len(papers), "host": prim.get("host", ""), "repo": prim.get("repo", ""), "code_url": prim.get("url", ""),
               "model_type": g(repo_fields, "model_type") or g(pf, "model_type"), "disease": g(pf, "disease_area"),
               "intervention": g(pf, "intervention_type"), "setting": g(pf, "setting_country"), "analysis": g(pf, "analysis_type"),
               "perspective": g(pf, "perspective"), "outcome": g(pf, "outcome_measure"),
               "license": m.get("license", ""), "stars": m.get("stars", ""), "forks": m.get("forks", ""),
               "last_commit": m.get("repo_last_commit", ""), "created": m.get("repo_created", ""),
               "published": rl.get("first_publication_date", ""), "commits_after": rl.get("commits_after_publication", ""),
               "loc": size.get("code_lines", ""), "structure": m.get("structure_script", ""),
               "he_packages": m.get("he_packages", []), "n_packages": len(m.get("packages", [])),
               "tests": [t for t in m.get("tests_ci", []) if t != "none"], "env": [t for t in m.get("environment", []) if t != "none"],
               "anti": [t for t in m.get("anti_patterns", []) if t != "none"],
               "versions": m.get("declared_versions", ""), "docs": [t for t in m.get("documentation", []) if t != "none"],
               "archive": [t for t in m.get("archive", []) if t != "none"], "has_code": bool(m),
               "psa": g(repo_fields, "psa"), "voi": g(repo_fields, "voi"), "input_data": g(repo_fields, "input_data"),
               "readme": readme if repo_fields else "", "seed": g(repo_fields, "seed_set") or m.get("seed_set_script", ""),
               "max_cc": mr.get("max_cyclocomp", ""), "lint": mr.get("lint_per_100", ""),
               "template": tmpl.get(cid, {}).get("template_origin_script", ""), "group": rl.get("author_group", ""),
               "paper_links_repo": rl.get("paper_links_repo", ""), "repo_cites_paper": rl.get("repo_cites_paper", ""),
               "n_queries": sum(1 for q in queries if q["covidence_id"] == cid),
               "has_values": bool(repo_fields or pf)}
        models.append(row)
        scripted = {}
        if m:
            scripted = {k: m.get(k) for k in ("commit", "repo_created", "repo_last_commit", "first_commit", "n_commits", "contributors",
                                              "stars", "forks", "fork_parent", "packages", "he_packages", "he_packages_other",
                                              "dependency_health", "data_idiom", "performance", "other_languages", "interface",
                                              "declared_versions", "environment", "workflow", "tests_ci", "documentation",
                                              "releases_citation", "license", "license_spdx", "archive", "zenodo_dois",
                                              "anti_patterns_counts", "structure_script", "class_systems", "size", "notes",
                                              "psa_script", "seed_set_script", "voi_script") if k in m}
            scripted["r_metrics"] = {k: mr.get(k, "") for k in ("n_functions", "function_line_share", "max_cyclocomp", "median_cyclocomp",
                                                                "naming", "naming_counts", "lint_per_100", "top_lints", "parse_failures")} if mr else {}
            scripted["template"] = tmpl.get(cid, {})
            scripted["links"] = rl
        # values that are computed by script, keyed like the codebook
        comp = {}
        def put(k, v, note=""):
            if v not in ("", None, [], {}):
                comp[k] = {"value": v, "status": "computed", "note": note, "quote": "", "location": ""}
        if m:
            put("repo_created", m.get("repo_created")); put("repo_last_commit", m.get("repo_last_commit"))
            put("commits_after_publication", rl.get("commits_after_publication"), f"first paper published {rl.get('first_publication_date', '')}; {m.get('n_commits', '')} commits in total")
            put("contributors", m.get("contributors")); put("stars", m.get("stars")); put("forks", m.get("forks"))
            put("packages", m.get("packages")); put("he_packages", m.get("he_packages") or ["none"], ("also: " + ", ".join(m["he_packages_other"])) if m.get("he_packages_other") else "")
            put("data_idiom", m.get("data_idiom"), "; ".join(f"{k} {v}" for k, v in m.get("data_idiom_counts", {}).items()))
            for k in ("performance", "other_languages", "interface", "declared_versions", "environment", "workflow", "tests_ci", "documentation", "releases_citation", "archive"):
                put(k, m.get(k))
            dh = m.get("dependency_health", {})
            put("dependency_health", (["archived: " + x for x in dh.get("archived_from_cran", [])] + ["not on CRAN: " + x for x in dh.get("never_on_cran", [])]) or ["none"])
            put("license", m.get("license"), m.get("license_spdx", ""))
            put("anti_patterns", m.get("anti_patterns"), "; ".join(f"{k} {v}" for k, v in m.get("anti_patterns_counts", {}).items() if v))
            put("fork_parent", m.get("fork_parent") or "none")
            put("commit", m.get("commit"), "accessed 16 December 2026")
            put("size", f"{size.get('r_files', 0)} R files, {size.get('rmd_qmd_files', 0)} Rmd/qmd, {size.get('code_lines', 0)} code lines, comment ratio {size.get('comment_ratio')}", "; ".join(m.get("notes", [])))
            put("structure", m.get("structure_script")); put("seed_set", m.get("seed_set_script"))
            put("voi", m.get("voi_script")); put("psa", "yes" if m.get("psa_script", {}).get("sampling_calls", 0) > 3 and m.get("psa_script", {}).get("mentions_psa") else "no",
                                                   f"{m.get('psa_script', {}).get('sampling_calls', 0)} sampling calls")
            if mr:
                put("function_use", f"{mr.get('n_functions')} functions; {mr.get('function_line_share')} of code lines inside functions")
                put("complexity", mr.get("max_cyclocomp"), f"median {mr.get('median_cyclocomp')}")
                put("naming", mr.get("naming"), mr.get("naming_counts", "")); put("lint_density", mr.get("lint_per_100"), mr.get("top_lints", ""))
            tt = tmpl.get(cid, {})
            put("template_origin", tt.get("template_origin_script"), f"DARTH containment {tt.get('darth_containment', '')}; DARTH markers per 100 lines {tt.get('darth_markers_per_100_lines', '')}")
            put("link_integrity", [k for k in ("paper_links_repo", "repo_cites_paper", "link_resolves") if str(rl.get(k)) == "True"] or ["none"])
            put("later_reuse", f"{m.get('forks', 0) or 0} forks; first paper cited {rl.get('cited_by_count_first_paper', '')} times (OpenAlex)")
        put("recurring_group", rl.get("author_group") or "none")
        put("n_authors", p1.get("n_authors")); put("citation", f"{p1.get('first_author', '')} {p1.get('year', '')}. {p1.get('journal', '')}. doi:{p1.get('doi', '')}" if p1 else "")
        details[cid] = {"id": cid, "label": label, "title": title, "cls": r["record_class"], "type": r["record_type"], "computed": comp,
                        "tags": r["tags"], "merged": [x for x in r["merged_covidence_ids"].split(";") if x],
                        "merge_reasons": [mm["reason"] for mm in merges if mm["into_id"] == cid],
                        "papers": papers, "code": code, "repo_unit": m.get("unit_id", ""), "repo_fields": repo_fields,
                        "scripted": scripted, "queries": [q for q in queries if q["covidence_id"] == cid],
                        "similar": sorted([{"other": (s["b"] if s["a"] == cid else s["a"]), "jaccard": float(s["jaccard"]),
                                            "containment": float(s["containment"])} for s in sim if cid in (s["a"], s["b"])],
                                          key=lambda x: -x["containment"])[:6]}
    # two records with the same label get a letter, in Covidence order: "Alarid-Escudero 2023a", "... 2023b"
    seen_labels = Counter(m["label"] for m in models)
    nth = Counter()
    for m in models:
        if seen_labels[m["label"]] > 1:
            nth[m["label"]] += 1
            m["label"] = m["label"] + "abcdefgh"[nth[m["label"]] - 1]
            details[m["id"]]["label"] = m["label"]
    json.dump(models, open(os.path.join(OUT, "models.json"), "w", encoding="utf-8"), indent=0, ensure_ascii=False)
    json.dump(details, open(os.path.join(OUT, "details.json"), "w", encoding="utf-8"), ensure_ascii=False)

    # ---- corpus aggregates
    status = Counter(v["status"] for v in values)
    corpus = {
        "n_covidence": 88, "n_records": len(recs), "n_models": sum(r["record_class"] == "model" for r in recs),
        "n_frameworks": sum(r["record_class"] == "framework" for r in recs),
        "n_papers": len(plinks), "n_papers_with_text": sum(1 for l in plinks if l["file"]),
        "n_code_units": len(rmet), "n_queries": len(queries), "queries_by_kind": Counter(q["kind"] for q in queries),
        "merges": merges, "value_status": status, "n_values": len(values),
        "similarity": [{"a": s["a"], "b": s["b"], "j": float(s["jaccard"]), "c": float(s["containment"])} for s in sim if float(s["containment"]) >= 0.08],
        "labels": {m["id"]: m["label"] for m in models},
        "author_groups": sorted([{"group": g, "records": sorted([m["id"] for m in models if m["group"] == g], key=int)}
                                 for g in sorted({m["group"] for m in models if m["group"]})], key=lambda x: -len(x["records"])),
        "recurring_authors": [{"name": a["name"], "n": int(a["n_records"]), "records": a["records"].split("; ")}
                              for a in rows(os.path.join(EXT, "scripted", "recurring_authors.csv"))][:15],
        "sources": [["MEDLINE (Ovid)", "27 April 2026"], ["Embase (Ovid)", "27 April 2026"],
                    ["Web of Science (all databases except MEDLINE)", "20 April 2026"], ["GitHub (API script)", "20 April 2026"],
                    ["Zenodo", "1 March 2026, rerun 17 May 2026"], ["OpenAIRE", "14 April 2026"], ["OSF", "5 May 2026 (no relevant hits)"]],
        "pilot": jload(os.path.join(EXT, "pilot", "pilot_scores.json"), {}),
    }
    json.dump(corpus, open(os.path.join(OUT, "corpus.json"), "w", encoding="utf-8"), indent=0, ensure_ascii=False)
    print(len(models), "records;", len(values), "values;", sum(m["has_values"] for m in models), "records with AI values")


if __name__ == "__main__":
    sys.exit(main())
