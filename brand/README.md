# blood-pdf brand assets

The identity follows the same system as the templates: **ink carries the
page, blood red is the accent.** The mark is a document page in ink with a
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
| `banner.html` / `banner.png` | 1280×640 GitHub social preview / release banner (source HTML + raster) |
| `OFL-Inter.txt` | License for the Inter typeface used to draw the wordmark outlines |

SVG is the master; PNGs are generated from the SVGs at 2–1800 px wide with
`scripts/export_brand_pngs.py`.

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
  always use the `-dark` variants (cream page, white wordmark).
- The wordmark outlines are derived from **Inter ExtraBold** (wght 800,
  opsz 32, tracking −0.044em), licensed under the SIL Open Font License
  1.1 — see `OFL-Inter.txt`. Outlines are baked into the SVGs so the logo
  renders identically everywhere; no font is required to display it.
- Pair the logo with `gallery/overview.png` when showing the product; the
  gallery shows the 13 templates, not the logo.
