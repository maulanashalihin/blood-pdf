// Laporan Keuangan 2026 via Bediz Canvas 2D -> PDFDocument (eksperimen exp/canvas-bediz).
// Geometri sama persis dengan versi PyMuPDF di financial-report/pymupdf/make_report.py,
// digambar dengan API Canvas (fillRect/fillText) ke PDF vektor Bediz.
import { writeFileSync, mkdirSync } from 'node:fs'
import { PDFDocument, GlobalFonts } from '@code-a-man/bediz'

const W = 595, H = 842, M = 45, CW = W - 2 * M
const NAVY = '#0f2a44', TEAL = '#139487', LIGHT = '#f2f6fa', SUBBG = '#e8f0f6'
const GRANDBG = '#d9e8e2', GREY = '#54687d', MUTED = '#6b7a8d', LINEGREY = '#dbe4ee'
const UP = '#0d7a6e', DOWN = '#b3541e', BANDMUTED = '#a9bccd', BANDACCENT = '#8fd8cf'
const BANDSUB = '#c6d4e4', BANDLINE = '#2b4a68', MIDBLUE = '#5b8db8', PALEBLUE = '#9db8cc'
const CALLOUTBG = '#eef6f4', WHITE = '#ffffff', BLACK = '#1c2b3a'

// Registry Bediz menimpa face per nama family internal font: mendaftarkan
// Arial Bold membuat request 'Arial' ikut bold (terbukti di diag-font).
// Urutan dibalik — bold dulu (alias ArialBold), regular terakhir agar
// family 'Arial' kembali menunjuk face regular.
let registered = false
try {
  registered = GlobalFonts.registerFromPath('/System/Library/Fonts/Supplemental/Arial Bold.ttf', 'ArialBold')
    && GlobalFonts.registerFromPath('/System/Library/Fonts/Supplemental/Arial.ttf', 'Arial')
} catch { /* fallback sans-serif sistem */ }

const fontStr = (size, bold) => registered
  ? `${size}px ${bold ? 'ArialBold' : 'Arial'}`
  : `${bold ? 'bold ' : ''}${size}px sans-serif`
function txt(ctx, s, x, y, { size = 10.5, bold = false, color = BLACK, align = 'left' } = {}) {
  ctx.fillStyle = color; ctx.font = fontStr(size, bold); ctx.textAlign = align
  ctx.fillText(s, x, y); ctx.textAlign = 'left'
}
function rect(ctx, x, y, w, h, fill) { ctx.fillStyle = fill; ctx.fillRect(x, y, w, h) }
function hline(ctx, x1, x2, y, color, width = 1) {
  ctx.strokeStyle = color; ctx.lineWidth = width
  ctx.beginPath(); ctx.moveTo(x1, y); ctx.lineTo(x2, y); ctx.stroke()
}
function measure(ctx, s, size, bold) { ctx.font = fontStr(size, bold); return ctx.measureText(s).width }

// Paragraf kaya gaya (bold/regular) dengan wrap manual berbasis measureText.
function wrapRich(ctx, x, y, width, segments, { size = 10.5, leading = 15, color = BLACK } = {}) {
  const tokens = []
  for (const [text, bold] of segments)
    for (const w of text.split(' ').filter(Boolean)) tokens.push([w + ' ', bold])
  const lines = []; let cur = [], curW = 0
  for (const tok of tokens) {
    const tw = measure(ctx, tok[0], size, tok[1])
    if (cur.length && curW + tw > width) { lines.push(cur); cur = []; curW = 0 }
    cur.push(tok); curW += tw
  }
  if (cur.length) lines.push(cur)
  for (const line of lines) {
    let cursor = x
    for (const [rtext, bold] of line) {
      txt(ctx, rtext, cursor, y, { size, bold, color })
      cursor += measure(ctx, rtext, size, bold)
    }
    y += leading
  }
  return y - leading
}

