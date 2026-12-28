# Book covers

Read this before designing or restyling any book cover — the `buku`
template cover, or a standalone cover for a longer book. A cover is judged
at thumbnail size first (one silhouette, a legible title), then at arm's
length (calm hierarchy, no noise). The rules and the four archetypes below
are the tested house style; start from a recipe instead of inventing
decoration.

## Non-negotiable rules

1. **The title is the hero.** On A5 (148×210 mm) with 14 mm side margins
   the usable measure is ~120 mm. Size the title so it fills 2 lines (3 for
   long titles) and never leaves a one-word last line:

   | Title length | Size (Georgia bold) | Expect |
   |---|---|---|
   | 1–2 words, ≤12 chars | 52–60 pt | 1–2 lines |
   | 3–4 words, 13–24 chars | 40–46 pt | 2 lines |
   | 5+ words, 25–40 chars | 34–40 pt | 2–3 lines |
   | 40+ chars | 28–32 pt | 3 lines max |

   If a word hangs alone on the last line, drop 2–4 pt or narrow the
   measure until the lines balance.
2. **One idea per cover.** One graphic gesture at most (a solid disc, a
   rule, two colour bands, one photo). No stacked ornaments.
3. **Two fields and one accent.** Paper `#f3ebdd`, ink `#1b1215`, accent
   blood red `#c8102e` (rose `#e8bfc4` / `#c99aa2` for small type on ink).
   The accent stays under ~15% of the area. No rainbow palettes, no
   gradient washes, no drop shadows, no gold.
4. **Choose one alignment and keep it.** Left-flush for editorial and
   modernist recipes; centred only if you rewrite the recipe. Never mix.
5. **Whitespace is design.** Margins 14–16 mm; 35–50% of the cover stays
   empty. If it looks full, delete decoration before shrinking the title.
6. **Three levels of type, no more.** Title (Georgia bold, tight leading
   1.03–1.12, letter-spacing −0.6 to −0.8 px) + one italic subtitle
   (11–13 pt, muted) + one tracked-caps micro-label (7–10 pt, Helvetica
   Neue/ Arial 700–800, 2.2–2.8 px tracking) for author/publisher. Body
   sans is not used on covers. Never below 7 pt.
7. **Print exactly the supplied copy.** Title, subtitle, author, publisher
   as provided; no invented taglines, review quotes, badges or "bestseller"
   marks. If a field is absent, remove its element — do not fill it.
8. **No clichés.** Banned: full-bleed burgundy/maroon gradient with a
   double gold/rose frame + centred ornament; photo with vignette and a
   gold border; title over a busy photo face/skyline; outline-stroke
   titles; three decorative fonts. These read as template-generated.
9. **Photography (archetype 4 only).** Use only licence-free photos
   (Pexels/Unsplash) or the user's own; keep the source file beside the
   template in `assets/`; pick a calm, uncluttered crop. The title sits on
   a solid band — never across detail. One photo only, no collage.
10. **Render the bleed properly.** A cover is its own one-page HTML with
    `@page { size: A5; margin: 0 }` and a `148mm × 210mm` cover element.
    Render it separately and merge with the body:
    `pdfunite cover.pdf body.pdf final.pdf` (see `engine-limits.md`,
    "Full-bleed cover pages"). The built-in `buku` template keeps its
    cover in the same render (3 mm bottom strip for page numbers), which
    is the fallback when no merge tool exists.

## Cover anatomy (A5, 148 × 210 mm)

```
top      14 mm   publisher / imprint  (7.5 pt tracked caps, + small red square)
         hairline
                 … empty field (flex spacer) …
middle   40%     TITLE  (Georgia bold, 2–3 lines, tight leading)
                 accent rule (18–24 mm × 3–4 px, red)
                 subtitle (Georgia italic, muted, max 92 mm)
                 … empty field (flex spacer) …
bottom   14 mm   author  (10 pt tracked caps, ink)
```

