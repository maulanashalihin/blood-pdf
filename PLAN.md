# PLAN: blood-pdf

Dokumen rencana (draft untuk dikonfirmasi — goal & kriteria selesai di bawah baru
dibekukan setelah owner menyetujui pendekatan dan keputusan di Bagian 8).
Tanggal riset: 28 Desember 2026. Temuan benchmark PDF sebelumnya: `RESEARCH.md`.

## 0. Rekomendasi pendekatan (ringkas)

**Bediz-first, inti Blood.** Bangun `blood-pdf` sebagai lapisan dokumen + layout
di atas `PDFDocument` Canvas-2D milik Bediz (engine 2D yang ditulis dalam Blood):
Blood sendiri yang terminalnya menggambar arbitrer, Bediz yang mengurus penulisan
PDF-nya (vektor asli, multi-page, anotasi, image embed, sampai PDF/A). Validasi
dulu lewat paket Node `@code-a-man/bediz` (jalur tercepat membuktikan API-nya),
lalu inti dipindah ke Blood murni mengikuti pola distribusi ekosistem
(git-tagged package seperti BloodHeroUI, binary Tunggal seperti fondasi-blood).

Alasan utama: Bediz adalah satu-satunya produk Blood yang sudah membuktikan
jalur Blood-graphics → PDF nyata (suite upstream `pdf` 31/31 lulus, termasuk
pages, annotations, dan metadata PDF/A), sehingga blood-pdf tidak mulai dari nol
dan tidak perlu meng-embed engine asing (WeasyPrint/Chromium/MuPDF) di hari pertama.

## 1. Goal dan definisi selesai

**Goal:** blood-pdf menjadi generator PDF dari ekosistem Blood — library + CLI
untuk membuat dokumen bisnis (laporan, faktur, sertifikat, kartu) yang cantik,
multi-halaman, deterministik, dan bisa dipakai dari Blood, Node, dan (nanti)
web/mobile.

**Definisi selesai MVP** (bukan janji abadi, diukur di mesin ini):

1. Satu perintah menghasilkan ulang laporan keuangan 2026 yang sama persis
   datanya dengan `RESEARCH.md` (PT Arus Nusantara Tbk, 3 halaman A4).
2. Contact sheet visualnya tidak kalah dari baseline WeasyPrint/PyMuPDF di
   `RESEARCH.md` (tidak ada teks hilang, bertumpuk, atau tabel terpotong).
3. Metadata PDF benar: `/Producer` tertulis blood-pdf, title/author terisi,
   halaman terhitung benar (pelajaran forensik dari file teman: jangan sampai
   identitas generator tidak terlacak).
4. `blood check` + `blood test` hijau, termasuk golden test per halaman.
5. README + AGENTS.md untuk agent (konvensi ekosistem: blood-native & fondasi
   sama-sama mengemas instruksi agent di dalam repo).

## 2. Hasil riset produk yang dilampirkan

