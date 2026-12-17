# The extraction tool: how it works and how to run it

The 65 items of the extraction sheet are answered for every paper and every
code base by a pipeline of scripts and AI agents. This note describes the
parts, how to run them, and what the run depends on. What came out of the run
of 17 December 2026 is in [extraction_run.md](extraction_run.md); why two
different models are used is in [pilot.md](pilot.md).

## What is general and what is specific

| Part | Depends on |
|---|---|
| Codebook, task files, checker, comparison, merge (`extraction/`, `scripts/10` to `15`) | Nothing but Python and poppler's `pdftotext`. Not tied to an institution or to an AI vendor |
| The instructions for extractors and adjudicators (`extraction/*_INSTRUCTIONS.md`) | Plain text. Any agent that can read and search files and write one JSON file can follow them |
| Launching the agents (`extraction/workflows/*.js`) | **Claude Code**: its workflow tool and its model names. With another tool, start one agent per job with the same prompt |
| The models | **Claude Haiku 5.5 and Claude Sonnet 5.5** (`claude-haiku-5-5`, `claude-sonnet-5-5`) in this run. The design needs two *different* models, not these two |
| Scripted items (`scripts/20` to `24`) | Python, R with `lintr` and `cyclocomp`, and the public APIs of GitHub, OpenAlex and the World Bank. R's location is set per machine |

Nothing in the extraction is specific to the University of Oslo.

## The parts

| Part | File | What it is |
|---|---|---|
| Codebook | `extraction/codebook.yaml` | The contract. The 65 items as 83 fields; for each field the unit it is asked of (paper, code, record), the route (script, AI, both, person), the allowed answers and the decision rule |
| Text | `scripts/10_prepare_text.py` | Papers, supplements and code printed inside documents as plain text with page markers, so that a quote can be found and a page named |
| Tasks | `scripts/11_make_tasks.py` → `extraction/tasks/<task>.json` | One job: a record's first paper and its code, or up to three further papers. Lists the sources to read and the fields to answer |
| Extractor instructions | `extraction/EXTRACTOR_INSTRUCTIONS.md` | How to work, the rules for values and for evidence, the output format |
| Checker | `scripts/12_check_extraction.py` | Looks every quote up in the source and checks every value against the allowed answers |
| Comparison | `scripts/14_compare_extractors.py` | Marks each field agreed or disputed and writes the adjudication files with the two answers as A and B |
| Adjudicator instructions | `extraction/ADJUDICATOR_INSTRUCTIONS.md` | How to decide a disputed field from the source |
| Merge | `scripts/15_merge_values.py` → `extraction/values.csv` | One row per record, unit and field with value, quote, location, status and what each extractor said |

## The rules that make it trustworthy

1. **Every value needs evidence**: a word-for-word quote and its place (a page,
   or a file and line at the pinned commit). An absence ("not reported",
   "none") needs a note saying where the extractor looked.
2. **Quotes are checked by a script, not by trust.** A quote is compared with
   the source after everything except letters and digits is removed, so line
   breaks and hyphenation do not matter but words and order do. A quote that is
   not in the source invalidates the value.
3. **Two extractors, two different models, no contact.** Each job is done once
   by each model, in a fresh session that is told not to read the other's
   output. Only errors that both make go unnoticed, and two different models
   share far fewer errors than two runs of the same model (pilot: 0.3% against 2.3%).
4. **Blind adjudication.** Which extractor is "A" is decided by a hash per
   field, and the key is stored apart from the adjudication files
   (`data/cache/adjudication_keys/`), which is all the adjudicator is pointed
   to. The adjudicator goes back to the source
   and may answer A, B, both, neither or unresolved.
5. **Sources are data.** Text in a paper or a README that reads like an
   instruction is ignored and reported. No code from a repository is run.
6. **A person has the last word.** Every value is then checked by a person
   (see "After the run").

## Running it

All commands are run from the repository root.

```sh
# 1. Text and tasks
python -I scripts/10_prepare_text.py
uv run --no-project --with pyyaml python -I scripts/11_make_tasks.py

# 2. Two extractors per task. Each writes extraction/raw/<task>__h.json or __s.json
#    Claude Code: run extraction/workflows/dual_extraction.js with the task ids as input.
#    Other tools: one agent per task and model with the prompt in that file.

# 3. Check every quote and value
uv run --no-project --with pyyaml python -I scripts/12_check_extraction.py extraction/raw

# 4. Compare; writes extraction/adjudication/<task>.json for tasks with disputed fields
uv run --no-project --with pyyaml python -I scripts/14_compare_extractors.py

# 5. One adjudicator per such task. Each writes extraction/adjudication/<task>__adj.json
#    Claude Code: run extraction/workflows/adjudication.js.

# 6. Merge; the adjudicator's quotes are checked here too
uv run --no-project --with pyyaml python -I scripts/15_merge_values.py

# 7. Scripted items, then the site data
python -I scripts/20_repo_metrics.py && Rscript scripts/21_r_metrics.R
python -I scripts/22_paper_metadata.py && python -I scripts/23_code_similarity.py && python -I scripts/24_income_groups.py
uv run --no-project --with pyyaml --with openpyxl python -I scripts/30_build_site_data.py
```

Never accept extractor output without step 3. Do not let the lead of the run
look at one extractor's values and then brief the other.

### Adding a paper or a record later

When a missing paper arrives (file it with `scripts/08` and `06`), rerun steps
1 to 6 for the affected task only: the extractors and the adjudicator are
started for that task id, and the checker, comparison and merge are rerun as a
whole. They read every file in `extraction/raw/`, so earlier results are kept.

### Changing the codebook

Change the rule in `extraction/codebook.yaml` first, raise the version, and
say in the commit which fields are affected. Values extracted under the old
rule must be extracted again or flagged. The pilot found some twenty cases the
rules did not decide; they were settled this way before the full run (v0.1 to v0.2).

## What the run cost

| Step | Agent runs | Tokens (all agents together) |
|---|---|---|
| Pilot: 6 records, 4 runs each | 24 | not recorded |
| Extraction: 89 tasks, 2 extractors | 178 | about 26.3 million |
| Adjudication: 89 tasks | 89 | about 5.7 million |
| Six papers extracted again (see extraction_run.md) | 12 + 6 | about 1.7 million |

Up to six agents ran at a time. No run failed.

## What is not committed

`extraction/raw/` and `extraction/adjudication/` (the agents' own files) are
git-ignored because their quotes contain authors' e-mail addresses.
`extraction/values.csv` is the merged table with those addresses masked. The
session logs of the agents stay on the machine that ran them; they are where
the exact model identifiers were read from.

## After the run

Every value is checked by a person against its source: right, wrong (with the
corrected value and where it was found) or unsure. `scripts/17_build_internship_package.py`
builds the shared workbook and the record files for the checkers,
the site's Review page offers the same check in the browser, and
`scripts/18_import_review.py` reads both back in. Corrections and inclusion
decisions are taken by the review lead.

## Limits to keep in mind

- The quote check shows that a quote exists, not that it supports the value.
- About four values in ten are absences or overall judgements and carry no quote.
- The adjudicator is the same model as one of the two extractors.
- Free-text fields are disputed far more often than fields with fixed answers,
  because two correct answers are rarely worded the same.
- The pilot's reference answers were set by a third AI model (Claude Fable
  5.2), not by a person.
