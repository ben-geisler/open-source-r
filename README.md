# Open-source R models for health economic evaluation: a systematic review

A systematic review of decision-analytic models for health economic evaluation
that are written in R and shared as open source. For every included model we
collect the peer-reviewed paper(s) and the code, extract 65 items from both,
and publish the resulting catalogue.

HELED, University of Oslo. Work in progress; nothing here is final.

## Status

| Phase | What | State |
|---|---|---|
| 1 | Identification and screening (Covidence review 757586) | 88 records included, 77 after merging duplicates; being completed alongside Phase 2 |
| 2a | Acquisition: one folder per record with paper(s) and code | 72 of 77 complete, see [data/manifest/status.md](data/manifest/status.md) |
| 2b | Extraction: 65 items | Scripted items computed; AI extraction done by two models and adjudicated; human review not started |
| 3 | Website and manuscript | Site built locally (`site/`), not published |

Registration (PROSPERO) and snowballing are part of Phase 2.

## Sources searched

| Source | Date of search |
|---|---|
| MEDLINE (Ovid) | 27 April 2026 |
| Embase (Ovid) | 27 April 2026 |
| Web of Science (all databases except MEDLINE) | 20 April 2026 |
| GitHub (API script) | 20 April 2026 |
| Zenodo | 1 March 2026, rerun 17 May 2026 |
| OpenAIRE | 14 April 2026 |
| OSF | 5 May 2026 (no relevant hits) |

The 88 included records are of two kinds: journal articles found in the
literature databases (52), and code found in the repository searches (34
GitHub repositories and 2 Zenodo archives). The rule for inclusion is the same
for both: a paper must point to its code, and code must belong to at least one
peer-reviewed paper. Acquisition therefore works in both directions: for
papers we locate the code, for repositories we locate the papers.

## Repository layout

```
data/
  raw/                 Covidence exports and the extraction item sheet
  manifest/            the committed source of truth
    records.csv          one row per Covidence record
    code_links.csv       record -> code location (GitHub, Zenodo, CRAN, supplement, ...)
    paper_links.csv      record -> paper(s), with DOI and acquisition status
    repo_snapshots.csv   commit hash and access date of every cloned repository
    merges.csv           Covidence records merged into another record, with reason
    queries.csv          open questions for the review team
    acquire_issues.csv   checks that failed and notes from the acquisition agents
    status.md            which records are complete, which are not, and which papers to obtain by hand
    classes.csv          records classed as framework packages
studies/
  <Covidence #>_<label>/
    record.json          metadata for the record
    papers/
      01_<Author>_<Year>/  main.pdf, paper.json, supplement/
      02_...               further papers that used the same code
    repo/
      <owner>__<name>/     clone of the GitHub repository
      zenodo_<id>/ ...     code archives that are not on GitHub
extraction/            codebook, instructions, task files, values, scripted metrics, pilot, review workbooks
site/                  the website (Astro)
docs/                  merges.md (merged records and frameworks), pilot.md (extractor pilot)
scripts/               numbered pipeline steps
```

One record can have several papers (a model reused in several evaluations) and
occasionally several repositories.

Six of the 88 Covidence records were duplicates of another record (a paper and
its own repository retrieved separately, or mirrors of the same package) and
were merged, leaving 82 study folders. `data/manifest/merges.csv` lists every
merged Covidence number, the record it was folded into and why, so the PRISMA
flow can still be reconstructed.

Open questions for the review team (eligibility doubts, broken or indirect
links between paper and code, further merge candidates, files that could not
be obtained) are collected in `data/manifest/queries.csv`. Nothing is excluded
by the pipeline; these are decisions for the reviewers.

## What is and is not in this repository

Committed: scripts, manifests, per-record metadata, extraction results.

Not committed, and re-created locally by the scripts:

- **Paper PDFs and supplements.** They are copyrighted. Open-access papers are
  fetched by DOI; the rest come from the Covidence full-text store or from a
  reviewer with institutional access.
- **Cloned repositories and code archives.** Many have no licence. Each is
  pinned by commit hash and access date in `repo_snapshots.csv`, so the exact
  state analysed can be checked out again.
- **Raw Covidence exports.** They contain reviewer names and screening notes.
  The manifests carry the notes with names removed.

## Rebuilding the study folders

Requirements: Python 3.11 or newer, git, the GitHub CLI (`gh`, logged in),
poppler (`pdftotext`). R 4.x is needed for the code metrics in Phase 2b.

