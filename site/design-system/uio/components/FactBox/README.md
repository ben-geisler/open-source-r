# FactBox

A tinted box that pulls a few facts out of an article or event page; blue tone by default, black or red when it must stand apart.

## Variants

| Class | Ground | Text |
| --- | --- | --- |
| `uio-fact-box` | `blue-tone` | `ink` |
| `uio-fact-box uio-fact-box--black` | `dark` | `on-dark` |
| `uio-fact-box uio-fact-box--red` | `red-light` | `ink` |
| add `uio-fact-box--expandable` | collapses to 320px with a fade and a "Read more" toggle | |

## Markup

```html
<aside class="uio-fact-box">
  <h2>Facts about UiO</h2>
  <p>Founded in 1811, the oldest university in Norway.</p>
</aside>

<aside class="uio-fact-box uio-fact-box--expandable" id="f1">
  <h2>…</h2><p>…</p>
  <button class="uio-fact-box__toggle" aria-expanded="false" aria-controls="f1"><span>Read more</span></button>
</aside>
```

Load `components/bundle.js` and call `UiO.initFactBoxes(root)` (or `UiO.init(root)`); it toggles `is-expanded` on the box, `aria-expanded` on the button and the label (pass `{more, less}` to translate it). Without the script, toggle those yourself. Width is `text-max` (690px); padding 50px 60px; title 28px/1.3 regular with 25px below; paragraphs 10px/25px. Lists inside use `uio-list`.

## Rules

- Use it where part of an article or event needs highlighting, not as decoration.
- Keep it short; prefer the expandable variant over a long box.
- On uio.no: `vrtx-facts-container vrtx-container-right info-fullwidth` plus `info-black`, `info-red`, `toggle-container`.
