# Research: Tools Pembuatan PDF untuk AI Agent

Tanggal: 28 Desember 2026
Konteks: mencari tool pembuatan PDF terbaik untuk dipakai AI agent, lalu membandingkan
secara empiris dengan membuat laporan yang sama memakai enam tool.

## Ringkasan eksekutif

- **Kualitas visual (peringkat):** 1) WeasyPrint, 2) Chromium/Playwright, 3) PyMuPDF,
  4) ReportLab, 5) Typst, 6) LaTeX (Tectonic). WeasyPrint dan Chromium memakai sumber
  HTML/CSS yang sama, jadi selisihnya murni soal mesin pagination, bukan desain.
- **Performa (composing time, run hangat):** Typst 0,05 dtk dan ReportLab 0,09 dtk
  tercepat; Chromium 1,88 dtk terlama. Semua di bawah 2 detik untuk dokumen 3 halaman.
- **Rekomendasi default untuk AI agent:** Typst untuk dokumen terstruktur/laporan teks,
  WeasyPrint untuk laporan branded berbasis HTML/CSS, Chromium untuk output web persis
  (termasuk chart JS), PyMuPDF/ReportLab untuk pembuatan presisi per koordinat.
  LaTeX hindari sebagai default (setup berat, pitfall font di Tectonic).
- **Temuan forensik:** file `Database-2026-Items-report.pdf` yang diklaim dibuat dengan
  PyMuPDF ternyata hasil render HeadlessChrome (`Producer: Skia/PDF m159`,
  `Creator: …HeadlessChrome/159.0.0.0`). Detail dan caveat metodologinya di bagian 6.

## 1. Metode perbandingan

Satu laporan yang sama dibuat ulang dengan enam generator:

- **Subjek:** "Laporan Keuangan Tahunan 2026 — PT Arus Nusantara Tbk", data fiktif/ilustrasi
  dalam Rp miliar (pendapatan 4.280, EBITDA 732, laba bersih 375; laba rugi, neraca,
  rasio kunci, arus kas, segmen, dan chart kuartalan semuanya saling cocok angkanya).
- **Desain diseragamkan:** palet navy `#0F2A44` + teal `#139487`, struktur 3 halaman
  (halaman 1: band header + 4 kartu KPI + sorotan + chart kuartal + callout; halaman 2:
  laba rugi + segmen; halaman 3: neraca + rasio + arus kas), footer bernomor.
- **Generator yang diuji:** Typst 0.15.1, WeasyPrint 68.1, Chromium via Playwright
  (Chrome sistem), LaTeX via Tectonic 0.17.0, ReportLab 5.2.0, PyMuPDF (terbaru, venv).
- **Prince tidak diuji** karena komersial/berlisensi. `pypdf`/`PyMuPDF` sebagai
  post-processor (merge, metadata, render preview) dipakai di luar komparasi layout;
  PyMuPDF kemudian diuji juga sebagai generator penuh atas permintaan lanjutan.
- Hasil dinilai dari render PNG 110 dpi (contact sheet) pada level detail per halaman,
  bukan thumbnail saja.

## 2. Keluarga teknologi pembuatan

Tiga keluarga besar, dengan cara "memikirkan" halaman yang sangat berbeda:

1. **Mesin layout HTML/CSS** — WeasyPrint, Chromium.
   Sumber berupa HTML/CSS; mesin mengurus flow layout dan pagination.
   WeasyPrint memakai layout engine sendiri berbasis Pango/HarfBuzz (Python);
   Chromium memakai Blink (mesin browser) + Skia sebagai penulis PDF.
2. **Bahasa typesetting khusus** — Typst, LaTeX.
   Sumber berupa markup dokumen. Typst adalah engine Rust modern; LaTeX memakai
   algoritma klasik TeX (box-and-glue + hyphenasi Knuth-Plass) dijalankan XeTeX
   melalui Tectonic, dengan xdvipdfmx sebagai driver PDF.
3. **API menggambar imperatif** — ReportLab, PyMuPDF.
   Tidak ada layout otomatis (ReportLab punya lapisan flowable Platypus, tapi tetap
   berbasis kode): semua rect, garis, dan teks digambar per koordinat oleh program.
   ReportLab memakai canvas Python-nya sendiri; PyMuPDF memakai engine C MuPDF.

## 3. Hasil kualitas visual

