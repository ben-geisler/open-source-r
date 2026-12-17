The University of Oslo is the oldest university in Norway, and its graphic profile shows that history with confidence in the research of today and tomorrow. The profile (renewed 2021) has four elements — the logo (name and seal), sixteen colours, a small set of typefaces, and photographs — set as large flat colour fields, square corners and left-aligned type. Everything UiO publishes, from uio.no and its applications to slides and posters, uses this one profile.

## Five things to remember

1. **Show the whole logo.** The logo is the name *and* the seal with Apollon. On UiO's own material the two may be split — name top left, seal bottom right (`BrandPanel`). In formal, external and partner contexts use the complete logo (`uio-full-logo-*`), black or white, on white or on a palette colour.
2. **Use only UiO's colours.** Large coloured surfaces carry the profile. Combine the palette freely and playfully (`blue`, `green`, `orange`, `red-light` and their light and tone steps), but never use a colour outside `tokens.json`. `seal-red` belongs to diplomas.
3. **Use the profile fonts, left-aligned.** Sans for headings and text, serif for quotes. Titles are regular weight; bold and italic only pick out a single word or phrase.
4. **Use engaging UiO photographs.** Photos carry atmosphere and emotion, often with the university's architecture. Illustration is only for scientific or academic content that a photo cannot show.
5. **Make it accessible.** Text-to-ground contrast comes first: use the pairs in Accessibility. Presentations have their own size and colour rules.

## Using this system

- **Tokens** are CSS custom properties from `tokens.json` (`var(--blue)`, `var(--space-20)`, `var(--font-sans)`). There is one light theme. Text is `ink` on white and every light palette colour, and `on-dark` on `black`, `dark`, `blue`, `seal-red`, `red` and `frontpage-navy`; each colour's note gives its contrast.
- **Components** are plain CSS classes in `components/bundle.css` (load it after the tokens). Each component's README gives the markup and the matching uio.no (Vortex) class. `components/bundle.js` is a small dependency-free script, `window.UiO`: `UiO.init(root)` wires the expandable `FactBox`, `Accordion`, `AppHeader` menus and `Notification` close buttons.
- **Web pages:** `body` 18px/1.5 in `sans`, text column `text-max` (690px), headings `h1`–`h5`, links `link` (underlined; the underline clears on hover). Calls to action are `Button`; onward links are `ReadMore` with the UiO arrow.
- **Applications built at UiO** always use `AppHeader` and `AppFooter` around their own content.
- **Graphic material** (posters, screens, social images): a palette field with the name top left and the seal bottom right — `BrandPanel` — and a UiO photograph where it helps.
- **Assets:** logos in `assets/Logos` (`-pos` = black, `-neg` = white, English `en` and Norwegian `no`), web icons in `assets/Icons`, application icons in `assets/App-icons`.

## Voice and naming

- The institution is **University of Oslo** in English and **Universitetet i Oslo** in Norwegian; the short form is **UiO**. UiO works in Norwegian (bokmål) and English: use the logo file in the language of the material; apps switch with `html lang` (`nb` / `en`).
- Headings and labels are sentence case and plain: "Design manual for the University of Oslo", "Five things to remember when using UiO's graphic profile", "Find staff and students".
- Images and words are natural, credible and honest — pride in a 200-year history seen from today, never glorified.
- Buttons and links name the destination or the action: "Register for the course", "Find faculties, departments and centres".
- All units appear under the one UiO logo: never design a logo or brand for a faculty, department, centre or project (Brand architecture).
