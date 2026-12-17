# Table

A plain data table with a light frame and row rules, bold left-aligned headers, and optional zebra rows.

## Markup

```html
<table class="uio-table uio-table--zebra">
  <thead><tr><th>Faculty</th><th>Students</th></tr></thead>
  <tbody><tr><td>Humanities</td><td>5 600</td></tr></tbody>
</table>
```

- Frame and rules 1px `line`; cells padded 16px 20px; header cells bold; `body` text.
- `uio-table--zebra` tints odd rows `zebra`.
- Numbers: a space as thousands separator, ",-" after amounts ("125 000,-"), a period for decimals ("59.99").
- Build tables from scratch; never paste them from Word or Excel.
- On uio.no the classes are `uio-zebra`, `sortable`, `table-sum`, `retro`, `table-wide-overflow`, `responsive-min-width`, `fixed-layout`.