The four recipes below are complete HTML files: save as `cover.html`, fill
from data with `{{book.title}}`, `{{book.subtitle}}`, `{{book.author}}`,
`{{book.publisher}}`, render with `blood-pdf render cover.html --data
data.json -o cover.pdf --paper "148mm 210mm"` (the `@page` size already
matches A5, so `--paper` is optional).

## Archetype 1 — Paper Editorial (default for literary / serious non-fiction)

Warm paper field, ink title, one red rule. Calm, timeless, reads at any
size. This is the look of the built-in `buku` cover.

```html
<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>{{book.title}} — {{book.author}}</title>
<style>
  @page { size: A5; margin: 0; }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body { font-family: Georgia, "Times New Roman", serif; color: #1b1215; }
  .cover { width: 148mm; height: 210mm; background: #f3ebdd;
           padding: 15mm 14mm 14mm 14mm; display: flex; flex-direction: column; }
  .top { display: flex; align-items: center; }
  .mark { width: 7px; height: 7px; background: #c8102e; margin-right: 3mm; }
  .pub { font-family: "Helvetica Neue", Arial, sans-serif; font-size: 7.5pt;
         font-weight: 700; letter-spacing: 2.6px; text-transform: uppercase;
         color: #7d626a; }
  .hair { height: 1px; background: #1b1215; margin-top: 4.5mm; }
  .spacer { flex: 1; }
  .title { font-size: 42pt; font-weight: 700; line-height: 1.05;
           letter-spacing: -0.6px; max-width: 110mm; }
  .bar { width: 22mm; height: 4px; background: #c8102e; margin-top: 7mm; }
  .sub { font-size: 12.5pt; font-style: italic; line-height: 1.5;
         color: #6b5358; margin-top: 5mm; max-width: 92mm; }
  .author { font-family: "Helvetica Neue", Arial, sans-serif; font-size: 10pt;
            font-weight: 800; letter-spacing: 2.8px; text-transform: uppercase; }
</style></head><body>
<section class="cover">
  <div class="top"><span class="mark"></span><span class="pub">{{book.publisher}}</span></div>
  <div class="hair"></div>
  <div class="spacer"></div>
  <div class="title">{{book.title}}</div>
  <div class="bar"></div>
  <div class="sub">{{book.subtitle}}</div>
  <div class="spacer"></div>
  <div class="author">{{book.author}}</div>
</section>
</body></html>
```

For 5+ word titles set `.title { font-size: 38pt; }`; for 1–2 word titles
`46pt`.

## Archetype 2 — Ink Disc (modernist; business, ideas, bold titles)

Near-black field, one oversized red disc bleeding off the right edge, cream
serif title low-left. Confident and contemporary.

```html
<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>{{book.title}} — {{book.author}}</title>
<style>
  @page { size: A5; margin: 0; }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body { font-family: Georgia, "Times New Roman", serif; }
  .cover { position: relative; width: 148mm; height: 210mm; background: #1b1215;
           color: #f4ecdf; overflow: hidden; padding: 15mm 14mm 14mm 14mm;
           display: flex; flex-direction: column; }
  .disc { position: absolute; width: 106mm; height: 106mm; border-radius: 50%;
          background: #c8102e; right: -32mm; top: 22mm; }
  .top { position: relative; display: flex; align-items: center; }
  .mark { width: 7px; height: 7px; background: #f4ecdf; margin-right: 3mm; }
  .pub { font-family: "Helvetica Neue", Arial, sans-serif; font-size: 7.5pt;
         font-weight: 700; letter-spacing: 2.6px; text-transform: uppercase;
         color: #c99aa2; }
  .title { position: relative; margin-top: auto; font-size: 46pt; font-weight: 700;
           line-height: 1.03; letter-spacing: -0.8px; max-width: 104mm; }
  .bar { width: 20mm; height: 3px; background: #c8102e; margin-top: 6mm; }
  .sub { position: relative; font-size: 12.5pt; font-style: italic;
         line-height: 1.5; color: #e8bfc4; margin-top: 4.5mm; max-width: 88mm; }
  .author { position: relative; margin-top: 9mm;
            font-family: "Helvetica Neue", Arial, sans-serif; font-size: 10pt;
            font-weight: 800; letter-spacing: 2.8px; text-transform: uppercase;
            color: #f4ecdf; }
</style></head><body>
<section class="cover">
  <div class="disc"></div>
  <div class="top"><span class="mark"></span><span class="pub">{{book.publisher}}</span></div>
  <div class="title">{{book.title}}</div>
  <div class="bar"></div>
  <div class="sub">{{book.subtitle}}</div>
  <div class="author">{{book.author}}</div>
</section>
</body></html>
```

