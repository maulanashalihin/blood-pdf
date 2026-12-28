# Eksperimen: PDF writer murni Blood (`exp/blood-writer`)

Pendekatan: menulis generator PDF dari nol dalam Blood — content stream PDF
dibangun sebagai byte string (rect `re/f`, teks `Tj` Helvetica Base-14,
garis `m/l/S`), objek ditumpuk dengan xref table yang offset-nya dihitung
dari panjang byte. Tanpa dependensi grafis apa pun; output ditulis dengan
`std.sys.Fs.write`. Binary hasil build adalah satu file executable statis
kecil khas Blood (pola fondasi-blood).

## Cara menjalankan

```bash
cd prototype
blood check
blood build blood_pdf_writer.main -o blood-writer
./blood-writer        # menulis output/laporan-keuangan-blood.pdf
```

## Hasil terukur (mesin ini)

- 3 halaman A4, PDF 1.7, 18.055 byte (±18 KB) — **terkecil dari semua jalur**:
  font Base-14 tidak di-embed dan stream sengaja tidak dikompresi di spike ini
- Binary: 286 KB. Build pertama ±3,5 dtk (toolchain 0.0.25); runtime:
  peluncuran pertama 0,45–1,11 dtk, run hangat ±0,01 dtk — composing tercepat
  bersama Typst, tanpa proses interpreter sama sekali
- Metadata terisi penuh dari generator: Title, Author, dan
  `Producer: blood-pdf exp/blood-writer`

## Temuan selama pembuatan

1. **Model kepemilikan Blood 0.0.25 mendikte gaya builder.** Sintaks `let mut`
   sudah dihapus (lokal selalu mutable); buffer yang dimutasi adalah parameter
   `move buf: Vec<u8>` yang dikembalikan lagi ke caller — pola ini yang
   membuat 170+ call site harus ditulis `rect(b, …)` berantai. Checker-nya
   komunikatif: setiap penolakan menyebut konvensi yang benar.
2. **Estimasi lebar adalah titik lemah spike ini.** Wrap paragraf dilakukan
   manual per baris di source, dan posisi lanjutan setelah teks bold memakai
   estimasi lebar karakter (0,52–0,55 × size) — hasilnya gap antar-segmen
   terlihat sedikit lebih lebar dari mesin lain. Produksi nyata butuh
   metrik lebar glyph asli (dari Bediz `measureText` atau tabel AFM), bukan estimasi.
3. **ASCII-only adalah batas nyata writer dari nol.** Teks dibatasi WinAnsi
   (·/— diganti "-", bullet digambar sebagai persegi). Bahasa/script non-Latin
   butuh font embedding + encoding UTF-16BE/ToUnicode yang belum ada di spike.
4. **Kualitas visual dasar sudah setara tier atas** untuk laporan ini: tabel
   accounting, kartu KPI, dan chart semuanya tajam sebagai vektor asli —
   bukti PDF-from-scratch di Blood bukan ide gila, hanya belum punya layout engine.

## Penilaian singkat

Jalur murni-Blood terbukti viable dan paling "Blood": binary 286 KB, runtime
10 ms, file 18 KB. Utang utamanya adalah pekerjaan yang di jalur Bediz sudah
selesai (text shaping, font embedding, measure teks) — jadi keputusan
arsitekturalnya bukan "Blood atau bukan", melainkan "Blood di atas Bediz atau
Blood menggambar sendiri". Spike ini membuktikan opsi kedua mungkin, bukan
bahwa ia gratis.
