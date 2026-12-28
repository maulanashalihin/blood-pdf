---
name: blood-pdf
description: Produce polished, print-ready PDF documents from HTML templates + JSON data with the blood-browser engine — reports, proposals, invoices, quotations, formal letters, résumés, slides, books, certificates, menus, newsletters, posters, and freeform HTML-to-PDF. Use whenever the user asks to create, make, generate, design, convert, or export a PDF or print-ready document.
---

# blood-pdf

blood-pdf turns an HTML template + JSON data into a PDF using `blood-browser`
(pinned 0.1.12). You — the agent — handle every technical step: setup, data
preparation, rendering, visual QA, and delivery. The user only describes the
document they want.

## Setup (once per machine, executed by the agent)

You execute setup yourself, non-interactively, and report the result.

1. Check first — do not reinstall a healthy toolchain. If `blood-pdf` is
   on PATH, `blood-pdf version` shows the version pinned in this guide,
   and `blood-pdf doctor` passes, the toolchain is already installed: skip
   the download/install below. Only confirm the skill is registered for
   your agent (the skills directories in step 2); if yours is missing,
   run the installer from step 2 anyway — its fast path registers the
   skill without reinstalling anything. Otherwise, download a release
   tarball and its checksum, and verify before extracting:
   ```bash
   REL=https://github.com/maulanashalihin/blood-pdf/releases/download/v0.6.5
   curl -fsSL -O $REL/blood-pdf-0.6.5.tar.gz -O $REL/blood-pdf-0.6.5.tar.gz.sha256
   # verify: recomputed sha256 must equal the first field of the .sha256 file;
   # on mismatch STOP and report — never install unverified bytes.
   tar -xzf blood-pdf-0.6.5.tar.gz
   ```
   (A pre-existing checkout of the repo is equivalent — use its `install.sh`.)
2. Run the installer from the extracted directory: `./install.sh`.
   It ensures `blood-browser` 0.1.12 exists — using one already on PATH, or
   downloading the pinned public release for this platform and verifying its
   SHA-256 — then installs the CLI to `~/.local/bin/blood-pdf` and templates,
   examples, gallery, references, and this guide to
   `~/.local/share/blood-pdf/`. It also registers blood-pdf as a skill in
   every detected agent skills directory (`~/.claude/skills`,
   `~/.config/opencode/skills`, `${CODEX_HOME:-~/.codex}/skills`,
   `~/.agents/skills` — only where that agent's config directory already
   exists), assembling `SKILL.md` + `references/` + `gallery/` +
   `examples/INDEX.md` there so future sessions load the skill
   automatically. The installer is idempotent, and a healthy same-version
   install takes its fast path (no download, no reinstall — skill
   registration, PATH, and doctor still run); pass `--force` only when
   the user asks for a reinstall or repair. It is safe to re-run. Never
   invent your own download/install commands outside this script; for
   platforms without a prebuilt engine, pass `BLOOD_BROWSER_BIN=/path` or
   `BLOOD_BROWSER_URL=… BLOOD_BROWSER_SHA256=…`.
3. Verify: `blood-pdf doctor` must print `PASS engine` and
   `PASS smoke render`. On FAIL, report the doctor output as-is.
4. Tell the user setup is done (or exactly what failed). PATH note: if
   `~/.local/bin` is not on PATH, say so and give the one-line fix — or
   re-run with `./install.sh --add-path` when they agree.

After setup, paths on disk:

```
~/.local/bin/blood-pdf                       CLI
~/.local/share/blood-pdf/templates/          HTML templates + assets/
~/.local/share/blood-pdf/examples/           example JSON + rendered PDFs + INDEX.md
~/.local/share/blood-pdf/gallery/            page previews + overview.png
~/.local/share/blood-pdf/references/         craft, review, engine limits, recipes
~/.local/share/blood-pdf/SKILL.md            this guide
<agent skills dir>/blood-pdf/                registered skill (where detected; installer prints the paths)
```

When no agent skills directory was detected, the installer says so — then
fall back to the plugin/zip/manual registration below. This repo is also
packaged as an agent skill (Claude plugin manifest under
`.claude-plugin/` + `plugins/blood-pdf/`, and a zip release asset
`blood-pdf-skill-<version>.zip`). When working from the skill folder before
setup, read `references/`, `gallery/`, and `examples/INDEX.md` relative to
this file.

## Producing a PDF for the user

