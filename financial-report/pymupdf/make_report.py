#!/usr/bin/env python3
"""Laporan Keuangan 2026 — PT Arus Nusantara Tbk (data fiktif) digambar langsung
dengan API low-level PyMuPDF (insert_text / draw_rect / insert_textbox)."""
from pathlib import Path

import pymupdf

OUT = Path(__file__).resolve().parent.parent / "output" / "laporan-keuangan-pymupdf.pdf"
OUT.parent.mkdir(parents=True, exist_ok=True)

W, H = pymupdf.paper_size("a4")  # 595.27 x 841.89
M = 45.0                          # margin ~16mm
CW = W - 2 * M


def C(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


NAVY = C("#0F2A44")
TEAL = C("#139487")
LIGHT = C("#F2F6FA")
SUBBG = C("#E8F0F6")
GRANDBG = C("#D9E8E2")
GREY = C("#54687D")
MUTED = C("#6B7A8D")
LINEGREY = C("#DBE4EE")
UPGREEN = C("#0D7A6E")
DOWNORANGE = C("#B3541E")
BANDMUTED = C("#A9BCCD")
BANDACCENT = C("#8FD8CF")
BANDSUB = C("#C6D4E4")
BANDLINE = C("#2B4A68")
MIDBLUE = C("#5B8DB8")
PALEBLUE = C("#9DB8CC")
CALLOUTBG = C("#EEF6F4")
WHITE = (1, 1, 1)
BLACK = C("#1C2B3A")

HELV, HEBO = "helv", "hebo"
TA_LEFT, TA_CENTER, TA_RIGHT = 0, 1, 2


def txt(page, x, y, text, size, font, color):
    """Teks satu baris; (x, y) adalah baseline."""
    page.insert_text((x, y), text, fontsize=size, fontname=font, color=color)


def tb(page, x, y, w, h, text, size, font, color, align=TA_LEFT):
    """Textbox (wrap otomatis); (x, y) adalah pojok kiri atas.
    Tinggi rect diperbesar diam-diam bila perlu — MuPDF menolak teks bila
    rect lebih pendek dari ~1.9x fontsize, dan teksnya hilang begitu saja."""
    rc = page.insert_textbox(pymupdf.Rect(x, y, x + w, y + max(h, size * 1.9)), text,
                              fontsize=size, fontname=font, color=color, align=align)
    if rc < 0:
        print(f"WARNING textbox overflow: {text[:50]!r} rc={rc}")
    return rc


def box(page, x, y, w, h, fill=None, color=None, width=1.0):
    page.draw_rect(pymupdf.Rect(x, y, x + w, y + h),
                   color=color if color is not None else fill, fill=fill, width=width)


def hline(page, x1, x2, y, color, width=1.0):
    page.draw_line(pymupdf.Point(x1, y), pymupdf.Point(x2, y), color=color, width=width)


def text_len(text, font, size):
    return pymupdf.get_text_length(text, fontname=font, fontsize=size)


def wrap_rich(page, x, y, width, segments, size=10.5, leading=15.0, color=BLACK):
    """Paragraf campuran bold/regular dengan word-wrap manual. y = baseline baris pertama.
    Mengembalikan baseline baris terakhir."""
    tokens = []
    for text, bold in segments:
        words = [w for w in text.split(" ") if w]
        for w in words:
            tokens.append((w + " ", bold))
    lines, cur, cur_w = [], [], 0.0
    for tok in tokens:
        tw = text_len(tok[0], HEBO if tok[1] else HELV, size)
        if cur and cur_w + tw > width:
            lines.append(cur)
            cur, cur_w = [], 0.0
        cur.append(tok)
        cur_w += tw
    if cur:
        lines.append(cur)

    for line in lines:
        runs = []
        for tok, bold in line:
            if runs and runs[-1][1] == bold:
                runs[-1] = (runs[-1][0] + tok, bold)
            else:
                runs.append((tok, bold))
        cursor = x
        for rtext, bold in runs:
            font = HEBO if bold else HELV
            page.insert_text((cursor, y), rtext, fontsize=size, fontname=font, color=color)
            cursor += text_len(rtext, font, size)
        y += leading
    return y - leading


def heading(page, y, num, title):
    txt(page, M, y, num, 13, HEBO, TEAL)
    txt(page, M + text_len(num + " · ", HEBO, 13), y, title, 13, HEBO, NAVY)
    hline(page, M, W - M, y + 8, TEAL, 1.2)
    return y + 8


def bullet(page, y, segments):
    txt(page, M, y, "•", 13, HEBO, TEAL)
    last = wrap_rich(page, M + 12, y, CW - 12, segments, size=10.5, leading=15)
    return last + 22  # baseline berikutnya (leading + jarak antar bullet)


def draw_table(page, x, y, widths, header, data, aligns, special=None, cell_colors=None,
               row_h=20, header_h=24, size=9.5):
    special = special or {}
    cell_colors = cell_colors or {}
    total_w = sum(widths)
    box(page, x, y, total_w, header_h, fill=NAVY)
    cx = x
    for j, htext in enumerate(header):
        tb(page, cx + 8, y + 5, widths[j] - 16, 15, htext, size, HEBO, WHITE, align=aligns[j])
        cx += widths[j]
    y += header_h
    for i, row in enumerate(data):
        kind = special.get(i, "normal")
        bg = SUBBG if kind == "sub" else GRANDBG if kind == "grand" else (LIGHT if i % 2 == 1 else WHITE)
        box(page, x, y, total_w, row_h, fill=bg)
        if kind == "sub":
            hline(page, x, x + total_w, y, NAVY, 1.2)
        elif kind == "grand":
            hline(page, x, x + total_w, y, TEAL, 1.6)
        bold = kind in ("sub", "grand")
        cx = x
        for j, cell in enumerate(row):
            color = cell_colors.get((i, j))
            if color is None:
                color = GREY if cell.startswith("(") else BLACK
            tb(page, cx + 8, y + 4, widths[j] - 16, 14, cell, size,
               HEBO if bold else HELV, color, align=aligns[j])
            cx += widths[j]
        y += row_h
    return y


def footer(page, n, total=3):
    tb(page, M, H - 32, CW, 12,
       f"PT Arus Nusantara Tbk · Laporan Keuangan 2026 · Halaman {n} dari {total}",
       8, HELV, MUTED, align=TA_CENTER)


# ================= data (sama dengan versi lain) =================
LABA_RUGI = [
    ("Pendapatan", "3.610", "4.280", "+18,6%", "normal"),
    ("Beban pokok pendapatan", "(2.340)", "(2.695)", "+15,2%", "normal"),
    ("Laba kotor", "1.270", "1.585", "+24,8%", "sub"),
    ("Beban penjualan & pemasaran", "(420)", "(498)", "+18,6%", "normal"),
    ("Beban umum & administrasi", "(310)", "(355)", "+14,5%", "normal"),
    ("Penyusutan & amortisasi", "(180)", "(210)", "+16,7%", "normal"),
    ("Laba usaha (EBIT)", "360", "522", "+45,0%", "sub"),
    ("Pendapatan keuangan", "45", "62", "+37,8%", "normal"),
    ("Beban keuangan", "(95)", "(88)", "-7,4%", "normal"),
    ("Laba sebelum pajak", "310", "496", "+60,0%", "sub"),
    ("Beban pajak penghasilan", "(78)", "(121)", "+55,1%", "normal"),
    ("Laba tahun berjalan", "232", "375", "+61,6%", "grand"),
    ("Laba per saham dasar (Rp penuh)", "27,3", "44,1", "+61,6%", "normal"),
]
SEGMENTS = [
    ("Cloud & Data", 1820, "42,5%", TEAL),
    ("Perangkat Lunak", 1310, "30,6%", NAVY),
    ("Jasa Profesional", 720, "16,8%", MIDBLUE),
    ("Lainnya", 430, "10,1%", PALEBLUE),
]
NERACA = [
    ("Kas & setara kas", "890", "1.142", "normal"),
    ("Piutang usaha", "640", "728", "normal"),
    ("Persediaan & aset lancar lain", "310", "356", "normal"),
    ("Total aset lancar", "1.840", "2.226", "sub"),
    ("Aset tidak lancar", "2.000", "2.334", "normal"),
    ("Total aset", "3.840", "4.560", "grand"),
    ("Total liabilitas", "1.920", "2.105", "normal"),
    ("Total ekuitas", "1.920", "2.455", "normal"),
    ("Total liabilitas & ekuitas", "3.840", "4.560", "sub"),
]


def build():
    doc = pymupdf.open()
    doc.set_metadata({
        "title": "Laporan Keuangan 2026 — PT Arus Nusantara Tbk",
        "author": "PT Arus Nusantara Tbk (ilustrasi)",
        "subject": "Laporan keuangan tahunan 2026 (data fiktif)",
        "keywords": "laporan keuangan, 2026, versi PyMuPDF",
    })

    # ================= PAGE 1 =================
    p = doc.new_page(width=W, height=H)
    # band
    box(p, M, M, CW, 118, fill=NAVY)
    box(p, M, M + 118, CW, 4, fill=TEAL)
    txt(p, M + 16, M + 20, "PT ARUS NUSANTARA TBK", 8, HEBO, BANDACCENT)
    txt(p, M + 16, M + 50, "Laporan Keuangan Tahunan 2026", 21, HEBO, WHITE)
    txt(p, M + 16, M + 68, "Ringkasan kinerja untuk tahun buku yang berakhir 31 Desember 2026", 10.5, HELV, BANDSUB)
    hline(p, M + 16, W - M - 16, M + 80, BANDLINE, 0.75)
    meta = [("Periode laporan", "Tahun buku 2026"), ("Basis penyajian", "PSAK / IFRS"),
            ("Mata uang", "Rupiah (Rp)"), ("Satuan angka", "Rp miliar")]
    for i, (lab, val) in enumerate(meta):
        cx = M + 16 + i * (CW - 32) / 4
        txt(p, cx, M + 95, lab, 8, HELV, BANDMUTED)
        txt(p, cx, M + 111, val, 9, HEBO, WHITE)

    # KPI cards
    ky = M + 118 + 4 + 14
    kpis = [("PENDAPATAN", "4.280", "+18,6% yoy", TEAL), ("EBITDA", "732", "+35,6% yoy", TEAL),
            ("LABA BERSIH", "375", "+61,6% yoy", TEAL), ("MARGIN EBITDA", "17,1%", "dari pendapatan", GREY)]
    card_w = (CW - 3 * 8) / 4
    for i, (lab, val, note, ncol) in enumerate(kpis):
        cx = M + i * (card_w + 8)
        box(p, cx, ky, card_w, 60, fill=LIGHT)
        box(p, cx, ky, card_w, 4, fill=TEAL)
        txt(p, cx + 10, ky + 22, lab, 7.5, HEBO, GREY)
        txt(p, cx + 10, ky + 42, val, 17, HEBO, NAVY)
        txt(p, cx + 10, ky + 56, note, 9, HEBO, ncol)

    # sorotan
    y = heading(p, ky + 60 + 28, "01", "Sorotan Manajemen") + 20
    bullets = [
        [("Pendapatan tumbuh double-digit", True),
         (" sebesar 18,6% yoy, didorong segmen Cloud & Data yang naik 24% seiring ekspansi pelanggan enterprise.", False)],
        [("Margin kotor membaik ke 37,0%", True),
         (" (2025: 35,2%) berkat efisiensi infrastruktur cloud dan otomatisasi operasional.", False)],
        [("Laba bersih melonjak 61,6%", True),
         (" menjadi Rp375 miliar, ditopang kenaikan laba usaha 45,0% dan penurunan beban keuangan.", False)],
        [("Posisi kas tetap kuat", True),
         (" di Rp1.142 miliar setelah belanja modal Rp398 miliar untuk pembangunan pusat data tahap kedua.", False)],
    ]
    for b in bullets:
        y = bullet(p, y, b)

    # chart kuartal
    chart_y = y + 8
    chart_h = 192
    box(p, M, chart_y, CW, chart_h, fill=WHITE, color=LINEGREY, width=0.75)
    txt(p, M + 14, chart_y + 24, "Pendapatan per Kuartal — 2026", 10, HEBO, NAVY)
    txt(p, M + 14, chart_y + 38, "Rp miliar · total tahun buku 2026: Rp4.280 miliar", 8.5, HELV, MUTED)
    quarters = [("Q1", 980), ("Q2", 1045), ("Q3", 1102), ("Q4", 1153)]
    axis_y = chart_y + 150
    centers = [M + 75 + i * ((CW - 150) / 3) for i in range(4)]
    for (lab, val), cx in zip(quarters, centers):
        bh = val / 1153 * 88
        fill = NAVY if lab == "Q4" else TEAL
        box(p, cx - 28, axis_y - bh, 56, bh, fill=fill)
        vtxt = f"{val:,}".replace(",", ".")
        txt(p, cx - text_len(vtxt, HEBO, 9.5) / 2, axis_y - bh - 6, vtxt, 9.5, HEBO, NAVY)
        txt(p, cx - text_len(lab, HEBO, 9) / 2, axis_y + 16, lab, 9, HEBO, GREY)
    hline(p, M + 24, W - M - 24, axis_y, NAVY, 1.4)

    # callout intisari
    cy = chart_y + chart_h + 12
    box(p, M, cy, CW, 60, fill=CALLOUTBG)
    box(p, M, cy, 4, 60, fill=TEAL)
    wrap_rich(p, M + 14, cy + 20, CW - 28,
              [("Intisari: ", True),
               ("Perseroan menutup 2026 dengan pertumbuhan pendapatan, profitabilitas, dan arus kas operasi "
                "yang melampaui tahun sebelumnya, sambil tetap menjaga struktur permodalan yang konservatif "
                "(rasio utang terhadap ekuitas 0,86x).", False)],
              size=10, leading=14.5)
    footer(p, 1)

    # ================= PAGE 2 =================
    p = doc.new_page(width=W, height=H)
    y = heading(p, M + 16, "02", "Laporan Laba Rugi")
    tb(p, M, y + 8, CW, 13, "Untuk tahun yang berakhir 31 Desember · dalam Rp miliar, kecuali laba per saham",
       9, HELV, GREY)
    y += 30
    data = [[r[0], r[1], r[2], r[3]] for r in LABA_RUGI]
    special = {i: r[4] for i, r in enumerate(LABA_RUGI) if r[4] != "normal"}
    colors = {}
    for i, r in enumerate(LABA_RUGI):
        if r[3].startswith("+"):
            colors[(i, 3)] = UPGREEN
        elif r[3].startswith("-"):
            colors[(i, 3)] = DOWNORANGE
    y = draw_table(p, M, y, [CW * 0.44, CW * 0.18, CW * 0.18, CW * 0.20],
                   ["Keterangan", "2025", "2026", "Perubahan"], data,
                   aligns=[TA_LEFT, TA_RIGHT, TA_RIGHT, TA_RIGHT],
                   special=special, cell_colors=colors)
    tb(p, M, y + 6, CW, 28,
       "EBITDA 2026 sebesar Rp732 miliar (EBIT Rp522 miliar + penyusutan & amortisasi Rp210 miliar), setara margin 17,1%.",
       9, HELV, GREY)

    y = heading(p, y + 42, "03", "Pendapatan per Segmen") + 16
    track_x, track_w = M + 170, 230
    for name, val, pct, col in SEGMENTS:
        txt(p, M, y + 4, name, 10, HEBO, BLACK)
        box(p, track_x, y - 8, track_w, 17, fill=SUBBG)
        box(p, track_x, y - 8, track_w * val / 1820, 17, fill=col)
        txt(p, track_x + track_w + 10, y + 4, f"{val:,}".replace(",", ".") + f" · {pct}", 10, HEBO, NAVY)
        y += 28
    tb(p, M, y + 2, CW, 28,
       "Segmen Cloud & Data menjadi kontributor terbesar dengan pertumbuhan 24% yoy dan menyumbang hampir separuh pendapatan Perseroan.",
       9, HELV, GREY)
    footer(p, 2)

    # ================= PAGE 3 =================
    p = doc.new_page(width=W, height=H)
    y = heading(p, M + 16, "04", "Neraca Ringkas")
    tb(p, M, y + 8, CW, 13, "Per 31 Desember · dalam Rp miliar", 9, HELV, GREY)
    y += 30
    ndata = [[r[0], r[1], r[2]] for r in NERACA]
    nspecial = {i: r[3] for i, r in enumerate(NERACA) if r[3] != "normal"}
    y = draw_table(p, M, y, [CW * 0.52, CW * 0.24, CW * 0.24],
                   ["Keterangan", "2025", "2026"], ndata,
                   aligns=[TA_LEFT, TA_RIGHT, TA_RIGHT], special=nspecial)

    half = (CW - 18) / 2
    y2 = y + 26
    heading(p, y2, "05", "Rasio Kunci")
    heading(p, y2, "06", "Arus Kas 2026") if False else None
    # heading kanan digambar manual agar sejajar di kolom kedua
    txt(p, M + half + 18, y2, "06", 13, HEBO, TEAL)
    txt(p, M + half + 18 + text_len("06 · ", HEBO, 13), y2, "Arus Kas 2026", 13, HEBO, NAVY)
    hline(p, M, M + half, y2 + 8, TEAL, 1.2)
    hline(p, M + half + 18, W - M, y2 + 8, TEAL, 1.2)

    ratio_data = [["Utang / Ekuitas", "1,00x", "0,86x"], ["ROE", "12,1%", "15,3%"],
                  ["ROA", "6,0%", "8,2%"], ["Margin laba bersih", "6,4%", "8,8%"]]
    draw_table(p, M, y2 + 22, [half * 0.48, half * 0.26, half * 0.26],
               ["Rasio", "2025", "2026"], ratio_data,
               aligns=[TA_LEFT, TA_RIGHT, TA_RIGHT])

    cash_rows = [("Operasi", "812", "normal"), ("Investasi", "(398)", "normal"),
                 ("Pendanaan", "(162)", "normal"), ("Kenaikan kas bersih", "252", "sub"),
                 ("Kas awal tahun", "890", "normal"), ("Kas akhir tahun", "1.142", "grand")]
    cash_data = [[r[0], r[1]] for r in cash_rows]
    cspecial = {i: r[2] for i, r in enumerate(cash_rows) if r[2] != "normal"}
    y3 = draw_table(p, M + half + 18, y2 + 22, [half * 0.66, half * 0.34],
                    ["Aktivitas", "Rp miliar"], cash_data,
                    aligns=[TA_LEFT, TA_RIGHT], special=cspecial)

    fy = max(y2 + 22 + 24 + 4 * 20, y3) + 24
    hline(p, M, W - M, fy - 10, LINEGREY, 0.75)
    wrap_rich(p, M, fy + 8, CW,
              [("Catatan: Angka dalam Rp miliar dibulatkan ke satuan terdekat; persentase dihitung dari angka yang tidak dibulatkan. "
                "Berbasis PSAK (Standar Akuntansi Keuangan Indonesia) yang konvergen dengan IFRS. ", False),
               ("Dokumen ini bersifat ilustrasi — seluruh data merupakan contoh fiktif", True),
               (" dan bukan merupakan laporan keuangan sungguhan dari emiten mana pun.", False)],
              size=8.5, leading=12, color=MUTED)
    footer(p, 3)

    assert len(doc) == 3, f"halaman tidak terduga: {len(doc)}"
    doc.save(str(OUT), garbage=4, deflate=True)
    print(f"written: {OUT} ({OUT.stat().st_size // 1024} KB, producer={doc.metadata.get('producer')!r})")


if __name__ == "__main__":
    build()
