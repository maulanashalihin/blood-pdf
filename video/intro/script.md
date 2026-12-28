# Intro video script (English)

**Format:** 1920×1080, 30 fps, 44.90 s, English voiceover.
**Voice:** ElevenLabs CLI 1.21.0 · model `eleven_v4` · voice **Bian — Neutral, Calm and Clear** (`1k39YpzqXZn52BgyLyGO`) · output `mp3_44100_128` with `text-to-speech convert_with_timestamps` for word-level timing.
**Mix:** six clips delayed to scene offsets, `loudnorm=I=-16:TP=-1.5:LRA=7`, peak −1.8 dB (AAC stereo 48 kHz).
**Graphics:** Arteria — `scene.json` in this folder; template cards baked from `gallery/*.png`.

## Narration and timing

| # | Scene | Scene start | VO start | Clip length | Narration |
|---|---|---|---|---|---|
| 1 | `open` | 0.00 | 0.35 | 5.84 s | Meet Blood PDF. Describe the document you need, and your AI agent does the rest. |
| 2 | `library` | 6.45 | 7.00 | 9.28 s | Thirteen print-ready templates. From financial reports and proposals, to invoices, slides, books, certificates, menus, and posters. |
| 3 | `cursor` | 16.60 | 17.10 | 5.52 s | Each one art-directed: ink and hairlines, with a single stroke of blood red. |
| 4 | `workflow` | 22.90 | 23.45 | 6.56 s | Your agent fills a plain JSON file, renders with one command, and checks every page before you see it. |
| 5 | `engine` | 30.30 | 30.85 | 7.76 s | No browser. No Node. A single twenty-four megabyte engine. Beautiful PDFs in milliseconds. |
| 6 | `close` | 38.90 | 39.45 | 3.44 s | Blood PDF. The document, done. |

## Word timings from ElevenLabs (seconds from clip start)

- **VO1:** Meet@0.00 Blood@0.40 PDF.@0.80 · Describe@1.92 the@2.36 document@2.48 you@2.96 need,@3.12 · and@3.76 your@3.92 AI@4.08 agent@4.48 does@4.96 the@5.20 rest.@5.28
- **VO2:** Thirteen@0.00 print-ready@0.64 templates.@1.20 · From@2.24 financial@2.48 reports@3.12 and@3.40 proposals,@3.52 · to@4.44 invoices,@4.56 slides,@5.44 books,@6.24 certificates,@6.92 menus,@7.76 and@8.40 posters.@8.56
- **VO3:** Each@0.00 one@0.40 art-directed:@0.64 · ink@2.00 and@2.24 hairlines,@2.40 · with@3.36 a@3.52 single@3.68 stroke@4.08 of@4.56 blood@4.72 red.@5.04
- **VO4:** Your@0.00 agent@0.40 fills@0.64 a@0.92 plain@1.04 JSON@1.36 file,@1.84 · renders@2.56 with@3.04 one@3.20 command,@3.44 · and@4.16 checks@4.44 every@4.72 page@5.12 before@5.52 you@5.84 see@6.00 it.@6.28
- **VO5:** No@0.00 browser.@0.32 · No@1.36 Node.@1.60 · A@2.40 single@2.56 twenty-four@3.04 megabyte@3.60 engine.@4.16 · Beautiful@5.12 PDFs@5.68 in@6.56 milliseconds.@6.72
- **VO6:** Blood@0.00 PDF.@0.56 · The@1.76 document,@1.84 done.@2.88

## Regenerate voice

```bash
elevenlabs text-to-speech convert_with_timestamps \
  --text "Meet Blood PDF. Describe the document you need, and your AI agent does the rest." \
  --voice-id 1k39YpzqXZn52BgyLyGO --model-id eleven_v4 \
  --output-format mp3_44100_128 --format json
```

Decode `audio_base64` from the JSON response to an MP3 and use
`normalized_alignment.character_start_times_seconds` for timing. The six
raw clips are in `vo/vo1..6.mp3`.

## Mix voiceover (ffmpeg)

Offsets in ms: vo1 350, vo2 7000, vo3 17100, vo4 23450, vo5 30850, vo6 39450.

```bash
ffmpeg -y -i vo/vo1.mp3 -i vo/vo2.mp3 -i vo/vo3.mp3 -i vo/vo4.mp3 -i vo/vo5.mp3 -i vo/vo6.mp3 \
  -filter_complex "[0:a]aresample=48000,adelay=350|350[a0];[1:a]aresample=48000,adelay=7000|7000[a1];[2:a]aresample=48000,adelay=17100|17100[a2];[3:a]aresample=48000,adelay=23450|23450[a3];[4:a]aresample=48000,adelay=30850|30850[a4];[5:a]aresample=48000,adelay=39450|39450[a5];[a0][a1][a2][a3][a4][a5]amix=inputs=6:normalize=0,apad=whole_dur=44.9,atrim=0:44.9,loudnorm=I=-16:TP=-1.5:LRA=7,afade=t=out:st=44.55:d=0.35[out]" \
  -map "[out]" -ar 48000 -ac 2 -c:a libmp3lame -b:a 192k audio/voiceover.mp3
```

## Render

```bash
arteria check scene.json
arteria render scene.json -o ../blood-pdf-intro.mp4 --crf 18 --preset medium
```

On-screen facts are real: `blood-browser` 0.1.12 is a ~24 MB single binary and
the invoice example renders in 0.01 s on this machine (`blood-pdf` 0.6.x).