| Peringkat | Tool | Penilaian |
|---|---|---|
| 1 | WeasyPrint | Paling rapi keseluruhan: chart kuartal proporsional penuh, aksen kartu KPI flush dengan kartu, tabel subtotal bergaris tegas khas laporan keuangan, footer "Halaman X dari 3" dari CSS Paged Media (@page margin box) bekerja sempurna. |
| 2 | Chromium (Playwright) | Visual identik dengan WeasyPrint karena HTML-nya sama; kalah tipis di tinggi bar chart. Keunggulan struktural: fidelitas web 100% dan chart JS apa pun bisa dipakai. |
| 3 | PyMuPDF | Tabel dan chart bersih setara ReportLab, band header lega. Minus: bullet point kecil, bar chart sedikit lebih pendek dari WeasyPrint. |
| 4 | ReportLab | Tabel kuat dan file terkecil, tapi judul di band header mepet baris nama perusahaan, garis aksen teal kartu KPI sedikit melayang, ada ruang kosong di bawah chart. |
| 5 | Typst | Tipografi dan spacing tabel sebenarnya paling lega, tapi chart kuartal jadi mungil karena harus muat di halaman 1 bersama callout — terlihat paling lemah di halaman pertama. |
| 6 | LaTeX (Tectonic) | Paling sempit dan terasa kuno dalam implementasi ini: teks band header mepet, rule meta melebar keluar band, aksen KPI melayang, hyphenasi teks justified ("penu-runan"), judul chart rata tengah sendiri, penomoran bab "1 ·" bukan "01 ·". |

Catatan kejujuran: peringkat ini menilai *hasil implementasi saya* untuk satu jenis
dokumen (laporan keuangan bisnis). Typst peringkat 5 hanya karena chart kuartalnya
dipadatkan; tipografinya sendiri terbaik. WeasyPrint vs Chromium bukan adu desain —
keduanya berbagi satu HTML.

## 4. Performa: composing time dan ukuran file

Metode: tiap tool menjalankan ulang pembuatan dari source yang sama sebanyak 3 kali
(warm), diukur wall-clock termasuk startup proses — seperti yang dialami agent.
Median dari 3 run; ukuran file dari PDF hasil run terakhir.

| Tool | Composing time (median) | Run mentah (dtk) | Ukuran file |
|---|---|---|---|
| Typst | 0,05 dtk | 1,16 / 0,05 / 0,05 | 74 KB |
| ReportLab | 0,09 dtk | 1,01 / 0,09 / 0,09 | 8 KB |
| PyMuPDF | 0,23 dtk | 0,24 / 0,21 / 0,23 | 54 KB |
| LaTeX (Tectonic) | 0,81 dtk | 0,81 / 1,15 / 0,73 | 31 KB |
| WeasyPrint | 1,30 dtk | 1,46 / 1,30 / 0,41 | 26 KB |
| Chromium | 1,88 dtk | 2,40 / 1,14 / 1,88 | 124 KB |

Insight performa:

- Untuk dokumen 3 halaman semua di bawah 2 detik; selisih baru terasa pada loop
  iterasi agent atau pembuatan massal. Typst/ReportLab/PyMuPDF < 0,25 dtk membuat
  puluhan percobaan per menit realistis; Chromium < 2 dtk masih nyaman untuk dokumen
  tunggal tetapi paling lambat untuk di-loop.
- **Cold start berbeda jauh dari warm:** run pertama LaTeX/Tectonic mengunduh ratusan
  file bundle TeX (menit-an) sebelum compile pertama; run pertama Typst dan ReportLab
  menunjukkan ~1 dtk (cache font/OS dan kompilasi .pyc) lalu turun ke puluhan ms;
  Chromium selalu membayar startup browser (~1–2 dtk) di setiap run.
- **Ukuran file ditentukan strategi font:** ReportLab terkecil (8 KB) karena font
  Base-14 Helvetica tidak di-embed sama sekali; WeasyPrint 26 KB dan LaTeX 31 KB
  meng-embed font ter-subset; Typst 74 KB meng-embed subset Unicode yang lebih penuh;
  Chromium terbesar (124 KB) karena overhead penulis PDF Skia + subset font browser.
  PyMuPDF 54 KB dengan font Base-14 tidak ter-embed — besarnya dari content stream
  hasil gambar imperatif (disimpan dengan garbage collection + deflate).

## 5. PyMuPDF: asal-usul dan lisensi

- PyMuPDF adalah binding Python resmi untuk **MuPDF**, library rendering PDF yang
  ditulis dalam C oleh **Artifex Software, Inc.** (perusahaan yang sama dengan
  pembuat Ghostscript). Source: github.com/pymupdf/PyMuPDF; nama impor lawas `fitz`
  masih berfungsi sebagai alias.
- Lisensi **dual**: AGPL-3.0 untuk open-source, lisensi komersial terpisah dari
  Artifex untuk aplikasi proprietary. Aman untuk tool internal/agent lokal; produk
  proprietary yang mendistribusikan PyMuPDF perlu lisensi komersial atau memenuhi
  kewajiban AGPL. Alternatif permisif: `pypdf` (BSD, pure-Python, jauh lebih lambat).
