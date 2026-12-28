# Look-and-fix review (PDF edition)

You cannot judge a document you have not seen. After every render, turn the
PDF pages into images and look at them properly before reporting done.

## How to look

1. Render the PDF with the CLI:
   ```bash
   blood-pdf render <template> --data <data.json> -o out.pdf
   ```
2. Rasterise every page to PNG in a scratch folder using whatever is on the
   machine — in order of preference:
   ```bash
   scripts/preview.sh out.pdf /tmp/preview 110        # helper in this skill
   # or: pdftoppm -png -r 110 out.pdf /tmp/preview/page
   # or: mutool draw -r 110 -o /tmp/preview/page-%d.png out.pdf
   # or: python3 -c "import fitz; d=fitz.open('out.pdf'); [p.get_pixmap(dpi=110).save(f'/tmp/preview/p{i+1}.png') for i,p in enumerate(d)]"
   # macOS quick look (first page thumbnail): qlmanage -t -s 1600 -o /tmp/preview out.pdf
   ```
3. Open the PNGs and inspect **every page**. For long documents, page 1 and
   every section start at minimum; for one-pagers, always the whole page.
4. Extract text to cross-check page count and order:
   ```bash
   blood-pdf render ... -o out.pdf --keep-html /tmp/out.html   # HTML check
   # or in Python: pymupdf page.get_text()
   ```
   Verify: expected page count (1-page documents stay 1 page), footer
   `Page X of Y`, no `{{` placeholders, no missing sections, no empty page.

If no rasteriser is available in the environment, say so plainly and do not
claim a visual check. Fall back to inspecting the rendered HTML with
`blood-browser screenshot` where it reflects layout (it does not show
pagination).

## Fix immediately (blocking)

Any of these fails the delivery, whatever else is good:

- Text clipped, overflowing margins, or overlapping another element.
- A template designed as 1 page spills to 2 (invoice, surat, resume,
  quotation, certificate, menu) or the expected multi-page rhythm breaks
  (laporan 3, slides 3, buku 4, proposal 3, report 2, newsletter 2).
- Blank page or a page holding only a footer/stray character.
- Placeholder tokens (`{{...}}`), lorem ipsum, or example data when the
  user gave their own data.
- A table row, callout, quote, signature block, or stamp split across pages.
- A section heading stranded at a page bottom with its content on the next.
- Unreadable contrast: body copy in red, grey on tint, dark text on ink
  panel. (e.g. a total value invisible on its dark panel.)
- Wrong paper size or orientation (`certificate` landscape, `slides` 16:9,
  `poster` A3, `buku` A5); footer numbers wrong.
- Content order wrong or a requested section missing.

## Score 1–10 on each

Judge as a creative director who sees hundreds of business documents a
year — honestly, against the genre's own standard.

1. **First glance (three-second test).** One unmistakable focal point on
   page 1; you know what the document is and where to look. Not a flat wall
   of equal-weight text.
2. **Genre fit.** The document behaves like its class: a letter is quiet,
   an invoice authoritative, a certificate ceremonial, a poster loud, a
   report disciplined. No costume-party mismatches.
3. **Hierarchy.** Clear scale difference between display, section, body,
   and micro-labels; no competing accents; consistent heading pattern.
4. **Typography.** Deliberate family choice (sans for data, serif for
   reading/formal); confident display size and tracking; calm body measure
   and leading; nothing below 7.5pt; no orphans or awkward wraps.
5. **Composition & space.** Margins respected; aligned edges; deliberate
   vertical rhythm; page weight balanced top-to-bottom (no half-empty
   pages without intent, no cramped collapse).
6. **Data display.** Tables aligned and legible with clear subtotal/grand
   hierarchy; charts with gridlines/labels/baseline and one accent; KPI
   strips that scan in one pass.
7. **Colour & contrast.** Ink carries the page, red is an accent (≤10%);
   tint/green/amber used semantically; white-on-ink panels readable.
8. **Print craft & pagination.** Correct page count; no split rows, no
   stranded headings, no blank pages; footers consistent; signatures and
   quotes intact; A4 and Letter both clean for document templates.
9. **Consistency.** Same palette, type scale, rule weights, header/footer
   treatment across pages and across the document family.
10. **Copy & data quality.** Credible, specific, complete; English labels
    unless the user asked otherwise; realistic numbers that add up;
    fictional examples marked as examples only when the user needs to know.

**Aim for an average of 8 or more with no score under 7.** Page 1 carries
the most weight: a 6 on first glance cannot be rescued by neat tables.

## Fix loop (one round, not endless)

1. Fix every **blocking** problem above.
2. Pick the **two weakest** scores and write one concrete change for each
   (values, not adjectives):
   - "Hero title 29pt → 34pt, remove one supporting line" (not "make it pop").
   - "Chart 128px → 150px; add value labels and gridlines at 44px".
   - "Bottom 60mm empty on p1 → add a three-cell ink 'at a glance' band".
   - "Total value is ink-on-ink → set grand value to white".
3. Make those changes, re-render, rasterise and look once more. Do a second
   round only if a blocking issue remains. Then deliver.
4. If something cannot be fixed (missing content, no rasteriser), say so
   plainly in the delivery message.

## Common high-impact fixes

| Symptom | Fix |
|---|---|
| Feels flat / generic | Enlarge page-1 focal (title or hero number) by 20–30%; remove an element; strengthen the masthead rule; restrict red to one moment |
| Looks busy / cluttered | Remove decorative shapes; reduce colours to ink/body/muted/line/red; increase section margin-top one step; replace boxes with hairlines |
| Page 1 ends too high | Add a data-driven anchor (summary band, KPI strip, glance row, callout) — do not stretch margins to fill |
| Page 1 overflows | Reduce chart height and vertical paddings first, then display size; never shrink body below 9.5pt (footers 7.5pt) |
| Table looks amateur | Numbers right-aligned; headers 8pt caps muted on 2px ink rule; subtle row lines; bold grand row in ink |
| Data hard to scan | Add gridlines/value labels; separate one accent series; add status words alongside green/amber |
| Sidebars/columns uneven | Use flex row with explicit width + padding (no `gap`); give the sidebar a dark or tinted fill so height reads intentional |
| Section spills to a new page | Compact vertical rhythm by 10–15% on the page, not font size of body text; `break-inside: avoid` on the offending block |
| Cover/poster looks empty | Enlarge display type, add outline watermark or arc artwork, distribute rows with flex column and `margin-top: auto` footer |
