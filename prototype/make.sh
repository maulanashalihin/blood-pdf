#!/usr/bin/env bash
# Render report.html ke PDF memakai blood-browser (perintah pdf native-nya).
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p output
time blood-browser pdf \
  --paper A4 \
  --print-background \
  --margin "16mm 16mm 18mm 16mm" \
  -o output/laporan-keuangan-blood-browser.pdf \
  "file://$PWD/report.html"
ls -la output/laporan-keuangan-blood-browser.pdf
