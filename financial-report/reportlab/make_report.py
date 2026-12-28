#!/usr/bin/env python3
"""Laporan Keuangan 2026 — PT Arus Nusantara Tbk (data fiktif) via ReportLab Platypus."""
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.graphics.shapes import Drawing, Line, Rect, String
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen import canvas as canvas_module
from reportlab.platypus import (
    HRFlowable, ListFlowable, ListItem, PageBreak, Paragraph, SimpleDocTemplate,
    Spacer, Table, TableStyle,
)

OUT = Path(__file__).resolve().parent.parent / "output" / "laporan-keuangan-reportlab.pdf"
OUT.parent.mkdir(parents=True, exist_ok=True)

NAVY = colors.HexColor("#0F2A44")
TEAL = colors.HexColor("#139487")
LIGHT = colors.HexColor("#F2F6FA")
SUBBG = colors.HexColor("#E8F0F6")
GRANDBG = colors.HexColor("#D9E8E2")
GREY = colors.HexColor("#54687D")
MUTED = colors.HexColor("#6B7A8D")
LINEGREY = colors.HexColor("#DBE4EE")
UPGREEN = colors.HexColor("#0D7A6E")
DOWNORANGE = colors.HexColor("#B3541E")
BANDMUTED = colors.HexColor("#A9BCCD")
BANDACCENT = colors.HexColor("#8FD8CF")
MIDBLUE = colors.HexColor("#5B8DB8")
PALEBLUE = colors.HexColor("#9DB8CC")
WHITE = colors.white
BLACKISH = colors.HexColor("#1C2B3A")

PAGE_W, PAGE_H = A4
MARGIN = 16 * mm
AVAIL = PAGE_W - 2 * MARGIN  # ~505pt


# ---------- footer dengan nomor halaman total (two-pass NumberedCanvas) ----------
class NumberedCanvas(canvas_module.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        total = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.setFont("Helvetica", 8)
            self.setFillColor(MUTED)
            self.drawCentredString(
                PAGE_W / 2, 12 * mm,
                f"PT Arus Nusantara Tbk · Laporan Keuangan 2026 · Halaman {self._pageNumber} dari {total}",
            )
            super().showPage()
        super().save()


styles = {
    "body": ParagraphStyle("body", fontName="Helvetica", fontSize=10.5, leading=15, textColor=BLACKISH),
    "small": ParagraphStyle("small", fontName="Helvetica", fontSize=9, leading=12.5, textColor=GREY),
    "footnote": ParagraphStyle("footnote", fontName="Helvetica", fontSize=8.5, leading=12, textColor=MUTED),
    "h2": ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=13, leading=16, textColor=NAVY,
                         spaceBefore=14, spaceAfter=2),
    "bullet": ParagraphStyle("bullet", fontName="Helvetica", fontSize=10.5, leading=15, textColor=BLACKISH),
    "cell": ParagraphStyle("cell", fontName="Helvetica", fontSize=10, leading=13, textColor=BLACKISH),
    "cellbold": ParagraphStyle("cellbold", fontName="Helvetica-Bold", fontSize=10, leading=13, textColor=BLACKISH),
}


def h2(num, title):
    return [
        Paragraph(f'<font color="#139487">{num}</font> · {title}', styles["h2"]),
        HRFlowable(width="100%", thickness=1.2, color=TEAL, spaceBefore=0, spaceAfter=8),
    ]


def styled_table(data, col_widths, align_map=None, special_rows=None, header=True):
    """Tabel bergaya laporan: header navy, zebra, baris subtotal/grand dari special_rows={rowidx:'sub'|'grand'}."""
    special_rows = special_rows or {}
    cmds = [
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 5.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5.5),
    ]
    if header:
        cmds += [
            ("BACKGROUND", (0, 0), (-1, 0), NAVY),
            ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ]
    start = 1 if header else 0
    for r in range(start, len(data)):
        if r in special_rows:
            bg = SUBBG if special_rows[r] == "sub" else GRANDBG
            cmds.append(("BACKGROUND", (0, r), (-1, r), bg))
            cmds.append(("FONTNAME", (0, r), (-1, r), "Helvetica-Bold"))
        elif (r - start) % 2 == 1:
            cmds.append(("BACKGROUND", (0, r), (-1, r), LIGHT))
    if align_map:
        for col, al in align_map.items():
            cmds.append(("ALIGN", (col, start), (col, -1), al))
    t = Table(data, colWidths=col_widths, repeatRows=1 if header else 0)
    t.setStyle(TableStyle(cmds))
    return t


