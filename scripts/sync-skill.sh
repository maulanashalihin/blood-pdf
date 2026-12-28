#!/usr/bin/env bash
# Sync the canonical skill assets (root SKILL.md, references/, gallery/,
# examples/INDEX.md) into the Claude plugin skill folder.
#
# usage: scripts/sync-skill.sh
# CI check:
#   scripts/sync-skill.sh && git diff --exit-code -- plugins/blood-pdf/skills/blood-pdf
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DST="$ROOT/plugins/blood-pdf/skills/blood-pdf"

mkdir -p "$DST/examples"
rm -rf "$DST/references" "$DST/gallery"
cp "$ROOT/SKILL.md" "$DST/SKILL.md"
cp -R "$ROOT/references" "$DST/references"
cp -R "$ROOT/gallery" "$DST/gallery"
cp "$ROOT/examples/INDEX.md" "$DST/examples/INDEX.md"

echo "synced skill -> ${DST#$ROOT/}"
