# Perbandingan Pendekatan blood-pdf

Dokumen hasil riset empiris: tiga pendekatan dibuat sebagai branch git terpisah,
masing-masing menghasilkan laporan keuangan yang sama (PT Arus Nusantara Tbk,
3 halaman A4, data & desain identik dengan `RESEARCH.md`). Contact sheet gabungan
9 renderer: `financial-report/preview/contact-sheet.png`.

| Branch | Commit | Pendekatan |
|---|---|---|
| `exp/canvas-bediz` | 3408758 | Canvas 2D JavaScript via `PDFDocument` `@code-a-man/bediz` |
| `exp/html-blood-browser` | a941b07 | HTML/CSS dirender perintah `pdf` native `blood-browser` |
| `exp/blood-writer` | 29a7813 | PDF writer murni Blood, ditulis dari nol (content stream + xref) |

Branch `main` berisi riset dasar (`RESEARCH.md`, `PLAN.md`) dan enam baseline
pembanding (Typst, WeasyPrint, Chromium, LaTeX, ReportLab, PyMuPDF) di
`financial-report/`. Tiap branch ekspedisi membawa `prototype/` sendiri +
README berisi cara menjalankan dan temuan mentahnya.

## Hasil per pendekatan

| Aspek | Canvas-Bediz | HTML-blood-browser | Blood-writer (murni) |
|---|---|---|---|
| Composing time | pertama 0,65 dtk; hangat ±0,08 dtk | pertama 0,18 dtk; berulang 0,01–0,06 dtk | binary 286 KB; run hangat ±0,01 dtk (build pertama ±3,5 dtk) |
| Ukuran file | 205 KB (terbesar: dua face font ter-embed) | 49 KB | 18 KB (terkecil: Base-14 tanpa embed, stream tak terkompresi) |
| Halaman | 3 | 3 | 3 |
| Producer | `blood-pdf (exp/canvas-bediz)` (opsi diterima) | `blood-browser` | `blood-pdf exp/blood-writer` |
| Kualitas visual | **Tier atas** — setara WeasyPrint; bullet & hierarki bold benar setelah workaround urutan registrasi font | **Tier atas** — nyaris tak terbedakan dari WeasyPrint/Chromium, termasuk footer CSS paged-media | Kuat tapi satu tingkat di bawah: gap setelah lead-in bold karena estimasi lebar, wrap manual, bullet persegi, ASCII-only |
| Fitur PDF terbukti | Multi-page, metadata Unicode, anotasi `/URI`, image embed, PDF/A tersedia di toolbox-nya | Layout CSS penuh untuk subset yang dipakai (flex, tabel, nth-child, margin box) | Hanya yang ditulis sendiri: rect, teks, garis — belum ada embed font/gambar/link/kompresi |
| Usaha produksi | Layout engine harus dibangun (wrap/flow/pecah halaman) — pekerjaan yang sama seperti PyMuPDF imperatif | Layout gratis dari CSS; biaya pindah ke verifikasi kepatuhan subset engine per fitur | Layout + text metrics + font embedding semua harus dibangun; spike membuktikan jalan, bukan jaraknya |
| Risiko utama | Bediz v0.0.2 sangat muda (7 commit); registry font menimpa per family internal | Engine blood-browser adalah subset interpreter (JS/CSS) — fitur di luar subset bisa gagal diam-diam | Estimasi lebar mudah meleset halus; script non-Latin butuh pekerjaan font dari nol |
| Kecocokan ekosistem Blood | **Tinggi**: engine Bediz ditulis dalam Blood; jalur inti Blood murni tinggal mengikuti source-nya | **Tertinggi secara produk**: digambar browser Blood sendiri, satu binary yang sama dengan tooling lain | **Tertinggi secara bentuk**: murni Blood, binary statis ala fondasi, tanpa dependensi |

## Pembacaan hasil

1. **Canvas-Bediz dan HTML-blood-browser sama-sama tier atas secara visual.**
   Bediz menang di kontrol dan fitur PDF (anotasi, PDF/A), HTML menang di
   kecepatan iterasi layout — keduanya bukan lagi soal "bisa atau tidak",
   melainkan soal tim mana yang membayar biayanya: layout engine sendiri
   (Canvas) versus verifikasi subset engine terus-menerus (HTML).
2. **Blood-writer membuktikan jalur murni layak, bukan bahwa ia murah.**
   Output 18 KB dan runtime 10 ms itu nyata, tetapi gap estimasi lebar dan
   batas ASCII adalah hutang yang di jalur Bediz sudah dibayar orang lain
   (measure teks asli, shaping CoreText/HarfBuzz, embed font).
3. **blood-browser mengubah kalkulasi jalur HTML secara struktural.**
   Sebelumnya HTML berarti Chromium asing (124 KB, 1,88 dtk — lihat
   RESEARCH.md). Kini HTML digambar browser ekosistem Blood sendiri:
   49 KB dan ≤0,18 dtk, dengan kualitas identik untuk dokumen statis.
   Ini menghilangkan argumen "HTML itu asing" dari PLAN.md awal — HTML
   kini adalah backend Blood juga.
4. **Ukuran file berbanding terbalik dengan kesiapan font:** 18 KB (tanpa embed)
   → 49 KB (subset engine browser) → 205 KB (dua face penuh dari Bediz).
   Produksi blood-pdf harus menentukan kebijakan embed/subset secara eksplisit.

## Rekomendasi akhir riset ini

**Dua jalur utama, satu inti layout yang sama:**

- **Inti di atas Bediz (jalur utama produk):** bangun layout engine blood-pdf
  (flow, tabel, pecah halaman, header/footer) yang menggambar ke Canvas Bediz —
  kualitas vektor dan fitur PDF terbaik, dari engine Blood. Fase 0 PLAN.md
  sudah terjawab oleh spike ini: `producer` bisa diatur, anotasi bekerja,
  performa setara Typst.
- **Backend HTML via blood-browser (jalur dokumen mengalir):** template HTML/CSS
  untuk dokumen prose panjang dan laporan yang desainnya hidup di web.
  Karena digambar browser Blood sendiri, jalur ini sah secara ekosistem dan
  tercepat untuk dokumen statis. Wajib disertai daftar fitur CSS/JS terverifikasi.
- **Blood-writer disimpan sebagai referensi & fallback:** spesifikasi hidup
  content stream minimal dan bukti binary statis 286 KB; dipakai bila target
  tak bisa membawa Bediz (mis. WASM murni atau lingkungan tanpa native module),
  bukan sebagai jalur utama sampai text metrics/font embedding tersedia.

Rencana fase di `PLAN.md` tetap berlaku dengan satu revisi dari temuan ini:
backend HTML kini adalah *opsi dalam roadmap* (bukan fase opsional terakhir),
karena blood-browser membuktikannya layak sejak hari pertama.

## Cara menjalankan tiap branch

```bash
git checkout exp/canvas-bediz        && (cd prototype && npm install && node make.mjs)
git checkout exp/html-blood-browser  && (cd prototype && ./make.sh)
git checkout exp/blood-writer        && (cd prototype && blood build blood_pdf_writer.main -o blood-writer && ./blood-writer)
git checkout main                    # baseline 6 tool + dokumen ini
```

Output tiap branch berada di `prototype/output/` (di-ignore git, dapat
diregenerasi); salinan untuk contact sheet ada di `financial-report/output/`
dengan nama `laporan-keuangan-{bediz,blood-browser,blood}.pdf`.