def build():
    doc = SimpleDocTemplate(
        str(OUT), pagesize=A4,
        leftMargin=MARGIN, rightMargin=MARGIN, topMargin=MARGIN, bottomMargin=18 * mm,
        title="Laporan Keuangan 2026 — PT Arus Nusantara Tbk",
        author="PT Arus Nusantara Tbk (ilustrasi)",
    )
    story = []

    # ---------- header band ----------
    band_text = (
        '<font size="8" color="#8FD8CF"><b>PT ARUS NUSANTARA TBK</b></font><br/>'
        '<font size="20" color="white"><b>Laporan Keuangan Tahunan 2026</b></font><br/>'
        '<font size="10" color="#C6D4E4">Ringkasan kinerja untuk tahun buku yang berakhir 31 Desember 2026</font>'
    )
    band = Table([[Paragraph(band_text, ParagraphStyle("band", fontName="Helvetica", leading=17))]],
                 colWidths=[AVAIL])
    band.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), NAVY),
        ("LEFTPADDING", (0, 0), (-1, -1), 18), ("RIGHTPADDING", (0, 0), (-1, -1), 18),
        ("TOPPADDING", (0, 0), (-1, -1), 14), ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
    ]))
    story.append(band)

    meta_data = [
        [Paragraph('<font size="8" color="#A9BCCD">Periode laporan</font>', styles["cell"]),
         Paragraph('<font size="8" color="#A9BCCD">Basis penyajian</font>', styles["cell"]),
         Paragraph('<font size="8" color="#A9BCCD">Mata uang</font>', styles["cell"]),
         Paragraph('<font size="8" color="#A9BCCD">Satuan angka</font>', styles["cell"])],
        [Paragraph('<font size="9" color="white"><b>Tahun buku 2026</b></font>', styles["cell"]),
         Paragraph('<font size="9" color="white"><b>PSAK / IFRS</b></font>', styles["cell"]),
         Paragraph('<font size="9" color="white"><b>Rupiah (Rp)</b></font>', styles["cell"]),
         Paragraph('<font size="9" color="white"><b>Rp miliar</b></font>', styles["cell"])],
    ]
    meta = Table(meta_data, colWidths=[AVAIL / 4] * 4)
    meta.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), NAVY),
        ("LINEABOVE", (0, 0), (-1, 0), 0.75, colors.HexColor("#2B4A68")),
        ("LEFTPADDING", (0, 0), (-1, -1), 18), ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, 0), 8), ("BOTTOMPADDING", (0, 1), (-1, 1), 12),
        ("TOPPADDING", (0, 1), (-1, 1), 2), ("BOTTOMPADDING", (0, 0), (-1, 0), 2),
    ]))
    story.append(meta)
    strip = Table([[""]], colWidths=[AVAIL], rowHeights=[4])
    strip.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), TEAL),
                               ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0)]))
    story.append(strip)
    story.append(Spacer(1, 12))

    # ---------- KPI cards ----------
    def kpi(label, value, note, notecolor="#139487"):
        txt = (
            f'<font size="7.5" color="#5B6F84"><b>{label}</b></font><br/>'
            f'<font size="17" color="#0F2A44"><b>{value}</b></font><br/>'
            f'<font size="9" color="{notecolor}"><b>{note}</b></font>'
        )
        return Paragraph(txt, ParagraphStyle("kpi", fontName="Helvetica", leading=15))

    card_w = (AVAIL - 3 * 8) / 4
    kpi_data = [[kpi("PENDAPATAN", "4.280", "+18,6% yoy"), "",
                 kpi("EBITDA", "732", "+35,6% yoy"), "",
                 kpi("LABA BERSIH", "375", "+61,6% yoy"), "",
                 kpi("MARGIN EBITDA", "17,1%", "dari pendapatan", "#54687D")]]
    kpi_table = Table(kpi_data, colWidths=[card_w, 8, card_w, 8, card_w, 8, card_w])
    kpi_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, 0), LIGHT), ("BACKGROUND", (2, 0), (2, 0), LIGHT),
        ("BACKGROUND", (4, 0), (4, 0), LIGHT), ("BACKGROUND", (6, 0), (6, 0), LIGHT),
        ("LINEABOVE", (0, 0), (0, 0), 3, TEAL), ("LINEABOVE", (2, 0), (2, 0), 3, TEAL),
        ("LINEABOVE", (4, 0), (4, 0), 3, TEAL), ("LINEABOVE", (6, 0), (6, 0), 3, TEAL),
        ("LEFTPADDING", (0, 0), (-1, -1), 10), ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 10), ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    story.append(kpi_table)

    # ---------- sorotan ----------
    story += h2("01", "Sorotan Manajemen")
    bullets = [
        "<b>Pendapatan tumbuh double-digit</b> sebesar 18,6% yoy, didorong segmen Cloud &amp; Data yang naik 24% seiring ekspansi pelanggan enterprise.",
        "<b>Margin kotor membaik ke 37,0%</b> (2025: 35,2%) berkat efisiensi infrastruktur cloud dan otomatisasi operasional.",
        "<b>Laba bersih melonjak 61,6%</b> menjadi Rp375 miliar, ditopang kenaikan laba usaha 45,0% dan penurunan beban keuangan.",
        "<b>Posisi kas tetap kuat</b> di Rp1.142 miliar setelah belanja modal Rp398 miliar untuk pembangunan pusat data tahap kedua.",
    ]
    story.append(ListFlowable(
        [ListItem(Paragraph(b, styles["bullet"]), leftIndent=14, bulletColor=TEAL) for b in bullets],
        bulletType="bullet", start="•", leftIndent=14,
    ))
    story.append(Spacer(1, 6))

    # ---------- quarterly chart ----------
    quarters = [("Q1", 980), ("Q2", 1045), ("Q3", 1102), ("Q4", 1153)]
    chart_h = 205
    d = Drawing(AVAIL - 24, chart_h - 16)
    baseline_y = 34
    max_h = 118
    centers = [90 + i * ((AVAIL - 24 - 180) / 3) for i in range(4)]
    bar_w = 62
    for i, (lbl, val) in enumerate(quarters):
        cx = centers[i]
        h = val / 1153 * max_h
        fill = NAVY if i == 3 else TEAL
        d.add(Rect(cx - bar_w / 2, baseline_y, bar_w, h, fillColor=fill, strokeColor=None))
        d.add(String(cx, baseline_y + h + 7, f"{val:,}".replace(",", "."), fontName="Helvetica-Bold",
                     fontSize=9.5, fillColor=NAVY, textAnchor="middle"))
        d.add(String(cx, baseline_y - 14, lbl, fontName="Helvetica-Bold", fontSize=9,
                     fillColor=GREY, textAnchor="middle"))
    d.add(Line(24, baseline_y, AVAIL - 24, baseline_y, strokeColor=NAVY, strokeWidth=1.4))

    chart_title = Paragraph('<font size="10" color="#0F2A44"><b>Pendapatan per Kuartal — 2026</b></font>',
                            styles["cell"])
    chart_sub = Paragraph('<font size="8.5" color="#6B7A8D">Rp miliar · total tahun buku 2026: Rp4.280 miliar</font>',
                          styles["cell"])
    chart_box = Table([[chart_title], [chart_sub], [d]], colWidths=[AVAIL])
    chart_box.setStyle(TableStyle([
        ("BOX", (0, 0), (-1, -1), 0.75, LINEGREY),
        ("LEFTPADDING", (0, 0), (-1, -1), 12), ("RIGHTPADDING", (0, 0), (-1, -1), 12),
        ("TOPPADDING", (0, 0), (0, 0), 12), ("BOTTOMPADDING", (-1, -1), (-1, -1), 10),
        ("TOPPADDING", (0, 1), (0, 1), 2), ("BOTTOMPADDING", (0, 1), (0, 1), 10),
    ]))
    story.append(chart_box)
    story.append(Spacer(1, 10))

    callout = Table([[Paragraph(
        "<b>Intisari:</b> Perseroan menutup 2026 dengan pertumbuhan pendapatan, profitabilitas, dan arus kas operasi "
        "yang melampaui tahun sebelumnya, sambil tetap menjaga struktur permodalan yang konservatif "
        "(rasio utang terhadap ekuitas 0,86x).", styles["body"])]], colWidths=[AVAIL])
    callout.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#EEF6F4")),
        ("LINEBEFORE", (0, 0), (0, 0), 4, TEAL),
        ("LEFTPADDING", (0, 0), (-1, -1), 14), ("RIGHTPADDING", (0, 0), (-1, -1), 14),
        ("TOPPADDING", (0, 0), (-1, -1), 11), ("BOTTOMPADDING", (0, 0), (-1, -1), 11),
    ]))
    story.append(callout)

    # ---------- page 2: laba rugi ----------
    story.append(PageBreak())
    story += h2("02", "Laporan Laba Rugi")
    story.append(Paragraph("Untuk tahun yang berakhir 31 Desember · dalam Rp miliar, kecuali laba per saham", styles["small"]))
    story.append(Spacer(1, 6))

    def P(txt, bold=False, color=None):
        st = styles["cellbold"] if bold else styles["cell"]
        return Paragraph(f'<font color="{color}">{txt}</font>' if color else txt, st)

    rows = [
        ("Pendapatan", "3.610", "4.280", ("+18,6%", UPGREEN), "normal"),
        ("Beban pokok pendapatan", "(2.340)", "(2.695)", ("+15,2%", BLACKISH), "normal"),
        ("Laba kotor", "1.270", "1.585", ("+24,8%", UPGREEN), "sub"),
        ("Beban penjualan & pemasaran", "(420)", "(498)", ("+18,6%", BLACKISH), "normal"),
        ("Beban umum & administrasi", "(310)", "(355)", ("+14,5%", BLACKISH), "normal"),
        ("Penyusutan & amortisasi", "(180)", "(210)", ("+16,7%", BLACKISH), "normal"),
        ("Laba usaha (EBIT)", "360", "522", ("+45,0%", UPGREEN), "sub"),
        ("Pendapatan keuangan", "45", "62", ("+37,8%", UPGREEN), "normal"),
        ("Beban keuangan", "(95)", "(88)", ("-7,4%", DOWNORANGE), "normal"),
        ("Laba sebelum pajak", "310", "496", ("+60,0%", UPGREEN), "sub"),
        ("Beban pajak penghasilan", "(78)", "(121)", ("+55,1%", BLACKISH), "normal"),
        ("Laba tahun berjalan", "232", "375", ("+61,6%", BLACKISH), "grand"),
        ("Laba per saham dasar (Rp penuh)", "27,3", "44,1", ("+61,6%", UPGREEN), "normal"),
    ]
    data = [["Keterangan", "2025", "2026", "Perubahan"]]
    special = {}
    for idx, (label, v25, v26, (chg, chgcolor), kind) in enumerate(rows, start=1):
        bold = kind in ("sub", "grand")
        data.append([
            P(label, bold),
            P(f'<font color="#54687D">{v25}</font>' if v25.startswith("(") else v25, bold),
            P(f'<font color="#54687D">{v26}</font>' if v26.startswith("(") else v26, bold),
            P(chg, bold, f"#{chgcolor.hexval()[2:]}"),
        ])
        if kind == "sub":
            special[idx] = "sub"
        elif kind == "grand":
            special[idx] = "grand"
    lr = styled_table(data, [AVAIL * 0.44, AVAIL * 0.18, AVAIL * 0.18, AVAIL * 0.20],
                      align_map={0: "LEFT", 1: "RIGHT", 2: "RIGHT", 3: "RIGHT"}, special_rows=special)
    story.append(lr)
    story.append(Spacer(1, 4))
    story.append(Paragraph(
        "EBITDA 2026 sebesar Rp732 miliar (EBIT Rp522 miliar + penyusutan &amp; amortisasi Rp210 miliar), setara margin 17,1%.",
        styles["small"]))

    # ---------- segmen ----------
    story += h2("03", "Pendapatan per Segmen")
    segments = [
        ("Cloud & Data", 1820, "42,5%", TEAL),
        ("Perangkat Lunak", 1310, "30,6%", NAVY),
        ("Jasa Profesional", 720, "16,8%", MIDBLUE),
        ("Lainnya", 430, "10,1%", PALEBLUE),
    ]
    sd = Drawing(AVAIL, 128)
    track_x0, track_x1 = 150, 385
    row_top = 112
    for i, (name, val, pct, col) in enumerate(segments):
        y = row_top - i * 30
        sd.add(String(track_x0 - 10, y + 5, name, fontName="Helvetica-Bold", fontSize=10,
                      fillColor=BLACKISH, textAnchor="end"))
        sd.add(Rect(track_x0, y - 6, track_x1 - track_x0, 17, fillColor=SUBBG, strokeColor=None))
        sd.add(Rect(track_x0, y - 6, (track_x1 - track_x0) * val / 1820, 17, fillColor=col, strokeColor=None))
        val_txt = f"{val:,}".replace(",", ".") + f" · {pct}"
        sd.add(String(track_x1 + 10, y + 5, val_txt, fontName="Helvetica-Bold", fontSize=10,
                      fillColor=NAVY, textAnchor="start"))
    story.append(sd)
    story.append(Paragraph(
        "Segmen Cloud &amp; Data menjadi kontributor terbesar dengan pertumbuhan 24% yoy dan menyumbang hampir separuh pendapatan Perseroan.",
        styles["small"]))

    # ---------- page 3: neraca ----------
    story.append(PageBreak())
    story += h2("04", "Neraca Ringkas")
    story.append(Paragraph("Per 31 Desember · dalam Rp miliar", styles["small"]))
    story.append(Spacer(1, 6))
    neraca_rows = [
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
    ndata = [["Keterangan", "2025", "2026"]]
    nspecial = {}
    for idx, (label, v25, v26, kind) in enumerate(neraca_rows, start=1):
        bold = kind in ("sub", "grand")
        ndata.append([P(label, bold), P(v25, bold), P(v26, bold)])
        if kind in ("sub", "grand"):
            nspecial[idx] = kind
    story.append(styled_table(ndata, [AVAIL * 0.52, AVAIL * 0.24, AVAIL * 0.24],
                              align_map={0: "LEFT", 1: "RIGHT", 2: "RIGHT"}, special_rows=nspecial))

    # ---------- rasio + arus kas berdampingan ----------
    half = (AVAIL - 18) / 2
    ratio_data = [["Rasio", "2025", "2026"]] + [
        [P(a), P(b), P(c)] for a, b, c in [
            ("Utang / Ekuitas", "1,00x", "0,86x"),
            ("ROE", "12,1%", "15,3%"),
            ("ROA", "6,0%", "8,2%"),
            ("Margin laba bersih", "6,4%", "8,8%"),
        ]]
    cash_rows = [
        ("Operasi", "812", "normal"),
        ("Investasi", "(398)", "normal"),
        ("Pendanaan", "(162)", "normal"),
        ("Kenaikan kas bersih", "252", "sub"),
        ("Kas awal tahun", "890", "normal"),
        ("Kas akhir tahun", "1.142", "grand"),
    ]
    cash_data = [["Aktivitas", "Rp miliar"]]
    cspecial = {}
    for idx, (label, v, kind) in enumerate(cash_rows, start=1):
        bold = kind in ("sub", "grand")
        cash_data.append([P(label, bold), P(f'<font color="#54687D">{v}</font>' if v.startswith("(") else v, bold)])
        if kind in ("sub", "grand"):
            cspecial[idx] = kind

    left_cell = h2("05", "Rasio Kunci") + [
        styled_table(ratio_data, [half * 0.48, half * 0.26, half * 0.26],
                     align_map={0: "LEFT", 1: "RIGHT", 2: "RIGHT"})]
    right_cell = h2("06", "Arus Kas 2026") + [
        styled_table(cash_data, [half * 0.66, half * 0.34],
                     align_map={0: "LEFT", 1: "RIGHT"}, special_rows=cspecial)]
    two = Table([[left_cell, right_cell]], colWidths=[half, half], spaceBefore=2, spaceAfter=6)
    two.setStyle(TableStyle([
        ("LEFTPADDING", (0, 0), (0, 0), 0), ("RIGHTPADDING", (0, 0), (0, 0), 9),
        ("LEFTPADDING", (1, 0), (1, 0), 9), ("RIGHTPADDING", (1, 0), (1, 0), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    story.append(two)

    story.append(HRFlowable(width="100%", thickness=0.75, color=LINEGREY, spaceBefore=6, spaceAfter=8))
    story.append(Paragraph(
        "Catatan: Angka dalam Rp miliar dibulatkan ke satuan terdekat; persentase dihitung dari angka yang tidak dibulatkan. "
        "Berbasis PSAK (Standar Akuntansi Keuangan Indonesia) yang konvergen dengan IFRS. "
        "<b>Dokumen ini bersifat ilustrasi — seluruh data merupakan contoh fiktif</b> dan bukan merupakan laporan keuangan "
        "sungguhan dari emiten mana pun.", styles["footnote"]))

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"written: {OUT}")


if __name__ == "__main__":
    build()