function heading(ctx, y, num, title) {
  txt(ctx, num, M, y, { size: 13, bold: true, color: TEAL })
  txt(ctx, title, M + measure(ctx, num + ' · ', 13, true), y, { size: 13, bold: true, color: NAVY })
  hline(ctx, M, W - M, y + 8, TEAL, 1.2)
  return y + 8
}
function bullet(ctx, y, segments) {
  txt(ctx, '•', M, y, { size: 13, bold: true, color: TEAL })
  return wrapRich(ctx, M + 12, y, CW - 12, segments) + 22
}
function footer(ctx, n) {
  txt(ctx, `PT Arus Nusantara Tbk · Laporan Keuangan 2026 · Halaman ${n} dari 3`,
      W / 2, H - 24, { size: 8, color: MUTED, align: 'center' })
}
function drawTable(ctx, x, y, widths, header, data, aligns, special = {}, colors = {}, rowH = 20, headH = 24, size = 9.5) {
  const totalW = widths.reduce((a, b) => a + b, 0)
  rect(ctx, x, y, totalW, headH, NAVY)
  let cx = x
  header.forEach((h, j) => {
    const al = aligns[j]
    txt(ctx, h, al === 'right' ? cx + widths[j] - 8 : cx + 8, y + 16,
        { size, bold: true, color: WHITE, align: al })
    cx += widths[j]
  })
  y += headH
  data.forEach((row, i) => {
    const kind = special[i] || 'normal'
    const bg = kind === 'sub' ? SUBBG : kind === 'grand' ? GRANDBG : (i % 2 === 1 ? LIGHT : WHITE)
    rect(ctx, x, y, totalW, rowH, bg)
    if (kind === 'sub') hline(ctx, x, x + totalW, y, NAVY, 1.2)
    if (kind === 'grand') hline(ctx, x, x + totalW, y, TEAL, 1.6)
    const bold = kind === 'sub' || kind === 'grand'
    let cxx = x
    row.forEach((cell, j) => {
      const al = aligns[j]
      const color = colors[`${i},${j}`] || (cell.startsWith('(') ? GREY : BLACK)
      txt(ctx, cell, al === 'right' ? cxx + widths[j] - 8 : cxx + 8, y + 14,
          { size, bold, color, align: al })
      cxx += widths[j]
    })
    y += rowH
  })
  return y
}

const LABA_RUGI = [
  ['Pendapatan', '3.610', '4.280', '+18,6%', 'normal'],
  ['Beban pokok pendapatan', '(2.340)', '(2.695)', '+15,2%', 'normal'],
  ['Laba kotor', '1.270', '1.585', '+24,8%', 'sub'],
  ['Beban penjualan & pemasaran', '(420)', '(498)', '+18,6%', 'normal'],
  ['Beban umum & administrasi', '(310)', '(355)', '+14,5%', 'normal'],
  ['Penyusutan & amortisasi', '(180)', '(210)', '+16,7%', 'normal'],
  ['Laba usaha (EBIT)', '360', '522', '+45,0%', 'sub'],
  ['Pendapatan keuangan', '45', '62', '+37,8%', 'normal'],
  ['Beban keuangan', '(95)', '(88)', '-7,4%', 'normal'],
  ['Laba sebelum pajak', '310', '496', '+60,0%', 'sub'],
  ['Beban pajak penghasilan', '(78)', '(121)', '+55,1%', 'normal'],
  ['Laba tahun berjalan', '232', '375', '+61,6%', 'grand'],
  ['Laba per saham dasar (Rp penuh)', '27,3', '44,1', '+61,6%', 'normal'],
]
const SEGMENTS = [
  ['Cloud & Data', 1820, '42,5%', TEAL], ['Perangkat Lunak', 1310, '30,6%', NAVY],
  ['Jasa Profesional', 720, '16,8%', MIDBLUE], ['Lainnya', 430, '10,1%', PALEBLUE],
]
const NERACA = [
  ['Kas & setara kas', '890', '1.142', 'normal'], ['Piutang usaha', '640', '728', 'normal'],
  ['Persediaan & aset lancar lain', '310', '356', 'normal'], ['Total aset lancar', '1.840', '2.226', 'sub'],
  ['Aset tidak lancar', '2.000', '2.334', 'normal'], ['Total aset', '3.840', '4.560', 'grand'],
  ['Total liabilitas', '1.920', '2.105', 'normal'], ['Total ekuitas', '1.920', '2.455', 'normal'],
  ['Total liabilitas & ekuitas', '3.840', '4.560', 'sub'],
]