| Produk | Apa itu | Relevansi langsung ke blood-pdf | Maturitas / lisensi |
|---|---|---|---|
| blood-lang.org (Blood, Anomaly) | Bahasa terkompilasi: memory-safe tanpa GC, typed effects (`needs {}`), model checking, native UI (`pkg/ui`), kompilasi ke native & WASM. **Pre-alpha**, crypto/TLS unaudited. | Rumah bahasanya. Fitur yang bisa dimanfaatkan: effects untuk I/O font/file yang terdeklarasi, property test untuk generator, `@derive` untuk binding JSON data dokumen. | Pre-alpha; pin versi wajib (sibling memakai 0.0.23–0.0.25, ada fragmentasi versi). |
| bediz (code-a-man) | Engine grafis 2D ditulis dalam Blood; API Canvas 2D di Node (`@code-a-man/bediz`); register font, measure teks (CoreText di macOS, HarfBuzz+Fribidi di Linux), path/gradient/pattern/clip, load SVG, encode PNG/JPEG/WebP/AVIF/GIF, **dan `PDFDocument` multi-page**. | **Jangkar utama.** `PDFDocument` mendukung: `beginPage(w,h)` ctx Canvas, `endPage()`, metadata (title/author Unicode), annotasi link/destination sadar-transform, embed image + SMask, `compressionLevel`, `rasterDPI`, dan mode `pdfa: true` (OutputIntent + XMP). Peta jalan blood-pdf = lapisan layout di atas API ini. | Sangat muda: 7 commit, v0.0.2, 37 star. MPL-2.0 (file aplikasi terpisah boleh berlisensi sendiri; modifikasi file Bediz harus dibuka source-nya). Batas tercatat: text layout dan bytes bisa berbeda antarplatform; konversi teks SVG terbatas. |
| BloodJS (aperturerobotics) | JavaScript engine yang ditulis utuh dalam Blood: isolate terkonfinasi, host functions, limits (steps/memory/timeout), snapshot sesi. | Pola arsitektur "engine dalam Blood + host tipis" yang persis bisa ditiru blood-pdf. Nilai tambah fase akhir: template buatan user/agent berupa JS tidak tepercaya bisa dijalankan terisolasi dengan host function gambar blood-pdf. | Aktif (206 commit), API publik masih bisa berubah; pure Blood tanpa dependensi C. |
| blood-native (erkamyaman) | App iOS/Android dalam Blood via Expo (React Native Fabric) atau Plasma standalone (layout dihitung Blood, host platform menggambar). | Preseden distribusi mobile: pola native module by-name (`v.call("power", …)`) adalah jalan masuk blood-pdf ke komponen mobile (generate/share di device via host UIKit/Android) bila nanti dibutuhkan. Plasma juga preseden "Blood menghitung layout, platform mengukur teks" — analog dengan Blood menghitung layout, Bediz menggambar. | Early alpha (dibuat 24 Des 2026), MIT, 447 star. Tidak berafiliasi Anomaly/Expo. |
| BloodHeroUI (Porabuild) | 74 komponen UI di atas `pkg/ui` Blood (macOS/Win/Linux/web), tema OKLCH live, 245 ikon Lucide, **headless deterministic capture** (replay input → PNG/contact strip/klip 60fps). | Bukan generator PDF, tapi dua hal kepakai: (a) pola QA visual deterministik untuk regression test blood-pdf (pinjam ide contact-strip-nya), (b) pola distribusi paket git bertag (`packages/core`, `theme`, `components`) + `llms.txt` untuk agent. Token tema OKLCH bisa menginspirasi token style dokumen. | v0.1.6, Apache-2.0, 91 star. |
| fondasi-blood (maulanashalihin) | Starter web production-shaped dalam Blood: satu binary statis ~3,9 MB, SQLite via FFI shim amalgamation, `html.Buffer` escape-by-construction, WorkerLane, 74 test + coverage gate, deploy via prompt. | Cetak biru bentuk produk Blood yang sudah terbukti di tangan owner: effects terdeklarasi (`needs { Shim }`), template builder yang aman by construction, lifecycle `scripts/dev.sh`, dan pola "FFI shim + vendored C" bila nanti perlu library C. blood-pdf sebagai service/route paling konsisten lahir di pola ini. | Template aktif owner, MIT, Blood v0.0.25+ ter-pin. |

Kondisi lokal yang relevan: checkout sibling sudah ada di mesin ini —
`blood-db` (DB versioned ditulis dari nol dalam Blood, MIT, multi-runtime
CLI/C/Python/WASM/Node/MCP — preseden produk "from scratch in Blood" +
permukaan binding), `blood-ui/BloodHeroUI` (klon lokal), `bloodletter` (situs +
app belajar Blood — preseden distribusi app/website, relevansi langsung kecil),
`blood-ql` (direktori kosong, belum dimulai), `blood-lang` (checkout parsial,
hanya bench-web — tidak bisa diandalkan sebagai referensi stdlib lokal),
serta `blood-browser` (binary lokal yang sudah ada — kandidat backend HTML
yang perlu diverifikasi kemampuan PDF-nya pada fase spike bila jalur HTML dipilih).

