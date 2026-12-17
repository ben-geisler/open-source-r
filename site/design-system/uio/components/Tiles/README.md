# Tiles

Square navigation tiles in two or three columns for the links of one website's front page, each with an arrow and an optional one-line description.

## Markup

```html
<ul class="uio-tiles">
  <li><a href="/about/designmanual/logo/">Logo<span class="uio-tiles__desc">Name and seal</span></a></li>
  <li><a href="/about/designmanual/colours/">Colour palette</a></li>
</ul>
```

- Two columns by default (20px gutter, 30px between rows); `uio-tiles--three` for three; `uio-tiles--one` for a single 590px column. One column at 768px and below.
- Tile: `tile` ground, `tile-hover` on hover/focus, `action` text (22px/1.3), padding 25px 60px 25px 20px, arrow 26 × 16px at the right.
- On a coloured row use `uio-tiles--on-colour` (white tiles); on study-programme pages `uio-tiles--study` (`green-tone`).

## Rules

- Only for navigation within the tile's own website (exception: semester folders on study pages).
- Not on the front pages of faculties, departments or uio.no itself.
- On uio.no: a bullet list in a full-width box with `navigation-links` (`navigation-links-three-columns`).
