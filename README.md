# blood-pdf

Render HTML templates into beautiful, fast, deterministic PDFs —
drawn by [`blood-browser`](https://blood-lang.org) 0.1.1 (the Blood
ecosystem's own headless browser, a single ±24 MB binary, no Chrome,
no Node, no Python).

The product philosophy is simple: **the user describes the document,
the AI agent does the rest.** Template and data are two plain text files;
the engine and CLI stay fixed. The research behind this choice — six
renderers benchmarked, three approaches prototyped as branches — lives in
`RESEARCH.md` and `APPROACHES.md`; v1 is the HTML path promoted to `main`.

## Installation

Copy-paste this prompt to your AI agent (Claude Code, OpenCode, or any
terminal agent):

```
Set up blood-pdf on this machine. Read https://raw.githubusercontent.com/maulanashalihin/blood-pdf/v0.5.0/SKILL.md and follow its Setup section exactly: download the v0.5.0 release tarball, verify its SHA-256, run install.sh, then confirm with `blood-pdf doctor`. Report back only when the doctor checks pass.
```

The agent executes every step itself — download, checksum verification,
installation, and smoke test — and reports the result.

For developers working from a checkout, the equivalent setup is a
single script (the same one the agent runs):

```bash
./install.sh            # installs CLI + templates, ensures blood-browser, smoke-tests
blood-pdf doctor        # verify any time
```

`install.sh` downloads nothing silently: if `blood-browser` is missing,
provide it via `BLOOD_BROWSER_BIN=/path/to/binary` or
`BLOOD_BROWSER_URL=… BLOOD_BROWSER_SHA256=… ./install.sh`
(the checksum is verified before installing). `--uninstall` removes
blood-pdf again (the engine binary is kept).

## Usage

```bash
blood-pdf render invoice --data examples/invoice.json -o invoice.pdf
blood-pdf render laporan --data examples/laporan.json -o laporan.pdf
blood-pdf render surat   --data examples/surat.json   -o surat.pdf
blood-pdf templates     # list installed templates
blood-pdf doctor        # check engine + smoke render
blood-pdf version
```

A template may be a built-in name (`laporan`, `invoice`, `surat`) or a
path to your own `.html` file.

### Data format

`{{dotted.path}}` placeholders are filled from JSON and are **always
HTML-escaped** (data never becomes code). Loops are available for lists:

```html
{{#each items}}<tr><td>{{@index}}</td><td>{{description}}</td><td>{{amount}}</td></tr>{{/each}}
```

Inside a loop, field names resolve against the item first, then the root.
Missing keys are reported all at once in a single message — complete the
JSON and render again.

## Built-in templates

| Name | Contents | Example data |
|---|---|---|
| `laporan` | Multi-page financial report: KPIs, highlights, quarterly chart, income statement, segments, balance sheet, ratios, cash flow | `examples/laporan.json` |
| `invoice` | Invoice with line items, subtotal/tax/total, payment instructions | `examples/invoice.json` |
| `surat` | Formal letter with company letterhead and signature block | `examples/surat.json` |
| `slides` | Presentation deck, 16:9 landscape (338.7×190.5 mm) with title/content slides and stats | `examples/slides.json` |
| `buku` | Book layout, A5 with binding margins, cover + chapters | `examples/buku.json` |
| `poster` | Large-format event poster, A3 (297×420 mm) | `examples/poster.json` |

Paper sizes follow the standards in `AGENTS.md`: document templates
render on A4 by default (Letter via `--paper Letter`), `slides` on
16:9, `buku` on A5, and `poster` on A3 — each template declares its
default paper and `--paper` overrides it.

Templates are starting points, not locked forms: agents may copy and
adapt them per document, or render freeform HTML of their own
(see the template guidance in `SKILL.md`). Rendered examples of every
template are committed as `examples/<name>.pdf`.

## Known limitations

- Rendering uses the blood-browser engine subset: rely on static CSS
  (flex, tables, `@page`, margin boxes for page-number footers).
  JavaScript-heavy charts are not supported — use CSS bars or inline SVG.
- Fonts follow the system stack (`Helvetica Neue, Arial, sans-serif`).
- PDF/A and tagged PDF are engine roadmap items, not v1 promises.

## Roadmap

- **v2:** the Bediz Canvas engine (`exp/canvas-bediz`) as the precision
  backend (native vectors, annotations, PDF/A), sharing the same layout core.
- More templates and richer data binding, driven by real usage.

## License

MIT — see `LICENSE`. The rendering engine is blood-browser (a separate
project in the Blood ecosystem).
