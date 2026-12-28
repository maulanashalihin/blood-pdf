#!/usr/bin/env bash
# blood-pdf installer.
#
#   curl -fsSL https://raw.githubusercontent.com/maulanashalihin/blood-pdf/v0.3.0/install.sh | sh
#
# or, from a checkout / extracted release tarball:
#
#   ./install.sh [--add-path]
#
# What it does:
#   1. Ensures the blood-browser engine (>= 0.1.1, single binary) is present.
#   2. Installs the `blood-pdf` CLI to ~/.local/bin and templates to
#      ~/.local/share/blood-pdf/templates (checksum-verified if downloaded).
#   3. Runs `blood-pdf doctor` as a smoke test.
#
# Options:
#   --add-path     append ~/.local/bin to your shell rc if it is missing from PATH
#   --uninstall    remove blood-pdf + its templates (blood-browser is kept)
#   -h, --help     show this help
#
# Environment overrides:
#   BLOOD_PDF_VERSION       release version to install (default 0.3.0)
#   BLOOD_PDF_RELEASE_BASE  base URL of release assets
#                           (default: github releases of maulanashalihin/blood-pdf)
#   BLOOD_BROWSER_BIN       path to an existing blood-browser binary to install from
#   BLOOD_BROWSER_URL       URL to download the blood-browser binary from
#   BLOOD_BROWSER_SHA256    expected sha256 of that download (verified when set;
#                           a built-in pin exists for darwin/arm64)
set -euo pipefail

VERSION="${BLOOD_PDF_VERSION:-0.3.0}"
ENGINE_PINNED="0.1.1"
RELEASE_BASE="${BLOOD_PDF_RELEASE_BASE:-https://github.com/maulanashalihin/blood-pdf/releases/download/v${VERSION}}"
BIN_DIR="${HOME}/.local/bin"
SHARE_DIR="${HOME}/.local/share/blood-pdf"
# Built-in checksum pin for the blood-browser binary (darwin/arm64, v0.1.1).
SHA256_BLOOD_BROWSER_DARWIN_ARM64="b02733ea2353360679869e22c37fc060a695b22767d3a3339894ea3abcf9133f"

ADD_PATH=0
UNINSTALL=0
for arg in "$@"; do
  case "$arg" in
    --add-path) ADD_PATH=1 ;;
    --uninstall) UNINSTALL=1 ;;
    -h|--help)
      sed -n '2,30p' "${BASH_SOURCE[0]:-}" 2>/dev/null | sed 's/^# \{0,1\}//'
      exit 0 ;;
    *) echo "error: opsi tidak dikenal: $arg (coba --help)" >&2; exit 2 ;;
  esac
done

step() { printf '\n==> %s\n' "$*"; }
ok()   { printf '  ok: %s\n' "$*"; }
warn() { printf '  warning: %s\n' "$*" >&2; }
die()  { printf 'error: %s\n' "$*" >&2; exit 1; }

sha256_of() {
  if command -v shasum >/dev/null 2>&1; then shasum -a 256 "$1" | awk '{print $1}'
  elif command -v sha256sum >/dev/null 2>&1; then sha256sum "$1" | awk '{print $1}'
  else return 1; fi
}

verify_sha256() { # file expected label
  local actual
  actual="$(sha256_of "$1")" || { warn "tidak ada tool sha256 (shasum/sha256sum); verifikasi dilewati untuk $3"; return 0; }
  if [ "$actual" != "$2" ]; then
    die "checksum mismatch untuk $3 (harap $2, dapat $actual)"
  fi
  ok "checksum $3 terverifikasi"
}

detect_platform() {
  OS="$(uname -s 2>/dev/null || echo unknown)"
  ARCH="$(uname -m 2>/dev/null || echo unknown)"
  case "$OS" in Darwin) OS=darwin ;; Linux) OS=linux ;; esac
  case "$ARCH" in arm64|aarch64) ARCH=arm64 ;; x86_64|amd64) ARCH=x64 ;; esac
}
detect_platform

