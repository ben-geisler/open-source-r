---
version: 1
slug: "site-src-pages-index-astro"
primary_target: "site/src/pages/index.astro"
related_targets: []
---

---
version: 1
slug: "site-src-pages-index-astro"
primary_target: "site/src/pages/index.astro"
related_targets: []
---

---
version: 1
slug: "site-src-pages-index-astro"
primary_target: "site/src/pages/index.astro"
related_targets: []
---

# Catalogue site (all routes under site/src/pages)

Scope: the whole static site. Visitor mode: Operate for the catalogue, model pages and review; Read for methods.
Audience and job: health economists finding a reusable R model; reviewers checking extracted values; article readers verifying a table cell.
Content: 77 records, 83 fields per record (the manuscript's 65 items; 52 of them answered by AI extractors per paper or code unit) with verbatim evidence, scripted code metrics, open queries.
Constraints: University of Oslo design system (application frame, palette, square corners, flat fields, left-aligned type); static, no backend; no copyrighted text beyond short evidence quotes.
Decided without the owner present (they asked for the build to proceed): structure and direction below. Unresolved: licence, public launch date, whether UiO's logo may be used on a github.io address.

## Direction contract

THESIS: The table is the product. The first screen is the working catalogue, already filterable, and every value on the site opens onto the sentence or line of code it came from. It refuses the report-style landing page with a hero, headline statistics and cards.

OWN-WORLD: UiO application frame: dark identity bar, app name row, black footer. One full-width blue field (#3E31D6, white text) carries the page title and the filters; below it white ground, 1px grey rules, zebra rows, Helvetica/Arial, regular-weight headings, square corners throughout. Evidence sits in blue-tone boxes with the quote in the serif face. Status is a word plus a square mark: green for agreed, orange for adjudicated, red-light for unresolved, grey for computed.

STORY: The visitor sees how many models exist, narrows to theirs by type, disease or package, opens one, and reads the evidence under any value. They leave knowing whether the code is usable and how far to trust each cell.

FIRST VIEWPORT: Desktop 1440 by 900: header (about 150px); blue field about 220px tall with a one-sentence h1 at 50px on the left spanning 1000px, and one row of filters beneath it (search field, model type, disease area, class); directly below, the table header and at least six rows. On a phone each record is a short block with its values folded under the title and a Sort by select. The primary action is the search field.

FORM: Filter-first index. Pinned by the request, not rolled: "displaying the studies with their meta data (make them sortable etc.) and the extraction items" and "we will use the UiO designsystem". The filters are search, model type, disease area, health-economics package and licence; the model/framework class is a checkbox on the count line. seed: none (pinned)

SIGNATURE INTERACTION: Selecting a value opens its evidence in place: the row unfolds to show the quote, its location, how the value was obtained, and a link to the source at the pinned commit.
