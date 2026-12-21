# OSF registration draft

Template: Generalized Systematic Review Registration (OSF Registries). All
fields of the template are mandatory; the headings below follow its order.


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

The review is reported according to PRISMA-ScR, the PRISMA extension for scoping
reviews (Tricco et al. 2018, https://doi.org/10.7326/M18-0850).

There is no separate written protocol. This registration is the protocol, written
after the searches, screening and AI extraction.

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
| Snowballing | Not started |
| Execution check | Not started |
| Synthesis | Preliminary: descriptive summaries of the unchecked values have been public on the project website since 17 December 2026. No analysis for the manuscript has been done |

What this registration can still fix in advance: the human check, the handling
of eligibility doubts, snowballing, the execution check and the final synthesis.

### Start date

1 March 2026

### End date

1 March 2027

### Background

Decision-analytic models inform decisions on the funding and use of health
technologies. R is used to build such models, and some authors publish their
code. Open code lets others check, reuse and adapt a model, but only if it can be
found, is complete, is documented and may legally be reused. This review
identifies openly available R models that belong to at least one peer-reviewed
paper, and describes who made them, what decisions they address, how they are
built, and how transparent and reusable the code is.

An ISPOR Special Interest Group report (Henderson et al. 2025,
https://doi.org/10.1016/j.jval.2025.01.019) searched eleven databases and
repositories and found 182 open-source health economic models, most hosted on
GitHub and most written in R. It reported where the models are hosted, their
software, disease areas, model types, licences and sponsors. This review builds
on it: it is limited to R, requires each model to be linked to a peer-reviewed
paper, and examines the code itself (structure, dependencies, documentation and
reproducibility). Its GitHub search repeats the report's search terms for the
period after it, with a filter for R.

### Primary research questions


1. Which decision-analytic models for health economic evaluation, written in R
   and used in at least one peer-reviewed paper, have openly available code?
2. What decision problems do they address, and how are the models structured
   and analysed?
3. How transparent and reusable is the shared code, judged by licence,
   documentation, availability of inputs, captured environment, tests and
   archiving?

### Secondary research questions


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

No specific funding. The review is done as part of the team members' work at the
University of Oslo.

### Conflicts of interest

Ben Geisler develops validateHE.org, a tool for validating health economic
models, which may be used in a separate paper on the models identified here. No
other conflicts of interest.

### Overlapping authorships

No team member is an author of an included paper or repository.

---

## Search strategy

### Databases

| Source | Date searched | Records |
|---|---|---|
| MEDLINE | 27 April 2026 | 630 |
| Embase | 27 April 2026 | 992 |
| Web of Science | 20 April 2026 | 549 |

### Interfaces

MEDLINE and Embase: Ovid. Web of Science: its own interface.

### Grey literature

Code repositories and research archives were searched directly:

| Source | Date searched | Records |
|---|---|---|
| GitHub, by a script using its API | 20 April 2026 | 611 retrieved, 79 screened (see Screening) |
| Zenodo | 1 March 2026, repeated 17 May 2026 | 40 |
| OpenAIRE | 14 April 2026 | 152 |
| OSF | 5 May 2026 | 5, none relevant, not exported |

### Inclusion and exclusion criteria

Included if all of the following hold:

- It is a decision-analytic model used for a full economic evaluation of health
  interventions: a cost-effectiveness, cost-utility or cost-benefit analysis. A
  value-of-information analysis counts, as it rests on such a model.
  Cost-consequence and cost-minimisation analyses alone do not.
- It is a complete model. Tools for single steps of an evaluation (utility
  mapping, Kaplan-Meier digitisers, survival extrapolation, expert elicitation)
  are excluded.
- The model is implemented in R (.R, .Rmd or .qmd files; data files such as
  .RData or .rds alone are not enough).
- The code is publicly accessible and downloadable. A licence is not required.
- It is linked to a paper in a peer-reviewed journal or to a health technology
  assessment report. Tutorials are eligible only if they contain the full model
  code and are published in a peer-reviewed journal. Conference abstracts,
  teaching materials and unpublished templates are excluded.
- General-purpose R packages for building models (frameworks) are included when
  at least one linked paper reports a model-based cost-effectiveness,
  cost-utility or cost-benefit analysis.
- Published 2010 to 2026 (search limit) and in English (applied at screening).

The criteria were set by the review team. The definition of a decision-analytic
model follows the ISPOR-SMDM Modeling Good Research Practices Task Force (Roberts
et al. 2012).

### Query strings

Literature databases: three concept blocks combined with AND: (1) health economic
evaluation terms (health economic, cost-effectiveness, cost-utility,
cost-benefit, ICER, ICUR); (2) model-type terms (Markov model or chain,
partitioned survival model, microsimulation, decision tree, discrete-event
simulation, decision support technique); (3) R and open-source terms (open
source, repository, R code, R package, R markdown, Quarto, file extensions, and
the names of R packages such as heemod, hesim, BCEA, dampack, rdecision, survHE
and DARTH). Limited to 2010-2026. Adapted to each database's syntax and subject
headings.

GitHub: API queries in two buckets (economic terms, modelling terms), each by
topic tag and by keyword in the README, all with language:R. In addition, the
GitHub search of Henderson et al. 2025 (health economics, economic evaluation and
the analysis types, in name and description) was repeated for 9 September 2024 to
8 May 2026 with language:R, plus "health economics" in README files.

Zenodo, OpenAIRE and OSF: the same concept blocks, adapted to each platform.

The full strategies as run will be published with the manuscript.

### Search validation procedure

None. The database strategies were refined over six versions to balance
sensitivity and precision, but were not tested against a set of known papers.

### Other search strategies

Backward citation searching: the reference lists of the included papers will be
screened in the same way as the database results.

### Procedures to contact authors

No authors will be contacted. Only publicly available material is used; code
available only on request counts as not openly available.

### Results of contacting authors

Not applicable; no authors are contacted.

### Search expiration and repetition

The searches will not be rerun. The last searches were made in April and May 2026
(Zenodo repeated on 17 May 2026; the GitHub replication covers up to 8 May 2026).

### Search strategy justification

Papers do not always make shared code easy to find, and repositories do not
always name their paper. Literature databases and code repositories were
therefore both searched, and the matching was done in both directions.

### Miscellaneous search strategy details

Of the 88 included records, 52 came from the literature databases, 34 are GitHub
repositories and 2 are Zenodo archives.

---

## Screening

### Screening stages

1. Deduplication in Covidence: 695 duplicates found automatically and 64 by hand.
2. Title and abstract screening by two people independently.
3. Full-text screening by two people independently.

GitHub repositories retrieved through the API (611) were first triaged by a
script that flagged clear signs of ineligibility: no R code, another programming
language, no README or documentation, fewer than three commits, or less than
10 KB. The script only flagged; the team excluded 532 repositories with a clear
signal before upload. The other 79 were screened in Covidence like all other
records. No other automation or AI was used in screening.

Numbers: 2,442 records identified (Embase 992, MEDLINE 630, Web of Science 549,
OpenAIRE 152, GitHub 79, Zenodo 40); 759 duplicates removed; 1,683 screened on
title and abstract, 611 excluded; 1,072 assessed in full text, 984 excluded; 88
included. OpenAIRE yielded no eligible record.

### Screened fields / blinding

No blinding. Screeners saw the full Covidence record (title, authors, journal and
abstract).

### Used exclusion criteria

Exclusion reasons at full text (number of records): no R code (674), not a
full-length manuscript (125), not open source (99), not a full economic
evaluation (68), not in English (11), no DOI (7).

### Screener instructions

A written criteria document, "Inclusion and exclusion criteria - final version",
defined: what counts as a health economic model and a full economic evaluation;
complete models versus adjunct tools; peer-reviewed publication or HTA report as
the required source; open source as publicly accessible code, regardless of
licence; which files count as R code; and a table of operational criteria for
each screening decision. Its content is summarised under "Inclusion and exclusion
criteria".

### Screening reliability

Two people screened every record independently at title and abstract and at full
text. No agreement statistic is reported.

### Screening reconciliation procedure

Disagreements were resolved in a discussion of the whole team.

### Sampling and sample size

No sampling: all included records are used. Eleven of the 88 records described a
model or package that another record already covered and were merged, leaving 77:
67 models and 10 framework packages.

### Screening procedure justification

Two independent screeners at both stages is the standard for systematic reviews.
The GitHub triage kept clearly ineligible repositories (no R code, no
documentation, placeholders) out of screening; the script only flagged, and
people decided.

### Data management and sharing

The included records, merges and open questions are public as CSV files in the
project repository (https://github.com/ben-geisler/open-source-r). The raw
Covidence exports are not shared, because they contain reviewer names and
free-text notes.

### Miscellaneous screening details

Eight included records carry a doubt about eligibility that arose while papers
and code were collected, for example code available on request only. All eight
were kept and extracted.

For each, a team member examines the source and proposes to keep or exclude it;
the review lead decides. Exclusions at this stage are reported in the flow
diagram with their reasons, as made after extraction.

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
   recorded as runs as is, runs after minor fixes, or does not run. The protocol
   (time limit, what counts as a minor fix) will be added to this registration as
   an update before the check starts.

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
adjudicator is the same model as one of the two extractors and may share its
errors.

A random sample of agreed values will also be extracted by people who cannot see
the AI answer, to estimate the error rate of the AI extraction. The sample size
is not yet decided and will be added as an update to this registration before
that extraction starts.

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
redistributed; repositories are identified by commit hash. The extracted data will be released
under CC BY 4.0.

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

Manuscript results are calculated only from values that have passed
the human check. Corrections to the values of 17 December 2026 are counted and reported.

### Quality assessment

No risk-of-bias tool is applied. This is usual for a scoping review,
and the review does not combine study results. Transparency and reusability of the code are outcomes of the
review. Whether a paper cites the CHEERS reporting standard is recorded, but
adherence to it is not assessed.

### Synthesis plan

Descriptive. Categorical items are reported as counts and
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

All tables and figures are produced by scripts from the human-checked values. A
second team member reruns the scripts and checks the output.

### Synthesis reconciliation procedure

Discrepancies found by the second team member are resolved with the review lead.

### Publication bias analyses

None, as no effects are combined. Models whose code is not public, or whose
repository names no paper, are missed by design. The results therefore describe
openly shared models, not all R models.

### Sensitivity analyses / robustness checks

The main results are repeated without any remaining records of
doubtful eligibility.

### Synthesis procedure justification

The questions are descriptive and the models address different
decision problems, so combining their results would have no meaning.

### Synthesis data management and sharing

Analysis scripts and the tables behind each figure are added to the
project repository, and an archived copy with a DOI is deposited when the
manuscript is submitted.

### Miscellaneous synthesis details

None.