- MuPDF/PyMuPDF berjalan penuh lokal (in-process, tanpa cloud/telemetri) setelah
  instalasi — relevan untuk data keuangan yang tidak boleh keluar mesin.

## 6. Studi kasus: `Database-2026-Items-report.pdf` benar buatan PyMuPDF?

**Kesimpulan: bukan. File itu ditulis oleh HeadlessChrome.**

Bukti dari metadata file (7 halaman, 965.685 byte, judul "Database 2026 · Items & Posts"):

- `Producer: Skia/PDF m159` — Skia adalah penulis PDF bawaan Chrome.
- `Creator: Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36
  (KHTML, like Gecko) HeadlessChrome/159.0.0.0 Safari/537.36` — sidik jari headless Chrome.
- `CreationDate` dan `ModDate` identik sampai detik (2026-12-27 16:05:43 UTC),
  khas satu kali penulisan oleh Chrome.
- Signature-nya byte-identical dengan PDF Chromium yang saya hasilkan via Playwright
  di studi ini (`Producer (Skia/PDF m159)`), sedangkan PDF yang saya buat dari nol
  dengan PyMuPDF memiliki `Producer` kosong (`''`) — dari uji langsung.

Caveat metodologi (penting agar kesimpulan tidak overstated): saya menguji sendiri
bahwa PyMuPDF *mempertahankan* Producer/Creator asli saat menyimpan ulang dokumen
secara penuh (simulasi: buka file itu, ubah judul, simpan ulang — Producer tetap
`Skia/PDF m159`). Jadi metadata membuktikan generator asalnya Chromium, tetapi tidak
bisa membuktikan PyMuPDF tidak pernah menyentuhnya sesudahnya (mis. merge kecil).
Klaim "dibuat dengan PyMuPDF" sebagai generator layout tetap tidak benar: layout
HTML/CSS tidak bisa dihasilkan PyMuPDF sebanding Chromium, dan jejak penulis
pertamanya adalah Skia.

## 7. Jebakan implementasi yang ditemukan per tool

### Typst
- `table()` secara default bergaris hitam; harus `stroke: none` eksplisit.
- Versi 0.15 menolak parameter `width:` pada `table()` — untuk membentang penuh
  gunakan kolom `1fr` (bukan `columns: 4` yang shrink-wrap ke konten).
- `text()` tidak menerima parameter `leading` (itu properti `par`).
- Konstruksi chart `grid + align(bottom) + block(height:)` terukur lebih tinggi
  dari hasil rendernya sehingga elemen berikutnya tumpah ke halaman baru; diganti
  kolom block berlebar tetap + `align(center)` per elemen, plus `par(spacing: 0pt)`
  lokal di dalam chart. Label nilai chart bergeser bila stack/`align` mengukur
  lebar dari teks terpanjang — block berlebar tetap memperbaikinya.
- Bar segmen horizontal awalnya ter-center di dalam track; perlu `align(left, …)`.

### WeasyPrint & Chromium (HTML bersama)
- Chrome versi baru ternyata mendukung CSS `@page` margin boxes, sehingga footer
  menjadi ganda bila Playwright `footer_template` juga dipakai. Pilih salah satu
  mekanisme saja (di studi ini: CSS margin box, template dimatikan).
- WeasyPrint mendukung penuh `@bottom-center { content: counter(page) … }` —
  keunggulan paginasi yang tidak dimiliki Chromium versi lama.

### LaTeX (Tectonic)
- Paket `helvet` di bawah XeTeX/Tectonic gagal memetakan font (`TU/phv undefined`)
  dan diam-diam jatuh ke serif Latin Modern, termasuk bold yang hilang. Obatnya
  `fontspec` dengan font sistem (Helvetica Neue ada di macOS).
- Koma desimal Indonesia di dalam `\foreach` TikZ memecah field daftar
  ("42,5%" menjadi dua item) — harus ditulis `42{,}5%`.
- `\colorbox{}` + `\parbox{\textwidth-…}` mudah overfull beberapa pt;
  rule di dalam band bisa melebar melewati kotak bila lebar tabular tidak dihitung
  termasuk `\tabcolsep`.
- Cold start: Tectonic mengunduh bundle paket saat pertama kali (ratusan file).

### ReportLab
- `ParagraphStyle.leading` yang terlalu kecil membuat baris judul besar di band
  header bertumpuk dengan baris kecil di atasnya — leading harus ≥ ukuran font
  terbesar dalam paragraf yang sama.
- Font standar Helvetica adalah WinAnsi: karakter di luar itu (panah, simbol khusus)
  tidak tersedia; umpan balik memakai teks "+18,6%" bukan segitiga.
- Nomor halaman "dari total" butuh trik NumberedCanvas dua-pass.

