# Button

A full-width, square, left-aligned call to action with the UiO arrow; use it for one clear next step such as logging in or registering for a course.

## Variants

| Class | Looks | Use |
| --- | --- | --- |
| `uio-button` | 1px `dark` frame, `ink` text, black arrow | The normal button: fits most cases (log in, register for a course). |
| `uio-button uio-button-black` | `dark` fill, `on-dark` text, white arrow | When the button must stand out next to other content, such as images. |

## Markup

```html
<a class="uio-button" href="/studies/admission/">Register for the course</a>
<a class="uio-button uio-button-black" href="/apply/">Apply for admission</a>
```

Works on `<a>` and `<button>`. Text is `action` (22px/1.3), padded 19–20px with 60px kept free on the right for the arrow; width fills the column up to `button-max` (450px). Hover and focus slide the normal button's text 30px in (0.2s); the black button turns `dark-hover`. Inside a `uio-on-dark` container the normal button turns white.

## Rules

- Buttons link within UiO: do not point a button at another website (ask the faculty web editor first).
- One button per decision; label with the action ("Register for the course"), sentence case.
- Never round the corners, never centre the label.
- On uio.no (Vortex) the same buttons are `<a class="button">` and `<a class="button-large">`.
