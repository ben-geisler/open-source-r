# Extraction run of 17 December 2026

Codebook v0.2. This note records what was run and what came out, for the
methods section. How the tool works and how to run it again is in
[extraction.md](extraction.md).

## What was run

- **Units:** 104 papers and 74 code units from 77 records, in 89 tasks
  (a task is one record's first paper and code unit, or up to three further papers).
- **Extractors:** every task was answered twice, once by Claude Haiku 5.5
  (model identifier `claude-haiku-5-5`) and once by Claude Sonnet 5.5
  (`claude-sonnet-5-5`), as subagents of Claude Code with file-reading tools,
  each in a fresh context, following `extraction/EXTRACTOR_INSTRUCTIONS.md`.
  178 runs, none failed. The identifiers were read from the logs of the 178
  agent sessions: all 89 Haiku runs and all 89 Sonnet runs carry them. The run
  was led by Claude Fable 5.2 (`claude-fable-5-2`), which wrote the scripts
  and instructions and started the agents but extracted nothing itself.
- **Check:** `scripts/12_check_extraction.py` looked every quote up in the
  source (paper text in layout and in reading order, supplements, code files).
- **Comparison:** `scripts/14_compare_extractors.py`. A field is agreed when
  both values are the same after normalisation and at least one quote passed
  the check.
- **Adjudication:** one Claude Sonnet 5.5 session (`claude-sonnet-5-5`, all 89 runs) per task with disputed fields,
  following `extraction/ADJUDICATOR_INSTRUCTIONS.md`. The two answers were
  labelled A and B by a hash, so the adjudicator could not tell which model
  had given which.
- **Merge:** `scripts/15_merge_values.py` into `extraction/values.csv`.

## What came out

| | Fields | Share |
|---|---|---|
| Agreed by both extractors | 4133 | 89.9% |
| Decided by the adjudicator | 455 | 9.9% |
| Unresolved (left for a person) | 10 | 0.2% |
| Total | 4598 | |

- Paper fields: 2348 agreed, 245 adjudicated, 7 unresolved.
  Code fields: 1785 agreed, 210 adjudicated, 3 unresolved.
- Of the adjudicated fields, the adjudicator chose one extractor's answer in
  347 (Haiku's in 151, Sonnet's in 196), judged the two
  answers to mean the same in 99, and rejected both in 9.
- Quote check on extractor output: 22 of about 9,200 quotes were not found in
  the source; those fields went to adjudication. Of the adjudicator's own
  quotes, 13 of 455 were not found; these values are kept with a note and
  without the quote.
- Most often disputed: declared_origin (96), parameters (25), disciplines (25), survival_inputs (25), runtime (25), calibration (24), scenario_analysis (19), model_type (18). Free-text
  fields dominate because two correct answers are rarely worded identically.

## Checks by the lead agent

- Twelve adjudicated decisions drawn at random were compared with the
  codebook rule and the quoted evidence; all twelve were defensible.
- "not_reported" and "none" were used interchangeably for `declared_origin`
  and `calibration`; both are stored as "none", as the codebook says.

## What this does not show

- No value has been checked by a person. The pilot (docs/pilot.md) suggests
  that a Haiku and a Sonnet extractor agree on a wrong value in well under 1%
  of fields, but that rests on six records and an AI-set reference standard.
- The adjudicator is the same model as one of the two extractors. It did not
  know which answer was which, but it may share that model's blind spots.
- Agreed absence answers ("not reported", "none") carry no quote and are the
  hardest to verify; reviewers should sample them.
- For framework packages, code fields describe the package and paper fields
  the applied paper.

## Human review

Every value is to be checked by a person against its source, in a shared
workbook or on the site's Review page; see "After the run" in
[extraction.md](extraction.md). Unresolved and adjudicated values are listed
first within each record. A random sample of agreed values, double-extracted
by people, is needed before accuracy figures are reported in the manuscript.