For 3-line titles set `.title { font-size: 42pt; }`. The title stays below
the disc; keep `.disc` at `top: 22mm` so the two never collide.

## Archetype 3 — Colour Bands (graphic; manuals, manifesto-style books)

Three flat bands: red top (publisher), paper middle (title block bottom),
ink footer (author). Strong shelf presence, zero imagery.

```html
<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>{{book.title}} — {{book.author}}</title>
<style>
  @page { size: A5; margin: 0; }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body { font-family: Georgia, "Times New Roman", serif; color: #1b1215; }
  .cover { width: 148mm; height: 210mm; display: flex; flex-direction: column; }
  .band-top { height: 52mm; background: #c8102e; padding: 14mm 14mm 0 14mm;
              display: flex; align-items: flex-start; }
  .pub { font-family: "Helvetica Neue", Arial, sans-serif; font-size: 7.5pt;
         font-weight: 700; letter-spacing: 2.6px; text-transform: uppercase;
         color: #ffe9eb; }
  .band-mid { flex: 1; background: #f3ebdd; padding: 12mm 14mm;
              display: flex; flex-direction: column; justify-content: flex-end; }
  .title { font-size: 40pt; font-weight: 700; line-height: 1.05;
           letter-spacing: -0.6px; max-width: 110mm; }
  .sub { font-size: 12pt; font-style: italic; line-height: 1.5;
         color: #6b5358; margin-top: 5mm; max-width: 92mm; }
  .band-bot { height: 34mm; background: #1b1215; padding: 0 14mm;
              display: flex; align-items: center; }
  .author { font-family: "Helvetica Neue", Arial, sans-serif; font-size: 10pt;
            font-weight: 800; letter-spacing: 2.8px; text-transform: uppercase;
            color: #f4ecdf; }
</style></head><body>
<section class="cover">
  <div class="band-top"><span class="pub">{{book.publisher}}</span></div>
  <div class="band-mid">
    <div class="title">{{book.title}}</div>
    <div class="sub">{{book.subtitle}}</div>
  </div>
  <div class="band-bot"><span class="author">{{book.author}}</span></div>
</section>
</body></html>
```

## Archetype 4 — Photo Band (memoir, travel, photo-led books)

One calm photo in the top 55%, a paper band below with the title block.
The title never sits over the photo. Only use when a strong, licence-free
photo exists; otherwise pick archetype 1–3.

