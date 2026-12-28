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

Nobody installs this by hand. Give your terminal agent this repo's
`SKILL.md` (or simply tell it: *"set up blood-pdf from
https://github.com/maulanashalihin/blood-pdf — read SKILL.md"*).
The agent downloads the release tarball, verifies its SHA-256, installs
the CLI + templates, ensures the blood-browser engine is present, and
proves it with a smoke render — then reports back. Full auto-install is
the product's one supported path for general users.

For developers working from a checkout, the same setup is one script
(the agent runs it for you; shown here for reference):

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