1. **Pick a template.** Run `blood-pdf templates`; look at
   `gallery/overview.png` or `examples/INDEX.md` to choose visually. Read the
   template file (the `{{placeholders}}` are its schema) and the matching
   `examples/<name>.json` (complete filled sample). Never guess field names.

   | Template | Paper | For |
   |---|---|---|
   | `laporan` | A4 / Letter | Annual/periodic financial reports: KPIs, income statement, segments, balance sheet, ratios, cash flow |
   | `report` | A4 | General business/project/activity reports: summary, metrics, findings, progress, next steps |
   | `proposal` | A4 | Project or business proposals: objectives, scope, timeline, investment, terms, signatures |
   | `invoice` | A4 / Letter | Invoices with line items, totals, status stamp, payment instructions |
   | `quotation` | A4 | Price quotations: banner header, red total panel, terms, two signature lines |
   | `surat` | A4 / Letter | Formal letters: letterhead, serif body, signature block |
   | `resume` | A4 | One-page CV/résumé: name masthead, profile, experience, sidebar |
   | `slides` | 16:9 | Presentation decks: title slide + content slides with one hero stat each |
   | `buku` | A5 | Books/booklets: framed cover + chapters with drop caps and pull-quotes |
   | `certificate` | A4 landscape | Certificates of completion/achievement: frame, seal, signatures |
   | `menu` | A4 | Restaurant/café menus: cream sheet, dotted leaders, red prices |
   | `newsletter` | A4 | Two-page editorial newsletters: masthead, cover story, sidebar, story rows |
   | `poster` | A3 | Event posters: giant title, ruled info rows, speakers, outline watermark |

   If none fits, don't force it: follow the "starting points" guidance below.

2. **Read the references when choices matter** (installed copy paths):
   - `references/document-types.md` — which template when, genre expectations,
     pitfalls.
   - `references/craft.md` — palette shares, type scales, spacing, tables,
     charts, first-impression rules with numbers.
   - `references/techniques/INDEX.md` (plus `layout.md`, `data-viz.md`,
     `decorative.md`) — copy-ready, engine-tested recipes.
   - `references/engine-limits.md` — supported CSS and known engine gaps.
   - `references/review.md` — blocking defects, 1–10 rubric, fix loop.

### Templates are starting points, not forms

- Repeatable documents (invoices, quotations, monthly reports, same-layout
  letters, CVs): fill data into the built-in template unchanged.
- Bespoke requests (custom brand, different structure, different language,
  unusual length): copy the nearest template and edit its copy/CSS freely —
  or write fresh HTML from scratch. `blood-pdf render` accepts any HTML path,
  with or without `--data`.
- If you copy a template elsewhere, copy `templates/assets/` beside it too
  (relative `src="assets/…"` resolves against the template file).
- Never stretch a template to a paper class it was not designed for (slides
  to A4, poster to A4, book to Letter). Adapt the layout or pick the right
  template.

### Design guidance (what makes output attractive)

Full rules live in `references/craft.md`; the essentials:

**First impression is a requirement, not a bonus.** Page 1 must land within
three seconds: one unmistakable focal point (hero title, oversized key
number, full-bleed cover), strong contrast, generous scale. Calibrate
boldness to the document's purpose: financial reports earn trust through
oversized KPIs and disciplined tables; invoices through one dominant total;
letters through restrained elegance (a flat, formal page *is* the right
first impression there); slides, posters, certificates and covers may be
loud. Check page 1 at thumbnail size before delivering.

- **Colour:** ink carries the page, hairlines organise it, blood red
  (`#c8102e`) is a scalpel — at most ~10% of the page. Tints (`#fbf2f3`) for
  callouts/sidebars; green/amber only for data status. Never body text in red.
- **Type:** sans (`Helvetica Neue, Arial`) for data documents, serif
  (`Georgia`) for reading/formal pieces. Display 26–88pt, section headings
  13.5pt sans / 20–23pt serif, body 9.5–11.5pt, micro-labels 7.5–8.5pt
  uppercase with 1.2–3.5px tracking. Never below 7.5pt.
- **Components:** masthead with double ink rule, KPI strips with sparklines,
  summary callouts, numbered findings/objectives, accounting tables with
  ink grand rows, dark or red total panels, gridlined bar charts, segment
  bars, progress bars, Gantt timeline, drop caps and centered pull-quotes,
  circular stamp, framed certificate/seal, dotted-leader menu rows, dark
  sidebar with quote, outline watermark.
- **Rhythm:** vary page weight (cover, data, prose, closing band); use
  hairlines more than boxes; distribute content so pages are neither half
  empty nor cramped. A page that ends 40% early needs another anchor.
- **Print craft:** `break-inside: avoid` on rows/cards/callouts/quotes/
  signatures; `break-after: avoid` on headings; `break-before: page` on
  deliberate section openers (never an empty page-break div); correct page
  count; A4 and Letter both clean for document templates.

### Paper sizes

