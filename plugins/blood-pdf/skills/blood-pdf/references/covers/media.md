# Cover art shelf

Artwork is what separates an industry-standard cover from a typographic
exercise. Get it from one of these three places, in this order:

1. **The user's own image** (author photo, brand art, archival shot).
2. **Generate it** if you have an image-generation tool.
3. **Free stock photo** from the shelf below.

Never use watermarked previews, brand logos, celebrities, or invented
URLs. Record the source (prompt or Pexels photo id + URL) in the
delivery message.

## 1. Generate the art

Ask for **2:3 portrait artwork, no text, no letters, no watermark, one
calm negative zone for a title** (top third, left half, or bottom band),
and a limited palette that matches the cover layout. Save to
`assets/art.jpg` and inspect it: faces, hands, and lettering artifacts
are the usual giveaways — regenerate or pick another direction if it
fails.

Five proven directions (swap the subject, keep the structure):

**Editorial illustration (the "Title Zone" / 05 look)**
> Vertical book cover artwork, no text, no letters, no watermark. Modern
> editorial illustration with flat shapes and subtle paper grain: a
> confident figure in an impeccably tailored dark suit seen from behind,
> standing at a floor-to-ceiling office window overlooking a city skyline
> at dusk. Deep ink and warm cream palette with one blood-red accent.
> Large quiet cream negative space in the upper half reserved for a
> book title. Restrained, New Yorker / Penguin editorial style.

**Still life (business / ideas / 07–08 look)**
> Vertical book cover photography artwork, no text, no letters, no
> watermark. High-end minimalist still life: a polished brass chess king
> beside a folded cream silk pocket square on deep oxblood leather,
> dramatic soft side light, rich shadows, warm film grain. Large empty
> burgundy negative space at the top for a book title. Luxury business
> book aesthetic, medium format look.

**Conceptual space (literary / 06 / 10 look)**
> Vertical conceptual book cover artwork, no text, no letters, no
> watermark. Surreal minimalist photograph: a single tall vermilion red
> doorway standing alone in a warm cream space, soft long shadow, a dark
> tailored coat on a hook inside the doorway. Generous negative space on
> the left side for a book title, subtle film grain. Quiet, confident,
> contemporary literary cover art.

**Duotone portrait (memoir / 05 / 06 look)**
> Vertical book cover portrait, no text, no watermark. Editorial
> low-key photograph of a person in a tailored suit looking slightly
> away, rendered as a two-colour duotone (deep ink shadows, warm cream
> highlights), strong rim light, clean dark background, calm space at
> the top for a title. Magazine cover quality, 85 mm lens feel.

**Atmospheric landscape / architecture (08 / 10 look)**
> Vertical book cover photograph, no text, no watermark. A quiet river
> bending through a stone city at dawn, mist over the water, muted ink
> and cream palette with a single warm red light reflecting on the
> surface; generous empty sky at the top for a title. Calm, cinematic,
> medium format quality.

## 2. Stock photo shelf (Pexels — free to use)

Look at [media-sheet.jpg](media-sheet.jpg) and pick by eye. Download the
full-size file with `curl -o assets/photo.jpg "<download URL>"` (replace
`w=900` with `w=2400`), keep the source URL in your notes. All photos on
Pexels are free to use; no attribution required, but never present a
stock person as the author.

| # | Photo | Shows | Mood | Source |
|---|---|---|---|---|
| 1 | 8572125 | Man in black suit at an office window over skyscrapers | ambition, solitude, business | https://www.pexels.com/photo/man-in-black-suit-standing-beside-window-and-looking-at-skyscrapers-8572125/ |
| 2 | 4963352 | Young professional in a suit on a city street | bright, urban, early-career | https://www.pexels.com/photo/businessman-in-a-suit-in-city-4963352/ |
| 3 | 4470686 | Confident man in blazer walking past a brick wall | bold, street, confidence | https://www.pexels.com/photo/confident-businessman-in-suit-walking-on-street-4470686/ |
| 4 | 13801476 | Businessman in suit on a sunny city street (portrait) | warmth, everyday work | https://www.pexels.com/photo/businessman-in-suit-on-city-street-13801476/ |
| 5 | 20064375 | River through a city at dusk, reflections | calm, city, water | https://www.pexels.com/photo/river-through-the-city-at-dusk-20064375/ |
| 6 | 19101678 | Old-town river at dusk, historic buildings | travel, heritage | https://www.pexels.com/photo/river-in-a-city-at-dusk-19101678/ |
| 7 | 6630320 | Lone tree in a misty lake at sunrise | calm, nature, reflection | https://www.pexels.com/photo/tree-on-the-lake-6630320/ |
| 8 | 5392095 | Misty lake at dawn with forest reflection | stillness, retreat | https://www.pexels.com/photo/silhouette-of-trees-near-a-lake-5392095/ |
| 9 | 40011581 | Open book on a wooden desk in warm light (portrait) | craft, reading, warm | https://www.pexels.com/photo/sunlit-open-book-on-wooden-desk-in-warm-light-40011581/ |
| 10 | 41762784 | Study desk with books and warm lamp light | study, ideas, evening | https://www.pexels.com/photo/cozy-study-desk-with-books-and-warm-lighting-41762784/ |

Download URL pattern (use the id from the table):
`https://images.pexels.com/photos/<id>/pexels-photo-<id>.jpeg?auto=compress&cs=tinysrgb&w=2400`

## Other free stock sources

When the Pexels shelf has nothing that fits, these are worth a look. Always
check the licence on the photo's page before use; record the source URL.

| Source | Licence | Good for | Notes |
|---|---|---|---|
| [Pexels](https://www.pexels.com) | Pexels License | people, city, nature, work | Free, no attribution; the shelf above is from here |
| [Unsplash](https://unsplash.com) | Unsplash License | editorial, travel, moody landscapes | Free, no attribution; strong art-directed photos |
| [Pixabay](https://pixabay.com) | Pixabay Content License | objects, textures, backgrounds | Free, no attribution |
| [StockSnap.io](https://stocksnap.io) | CC0 | clean lifestyle, business | Free, no attribution |
| [Burst (Shopify)](https://www.shopify.com/stock-photos) | Shopify free licence | commerce, products, store owners | Free, no attribution |
| [Kaboompics](https://kaboompics.com) | Kaboompics licence | interiors, desk, minimal still life | Free; check per-photo restrictions |
| [Openverse](https://openverse.org) | varies (CC0–CC BY) | broad search across open collections | Check each licence; CC BY needs credit |
| [Wikimedia Commons](https://commons.wikimedia.org) | varies (public domain / CC) | historical, documentary, places | Check each licence; credit when required |

Skip sources that demand attribution you cannot put on a book cover
unless the user agrees to print the credit, and never use watermarked
previews from any stock site. For an author portrait, use the author's
own photograph — never a stock face.

## 3. Procedural art (no photo or generator)

If neither a photo nor an image generator is available, draw an abstract
artwork in CSS/SVG (discs, arcs, bands, a giant numeral, grain) and use
it as the cover's art layer — but a cover with no real art is a last
resort, not the default. For procedural raster art, a small script works
too; save the result in `assets/` like any other art.

## Art rules (all sources)

- 2:3 portrait (e.g. 832×1248 or 1664×2496); never a small or heavily
  compressed file.
- One clear subject and **one calm zone** where the layout puts type.
- No text in the art — typography is HTML.
- No busy detail under a title; no low-contrast text on a busy photo.
- Palette: at most 2 dominant colours + 1 accent, matching the layout.
- Use the art at proper aspect: `background-size: cover` plus a chosen
  `background-position`; verify nothing important is cropped.