const doc = new PDFDocument({
  title: 'Laporan Keuangan 2026 — PT Arus Nusantara Tbk',
  author: 'PT Arus Nusantara Tbk (ilustrasi)',
  producer: 'blood-pdf (exp/canvas-bediz)',
})

// ---------- PAGE 1 ----------
let ctx = doc.beginPage(W, H)
rect(ctx, M, M, CW, 118, NAVY)
rect(ctx, M, M + 118, CW, 4, TEAL)
ctx.annotateLinkUrl(M + 16, M + 2, M + 250, M + 22, 'https://blood-lang.org/')
txt(ctx, 'PT ARUS NUSANTARA TBK', M + 16, M + 20, { size: 8, bold: true, color: BANDACCENT })
txt(ctx, 'Laporan Keuangan Tahunan 2026', M + 16, M + 50, { size: 21, bold: true, color: WHITE })
txt(ctx, 'Ringkasan kinerja untuk tahun buku yang berakhir 31 Desember 2026', M + 16, M + 68, { size: 10.5, color: BANDSUB })
hline(ctx, M + 16, W - M - 16, M + 80, BANDLINE, 0.75)
;[['Periode laporan', 'Tahun buku 2026'], ['Basis penyajian', 'PSAK / IFRS'],
  ['Mata uang', 'Rupiah (Rp)'], ['Satuan angka', 'Rp miliar']].forEach(([lab, val], i) => {
  const cx = M + 16 + i * (CW - 32) / 4
  txt(ctx, lab, cx, M + 95, { size: 8, color: BANDMUTED })
  txt(ctx, val, cx, M + 111, { size: 9, bold: true, color: WHITE })
})

const ky = M + 118 + 4 + 14
;[['PENDAPATAN', '4.280', '+18,6% yoy', TEAL], ['EBITDA', '732', '+35,6% yoy', TEAL],
  ['LABA BERSIH', '375', '+61,6% yoy', TEAL], ['MARGIN EBITDA', '17,1%', 'dari pendapatan', GREY]
].forEach(([lab, val, note, ncol], i) => {
  const cx = M + i * ((CW - 3 * 8) / 4 + 8), cw = (CW - 3 * 8) / 4
  rect(ctx, cx, ky, cw, 60, LIGHT); rect(ctx, cx, ky, cw, 4, TEAL)
  txt(ctx, lab, cx + 10, ky + 22, { size: 7.5, bold: true, color: GREY })
  txt(ctx, val, cx + 10, ky + 42, { size: 17, bold: true, color: NAVY })
  txt(ctx, note, cx + 10, ky + 56, { size: 9, bold: true, color: ncol })
})

let y = heading(ctx, ky + 60 + 28, '01', 'Sorotan Manajemen') + 20
y = bullet(ctx, y, [['Pendapatan tumbuh double-digit', true], [' sebesar 18,6% yoy, didorong segmen Cloud & Data yang naik 24% seiring ekspansi pelanggan enterprise.', false]])
y = bullet(ctx, y, [['Margin kotor membaik ke 37,0%', true], [' (2025: 35,2%) berkat efisiensi infrastruktur cloud dan otomatisasi operasional.', false]])
y = bullet(ctx, y, [['Laba bersih melonjak 61,6%', true], [' menjadi Rp375 miliar, ditopang kenaikan laba usaha 45,0% dan penurunan beban keuangan.', false]])
y = bullet(ctx, y, [['Posisi kas tetap kuat', true], [' di Rp1.142 miliar setelah belanja modal Rp398 miliar untuk pembangunan pusat data tahap kedua.', false]])

