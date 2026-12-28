# Eksperimen: Canvas via Bediz (`exp/canvas-bediz`)

Pendekatan: menggambar laporan dengan API Canvas 2D Bediz ke `PDFDocument`
(`@code-a-man/bediz`), yang menerjemahkan operasi gambar menjadi PDF vektor.
Geometri dan data identik dengan `financial-report/pymupdf/make_report.py`;
file ini porting-nya ke JavaScript.

## Cara menjalankan

```bash
cd prototype
npm install
node make.mjs   # menulis output/laporan-keuangan-bediz.pdf
```

Font: Arial regular + Arial Bold dari sistem didaftarkan ke Bediz
(`GlobalFonts.registerFromPath`), fallback `sans-serif` sistem.

## Hasil terukur (mesin ini)

- 3 halaman A4, PDF 1.7, 209.849 byte (±205 KB)
- Composing time: run pertama 0,65 dtk (muat native module), berikutnya
  0,14 / 0,08 / 0,08 dtk (median hangat ±0,08 dtk) — sekelas Typst/ReportLab
- Metadata: `producer: "blood-pdf (exp/canvas-bediz)"` dari opsi konstruktor
  dihormati (di file teman antum di RESEARCH.md, Producer-lah penanda generatornya);
  tanpa opsi itu default-nya `Bediz`
- Anotasi: `annotateLinkUrl` pada band header menghasilkan `/URI` yang valid
  di output — diferensiator yang tidak dimiliki jalur drawing Python kita

## Temuan selama pembuatan

1. **Registry font Bediz menimpa per nama family internal.** Mendaftarkan
   Arial.ttf lalu Arial Bold.ttf membuat SEMUA teks Arial ikut bold (dibuktikan
   dengan PDF diagnostik: kelima varian string font Arial keluar bold, hanya
   `sans-serif` yang regular benar). Obatnya: daftarkan Bold dulu dengan alias
   `ArialBold`, regular terakhir sebagai `Arial`, lalu pilih family per weight
   di string font. Setelah itu hierarki regular/bold benar — dengan harga
   ukuran file naik dari 128 KB ke 205 KB (kedua face ter-embed).
2. **Layout tetap tanggung jawab kita.** Canvas menyediakan `measureText`,
   tetapi wrap paragraf, pecah tabel, dan penomoran halaman harus dibangun
   manual — sama seperti versi PyMuPDF. `beginPage`/`endPage` berurutan itu
   sederhana dan deterministik.
3. **Kualitas visual setara tier atas** (WeasyPrint/Chromium di RESEARCH.md):
   kartu KPI, tabel accounting, dan bar chart sama tajamnya; bullet point
   tampil proporsional dibanding versi PyMuPDF.

## Penilaian singkat

Pendekatan Canvas-via-Bediz terbukti layak sebagai jalur utama blood-pdf:
PDF vektor asli dari engine berbahasa Blood, metadata terkontrol, cepat.
Utang utamanya adalah layout engine yang harus dibangun sendiri di fase
berikutnya (wrap, flow, pecah halaman) — persis pekerjaan Fase 1 di PLAN.md.
