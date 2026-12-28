# Research: PDF creation tools for AI agents

Date: 28 December 2026
Context: finding the best PDF creation tool for use by AI agents, then
comparing empirically by producing the same report with six tools.

## Executive summary

- **Visual quality (ranking):** 1) WeasyPrint, 2) Chromium/Playwright, 3) PyMuPDF,
  4) ReportLab, 5) Typst, 6) LaTeX (Tectonic). WeasyPrint and Chromium share the
  same HTML source, so their difference is purely the pagination engine, not design.
- **Performance (compose time, warm runs):** Typst 0.05s and ReportLab 0.09s are
  fastest; Chromium 1.88s is slowest. All under 2 seconds for a 3-page document.
- **Recommended default stack for AI agents:** Typst for structured documents/text
  reports, WeasyPrint for branded HTML/CSS reports, Chromium for pixel-exact web
  output (including JS charts), PyMuPDF/ReportLab for precise coordinate-based
  drawing. Avoid LaTeX as the default (heavy setup, font pitfalls under Tectonic).
- **Forensic finding:** the file `Database-2026-Items-report.pdf`, claimed to be
  made with PyMuPDF, was actually rendered by HeadlessChrome
  (`Producer: Skia/PDF m159`, `Creator: …HeadlessChrome/159.0.0.0`).
  Details and methodology caveats in section 6.

## 1. Comparison method

One report was rebuilt with six generators:

- **Subject:** "2026 Annual Financial Report — PT Arus Nusantara Tbk", fictional
  illustrative data in IDR billions (revenue 4,280; EBITDA 732; net profit 375;
  income statement, balance sheet, key ratios, cash flow, segments, and the
  quarterly chart all tie out arithmetically).
- **Design held constant:** navy `#0F2A44` + teal `#139487` palette, 3-page
  structure (p1: header band + 4 KPI cards + highlights + quarterly chart +
  callout; p2: income statement + segments; p3: balance sheet + ratios + cash
  flow), numbered footers.
- **Generators tested:** Typst 0.15.1, WeasyPrint 68.1, Chromium via Playwright
  (system Chrome), LaTeX via Tectonic 0.17.0, ReportLab 5.2.0, PyMuPDF (latest, venv).
- **Prince was not tested** (commercial/licensed). `pypdf`/`PyMuPDF` as
  post-processors (merge, metadata, preview rendering) were used outside the
  layout comparison; PyMuPDF was later also tested as a full generator on request.
- Results were judged from 110 dpi PNG renders (contact sheet) at per-page detail
  level, not thumbnail scale.

## 2. Technology families

Three large families that "think" about a page very differently:

1. **HTML/CSS layout engines** — WeasyPrint, Chromium.
   Source is HTML/CSS; the engine handles flow layout and pagination.
   WeasyPrint uses its own Pango/HarfBuzz-based layout engine (Python);
   Chromium uses Blink (the browser engine) + Skia as the PDF writer.
2. **Dedicated typesetting languages** — Typst, LaTeX.
   Source is document markup. Typst is a modern Rust engine; LaTeX uses the
   classic TeX algorithm (box-and-glue + Knuth–Plass hyphenation) run by XeTeX
   via Tectonic, with xdvipdfmx as the PDF driver.
3. **Imperative drawing APIs** — ReportLab, PyMuPDF.
   No automatic layout (ReportLab has a Platypus flowable layer, but it is still
   code-driven): every rect, line, and text run is drawn per coordinate by the
   program. ReportLab uses its own Python canvas; PyMuPDF uses the MuPDF C engine.

## 3. Visual quality results

| Rank | Tool | Assessment |
|---|---|---|
| 1 | WeasyPrint | Cleanest overall: full-proportion quarterly chart, flush KPI card accents, sharply ruled subtotal rows like a real financial report, and a working "Page X of 3" footer from CSS Paged Media (@page margin boxes). |
| 2 | Chromium (Playwright) | Visually identical to WeasyPrint because the HTML is the same; loses narrowly on chart-bar height. Structural edge: 100% web fidelity, any JS chart works. |
| 3 | PyMuPDF | Tables and charts as clean as ReportLab, roomier header band. Minuses: tiny bullet dots, chart bars slightly shorter than WeasyPrint's. |
| 4 | ReportLab | Strong tables and the smallest file, but the band-header title sits tight against the company line, the KPI teal accent line floats slightly, and there is excess empty space under the chart. |
| 5 | Typst | Typography and table spacing are actually the roomiest, but the quarterly chart shrank to fit page 1 with the callout — weakest-looking first page. |
| 6 | LaTeX (Tectonic) | Cramped and old-fashioned in this implementation: tight header band, meta rule overflowing the band, floating KPI accents, justified-text hyphenation ("penu-runan"), a standalone centered chart title, "1 ·" section numbering instead of "01 ·". |

Honesty note: this ranking judges *my implementations* for one document type
(business financial report). Typst is 5th only because its chart was compressed;
its typography itself is the best. WeasyPrint vs Chromium is not a design contest —
they share one HTML file.

## 4. Performance: compose time and file size

