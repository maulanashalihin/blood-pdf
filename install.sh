#!/usr/bin/env bash
# blood-pdf installer. Optional Unix convenience: agents should follow
# the Setup section in SKILL.md instead (it works on Windows too).
#
#   curl -fsSL https://raw.githubusercontent.com/maulanashalihin/blood-pdf/v0.6.7/install.sh | sh
#
# or, from a checkout / extracted release tarball:
#
#   ./install.sh [--add-path]
#
# What it does:
#   1. Ensures the blood-browser engine (0.1.12, single binary) is present:
#      uses an existing binary, or downloads the pinned public release for
#      this platform from context-dot-dev/blood-browser and verifies its
#      SHA-256 before installing.
#   2. Installs the `blood-pdf` CLI to ~/.local/bin and templates, examples,
#      gallery, references, and SKILL.md to ~/.local/share/blood-pdf; then
#      registers blood-pdf as a skill in every detected agent skills
#      directory (~/.claude/skills, ~/.config/opencode/skills,
#      ${CODEX_HOME:-~/.codex}/skills, ~/.agents/skills) whose agent config
#      already exists on this machine, so future agent sessions load it
#      automatically.
#   3. Runs `blood-pdf doctor` as a smoke test. If the same version is
#      already installed and healthy, steps 1-2 are skipped (no download,
#      no reinstall) — skill registration, PATH, and doctor still run.
#      Pass --force to reinstall anyway.
#
# Options:
#   --add-path     append ~/.local/bin to your shell rc if it is missing from PATH
#   --force        reinstall even when the same version is already installed
#   --uninstall    remove blood-pdf + its data (blood-browser is kept)
#   -h, --help     show this help
#
# Environment overrides:
#   BLOOD_PDF_VERSION       release version to install (default 0.6.7)
#   BLOOD_PDF_RELEASE_BASE  base URL of release assets
#                           (default: github releases of maulanashalihin/blood-pdf)
#   BLOOD_BROWSER_BIN       path to an existing blood-browser binary to install from
#   BLOOD_BROWSER_URL       URL to download the blood-browser binary from
#   BLOOD_BROWSER_SHA256    expected sha256 of that download (required with URL;
#                           a built-in pin exists for supported platforms)
set -euo pipefail

VERSION="${BLOOD_PDF_VERSION:-0.6.7}"
ENGINE_PINNED="0.1.12"
ENGINE_RELEASE_BASE="https://github.com/context-dot-dev/blood-browser/releases/download/v${ENGINE_PINNED}"
RELEASE_BASE="${BLOOD_PDF_RELEASE_BASE:-https://github.com/maulanashalihin/blood-pdf/releases/download/v${VERSION}}"
BIN_DIR="${HOME}/.local/bin"
SHARE_DIR="${HOME}/.local/share/blood-pdf"

# Built-in checksum pins for the public blood-browser release (v0.1.12).
SHA256_BLOOD_BROWSER_DARWIN_ARM64="e8fdd3185fa9eb95e19add2e6353cba49a078b5eebcf002f58f352f638d185bd"
SHA256_BLOOD_BROWSER_LINUX_X64="8671c280575f8b568869f02c2dc51c84338bcbe4a8cd6ff359641ea9d3a6fd2c"
SHA256_BLOOD_BROWSER_LINUX_ARM64="8280d911ca4b123d770bdae730066028b949377da358ce9e8a40d217397af449"
SHA256_BLOOD_BROWSER_WINDOWS_X64="b83a2c8b4466dac694748d11e6264b6a1f3d762da2c1067ee7c26942cd97e499"

