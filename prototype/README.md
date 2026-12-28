# Experiment: Canvas via Bediz (`exp/canvas-bediz`)

Approach: draw the report with Bediz's Canvas 2D API into `PDFDocument`
(`@code-a-man/bediz`), which translates drawing operations into native-vector
PDF. Geometry and data are identical to `financial-report/pymupdf/make_report.py`;
this file is its JavaScript port.

## How to run

```bash
cd prototype
npm install
node make.mjs   # writes output/laporan-keuangan-bediz.pdf
```

Fonts: system Arial regular + Arial Bold are registered with Bediz
(`GlobalFonts.registerFromPath`), falling back to the system `sans-serif`.

## Measured results (this machine)

- 3 A4 pages, PDF 1.7, 209,849 bytes (±205 KB)
- Compose time: first run 0.65s (native module load), following runs
  0.14 / 0.08 / 0.08s (warm median ±0.08s) — rivaling Typst/ReportLab
- Metadata: `producer: "blood-pdf (exp/canvas-bediz)"` from the constructor
  option is honored (in the friend's file in RESEARCH.md, Producer is the
  generator's fingerprint); without the option the default is `Bediz`
- Annotations: `annotateLinkUrl` on the header band produces a valid `/URI`
  in the output — a differentiator our Python drawing paths do not have

## Findings during construction

1. **Bediz's font registry overwrites per internal family name.** Registering
   Arial.ttf then Arial Bold.ttf made ALL Arial text come out bold (proven with
   a diagnostic PDF: all five Arial font-string variants rendered bold, only
   `sans-serif` rendered regular correctly). The workaround: register Bold
   first under the alias `ArialBold`, Regular last as `Arial`, then pick the
   family per weight in the font string. After that, the regular/bold hierarchy
   is correct — at the cost of file size growing from 128 KB to 205 KB
   (both faces embedded).
2. **Layout remains our responsibility.** Canvas provides `measureText`, but
   paragraph wrapping, table splitting, and page numbering must be built
   manually — exactly like the PyMuPDF version. Sequential
   `beginPage`/`endPage` is simple and deterministic.
3. **Visual quality equals the top tier** (WeasyPrint/Chromium in RESEARCH.md):
   KPI cards, accounting tables, and bar charts are equally sharp; bullet
   dots render at proper size compared to the PyMuPDF version.

## Short assessment

The Canvas-via-Bediz approach proves itself as blood-pdf's main path:
native-vector PDF from a Blood-language engine, controllable metadata, fast.
Its main debt is the layout engine that must still be built in later phases
(wrap, flow, page splitting) — precisely the Phase 1 work in PLAN.md.
