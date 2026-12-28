// Laporan Keuangan 2026 — PT Arus Nusantara Tbk (data fiktif, ilustrasi)
#set page(
  paper: "a4",
  margin: (x: 16mm, top: 16mm, bottom: 18mm),
  footer: context align(center)[
    #text(size: 8pt, fill: rgb("#6b7a8d"))[
      PT Arus Nusantara Tbk · Laporan Keuangan 2026 · Halaman #counter(page).get().first() dari #counter(page).final().first()
    ]
  ],
)
#set text(font: ("Helvetica Neue", "Arial"), size: 10.5pt, fill: rgb("#1c2b3a"))
#set par(leading: 0.62em)
#set list(tight: true)

#let navy = rgb("#0f2a44")
#let teal = rgb("#139487")
#let light = rgb("#f2f6fa")
#let subbg = rgb("#e8f0f6")
#let grandbg = rgb("#d9e8e2")
#let grey = rgb("#54687d")
#let linegrey = rgb("#dbe4ee")

#let h2(num, title) = block(above: 14pt, below: 6pt)[
  #text(size: 13pt, weight: "bold", fill: navy)[#text(fill: teal)[#num] · #title]
  #v(2pt)
  #line(length: 100%, stroke: 1.2pt + teal)
]

#let th(txt) = text(fill: white, weight: "bold")[#txt]
#let neg(txt) = text(fill: grey)[#txt]
#let up(txt) = text(fill: rgb("#0d7a6e"), weight: "bold")[#txt]
#let down(txt) = text(fill: rgb("#b3541e"), weight: "bold")[#txt]

// ============ HEADER BAND ============
#block(fill: navy, width: 100%, inset: (x: 18pt, y: 9pt))[
  #text(size: 9pt, weight: "bold", fill: rgb("#8fd8cf"), tracking: 2pt)[PT ARUS NUSANTARA TBK]
  #v(4pt)
  #text(size: 22pt, weight: "bold", fill: white)[Laporan Keuangan Tahunan 2026]
  #v(3pt)
  #text(size: 10.5pt, fill: rgb("#c6d4e4"))[Ringkasan kinerja untuk tahun buku yang berakhir 31 Desember 2026]
  #v(10pt)
  #line(length: 100%, stroke: 0.75pt + rgb("#2b4a68"))
  #v(7pt)
  #table(
    columns: 4, gutter: 12pt, stroke: none,
    text(size: 8.5pt, fill: rgb("#a9bccd"))[Periode laporan],
    text(size: 8.5pt, fill: rgb("#a9bccd"))[Basis penyajian],
    text(size: 8.5pt, fill: rgb("#a9bccd"))[Mata uang],
    text(size: 8.5pt, fill: rgb("#a9bccd"))[Satuan angka],
    text(size: 9pt, weight: "bold", fill: white)[Tahun buku 2026],
    text(size: 9pt, weight: "bold", fill: white)[PSAK / IFRS],
    text(size: 9pt, weight: "bold", fill: white)[Rupiah (Rp)],
    text(size: 9pt, weight: "bold", fill: white)[Rp miliar],
  )
]
#block(height: 4pt, width: 100%, fill: teal)
#v(9pt)

// ============ KPI CARDS ============
#let kpi(label, value, note, notecolor: teal) = block(
  width: 100%, fill: light, stroke: (top: 3pt + teal), inset: 8pt,
)[
  #text(size: 8pt, weight: "bold", fill: rgb("#5b6f84"), tracking: 1pt)[#label]
  #v(2pt)
  #text(size: 18pt, weight: "bold", fill: navy)[#value]
  #v(1pt)
  #text(size: 9pt, weight: "bold", fill: notecolor)[#note]
]
#table(
  columns: 4, gutter: 10pt, stroke: none,
  kpi("PENDAPATAN", "4.280", "+18,6% yoy"),
  kpi("EBITDA", "732", "+35,6% yoy"),
  kpi("LABA BERSIH", "375", "+61,6% yoy"),
  kpi("MARGIN EBITDA", "17,1%", "dari pendapatan", notecolor: grey),
)

// ============ SOROTAN ============
#h2("01", "Sorotan Manajemen")
- *Pendapatan tumbuh double-digit* sebesar 18,6% yoy, didorong segmen Cloud & Data yang naik 24% seiring ekspansi pelanggan enterprise.
- *Margin kotor membaik ke 37,0%* (2025: 35,2%) berkat efisiensi infrastruktur cloud dan otomatisasi operasional.
- *Laba bersih melonjak 61,6%* menjadi Rp375 miliar, ditopang kenaikan laba usaha 45,0% dan penurunan beban keuangan.
- *Posisi kas tetap kuat* di Rp1.142 miliar setelah belanja modal Rp398 miliar untuk pembangunan pusat data tahap kedua.

