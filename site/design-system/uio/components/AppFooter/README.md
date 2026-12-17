# AppFooter

The mandatory bottom of every UiO web application: application name, terms, help, contact and responsible unit on dark, closed by the full UiO logo.

## Markup

```html
<footer class="uio-app-footer"><div class="uio-app-wrapper">
  <div class="uio-app-footer__name">Application name</div>
  <div class="uio-app-footer__grid">
    <div><h2>Terms</h2><ul><li><a href="…">Privacy policy</a></li><li><a href="…">Accessibility statement</a></li></ul></div>
    <div><h2>Help</h2><ul><li><a href="…">User guide</a></li></ul></div>
    <div><h2>Contact</h2><p>Email and/or phone for support</p></div>
    <div><h2>Responsible unit</h2><ul><li><a href="…">Unit name</a></li></ul></div>
  </div>
  <img class="uio-app-footer__logo" src="uio-full-logo-en-neg.svg" alt="University of Oslo">
</div></footer>
```

- `dark` ground, `on-dark` text at 16px; 50px top, 25px bottom.
- App name 30px/1.2 (23px at 1100px and below), 50px above the columns.
- Columns: auto-fit, min 250px, 20px × 40px gaps; headings `label-caps` (12px, 0.12em, uppercase); links stack with 5px between and lose their underline on hover.
- Full logo, negative, 62px tall, 80px below the columns.
- All four groups are mandatory; terms always include the privacy and accessibility statements.
