# blood-pdf brand assets

The brand identity is its own fixed system — separate from the template
art directions: **ink carries the page, blood red is the accent.** The mark is a document page in ink with a
folded corner in deep burgundy and a single red drop — "blood" + "pdf" in
one silhouette. The wordmark is lowercase, heavy grotesque with a red
hyphen.

## Files

| File | Use |
|---|---|
| `logo.svg` / `logo.png` | Primary horizontal lockup on light backgrounds (ink + deep + red) |
| `logo-dark.svg` / `logo-dark.png` | Lockup for ink/dark backgrounds (cream page, white wordmark, rose hyphen) |
| `mark.svg` / `mark.png` | Icon only on light backgrounds (favicons, avatars, stamps) |
| `mark-dark.svg` / `mark-dark.png` | Icon only on dark backgrounds |
| `wordmark.svg` / `wordmark.png` | "blood-pdf" wordmark only, light backgrounds |
| `wordmark-dark.svg` / `wordmark-dark.png` | Wordmark only, dark backgrounds |
| `banner.html` / `banner.png` | 1280×640 GitHub social preview / release banner — flat ink ground with six current gallery pages (source HTML + raster) |
| `readme-light.png` / `readme-dark.png` | 1600×460 README hero banner for light and dark GitHub themes — collages current gallery pages (drawn with Bediz) |
| `library.png` | 1920×1080 README library poster: all 13 current gallery pages + brand card (drawn with Pillow by `scripts/draw_library.py`) |
| `OFL-Inter.txt` | License for the Inter typeface used to draw the wordmark outlines and banner text |

SVG is the master; PNGs are generated from the SVGs at 2–1800 px wide with
`scripts/export_brand_pngs.py`. The banner is rendered from `banner.html` with the product itself
(`blood-pdf render brand/banner.html` → 96 dpi PNG at 1280×640). The README
hero banners are drawn from code with [Bediz](https://github.com/code-a-man/bediz)
by `scripts/draw_readme_banner.mjs`, and the README library poster by
`scripts/draw_library.py` — all three read the **current** `gallery/*.png`
first pages, so rerun them after a gallery rebuild:

```bash
npm install --no-save @code-a-man/bediz   # Node 18+
node scripts/draw_readme_banner.mjs       # rewrites brand/readme-{light,dark}.png
python3 scripts/draw_library.py           # rewrites brand/library.png
blood-pdf render brand/banner.html -o /tmp/banner.pdf && \
  pdftoppm -png -r 96 -singlefile /tmp/banner.pdf brand/banner  # rewrites brand/banner.png
```

The script downloads the Inter variable font once into the OS temp dir
(override with `INTER_FONT_PATH`). The README selects the right banner with
`<picture>` and `prefers-color-scheme`:

```html
<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="brand/readme-dark.png">
    <source media="(prefers-color-scheme: light)" srcset="brand/readme-light.png">
    <img src="brand/readme-light.png" alt="blood-pdf — HTML templates + JSON data, rendered to print-ready PDFs" width="100%">
  </picture>
</p>
```

## Colours

| Role | Hex |
|---|---|
| Ink | `#1b1215` |
| Fold / deep burgundy | `#7a0c1f` |
| Blood red | `#c8102e` |
| Cream paper | `#fbf6ee` |
| Rose accent on dark (hyphen) | `#ff5c74` |

## Usage rules

- Keep clear space around the lockup equal to at least the height of the
  mark's drop (about 0.25× the mark height). Never crowd the mark against
  text or an edge.
- Minimum sizes: horizontal lockup 110px wide on screen / 28mm in print;
  mark 16px / 5mm. Use `mark.svg` alone below that.
- Do not recolour the drop or the fold, stretch the lockup, add shadows or
  outlines, or set the wordmark in another typeface. On dark backgrounds
  always use the `-dark` variants (cream page, white wordmark). In the README
  always ship the `<picture>` block with both `readme-light.png` and
  `readme-dark.png` so the banner stays legible in both GitHub themes — never
  rely on the light lockup alone on a transparent background.
- The wordmark outlines are derived from **Inter ExtraBold** (wght 800,
  opsz 32, tracking −0.044em), licensed under the SIL Open Font License
  1.1 — see `OFL-Inter.txt`. Outlines are baked into the SVGs so the logo
  renders identically everywhere; no font is required to display it.
- Pair the logo with `gallery/overview.png` (or the three brand promos:
  `banner.png`, `readme-*.png`, `library.png`) when showing the product;
  always refresh them from the current gallery after a template redesign.