### PyMuPDF
- `insert_textbox` **mendiamkan teks yang tidak muat**: bila rect lebih pendek dari
  ~1.9 × fontsize, `rc` negatif dan teks hilang tanpa error — tabel bisa kosong
  seluruhnya tanpa kecuali. Selalu periksa nilai baliknya.
- Tidak ada wrap campuran bold/regular bawaan; paragraf kaya gaya harus di-wrap
  manual (diatasi dengan helper word-wrap berbasis `get_text_length`).
- Dokumen baru dari PyMuPDF ber-`Producer` kosong, dan save ulang mempertahankan
  metadata lama (lihat bagian 6) — penting untuk forensik PDF.

### Lingkungan (macOS arm64 sesi ini)
- Homebrew ada di `/opt/homebrew/bin` tetapi tidak masuk PATH default sesi agent;
  di situlah WeasyPrint 68.1, Pandoc, pdftoppm, ImageMagick, dan Python 3.14 berada.
- Typst 0.15.1 dan Tectonic 0.17.0 diinstal via brew saat studi; venv Python dibuat
  di `financial-report/.venv` berisi ReportLab, PyMuPDF, Playwright, Pillow.
  Chrome sistem + cache browser Playwright sudah tersedia.

## 8. Rekomendasi stack untuk AI agent

- **Default umum:** Typst — source teks kompak, compile tercepat (0,05 dtk), pesan
  error dengan lokasi baris yang membantu loop self-correct agent, pagination/TOC/
  referensi bawaan, satu binary tanpa instalasi raksasa.
- **Laporan branded berbasis HTML/CSS:** WeasyPrint — agent paling mahir menulis
  HTML/CSS, dan CSS Paged Media-nya memberi nomor halaman, header berjalan, dan
  kontrol pecah halaman terbaik di kelas open-source.
- **Fidelitas web persis / chart JS:** Chromium via Playwright — layout identik
  browser; terima biaya startup ~2 dtk dan ukuran file terbesar. Waspadai hanya
  satu mekanisme footer (CSS margin box *atau* template).
- **Kontrol presisi per koordinat:** PyMuPDF atau ReportLab — cocok untuk formulir,
  stempel, anotasi, dan dokumen yang elemennya digambar prosedural. PyMuPDF unggul
  sebagai "pisau serbaguna" (baca, gambar, render, ekstrak), ReportLab unggul bila
  flow layout sederhana berbasis kode diinginkan tanpa html.
- **Hindari sebagai default:** LaTeX (lambat di cold start, pesan error kriptik), Prince
  (berbayar). `pypdf`/`PyMuPDF` tetap dipakai untuk post-processing: merge, split,
  metadata, dan render preview untuk QA visual agent.

## 9. Artefak dan cara reproduksi

Semua di bawah direktori proyek ini:

- PDF hasil (masing-masing 3 halaman): `financial-report/output/laporan-keuangan-`
  `{typst,weasyprint,chromium,latex,reportlab,pymupdf}.pdf`
- Contact sheet 6 tool: `financial-report/preview/contact-sheet.png`
  (dibangun `preview/make_contact.py` memakai PyMuPDF untuk render + Pillow)
- Source per tool: `financial-report/typst/report.typ`, `html/report.html` (+
  `html/make_chrome.py`), `latex/report.tex`, `reportlab/make_report.py`,
  `pymupdf/make_report.py`

Perintah reproduksi (PATH perlu memuat `/opt/homebrew/bin`):

```bash
typst compile typst/report.typ output/laporan-keuangan-typst.pdf
weasyprint html/report.html output/laporan-keuangan-weasyprint.pdf
.venv/bin/python html/make_chrome.py
tectonic latex/report.tex --outdir output   # lalu rename report.pdf -> laporan-keuangan-latex.pdf
.venv/bin/python reportlab/make_report.py
.venv/bin/python pymupdf/make_report.py
.venv/bin/python preview/make_contact.py
```

Jejak forensik file teman bisa direproduksi dengan membaca metadata:
`strings Database-2026-Items-report.pdf | grep -i producer`.

## 10. Keterbatasan studi

- Satu jenis dokumen (laporan keuangan bisnis 3 halaman) dan satu gaya desain;
  peringkat visual bisa berubah untuk dokumen akademik (LaTeX/Typst math) atau poster.
- WeasyPrint dan Chromium berbagi satu HTML, jadi perbandingannya soal fidelitas
  mesin, bukan kemampuan desain terpisah.
- Benchmark warm 3 run pada satu mesin; angka WeasyPrint berfluktuasi karena cache
  fontconfig. Ukuran file bergantung strategi font dan opsi kompresi masing-masing.
- Penilaian "cantik" adalah penilaian visual penulis dari render PNG; tidak ada
  uji pengguna buta.