const chartY = y + 8, chartH = 192
ctx.fillStyle = WHITE; ctx.strokeStyle = LINEGREY; ctx.lineWidth = 0.75
ctx.strokeRect(M, chartY, CW, chartH); rect(ctx, M, chartY, CW, chartH, WHITE)
ctx.strokeRect(M, chartY, CW, chartH)
txt(ctx, 'Pendapatan per Kuartal — 2026', M + 14, chartY + 24, { size: 10, bold: true, color: NAVY })
txt(ctx, 'Rp miliar · total tahun buku 2026: Rp4.280 miliar', M + 14, chartY + 38, { size: 8.5, color: MUTED })
const axisY = chartY + 150
;[['Q1', 980], ['Q2', 1045], ['Q3', 1102], ['Q4', 1153]].forEach(([lab, val], i) => {
  const cx = M + 75 + i * ((CW - 150) / 3), bh = val / 1153 * 88
  rect(ctx, cx - 28, axisY - bh, 56, bh, lab === 'Q4' ? NAVY : TEAL)
  const vtxt = String(val).replace(/\B(?=(\d{3})+(?!\d))/g, '.')
  txt(ctx, vtxt, cx, axisY - bh - 6, { size: 9.5, bold: true, color: NAVY, align: 'center' })
  txt(ctx, lab, cx, axisY + 16, { size: 9, bold: true, color: GREY, align: 'center' })
})
hline(ctx, M + 24, W - M - 24, axisY, NAVY, 1.4)

const cy = chartY + chartH + 12
rect(ctx, M, cy, CW, 60, CALLOUTBG); rect(ctx, M, cy, 4, 60, TEAL)
wrapRich(ctx, M + 14, cy + 20, CW - 28,
  [['Intisari: ', true], ['Perseroan menutup 2026 dengan pertumbuhan pendapatan, profitabilitas, dan arus kas operasi yang melampaui tahun sebelumnya, sambil tetap menjaga struktur permodalan yang konservatif (rasio utang terhadap ekuitas 0,86x).', false]],
  { size: 10, leading: 14.5 })
footer(ctx, 1)
doc.endPage()

// ---------- PAGE 2 ----------
ctx = doc.beginPage(W, H)
y = heading(ctx, M + 16, '02', 'Laporan Laba Rugi')
txt(ctx, 'Untuk tahun yang berakhir 31 Desember · dalam Rp miliar, kecuali laba per saham', M, y + 20, { size: 9, color: GREY })
y += 30
{
  const special = {}, colors = {}
  LABA_RUGI.forEach((r, i) => {
    if (r[4] !== 'normal') special[i] = r[4]
    if (r[3].startsWith('+')) colors[`${i},3`] = UP
    else if (r[3].startsWith('-')) colors[`${i},3`] = DOWN
  })
  y = drawTable(ctx, M, y, [CW * 0.44, CW * 0.18, CW * 0.18, CW * 0.20],
    ['Keterangan', '2025', '2026', 'Perubahan'],
    LABA_RUGI.map(r => r.slice(0, 4)), ['left', 'right', 'right', 'right'], special, colors)
}
txt(ctx, 'EBITDA 2026 sebesar Rp732 miliar (EBIT Rp522 miliar + penyusutan & amortisasi Rp210 miliar), setara margin 17,1%.',
    M, y + 18, { size: 9, color: GREY })
y = heading(ctx, y + 42, '03', 'Pendapatan per Segmen') + 16
for (const [name, val, pct, col] of SEGMENTS) {
  txt(ctx, name, M, y + 4, { size: 10, bold: true })
  rect(ctx, M + 170, y - 8, 230, 17, SUBBG)
  rect(ctx, M + 170, y - 8, 230 * val / 1820, 17, col)
  txt(ctx, `${String(val).replace(/\B(?=(\d{3})+(?!\d))/g, '.')} · ${pct}`, M + 170 + 240, y + 4, { size: 10, bold: true, color: NAVY })
  y += 28
}
wrapRich(ctx, M, y + 14, CW,
  [['Segmen Cloud & Data menjadi kontributor terbesar dengan pertumbuhan 24% yoy dan menyumbang hampir separuh pendapatan Perseroan.', false]],
  { size: 9, leading: 12, color: GREY })
