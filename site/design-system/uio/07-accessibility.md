# Accessibility

Everything UiO publishes — on uio.no, in Canvas, in Inspera, in applications and presentations — must meet the universal-design requirements. Contrast between text and ground matters most.

## Text on palette colours (WCAG 2)

| Ground | Black text | White text |
| --- | --- | --- |
| `white` | AAA 21:1 | — |
| `grey`, `yellow`, `blue-light`, `blue-tone`, `green`, `green-light`, `green-tone`, `red-light`, `red-tone`, `orange`, `orange-light`, `orange-tone` | AAA (7.2–20:1) | fails |
| `red` | only at 18 pt / 24px and up (4.1:1) | AA 5.2:1, AAA at 18 pt+ |
| `blue` | fails | AAA 8.0:1 |
| `seal-red` | fails | AAA 7.0:1 |
| `black`, `dark` | — | AAA 21:1 / 17.6:1 |

The same palette colours used as **text on black** pass AAA, except `red` (large text only). For coloured text on a coloured ground, check the pair (≥ 4.5:1, or 3:1 at 24px+); for example `blue` on `blue-tone` is 6.8:1.

Source values that sit under 3:1 and are kept exact: `rule` (#9B9B9B, accordion rules, 2.8:1) and `field-line` (search field sides). Neither carries meaning alone: the accordion's title and the field's 2px `dark` bottom border do.

## Focus

uio.no signals focus with the hover change (underline, slide, darker fill). This system adds a visible 2px solid outline, 3px off the element, in `ink` — `on-dark` inside dark boxes, bars and banners. Keep it; do not remove outlines.

## Presentations

- Strong contrast between text and background; use the pairs above.
- Text 24 pt or larger, never under 18 pt; a clean sans (Arial).
- Few words and few elements per slide; use punctuation; give every slide a title.
- No text directly on images, no images of text, alt text on every image.
- Graphs never rely on colour alone: add line styles, patterns or labels.

## Web and applications

- Headings in order; accordion titles are real `h2`/`h3` with a button inside.
- Every image has alt text; decorative ones `alt=""` (the seal beside the name, for example).
- Search fields have labels; icon buttons have text alternatives (`uio-sr-only`).
- A skip link ("Skip to main content") comes first in every application.
- Every application footer links its accessibility statement.