Bahasa Blood sendiri tidak punya modul PDF di stdlib yang ditemukan dari riset
ini; halaman resminya menonjolkan `pkg/ui` dan WebAssembly, bukan PDF. Jadi
ruang blood-pdf memang kosong di ekosistem — tidak ada tumpang-tindih langsung
dengan produk yang dilampirkan selain Bediz di lapisan bawah.

## 3. Opsi pendekatan yang dipertimbangkan

| Opsi | Cara kerja | Nilai plus | Nilai minus |
|---|---|---|---|
| **A. Bediz-first (direkomendasikan)** | Blok dokumen digambar ke ctx Canvas 2D dari `PDFDocument` Bediz; blood-pdf membangun API dokumen/layout di atasnya. Mulai dari paket Node, inti bermigrasi ke Blood memakai source Bediz. | Mesin PDF paling dekat ekosistem sudah nyata (multi-page, anotasi, PDF/A); teks di-measure/di-shape oleh Bediz (CoreText/HarfBuzz); vektor asli bukan raster; satu tim bahasa. | Bediz sangat muda (7 commit, v0.0.2) — API bisa churn, pin versi/fork mungkin perlu; kontrol metadata Producer belum terverifikasi; Canvas 2D menuntut layout kita sendiri (seperti PyMuPDF imperatif, lihat Bagian 7). |
| B. PDF writer dari nol dalam Blood | Tulis generator sintaks PDF sendiri: object graph, content stream, font subsetting, xref. | Murni Blood tanpa dependensi; kontrol penuh; preseden pola blood-db ("from scratch"). | Pekerjaan terbesar: shaping teks, wrap, subsetting font, kompresi harus dibuat sendiri; risiko bug validitas PDF tinggi; duplikasi hal yang sudah dipecahkan Bediz. |
| C. Wrapper engine mapan (WeasyPrint/Typst/Chromium) | Blood CLI/listener memanggil binary eksternal (subprocess) atau FFI shim ala fondasi SQLite. | Hasil paling cantik hari ini untuk dokumen mengalir (lihat RESEARCH.md); pagination matang. | Bukan "Blood" secara substansi, dependensi binary besar dan lisensi campur (WeasyPrint/BSD, Chromium/BSD-style, MuPDF AGPL bila dipakai); distribusi binary tunggal fondasi-style hilang. |
| D. HTML → headless render (blood-browser/Chromium lokal) | Template HTML dirender mesin browser existing lalu di-print ke PDF. | Reuse aset lokal; fidelitas desain web penuh termasuk chart JS. | Bergantung mesin browser; kasus forensik di RESEARCH.md menunjukkan ini jalur file teman — sah, tapi bukan diferensiasi blood-pdf; pagination CSS print masih jebakan klasik. |

Keputusan: **A sebagai jalur utama**, C/D hanya sebagai backend opsional fase akhir
(bila dokumen prose panjang menuntut flow layout kelas WeasyPrint), B ditolak
untuk MVP karena menduplikasi Bediz.

## 4. Arsitektur yang diusulkan

Empat lapis, masing-masing satu pertanyaan:

1. **`pdf` core (Blood)** — model dokumen: `Doc` (metadata, judul, penulis,
   Producer="blood-pdf"), `Page` (ukuran A4/Letter/custom, margin, crop box),
   operasi gambar setara Canvas 2D yang diterjemahkan ke content stream PDF
   lewat Bediz. Tidak tahu soal laporan/tabel; hanya "gambar di halaman".
2. **`layout`** — heart of blood-pdf: elemen flow (`Paragraph`, `Heading`,
   `Table`, `Image`, `Rule`, `Spacer`, `PageBreak`, header/footer per halaman),
   word-wrap memakai text-measure dari host gambar (Bediz: `measureText` +
   font terdaftar), pecah tabel/paragraf antar halaman, penomoran halaman.
   Di sinilah pelajaran PyMuPDF dari RESEARCH.md diterapkan: text box tidak
   boleh diam-diam membuang teks — layout engine wajib mengukur dulu dan
   memecah sebelum menggambar, dan overflow menjadi error, bukan teks hilang.
