---
name: blood-pdf
description: Render HTML templates (invoice, laporan, surat) to PDF via blood-browser. Use when the user asks to create/make/generate a PDF document, invoice, report, or formal letter, or to convert HTML to PDF.
---

# blood-pdf

PDF documents are produced from an HTML template + JSON data using the
`blood-browser` binary (pinned version 0.1.1). You (the agent) handle every
technical step; the user only describes the document they want.

## Setup (once per machine)

1. From a checkout of the blood-pdf repository, run `./install.sh`.
   The script ensures `blood-browser` exists (already installed, or provided
   via `BLOOD_BROWSER_BIN`, or `BLOOD_BROWSER_URL` + `BLOOD_BROWSER_SHA256`),
   installs the `blood-pdf` CLI and templates to
   `~/.local/bin` + `~/.local/share/blood-pdf/templates`, then smoke-tests.
2. Verify: `blood-pdf doctor` must print `PASS engine` and
   `PASS smoke render`. On FAIL, report it as-is — never invent your own
   download commands outside `install.sh`.
3. The installer is idempotent: running it again when everything is already
   in place is safe.

## Producing a PDF for the user

1. Pick a template: `blood-pdf templates` (built in: `laporan`, `invoice`, `surat`).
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
