# OSF registration draft

Template: Generalized Systematic Review Registration (OSF Registries). All
fields of the template are mandatory; the headings below follow its order.

Two markers must be gone before submission:

- **TO FILL** - not recorded in the repository; only the review team knows it.
- **PROPOSED** - wording that shapes the study, drafted for the review lead to accept or change.

**Title.** Open-source R models for health economic evaluation: a scoping review

**Description.** A scoping review of decision-analytic models for health
economic evaluation that are written in R and whose code is openly available.
For each model, the peer-reviewed papers and the code are collected and
described with 65 extraction items. The review was registered after data
extraction by AI models and before any extraction or checking by people; see "Current review stage".

---

## Review methods

### Type of review

Scoping review with a systematic search and descriptive synthesis. It maps which
open-source R models exist and what characterises them. The units are
decision-analytic models (their papers and their code), not patients or
treatment effects. No meta-analysis is planned.

**PROPOSED:** The review is reported according to PRISMA-ScR, the PRISMA extension
for scoping reviews (Tricco et al. 2018, https://doi.org/10.7326/M18-0850).

**TO FILL:** whether a written protocol exists, its date, and any guideline used
to prepare it (for example PRISMA-P). If there is none, say so here.

### Review stages

1. Search of literature databases and code repositories
2. Screening in Covidence
3. Acquisition of papers and code, and matching of one to the other
4. Pilot extraction
5. Extraction, by scripts and by two AI models with AI adjudication
6. Human check of every AI-extracted value
7. Snowballing
8. Execution check of the code
9. Synthesis and reporting

### Current review stage

**This is not a preregistration.** It is registered after the searches, after
screening and after the first full data extraction by AI models, and after
descriptive results had been seen. No person had extracted or checked any value.

| Stage | State when this registration was drafted (19 December 2026) |
|---|---|
| Search | Database and repository searches done, 1 March to 17 May 2026 |
| Screening | 88 records included; being completed alongside the later stages |
| Acquisition | 72 of 77 records complete |
| Pilot extraction | Done, 17 December 2026, six records |
| Extraction by scripts and AI models | Done once for all available sources, 17 December 2026 |
| Extraction and checking by people | Not started |
| Snowballing | Not recorded as started. **TO FILL:** confirm |
| Execution check | Not started |
| Synthesis | Preliminary: descriptive summaries of the unchecked values have been public on the project website since 17 December 2026. No manuscript analysis has been recorded. **TO FILL:** confirm |

What this registration can still fix in advance: the human check, the handling
of eligibility doubts, snowballing, the execution check and the final synthesis.

### Start date

**TO FILL:** actual start of the review. The earliest date on record is the
first Zenodo search, 1 March 2026.

### End date

**TO FILL**

### Background

**PROPOSED:** Decision-analytic models inform decisions on the funding and use of
health technologies. R is used to build such models, and some authors publish
their code. Open code lets others check, reuse and adapt a model, but only if it
can be found, is complete, is documented and may legally be reused. This review
identifies openly available R models that belong to at least one peer-reviewed
paper, and describes who made them, what decisions they address, how they are
built, and how transparent and reusable the code is.

**TO FILL:** existing reviews on this or related topics, with citations, and what
this one adds.

### Primary research questions

**PROPOSED:**

1. Which decision-analytic models for health economic evaluation, written in R
   and used in at least one peer-reviewed paper, have openly available code?
2. What decision problems do they address, and how are the models structured
   and analysed?
3. How transparent and reusable is the shared code, judged by licence,
   documentation, availability of inputs, captured environment, tests and
   archiving?

### Secondary research questions

**PROPOSED:**

1. Who develops these models, in which countries and sectors, and with what funding?
2. Which R packages and other software do they depend on?
3. How are the models related to each other, through declared origin, shared
   templates, forks and similarity of code?
4. How is the code organised and written?
5. Does the code run as shared?

Whether the code reproduces the published base-case result is planned for a
possible separate paper and is not a question of this review.

### Expectations / hypotheses

No hypotheses are tested. The review is descriptive. Descriptive summaries of the
extracted values had been seen before registration, so no expectation stated here
could count as made in advance.

### Dependent variables / outcomes / main variables

The main variables are model type, disease area, type of economic analysis,
licence, README content (score 0 to 6), availability of input data, environment
capture, tests and continuous integration, archiving, and the result of the
execution check. All 65 items are defined in the attached codebook.

### Independent variables / interventions / treatments

Not applicable. The review does not estimate an effect or association.

### Additional variables / covariates

Record class (model or general-purpose framework package), year of publication,
country income group, sector and funding source, used to describe the sample.

### Software

- Covidence (review 757586) for screening
- Python 3.11 or newer and R 4.6.2 for acquisition, text preparation, checks and code metrics
- Claude Code, with Claude Haiku 5.5 (`claude-haiku-5-5`) and Claude Sonnet 5.5
  (`claude-sonnet-5-5`) as extractors, Claude Sonnet 5.5 as adjudicator, and
  Claude Fable 5.2 (`claude-fable-5-2`) to write scripts and instructions and lead the run
- Microsoft Excel (shared workbook) and the project website for the human check

### Funding

**TO FILL**

### Conflicts of interest

**TO FILL.** Consider declaring any role in validateHE.org, which may be used in a
possible second paper on the same models.

### Overlapping authorships

**TO FILL.** A search of the author names held in the project's manifests found no
team member, but those lists do not name every co-author of every paper. Please
confirm. If there is an overlap, that person does not check the values of the
record concerned.

---

## Search strategy

### Databases

| Source | Date searched |
|---|---|
| MEDLINE | 27 April 2026 |
| Embase | 27 April 2026 |
| Web of Science, all databases except MEDLINE | 20 April 2026 |

### Interfaces

MEDLINE and Embase: Ovid. Web of Science: its own interface.

### Grey literature

Code repositories and research archives were searched directly:

| Source | Date searched |
|---|---|
| GitHub, by a script using its API | 20 April 2026 |
| Zenodo | 1 March 2026, repeated 17 May 2026 |
| OpenAIRE | 14 April 2026 |
| OSF | 5 May 2026, no relevant hits |

### Inclusion and exclusion criteria

Included if all of the following hold:

- it is a decision-analytic model for health economic evaluation;
- the model is written in R;
- the code is openly available;
- at least one peer-reviewed paper used that code.

The same rule applies from both directions: a paper must point to its code, and
code must belong to a paper. General-purpose R packages for building such models
are kept as a separate class, "framework".

**TO FILL:** any limits on language, date or publication type, and the framework
used to derive the criteria, if any.

### Query strings

**TO FILL:** the full strategy for each source, as run, including the GitHub
script. Attach as a file.

### Search validation procedure

**TO FILL:** for example, known papers the search had to find. If none, say so.

### Other search strategies

Snowballing is planned. **TO FILL:** backward, forward or both; from which records;
which source; and who screens the results.

### Procedures to contact authors

**TO FILL:** whether authors will be contacted about missing code or papers. No
author contact is recorded so far.

### Results of contacting authors

**TO FILL:** depends on the answer above.

### Search expiration and repetition

The Zenodo search was repeated once. **TO FILL:** whether the searches will be
updated before submission of the manuscript.

### Search strategy justification

**PROPOSED:** Papers do not always make shared code easy to find, and repositories
do not always name their paper. Literature databases and code repositories were
therefore both searched, and the matching was done in both directions.

### Miscellaneous search strategy details

Of the 88 included records, 52 came from the literature databases, 34 are GitHub
repositories and 2 are Zenodo archives.

---

## Screening

### Screening stages

Screening was done in Covidence. **TO FILL:** stages (title and abstract, full
text), how repositories were screened, how duplicates were removed, the numbers
at each stage, and whether any automated or AI screening was used.

### Screened fields / blinding

**TO FILL:** Covidence shows title, authors, journal and abstract unless this was
changed; confirm that nothing was hidden.

### Used exclusion criteria

A record was excluded if it failed any inclusion criterion above. **TO FILL:** the
list of exclusion reasons as set up in Covidence.

### Screener instructions

**TO FILL**

### Screening reliability

**TO FILL:** number of independent screeners per record at each stage, and the
agreement statistic, if one will be reported.

### Screening reconciliation procedure

**TO FILL**

### Sampling and sample size

No sampling: all included records are used. Eleven of the 88 records described a
model or package that another record already covered and were merged, leaving 77:
67 models and 10 framework packages.

### Screening procedure justification

**TO FILL**

### Data management and sharing

The included records, merges and open questions are public as CSV files in the
project repository (https://github.com/ben-geisler/open-source-r). The raw
Covidence exports are not shared, because they contain reviewer names and
free-text notes.

### Miscellaneous screening details

Eight included records carry a doubt about eligibility that arose while papers
and code were collected, for example code available on request only. All eight
were kept and extracted.

**PROPOSED:** For each, a team member examines the source and proposes to keep or
exclude it; the review lead decides. Exclusions at this stage are reported in the
flow diagram with their reasons, as made after extraction.

---

## Extraction

### Entities to extract

65 items, defined as 83 fields in the attached codebook (version 0.2), in eight groups:

1. Provenance and authorship
2. Decision problem
3. Model architecture and analyses
4. Software and dependencies
5. Transparency and reproducibility
6. Relations between models
7. Catalogue data, such as citation, code location and commit
8. Code organisation and style

Item 46, reproduction of the published base-case result, belongs to the possible
separate paper.

### Extraction stages

1. **Pilot** (AI): six records, four runs each, on codebook version 0.1. Ambiguous
   rules were then tightened, giving version 0.2.
2. **Scripted items** (computer): facts that need no judgement, such as dates,
   packages, licence and code size. No repository code was run.
3. **AI extraction** (computer): two different AI models answered every
   judgement item independently. Each answer needs a verbatim quote and its
   location, or a note where the answer is that something is absent.
4. **Quote check** (computer): a script looks up every quote in the source.
5. **Adjudication** (computer): where the two models disagreed, a third AI session
   returned to the source and decided.
6. **Human check** (person): every AI-extracted value is compared with its source
   and marked right, wrong or unsure. Not started when this was drafted.
7. **Execution check** (person): a time-boxed attempt to run the code in a sandbox,
   recorded as runs as is, runs after minor fixes, or does not run. **TO FILL:**
   time limit and what counts as a minor fix; this protocol is not written yet.

Stages 1 to 5 were done on 17 December 2026. Six papers were extracted again that
day because their text had come from an earlier version than the published one.

### Extractor instructions

Attach: `extraction/codebook.yaml`, `extraction/EXTRACTOR_INSTRUCTIONS.md` and
`extraction/ADJUDICATOR_INSTRUCTIONS.md`.

### Extractor masking

The AI extractors could not see each other's answers. The adjudicator saw the two
answers as A and B, without knowing which model had given which. The people who
check the values see the extracted value and its quote, so they are not masked.

### Extraction reliability

Two independent AI extractors per source. Of 4,598 values, 4,132 (89.9%) were
agreed, 458 (10.0%) were adjudicated and 8 (0.2%) were left unresolved. The
adjudicator is the same model as one of the two extractors and may share its errors.

**PROPOSED:** People will extract a random sample of agreed values without seeing
the AI answer, and the error rate of the AI extraction is reported from that
sample. **TO FILL:** sample size and how it is drawn.

### Extraction reconciliation procedure

Disagreements between the two AI extractors go to the AI adjudicator; unresolved
values go to a person. In the human check, a reviewer who marks a value as wrong
gives the corrected value and where it was found. The review lead decides on
corrections.

### Extraction procedure justification

In the pilot, two runs of the same smaller model agreed on a wrong value in 2.3%
of fields, against 0.3% for a pair of two different models. Such shared errors are
the ones that comparison cannot detect, so a mixed pair was used. The pilot
covered six records and its reference answers were set by a third AI model, so
every value is also checked by a person.

### Data management and sharing

Values, quotes, locations, codebook and scripts are public in the project
repository as CSV, YAML, Python and R files, and the values can be browsed on the
project website. The state after extraction is tagged `extraction-run-2026-12-17`.
Author e-mail addresses in quotes are masked. Papers and third-party code are not
redistributed; repositories are identified by commit hash. **TO FILL:** licence for
the data, which is not decided yet.

### Miscellaneous extraction details

For framework packages, paper items describe a study that used the package and
code items describe the package. These records are not presented as models.

---

## Synthesis and quality assessment

### Planned data transformations

Countries are grouped by World Bank income group, using the classification
current in December 2026. The six README questions are summed to a score from 0
to 6. Similarity between code bases is calculated from normalised R code.

### Missing data

"Not reported" is recorded as a value and shown as its own category. Nothing is
imputed. When this was drafted, three records had no code that could be obtained
and two had no paper PDF; they contribute only the items that could be extracted.

### Data validation

By the quote check, the human check of every AI-extracted value, and the sample
described under "Extraction reliability".

**PROPOSED:** Manuscript results are calculated only from values that have passed
the human check. Corrections to the values of 17 December 2026 are counted and reported.

### Quality assessment

**PROPOSED:** No risk-of-bias tool is applied. This is usual for a scoping review,
and the review does not combine study results. Transparency and reusability of the code are outcomes of the
review. Whether a paper cites the CHEERS reporting standard is recorded, but
adherence to it is not assessed.

### Synthesis plan

**PROPOSED:** Descriptive. Categorical items are reported as counts and
percentages, numerical items as medians with interquartile ranges. Models are the
main unit; items about papers are reported per paper, with the denominator stated.
Framework packages are reported separately. Relations between models are shown as
a family tree based on declared origin, forks, templates and code similarity. Any
analysis added later is labelled exploratory.

### Criteria for conclusions / inference criteria

None. No statistical tests are planned.

### Synthesist blinding

None.

### Synthesis reliability

**TO FILL:** who does the synthesis and whether a second person repeats it. Tables
and figures are to be produced by scripts from the checked values.

### Synthesis reconciliation procedure

**TO FILL:** depends on the answer above.

### Publication bias analyses

None, as no effects are combined. Models whose code is not public, or whose
repository names no paper, are missed by design. The results therefore describe
openly shared models, not all R models.

### Sensitivity analyses / robustness checks

**PROPOSED:** The main results are repeated without any remaining records of
doubtful eligibility.

### Synthesis procedure justification

**PROPOSED:** The questions are descriptive and the models address different
decision problems, so combining their results would have no meaning.

### Synthesis data management and sharing

**PROPOSED:** Analysis scripts and the tables behind each figure are added to the
project repository, and an archived copy with a DOI is deposited when the
manuscript is submitted.

### Miscellaneous synthesis details

None.
