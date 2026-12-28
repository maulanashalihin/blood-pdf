---
name: blood-pdf
description: Render HTML templates (invoice, laporan, surat) to PDF via blood-browser. Use when the user asks to create/make/generate a PDF document, invoice, report, or formal letter, or to convert HTML to PDF.
---

# blood-pdf

Dokumen PDF dibuat dari template HTML + data JSON memakai binary
`blood-browser` (versi ter-pin 0.1.1). Kamu (agent) yang mengerjakan semua
langkah teknis; user hanya mendeskripsikan dokumen yang diinginkan.

## Setup (sekali per mesin)

1. Dari checkout repo blood-pdf, jalankan `./install.sh`.
   Script ini memastikan `blood-browser` ada (harus sudah terpasang, atau
   sediakan lewat `BLOOD_BROWSER_BIN`, atau `BLOOD_BROWSER_URL` +
   `BLOOD_BROWSER_SHA256`), memasang CLI `blood-pdf` dan templates ke
   `~/.local/bin` + `~/.local/share/blood-pdf/templates`, lalu smoke-test.
2. Verifikasi: `blood-pdf doctor` harus mencetak `PASS engine` dan
   `PASS smoke render`. Bila FAIL, laporkan apa adanya — jangan mengarang
   perintah unduhan sendiri di luar install.sh.
3. Jangan pernah menjalankan dua hal yang saling bertentangan: bila
   `blood-browser` sudah ada di PATH, install.sh melewatinya dengan aman
   (idempoten; jalankan kapan pun).

## Membuat PDF untuk user

1. Pilih template: `blood-pdf templates` (bawaan: `laporan`, `invoice`, `surat`).
2. Susun data JSON mengikuti placeholder di template. Sintaks:
   - `{{company.name}}` — lookup dotted path, **selalu di-escape HTML**
     (data user yang mengandung `<script>` menjadi teks inert, bukan kode).
   - `{{#each items}} ... {{/each}}` — loop list; di dalamnya `{{field}}`
     mencari field item dulu, lalu root; `{{@index}}` nomor urut 1-based.
     Loop bersarang tidak didukung.
   - Nilai yang ditampilkan apa adanya: format angka/rupiah/tanggal adalah
     tanggung jawab data JSON (tulis string finalnya), bukan template.
3. Render: `blood-pdf render <template> --data <data.json> -o <out.pdf>`
   - Kegagalan data hilang dilaporkan sebagai daftar semua key yang kurang
     sekaligus — lengkapi data lalu render ulang (jangan menebak nilai).
   - `--keep-html <path>` menyimpan HTML hasil substitusi untuk debugging.
4. QA visual sebelum lapor selesai (wajib untuk dokumen user):
   render preview halaman pertama, misalnya
   `blood-browser screenshot --viewport 900x1200 -o /tmp/preview.png file://<html-render>`
   (atau buka PDF-nya) dan periksa sendiri: tidak ada teks terpotong/bertumpuk,
   tabel tidak melewati margin, nomor halaman footer benar.
5. Laporkan ke user: path PDF, jumlah halaman/klaim ringkas, dan apa yang
   masih berupa contoh (mis. data masih dummy) bila berlaku.

## Batas engine yang harus diketahui

- `blood-browser` adalah subset interpreter JavaScript/CSS: template yang
  bergantung pada JS berat (chart dari library JS), CSS Grid yang rumit,
  atau animasi tidak reliabel. Gunakan CSS statis, flex, tabel HTML, dan
  bar chart CSS/SVG inline untuk grafik.
- Selalu render dengan `--print-background` (CLI sudah melakukannya);
  latar navy/kartu hilang bila tidak.
- Font: andalkan stack `Helvetica Neue, Arial, sans-serif`. Font kustom
  via `@font-face` dengan file lokal adalah jalur lanjutan, uji dulu per kasus.

## Troubleshooting

- `blood-browser tidak ditemukan` → jalankan `./install.sh` (lihat Setup).
- `data hilang untuk placeholder: ...` → tambahkan key tersebut ke JSON.
- PDF terpotong di kanan → lebar konten template melebihi margin;
  perkecil font/gambar atau cek `--margin` CLI.
- Halaman kosong di akhir → hapus spasi/`<br>` berlebih di akhir template.