```sh
python -I scripts/01_build_manifest.py         # records.csv and studies/*/record.json
python -I scripts/02_clone_repos.py            # clone GitHub repositories, pin commits
python -I scripts/03_place_covidence_pdfs.py   # Covidence full texts into study folders
python -I scripts/04_fetch_code_archives.py    # Zenodo and CRAN code
python -I scripts/fetch_paper.py --doi <DOI> --dest studies/<folder>/papers/NN_Author_Year
python -I scripts/06_verify_acquired.py        # check fetched files, update link tables
python -I scripts/07_merge_records.py          # apply data/manifest/merges.csv
python -I scripts/08_place_browser_pdfs.py     # file PDFs saved by hand with library access
python -I scripts/05_status.py                 # completeness report
```

Step 3 needs the Covidence full-text export (`data/raw/covidence_fulltext/`),
which only review members can produce. Papers without an open-access copy are
saved by a reviewer with library access as `osr__<DOI with / replaced by _>.pdf`
into `data/cache/browser_downloads/` and filed by step 8.

## Extraction

The 65 items of `data/raw/extraction_items.xlsx` are defined field by field in
[extraction/codebook.yaml](extraction/codebook.yaml): what is asked, of which
unit (a paper, a code base or a record), the allowed answers and the decision
rule. A field is filled in one of three ways.

- **Script** (`scripts/20_` to `24_`): repository history, packages, licence,
  tests, code size, complexity, naming, lint density, code similarity, author
  groups, link integrity, income groups. Nothing in the repositories is executed.
- **Two AI extractors plus adjudication** (`scripts/10_` to `15_`): every task
  in `extraction/tasks/` is answered independently by Claude Haiku and Claude
  Sonnet following `extraction/EXTRACTOR_INSTRUCTIONS.md`. Every answer carries
  a verbatim quote and a location; `12_check_extraction.py` checks that each
  quote occurs in the source. Fields on which the two agree are accepted.
  Disputed fields go to an adjudicator session that sees the two answers as A
  and B without knowing which model gave which. Why a mixed pair of models:
  [docs/pilot.md](docs/pilot.md).
- **A person**: running the code and reproducing the published result. Not done yet.

Results: `extraction/values.csv` (one row per record, unit and field, with
value, quote, location, status and what each extractor said),
`extraction/values_papers.csv` and `values_code.csv` (wide), and
`extraction/scripted/`. Status is `agreed`, `adjudicated`, `unresolved` or
`single`. No value has been checked by a person yet.

Human review can be done in Excel (`extraction/review/review_batch_*.xlsx`,
written by `scripts/16_export_review_workbook.py`) or on the site's Review
page, which stores decisions in the browser and exports them as CSV.

```sh
python -I scripts/10_prepare_text.py                                             # papers and supplements to page-marked text
uv run --no-project --with pyyaml python -I scripts/11_make_tasks.py              # one task file per extraction job
# ... two extractor sessions per task write extraction/raw/<task>__h.json and __s.json ...
uv run --no-project --with pyyaml python -I scripts/12_check_extraction.py extraction/raw
uv run --no-project --with pyyaml python -I scripts/14_compare_extractors.py      # agreed / disputed, adjudication files
# ... one adjudicator session per task with disputed fields ...
uv run --no-project --with pyyaml python -I scripts/15_merge_values.py            # extraction/values.csv
python -I scripts/20_repo_metrics.py && Rscript scripts/21_r_metrics.R            # scripted code items
python -I scripts/22_paper_metadata.py && python -I scripts/23_code_similarity.py && python -I scripts/24_income_groups.py
```

## Website

`site/` is a static Astro site in the University of Oslo design system
(`site/design-system/uio`): a sortable, filterable catalogue, one page per
record with the evidence behind every value, charts, methods, and a review
mode. It is generated from committed data only.

```sh
uv run --no-project --with pyyaml --with openpyxl python -I scripts/30_build_site_data.py
cd site && npm ci && npx astro build && npx astro preview     # http://localhost:4321
npx playwright test                                           # desktop and phone
```

`.github/workflows/pages.yml` builds and deploys to GitHub Pages on push to
`main`. It has not run yet: the repository has no remote. Before publishing,
set `repoUrl` and `indexable` in `site/src/site.config.mjs` and decide the
licence.

## Extraction items

`data/raw/extraction_items.xlsx` lists the 65 items in eight exhibits
(provenance, decision problem, model architecture, software and dependencies,
transparency and reproducibility, model family tree, catalogue, code
organisation) with the source of each (paper, repository or both) and the
planned route (script, AI extraction with human review, or human only).

## Licence

To be decided before the repository is made public. Third-party papers and
code keep their own licences and are not redistributed here.
