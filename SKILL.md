---
name: blood-pdf
description: Render HTML templates (invoice, laporan, surat) to PDF via blood-browser. Use when the user asks to create/make/generate a PDF document, invoice, report, or formal letter, or to convert HTML to PDF.
---

# blood-pdf

PDF documents are produced from an HTML template + JSON data using the
`blood-browser` binary (pinned version 0.1.1). You (the agent) handle every
technical step; the user only describes the document they want.

## Setup (once per machine, executed by the agent)

You (the agent) execute the setup yourself, non-interactively, and
report the result. Steps:

1. Get a release tarball + its checksum and verify before extracting:
   ```bash
   REL=https://github.com/maulanashalihin/blood-pdf/releases/download/v0.5.0
   curl -fsSL -O $REL/blood-pdf-0.5.0.tar.gz -O $REL/blood-pdf-0.5.0.tar.gz.sha256
   # verify: recomputed sha256 must equal the first field of the .sha256 file;
   # on mismatch STOP and report — never install unverified bytes.
   tar -xzf blood-pdf-0.5.0.tar.gz
   ```
   (A pre-existing checkout of the repo is equivalent — use its `install.sh`.)
2. Run the installer from the extracted directory: `./install.sh`
   It ensures the `blood-browser` engine exists (already on PATH, or via
   `BLOOD_BROWSER_BIN`, or `BLOOD_BROWSER_URL` + `BLOOD_BROWSER_SHA256`),
   installs the CLI to `~/.local/bin/blood-pdf` and templates to
   `~/.local/share/blood-pdf/templates`, then smoke-tests. It is idempotent:
   re-running it when everything is in place is safe. Never invent your own
   download/install commands outside this script.
3. Verify: `blood-pdf doctor` must print `PASS engine` and
   `PASS smoke render`. On FAIL, report the doctor output as-is.
4. Tell the user setup is done (or exactly what failed). PATH note: if
   `~/.local/bin` is not on the user's PATH, say so and give the one-line
   fix — or re-run with `./install.sh --add-path` when they agree.

## Producing a PDF for the user

1. Pick a template: run `blood-pdf templates` — it lists every installed
   template with a one-line description. Built-ins:
   - `laporan` — multi-page financial report (KPIs, income statement,
     balance sheet, ratios, cash flow). Use for periodic or company
     financial reports.
   - `invoice` — payment demand with line items and totals. Use for bills.
   - `surat` — formal letter with letterhead and signature. Use for
     official correspondence.
   - `slides` — presentation deck, 16:9 landscape (title + content slides
     with stats). Use for pitch decks and slide handouts.
   - `buku` — book layout, A5 with binding margins, chapters and
     paragraphs. Use for books and long-form reading documents.
   - `poster` — large-format event poster, A3. Use for announcements.
   Before filling any template, read its file in `templates/` (the
   `{{placeholder}}` names are the schema) and its matching
   `examples/<name>.json` (a complete filled sample to copy the structure
   from). Never guess field names. If none of the built-ins fits the
   request, use the "starting points" guidance directly below instead of
   forcing a fit.

### Templates are starting points, not forms

- Repeatable documents (invoices, periodic reports, same-layout letters):
  fill data into the built-in template unchanged.
- Bespoke requests (custom design, different structure or branding): copy
  the nearest template and edit its structure/CSS freely — or write fresh
  HTML from scratch. `blood-pdf render` accepts any HTML path, with or
  without `--data`.
- Never force a user's request into the closest template when the design
  intent differs: adapt the template or create new HTML.

### Design guidance (what makes output attractive)

**First impression is a requirement, not a bonus.** The first page must
land within seconds: one unmistakable focal point (a hero title, an
oversized key number, or a full-bleed cover), strong contrast, and
generous scale — never a flat wall of small, equal-weight text. Calibrate
boldness to the document's purpose: financial reports earn trust through
oversized KPIs and disciplined tables; invoices through one dominant
total; letters through restrained elegance (a flat, formal page *is* the
correct first impression there); slides and posters may be loud;
book covers should look like book covers. When delivering, check the
first page at thumbnail size: if the focal point does not read instantly,
enlarge it before anything else.

Templates provide rhythm and components; **you** choose the composition
for each document. Prefer assembling from the proven vocabulary over
inventing raw CSS per page:

- **Hierarchy first:** one focal point per page (a big number, a title, a
  chart). Kickers/eyebrows (small letter-spaced labels in accent red) announce
  sections; never let two elements compete at the same weight.
- **Components:** KPI strips with sparklines, callout boxes, accounting
  tables (uppercase header labels, hairline rules, zebra rows, an ink-dark
  grand-total row), gridlined CSS bar charts for quarterly/segment data, a
  hero-stat panel on slides (one number per slide), a circular status stamp
  on invoices, centered pull-quotes in books, and cover art from
  `templates/assets/` for slides/posters. Copy the nearest template and
  recombine these instead of hand-drawing new primitives.
- **Typography:** sans for data documents, serif for books; keep the
  template's scale (display > heading > body > caption) and never below
  8pt print size. Generous white space is part of the design, not waste.
- **Page rhythm:** vary page types within one document — cover, content,
  data, divider/quote — instead of repeating one layout. Consistency is
  carried by margins, footers, palette, and type, not by identical pages.
- **Print craft:** headings must not strand at a page bottom, tables may
  split but rows must not, and every page-size claim must be QA-rendered.

### Paper sizes

`render` accepts `--paper` (default `A4`). Available values: the engine
presets `A4`, `Letter`, `Legal`, `A3`, or explicit CSS dimensions
(e.g. `--paper "338mm 190mm"` for 16:9 slides, `--paper "148mm 210mm"`
for A5 booklets). Choose by document type:

- Reports, invoices, letters: **A4** (or **Letter** for US readers).
- Presentations/slides: **16:9 landscape** dimensions — these need a
  template designed for that canvas, not a stretched A4 template.
- Books/booklets: **A5** or a trim size such as `152mm 229mm` (6×9 in),
  with a template that has binding-appropriate margins.

The built-in templates are designed per paper class and declare their
default paper in a `<!-- blood-pdf:paper … -->` hint (CLI `--paper`
overrides it): `laporan`/`invoice`/`surat` are A4/Letter portrait,
`slides` is 16:9 landscape, `buku` is A5, `poster` is A3. For any other
paper class, adapt the template's layout to that size and QA-render it
before delivering.
2. Write the JSON data to match the template placeholders. Syntax:
   - `{{company.name}}` — dotted-path lookup, **always HTML-escaped**
     (user data containing `<script>` becomes inert text, never code).
   - `{{#each items}} ... {{/each}}` — list loop; inside it, `{{field}}`
     resolves against the item first, then the root; `{{@index}}` is the
     1-based index. Nested loops are not supported.
   - Values are displayed as-is: number/currency/date formatting is the
     responsibility of the JSON data (write the final strings), not the template.
3. Render: `blood-pdf render <template> --data <data.json> -o <out.pdf>`
   - Missing data keys are reported as one combined list — complete the
     data file and render again (never guess values).
   - `--keep-html <path>` saves the substituted HTML for debugging.
4. Visual QA before reporting done (required for user documents):
   render a preview of the first page, e.g.
   `blood-browser screenshot --viewport 900x1200 -o /tmp/preview.png file://<rendered-html>`
   (or open the PDF) and check it yourself: no clipped or overlapping text,
   tables inside the margins, footer page numbers correct.
5. Report back: PDF path, page count / short summary, and anything that is
   still placeholder/example data, when applicable.

## Engine limits you must know

- `blood-browser` is a JavaScript/CSS subset interpreter: templates that
  depend on heavy JavaScript (chart libraries), complex CSS Grid, or
  animations are unreliable. Use static CSS, flex, HTML tables, and
  CSS-bar or inline-SVG charts.
- Always render with `--print-background` (the CLI already does);
  navy bands and cards lose their backgrounds without it.
- Fonts: rely on the `Helvetica Neue, Arial, sans-serif` stack. Custom
  fonts via `@font-face` with local files are a later path — test per case.

## Troubleshooting

- `blood-browser not found` → run `./install.sh` (see Setup).
- `missing data for placeholder: ...` → add those keys to the JSON.
- PDF clipped on the right → template content wider than the margins;
  shrink fonts/images or check the CLI `--margin`.
- Blank trailing page → remove excess whitespace/`<br>` at the template end.
