# Eksperimen: HTML via blood-browser (`exp/html-blood-browser`)

Pendekatan: laporan ditulis sebagai HTML/CSS (file yang sama dengan baseline
WeasyPrint/Chromium di `financial-report/html/report.html`), lalu di-render
ke PDF oleh **`blood-browser`** — browser headless ekosistem Blood yang sudah
terpasang di mesin ini (`~/.local/bin/blood-browser`), memakai perintah
`pdf` native-nya.

## Cara menjalankan

```bash
cd prototype
./make.sh     # blood-browser pdf --paper A4 --print-background --margin "16mm 16mm 18mm 16mm"
```

Flag yang menentukan: `--paper A4`, `--print-background` (tanpa ini band navy
dan kartu KPI kehilangan latar), `--margin` empat nilai (atas kanan bawah kiri).

## Hasil terukur (mesin ini)

- 3 halaman A4, PDF 1.7, 50.411 byte (±49 KB), `Producer: blood-browser`,
  judul diambil dari `<title>` dokumen
- Composing time: run pertama 0,18 dtk; run berulang identik 0,01–0,06 dtk
  (engine hangat/cache render — tidak ada flag cache di help; angka jujurnya
  adalah run pertama). Sebagai pembanding: WeasyPrint 1,30 dtk, Chromium 1,88 dtk
  untuk HTML yang sama persis (RESEARCH.md Bagian 4)
- Kualitas visual: nyaris tak terbedakan dari output WeasyPrint/Chromium —
  flex KPI, tabel accounting, bar chart, zebra row, dan footer
  `@page @bottom-center` ("Halaman X dari 3") semuanya dirender benar dan
  tunggal (tanpa perlu flag `--header-footer` bawaan)

## Temuan selama pembuatan

1. **Engine print blood-browser menghormati subset CSS yang kita pakai** —
   termasuk CSS Paged Media margin boxes, yang di versi lama Chromium justru
   bermasalah (footer dobel). Ini temuan terbaik dari eksperimen ini: jalur
   HTML tidak lagi bergantung pada Chromium/WeasyPrint asing.
2. **Batasnya tetap engine blood-browser sendiri:** JS/CSS subset interpreter
   (documented di AGENTS.md mesin ini). Chart berbasis JS berat atau CSS modern
   di luar subset bisa gagal diam-diam — laporan statis seperti ini aman,
   dashboard JS kompleks belum tentu.
3. Kecepatan hangat yang ekstrem mengubah kalkulasi loop agent: render-ulang
   identik nyaris gratis, jadi iterasi desain HTML bisa sangat rapat.

## Penilaian singkat

Pendekatan HTML-via-blood-browser adalah kandidat terkuat jalur "dokumen
mengalir": kualitas visual tier atas, tercepat di kelasnya, dan yang paling
penting — **ekosistem Blood sendiri yang menggambar**, bukan browser asing.
Utangnya adalah kepatuhan subset engine: setiap fitur CSS/JS baru yang
disentuh template harus diverifikasi per halaman, bukan diasumsikan.
