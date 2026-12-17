# Internship guide: checking the catalogue of open-source R models

Open-source R models for health economic evaluation: a systematic review.
Department of Health Management and Health Economics, University of Oslo.

<!-- greeting: scripts/17_build_internship_package.py puts the addressees' names here, from internship/addressees.txt (not committed) -->

You know the project from your work on Phase 1 or Phase 2, so this guide skips
the background. It covers what is new since then: how the values were
extracted, where everything now lives, what was merged and excluded, and the
three tasks of this phase. It is the only document you need to read before you
start. Questions go to Ben Geisler, <b.p.geisler@medisin.uio.no>.

## 1. What has happened since you last worked on the project

| Step | State |
|----------|----------|
| Phase 1: searching and screening in Covidence | 88 records included so far; being completed alongside Phase 2 |
| Collecting the papers and the code for every record | Done for 72 of 77 records; 13 papers still missing |
| Phase 2: extracting the 65 items | Done by AI models and scripts |
| **Checking the extracted values** | **Not started. This is your main task.** |
| Running the code and reproducing results | Not started, not part of your task |

The 88 records became 77 because eleven were merged into another record
(section 4).

For the extraction, the 65 items of the extraction sheet were turned into 83
fields, each with an exact definition and a list of allowed answers. That list
is the codebook. Fields that need no judgement, such as dates, packages, the
licence and the lines of code, were computed by scripts. The other fields were
extracted by AI models, as follows.

Two different AI models worked independently and could not see each other's
answers. Each answer had to come with a
word-for-word quote from the paper or the code and the place where the quote
stands. A script checked that every quote really occurs in the source. Where
the two models agreed, the value was accepted. Where they disagreed, a third AI
session went back to the source and decided, without knowing which model had
given which answer.

This gave 4,598 values:

| How the value was obtained | Values |
|---|---|
| Both AI extractors agreed | 4,133 |
| They disagreed and an AI adjudicator decided | 455 |
| Unresolved: the adjudicator could not decide | 10 |

**No value has been checked by a person.** An AI model can quote a sentence
correctly and still draw the wrong conclusion from it, and two models can make
the same mistake. Until a person has looked at a value, it is a careful first
reading and nothing more. Your check is what turns it into a result we can
publish.

## 2. The repository and the website

Everything except the copyrighted files is in a public GitHub repository:

- Repository: <https://github.com/ben-geisler/open-source-r>
- Website (the catalogue): <https://ben-geisler.github.io/open-source-r/>

You do not need git or R for your tasks. The repository is where you can look
up how something was done.

| Folder | What it holds |
|----|----------------|
| `data/manifest/` | The lists that define the review: the records, which paper belongs to which code, what was merged, the open questions |
| `studies/` | One folder per record, named by its Covidence number, for example `2385_pierucci_heemod` |
| `extraction/` | The codebook (the exact definition of every item), the instructions the AI extractors got, and the table of extracted values |
| `scripts/` | The numbered steps that produced all of the above |
| `site/` | The website |
| `docs/` | Notes on the merges, the pilot test of the AI extractors and the extraction run |

The Covidence number is the key for everything. Record 2385 is record 2385 in
Covidence, in the folder name, in the Excel file and on the website.

The paper PDFs and the copies of the code are **not** in the public repository,
because the papers are copyrighted and much of the code has no licence. You get
them in the zip file described next.

## 3. What is in your package

The package is in the project's SharePoint folder.

| File or folder | What it is |
|-----|---------------|
| `Internship guide.docx` | This guide |
| `verification.xlsx` | The shared Excel file in which all work is recorded. Open it in SharePoint; never work in a downloaded copy |
| `records.zip` | All 77 record folders with the paper PDFs, the supplements and the code. Download it and unzip it on your own computer |
| `papers_found/` | Where you put the PDFs you find in task 2 |
| `website_exports/` | Where you put the files you export if you check values on the website |

Unzip `records.zip` into a folder with a short name, for example `C:\osr`. Some
file paths inside are long, and Windows refuses to unzip them into a deep
folder such as Downloads.

Each record folder looks like this:

```
2385_pierucci_heemod/
  papers/
    01_Fabbri_2021/
      main.pdf            the paper
      supplement/         its supplementary files, if any
    02_.../               further papers that used the same code
  repo/
    pierucci__heemod/     the code, as it was on the day we copied it
```