ADD_PATH=0
UNINSTALL=0
FORCE=0
for arg in "$@"; do
  case "$arg" in
    --add-path) ADD_PATH=1 ;;
    --force) FORCE=1 ;;
    --uninstall) UNINSTALL=1 ;;
    -h|--help)
      sed -n '2,42p' "${BASH_SOURCE[0]:-}" 2>/dev/null | sed 's/^# \{0,1\}//'
      exit 0 ;;
    *) echo "error: unknown option: $arg (try --help)" >&2; exit 2 ;;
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
  actual="$(sha256_of "$1")" || die "no sha256 tool found (need shasum or sha256sum) to verify $3"
  if [ "$actual" != "$2" ]; then
    die "checksum mismatch for $3 (expected $2, got $actual)"
  fi
  ok "checksum verified: $3"
}

detect_platform() {
  OS="$(uname -s 2>/dev/null || echo unknown)"
  ARCH="$(uname -m 2>/dev/null || echo unknown)"
  case "$OS" in
    Darwin) OS=darwin ;;
    Linux) OS=linux ;;
    MINGW*|MSYS*|CYGWIN*) OS=windows ;;
  esac
  case "$ARCH" in
    arm64|aarch64) ARCH=arm64 ;;
    x86_64|amd64) ARCH=x64 ;;
  esac
}
detect_platform

# --- agent skill registration -----------------------------------------------
# Candidate skills roots; a root counts as detected when the agent's config
# directory (its parent) already exists on this machine.
skill_dirs() {
  for root in "$HOME/.claude/skills" "$HOME/.config/opencode/skills" \
              "${CODEX_HOME:-$HOME/.codex}/skills" "$HOME/.agents/skills"; do
    if [ -d "$root" ] || [ -d "$(dirname "$root")" ]; then
      echo "$root"
    fi
  done
}

register_skill() { # skills_root — assemble the plugin bundle layout from $SHARE_DIR
  local dest="$1/blood-pdf"
  mkdir -p "$dest/examples"
  rm -rf "$dest/references" "$dest/gallery"
  cp "$SHARE_DIR/SKILL.md" "$dest/SKILL.md"
  cp -R "$SHARE_DIR/references" "$dest/references"
  cp -R "$SHARE_DIR/gallery" "$dest/gallery"
  cp "$SHARE_DIR/examples/INDEX.md" "$dest/examples/INDEX.md"
  ok "skill registered for your agent at $dest"
}

ensure_path() {
  case ":$PATH:" in
    *":$BIN_DIR:"*) : ;;
    *)
      warn "$BIN_DIR is not on PATH"
      case "${SHELL:-}" in
        *zsh) RC_LINE="export PATH=\"$BIN_DIR:\$PATH\""; RC_FILE="$HOME/.zshrc" ;;
        *bash) RC_LINE="export PATH=\"$BIN_DIR:\$PATH\""; RC_FILE="$HOME/.bashrc" ;;
        *) RC_LINE="export PATH=\"$BIN_DIR:\$PATH\""; RC_FILE="" ;;
      esac
      if [ "$ADD_PATH" = 1 ] && [ -n "$RC_FILE" ]; then
        touch "$RC_FILE"
        grep -Fqx "$RC_LINE" "$RC_FILE" 2>/dev/null || echo "$RC_LINE" >> "$RC_FILE"
        ok "$RC_LINE added to $RC_FILE (open a new terminal to load it)"
      else
        echo "  add this to your shell rc (or re-run with --add-path):"
        echo "    $RC_LINE"
      fi
      ;;
  esac
}

# --- uninstall -------------------------------------------------------------
if [ "$UNINSTALL" = 1 ]; then
  step "Removing blood-pdf"
  rm -f "$BIN_DIR/blood-pdf"
  rm -rf "$SHARE_DIR"
  skill_roots="$(skill_dirs)"
  if [ -n "$skill_roots" ]; then
    printf '%s\n' "$skill_roots" | while IFS= read -r root; do
      rm -rf "$root/blood-pdf"
    done
  fi
  ok "blood-pdf removed from $BIN_DIR and $SHARE_DIR (blood-browser was kept)"
  exit 0
fi