# --- uninstall -------------------------------------------------------------
if [ "$UNINSTALL" = 1 ]; then
  step "Menghapus blood-pdf"
  rm -f "$BIN_DIR/blood-pdf"
  rm -rf "$SHARE_DIR"
  ok "blood-pdf dihapus dari $BIN_DIR dan $SHARE_DIR (blood-browser dibiarkan)"
  exit 0
fi

# --- locate payload (checkout, extracted tarball, or download) -------------
SRC_DIR=""
SCRIPT_PATH="${BASH_SOURCE[0]:-}"
if [ -n "$SCRIPT_PATH" ] && [ -f "$SCRIPT_PATH" ]; then
  CANDIDATE="$(cd "$(dirname "$SCRIPT_PATH")" 2>/dev/null && pwd || true)"
  if [ -n "$CANDIDATE" ] && [ -f "$CANDIDATE/blood-pdf" ] && [ -d "$CANDIDATE/templates" ]; then
    SRC_DIR="$CANDIDATE"
  fi
fi
WORK_TMP=""
if [ -z "$SRC_DIR" ]; then
  step "Mengunduh blood-pdf v${VERSION}"
  WORK_TMP="$(mktemp -d)"
  TARBALL="blood-pdf-${VERSION}-${OS}-${ARCH}.tar.gz"
  # fall back to the plain versioned tarball name if the platform one is absent
  if ! curl -fsSL -o "$WORK_TMP/$TARBALL" "$RELEASE_BASE/$TARBALL" 2>/dev/null; then
    TARBALL="blood-pdf-${VERSION}.tar.gz"
    curl -fsSL -o "$WORK_TMP/$TARBALL" "$RELEASE_BASE/$TARBALL" \
      || die "tidak bisa mengunduh $TARBALL dari $RELEASE_BASE (versi ${VERSION} belum dirilis untuk ${OS}-${ARCH}?)"
  fi
  if curl -fsSL -o "$WORK_TMP/$TARBALL.sha256" "$RELEASE_BASE/$TARBALL.sha256" 2>/dev/null; then
    EXPECTED="$(awk '{print $1}' "$WORK_TMP/$TARBALL.sha256")"
    verify_sha256 "$WORK_TMP/$TARBALL" "$EXPECTED" "$TARBALL"
  else
    warn "file .sha256 tidak ditemukan; tarball tidak diverifikasi integritasnya"
  fi
  tar -xzf "$WORK_TMP/$TARBALL" -C "$WORK_TMP"
  SRC_DIR="$(find "$WORK_TMP" -name blood-pdf -type f -exec dirname {} \; | head -1)"
  [ -n "$SRC_DIR" ] || die "tarball tidak berisi executable blood-pdf"
  ok "blood-pdf v${VERSION} terunduh"
fi

# --- 1. engine: blood-browser ----------------------------------------------
step "Memeriksa engine blood-browser ${ENGINE_PINNED}"
mkdir -p "$BIN_DIR"
if command -v blood-browser >/dev/null 2>&1; then
  ok "ditemukan di PATH ($(blood-browser version 2>/dev/null | head -1))"
elif [ -n "${BLOOD_BROWSER_BIN:-}" ] && [ -f "${BLOOD_BROWSER_BIN}" ]; then
  cp "${BLOOD_BROWSER_BIN}" "$BIN_DIR/blood-browser"
  chmod +x "$BIN_DIR/blood-browser"
  ok "terpasang dari BLOOD_BROWSER_BIN ke $BIN_DIR/blood-browser"
