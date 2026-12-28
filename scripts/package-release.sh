#!/usr/bin/env bash
# Build the blood-pdf release artifacts for the current platform:
#   dist/blood-pdf-<version>-<os>-<arch>.tar.gz (+ .sha256)
#   dist/blood-pdf-<version>.tar.gz             (platform-agnostic copy)
#   dist/blood-pdf-skill-<version>.zip          (Claude / agent skill upload)
# Tarball contents: blood-pdf CLI (+ .cmd/.ps1 Windows launchers), templates/, examples/, gallery/, references/, brand/, video/,
# install.sh, SKILL.md, README, LICENSE, CHANGELOG, VERSION
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VERSION="$(tr -d ' \n' < "$ROOT/VERSION")"
OS="$(uname -s | tr '[:upper:]' '[:lower:]')"
ARCH="$(uname -m)"
case "$ARCH" in arm64|aarch64) ARCH=arm64 ;; x86_64|amd64) ARCH=x64 ;; esac

# Make sure the plugin copy of the skill is current before packaging.
bash "$ROOT/scripts/sync-skill.sh" >/dev/null

WORK="$(mktemp -d)"
PKG="blood-pdf-${VERSION}-${OS}-${ARCH}"
STAGE="$WORK/$PKG"
mkdir -p "$STAGE" "$ROOT/dist"

cp "$ROOT/blood-pdf" "$ROOT/install.sh" "$ROOT/SKILL.md" "$ROOT/README.md" \
   "$ROOT/LICENSE" "$ROOT/CHANGELOG.md" "$ROOT/VERSION" "$STAGE/"
# Windows launchers: cmd/PowerShell cannot run the extensionless script
# directly, so ship .cmd/.ps1 shims that invoke it via py/python (same
# layout the SKILL.md PowerShell setup and install.sh create on Windows).
cp "$ROOT/blood-pdf.cmd" "$ROOT/blood-pdf.ps1" "$STAGE/"
cp -R "$ROOT/templates" "$STAGE/templates"
for extra in examples gallery references brand; do
  if [ -d "$ROOT/$extra" ]; then
    cp -R "$ROOT/$extra" "$STAGE/$extra"
  fi
done
if [ -d "$ROOT/video" ]; then
  cp -R "$ROOT/video" "$STAGE/video"
fi
chmod +x "$STAGE/blood-pdf" "$STAGE/install.sh"

tar -czf "$ROOT/dist/${PKG}.tar.gz" -C "$WORK" "$PKG"
cd "$ROOT/dist"
if command -v shasum >/dev/null 2>&1; then
  shasum -a 256 "${PKG}.tar.gz" > "${PKG}.tar.gz.sha256"
else
  sha256sum "${PKG}.tar.gz" > "${PKG}.tar.gz.sha256"
fi
# also the plain versioned name install.sh falls back to
cp "${PKG}.tar.gz" "blood-pdf-${VERSION}.tar.gz"
cp "${PKG}.tar.gz.sha256" "blood-pdf-${VERSION}.tar.gz.sha256"

# Build the Claude / agent skill zip (top-level folder blood-pdf/).
SKILL_ZIP="$ROOT/dist/blood-pdf-skill-${VERSION}.zip"
python3 - "$ROOT" "$SKILL_ZIP" <<'PY'
import sys, zipfile
from pathlib import Path
root, out = Path(sys.argv[1]), Path(sys.argv[2])
skill = root / "plugins/blood-pdf/skills/blood-pdf"
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for path in sorted(skill.rglob("*")):
        if path.is_file():
            z.write(path, Path("blood-pdf") / path.relative_to(skill))
print("built skill zip:", out.name)
PY

echo "built: dist/${PKG}.tar.gz"
cat "${PKG}.tar.gz.sha256"
if command -v shasum >/dev/null 2>&1; then
  shasum -a 256 "blood-pdf-skill-${VERSION}.zip" > "blood-pdf-skill-${VERSION}.zip.sha256"
  cat "blood-pdf-skill-${VERSION}.zip.sha256"
fi
rm -rf "$WORK"
