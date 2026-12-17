# SearchBox

A square search field with a heavy bottom rule and the magnifying-glass button inside its right edge.

## Markup

```html
<form class="uio-search" role="search" action="/search/">
  <label class="uio-sr-only" for="q">Search our webpages</label>
  <input class="uio-search__field" id="q" name="q" type="search" placeholder="Search our webpages">
  <button class="uio-search__submit" type="submit"><span class="uio-sr-only">Search</span></button>
</form>
```

- Field: `action` text (22px/1.3), padding 19px 63px 18px 21px, 1px `field-line` sides and top, 2px `dark` bottom, no radius.
- Always give the field a label (visually hidden is fine) and the button a text alternative.
- On uio.no: `form.vrtx-search-form` with `input.vrtx-search-field`.