`render` accepts `--paper` (default: the template's hint, else `A4`).
Available presets: `A4`, `Letter`, `Legal`, `A3`, or explicit CSS dimensions
(`"338mm 190mm"` for 16:9 slides, `"148mm 210mm"` for A5 booklets).
Choose by document type:

- Reports, proposals, invoices, quotations, letters, résumés, menus,
  newsletters: **A4** (or **Letter** for US readers on `laporan`, `invoice`,
  `surat`).
- Presentations: **16:9 landscape** canvas, not a stretched A4 page.
- Books: **A5** (or a trim size like `152mm 229mm`) with binding margins.
- Certificate: **A4 landscape**; poster: **A3**.
- Built-in hints: `<!-- blood-pdf:paper … -->`; `laporan`/`invoice`/`surat`
  declare no locked size so `--paper Letter` works. For any other paper class
  or size, adapt the layout and QA-render it before delivering.

### Data format

- `{{company.name}}` — dotted-path lookup, **always HTML-escaped** (user
  data containing `<script>` becomes inert text, never code).
- `{{#each items}} ... {{/each}}` — list loop; loops may nest (slides →
  bullets, sections → items, experience → achievements). Inside a loop,
  `{{field}}` resolves against the item first, then outer items, then the
  root; `{{@index}}` is the 1-based index of the innermost loop; `{{.}}` is
  the scalar item itself.
- No conditionals or expressions. Optional visual states are precomputed
  CSS classes in the data (`bar_class`, `row_class`, `note_class`,
  `tag_class`, `slide_class`).
- Values are printed verbatim: number/currency/date formatting is the JSON's
  responsibility (write final strings, e.g. `"Rp163,725,000"`).
- Empty arrays are valid but must exist. Missing keys fail before rendering
  and list **every** missing path at once — fix them in one pass.

3. **Render:** `blood-pdf render <template> --data <data.json> -o <out.pdf>`
   - `--keep-html <path>` saves the substituted HTML for debugging.
   - `--paper Letter` / `"297mm 210mm"` overrides the template hint.
   - `--engine <path>` overrides the binary; `blood-pdf doctor` checks health.

4. **Look-and-fix QA (required before reporting done):**
   - Rasterise every page, e.g. `scripts/preview.sh out.pdf /tmp/preview 110`
     (or `pdftoppm -png -r 110 out.pdf /tmp/preview/page`, `mutool draw`, or
     Python PyMuPDF; on macOS without those, `qlmanage -t` gives page 1).
   - Open the PNGs and **look at them**. Check against `references/review.md`:
     no clipping/overlap, page count matches expectation (invoice, quotation,
     surat, résumé, certificate, menu = 1; laporan, proposal, slides = 3;
     buku = 4; report, newsletter = 2), table rows intact, no stranded
     headings, no `{{` placeholders.
   - Fix every blocking defect and the two weakest rubric scores, then
     re-render once. If no rasteriser exists, say plainly which pages were
     checked and how.

5. **Report back:** PDF path, page count / one-line summary, which template
   or what was customised, and — if you used example values or placeholder
   content — say so explicitly.

## Engine limits you must know

Full list with verified behaviour in `references/engine-limits.md`. Key ones:

- `blood-browser` is a CSS-subset engine, not Chromium: no JavaScript, no
  chart libraries, no CSS Grid. Use static CSS, flex, tables, and CSS/SVG
  charts.
- **Flex `gap` is ignored** (0.1.1 and 0.1.12); use `margin-right`/
  `margin-left` on children.
- `counter(page)` / `counter(pages)` work only in `@page` margin boxes, not
  in page content; `counter-reset: page` is not honoured.
- No external fonts/images/URLs; use system stacks (`Helvetica Neue/Arial`,
  `Georgia`) and local `assets/` SVGs. `@font-face` is untested.
- Templates always render with `--print-background` (CLI passes it); dark
  panels and gradients print correctly.
- Re-check page count after content edits: dense A4 pages can spill on
  Letter (18mm shorter) and a single extra line can push a 1-page document
  to 2 pages.

## Troubleshooting

- `blood-browser not found` → run `./install.sh` (see Setup) or pass
  `--engine` / `BLOOD_BROWSER_BIN`.
- `missing data for placeholder: ...` → add those keys to the JSON; the list
  is complete, so fix all at once.
- `template not found: ...` → check spelling with `blood-pdf templates`, or
  pass a path to your own `.html`.
- Content clipped on the right → a fixed width, negative margin, or oversized
  image exceeds the page margins; check the template width and padding.
- Blank trailing page → remove trailing whitespace/empty elements or empty
  page-break divs; put `break-before: page` on the next heading instead.
- Page 1 spills by a few millimetres → reduce chart height and vertical
  paddings first; never drop body text below 9.5pt.
- Total value invisible on a dark/red panel → a more specific rule is
  setting its colour to ink; set it to white explicitly (see `data-viz.md`).
