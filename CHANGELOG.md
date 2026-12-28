# Changelog

## 0.1.0 — 2026-12-28

First release. The foundation is the HTML-via-blood-browser approach
promoted from the `exp/html-blood-browser` research branch
(see `APPROACHES.md`).

- `blood-pdf` CLI (Python ≥3.9, stdlib only): `render`, `doctor`,
  `templates`, `version` commands
- Built-in template engine: HTML-escaped `{{dotted.path}}` substitution,
  `{{#each}}` loops with `{{@index}}`, aggregated missing-key errors
- `laporan`, `invoice`, and `surat` templates + example data in `examples/`
- `install.sh`: installs the CLI + templates and ensures the
  `blood-browser` 0.1.1 engine exists (already present, by path, or
  checksum-verified download)
- `SKILL.md`: setup and usage instructions for AI agents
- Test suite (`tests/`) with a stub engine + real-engine smoke render when available