```html
<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>{{book.title}} — {{book.author}}</title>
<style>
  @page { size: A5; margin: 0; }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body { font-family: Georgia, "Times New Roman", serif; color: #1b1215; }
  .cover { width: 148mm; height: 210mm; display: flex; flex-direction: column;
           background: #f3ebdd; }
  .photo { height: 116mm; background-image: url("assets/photo.jpg");
           background-size: cover; background-position: center 35%; }
  .band { flex: 1; padding: 11mm 14mm 12mm 14mm; display: flex; flex-direction: column; }
  .title { font-size: 24pt; font-weight: 700; line-height: 1.12; letter-spacing: -0.4px; }
  .bar { width: 18mm; height: 3px; background: #c8102e; margin-top: 5mm; }
  .sub { font-size: 11pt; font-style: italic; line-height: 1.45;
         color: #6b5358; margin-top: 4mm; max-width: 96mm; }
  .foot { margin-top: auto; display: flex; align-items: center; justify-content: space-between; }
  .author { font-family: "Helvetica Neue", Arial, sans-serif; font-size: 9pt;
            font-weight: 800; letter-spacing: 2.6px; text-transform: uppercase; }
  .pub { font-family: "Helvetica Neue", Arial, sans-serif; font-size: 7pt;
         font-weight: 700; letter-spacing: 2.2px; text-transform: uppercase;
         color: #7d626a; }
</style></head><body>
<section class="cover">
  <div class="photo"></div>
  <div class="band">
    <div class="title">{{book.title}}</div>
    <div class="bar"></div>
    <div class="sub">{{book.subtitle}}</div>
    <div class="foot"><span class="author">{{book.author}}</span><span class="pub">{{book.publisher}}</span></div>
  </div>
</section>
</body></html>
```

Long titles: drop `.title` to 21 pt (or 20 pt for 5+ words) and check the
last line is not a lone word. Photo sourcing: download ≥ 2000 px on the
long edge, crop to keep one clear subject, save as `assets/photo.jpg`
beside the template. Optional tonal unity: overlay a warm wash or pre-tone
the image (Bediz/Python) toward ink and cream before using it.

## Choosing a recipe

| Book | Use |
|---|---|
| Literary fiction, essays, history, serious non-fiction | 1 — Paper Editorial |
| Business, ideas, technology, a strong short title | 2 — Ink Disc |
| Practical guides, manifestos, "big idea" books | 3 — Colour Bands |
| Memoir, travel, nature, a book carried by its photography | 4 — Photo Band |

When in doubt, use **1 — Paper Editorial**: it is the hardest to get wrong.

## Full-bleed workflow (short form)

1. Save the chosen recipe as `cover.html` on the A5 trim; fill via
   `--data` or edit the copy directly.
2. Render the cover: `blood-pdf render cover.html --data data.json -o cover.pdf`.
3. Render the body without its cover page (e.g. the `buku` chapters, or a
   template copy with the cover section removed) to `body.pdf`.
4. Merge: `pdfunite cover.pdf body.pdf final.pdf`. Verify page 1 corners
   are the cover field colour (not white) and the page count added by one.

## Cover QA (blocking if failed)

- **Thumbnail test:** shrink to ~140 px wide — can you still read the title
  and name the one graphic idea? If not, enlarge the title or delete
  decoration.
- **Orphan test:** no last line of one short word; title ≤ 3 lines; no
  hyphen-broken title lines (`hyphens: none` default; keep widths as above).
- **Contrast:** ink/paper and cream/ink combinations only; muted subtitle
  (`#6b5358`) never smaller than 10 pt; accent red never used for body
  text.
- **Copy check:** title, subtitle, author, publisher exact and complete
  (no placeholder braces, no invented lines).
- **Layout check:** all text ≥ 12 mm from the trim; alignment consistent;
  at most 3 type sizes; at most 1 accent rule/shape.
- **Print check:** page is exactly the trim (A5 = 148×210 mm or the chosen
  trim); full-bleed covers reach all four edges after the merge; body pages
  keep their normal margins and page numbers.

## Anti-patterns seen in the wild

- Burgundy gradient + double border + centred ornament (the old `buku`
  look) — reads as generic template.
- Photo with a dark vignette and a title laid across the subject's face or
  a bright sky.
- Three fonts (display serif + script + sans) and multiple accent colours.
- Gold lines, drop shadows, outline-stroke display text, badges ("#1
  BESTSELLER"), fake stickers.
- Subtitle printed as a second equal-weight headline, or a tiny 5–6 pt
  imprint that disappears in print.
- A cover that fills every square millimetre — no breathing room left.