# --- already installed? fast path --------------------------------------------
# Same version + healthy doctor = nothing to (re)install. Still ensure the
# skill is registered for detected agents and PATH is sane, then exit.
if [ "$FORCE" != 1 ] && [ -x "$BIN_DIR/blood-pdf" ] && [ -f "$SHARE_DIR/SKILL.md" ] && [ -d "$SHARE_DIR/templates" ]; then
  INSTALLED_VERSION="$("$BIN_DIR/blood-pdf" version 2>/dev/null | awk '{print $2}')"
  if [ "$INSTALLED_VERSION" = "$VERSION" ]; then
    step "blood-pdf ${VERSION} is already installed — skipping download and reinstall"
    if [ -f "$BIN_DIR/blood-browser" ]; then
      export BLOOD_BROWSER_BIN="$BIN_DIR/blood-browser"
    elif [ -f "$BIN_DIR/blood-browser.exe" ]; then
      export BLOOD_BROWSER_BIN="$BIN_DIR/blood-browser.exe"
    else
      unset BLOOD_BROWSER_BIN
    fi
    if "$BIN_DIR/blood-pdf" doctor; then
      skill_roots="$(skill_dirs)"
      if [ -n "$skill_roots" ]; then
        printf '%s\n' "$skill_roots" | while IFS= read -r root; do
          if [ -f "$root/blood-pdf/SKILL.md" ] && cmp -s "$SHARE_DIR/SKILL.md" "$root/blood-pdf/SKILL.md"; then
            ok "skill already registered at $root/blood-pdf"
          else
            register_skill "$root"
          fi
        done
      fi
      ensure_path
      ok "toolchain already installed (${VERSION}) at $BIN_DIR/blood-pdf and $SHARE_DIR — nothing to do (use --force to reinstall)"
      exit 0
    fi
    warn "existing installation failed the doctor check — reinstalling"
  fi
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
  step "Downloading blood-pdf v${VERSION}"
  WORK_TMP="$(mktemp -d)"
  TARBALL="blood-pdf-${VERSION}-${OS}-${ARCH}.tar.gz"
  # fall back to the plain versioned tarball name if the platform one is absent
  if ! curl -fsSL -o "$WORK_TMP/$TARBALL" "$RELEASE_BASE/$TARBALL" 2>/dev/null; then
    TARBALL="blood-pdf-${VERSION}.tar.gz"
    curl -fsSL -o "$WORK_TMP/$TARBALL" "$RELEASE_BASE/$TARBALL" \
      || die "could not download $TARBALL from $RELEASE_BASE (is v${VERSION} released for ${OS}-${ARCH}?)"
  fi
  curl -fsSL -o "$WORK_TMP/$TARBALL.sha256" "$RELEASE_BASE/$TARBALL.sha256" 2>/dev/null \
    || die "missing checksum file $TARBALL.sha256 at $RELEASE_BASE; refusing to install unverified bytes"
  EXPECTED="$(awk '{print $1}' "$WORK_TMP/$TARBALL.sha256")"
  verify_sha256 "$WORK_TMP/$TARBALL" "$EXPECTED" "$TARBALL"
  tar -xzf "$WORK_TMP/$TARBALL" -C "$WORK_TMP"
  SRC_DIR="$(find "$WORK_TMP" -name blood-pdf -type f -exec dirname {} \; | head -1)"
  [ -n "$SRC_DIR" ] || die "tarball does not contain the blood-pdf executable"
  ok "blood-pdf v${VERSION} downloaded"
fi

# --- 1. engine: blood-browser ----------------------------------------------
step "Checking the blood-browser engine (${ENGINE_PINNED})"
mkdir -p "$BIN_DIR"
ENGINE_NAME="blood-browser"
[ "$OS" = windows ] && ENGINE_NAME="blood-browser.exe"
ENGINE_DEST="$BIN_DIR/$ENGINE_NAME"

if command -v blood-browser >/dev/null 2>&1; then
  ok "found on PATH ($(blood-browser version 2>/dev/null | head -1))"
