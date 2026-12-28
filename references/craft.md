# Craft rules: what makes a blood-pdf document look designed

All templates share one visual system: **warm-black ink carries the page,
hairlines organise it, and blood red is a scalpel — never a paint bucket.**
These rules are what separate a designed document from a filled-in form.

## 1. Colour with intent

| Role | Token | Hex | Use |
|---|---|---|---|
| Ink | `--ink` | `#1b1215` | Headlines, rule lines, dark panels, table grand rows |
| Body | `--body` | `#43323a` | Body text |
| Muted | `--muted` | `#7d626a` | Secondary text, subtitles, table headers |
| Faint | `--faint` | `#a98b92` | Micro-labels, footers, footnotes |
| Hairline | `--line` | `#e7d5d9` | Section rules, table borders, dividers |
| Soft line | `--line-soft` | `#f1e4e7` | Inner row separators |
| Accent | `--red` | `#c8102e` | Focal accents: kickers, numbers, bars, stamp, one rule |
| Deep | `--deep` | `#7a0c1f` | Covers, title slides, certificate frames, closing bands |
| Tint | `--tint` | `#fbf2f3` | Callouts, sidebars, summary boxes, highlight rows |
| Positive | `--green` | `#0e7a5f` | Positive financial deltas / on-track status only |
| Warning | `--amber` | `#a85b1e` | Risk, at-risk, negative variance only |

Area budget on a typical page: **60–70% paper, 20–25% ink/text, ≤10% red.**
Cream paper (`#fbf6ee`) is allowed for menu/certificate/book interiors only.

- Never set body copy in red. Red text is for short bold labels, numbers,
  kickers, and single-word emphasis.
- One accent moment per page: a hero number, a rule, a stamp, or a bar —
  not all at once competing.
- Green and amber are semantic, never decorative.
- On ink or burgundy panels, text is white; secondary text is rose
  (`#f3c6cc`, `#c99aa2`), never grey.

## 2. Type with a clear scale

Two families only, chosen by document genre:

