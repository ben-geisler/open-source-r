# Typography

## Typefaces

| Role | Face | Token | Use |
| --- | --- | --- | --- |
| Primary profile font | Swiss 721 | `profile-sans` | Regular for main headings, introductions and body; Bold for subheadings; Italic to pick out a sentence or word. |
| Secondary profile font | Suisse BP Serif | `profile-serif` | Regular for quotes, highlighted passages and body text in longer publications. Never titles. |
| Usage fonts | Arial, Times New Roman | `office-sans`, `office-serif` | Arial: PowerPoint, info screens, headings in letters and Word. Times New Roman: body of letters and documents. Built into UiO's templates. |
| Web | Helvetica (Arial fallback) | `sans` | All text on uio.no and in applications. |
| Web serif | Times New Roman | `serif` | Quotes and citations on uio.no. |

The profile fonts are licensed and not freely available; designers, agencies and the Graphic Centre use them. Everyone else uses the usage fonts, which every machine has. No font files ship with this system: `sans` and `serif` resolve to installed faces.

## Web scale

| Style | Size / line | Notes |
| --- | --- | --- |
| `h1` | 50/60px | One per page, max-width `content-max`; 36px at 768px and below |
| `intro` | 28px / 1.5 | Under h1; 24px on mobile |
| `h2` | 36px / 1.3 | 60px above, 25px below; 28px on mobile |
| `h3` | 28px / 1.3 | 30px above, 15px below; 24px on mobile |
| `h4` | 22px / 1.3 | |
| `h5` | 18px / 1.5 bold | The only bold heading |
| `body` | 18px / 1.5 | Running text, lists |
| `action` | 22px / 1.3 | Buttons, tiles, read-more on front pages, accordion titles, search |
| `small` | 16px / 1.5 | Footer, captions, app menus |
| `quote` | 28px / 1.5 serif | Indented 60px |

All headings are regular weight except `h5`; everything is left-aligned and black (`ink`). The design manual's own type table gives older figures (front pages H2 40, H3 31, H4 26, H5 21px; other pages H2 28, H3 23, H4 19 bold, H5 17 bold; citation 31px); the tokens follow the stylesheet uio.no runs today.

## Rules

- Left-align everything; never justify or centre body text.
- Titles in regular weight. Bold and italic only for single words or short phrases.
- Serif for quotes and highlighted passages only.
- Lists: 27px line, square bullets (`List`).
- Presentations: 24 pt or larger, never below 18 pt (`slide-text`, `slide-min`).
