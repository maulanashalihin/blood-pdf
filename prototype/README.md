# Experiment: HTML via blood-browser (`exp/html-blood-browser`)

Approach: the report is written as HTML/CSS (the same file as the
WeasyPrint/Chromium baseline in `financial-report/html/report.html`), then
rendered to PDF by **`blood-browser`** — the Blood ecosystem's headless
browser already installed on this machine (`~/.local/bin/blood-browser`),
using its native `pdf` command.

## How to run

```bash
cd prototype
./make.sh     # blood-browser pdf --paper A4 --print-background --margin "16mm 16mm 18mm 16mm"
```

Decisive flags: `--paper A4`, `--print-background` (without it the navy band
and KPI cards lose their backgrounds), `--margin` with four values
(top right bottom left).

## Measured results (this machine)

- 3 A4 pages, PDF 1.7, 50,411 bytes (±49 KB), `Producer: blood-browser`,
  title taken from the document `<title>`
- Compose time: first run 0.18s; repeated identical runs 0.01–0.06s
  (warm engine/render cache — there is no cache flag in `--help`; the honest
  number is the first run). For comparison: WeasyPrint 1.30s, Chromium 1.88s
  for the exact same HTML (RESEARCH.md Section 4)
- Visual quality: nearly indistinguishable from the WeasyPrint/Chromium
  outputs — flex KPI cards, accounting tables, bar charts, zebra rows, and
  the `@page @bottom-center` footer ("Page X of 3") all render correctly
  and singly (no need for the built-in `--header-footer` flag)

## Findings during construction

1. **blood-browser's print engine honors the CSS subset we used** — including
   CSS Paged Media margin boxes, which was precisely the pain point in older
   Chromium (doubled footers). This experiment's best finding: the HTML path
   no longer depends on foreign Chromium/WeasyPrint.
2. **Its limit remains its own subset interpreter** (JS/CSS subset, documented
   in this machine's AGENTS.md). Heavy JS charts or advanced CSS can fail
   silently — static reports like this one are safe, complex JS dashboards
   are not necessarily.
3. The extreme warm speed changes agent-loop economics: identical re-renders
   are nearly free, so HTML design iteration can be very tight.

## Short assessment

HTML-via-blood-browser is the strongest candidate for the "flowing document"
track: top-tier visual quality, fastest in its class, and — most importantly —
**drawn by the Blood ecosystem's own browser**, not a foreign one.
Its debt is engine-subset conformance: every new CSS/JS feature a template
touches must be verified per page, never assumed.
