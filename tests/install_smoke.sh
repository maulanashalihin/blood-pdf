#!/usr/bin/env bash
# Installer smoke test (no network, stub engine):
#  mode 1: from checkout  (HOME=fake, BLOOD_BROWSER_BIN=stub ./install.sh)
#  mode 2: standalone     (install.sh alone + BLOOD_PDF_RELEASE_BASE=file://dist)
# Both must end with a working `blood-pdf doctor` + invoice render in the fake HOME.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

# --- stub blood-browser ------------------------------------------------------
STUB="$WORK/blood-browser"
cat > "$STUB" <<'EOF'
#!/usr/bin/env python3
import sys
from pathlib import Path
args = sys.argv[1:]
if args and args[0] == "version":
    print("blood-browser 0.1.1-stub")
elif args and args[0] == "pdf":
    out = args[args.index("-o") + 1]
    Path(out).write_bytes(b"%PDF-1.7\n% stub\n")
else:
    print("stub: unknown command", file=sys.stderr); sys.exit(1)
EOF
chmod +x "$STUB"

assert_installed() { # fake_home
  local home="$1"
  [ -x "$home/.local/bin/blood-pdf" ] || { echo "FAIL: $home/.local/bin/blood-pdf tidak ada" >&2; exit 1; }
  [ -f "$home/.local/share/blood-pdf/templates/invoice.html" ] || { echo "FAIL: templates tidak terpasang" >&2; exit 1; }
  HOME="$home" PATH="$home/.local/bin:$PATH" "$home/.local/bin/blood-pdf" doctor >/dev/null \
    || { echo "FAIL: doctor di fake HOME gagal" >&2; exit 1; }
  HOME="$home" PATH="$home/.local/bin:$PATH" "$home/.local/bin/blood-pdf" render invoice \
    --data "$ROOT/examples/invoice.json" -o "$WORK/out.pdf" >/dev/null \
    || { echo "FAIL: render dari fake HOME gagal" >&2; exit 1; }
  head -c 4 "$WORK/out.pdf" | grep -q '%PDF' || { echo "FAIL: output bukan PDF" >&2; exit 1; }
  echo "ok: fake HOME $home terpasang dan bisa render"
}

echo "== mode 1: checkout install (stub engine)"
FAKE1="$WORK/home1"; mkdir -p "$FAKE1"
HOME="$FAKE1" BLOOD_BROWSER_BIN="$STUB" bash "$ROOT/install.sh" >"$WORK/install1.log" 2>&1 \
  || { cat "$WORK/install1.log" >&2; exit 1; }
assert_installed "$FAKE1"

echo "== mode 2: standalone install dari release tarball lokal"
bash "$ROOT/scripts/package-release.sh" >"$WORK/pkg.log" 2>&1 || { cat "$WORK/pkg.log" >&2; exit 1; }
SOLO="$WORK/solo"; mkdir -p "$SOLO"
cp "$ROOT/install.sh" "$SOLO/install.sh"
FAKE2="$WORK/home2"; mkdir -p "$FAKE2"
( cd "$SOLO" && HOME="$FAKE2" BLOOD_BROWSER_BIN="$STUB" \
  BLOOD_PDF_RELEASE_BASE="file://$ROOT/dist" bash ./install.sh >"$WORK/install2.log" 2>&1 ) \
  || { cat "$WORK/install2.log" >&2; exit 1; }
assert_installed "$FAKE2"

echo "INSTALL SMOKE OK"
