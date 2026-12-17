# Extraction pilot: Haiku versus Sonnet extractors

17 December 2026. Codebook v0.1, six records, four independent runs per record.

## Question

Is the cheaper model (Claude Haiku 5.5, `claude-haiku-5-5`) good enough as an
extractor, or is the mid-tier model (Claude Sonnet 5.5, `claude-sonnet-5-5`)
needed?

## Design

- **Records (6), chosen to differ:** #48 Zhou 2025 (applied discrete-event
  simulation, small GitHub repository), #221 Alarid-Escudero 2023 (tutorial,
  cohort model, DARTH repository), #176 Shah 2023 (Markov model, Tanzania,
  DALYs), #2385 heemod with Fabbri 2021 (framework package and one applied
  paper), #149 You 2024 (code printed inside a Word supplement), #2395
  prostata with Karlsson 2021 (microsimulation with a C++ engine).
- **Runs:** each record was extracted four times, by two Haiku runs (h1, h2)
  and two Sonnet runs (s1, s2), each in a fresh context with the same
  instructions (`extraction/EXTRACTOR_INSTRUCTIONS.md`) and no access to the
  other runs. One run answers 24 paper fields and 27 repository fields, so
  306 fields per extractor over the six records.
- **Automatic check:** every quote was looked up in the source text or code
  (`scripts/12_check_extraction.py`).
- **Reference standard:** for the 52 fields on which the four runs did not
  all give the same value, the lead agent (Claude Fable 5.2, `claude-fable-5-2`) judged the distinct
  values against the codebook rule and, where needed, the source. The values
  were labelled A to D without showing which run or model had given them
  (`extraction/pilot/disagreements.csv`, `adjudication.csv`). Fields on which
  all four runs agreed (254) were counted as correct without further checking.
- **Decision rule, fixed before any result was seen:** Haiku is chosen if its
  accuracy is within 3 percentage points of Sonnet's overall and within 5
  points on papers and on code separately, and at most 5% of its quotes fail
  the check.

## Results

| | Haiku | Sonnet |
|---|---|---|
| Accuracy against the reference, all fields | 96.2% | 98.9% |
| Accuracy, paper fields | 95.8% | 99.0% |
| Accuracy, repository fields | 96.6% | 98.8% |
| Quotes not found in the source | 0 of 612 | 0 of 612 |
| Two runs of the same model give the same value | 90.5% | 92.5% |
| Wrong answers per run (of 306) | 11 and 11 | 2 and 5 |

What a pair of extractors delivers before adjudication:

| Pair | Agree and right | Disagree (goes to adjudication) | Agree and wrong (slips through) |
|---|---|---|---|
| Haiku + Haiku | 88.2% | 9.5% | 2.3% |
| Sonnet + Sonnet | 92.2% | 7.5% | 0.3% |
| Haiku + Sonnet | 87.9% | 11.8% | 0.3% |

Of the 52 fields without unanimity, 13 were the same answer in different
words, 20 were cases the codebook did not decide (both readings defensible),
and 19 had a right and a wrong answer.

## Decision

By the letter of the rule Haiku passes, narrowly (2.7 points behind Sonnet
overall). The full extraction nevertheless uses **one Haiku and one Sonnet
extractor per task**. Reason: in a dual-extraction design only the errors on
which both extractors agree go undetected, and a Haiku pair agreed on a wrong
value seven times as often as a mixed pair (2.3% against 0.3%), because the
two Haiku runs tend to make the same mistake. The mixed pair costs less than
two Sonnet runs and sends slightly more fields to adjudication. This departs
from the pre-specified rule in the cautious direction and is reported as such.

## Limits

- Six records and one adjudicator; the differences rest on 22 Haiku and 7
  Sonnet errors.
- The reference standard was set by another AI model, not by a person, and
  unanimous answers were not checked. A human double extraction of a random
  sample is still needed before the accuracy figures are used in the
  manuscript.
- The 0% quote failure rate shows that quotes exist in the source, not that
  they support the value.

## Errors that were instructive

- Three of four runs coded "NHS Foundation Trust" as foundation funding.
- Both Haiku runs missed that reused code acknowledged in the
  acknowledgements is a declared origin, and missed heemod's tunnel states.
- A company paying one author's salary was coded as industry funding by both
  Haiku runs although the rule excludes it.

## Changes to the codebook (v0.2)

The 20 ambiguous cases led to these changes before the full run: a general
convention for code inside `if (FALSE)` blocks; short text values; the time
horizon split into type and stated value; `paradigm` reduced to the dominant
one; `life_table` added as a cycle correction; clearer rules for funding,
intervention type, perspective in tutorials, model type from figures, health
states in simulations, survival inputs, DSA, scenarios, README inputs and
outputs, input data, declared origin, template origin, code location,
package structure, parameters and style framework.
