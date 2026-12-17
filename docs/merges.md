# Merged records and the framework class

Covidence review 757586 has 88 included records. Eleven of them were folded
into another record because they describe the same model or package, which
leaves **77 study folders**. Ten of the 77 are classed as frameworks
(general-purpose packages) and the other 67 as models.

Both decisions were made by the review lead on 16 and 17 December 2026. The
machine-readable versions are `data/manifest/merges.csv` and
`data/manifest/classes.csv`; this note explains them.

## What a merge does

- The merged record's repositories and papers move into the surviving folder.
  Nothing is deleted except exact duplicates (the same repository cloned
  twice, the same paper by DOI).
- The surviving record lists the absorbed Covidence numbers in
  `records.csv`, column `merged_covidence_ids`.
- Its folder keeps the absorbed record's metadata as `merged_record_<number>.json`.
- In `code_links.csv` and `paper_links.csv` the column `source_record` shows
  which Covidence record a repository or paper originally came from. A
  repository that was the main one of an absorbed record has role `merged`;
  each surviving record keeps exactly one `primary` code location.
- Covidence itself is unchanged. All 88 records are still "included" there.

## The eleven merges

| Absorbed | Into | Why |
|---|---|---|
| 2442 RuohanCHEN01/Cost-effectiveness-Analysis | 735 Chen 2025 | The repository of that paper. The Covidence record 735 carries the SSRN preprint DOI; the uploaded PDF is the published article (Influenza Other Respir Viruses 2026). |
| 2379 ronhandels/prodemos | 2292 Handels 2026 | The repository of that paper. |
| 2390 NiklausMeier/HB_CE_microsimulation | 159 Meier 2024 | The repository of that paper. |
| 2400 aphp/heemod | 2385 pierucci/heemod | Same package: the AP-HP copy. |
| 2404 cran/heemod | 2385 pierucci/heemod | Same package: read-only CRAN mirror. |
| 2405 cran/hesim | 2383 hesim-dev/hesim | Same package: read-only CRAN mirror. |
| 2394 HealthInformaticsUT/TrajectoryMarkovAnalysis | 96 Haug 2024 | Its only paper is Haug 2024, and it is the package that study's own code (HeartFailureTrajectoryCostStudy) uses. |
| 2372 Roche/Global-HTA-Evidence-Open | 2377 Roche/descem | Both are linked to the same NIHR HTA report (10.3310/GJHT1811). The report names descem by URL; the other repository is a collection of Roche packages. |
| 2417 n8thangreen/HEdtree-dev | 2416 petedodd/HEdtree | Development copy of the same package, citing the same papers. |
| 2370 mclements/microsimulation | 2395 mclements/prostata | The simulation framework underneath the prostata model; the two share their papers. |
| 2399 Bogdasayen/prostata-exploration | 2395 mclements/prostata | Derived from prostata; its one paper names only the upstream repository. |

## Points to check

1. **Which repository is primary.** For heemod the surviving primary is
   `pierucci/heemod` (the original); `aphp/heemod` was pushed more recently and
   may be the maintained one. For record 2395 the primary is `prostata` (the
   model), with `microsimulation` and `prostata-exploration` alongside. Repository
   items are extracted from the primary only unless you say otherwise. To
   change a primary, swap the roles in `data/manifest/code_links.csv`.
2. **PRISMA reporting.** The flow diagram can report 88 records included and
   77 unique models or packages after merging, with this table as the
   supplementary explanation. If you prefer to do the merging in Covidence
   ("Merge as study" on the Extraction page), the numbers in `merges.csv` tell
   you which pairs.
3. **Record 2395 is a model, not a framework**, although it now contains the
   `microsimulation` package. Say so if you would rather keep the package as
   its own framework record; the merge is reversible (see below).
4. **Paper counts grew through merging.** heemod now lists 10 papers and one
   citation that could not be identified, prostata 6, hesim 5.

## The framework class

These ten records are general-purpose packages, not a model of one decision
problem. They are extracted like the others (repository items for the package,
paper items for each applied paper) but reported as their own category and
kept out of the model-level tables.

| Record | Package |
|---|---|
| 2377 | Roche/descem (with Global-HTA-Evidence-Open) |
| 2383 | hesim |
| 2385 | heemod |
| 2401 | heRoMod |
| 2407 | BCEA |
| 2412 | dampack |
| 2415 | rdecision |
| 2416 | HEdtree |
| 2429 | EVSI |
| 2430 | missingHE |

Packages that implement one specific model stay in the model class: DepMod
(record 30) and epicR (record 357).

One caveat: for the applied papers listed under a framework, the paper's own
model code is usually not in the package repository. Paper items describe that
paper; repository items describe the package, not the paper's model.

## Undoing a merge

Delete the row from `data/manifest/merges.csv`, then rebuild the two folders:
run `scripts/01_build_manifest.py` and `scripts/02_clone_repos.py`, and move
the papers that came from the absorbed record (see `source_record` in
`paper_links.csv`) back by hand. Ask before doing this in bulk.
