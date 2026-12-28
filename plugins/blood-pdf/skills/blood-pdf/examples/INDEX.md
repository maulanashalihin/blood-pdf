# Examples index

Every built-in template ships with a complete example JSON and a rendered
PDF. Open `../gallery/overview.png` for the whole family at a glance, or
`../gallery/<name>.png` for the first page of a single example. All example
data is fictional; copy a JSON file, replace the values, and render.

| Preview | Template | Paper · pages | Use when | Data | PDF |
|---|---|---|---|---|---|
| [laporan](../gallery/laporan.png) | `laporan` | A4 / Letter · 3 | Annual or periodic financial report (KPIs, statements, ratios, cash flow) | [laporan.json](laporan.json) | [laporan.pdf](laporan.pdf) |
| [report](../gallery/report.png) | `report` | A4 · 2 | General business, project, or activity report with metrics and next steps | [report.json](report.json) | [report.pdf](report.pdf) |
| [proposal](../gallery/proposal.png) | `proposal` | A4 · 3 | Project or business proposal with scope, timeline, investment, sign-off | [proposal.json](proposal.json) | [proposal.pdf](proposal.pdf) |
| [invoice](../gallery/invoice.png) | `invoice` | A4 / Letter · 1 | Invoice with line items, totals, status stamp, payment instructions | [invoice.json](invoice.json) | [invoice.pdf](invoice.pdf) |
| [quotation](../gallery/quotation.png) | `quotation` | A4 · 1 | Price quotation before an order, with terms and acceptance lines | [quotation.json](quotation.json) | [quotation.pdf](quotation.pdf) |
| [surat](../gallery/surat.png) | `surat` | A4 / Letter · 1 | Formal letter with letterhead, subject, body, signature | [surat.json](surat.json) | [surat.pdf](surat.pdf) |
| [resume](../gallery/resume.png) | `resume` | A4 · 1 | One-page CV / résumé with profile, experience, sidebar | [resume.json](resume.json) | [resume.pdf](resume.pdf) |
| [newsletter](../gallery/newsletter.png) | `newsletter` | A4 · 2 | Editorial newsletter with cover story, dark sidebar, more stories | [newsletter.json](newsletter.json) | [newsletter.pdf](newsletter.pdf) |
| [menu](../gallery/menu.png) | `menu` | A4 · 1 | Restaurant or café menu on a cream sheet with dotted leaders | [menu.json](menu.json) | [menu.pdf](menu.pdf) |
| [certificate](../gallery/certificate.png) | `certificate` | A4 landscape · 1 | Certificate of completion/achievement with frame and seal | [certificate.json](certificate.json) | [certificate.pdf](certificate.pdf) |
| [slides](../gallery/slides.png) | `slides` | 16:9 · 3 | Presentation deck: title slide + content slides with hero stats | [slides.json](slides.json) | [slides.pdf](slides.pdf) |
| [buku](../gallery/buku.png) | `buku` | A5 · 4 | Book with Title Zone art cover, quiet prose chapters (epigraph, raised initial, indented paragraphs) | [buku.json](buku.json) | [buku.pdf](buku.pdf) |
| [poster](../gallery/poster.png) | `poster` | A3 · 1 | Event poster: giant title, ruled info rows, speakers, watermark | [poster.json](poster.json) | [poster.pdf](poster.pdf) |

## How examples relate to the templates

- The JSON files are complete, valid inputs for their template — the
  placeholder names in `templates/<name>.html` are the schema.
- Page counts above are for the example data; longer content can flow to
  more pages on the multi-page templates. The one-page documents are
  designed to stay on one page with normal-length content.
- Missing keys fail with a single combined list of every missing path; fix
  them all at once and re-render.
- For freeform documents, copy a template (plus `templates/assets/` if used)
  and edit the HTML/CSS; `blood-pdf render ./path.html --data data.json`
  works with any HTML file.
