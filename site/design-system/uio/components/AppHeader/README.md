# AppHeader

The mandatory top of every web application built at UiO: a dark identity bar with the UiO name, then the application name with language and user menus.

## Markup

```html
<header>
  <a class="uio-skip-link" href="#app-main">Skip to main content</a>
  <div class="uio-app-header__identity"><div class="uio-app-wrapper">
    <a class="uio-app-header__logo" href="https://www.uio.no/english/"><img src="uio-name-en-neg.svg" alt="uio.no"></a>
  </div></div>
  <div class="uio-app-header__core"><div class="uio-app-wrapper">
    <div class="uio-app-header__name"><a href="/">Application name</a></div>
    <button class="uio-app-header__menu-toggle" aria-expanded="false" aria-controls="menu"><span class="uio-sr-only">Menu</span></button>
    <nav class="uio-app-header__menu" id="menu">
      <div class="uio-app-menu">
        <button class="uio-app-menu__button uio-app-menu__button--language" aria-expanded="false" aria-controls="lang"><span class="uio-app-menu__label">Language</span></button>
        <ul class="uio-app-menu__list" id="lang" hidden>
          <li><button class="uio-app-menu__item">Norsk</button></li>
          <li><button class="uio-app-menu__item" aria-current="true">English</button></li>
        </ul>
      </div>
      …user menu with <button class="uio-app-menu__item uio-app-menu__item--log-out">Log out</button>
    </nav>
  </div></div>
</header>
```

- Identity bar: `dark`, 20px padding, the name logo (`uio-name-en-neg` / `uio-name-no-neg`, matching `html lang`) 28px tall, linking to uio.no.
- Core: application name (`app-name`, 30px/1.2; 23px at 1100px and below) linking to the app's front page — or its post-login front page; drop the link if there is none. Bottom rule 1px `app-rule`; at least 90px tall.
- Menus: 16px; 40px circular icon slots (globe, user, chevron that flips when open); dropdown panels with a 1px `border` frame, 15px padding. Language selection only if the app is multilingual; log out sits at the bottom of the user menu.
- At 1100px and below the menus hide behind the settings button (`uio-app-header__menu-toggle`): `is-menu-open` on `uio-app-header__core` swaps the app name for the stacked, bold menus. `UiO.initAppHeader(root)` from `components/bundle.js` wires the toggle and the dropdowns (Escape and outside clicks close them).
- Source: github.com/unioslo/uio-app-profil (header CSS and JS).
