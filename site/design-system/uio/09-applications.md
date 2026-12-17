# Applications

Every web application developed at UiO has the same frame so users always know they are at UiO. Exemptions (technical or resource reasons) are applied for through the design manual; the deadline to adopt the frame was 1 June 2023.

## Structure

1. **Top** — `AppHeader`: identity bar with the UiO name, then the application name and menus. Mandatory.
2. **Main content** — the application's own area. No formal rules beyond the profile's fonts and colours (this system). Top padding 25px, bottom 50px; do not change the side gutters.
3. **Bottom** — `AppFooter`: application name, terms (privacy and accessibility statements, terms of use if any), help (user guide), contact (email and/or phone for support), responsible unit (linked). Mandatory.

Language selection and log in / log out appear only if the application supports them: language at the right of the header, log out at the bottom of the user menu. Notifications (`Notification`) sit under the header.

## Details

- The application name links to the app's front page (or its front page after login); no front page, no link.
- Mobile applications show the UiO logo on their main page; it is optional on sub-pages.
- Base size: `body` 18px; menus and footer 16px. Wrapper `app-max` 1400px with 25px gutters, 15px at `bp-app` (1100px) and below, where the menus fold behind the settings button.
- Change the main area and its stylesheet; override rather than edit the header and footer, so framework updates can be applied.
- The reference implementation is the open template github.com/unioslo/uio-app-profil (HTML, CSS, JS and these icons).