The file `index.csv` at the top of the zip lists every record with its papers,
its code folder and the exact version (commit) of the code.

## 4. What was merged, what was excluded, and why

### Merged: 88 records became 77

Covidence holds 88 included records. Eleven of them describe a model or package
that another record already covers, for example a paper and its own GitHub
repository that the searches found separately. Those eleven were folded into
the other record, which leaves 77. Nothing was deleted: the papers and the code
of the absorbed record now sit in the folder of the record that survived, and
all 88 are still "included" in Covidence.

| Absorbed record | Into record | Why |
|-------|-----|--------|
| 2442 RuohanCHEN01/Cost-effectiveness-Analysis | 735 Chen 2025 | It is the repository of that paper |
| 2379 ronhandels/prodemos | 2292 Handels 2026 | It is the repository of that paper |
| 2390 NiklausMeier/HB_CE_microsimulation | 159 Meier 2024 | It is the repository of that paper |
| 2400 aphp/heemod | 2385 pierucci/heemod | Same package: a copy kept by another organisation |
| 2404 cran/heemod | 2385 pierucci/heemod | Same package: the read-only CRAN mirror |
| 2405 cran/hesim | 2383 hesim-dev/hesim | Same package: the read-only CRAN mirror |
| 2394 HealthInformaticsUT/TrajectoryMarkovAnalysis | 96 Haug 2024 | Its only paper is Haug 2024, and it is the package that study's code uses |
| 2372 Roche/Global-HTA-Evidence-Open | 2377 Roche/descem | Both belong to the same NIHR report, which names descem |
| 2417 n8thangreen/HEdtree-dev | 2416 petedodd/HEdtree | Development copy of the same package, citing the same papers |
| 2370 mclements/microsimulation | 2395 mclements/prostata | The simulation engine underneath the prostata model; they share their papers |
| 2399 Bogdasayen/prostata-exploration | 2395 mclements/prostata | Derived from prostata; its paper names only the original repository |

A merged record can have several code folders. Only one of them, the primary
one, was analysed. The sheet "Records" in the Excel file names it.

### Frameworks: 10 of the 77 are packages, not models

Ten records are general-purpose R packages for building models (heemod, hesim,
dampack, BCEA, rdecision, HEdtree, EVSI, missingHE, heRoMod and Roche's
descem). They are not a model of one decision problem, so they are reported as
their own category, "framework", and kept out of the counts of models. The
other 67 records are models.

For a framework record, keep in mind that the papers describe studies that
*used* the package. The items about the paper describe that study. The items
about the code describe the package, not the study's own model.

### Excluded: at screening only

Records that did not meet the inclusion rule were excluded during screening in
Covidence. As a reminder, the rule is: a decision-analytic model for health
economic evaluation, written in R, with code that is openly available, and at
least one peer-reviewed paper that used that code. Those decisions and their reasons are stored in Covidence, not in
the repository; the repository starts from the 88 included records.

**Since then, nothing has been excluded.** While collecting the papers and the
code we found records that may not meet the rule after all. They were kept and
flagged, because exclusion is a decision for the review team and not for a
script. Eight records carry such a doubt:

| Record | Doubt |
|--|------------------|
| 70 | The full model code is not shared, only a small snippet |
| 414 | The model is in Excel; R was used only for the survival analysis |
| 2231 | No code is shared; the paper refers readers to the authors |
| 2294 | The code is available on request only |
| 2344 | The repository contains Julia code and no R |
| 2185 | The paper is not an economic evaluation |
| 2378 | No peer-reviewed economic evaluation was found for the repository |
| 2429 | A methods package without an applied economic evaluation (classed as framework) |

These eight are among the open questions of task 3. Your findings will decide
whether they stay.

### Left out of parts of the work

- Three records have no code we could obtain (414, 2231, 2294), so they have
  values for the paper only.
- Two records have no paper PDF yet (2187, 2391), so they have values for the
  code only. Both papers are on the list for task 2.
- Thirteen papers are missing or available only as a preprint. Nothing was
  extracted from a paper we do not have.