footer(ctx, 2)
doc.endPage()

// ---------- PAGE 3 ----------
ctx = doc.beginPage(W, H)
y = heading(ctx, M + 16, '04', 'Neraca Ringkas')
txt(ctx, 'Per 31 Desember · dalam Rp miliar', M, y + 20, { size: 9, color: GREY })
y += 30
{
  const special = {}
  NERACA.forEach((r, i) => { if (r[3] !== 'normal') special[i] = r[3] })
  y = drawTable(ctx, M, y, [CW * 0.52, CW * 0.24, CW * 0.24],
    ['Keterangan', '2025', '2026'], NERACA.map(r => r.slice(0, 3)),
    ['left', 'right', 'right'], special)
}
const half = (CW - 18) / 2, y2 = y + 26
txt(ctx, '05', M, y2, { size: 13, bold: true, color: TEAL })
txt(ctx, 'Rasio Kunci', M + measure(ctx, '05 · ', 13, true), y2, { size: 13, bold: true, color: NAVY })
hline(ctx, M, M + half, y2 + 8, TEAL, 1.2)
txt(ctx, '06', M + half + 18, y2, { size: 13, bold: true, color: TEAL })
txt(ctx, 'Arus Kas 2026', M + half + 18 + measure(ctx, '06 · ', 13, true), y2, { size: 13, bold: true, color: NAVY })
hline(ctx, M + half + 18, W - M, y2 + 8, TEAL, 1.2)
drawTable(ctx, M, y2 + 22, [half * 0.48, half * 0.26, half * 0.26],
  ['Rasio', '2025', '2026'],
  [['Utang / Ekuitas', '1,00x', '0,86x'], ['ROE', '12,1%', '15,3%'], ['ROA', '6,0%', '8,2%'], ['Margin laba bersih', '6,4%', '8,8%']],
  ['left', 'right', 'right'])
const cashRows = [['Operasi', '812', 'normal'], ['Investasi', '(398)', 'normal'], ['Pendanaan', '(162)', 'normal'],
  ['Kenaikan kas bersih', '252', 'sub'], ['Kas awal tahun', '890', 'normal'], ['Kas akhir tahun', '1.142', 'grand']]
{
  const special = {}
  cashRows.forEach((r, i) => { if (r[2] !== 'normal') special[i] = r[2] })
  var fy = drawTable(ctx, M + half + 18, y2 + 22, [half * 0.66, half * 0.34],
    ['Aktivitas', 'Rp miliar'], cashRows.map(r => r.slice(0, 2)), ['left', 'right'], special)
}
fy = Math.max(y2 + 22 + 24 + 4 * 20, fy) + 24
hline(ctx, M, W - M, fy - 10, LINEGREY, 0.75)
wrapRich(ctx, M, fy + 8, CW,
  [['Catatan: Angka dalam Rp miliar dibulatkan ke satuan terdekat; persentase dihitung dari angka yang tidak dibulatkan. Berbasis PSAK (Standar Akuntansi Keuangan Indonesia) yang konvergen dengan IFRS. ', false],
   ['Dokumen ini bersifat ilustrasi — seluruh data merupakan contoh fiktif', true],
   [' dan bukan merupakan laporan keuangan sungguhan dari emiten mana pun.', false]],
  { size: 8.5, leading: 12, color: MUTED })
footer(ctx, 3)
doc.endPage()

mkdirSync(new URL('./output', import.meta.url), { recursive: true })
const pdf = doc.close()
writeFileSync(new URL('./output/laporan-keuangan-bediz.pdf', import.meta.url), pdf)
console.log(`written output/laporan-keuangan-bediz.pdf (${pdf.length} bytes)`)
