#!/usr/bin/env python3
"""Render semua PDF ke PNG + contact sheet berlabel per tool."""
from pathlib import Path

import fitz  # PyMuPDF
from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent.parent
OUTDIR = BASE / "output"
PREVIEW = BASE / "preview"
PREVIEW.mkdir(parents=True, exist_ok=True)

TOOLS = [
    ("Typst", OUTDIR / "laporan-keuangan-typst.pdf"),
    ("WeasyPrint", OUTDIR / "laporan-keuangan-weasyprint.pdf"),
    ("Chromium (Playwright)", OUTDIR / "laporan-keuangan-chromium.pdf"),
    ("LaTeX (Tectonic)", OUTDIR / "laporan-keuangan-latex.pdf"),
    ("ReportLab", OUTDIR / "laporan-keuangan-reportlab.pdf"),
    ("PyMuPDF", OUTDIR / "laporan-keuangan-pymupdf.pdf"),
    ("Bediz (Canvas)", OUTDIR / "laporan-keuangan-bediz.pdf"),
    ("blood-browser (HTML)", OUTDIR / "laporan-keuangan-blood-browser.pdf"),
    ("Blood writer", OUTDIR / "laporan-keuangan-blood.pdf"),
]

DPI = 110
THUMB_W = 430


def render_pages(pdf_path: Path, slug: str):
    doc = fitz.open(pdf_path)
    pages = []
    for i, page in enumerate(doc):
        pix = page.get_pixmap(dpi=DPI)
        img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
        img.save(PREVIEW / f"{slug}-p{i + 1}.png")
        pages.append(img)
    return pages, len(doc)


def main():
    all_rows = []
    info = []
    for name, pdf in TOOLS:
        slug = name.split()[0].lower().replace("(", "").replace(")", "")
        pages, n = render_pages(pdf, slug)
        all_rows.append((name, pages))
        info.append(f"{name}: {n} halaman, {pdf.stat().st_size // 1024} KB")
    print(" | ".join(info))

    cols = max(len(p) for _, p in all_rows)
    rows = len(all_rows)
    # thumb height from first page aspect
    first = all_rows[0][1][0]
    thumb_h = int(first.height * THUMB_W / first.width)
    pad = 16
    label_h = 46
    sheet_w = pad + cols * (THUMB_W + pad)
    sheet_h = pad + rows * (label_h + thumb_h + pad)

    sheet = Image.new("RGB", (sheet_w, sheet_h), (221, 221, 221))
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 27)
    except Exception:
        font = ImageFont.load_default()

    y = pad
    for name, pages in all_rows:
        draw.rectangle([pad, y, sheet_w - pad, y + label_h], fill=(15, 42, 68))
        draw.text((pad + 14, y + 8), f"{name} — {len(pages)} halaman", fill="white", font=font)
        y += label_h + 8
        for c in range(cols):
            x = pad + c * (THUMB_W + pad)
            if c < len(pages):
                thumb = pages[c].resize((THUMB_W, thumb_h))
                sheet.paste(thumb, (x, y))
            else:
                draw.rectangle([x, y, x + THUMB_W, y + thumb_h], outline=(150, 150, 150), width=2)
                draw.text((x + 14, y + 12), "(kosong)", fill=(120, 120, 120), font=font)
        y += thumb_h + pad

    out = PREVIEW / "contact-sheet.png"
    sheet.save(out)
    print("written:", out, sheet.size)


if __name__ == "__main__":
    main()