3. **`components`** — elemen siap pakai gaya laporan keuangan: kartu KPI,
   tabel data (header navy, zebra, subtotal/grand total), bar chart vertikal/
   horizontal, callout. Token gaya (warna, spacing, skala font) ala tema
   BloodHeroUI/beUI agar dokumen konsisten.
4. **Permukaan (satu per satu, bukan sekaligus):**
   - Library Blood (`package.blood` git-tagged, pola BloodHeroUI).
   - CLI satu binary (pola fondasi): `blood-pdf render <spec.json> -o out.pdf`.
   - Paket Node/TS tipis di atas Bediz (pola Bediz/BloodJS: engine Blood,
     host Node) agar langsung bisa dipakai ekosistem JS.
   - Route/module di fondasi-blood (generate on-demand di server) — fase lanjut.
   - (Opsional, akhir) Sandbox template JS via BloodJS host functions, dan
     modul mobile via pola blood-native `v.call`.

Font: registrasi file TTF/OTF lewat mekanisme Bediz
(`GlobalFonts.registerFromPath` di Node; padanan Blood-nya di fase inti),
embed subset mengikuti apa yang Bediz lakukan saat ini; script kompleks
disandarkan pada CoreText (macOS) / HarfBuzz (Linux) bawaan Bediz.

## 5. Tahapan kerja

### Fase 0 — Spike verifikasi Bediz (pendek, pengaman risiko)
- Instal `@code-a-man/bediz`, render ulang laporan keuangan `RESEARCH.md`
  memakai Canvas 2D JS langsung ke `PDFDocument` (3 halaman A4).
- Verifikasi khusus: (a) `measureText`/registrasi font + wrap manual,
  (b) apakah `/Producer` bisa diisi "blood-pdf" atau default Bediz,
  (c) perilaku freeze halaman saat menggambar antar-page tertunda,
  (d) validasi output (pdfinfo + render PNG + cek xref), (e) biaya lisensi MPL
  untuk jalur ini.
- **Gate:** bila PDF spike tidak lolos QA visual atau Producer tak bisa dikontrol,
  berhenti dan evaluasi ulang Opsi C sebelum Fase 1.

### Fase 1 — MVP inti Blood
- Paket Blood `blood-pdf`: core + layout minimal (paragraf wrap, heading, tabel
  sederhana dengan pecah halaman, gambar, page break, header/footer nomor halaman).
- CLI `blood-pdf render` dari spec JSON; contoh laporan keuangan jadi aplikasi uji.
- Test: `blood check`, unit + property test (Blood punya property test bawaan —
  cocok untuk generator), golden PNG per halaman.
- **Gate:** kriteria selesai Bagian 1 poin 1–4 terpenuhi untuk contoh laporan.

### Fase 2 — Komponen laporan & kualitas produksi
- Komponen laporan (kartu KPI, tabel accounting, bar chart) + token gaya.
- Anotasi link/destination, embed gambar bertransparansi, opsi PDF/A dan
  kompresi/rasterDPI diteruskan ke `PDFDocument` Bediz.
- QA visual deterministik gaya BloodHeroUI: render halaman ke PNG contact strip
  sebagai regression test (script `make_contact.py` di proyek ini adalah prototipe
  kasarnya).
- **Gate:** contact sheet blood-pdf sejajar baris PyMuPDF/WeasyPrint di RESEARCH.md.

### Fase 3 — Permukaan distribusi
- Paket Node/TS resmi (engine Blood yang sama, binding tipis).
- Integrasi fondasi-blood sebagai route generator (binary tunggal tetap).
- llms.txt/AGENTS.md + README benchmark (composing time & ukuran file, diukur
  dengan protokol RESEARCH.md Bagian 4).

