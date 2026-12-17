# Websites (uio.no)

uio.no runs on the Vortex publishing system; its classes are noted in each component's README.

## Page anatomy

- **Header:** the name logo top left; language switch (NO / EN) and Menu at the right; search ("Search our webpages"). A skip link to the main content comes first.
- **Breadcrumb** (`breadcrumb`, 14px), then `h1` and the `intro`.
- **Left sub-menu** (`left-nav`, 14px `sub-menu`, current item bold on `nav-active`).
- **Body** in the `text-max` column; images full column with captions in `small` `ink-secondary`.
- **Footer:** black, white text, columns of contact, find-us and about-the-site links (cookies, accessibility statement), the full logo.

## Elements and their components

| uio.no element | Component | Notes |
| --- | --- | --- |
| Buttons | `Button` | Normal and black; not to other websites |
| Fact box | `FactBox` | Articles and events; blue tone, black, red; expandable |
| Info box | `InfoBox` | Front pages; few per page |
| Tiles | `Tiles` | Navigation within the site only; not on faculty, department or uio.no front pages |
| Accordion | `Accordion` | h2 or h3 |
| Tables | `Table` | Built from scratch; zebra, sortable, totals |
| Search box | `SearchBox` | |
| Bullet points in columns | `List` | Two or three columns |
| Read more links | `ReadMore` | |
| Feeds | — | Article feed on `blue-light` and event feed on `orange` when items have no picture; three-column event grid. Not built here. |
| Social media icons, feedback function, filtering on cover pages, table of contents, image gallery, front-page cover templates | — | Exist on uio.no; not part of this system yet. |

## Front pages

- Full-width colour rows (`row-tint`, `blue-light`) group content between white rows.
- Unit main pages open on a 21:9 cover photo; centres may use a 16:9 full-width photo with their name over it.
- Study pages lean green: `green` grounds, `green-tone` contact boxes and tiles.