elif [ -n "${BLOOD_BROWSER_BIN:-}" ]; then
  [ -f "${BLOOD_BROWSER_BIN}" ] || die "BLOOD_BROWSER_BIN does not exist: ${BLOOD_BROWSER_BIN}"
  cp "${BLOOD_BROWSER_BIN}" "$ENGINE_DEST"
  chmod +x "$ENGINE_DEST"
  ok "installed from BLOOD_BROWSER_BIN to $ENGINE_DEST"
elif [ -n "${BLOOD_BROWSER_URL:-}" ]; then
  TMP_BIN="$(mktemp)"
  echo "  downloading from ${BLOOD_BROWSER_URL} ..."
  curl -fsSL -o "$TMP_BIN" "${BLOOD_BROWSER_URL}" || die "blood-browser download failed"
  EXPECTED_SHA="${BLOOD_BROWSER_SHA256:-}"
  [ -n "$EXPECTED_SHA" ] || die "BLOOD_BROWSER_URL requires BLOOD_BROWSER_SHA256 so the download can be verified"
  verify_sha256 "$TMP_BIN" "$EXPECTED_SHA" "blood-browser"
  if file "$TMP_BIN" 2>/dev/null | grep -q gzip; then
    gunzip -c "$TMP_BIN" > "$TMP_BIN.unpacked" && mv "$TMP_BIN.unpacked" "$TMP_BIN"
  fi
  mv "$TMP_BIN" "$ENGINE_DEST"
  chmod +x "$ENGINE_DEST"
  ok "blood-browser installed at $ENGINE_DEST"
else
  ENGINE_ASSET=""
  ENGINE_SHA=""
  case "${OS}-${ARCH}" in
    darwin-arm64) ENGINE_ASSET="blood-browser-macos-arm64.gz"; ENGINE_SHA="$SHA256_BLOOD_BROWSER_DARWIN_ARM64" ;;
    linux-x64)    ENGINE_ASSET="blood-browser-linux-x64.gz";    ENGINE_SHA="$SHA256_BLOOD_BROWSER_LINUX_X64" ;;
    linux-arm64)  ENGINE_ASSET="blood-browser-linux-arm64.gz";  ENGINE_SHA="$SHA256_BLOOD_BROWSER_LINUX_ARM64" ;;
    windows-x64)  ENGINE_ASSET="blood-browser-windows-x64.exe"; ENGINE_SHA="$SHA256_BLOOD_BROWSER_WINDOWS_X64" ;;
  esac
  [ -n "$ENGINE_ASSET" ] || die "no prebuilt blood-browser ${ENGINE_PINNED} for ${OS}-${ARCH}.
  Provide one explicitly:
    1) BLOOD_BROWSER_BIN=/path/to/blood-browser ./install.sh
    2) BLOOD_BROWSER_URL=<url> BLOOD_BROWSER_SHA256=<sha256> ./install.sh"
  TMP_DIR="$(mktemp -d)"
  curl -fsSL -o "$TMP_DIR/$ENGINE_ASSET" "${ENGINE_RELEASE_BASE}/${ENGINE_ASSET}" \
    || die "could not download $ENGINE_ASSET from $ENGINE_RELEASE_BASE"
  verify_sha256 "$TMP_DIR/$ENGINE_ASSET" "$ENGINE_SHA" "$ENGINE_ASSET"
  if printf '%s' "$ENGINE_ASSET" | grep -q '\.gz$'; then
    gunzip -c "$TMP_DIR/$ENGINE_ASSET" > "$ENGINE_DEST"
  else
    cp "$TMP_DIR/$ENGINE_ASSET" "$ENGINE_DEST"
  fi
  rm -rf "$TMP_DIR"
  chmod +x "$ENGINE_DEST"
  ok "blood-browser ${ENGINE_PINNED} downloaded and installed at $ENGINE_DEST"
fi

