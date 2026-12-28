# Changelog

## 0.1.0 — 2026-12-28

Rilis pertama. Fondasi adalah pendekatan HTML via blood-browser yang
dipromosikan dari branch riset `exp/html-blood-browser` (lihat `APPROACHES.md`).

- CLI `blood-pdf` (Python ≥3.9, stdlib saja): perintah `render`, `doctor`,
  `templates`, `version`
- Template engine bawaan: substitusi `{{dotted.path}}` ter-escape HTML,
  loop `{{#each}}` dengan `{{@index}}`, error missing-key terdaftar sekaligus
- Template `laporan`, `invoice`, `surat` + data contoh di `examples/`
- `install.sh`: memasang CLI + templates dan memastikan engine
  `blood-browser` 0.1.1 ada (lokal, dari PATH, atau unduhan terverifikasi checksum)
- `SKILL.md`: petunjuk setup & pemakaian untuk AI agent
- Test suite (`tests/`) dengan stub engine + smoke render engine asli bila tersedia
