#!/usr/bin/env python3
"""Render report.html ke PDF memakai Chromium via Playwright."""
import glob
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = Path(__file__).resolve().parent
HTML = BASE / "report.html"
OUT = BASE.parent / "output" / "laporan-keuangan-chromium.pdf"

CHROME_CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
] + sorted(glob.glob(str(Path.home() / "Library/Caches/ms-playwright/chromium-*/chrome-mac/Chromium.app/Contents/MacOS/Chromium")))


def main():
    exe = next((p for p in CHROME_CANDIDATES if Path(p).exists()), None)
    print("executable:", exe)
    footer = (
        '<div style="width:100%;text-align:center;font-size:8px;color:#6b7a8d;'
        'font-family:Helvetica,Arial,sans-serif;">'
        "PT Arus Nusantara Tbk · Laporan Keuangan 2026 · Halaman "
        '<span class="pageNumber"></span> dari <span class="totalPages"></span></div>'
    )
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=exe) if exe else p.chromium.launch()
        page = browser.new_page()
        page.goto(HTML.as_uri(), wait_until="networkidle")
        page.pdf(
            path=str(OUT),
            format="A4",
            print_background=True,
            display_header_footer=False,
            margin={"top": "16mm", "bottom": "18mm", "left": "16mm", "right": "16mm"},
        )
        browser.close()
    print("written:", OUT)


if __name__ == "__main__":
    main()
