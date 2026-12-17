# How the papers and the code are obtained

Every record needs its peer-reviewed paper or papers and its code. This note
describes each route, what it depends on, and how the result is checked. It is
written so that another team can repeat the work for another review.

## What is general and what is specific

| Part | Depends on | To reuse it elsewhere |
|---|---|---|
| Open-access papers by DOI (`scripts/fetch_paper.py`) | Nothing: public APIs of OpenAlex, Crossref and Europe PMC | Works as it is |
| Code from GitHub, Zenodo and CRAN (`scripts/02`, `04`) | Nothing: public repositories. GitHub cloning uses the `gh`/`git` login of whoever runs it | Works as it is |
| Full texts uploaded to Covidence (`scripts/browser/covidence_fulltext_export.js`, `scripts/03`) | **This review**: a signed-in member of Covidence review 757586 | Any Covidence review: change the review number; expect to adjust the browser script to the page as it looks then |
| The record list (`scripts/01`) | **This review**: the Covidence export `review_757586_included_csv_*.csv` | Change the file name pattern in `scripts/01_build_manifest.py` |
| Paywalled papers through the library (`scripts/browser/libkey_save_pdf.js`, `scripts/08`) | **University of Oslo**: LibKey library number 269 and a browser signed in to the UiO library proxy | Replace 269 with your library's LibKey number; sign in to your own proxy. A library without LibKey needs another route to the same end: a person saves the PDF under the expected name |
| The link the checkers get for missing papers (`scripts/17`, `LIBRARY` and `LIBKEY` at the top) | **University of Oslo** | Change the two constants |
| File name for hand-saved PDFs, `osr__<DOI with / replaced by _>.pdf` | A convention of this project | Keep or change in `scripts/08` |

Nothing else in the acquisition steps is tied to an institution. The UiO
design of the website is a separate matter (`site/design-system/uio`).

## The routes, in the order they are tried

### 1. The record list

`python -I scripts/01_build_manifest.py` reads the Covidence export of included
records and writes `data/manifest/records.csv` and one `record.json` per study
folder. Reviewer names and timestamps are stripped from the screening notes.
The raw export is not committed.

### 2. Code

- `python -I scripts/02_clone_repos.py` clones every GitHub repository in
  `data/manifest/code_links.csv` with full history but only the files of the
  checked-out commit, and records the commit and the date in
  `repo_snapshots.csv`. That commit is the version every later step refers to.
- `python -I scripts/04_fetch_code_archives.py` downloads Zenodo records and
  CRAN source packages and writes a `SOURCE.json` with address, version,
  licence and checksums next to them.
- Code that exists only as a journal supplement, on a project website or in an
  institutional repository is saved unchanged into
  `studies/<folder>/repo/supplement_code/` or `repo/<host>_<id>/`.

Nothing that is downloaded is ever run.

### 3. Papers already in Covidence

Covidence has no bulk download of full texts. A signed-in member of the review
opens the Extraction page and runs the three steps of
`scripts/browser/covidence_fulltext_export.js` in the browser console. The
script fetches each uploaded file inside the page and offers one zip. The
signed file addresses never leave the browser. Unzip to
`data/raw/covidence_fulltext/` and run `python -I scripts/03_place_covidence_pdfs.py`.

On 17 December 2026 this gave 48 files (81.6 MB), none failed.

### 4. Open-access papers

`python -I scripts/fetch_paper.py --doi <DOI> --dest studies/<folder>/papers/NN_Surname_Year`
looks the DOI up in OpenAlex, tries every open-access location and Europe PMC,
and writes `main.pdf` only if the file really is a PDF, plus `paper.json` with
where it came from and which version it is. A preprint is kept but marked
(`pdf_version: submittedVersion`) so that it can be replaced by the published
version later. Only the DOI is sent; no e-mail address or project name.

### 5. Finding the papers of a repository, and the code of a paper

Records come from two directions. For a repository, the papers are named in
free-text screening notes or in the repository itself. For a paper, the code is
named in its availability statement. Reading these is judgement, so it was done
by AI agents, one small batch of records each:

