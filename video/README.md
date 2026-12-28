# blood-pdf intro video

**Final render:** [`blood-pdf-intro.mp4`](blood-pdf-intro.mp4) — 44.9 s, 1920×1080, 30 fps, H.264 + AAC stereo, 3.6 MB.
**Poster:** [`blood-pdf-intro-poster.png`](blood-pdf-intro-poster.png) (frame at 15.0 s).
**Source:** [`intro/scene.json`](intro/scene.json) (Arteria scene), [`intro/script.md`](intro/script.md) (script + timeline), `intro/cards/` (template thumbnails baked from `gallery/`), `intro/vo/` (ElevenLabs clips), `intro/audio/voiceover.mp3` (mixed voiceover).

The film is in English: voiceover generated with the **ElevenLabs CLI 1.21.0**
(OAuth login), model **Eleven v4** (`eleven_v4`), voice **Bian — Neutral,
Calm and Clear** (`1k39YpzqXZn52BgyLyGO`), with word-level timestamps from
`text-to-speech convert_with_timestamps` driving the animation timing.
Motion graphics are drawn by **Arteria** from one JSON scene; no browser,
Node, or video editor involved. Mixed and encoded with ffmpeg.

## Scenes (total 44.90 s)

| # | Scene | Start (s) | Duration (s) | Voice starts (s) | Content |
|---|---|---|---|---|---|
| 1 | `open` | 0.00 | 6.45 | 0.35 | Logo + "Describe the document you need / your AI agent does the rest." |
| 2 | `library` | 6.45 | 10.15 | 7.00 | 13 template cards + paper classes checklist |
| 3 | `cursor` | 16.60 | 6.30 | 17.10 | Art direction: Ink. Hairlines. One stroke of blood red. |
| 4 | `workflow` | 22.90 | 7.40 | 23.45 | JSON → one command → invoice preview with page QA scan |
| 5 | `engine` | 30.30 | 8.60 | 30.85 | No browser. No Node. 24 MB single binary. 0.01 s render. |
| 6 | `close` | 38.90 | 6.00 | 39.45 | Logo + "The document, done." + URL (hold ~2 s) |

## Rebuild

```bash
cd video/intro
arteria check scene.json          # 0 errors, 0 warnings
arteria render scene.json -o ../blood-pdf-intro.mp4 --crf 18 --preset medium
```

The scene references `cards/*.png`, `audio/voiceover.mp3`, and
`../../brand/logo-dark.png`, `../../brand/mark.png`. To regenerate the
voiceover, see `intro/script.md`; the raw per-scene clips and ElevenLabs
alignment JSON were used to time the reveals.