# --- 2. CLI + templates + references ----------------------------------------
step "Installing blood-pdf ${VERSION}"
cp "$SRC_DIR/blood-pdf" "$BIN_DIR/blood-pdf"
chmod +x "$BIN_DIR/blood-pdf"
if [ "$OS" = windows ]; then
  # Native Windows terminals cannot execute the extensionless shebang
  # script directly: add .cmd/.ps1 launchers that invoke it via py/python
  # (same layout the SKILL.md PowerShell setup creates).
  if [ -f "$SRC_DIR/blood-pdf.cmd" ]; then
    cp "$SRC_DIR/blood-pdf.cmd" "$BIN_DIR/blood-pdf.cmd"
    cp "$SRC_DIR/blood-pdf.ps1" "$BIN_DIR/blood-pdf.ps1"
  else
    printf '@echo off\r\nwhere py >nul 2>nul\r\nif not errorlevel 1 goto pylaunch\r\npython "%%~dp0blood-pdf" %%*\r\nexit /b %%ERRORLEVEL%%\r\n:pylaunch\r\npy -3 "%%~dp0blood-pdf" %%*\r\nexit /b %%ERRORLEVEL%%\r\n' > "$BIN_DIR/blood-pdf.cmd"
  fi
  ok "windows launchers installed at $BIN_DIR/blood-pdf.cmd (calls the blood-pdf script via py/python)"
fi
rm -rf "$SHARE_DIR/templates" "$SHARE_DIR/examples" "$SHARE_DIR/gallery" "$SHARE_DIR/references"
mkdir -p "$SHARE_DIR/templates"
cp -R "$SRC_DIR/templates/." "$SHARE_DIR/templates/"
for extra in examples gallery references; do
  if [ -d "$SRC_DIR/$extra" ]; then
    cp -R "$SRC_DIR/$extra" "$SHARE_DIR/$extra"
  fi
done
[ -f "$SRC_DIR/SKILL.md" ] && cp "$SRC_DIR/SKILL.md" "$SHARE_DIR/SKILL.md"
ok "CLI installed at $BIN_DIR/blood-pdf"
ok "templates installed at $SHARE_DIR/templates"
[ -d "$SHARE_DIR/examples" ] && ok "examples installed at $SHARE_DIR/examples"

# --- 2b. register the skill with detected agents ----------------------------
skill_roots="$(skill_dirs)"
if [ -n "$skill_roots" ] && [ -f "$SHARE_DIR/SKILL.md" ] && [ -d "$SHARE_DIR/references" ] && [ -d "$SHARE_DIR/gallery" ]; then
  step "Registering the blood-pdf skill"
  printf '%s\n' "$skill_roots" | while IFS= read -r root; do
    register_skill "$root"
  done
else
  warn "no agent skills directory detected (~/.claude, ~/.config/opencode, ~/.codex, ~/.agents) — the skill was not registered; see README (As an agent skill) to register it manually"
fi

# --- 3. PATH ----------------------------------------------------------------
ensure_path

# --- 4. smoke test ------------------------------------------------------------
step "Smoke test"
# A stale BLOOD_BROWSER_BIN in the inherited environment must not poison the
# doctor check: point it at the binary we just verified/installed, or unset it
# so the CLI falls back to PATH.
if [ -f "$ENGINE_DEST" ]; then
  export BLOOD_BROWSER_BIN="$ENGINE_DEST"
else
  unset BLOOD_BROWSER_BIN
fi
if "$BIN_DIR/blood-pdf" doctor; then
  step "Done"
  EXAMPLES="$SHARE_DIR/examples"
  [ -d "$EXAMPLES" ] || EXAMPLES="examples"
  cat <<EOF
blood-pdf ${VERSION} is ready:
  blood-pdf render invoice --data $EXAMPLES/invoice.json -o invoice.pdf
  blood-pdf templates
  blood-pdf doctor
Docs and design references: $SHARE_DIR/SKILL.md
EOF
else
  die "smoke test failed — inspect the doctor output above before using blood-pdf"
fi

[ -n "$WORK_TMP" ] && rm -rf "$WORK_TMP"
exit 0
