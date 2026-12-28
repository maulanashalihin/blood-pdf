# Document catalogue — when to use which template

13 built-in templates cover every paper class in `AGENTS.md`. Read the
template file for the exact placeholder schema and copy the matching
`examples/<name>.json` (installed at `~/.local/share/blood-pdf/examples/`).

| Template | Paper | Example pages | Use for | Key visual anchors |
|---|---|---|---|---|
| `laporan` | A4 / Letter | 3 | Financial reports: KPIs, income statement, segments, balance sheet, ratios, cash flow | Masthead + single-line 29pt title + 4-KPI strip with sparklines + quarterly chart + ink grand rows |
| `report` | A4 | 2 | General business / project / activity reports (non-financial) | Masthead + summary callout + 4 metric cards + numbered findings + progress bars + next-steps table |
| `proposal` | A4 | 3 | Project or business proposals with scope, timeline, investment, sign-off | Big title + summary + numbered objectives + ink "at a glance" band + Gantt timeline + investment table + signature block |
| `invoice` | A4 / Letter | 1 | Payment demands with line items | Right-aligned INVOICE, red number, dark Total Due panel, circular PAID-style stamp, payment box |
| `quotation` | A4 | 1 | Price quotations / offers before an order | Dark header banner, red estimated-total panel, numbered terms, two signature lines |
| `surat` | A4 / Letter | 1 | Formal correspondence (letters) | Restrained letterhead, double rule with red segment, serif body, red-bar subject, signature rule |
| `resume` | A4 | 1 | CV / résumé (one page) | 38pt name, red uppercase headline, 4-column contact strip, tinted sidebar with red top rule, experience timeline |
| `slides` | 16:9 (338.7×190.5mm) | 3 | Pitch decks, presentation handouts | Burgundy gradient title slide with arc cover art; content slides with 44pt headline, 3 bullets, one 60pt hero stat |
| `buku` | A5 (148×210mm) | 4 | Books / booklets with chapters | Title Zone art cover (illustration + ink serif title + red rule; `references/book-cover.md`); quiet book interior — calm chapter opener, epigraph, indented justified prose (`references/book-interior.md`); full books use `references/interiors/01-novel-front.html` + `01-novel-body.html` |
| `certificate` | A4 landscape (297×210mm) | 1 | Certificates of completion / achievement | Burgundy outer frame, cream paper, double border, 36pt serif title, 40pt recipient, 27mm seal, two signatures |
| `menu` | A4 | 1 | Restaurant / café menu | Full-bleed cream sheet, 42pt serif title, dotted leaders, red prices, italic dish notes, section notes |
| `newsletter` | A4 | 2 | Editorial newsletter / magazine brief | Newspaper masthead, 35pt serif cover headline, drop cap, dark "In this issue" sidebar with quote, page-2 story rows + burgundy closing band |
| `poster` | A3 (297×420mm) | 1 | Event posters / announcements | Burgundy gradient, 88pt uppercase title, ruled info rows, numbered speakers, outlined year watermark |

## Choosing the right template

- **Financial numbers in statements** → `laporan`. **Any other report** →
  `report`. Do not force a marketing or project report into `laporan`'s
  accounting schema.
- **Payment request** → `invoice`. **Pre-purchase offer** → `quotation`.
  A quote becomes an invoice only after acceptance; never reuse invoice
  text for a quote.
- **Letter** → `surat` (formal, serif, one page). If the user wants a memo
  or internal notice, adapt `surat` (shorter header, add "MEMORANDUM") or
  `report` for longer.
- **One-page personal profile** → `resume`. For academic CVs with
  publications, extend `resume` or use freeform HTML with the same type
  system.
- **Landscape slides** → `slides`; never stretch an A4 template to 16:9.
  **Printed handout poster** → `poster`; for a simple flyer at A4, adapt
  `poster` to A4 with the same hierarchy.
- **Reading material** → `buku` for A5 chapters; a full book (cover +
  half-title, title page, imprint, epigraph, contents + flowing chapters)
  uses the `references/interiors/01-novel-*.html` layouts and the merge
  recipe in `references/interiors/INDEX.md`; `newsletter` for 2-page
  editorial pieces with multiple stories.
- **Formal recognition** → `certificate` (landscape); do not put a
  certificate in portrait or on a dark full page.
- **Food & drink lists** → `menu`; adapt the cream palette and serif type
  for wine lists or event programme cards.

## Template sizes & defaults

- Template paper hints are declared as `<!-- blood-pdf:paper ... -->`;
  `blood-pdf render` uses them when `--paper` is not passed.
- A4/Letter templates (`laporan`, `invoice`, `surat` plus A4 `report`,
  `proposal`, `resume`, `quotation`, `menu`, `newsletter`) are designed for
  portrait A4; `--paper Letter` works on `laporan`, `invoice`, `surat`
  (QA-rendered both sizes). If you pass Letter to the other A4 templates,
  re-check page breaks — Letter is 18mm shorter.
- Landscape/other classes: `slides` 16:9, `buku` A5, `certificate` A4
  landscape, `poster` A3. Do not force these into A4 without re-designing
  the layout for the new canvas.

## Extending or customizing

- Copy a template to a project folder, copy `templates/assets/` beside it
  if it uses SVG assets, edit copy/layout/CSS freely, and render with
  `blood-pdf render ./my-template.html --data data.json -o out.pdf`.
- Keep the design system tokens (`--ink`, `--red`, `--line`, etc.) and the
  four-level type scale even when changing brand colours — replace `--red`
  with the client's accent rather than scattering raw hex values.
- Bespoke documents (invitations, forms, academic CVs, certificates with
  different languages) are best written as freeform HTML with the same
  tokens and the techniques in `references/techniques/`.
