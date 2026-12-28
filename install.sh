#!/usr/bin/env bash
# Installer blood-pdf: memasang CLI ini + memastikan engine blood-browser ada.
# Dipakai dari checkout repo (setelah clone / ekstrak release tarball):
#   ./install.sh
# Variabel: BLOOD_BROWSER_BIN (path binary existing),
#           BLOOD_BROWSER_URL (URL unduh binary),
#           BLOOD_BROWSER_SHA256 (checksum wajib-cek bila URL dipakai)
set -euo pipefail

PINNED_BROWSER_VERSION="0.1.1"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BIN_DIR="${HOME}/.local/bin"
SHARE_DIR="${HOME}/.local/share/blood-pdf"

mkdir -p "$BIN_DIR" "$SHARE_DIR/templates"

# --- 1. engine blood-browser ---------------------------------------------
if command -v blood-browser >/dev/null 2>&1; then
  echo "ok: blood-browser ditemukan ($(blood-browser version 2>/dev/null | head -1))"
elif [ -n "${BLOOD_BROWSER_BIN:-}" ] && [ -f "${BLOOD_BROWSER_BIN}" ]; then
  cp "${BLOOD_BROWSER_BIN}" "$BIN_DIR/blood-browser"
  chmod +x "$BIN_DIR/blood-browser"
  echo "ok: blood-browser dipasang dari BLOOD_BROWSER_BIN ($BIN_DIR/blood-browser)"
elif [ -n "${BLOOD_BROWSER_URL:-}" ]; then
  TMP="$(mktemp)"
  echo "mengunduh blood-browser ${PINNED_BROWSER_VERSION} dari ${BLOOD_BROWSER_URL} ..."
  curl -fsSL -o "$TMP" "${BLOOD_BROWSER_URL}"
  if [ -n "${BLOOD_BROWSER_SHA256:-}" ]; then
    ACTUAL="$(shasum -a 256 "$TMP" 2>/dev/null | awk '{print $1}')"
    [ "$ACTUAL" = "${BLOOD_BROWSER_SHA256}" ] || { echo "error: checksum mismatch (harap ${BLOOD_BROWSER_SHA256}, dapat ${ACTUAL})" >&2; exit 1; }
    echo "ok: checksum terverifikasi"
  else
    echo "peringatan: BLOOD_BROWSER_SHA256 tidak di-set; unduhan tidak diverifikasi" >&2
  fi
  mv "$TMP" "$BIN_DIR/blood-browser"
  chmod +x "$BIN_DIR/blood-browser"
  echo "ok: blood-browser terpasang ($BIN_DIR/blood-browser)"
else
  cat >&2 <<'EOF'
error: blood-browser belum terpasang dan tidak ada sumber unduhan.
Pasang salah satu cara:
  1) instal blood-browser v0.1.1 dari rilis resminya, atau
  2) BLOOD_BROWSER_BIN=/path/ke/blood-browser ./install.sh, atau
  3) BLOOD_BROWSER_URL=<url-binary> BLOOD_BROWSER_SHA256=<sha256> ./install.sh
Panduan agent: lihat SKILL.md di repo ini.
EOF
  exit 1
fi

# --- 2. CLI blood-pdf + templates -----------------------------------------
cp "$SCRIPT_DIR/blood-pdf" "$BIN_DIR/blood-pdf"
chmod +x "$BIN_DIR/blood-pdf"
cp -R "$SCRIPT_DIR/templates/." "$SHARE_DIR/templates/"
echo "ok: blood-pdf terpasang ($BIN_DIR/blood-pdf)"
echo "ok: templates terpasang ($SHARE_DIR/templates)"

# --- 3. smoke check --------------------------------------------------------
export PATH="$BIN_DIR:$PATH"
if blood-pdf doctor; then
  echo "selesai: blood-pdf siap. Contoh: blood-pdf render invoice --data examples/invoice.json -o /tmp/invoice.pdf"
else
  echo "peringatan: doctor menemukan masalah di atas; perbaiki sebelum dipakai" >&2
  exit 1
fi