Method: each tool rebuilt the document from the same sources 3 times (warm),
measured as wall-clock including process startup — as an agent experiences it.
Median of 3 runs; file size from the last run's PDF.

| Tool | Compose time (median) | Raw runs (s) | File size |
|---|---|---|---|
| Typst | 0.05s | 1.16 / 0.05 / 0.05 | 74 KB |
| ReportLab | 0.09s | 1.01 / 0.09 / 0.09 | 8 KB |
| PyMuPDF | 0.23s | 0.24 / 0.21 / 0.23 | 54 KB |
| LaTeX (Tectonic) | 0.81s | 0.81 / 1.15 / 0.73 | 31 KB |
| WeasyPrint | 1.30s | 1.46 / 1.30 / 0.41 | 26 KB |
| Chromium | 1.88s | 2.40 / 1.14 / 1.88 | 124 KB |

Performance insights:

- For a 3-page document everything is under 2 seconds; differences only matter
  in agent iteration loops or bulk generation. Typst/ReportLab/PyMuPDF < 0.25s
  enables dozens of tries per minute; Chromium < 2s is still fine for single
  documents but slowest to loop.
- **Cold start differs sharply from warm:** LaTeX/Tectonic's first run downloaded
  hundreds of TeX bundle files (minutes) before the first compile; Typst and
  ReportLab's first runs showed ~1s (font/OS caches and .pyc compilation) then
  dropped to tens of milliseconds; Chromium pays browser startup (~1–2s) on every run.
- **File size is driven by font strategy:** ReportLab is smallest (8 KB) because
  Base-14 Helvetica is not embedded at all; WeasyPrint 26 KB and LaTeX 31 KB embed
  subset fonts; Typst 74 KB embeds fuller Unicode subsets; Chromium is largest
  (124 KB) from Skia writer overhead + browser font subsets.
  PyMuPDF's 54 KB uses non-embedded Base-14 — its size comes from imperative
  content streams (saved with garbage collection + deflate).

## 5. PyMuPDF: provenance and licensing

- PyMuPDF is the official Python binding for **MuPDF**, a PDF rendering library
  written in C by **Artifex Software, Inc.** (the company behind Ghostscript).
  Source: github.com/pymupdf/PyMuPDF; the legacy import name `fitz` still works
  as an alias.
- **Dual license:** AGPL-3.0 for open source, a separate commercial license from
  Artifex for proprietary applications. Safe for internal tools/local agents;
  proprietary products distributing PyMuPDF need a commercial license or must
  meet AGPL obligations. Permissive alternative: `pypdf` (BSD, pure Python,
  much slower).
- MuPDF/PyMuPDF runs fully locally (in-process, no cloud/telemetry) after
  installation — relevant for financial data that must not leave the machine.

## 6. Case study: was `Database-2026-Items-report.pdf` really made with PyMuPDF?

**Conclusion: no. The file was written by HeadlessChrome.**

Evidence from the file's metadata (7 pages, 965,685 bytes, title "Database 2026 · Items & Posts"):

- `Producer: Skia/PDF m159` — Skia is Chrome's built-in PDF writer.
- `Creator: Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36
  (KHTML, like Gecko) HeadlessChrome/159.0.0.0 Safari/537.36` — a headless-Chrome fingerprint.
- `CreationDate` and `ModDate` identical to the second (2026-12-27 16:05:43 UTC),
  typical of a single write by Chrome.
- Its signature is byte-identical to the Chromium PDF I produced via Playwright
  in this study (`Producer (Skia/PDF m159)`), whereas a PDF created from scratch
  with PyMuPDF has an empty `Producer` (`''`) — from a direct test.

Methodology caveat (important so the conclusion is not overstated): I tested
myself that PyMuPDF *preserves* the original Producer/Creator on a full resave
(simulation: open the file, change the title, save again — Producer stayed
`Skia/PDF m159`). So metadata proves the original generator was Chromium, but
cannot prove PyMuPDF never touched the file afterwards (e.g. a small merge).
The claim "made with PyMuPDF" as the layout generator is still wrong: PyMuPDF
cannot produce this HTML/CSS layout comparably, and the first writer's trace is Skia.

## 7. Implementation pitfalls found per tool

### Typst
- `table()` draws black borders by default; `stroke: none` must be explicit.
- Version 0.15 rejects a `width:` parameter on `table()` — to stretch full width
  use `1fr` columns (not `columns: 4`, which shrink-wraps to content).
- `text()` takes no `leading` parameter (that is a `par` property).
- The `grid + align(bottom) + block(height:)` chart construction measured taller
  than its rendered height, spilling following elements to new pages; replaced with
  fixed-width block columns + per-element `align(center)`, plus local
  `par(spacing: 0pt)` inside the chart. Chart value labels shifted when stack/align
  measured width from the longest text — fixed-width blocks fix that.
- Horizontal segment-bar fills were initially centered in their track; needs `align(left, …)`.

### WeasyPrint & Chromium (shared HTML)
- Newer Chrome actually supports CSS `@page` margin boxes, so the footer doubled
  when Playwright's `footer_template` was also used. Use exactly one footer mechanism
  (in this study: the CSS margin box, template disabled).
