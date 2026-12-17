# Colour

The palette is drawn from the campus: **black** from the name, **red** from the seal with Apollon, **orange** from the brick buildings and the clock tower, **green** from the parks, **blue** from stone and architecture. Each hue has a full, a light and a tone step, plus grey, yellow and white.

## Palette

| Token | Name | HEX | RGB | CMYK | Pantone |
| --- | --- | --- | --- | --- | --- |
| `seal-red` | Red (seal colour) | #B60000 | 182 0 0 | 19 100 100 11 | 3517C |
| `black` | Black (logo colour) | #000000 | 0 0 0 | 0 0 0 100 | Black 6C |
| `grey` | Grey | #B2B3B7 | 178 179 183 | 2 2 0 28 | Cool Gray 5 C |
| `blue` | Blue | #3E31D6 | 62 49 214 | 88 77 0 0 | 293C |
| `blue-light` | Light blue | #86A4F7 | 134 164 247 | 44 33 0 3 | 7453C |
| `blue-tone` | Blue tone | #E6ECFF | 230 236 255 | 11 6 0 0 | 657C |
| `green` | Green | #2EC483 | 46 196 131 | 69 0 62 0 | 7723C |
| `green-light` | Light green | #6CE1AB | 108 225 171 | 55 0 46 0 | 337 C |
| `green-tone` | Green tone | #CEFFDF | 206 255 223 | 23 0 22 0 | 566C |
| `red` | Red | #DD0000 | 222 0 0 | 3 100 100 1 | 485 C |
| `red-light` | Light red | #FB6666 | 251 102 102 | 0 72 50 0 | 701 C |
| `red-tone` | Red tone | #FEE0E0 | 254 224 224 | 0 17 9 0 | 705 C |
| `orange` | Orange | #FEA11B | 254 161 27 | 0 44 90 0 | 1375C |
| `orange-light` | Light orange | #FDCB87 | 253 203 135 | 0 25 53 0 | 712 C |
| `orange-tone` | Orange tone | #FFE8D4 | 255 232 212 | 0 12 18 0 | 9220 C |
| `yellow` | Yellow | #FFFEA7 | 255 254 167 | 4 0 44 0 | 25% PMS Yellow |

## Rules

- Every palette colour is free to use, alone or in combination — except `seal-red`, which is kept for diplomas.
- Colours may be made transparent; check the contrast of whatever text then sits on them.
- Large flat fields carry the profile; prefer them to thin accents. The only gradient in the system is the expandable fact box's fade of its own colour.
- Text on colour: `ink` on everything light; `on-dark` on `black`, `dark`, `blue`, `seal-red`; on `red` white text, or black only at 18 pt / 24px and up. See Accessibility.

## Where uio.no uses them

- `blue-tone` — default and expandable fact boxes. `red-light` — red fact box, red info and link boxes.
- `blue-light` — article feed when articles have no picture; coloured front-page rows. `orange` — event feed when events have no picture.
- `green` — study content (programme and course pages, semester tiles, the My Studies app); `green-tone` — contact boxes and tiles on study programmes.
- `grey` — the grey info box for small crises. `black` / `dark` — footer, black button, black info and fact boxes.
- `blue` — the information notification in applications; the manual's link colour in body text.

## Web roles

The live site adds a few working colours, all in `tokens.json`: `dark` (#18191C, the near-black of buttons, boxes and app bars) with `dark-hover`; `tile` / `tile-hover` for navigation tiles; `zebra`, `line` and `rule` for tables and accordions; `ink-secondary` and `ink-muted` for captions and dates; `nav-active` for the sub-menu; `link-accent` for the accordion sign on hover. The uio.no front page currently sets its top band in `frontpage-navy` with `frontpage-peach` type — these two are not in the manual's palette; use them only to match that page.
