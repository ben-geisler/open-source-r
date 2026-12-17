# Layout and spacing

## Shape

- Square: `radius` is 0 everywhere — buttons, boxes, tiles, fields, images. The only round shape is the 40px hit area behind app-header icons.
- Flat: the components use no shadows. Areas are told apart by colour fields and, in tables and accordions, by 1px rules.

## Widths

| Token | Value | Use |
| --- | --- | --- |
| `text-max` | 690px | Article text column, fact boxes, accordions |
| `content-max` | 1000px | h1, introduction, front-page content |
| `page-max` | 1440px | uio.no page frame |
| `left-nav` | 220px | Left sub-menu column |
| `app-max` | 1400px | Application content, with 25px gutters (15px at 1100px and below) |
| `button-max` | 450px | Buttons |

Breakpoints: `bp-mobile` 768px for uio.no; `bp-app` 1100px for applications.

## Spacing

The scale is the site's own: `space-5` `10` `15` `16` `20` `25` `30` `35` `40` `50` `60` `75` `80`. Typical rhythm: h2 60px above / 25px below; h3 30 / 15; h1 40 below; introduction 75 below; boxes padded 50px 60px (fact box) or 35px 50px (info box); controls 20px in from the edge with 60px kept for the arrow; 30px between tile rows.

## States and motion

- Text links: underlined; the underline clears on hover and focus.
- Read-more links and accordion titles: the underline appears on hover; the arrow nudges 0.2em right (0.2s ease-in-out).
- Normal button: the label slides 30px in (0.2s). Black button: fill to `dark-hover`.
- Tiles: `tile` to `tile-hover`. Menu chevrons rotate 180° (0.3s).
- Keyboard focus shows the same change as hover plus a visible outline (Accessibility).
- The source's motion is limited to these transitions.