- WeasyPrint fully supports `@bottom-center { content: counter(page) … }` —
  a pagination advantage older Chromium lacked.

### LaTeX (Tectonic)
- The `helvet` package under XeTeX/Tectonic failed to map the font (`TU/phv undefined`)
  and silently fell back to serif Latin Modern, including losing bold. The fix is
  `fontspec` with a system font (Helvetica Neue exists on macOS).
- Indonesian decimal commas inside a TikZ `\foreach` list split fields
  ("42,5%" became two items) — must be written `42{,}5%`.
- `\colorbox{}` + `\parbox{\textwidth-…}` easily overflows by a few points;
  a rule inside the band can extend past the box if tabular widths ignore `\tabcolsep`.
- Cold start: Tectonic downloads the package bundle on first use (hundreds of files).

### ReportLab
- Too-small `ParagraphStyle.leading` made the large band-header title overlap the
  small line above it — leading must be ≥ the largest font size in the paragraph.
- Standard Helvetica is WinAnsi: characters beyond it (arrows, special symbols) are
  unavailable; deltas use text like "+18,6%" instead of triangles.
- "Page X of Y" footers need the two-pass NumberedCanvas trick.

### PyMuPDF
- `insert_textbox` **silently drops text** when the rect is too short (~1.9 × font
  size is required); it returns negative and writes nothing — a whole table can
  vanish without an exception. Always check the return value.
- No built-in mixed bold/regular wrapping; rich paragraphs must be wrapped manually
  (solved with a word-wrap helper based on `get_text_length`).
- New PyMuPDF documents have an empty Producer, and resaving preserves old metadata
  (see section 6) — important for PDF forensics.

### Environment (arm64 macOS, this session)
- Homebrew lives at `/opt/homebrew/bin` but was not on the agent shell's default PATH;
  WeasyPrint 68.1, Pandoc, pdftoppm, ImageMagick, and Python 3.14 live there.
- Typst 0.15.1 and Tectonic 0.17.0 were brew-installed during this study; a Python
  venv was created at `financial-report/.venv` with ReportLab, PyMuPDF, Playwright,
  Pillow. System Chrome + Playwright browser cache already existed.

## 8. Recommended stack for AI agents

- **General default:** Typst — compact text source, fastest compile (0.05s), error
  messages with line locations that help agent self-correction loops, built-in
  pagination/TOC/references, single binary with no giant installation.
- **Branded HTML/CSS reports:** WeasyPrint — agents write HTML/CSS most fluently,
  and its CSS Paged Media support gives page numbers, running headers, and break
  control best-in-class among open source.
- **Pixel-exact web output / JS charts:** Chromium via Playwright — layout identical
  to the browser; accept ~2s startup and the largest files. Use exactly one footer
  mechanism (CSS margin box *or* template).
- **Precise per-coordinate control:** PyMuPDF or ReportLab — suitable for forms,
  stamps, annotations, and procedurally drawn documents. PyMuPDF is the better
  all-rounder (read, draw, render, extract); ReportLab wins when simple
  code-defined flow layout is wanted without HTML.
- **Avoid as default:** LaTeX (slow cold start, cryptic errors), Prince (paid).
  `pypdf`/`PyMuPDF` remain the post-processing layer: merge, split, metadata,
  and preview rendering for agent visual QA.

## 9. Artifacts and reproduction

Everything lives under this project directory:

- Output PDFs (3 pages each): `financial-report/output/laporan-keuangan-`
  `{typst,weasyprint,chromium,latex,reportlab,pymupdf}.pdf`
- Combined contact sheet: `financial-report/preview/contact-sheet.png`
  (built by `preview/make_contact.py` using PyMuPDF for rendering + Pillow)
- Per-tool sources: `financial-report/typst/report.typ`, `html/report.html`,
  `latex/report.tex`, `reportlab/make_report.py`, `pymupdf/make_report.py`

Reproduction commands (PATH must include `/opt/homebrew/bin`):

```bash
typst compile typst/report.typ output/laporan-keuangan-typst.pdf
weasyprint html/report.html output/laporan-keuangan-weasyprint.pdf
.venv/bin/python html/make_chrome.py
tectonic latex/report.tex --outdir output   # then rename report.pdf -> laporan-keuangan-latex.pdf
.venv/bin/python reportlab/make_report.py
.venv/bin/python pymupdf/make_report.py
.venv/bin/python preview/make_contact.py
```

The forensic trace on the friend's file can be reproduced by reading its metadata:
`strings Database-2026-Items-report.pdf | grep -i producer`
(note: that file was later deleted from the working tree at the owner's request;
it was never tracked by git — see APPROACHES.md).

## 10. Study limitations

- One document type (3-page business financial report) and one design language;
  the visual ranking can change for academic documents (LaTeX/Typst math) or posters.
- WeasyPrint and Chromium share one HTML file, so comparing them is about engine
  fidelity, not separate design ability.
- Warm benchmark of 3 runs on one machine; WeasyPrint numbers fluctuated due to
  fontconfig caching. File sizes depend on each tool's font/compression strategy.
- "Beautiful" is the author's visual judgment from PNG renders; no blind user test.
