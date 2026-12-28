# blood-pdf

Render template HTML menjadi PDF yang cantik, cepat, dan deterministik —
digambar oleh [`blood-browser`](https://blood-lang.org) 0.1.1 (browser
headless ekosistem Blood, satu binary ±24 MB, tanpa Chrome/Node/Python).

Filosofi produknya sederhana: **user mendeskripsikan dokumennya, AI agent
yang mengerjakan sisanya.** Template dan data adalah dua file teks biasa;
engine dan CLI-nya tetap. Latar belakang riset enam renderer dan tiga
pendekatan (Canvas Bediz, HTML, writer murni Blood) ada di `RESEARCH.md`
dan `APPROACHES.md`; v1 ini adalah jalur HTML yang dipromosikan ke `main`.

## Instalasi

Cara agent (disarankan untuk user umum): berikan file `SKILL.md` repo ini
kepada agent terminalmu — agent akan memasang semuanya dan memverifikasi
dengan smoke test.

Manual, dari checkout repo ini:

```bash
./install.sh            # memasang CLI + templates, memastikan blood-browser ada
blood-pdf doctor        # verifikasi engine + smoke render
```

`install.sh` tidak mengunduh apa pun secara diam-diam: bila `blood-browser`
belum ada, sediakan lewat `BLOOD_BROWSER_BIN=/path/binary` atau
`BLOOD_BROWSER_URL=… BLOOD_BROWSER_SHA256=… ./install.sh` (checksum diverifikasi).

## Pemakaian

```bash
blood-pdf render invoice --data examples/invoice.json -o invoice.pdf
blood-pdf render laporan --data examples/laporan.json -o laporan.pdf
blood-pdf render surat   --data examples/surat.json   -o surat.pdf
blood-pdf templates     # daftar template terpasang
blood-pdf doctor        # cek engine + smoke render
blood-pdf version
```

Template bisa berupa nama bawaan (`laporan`, `invoice`, `surat`) atau path
file `.html` sendiri.

### Format data

Placeholder `{{dotted.path}}` diisi dari JSON dan **selalu di-escape HTML**
(data tidak pernah menjadi kode). Loop disediakan untuk daftar:

```html
{{#each items}}<tr><td>{{@index}}</td><td>{{description}}</td><td>{{amount}}</td></tr>{{/each}}
```

Di dalam loop, nama field dicari di item terlebih dahulu. Key yang hilang
dilaporkan sekaligus dalam satu pesan — lengkapi JSON lalu render ulang.

## Template bawaan

| Nama | Isi | Contoh data |
|---|---|---|
| `laporan` | Laporan keuangan multi-halaman: KPI, sorotan, chart kuartal, laba rugi, segmen, neraca, rasio, arus kas | `examples/laporan.json` |
| `invoice` | Faktur dengan daftar item, subtotal/PPN/total, instruksi pembayaran | `examples/invoice.json` |
| `surat` | Surat resmi berkepala perusahaan dengan tanda tangan | `examples/surat.json` |

## Batasan yang diketahui

- Rendering memakai subset engine blood-browser: andalkan CSS statis
  (flex, tabel, `@page`, margin box untuk footer bernomor). Chart berbasis
  JavaScript berat tidak didukung — gunakan bar/div atau SVG inline.
- Font mengikuti stack sistem (`Helvetica Neue, Arial, sans-serif`).
- PDF/A dan PDF ter-tag adalah roadmap engine, bukan janji v1.

## Roadmap

- **v2:** engine Canvas Bediz (`exp/canvas-bediz`) sebagai backend presisi
  (vektor asli, anotasi, PDF/A), berbagi inti layout yang sama.
- Template tambahan dan binding data yang lebih kaya berdasarkan kebutuhan nyata.

## Lisensi

MIT — lihat `LICENSE`. Engine rendering-nya adalah blood-browser (proyek
terpisah, ekosistem Blood).