1. `python -I scripts/09_make_acquire_briefs.py` writes a brief per record.
2. Each agent follows `docs/acquisition_agent_instructions.md` and writes
   `data/cache/acquire/<id>.json`: the papers or code it found, what it
   downloaded, and a short quote as evidence for each link between paper and code.
3. `python -I scripts/06_verify_acquired.py` checks every claim before it
   reaches the manifests (see below).

The agents were Claude Haiku subagents of Claude Code. Any agent that can read
files, run `curl` and `git`, and write a JSON file can do this; the brief and
the instructions do not depend on the tool.

### 6. Paywalled papers through the library (University of Oslo)

For a paper without an open-access copy, `https://libkey.io/libraries/269/<DOI>`
(269 is the University of Oslo Library) offers a "Download PDF" link that goes
through the library proxy. In a browser that is signed in to the proxy, the
steps in `scripts/browser/libkey_save_pdf.js` save the PDF as `osr__<DOI>.pdf`.
Move the files to `data/cache/browser_downloads/` and run
`python -I scripts/08_place_browser_pdfs.py`, then `scripts/06`.

This is done by a person, or by a browser agent in the lead's own signed-in
browser. Three rules:

- Paywalls are not bypassed. No shadow libraries. A paper the library cannot
  provide is recorded as `no_oa_pdf`.
- A bot check or CAPTCHA is never interacted with. The paper goes to
  `data/manifest/queries.csv` for a person.
- The page that opens must be the requested article. Publisher pages also carry
  PDF links of other articles.

### 7. What remains

`python -I scripts/05_status.py` writes `data/manifest/status.md`: which
records are complete and, at the end, the papers still to obtain by hand with
the exact file name for each.

## How the result is checked

Agents and downloads are not trusted. Before anything is entered in
`paper_links.csv` or `code_links.csv`:

- a `main.pdf` must start with `%PDF`, and its first pages must contain the
  title of the paper it claims to be;
- the DOI in `paper.json` must equal the DOI the agent reported;
- downloaded "code" must not be an HTML error page saved under another name;
- for hand-saved PDFs, `scripts/08` repeats the title check before filing.

Everything that fails is written to `data/manifest/acquire_issues.csv`.
Eligibility is never decided here. A record that may not meet the inclusion
rule is kept and gets a row in `data/manifest/queries.csv`.

## What was obtained (17 December 2026)

| | |
|---|---|
| Papers listed | 114 rows in `paper_links.csv`, 104 with a PDF |
| of which from the Covidence full-text store | 46 |
| of which fetched as open access | 38 (3 of them preprints, 2 accepted manuscripts) |
| of which saved through the UiO library | 20 |
| Papers without a PDF | 10: five with a known DOI that could not be obtained, five citations that could not be identified |
| Code locations downloaded | 69 GitHub repositories, 3 Zenodo archives, 1 CRAN package, 9 journal supplements, 3 from websites or institutional repositories |
| Records without code | 3 |

## Problems met, and what to expect

- **PubMed Central and Europe PMC answer scripts with a bot check** ("Preparing
  to download"). They are not a route for scripted download. Publisher sites
  behind Cloudflare ("Just a moment") are the same.
- **Wrong article on the right page.** On ScienceDirect the first "View PDF"
  link belonged to another article. Check the article identifier in the address.
- **An agent rejected a correct paper** because the publisher address carried an
  article number and not the DOI. Rejections by agents need the same checking
  as acceptances.
- **Three SAGE papers** could be opened in the signed-in browser but were never
  written to disk. They are on the list in `status.md`.
- **Dead and moved links.** One repository named in a paper returned 404 and was
  found under another account through GitHub's redirect; one was renamed. Both
  are recorded as questions.
- **Windows.** Eight files in one repository have names that are not valid on
  Windows and could not be checked out. Long paths need a short base folder.
- **Merged records.** After records are merged (`scripts/07`), agent output for
  the absorbed record must be credited to the surviving one. `scripts/06` does
  this; an earlier version did not and dropped rows.
