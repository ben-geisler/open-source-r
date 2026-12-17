# Product

<!-- impeccable:product-schema 1 -->

All facts below are inferred from the project brief and repository (the owner asked for the build to proceed without an interview on 17 December 2026). Correct anything that is wrong.

## Platform

web

## Stack

Astro, static output, deployed to GitHub Pages by GitHub Actions (owner's choice after a recommendation). No backend.

## Users

- Health economists and modellers looking for an open-source R model to learn from, reuse or adapt. They arrive with a disease area, a model type or a package in mind and want to judge quickly whether a model's code is usable.
- The review team (lead and MA interns at HELED, University of Oslo) checking AI-extracted values against papers and code.
- Readers of the eventual journal article who follow a link to inspect the evidence behind a table cell.

## Product Purpose

A public catalogue of the open-source R decision-analytic models identified in a systematic review, with the 65 extraction items for each model and the evidence (verbatim quote and location) behind every value. Success: a visitor can find the models relevant to them in under a minute and can verify any value against its source; a reviewer can accept or correct every value without leaving the page.

## Positioning

Every value is traceable to a quote in the paper or a line of code at a pinned commit, and the page says how the value was obtained (script, two AI extractors in agreement, adjudicated, or reviewed by a person).

## Operating Context

Desk use on a laptop, alongside the paper PDF and the repository on GitHub. Reviewers work through one model at a time with the codebook open.

## Capabilities and Constraints

- Sortable, filterable catalogue of 77 records (67 models, 10 framework packages).
- One page per record: papers, code locations with commit, extraction values grouped by the manuscript's exhibits, open queries.
- Visualisations of the corpus (model family and code similarity, transparency items, repository activity, settings, packages).
- Methods: sources searched, pipeline, codebook, pilot, how AI was used.
- Review mode: reviewer decisions are stored in the browser and exported as a file; there is no server.
- Only committed, non-copyrighted data reaches the site: no paper PDFs, no abstracts, no reviewer names.
- The site is public since 17 December 2026 and asks search engines not to index it until people have checked the values. Undecided: the licence of the site and data.

## Brand Commitments

University of Oslo design system (site/design-system/uio): application frame with AppHeader and AppFooter, the UiO palette only, square corners, flat colour fields, left-aligned type, sentence-case plain language. No project logo or separate brand.

## Evidence on Hand

data/manifest (records, links, merges, queries), extraction/ (codebook, values, scripted metrics, pilot), docs/. No photographs. The UiO logo files are not in the repository copy of the design system.

## Product Principles

1. Evidence before summary: a value without its quote is not shown as fact.
2. Say how each value was obtained and whether a person has checked it.
3. The table is the product; charts answer questions the table cannot.
4. Nothing is hidden: unresolved values, eligibility queries and merged records are visible.

## Accessibility & Inclusion

UiO universal-design requirements: WCAG 2.1 AA, visible focus, skip link, charts never rely on colour alone, an accessibility statement linked from the footer.