- Values that a script computed (dates, package lists, lines of code, licence)
  are not in your check list. If one of them looks wrong on the website, write
  it in the comment column of the record.
- Nobody has run any of the code. That is a separate step later.

## 5. Task 1: check the extracted values

### What checking means

For each value you answer one question: **does this value follow from the
source, under the definition of the item?**

Each row of the sheet "Values" gives you:

- the record and the source (which paper, or which code folder),
- the item (field) and its definition, with the answers that are allowed,
- the extracted value,
- the evidence: a word-for-word quote, and where it stands (a page of the PDF,
  or a file and line of the code),
- how the value was obtained: agreed, adjudicated or unresolved.

You then choose one of three decisions.

| Decision | When | What else to enter |
|---|--------|--------|
| **right** | The value follows from the source under the definition | Nothing |
| **wrong** | The source says something else, or the definition leads to another answer | The corrected value, using the allowed answers, and in the comment where you found it (page, or file and line) |
| **unsure** | You cannot tell, the source is ambiguous, or the definition does not fit the case | In the comment, what is unclear |

"Unsure" is a good answer. Never guess to get a row done, and do not mark a
value wrong only because you would have worded it differently.

### How to check a row

1. Open the paper or the code file from your unzipped folder. The column
   "Folder in records.zip" tells you where it is, and the column "Open" links
   to the paper or the code line online.
2. Find the quote. The place is given as a page ("p. 4") or as a file and line
   (`R/model.R:120`). A place that ends in `.txt` refers to the text version of
   a Word or PDF file; open the original file and search for the first words of
   the quote.
3. Read around the quote. A sentence can be quoted correctly and still be
   misleading, for example when the next sentence limits it.
4. Read the definition and decide.

About four values in ten have **no quote**. These say that something is absent
(for example, no probabilistic sensitivity analysis) or they are a judgement
over the whole source, and the column "Note from extraction" explains the
reasoning. A quote cannot prove that something is missing, so check these by
searching the paper or the code yourself. The same holds for `not_reported`:
it means the source was searched and says nothing. `not_applicable` means the
item does not apply to this record, and `none` means the source was searched
and the thing does not exist.

Check every row of a record. Within a record, the rows where the AI models
disagreed (unresolved, then adjudicated) come first; give them the most care.
The columns "Extractor 1 said" and "Extractor 2 said" are at the far right on
purpose: form your own view before you look at them.

### Claim the record first

Several of you work at the same time, so a record must have one owner.

1. In the sheet "Records", find a record without initials in "CLAIMED BY".
2. Enter your initials, set "STATUS" to `in progress` and enter the date.
3. Check its values, by one of the two routes below.
4. When every row has a decision, set "STATUS" to `finished` and enter the date.

If you get stuck, set the status to `stuck` and say why in the comment. If you
give a record back, delete your initials so someone else can take it. Take one
record at a time.

### Route A: in the Excel file

Go to the sheet "Values", show only your record (see section 8 on how to filter
without disturbing the others), and fill the four blue columns: YOUR DECISION,
Corrected value, Your comment, Checked by. In the sheet "Records" set
"Done via" to `Excel`. The column "Decided so far" there counts your rows.

### Route B: on the website

1. Open <https://ben-geisler.github.io/open-source-r/review/>, or use the link
   in the column "Review on website" of the sheet "Records".
2. Choose the record and enter your initials, the same ones as in the Excel file.
3. For each value press Right, Wrong or Unsure. For "wrong" a field for the
   corrected value appears. The quote is shown with a link to the source.
4. At the end of **every** session press "Export my decisions (CSV)" and put
   the file into the SharePoint folder `website_exports/`.
5. In the sheet "Records" set "Done via" to `Website`.

The website stores your decisions in your browser only. Nothing is sent
anywhere until you export, and the decisions are lost if you clear the browser
data or change computer. That is why you export every time.

Both routes ask the same question and record the same answer. Use whichever you
prefer, but only one route per record.

## 6. Task 2: find the missing papers

The sheet "Papers to find" lists 13 papers. For some we have nothing, for some
only a preprint where the published version is needed, and for some the
citation in our notes is too vague to tell which paper is meant.

For a paper with a DOI:

1. Enter your initials in "CLAIMED BY" and set the status to `looking`.
2. Open the link in "Via the UiO library". It takes you through the library's
   access, so you need to be signed in with your UiO account.
