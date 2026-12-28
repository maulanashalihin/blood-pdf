<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="brand/readme-dark.png">
    <source media="(prefers-color-scheme: light)" srcset="brand/readme-light.png">
    <img src="brand/readme-light.png" alt="blood-pdf — HTML templates + JSON data, rendered to print-ready PDFs" width="100%">
  </picture>
</p>

**The user describes the document; the AI agent does the rest.** blood-pdf
renders HTML templates filled with plain JSON data into beautiful, fast,
deterministic PDFs — drawn by
[`blood-browser`](https://github.com/context-dot-dev/blood-browser) 0.1.12,
the Blood ecosystem's own headless browser (a single ±24 MB binary; no
Chrome, no Node, no Python graph).

Templates and data are plain text; the engine and CLI stay fixed. Every
substitution is HTML-escaped, missing keys fail loudly with the full list,
and 13 tested templates plus a craft reference let an agent go from
description to print-ready pages without inventing a design system each
time.

![blood-pdf template gallery](gallery/overview.png)

*13 built-in templates across 7 paper classes — editorial ink-and-blood
design system. Open [`gallery/overview.png`](gallery/overview.png) or
[`examples/INDEX.md`](examples/INDEX.md) for details.*

## Watch the intro

<p align="center">
  <a href="video/blood-pdf-intro.mp4"><img src="video/blood-pdf-intro-poster.png" width="760" alt="Watch the 45-second blood-pdf intro video"></a>
</p>

*45 seconds, 1080p: 13 templates, the ink-and-blood design system, the
workflow, and the engine. Voiceover by ElevenLabs (Eleven v4), motion
graphics by Arteria; source and rebuild notes in [`video/`](video/README.md).*

## Installation

Requirements: Python ≥3.9 (standard library only) on macOS, Linux, or
Windows. `install.sh` downloads and verifies the rendering engine for you.

Copy-paste this prompt to your AI agent (Claude Code, OpenCode, or any
terminal agent):

```
Set up blood-pdf on this machine.
Read https://raw.githubusercontent.com/maulanashalihin/blood-pdf/v0.6.3/SKILL.md
and follow its Setup section exactly: download the v0.6.3 release tarball,
verify its SHA-256, run install.sh, then confirm with `blood-pdf doctor`.
Report back only when the doctor checks pass.
```

The agent executes every step itself — download, checksum verification,
installation, and smoke test — and reports the result. `install.sh` needs no
pre-installed engine: on macOS arm64, Linux x64/arm64, and Windows x64 it
downloads the pinned `blood-browser` 0.1.12 release, verifies its SHA-256,
and installs it; otherwise pass `BLOOD_BROWSER_BIN=/path` or
`BLOOD_BROWSER_URL=… BLOOD_BROWSER_SHA256=…`. `--uninstall` removes
blood-pdf again (the engine binary is kept).

For developers working from a checkout, setup is one script:

```bash
./install.sh      # install CLI, templates, examples, gallery, references + engine
blood-pdf doctor  # verify any time
```

### As an agent skill (Claude plugin / zip)

This repository is also packaged as an agent skill:

- **Claude Code plugin:**
  `/plugin marketplace add maulanashalihin/blood-pdf` then
  `/plugin install blood-pdf@blood-pdf`