elif [ -n "${BLOOD_BROWSER_URL:-}" ]; then
  TMP_BIN="$(mktemp)"
  echo "  mengunduh dari ${BLOOD_BROWSER_URL} ..."
  curl -fsSL -o "$TMP_BIN" "${BLOOD_BROWSER_URL}" || die "unduhan blood-browser gagal"
  EXPECTED_SHA="${BLOOD_BROWSER_SHA256:-}"
  if [ -z "$EXPECTED_SHA" ] && [ "$OS" = darwin ] && [ "$ARCH" = arm64 ]; then
    EXPECTED_SHA="$SHA256_BLOOD_BROWSER_DARWIN_ARM64"
    echo "  memakai checksum pin bawaan untuk darwin/arm64"
  fi
  if [ -n "$EXPECTED_SHA" ]; then
    verify_sha256 "$TMP_BIN" "$EXPECTED_SHA" "blood-browser"
  else
    warn "tidak ada checksum ter-pin untuk ${OS}-${ARCH}; unduhan tidak diverifikasi"
  fi
  mv "$TMP_BIN" "$BIN_DIR/blood-browser"
  chmod +x "$BIN_DIR/blood-browser"
  ok "blood-browser terpasang di $BIN_DIR/blood-browser"
else
  die "blood-browser belum terpasang. Sediakan lewat salah satu cara:
  1) BLOOD_BROWSER_BIN=/path/ke/blood-browser ./install.sh
  2) BLOOD_BROWSER_URL=<url-binary> BLOOD_BROWSER_SHA256=<sha256> ./install.sh
  3) instal blood-browser ${ENGINE_PINNED} dari rilis resminya terlebih dahulu"
fi

# --- 2. CLI + templates ------------------------------------------------------
step "Memasang blood-pdf ${VERSION}"
cp "$SRC_DIR/blood-pdf" "$BIN_DIR/blood-pdf"
chmod +x "$BIN_DIR/blood-pdf"
rm -rf "$SHARE_DIR/templates"
mkdir -p "$SHARE_DIR/templates"
cp -R "$SRC_DIR/templates/." "$SHARE_DIR/templates/"
ok "CLI terpasang di $BIN_DIR/blood-pdf"
ok "templates terpasang di $SHARE_DIR/templates"

# --- 3. PATH ------------------------------------------------------------------
case ":$PATH:" in
  *":$BIN_DIR:"*) : ;;
  *)
    warn "$BIN_DIR belum ada di PATH"
    case "${SHELL:-}" in
      *zsh) RC_LINE="export PATH=\"$BIN_DIR:\$PATH\""; RC_FILE="$HOME/.zshrc" ;;
      *bash) RC_LINE="export PATH=\"$BIN_DIR:\$PATH\""; RC_FILE="$HOME/.bashrc" ;;
      *) RC_LINE="export PATH=\"$BIN_DIR:\$PATH\""; RC_FILE="" ;;
    esac
    if [ "$ADD_PATH" = 1 ] && [ -n "$RC_FILE" ]; then
      touch "$RC_FILE"
      grep -Fqx "$RC_LINE" "$RC_FILE" 2>/dev/null || echo "$RC_LINE" >> "$RC_FILE"
      ok "$RC_LINE ditambahkan ke $RC_FILE (buka terminal baru untuk memuatnya)"
    else
      echo "  tambahkan ke shell rc kamu (atau jalankan ulang dengan --add-path):"
      echo "    $RC_LINE"
    fi
    ;;
esac

# --- 4. smoke test -------------------------------------------------------------
step "Smoke test"
# A stale BLOOD_BROWSER_BIN in the inherited environment must not poison the
# doctor check: point it at the binary we just verified/installed, or unset it
# so the CLI falls back to PATH.
if [ -f "$BIN_DIR/blood-browser" ]; then
  export BLOOD_BROWSER_BIN="$BIN_DIR/blood-browser"
else
  unset BLOOD_BROWSER_BIN
fi
if "$BIN_DIR/blood-pdf" doctor; then
  step "Selesai"
  cat <<EOF
blood-pdf ${VERSION} siap dipakai:
  blood-pdf render invoice --data examples/invoice.json -o invoice.pdf
  blood-pdf templates
  blood-pdf doctor
EOF
else
  die "smoke test gagal — periksa output doctor di atas sebelum memakai blood-pdf"
fi

[ -n "$WORK_TMP" ] && rm -rf "$WORK_TMP"
exit 0