### Fase 4 — Opsional, hanya bila terbukti perlu
- Backend HTML (WeasyPrint/blood-browser) untuk dokumen prose mengalir panjang.
- Template JS tak tepercaya di BloodJS dengan host functions blood-pdf.
- Modul mobile blood-native (generate/share PDF di device).
- Eksplorasi backend: apakah Bediz Blood-core bisa dipakai langsung sebagai
  dependensi Blood (menghapus Node dari jalur utama), termasuk patch Producer.

## 6. Risiko dan mitigasi

| Risiko | Dampak | Mitigasi |
|---|---|---|
| Bediz sangat muda (7 commit, 0.0.2); API berubah | Rework lapis atas | Pin versi persis; isolasi Bediz di balik antarmuka `pdf` core kita; Fase 0 gate sebelum investasi besar. |
| Blood pre-alpha, versi sibling terfragmentasi (0.0.23 vs 0.0.25) | Build tak reproduksibel | Pin satu toolchain sejak Fase 1 (ikut fondasi: v0.0.25+), catat di README/CI. |
| Text layout Bediz bisa berbeda antarOS (peringatan COMPATIBILITY.md) | Golden test flaky lintas platform | Golden PNG per OS; selalu registrasi font eksplisit, jangan andalkan font sistem. |
| Metadata Producer tak bisa diatur | Identitas produk hilang (pelajaran kasus file teman) | Spike Fase 0 khusus hal ini; bila perlu, kontribusi patch ke Bediz (MPL mengharuskan source modifikasi dibuka — masih sejalan). |
| Layout engine kita mengulang jebakan PyMuPDF (teks hilang diam-diam) | Dokumen rusak tanpa error | Prinsip layout: ukur-dulu-baru-gambar; overflow = error compile/run, bukan clip; property test untuk invarian "tidak ada teks hilang". |
| Lisensi MPL-2.0 Bediz | Kewajiban bila memodifikasi file Bediz | Gunakan sebagai dependensi tanpa modifikasi di MVP; file blood-pdf sendiri berlisensi MIT (konsisten fondasi/blood-native/blood-db) sebagai karya terpisah. |

## 7. Pelajaran dari RESEARCH.md yang ikut menentukan desain

- PDF generatif imperatif (PyMuPDF) bisa secantik tool mana pun, tetapi layout
  harus dihitung sendiri — karena itu lapis `layout` adalah investasi utama, bukan
  ornamen. Typst paling cepat (0,05 dtk) juga pengingat: API teks/markup yang baik
  membuat agent bisa self-correct; blood-pdf harus menyediakan pesan error berkoordinat jelas.
- Measure-first adalah pembeda: kegagalan versi PyMuPDF pertama (tabel kosong karena
  `insert_textbox` menolak rect pendek) tidak boleh terulang di API blood-pdf.
- QA harus visual dan deterministik: contact sheet + metadata check adalah bagian
  dari definisi selesai, bukan tambahan.

## 8. Keputusan yang perlu dikonfirmasi owner

1. **Permukaan MVP yang didahulukan:** (rekomendasi) library Blood murni + CLI;
   alternatif: paket Node/TS dulu untuk validasi pasar lebih cepat.
2. **Cakupan dokumen MVP:** (rekomendasi) laporan fixed-layout setara laporan
   keuangan di RESEARCH.md + flow dasar (paragraf/tabel pecah halaman); bukan
   prose panjang penuh di hari pertama.
3. **Font:** embed TTF/OTF terdaftar via Bediz sejak MVP, script kompleks
   disandarkan pada shaping bawaan Bediz — diterima?
4. **Lisensi blood-pdf:** MIT untuk kode sendiri (dependensi Bediz tetap MPL-2.0) —
   setuju?
5. **Pin toolchain Blood:** ikut fondasi (v0.0.25+) mengingat blood-native/Bediz
   bermain di 0.0.23 — setuju satu pin di 0.0.25+?