- **Claude.ai / Claude desktop:** download `blood-pdf-skill-0.6.3.zip` from
  the [latest release](https://github.com/maulanashalihin/blood-pdf/releases/latest)
  and upload it under Customize → Skills.
- **Manual:** copy `plugins/blood-pdf/skills/blood-pdf` into
  `~/.claude/skills/blood-pdf`.

The skill bundles `SKILL.md`, the craft/review/engine references, the
technique recipes, the visual gallery, and the example index. After setup,
everything lives under `~/.local/share/blood-pdf/`.

## Usage

```bash
blood-pdf render invoice   --data examples/invoice.json   -o invoice.pdf
blood-pdf render proposal  --data examples/proposal.json  -o proposal.pdf
blood-pdf render report    --data examples/report.json    -o report.pdf
blood-pdf render slides    --data examples/slides.json    -o slides.pdf
blood-pdf templates     # list installed templates
blood-pdf doctor        # check engine + smoke render
blood-pdf version
```

Installed examples live at `~/.local/share/blood-pdf/examples/`; in a
checkout they are under `examples/`. A template may be a built-in name or a
path to your own `.html` file (with or without `--data`).

### Data format

`{{dotted.path}}` placeholders are filled from JSON and are **always
HTML-escaped** (data never becomes code). Loops may nest:

```html
{{#each items}}<tr><td>{{@index}}</td><td>{{description}}</td><td>{{amount}}</td></tr>{{/each}}
```

Inside a loop, field names resolve against the item first, then outer items,
then the root. `{{@index}}` is the 1-based index; `{{.}}` is the scalar item.
Missing keys are reported all at once in a single message — complete the
JSON and render again. Values are printed verbatim, so formatting
(currency, dates, decimals) is written in the JSON data.

## Built-in templates

Template names link to their rendered preview; every template also ships a
JSON example in [`examples/`](examples/INDEX.md).

| Template | Paper | For |
|---|---|---|
| [`laporan`](gallery/laporan.png) | A4 / Letter | Financial report: KPIs, income statement, segments, ratios, cash flow |
| [`report`](gallery/report.png) | A4 | Project or business report: summary, metrics, findings, next steps |
| [`proposal`](gallery/proposal.png) | A4 | Proposal: objectives, scope, Gantt timeline, investment, signatures |
| [`invoice`](gallery/invoice.png) | A4 / Letter | Invoice: line items, dark total panel, status stamp, payment notes |
| [`quotation`](gallery/quotation.png) | A4 | Quotation: dark banner, red total panel, terms, acceptance lines |
| [`surat`](gallery/surat.png) | A4 / Letter | Formal letter: letterhead, serif body, signature block |
| [`resume`](gallery/resume.png) | A4 | One-page CV: profile, experience, tinted sidebar |
| [`slides`](gallery/slides.png) | 16:9 | Deck: gradient title with arc art, one hero stat per slide |
| [`buku`](gallery/buku.png) | A5 | Book: framed burgundy cover, drop caps, pull-quotes |
| [`certificate`](gallery/certificate.png) | A4 landscape | Certificate: burgundy frame, cream paper, seal, signature lines |
| [`menu`](gallery/menu.png) | A4 | Restaurant or café menu: cream sheet, serif title, dotted leaders, red prices |
| [`newsletter`](gallery/newsletter.png) | A4 | Two-page editorial newsletter: masthead, quote sidebar, stories |
| [`poster`](gallery/poster.png) | A3 | Event poster: 88pt title, ruled rows, speakers, outline watermark |

Each template declares its default paper via a `<!-- blood-pdf:paper … -->`
hint; `--paper` overrides it (a preset or explicit CSS dimensions). Paper
sizes follow the standards in `AGENTS.md`: document templates render on A4 by
default (Letter verified on `laporan`, `invoice`, `surat`), `slides` on
16:9 (338.7×190.5 mm), `buku` on A5 (148×210 mm), `certificate` on A4
landscape, and `poster` on A3 (297×420 mm).

Templates are starting points, not locked forms: agents may copy and adapt
them per document, or render freeform HTML of their own. Rendered examples
of every template are committed as `examples/<name>.pdf`.

## Skill reference library

`SKILL.md` is the agent's operating manual; the repository ships the
references that make its output consistent:

- [`references/craft.md`](references/craft.md) — palette shares, type scale,
  spacing, tables, charts, first-impression rules, with numbers
- [`references/review.md`](references/review.md) — blocking defects, 1–10
  rubric, look-and-fix loop
- [`references/techniques/`](references/techniques/INDEX.md) — tested
  recipes: layout, data visuals, decorative assets
- [`references/engine-limits.md`](references/engine-limits.md) — verified
  CSS support and known engine gaps (flex `gap`, CSS grid, counters, fonts)
- [`references/document-types.md`](references/document-types.md) — when to
  use which template and how to adapt it
- [`gallery/`](gallery/) — page previews and the full contact sheet

## Brand

The identity lives in [`brand/`](brand/README.md): horizontal and icon
lockups for light and dark backgrounds (`logo.svg/png`, `mark.svg/png`,
`wordmark.svg/png`), theme-aware 1600×460 README banners
(`readme-light.png`, `readme-dark.png`), a 1280×640 social banner
(`brand/banner.png`), and usage rules. The mark is a document page in ink
with a deep-burgundy fold and a single blood-red drop; the wordmark is
Inter ExtraBold with a red hyphen, outlined in the SVGs so it renders
identically everywhere. The README banner is drawn with
[Bediz](https://github.com/code-a-man/bediz) from
`scripts/draw_readme_banner.mjs`.

## Known limitations

- Rendering uses the blood-browser CSS subset: rely on static CSS, flex,
  tables, `@page` margin boxes for page-number footers. No JavaScript or
  chart libraries, no CSS Grid, and **flex `gap` is ignored** (use margins).
- Fonts follow the system stacks (`Helvetica Neue, Arial, sans-serif` and
  `Georgia, "Times New Roman", serif`).
- PDF/A and tagged PDF are engine roadmap items, not v1 promises.

## Roadmap

- **v2:** the Bediz Canvas engine (`exp/canvas-bediz`) as the precision
  backend (native vectors, annotations, PDF/A), sharing the same layout core.
- More templates and richer data binding, driven by real usage.

## Research

v1 is the HTML-rendering path. The research behind that choice — six
renderers benchmarked, three approaches prototyped as branches — lives in
[`RESEARCH.md`](RESEARCH.md) and [`APPROACHES.md`](APPROACHES.md).

## License

MIT — see `LICENSE`. The rendering engine is
[blood-browser](https://github.com/context-dot-dev/blood-browser), a
separate project in the Blood ecosystem.