// ============ INTISARI CALLOUT ============
#v(8pt)
#block(breakable: true, fill: rgb("#eef6f4"), stroke: (left: 4pt + teal), inset: 12pt, width: 100%)[
  *Intisari:* Perseroan menutup 2026 dengan pertumbuhan pendapatan, profitabilitas, dan arus kas operasi
  yang melampaui tahun sebelumnya, sambil tetap menjaga struktur permodalan yang konservatif
  (rasio utang terhadap ekuitas 0,86x).
]
#v(8pt)

// ============ QUARTERLY CHART ============
#block(stroke: 0.75pt + linegrey, inset: 10pt, width: 100%)[
  #set par(spacing: 0pt)
  #text(size: 10pt, weight: "bold", fill: navy)[Pendapatan per Kuartal — 2026]
  #v(5pt)
  #text(size: 8.5pt, fill: rgb("#6b7a8d"))[Rp miliar · total tahun buku 2026: Rp4.280 miliar]
  #v(6pt)
  #let qcol(val, h, label, fillc) = block(width: 2.2cm)[
    #align(center)[#text(size: 9.5pt, weight: "bold", fill: navy)[#val]]
    #v(4pt)
    #align(center)[#rect(width: 1.5cm, height: h, fill: fillc, radius: (top: 3pt))]
    #v(4pt)
    #align(center)[#text(size: 9pt, weight: "bold", fill: grey)[#label]]
  ]
  #table(
    columns: (1fr, 1fr, 1fr, 1fr), gutter: 8pt, stroke: none, align: (center, bottom),
    qcol("980", 1.45cm, "Q1", teal),
    qcol("1.045", 1.55cm, "Q2", teal),
    qcol("1.102", 1.64cm, "Q3", teal),
    qcol("1.153", 1.72cm, "Q4", navy),
  )
  #rect(height: 1.4pt, width: 100%, fill: navy)
]

