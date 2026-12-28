# Experiment: pure-Blood PDF writer (`exp/blood-writer`)

Approach: write a PDF generator from scratch in Blood — PDF content streams
built as byte strings (rects `re/f`, text `Tj` in Base-14 Helvetica, lines
`m/l/S`), objects stacked with an xref table whose offsets are computed from
byte lengths. No graphics dependency whatsoever; output is written with
`std.sys.Fs.write`. The built binary is one small static executable,
the Blood way (the fondasi-blood pattern).

## How to run

```bash
cd prototype
blood check
blood build blood_pdf_writer.main -o blood-writer
./blood-writer        # writes output/laporan-keuangan-blood.pdf
```

## Measured results (this machine)

- 3 A4 pages, PDF 1.7, 18,055 bytes (±18 KB) — **the smallest of all paths**:
  Base-14 fonts are not embedded and streams are deliberately uncompressed in this spike
- Binary: 286 KB. First build ±3.5s (toolchain 0.0.25); runtime:
  first launches 0.45–1.11s, warm runs ±0.01s — composing tied for fastest
  with Typst, with no interpreter process at all
- Metadata fully set by the generator: Title, Author, and
  `Producer: blood-pdf exp/blood-writer`

## Findings during construction

1. **Blood 0.0.25 ownership dictates the builder style.** `let mut` syntax was
   removed (plain `let` is mutable until borrowed); a mutated buffer is a
   `move buf: Vec<u8>` parameter returned to the caller — the pattern that made
   170+ call sites read `rect(b, …)` in chains. The checker is communicative:
   every rejection names the correct convention.
2. **Estimated text width is this spike's weak point.** Paragraph wrapping is
   manual per line in the source, and continuation offsets after bold leads use
   estimated character widths (0.52–0.55 × size) — resulting in slightly wider
   gaps than other engines. A production version needs real glyph-width metrics
   (from Bediz `measureText` or AFM tables), not estimates.
3. **ASCII-only is a real limit of writing from scratch.** Text is confined to
   WinAnsi (·/— become "-", bullets drawn as squares). Non-Latin scripts need
   font embedding + UTF-16BE/ToUnicode encoding that this spike does not have.
4. **Baseline visual quality already rivals the top tier** for this report:
   accounting tables, KPI cards, and charts are all sharp native vectors —
   proof that a from-scratch PDF path in Blood is not crazy, just unfinished.

## Short assessment

The pure-Blood path proves viable and is the most "Blood" of all: a 286 KB
binary, 10 ms runtime, 18 KB output. Its main debt is the work other paths
already finished (text shaping, font embedding, text measurement) — so the
architectural decision is not "Blood or not", but "Blood on top of Bediz or
Blood drawing alone". This spike proves the second option is possible,
not that it is free.