- **Data/documents** (reports, proposals, invoices, quotations, resumes,
  slides, posters, newsletters' labels): `"Helvetica Neue", Arial, sans-serif`.
- **Reading/formal** (books, letters, certificates, menus, newsletter body):
  `Georgia, "Times New Roman", serif`.

| Level | Sans size | Serif size | Notes |
|---|---|---|---|
| Display / hero | 29–88pt | 34–46pt | Tight tracking (-0.3 to -0.6px) on large sans; line-height 1.0–1.12 |
| Page title (h1) | 26–36pt | 24–34pt | Weight 800 sans / 700 serif |
| Section heading (h2) | 13.5pt | 20–23pt | Sans: 800, 1px hairline below; serif: 700 |
| Body | 9.5–11pt | 10.4–11.5pt | Sans line-height 1.5; serif 1.6–1.7 |
| Secondary | 9–9.5pt | 12–13pt lead/standfirst | Muted colour |
| Micro / labels | 7.5–8.5pt | 9–10pt | UPPERCASE, letter-spacing 1.2–3.5px; footers may be 7.5pt — never below 7.5pt |

Rules:
- Uppercase micro-labels always get letter-spacing (1.2–2.6px). Never track
  body text.
- Keep the hierarchy unambiguous: at most 4 visible sizes on one page plus
  micro-labels. If everything is bold, nothing is.
- Justify only in books/newsletters (with `hyphens: auto`); ragged-right for
  letters, reports, and slides.
- Set dual-tone headlines deliberately: one ink word + one red word/number
  (e.g. `Annual Financial Report ` + red `2026`) or a red kicker above an
  ink headline.
- No faux italic/bold synthesis; only regular/bold/italic Georgia and
  Helvetica faces.

## 3. Layout, space, and rules

- Margins (inside `@page`): A4/Letter documents `14–16mm`; A5 books
  `17mm 16mm 18mm 19mm` (binding side wider); A4 landscape certificate
  full-bleed frame; slides `0` with internal padding `24mm 22mm 18mm 22mm`.
- Rhythm is built from **hairlines, not boxes**. Reach for a border or
  background only for callouts, metric cards, sidebars, and totals.
- Standard rule vocabulary: `1px solid var(--line)` section divider;
  `2px solid var(--ink)` table top rule; `5px double var(--ink)` masthead
  rule; `3px solid var(--red)` accent bar on a callout or stat heading.
- Mastheads are rows, not banners: brand mark (red 10px square) + uppercase
  company name on the left, document type + number on the right, closed by
  the double rule. Banners (dark fills) are reserved for quotation headers,
  sidebar panels, CTA bands, covers, and title slides.
- Vertical rhythm: section heading margin-top 18–24px; heading→content
  10–12px; list items 5–7px apart for dense docs, 8mm+ for menus.
- Empty space is intentional only when the page still reads as composed.
  A first page that ends 40% above the bottom edge needs another anchor
  (summary band, KPI strip, callout, stat), not stretched margins.
- Two-column layouts use flex with explicit width/padding on children —
  never rely on flex `gap` (unsupported, see `engine-limits.md`).

## 4. Tables and numbers

- Right-align numeric columns; left-align text; keep table headers at 8pt
  uppercase, letter-spaced, muted, sitting on a 2px ink top rule.
- Row dividers: `1px solid var(--line-soft)`. Subtotals: bold with
  `background: var(--tint-2)` and a 1px ink top border. Grand totals: an
  ink row with white text (reports) or a coloured panel (invoice ink /
  quotation red).
- Never split a row across pages (`break-inside: avoid` on `tbody tr`).
- Prefer 4–6 columns maximum on A4; move long descriptions into a second
  line inside the same cell (bold title + muted detail) as `proposal` does.
- Negative amounts in parentheses, muted faint; positive deltas green only
  for explicit `+x%` changes. Never colour every number.
- Numeric alignment is tabular by eye: keep consistent decimals and symbols
  in the data itself (the template prints values verbatim).

## 5. Charts and data displays

- **Vertical bars** (`laporan`): 56px bars, last bar in ink, chart area with
  a 2px ink baseline and `repeating-linear-gradient` gridlines every 44px,
  value labels bold above each bar, category labels below. Chart sits in a
  hairline-bordered box with a title/subtitle header row.
- **Horizontal segments / progress bars**: track `--line-soft` or tinted;
  fill in red/deep/rose gradient family; numeric value at the right in bold
  ink. On `report`, show status tags (green ON TRACK / amber AT RISK) next to
  the percentage — status text, not colour alone.
- **KPIs**: label 8pt caps muted, value 24–27pt ink (`laporan`) or 21pt in
  bordered cards (`report`), note 9pt green/muted; optional sparkline of 5px
  bars, final bar in ink.
- **Gantt timelines** (`proposal`): name column 46mm, track flex with 12px
  height, bar offset/width as inline `margin-left`/`width` percentages,
  period label 26mm right-aligned. Add scale labels (Week 1 / 6 / 12).
- **Stamps & seals**: invoice uses a circular double-ring stamp rotated
  -12° in red; certificate uses a static SVG seal at 27mm. Use one stamp per
  document, never two.

## 6. Genre expectations (calibrate boldness to purpose)

| Document | Paper | First-impression anchor | Tone |
|---|---|---|---|
| `laporan` | A4 / Letter, 3 pp | Masthead + 29pt single-line title + 4-KPI strip + chart | Disciplined, audited |
| `report` | A4, 2 pp | Masthead + title + summary callout + 4 metric cards | Clear, factual |
| `proposal` | A4, 3 pp | Title + summary + numbered objectives + ink “glance” band | Persuasive, structured |
| `invoice` | A4, 1 p | Right-aligned INVOICE + red number, dark total panel, stamp | Precise, uncompromising |
| `quotation` | A4, 1 p | Dark header banner + red estimated-total panel + signature lines | Confident, formal offer |
| `surat` | A4, 1 p | Restrained letterhead, red rule, serif letter body, signature line | Quiet, formal |
| `resume` | A4, 1 p | 38pt name + red headline + tinted sidebar with red top rule | Personal, crisp |
| `slides` | 16:9 | Burgundy gradient title slide + one 60pt hero stat per content slide | Bold, sparse |
| `buku` | A5 | Title Zone art cover (illustration, ink serif title, red rule); quiet prose interior — epigraph, raised initial, indented paragraphs; see `book-cover.md` + `book-interior.md` | Literary, calm |
| `certificate` | A4 landscape | Burgundy frame, cream paper, 36pt serif title, 40pt recipient, seal | Ceremonial, generous |
| `menu` | A4 | Cream paper, 42pt serif title, dotted leaders, red prices | Appetising, editorial |
| `newsletter` | A4, 2 pp | Newspaper masthead, 35pt serif headline, dark sidebar with quote | Journalistic, dense |
| `poster` | A3 | 88pt uppercase title, ruled info rows, outlined year watermark | Loud, typographic |

Do not make a letter look like a pitch deck or an invoice look like a
certificate. Boldness is calibrated per class; restraint in a letter is a
feature, not a failure of nerve.

## 7. First impression & print craft

- **Three-second test:** render page 1, shrink it to thumbnail size. Can you
  name the focal point instantly? If it reads as a wall of equal-weight
  text, enlarge the title/hero number or add contrast before anything else.
- One focal point per page, and page 1 is the strongest.
- `break-inside: avoid` on: callouts, tables rows, cards, signature blocks,
  quotes, metric strips, stamps, seals.
- `break-after: avoid` on section headings so they never strand at a page
  bottom.
- Start major numbered sections with `break-before: page` only when they
  are deliberately full-page sections — never leave a blank page.
- Every template that claims A4/Letter must render the example in **both**
  sizes with identical page count and no overflow.
- Footnotes: 8.5pt faint text behind a hairline; keep them separate from
  the running footer (`@bottom-center` page numbers).
- No placeholder text, lorem ipsum, or orphan trailing pages in delivered
  documents. On the first delivery, tell the user which data is example
  data if they have not supplied their own.

## 8. Assets

- `templates/assets/cover-art.svg` — concentric arcs for title slides,
  posters, dark covers (rose/red arcs on transparent).
- `templates/assets/ornament.svg` — hairline + diamond rule ornament (legacy; the `buku` cover no longer uses it).
- `templates/assets/seal.svg` — circular seal for certificates.
- Relative `src` paths resolve against the template file: the CLI writes
  the rendered HTML beside the template. When copying a template elsewhere,
  copy `assets/` too.
- No stock photography or external URLs by default; if a user supplies a
  photo, crop it to a fixed aspect box and keep the ink/red type system.
