# Technique library

Tested, copy-ready recipes for the blood-browser engine (pinned 0.1.12).
Each recipe below has been rendered and visually verified in the built-in
templates; code lives in the named template if you want the full context.

## How to choose a signature

Pick **one signature idea per document** — the thing the reader remembers:
a single hero number, a masthead with strong rules, a typographic cover, a dark
total panel, a drop cap and pull quote, a Gantt timeline, or a poster-scale
title. Add 1–3 quiet supporting techniques (hairlines, kicker labels, one
red accent). Never stack every technique on one page.

| Document | Signature | Supporting |
|---|---|---|
| laporan / report | Masthead + hero title + KPI strip | Summary callout, chart, ink grand rows |
| proposal | Numbered objectives + ink “at a glance” band | Gantt timeline, investment table, signature block |
| invoice / quotation | Dark/red total panel + stamp (invoice) or banner (quotation) | Styled line-item table, payment/terms box |
| surat | Restrained letterhead with double rule + red segment | Red-bar subject, serif body, signature rule |
| resume | 38pt name + tinted sidebar | Red square section markers, dash bullets |
| slides | Contrast title slide with arc artwork | One 60pt hero stat per content slide, kicker bars |
| buku | Title Zone art cover (ink serif title, red rule) | Quiet prose interior: epigraph, raised initial, indented justified paragraphs |
| certificate | Burgundy frame + cream paper + seal | Serif hierarchy, signature lines |
| menu | Cream sheet + serif title + dotted leaders | Section notes, red prices |
| newsletter | Newspaper masthead + cover headline | Dark sidebar quote, story rows, CTA band |
| poster | 88pt uppercase title + outline watermark | Ruled info rows, numbered speakers, gradient |

## Recipe index

| Technique | File | Use when |
|---|---|---|
| Page setup, runners, footers and page numbers | layout.md | Every multi-page or paged document |
| Masthead with red mark and double ink rule | layout.md | Reports, proposals, invoices, quotations |
| Two-column flex body with dark/tinted sidebar | layout.md | Resumes, newsletters, letters with side notes |
| Section breaks and keep rules | layout.md | Multi-page documents (avoid stranded headings/rows) |
| Numbered lists without `<ol>` markers | layout.md | Objectives, terms, findings, story lists |
| Signature blocks and sign-off lines | layout.md | Letters, quotations, proposals, certificates |
| Dotted-leader menu rows | layout.md | Menus, price lists, indexes |
| Full-bleed frame and fixed-height sheets | layout.md | Certificate, poster, slides, menu |
| Drop cap and centered pull-quote | layout.md | Books, newsletters, editorial pages |
| Sticky footer via flex column | layout.md | Posters, certificates, closing bands |
| Timeline / Gantt bars | data-viz.md | Project plans, roadmaps |
| KPI strip with sparklines | data-viz.md | Financial reports, dashboards |
| Gridlined vertical bar chart | data-viz.md | Quarterly revenue / category comparisons |
| Horizontal segment bars | data-viz.md | Revenue or share by segment |
| Progress bars with status tags | data-viz.md | Program / workstream progress |
| Accounting tables and total panels | data-viz.md | Financial statements, invoices, quotations |
| Rotated circular stamp | data-viz.md | Invoice status (PAID / DUE / VOID) |
| CSS ornament (lines + rotated diamond) | decorative.md | Menu, certificate, book, editorial |
| SVG arc cover art in `templates/assets/` | decorative.md | Title slides, posters, dark covers |
| Outlined watermark year | decorative.md | Posters, certificates, covers |
| Gradient panels | decorative.md | Title slides, certificate frames, CTA bands |
| Book cover playbook: 6 reference layouts, art shelf, rubric | [../book-cover.md](../book-cover.md) | Any book cover |
| Book interior playbook + novel front/body templates | [../book-interior.md](../book-interior.md) | Any book interior |

## Rules that apply to every recipe

- Never use flex `gap`; put `margin-right`/`margin-left` on children.
- No CSS grid, no JavaScript, no external fonts/images.
- Use tokens (`--ink`, `--red`, `--line`, `--tint`, etc.) rather than raw
  hex values inside the page CSS.
- Keep page-specific CSS at the top of the file and the markup below it.
- After adding a technique, render and look at the page (see review.md).
