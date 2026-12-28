# Changelog

## 0.5.0 — 2026-12-28

- Full visual redesign of all six templates around an editorial
  ink-and-blood system: warm-black ink and hairline rules carry the pages,
  blood red is reserved as accent, and each document class follows its own
  genre conventions — annual-report tables with ink-dark grand-total rows
  (laporan), a fintech-style invoice with circular status stamp and dark
  total panel, law-firm letter typography with signature line (surat),
  keynote slides with one hero statistic per slide and a gradient title
  slide with arc cover art, a framed book cover with centered pull-quotes
  (buku), and a Swiss-style A3 poster with ruled info rows and an outline
  watermark (poster)
- Slides: decorative progress rings removed (they duplicated the hero
  stat); example data cleaned accordingly (`ring_dash`/`ring_value` dropped)
- Print-craft fixes: book pull-quotes no longer spill onto a blank page,
  invoice grand-total contrast fixed, example PDFs and product gallery
  re-rendered from the new templates

## 0.4.0 — 2026-12-28

- Visual component vocabulary across templates: KPI sparklines (laporan),
  SVG progress ring + cover art (slides), drop caps and pull-quotes (buku),
  status stamp (invoice), background art (poster), book ornament asset
- Template assets resolve relative to the template file (rendered HTML is
  now written beside the template during rendering)
- SKILL.md gains design guidance: hierarchy, component catalog, typography,
  page rhythm, and print-craft rules for agents producing documents

## 0.3.0 — 2026-12-28

- Rebrand to the Blood identity: the previous generic navy/teal palette is
  replaced across all templates by blood red (`#e0112e` accents, `#8f0e22`
  bands/headers) with rose tints; green is kept only for positive financial
  deltas. Example PDFs and the product gallery re-rendered accordingly.

## 0.2.0 — 2026-12-28

- New templates for every paper class in the AGENTS.md standard:
  `slides` (16:9 presentation deck), `buku` (A5 book with binding margins),
  and `poster` (A3 event poster), each with example data in `examples/`
- Template engine: nested `{{#each}}` loops (slides → bullets,
  chapters → paragraphs) and per-template paper hints
  (`<!-- blood-pdf:paper … -->`, overridden by `--paper`)
- Document templates no longer lock `@page size`, so `--paper Letter`
  (and other sizes) actually take effect on `laporan`/`invoice`/`surat`
- `blood-pdf templates` lists a one-line description per built-in template
- Tests: nested-loop and paper-hint units, real-engine MediaBox assertions
  for all six templates

## 0.1.0 — 2026-12-28

First release. The foundation is the HTML-via-blood-browser approach
promoted from the `exp/html-blood-browser` research branch
(see `APPROACHES.md`).

- `blood-pdf` CLI (Python ≥3.9, stdlib only): `render`, `doctor`,
  `templates`, `version` commands
- Built-in template engine: HTML-escaped `{{dotted.path}}` substitution,
  `{{#each}}` loops with `{{@index}}`, aggregated missing-key errors
- `laporan`, `invoice`, and `surat` templates + example data in `examples/`
- Installer: one command installs a checksum-verified release tarball
  (from a checkout or standalone), ensures the `blood-browser` 0.1.1 engine,
  handles PATH, supports `--uninstall`, and smoke-tests via `doctor`;
  packaging via `scripts/package-release.sh`, verified by `tests/install_smoke.sh`
- `SKILL.md`: setup and usage instructions for AI agents
- Test suite (`tests/`) with a stub engine + real-engine smoke render when available
