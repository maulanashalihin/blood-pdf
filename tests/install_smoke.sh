#!/usr/bin/env bash
# Installer smoke test (no network, stub engine):
#  mode 1: from checkout  (HOME=fake, BLOOD_BROWSER_BIN=stub ./install.sh)
#  mode 2: standalone     (install.sh alone + BLOOD_PDF_RELEASE_BASE=file://dist)
# Both must end with a working `blood-pdf doctor` + invoice render in the fake HOME,
# with templates, examples, gallery, references, and SKILL.md installed.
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
    print("blood-browser 0.1.12-stub")
elif args and args[0] == "pdf":
    out = args[args.index("-o") + 1]
    Path(out).write_bytes(b"%PDF-1.7\n% stub\n")
else:
    print("stub: unknown command", file=sys.stderr); sys.exit(1)
EOF
chmod +x "$STUB"

assert_installed() { # fake_home
  local home="$1"
  local share="$home/.local/share/blood-pdf"
  [ -x "$home/.local/bin/blood-pdf" ] || { echo "FAIL: $home/.local/bin/blood-pdf missing" >&2; exit 1; }
  [ -f "$share/templates/invoice.html" ] || { echo "FAIL: templates not installed" >&2; exit 1; }
  [ -f "$share/examples/invoice.json" ] || { echo "FAIL: examples not installed" >&2; exit 1; }
  [ -f "$share/examples/INDEX.md" ] || { echo "FAIL: examples index not installed" >&2; exit 1; }
  [ -f "$share/gallery/overview.png" ] || { echo "FAIL: gallery not installed" >&2; exit 1; }
  [ -f "$share/references/craft.md" ] || { echo "FAIL: references not installed" >&2; exit 1; }
  [ -f "$share/SKILL.md" ] || { echo "FAIL: SKILL.md not installed" >&2; exit 1; }
  HOME="$home" PATH="$home/.local/bin:$PATH" "$home/.local/bin/blood-pdf" doctor >/dev/null \
    || { echo "FAIL: doctor in fake HOME failed" >&2; exit 1; }
  HOME="$home" PATH="$home/.local/bin:$PATH" "$home/.local/bin/blood-pdf" render invoice \
    --data "$share/examples/invoice.json" -o "$WORK/out.pdf" >/dev/null \
    || { echo "FAIL: render from fake HOME failed" >&2; exit 1; }
  head -c 4 "$WORK/out.pdf" | grep -q '%PDF' || { echo "FAIL: output is not a PDF" >&2; exit 1; }
  echo "ok: fake HOME $home installed and rendering"
}

echo "== mode 1: checkout install (stub engine, detected agent config)"
FAKE1="$WORK/home1"; mkdir -p "$FAKE1/.claude"
HOME="$FAKE1" BLOOD_BROWSER_BIN="$STUB" bash "$ROOT/install.sh" >"$WORK/install1.log" 2>&1 \
  || { cat "$WORK/install1.log" >&2; exit 1; }
assert_installed "$FAKE1"
SKILL1="$FAKE1/.claude/skills/blood-pdf"
[ -f "$SKILL1/SKILL.md" ] || { echo "FAIL: skill not registered in detected agent dir" >&2; exit 1; }
[ -f "$SKILL1/references/craft.md" ] || { echo "FAIL: skill references not registered" >&2; exit 1; }
[ -f "$SKILL1/gallery/overview.png" ] || { echo "FAIL: skill gallery not registered" >&2; exit 1; }
[ -f "$SKILL1/examples/INDEX.md" ] || { echo "FAIL: skill examples index not registered" >&2; exit 1; }
cmp -s "$SKILL1/SKILL.md" "$ROOT/SKILL.md" || { echo "FAIL: registered SKILL.md differs from repo SKILL.md" >&2; exit 1; }
echo "ok: skill registered at $SKILL1"
HOME="$FAKE1" BLOOD_BROWSER_BIN="$STUB" bash "$ROOT/install.sh" >"$WORK/install1b.log" 2>&1 \
  || { cat "$WORK/install1b.log" >&2; exit 1; }
grep -q "already installed — skipping download and reinstall" "$WORK/install1b.log" \
  || { echo "FAIL: second run did not take the already-installed fast path" >&2; cat "$WORK/install1b.log" >&2; exit 1; }
grep -q "skill already registered at $SKILL1" "$WORK/install1b.log" \
  || { echo "FAIL: fast path did not confirm the existing skill registration" >&2; cat "$WORK/install1b.log" >&2; exit 1; }
echo "ok: second run took the already-installed fast path"
HOME="$FAKE1" bash "$ROOT/install.sh" --uninstall >"$WORK/uninstall1.log" 2>&1 \
  || { cat "$WORK/uninstall1.log" >&2; exit 1; }
[ ! -e "$SKILL1" ] || { echo "FAIL: --uninstall left the registered skill behind" >&2; exit 1; }
[ ! -e "$FAKE1/.local/share/blood-pdf" ] || { echo "FAIL: --uninstall left the share dir behind" >&2; exit 1; }
echo "ok: --uninstall removed the registered skill and the share dir"

echo "== mode 2: standalone install from local release tarball"
bash "$ROOT/scripts/package-release.sh" >"$WORK/pkg.log" 2>&1 || { cat "$WORK/pkg.log" >&2; exit 1; }
SOLO="$WORK/solo"; mkdir -p "$SOLO"
cp "$ROOT/install.sh" "$SOLO/install.sh"
FAKE2="$WORK/home2"; mkdir -p "$FAKE2"
( cd "$SOLO" && HOME="$FAKE2" BLOOD_BROWSER_BIN="$STUB" \
  BLOOD_PDF_RELEASE_BASE="file://$ROOT/dist" bash ./install.sh >"$WORK/install2.log" 2>&1 ) \
  || { cat "$WORK/install2.log" >&2; exit 1; }
assert_installed "$FAKE2"
[ ! -e "$FAKE2/.claude" ] || { echo "FAIL: installer created an agent dir that was never detected" >&2; exit 1; }
echo "ok: no agent dir created when none was detected"
( cd "$SOLO" && HOME="$FAKE2" BLOOD_BROWSER_BIN="$STUB" \
  BLOOD_PDF_RELEASE_BASE="file://$ROOT/dist" bash ./install.sh >"$WORK/install2b.log" 2>&1 ) \
  || { cat "$WORK/install2b.log" >&2; exit 1; }
grep -q "already installed — skipping download and reinstall" "$WORK/install2b.log" \
  || { echo "FAIL: standalone second run did not take the fast path" >&2; cat "$WORK/install2b.log" >&2; exit 1; }
echo "ok: standalone second run took the already-installed fast path"

echo "INSTALL SMOKE OK"