// ============ PAGE 2: LABA RUGI ============
#pagebreak(weak: true)
#h2("02", "Laporan Laba Rugi")
#text(size: 9pt, fill: grey)[Untuk tahun yang berakhir 31 Desember · dalam Rp miliar, kecuali laba per saham]
#v(6pt)
#table(
  columns: (1fr, 3.2cm, 3.2cm, 3.2cm),
  align: (x, y) => if x == 0 { left } else { right },
  stroke: none,
  fill: (x, y) => {
    if y == 0 { navy }
    else if y in (3, 7, 10) { subbg }
    else if y == 12 { grandbg }
    else if calc.odd(y) { light }
    else { white }
  },
  inset: (x: 8pt, y: 5.5pt),
  table.header(th[Keterangan], th[2025], th[2026], th[Perubahan]),
  [Pendapatan], [3.610], [4.280], up[+18,6%],
  [Beban pokok pendapatan], neg[(2.340)], neg[(2.695)], [+15,2%],
  [#strong[Laba kotor]], strong[1.270], strong[1.585], up[+24,8%],
  [Beban penjualan & pemasaran], neg[(420)], neg[(498)], [+18,6%],
  [Beban umum & administrasi], neg[(310)], neg[(355)], [+14,5%],
  [Penyusutan & amortisasi], neg[(180)], neg[(210)], [+16,7%],
  [#strong[Laba usaha (EBIT)]], strong[360], strong[522], up[+45,0%],
  [Pendapatan keuangan], [45], [62], up[+37,8%],
  [Beban keuangan], neg[(95)], neg[(88)], down[-7,4%],
  [#strong[Laba sebelum pajak]], strong[310], strong[496], up[+60,0%],
  [Beban pajak penghasilan], neg[(78)], neg[(121)], [+55,1%],
  [#strong[Laba tahun berjalan]], strong[232], strong[375], strong[+61,6%],
  [Laba per saham dasar (Rp penuh)], [27,3], [44,1], up[+61,6%],
)
#text(size: 9pt, fill: grey)[EBITDA 2026 sebesar Rp732 miliar (EBIT Rp522 miliar + penyusutan & amortisasi Rp210 miliar), setara margin 17,1%.]

#h2("03", "Pendapatan per Segmen")
#let seg(name, pct, val, colorpct, color) = grid(
  columns: (3.8cm, 1fr, 3.4cm), gutter: 10pt, align: (left, center, right),
  text(weight: "semibold")[#name],
  block(width: 100%, height: 14pt, fill: subbg)[#align(left, rect(width: colorpct, height: 100%, fill: color))],
  text(weight: "bold", fill: navy)[#val],
)
#stack(dir: ttb, spacing: 8pt,
  seg("Cloud & Data", 100%, "1.820 · 42,5%", 100%, teal),
  seg("Perangkat Lunak", 72%, "1.310 · 30,6%", 72%, navy),
  seg("Jasa Profesional", 40%, "720 · 16,8%", 40%, rgb("#5b8db8")),
  seg("Lainnya", 24%, "430 · 10,1%", 24%, rgb("#9db8cc")),
)
#v(6pt)
#text(size: 9pt, fill: grey)[Segmen Cloud & Data menjadi kontributor terbesar dengan pertumbuhan 24% yoy dan menyumbang hampir separuh pendapatan Perseroan.]

// ============ PAGE 3 ============
#pagebreak(weak: true)
#h2("04", "Neraca Ringkas")
#text(size: 9pt, fill: grey)[Per 31 Desember · dalam Rp miliar]
#v(6pt)
#table(
  columns: (1fr, 3.2cm, 3.2cm),
  align: (x, y) => if x == 0 { left } else { right },
  stroke: none,
  fill: (x, y) => {
    if y == 0 { navy }
    else if y in (4, 8) { subbg }
    else if y == 6 { grandbg }
    else if calc.odd(y) { light }
    else { white }
  },
  inset: (x: 8pt, y: 5.5pt),
  table.header(th[Keterangan], th[2025], th[2026]),
  [Kas & setara kas], [890], [1.142],
  [Piutang usaha], [640], [728],
  [Persediaan & aset lancar lain], [310], [356],
  [#strong[Total aset lancar]], strong[1.840], strong[2.226],
  [Aset tidak lancar], [2.000], [2.334],
  [#strong[Total aset]], strong[3.840], strong[4.560],
  [Total liabilitas], [1.920], [2.105],
  [Total ekuitas], [1.920], [2.455],
  [#strong[Total liabilitas & ekuitas]], strong[3.840], strong[4.560],
)

#grid(
  columns: (1fr, 1fr), gutter: 18pt,
  [
    #h2("05", "Rasio Kunci")
    #table(
      columns: (1fr, 1.8cm, 1.8cm),
      align: (x, y) => if x == 0 { left } else { right },
      stroke: none,
      fill: (x, y) => {
        if y == 0 { navy }
        else if calc.odd(y) { light }
        else { white }
      },
      inset: (x: 8pt, y: 5.5pt),
      table.header(th[Rasio], th[2025], th[2026]),
      [Utang / Ekuitas], [1,00x], [0,86x],
      [ROE], [12,1%], [15,3%],
      [ROA], [6,0%], [8,2%],
      [Margin laba bersih], [6,4%], [8,8%],
    )
  ],
  [
    #h2("06", "Arus Kas 2026")
    #table(
      columns: (1fr, 2.6cm),
      align: (x, y) => if x == 0 { left } else { right },
      stroke: none,
      fill: (x, y) => {
        if y == 0 { navy }
        else if y == 4 { subbg }
        else if y == 6 { grandbg }
        else if calc.odd(y) { light }
        else { white }
      },
      inset: (x: 8pt, y: 5.5pt),
      table.header(th[Aktivitas], th[Rp miliar]),
      [Operasi], [812],
      [Investasi], neg[(398)],
      [Pendanaan], neg[(162)],
      [#strong[Kenaikan kas bersih]], strong[252],
      [Kas awal tahun], [890],
      [#strong[Kas akhir tahun]], strong[1.142],
    )
  ],
)

#line(length: 100%, stroke: 0.75pt + linegrey)
#v(4pt)
#text(size: 8.5pt, fill: rgb("#6b7a8d"))[
  Catatan: Angka dalam Rp miliar dibulatkan ke satuan terdekat; persentase dihitung dari angka yang tidak dibulatkan.
  Berbasis PSAK (Standar Akuntansi Keuangan Indonesia) yang konvergen dengan IFRS.
  *Dokumen ini bersifat ilustrasi — seluruh data merupakan contoh fiktif* dan bukan merupakan laporan keuangan
  sungguhan dari emiten mana pun.
]
