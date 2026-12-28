#!/usr/bin/env bash
# Build the blood-pdf release tarball for the current platform:
#   dist/blood-pdf-<version>-<os>-<arch>.tar.gz (+ .sha256)
# Contents: blood-pdf CLI, templates/, install.sh, SKILL.md, README, LICENSE, CHANGELOG, VERSION
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VERSION="$(tr -d ' \n' < "$ROOT/VERSION")"
OS="$(uname -s | tr '[:upper:]' '[:lower:]')"
ARCH="$(uname -m)"
case "$ARCH" in arm64|aarch64) ARCH=arm64 ;; x86_64|amd64) ARCH=x64 ;; esac

WORK="$(mktemp -d)"
PKG="blood-pdf-${VERSION}-${OS}-${ARCH}"
STAGE="$WORK/$PKG"
mkdir -p "$STAGE" "$ROOT/dist"

cp "$ROOT/blood-pdf" "$ROOT/install.sh" "$ROOT/SKILL.md" "$ROOT/README.md" \
   "$ROOT/LICENSE" "$ROOT/CHANGELOG.md" "$ROOT/VERSION" "$STAGE/"
cp -R "$ROOT/templates" "$STAGE/templates"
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

echo "built: dist/${PKG}.tar.gz"
cat "${PKG}.tar.gz.sha256"
rm -rf "$WORK"