3. Download the PDF of the published article. Check that the title is the one
   in the sheet: publisher pages also offer PDFs of other articles.
4. Name the file exactly as shown in "Save as" and put it into the SharePoint
   folder `papers_found/`.
5. Set the status to `uploaded`.

For a paper marked "not identified": work out which paper the citation means
(search the title in Google Scholar, PubMed or Crossref), enter its DOI in
"DOI you found", and then proceed as above. If you conclude that the paper does
not exist or cannot be told apart, write that down; that is a result too.

Use only the library's access or a legal open-access copy. If the library has
no access, set the status to `cannot get` and say what you tried. One entry is
a whole book (Baio 2025): do not download the book; note whether the library
has it, and we will decide what is needed.

When a paper arrives, it is filed and extracted, and its values are added to
the check list later.

## 7. Task 3: answer the open questions

The sheet "Open questions" lists 24 questions about individual records that the
pipeline could not settle. They are of six kinds:

| Kind | Questions | Example |
|--------|--|--------|
| Does the record meet the inclusion rule? | 8 | The repository contains Julia code and no R |
| Is this the right code for the paper? | 7 | The paper's link is dead and the code was found under another account |
| Is this a model at all? | 1 | A methods tutorial without a full model |
| A file is missing | 4 | These overlap with task 2 |
| The code is in an unusual form | 3 | The code exists only as text inside the paper PDF |
| Should two records be merged? | 1 | Records 159 and 2398 now contain identical R code |

For each question:

1. Claim it and read "What we know".
2. Look at the source yourself: the paper, the repository, the journal page.
3. Write what you found in "What you found", with the place (page, link, file).
4. Choose a proposal: `keep as is`, `exclude`, `merge`, `change the link` or `other`.

You propose; the review lead decides. Please do not change or remove anything
on the strength of your own proposal, and do not discuss a record's inclusion
only by chat: the sheet is the record of why a decision was taken, and we need
it for the article.

## 8. Working together in one Excel file

`verification.xlsx` lives in SharePoint so that all of you can work in it at
the same time. A few habits keep that safe.

- **Open it from SharePoint**, in the browser or in the Excel desktop app with
  AutoSave on. Never download a copy, work in it and upload it again: that
  overwrites what the others did in the meantime.
- **Filter with a sheet view.** If you filter or sort the sheet directly, it
  changes for everyone. Use View > Sheet View > New first; then your filters
  are yours alone.
- **Write only in the blue columns.** Do not change, insert, delete or reorder
  other columns or rows. The file is read back by a script that relies on them.
- **Use the same initials everywhere**, in the Excel file and on the website.
- **One record, one person.** Check "CLAIMED BY" before you start.

The sheets:

| Sheet | Use |
|----|----------------|
| Start here | Short reminder and overall progress |
| Records | One row per record. Claim records and set their status here |
| Values | One row per value to check (task 1) |
| Papers to find | Task 2 |
| Open questions | Task 3 |
| Merged and excluded | The lists from section 4, for reference |
| Codebook | The definition of every item |

## 9. Rules

- **The PDFs and the zip stay inside the project.** The papers are copyrighted.
  Do not share them, and do not upload them to other services.
- **Do not run the code** in the `repo` folders. It is other people's code that
  nobody has reviewed. Reading it is enough for your tasks.
- **Every correction needs a place.** A corrected value without a page or a
  file and line cannot be checked by the next person.
- **Do not decide inclusion yourself.** Propose it in the sheet.
- **Ask early.** If a definition does not fit a case, it is probably a problem
  with the definition and will affect other records too.

## 10. Words used in the files

| Word | Meaning |
|----|----------------|
| Paper values, code values | Items answered from the paper, and items answered from the code |
| Primary code | The one code folder of a record that was analysed |
| Framework | A general-purpose package, as opposed to a model of one decision problem |
| Agreed | Both AI extractors gave the same value |
| Adjudicated | They disagreed and a third AI session decided |
| Unresolved | The adjudicator could not decide; a person must |
| Codebook | The 65 items of the extraction sheet as 83 fields, each with a definition and its allowed answers |
| Commit | The exact version of a code repository, identified by a long code |
