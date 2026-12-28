"""Tests for the blood-pdf CLI: template engine, stub-engine integration,
and a real-engine smoke render (skipped when blood-browser is absent)."""
import importlib.machinery
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CLI = ROOT / "blood-pdf"


def load_cli():
    loader = importlib.machinery.SourceFileLoader("blood_pdf_cli", str(CLI))
    spec = importlib.util.spec_from_loader("blood_pdf_cli", loader)
    mod = importlib.util.module_from_spec(spec)
    loader.exec_module(mod)
    return mod


cli = load_cli()


class TemplateEngineTests(unittest.TestCase):
    def test_substitution_and_escaping(self):
        out = cli.render_template("<p>{{user.name}}</p>", {"user": {"name": "<script>alert(1)</script>"}})
        self.assertEqual(out, "<p>&lt;script&gt;alert(1)&lt;/script&gt;</p>")

    def test_each_loop_and_index(self):
        tpl = "{{#each items}}<li>{{@index}}. {{description}} — {{amount}}</li>{{/each}}"
        data = {"items": [{"description": "A", "amount": "100"}, {"description": "B", "amount": "200"}]}
        out = cli.render_template(tpl, data)
        self.assertIn("<li>1. A — 100</li>", out)
        self.assertIn("<li>2. B — 200</li>", out)

    def test_each_scalar_items(self):
        out = cli.render_template("{{#each body}}<p>{{.}}</p>{{/each}}", {"body": ["satu", "dua"]})
        self.assertEqual(out, "<p>satu</p><p>dua</p>")

    def test_each_falls_back_to_root(self):
        tpl = "{{#each items}}{{company}}:{{label}};{{/each}}"
        data = {"company": "ACME", "items": [{"label": "x"}]}
        self.assertEqual(cli.render_template(tpl, data), "ACME:x;")

    def test_nested_each_loops(self):
        tpl = ("{{#each slides}}<h1>{{heading}}</h1>"
               "{{#each bullets}}<p>{{@index}}. {{.}}</p>{{/each}}|{{company}};{{/each}}")
        data = {"company": "ACME", "slides": [
            {"heading": "S1", "bullets": ["a", "b"]},
            {"heading": "S2", "bullets": ["c"]},
        ]}
        out = cli.render_template(tpl, data)
        self.assertIn("<h1>S1</h1><p>1. a</p><p>2. b</p>|ACME;", out)
        self.assertIn("<h1>S2</h1><p>1. c</p>|ACME;", out)

    def test_paper_hint(self):
        self.assertEqual(cli.paper_hint("<!-- blood-pdf:paper 338.7mm 190.5mm -->"), "338.7mm 190.5mm")
        self.assertEqual(cli.paper_hint("<!-- blood-pdf:paper A5 -->"), "A5")
        self.assertIsNone(cli.paper_hint("<html>tanpa hint</html>"))

    def test_missing_keys_reported_together(self):
        with self.assertRaises(cli.UserError) as ctx:
            cli.render_template("{{a.b}} {{c}} {{#each items}}{{x}}{{/each}}", {"items": [{}]})
        msg = str(ctx.exception)
        for key in ("a.b", "c", "x"):
            self.assertIn(key, msg)


STUB = r"""#!/usr/bin/env python3
import os, sys
from pathlib import Path
args = sys.argv[1:]
out = args[args.index("-o") + 1]
src = args[-1]
if src.startswith("file://"):
    src = src[len("file://"):]
capture = os.environ.get("STUB_CAPTURE")
if capture:
    Path(capture).write_text(Path(src).read_text(encoding="utf-8"), encoding="utf-8")
Path(out).write_bytes(b"%PDF-1.7\n% stub engine\n")
print("stub ok")
"""


class StubEngineTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="blood-pdf-test-"))
        self.stub = self.tmp / "blood-browser"
        self.stub.write_text(STUB, encoding="utf-8")
        self.stub.chmod(0o755)
        self.env = {**os.environ, "BLOOD_BROWSER_BIN": str(self.stub)}

    def run_cli(self, *argv):
        return subprocess.run([sys.executable, str(CLI), *argv],
                              capture_output=True, text=True, env=self.env, cwd=str(ROOT))

    def test_render_invoice_with_stub(self):
        capture = self.tmp / "capture.html"
        self.env["STUB_CAPTURE"] = str(capture)
        out = self.tmp / "invoice.pdf"
        r = self.run_cli("render", "invoice", "--data", "examples/invoice.json", "-o", str(out))
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertTrue(out.read_bytes().startswith(b"%PDF"))
        rendered = capture.read_text(encoding="utf-8")
        self.assertIn("INV/2026/0128", rendered)
        self.assertIn("Cloud &amp; Data subscription", rendered)  # & is escaped, not raw
        self.assertNotIn("{{", rendered)

    def test_missing_data_key_fails_cleanly(self):
        data = self.tmp / "bad.json"
        data.write_text(json.dumps({"company": {"name": "X"}}), encoding="utf-8")
        out = self.tmp / "x.pdf"
        r = self.run_cli("render", "invoice", "--data", str(data), "-o", str(out))
        self.assertEqual(r.returncode, 2)
        self.assertIn("missing data for placeholder", r.stderr)
        self.assertFalse(out.exists())

    def test_templates_lists_descriptions(self):
        r = self.run_cli("templates")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        low = r.stdout.lower()
        self.assertIn("laporan", low)
        self.assertIn("financial report", low)
        self.assertIn("invoice", low)
        self.assertIn("formal letter", low)

    def test_doctor_with_stub(self):
        r = self.run_cli("doctor")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertIn("PASS smoke render", r.stdout)


class RepositoryConsistencyTests(unittest.TestCase):
    EXPECTED_TEMPLATES = {
        "laporan", "report", "proposal", "invoice", "quotation", "surat",
        "resume", "slides", "buku", "certificate", "menu", "newsletter",
        "poster",
    }

    def test_every_template_has_example_gallery_and_index_entry(self):
        names = {p.stem for p in (ROOT / "templates").glob("*.html")}
        self.assertEqual(names, self.EXPECTED_TEMPLATES)
        index = (ROOT / "examples" / "INDEX.md").read_text(encoding="utf-8")
        for name in sorted(names):
            for rel in ("examples/%s.json" % name, "examples/%s.pdf" % name,
                        "gallery/%s.png" % name):
                self.assertTrue((ROOT / rel).is_file(), rel)
            self.assertIn("`%s`" % name, index)
        self.assertTrue((ROOT / "gallery" / "overview.png").is_file())
        for ref in ("craft.md", "review.md", "engine-limits.md",
                    "document-types.md", "techniques/INDEX.md"):
            self.assertTrue((ROOT / "references" / ref).is_file(), ref)
        for brand in ("logo.svg", "logo-dark.svg", "logo.png", "logo-dark.png",
                      "mark.svg", "mark-dark.png", "wordmark.svg",
                      "wordmark-dark.svg", "banner.png", "readme-light.png",
                      "readme-dark.png", "README.md"):
            self.assertTrue((ROOT / "brand" / brand).is_file(), brand)

    def test_plugin_skill_bundle_is_synced(self):
        root = ROOT / "plugins" / "blood-pdf" / "skills" / "blood-pdf"
        self.assertEqual((ROOT / "SKILL.md").read_bytes(),
                         (root / "SKILL.md").read_bytes())
        self.assertEqual((ROOT / "examples" / "INDEX.md").read_bytes(),
                         (root / "examples" / "INDEX.md").read_bytes())
        for folder in ("references", "gallery"):
            src = sorted(p.relative_to(ROOT / folder) for p in (ROOT / folder).rglob("*") if p.is_file())
            dst = sorted(p.relative_to(root / folder) for p in (root / folder).rglob("*") if p.is_file())
            self.assertEqual(src, dst, folder)
            for rel in src:
                self.assertEqual((ROOT / folder / rel).read_bytes(),
                                 (root / folder / rel).read_bytes(), str(rel))

    def test_windows_launchers_exist(self):
        cmd = (ROOT / "blood-pdf.cmd").read_text(encoding="utf-8")
        ps1 = (ROOT / "blood-pdf.ps1").read_text(encoding="utf-8")
        # Both launchers dispatch to the extensionless blood-pdf script beside them, preferring
        # the py launcher and falling back to python, preserving exit code.
        self.assertIn('"%~dp0blood-pdf"', cmd)
        self.assertNotIn("blood-pdf.py", cmd + ps1)
        self.assertIn("py -3", cmd)
        self.assertIn("errorlevel", cmd)
        self.assertIn('"$PSScriptRoot\\blood-pdf"', ps1)
        self.assertIn("LASTEXITCODE", ps1)

    def test_version_is_consistent(self):
        version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
        self.assertRegex(version, r"^\d+\.\d+\.\d+$")
        self.assertIn('VERSION = "%s"' % version,
                      (ROOT / "blood-pdf").read_text(encoding="utf-8"))
        self.assertIn(":-%s}" % version,
                      (ROOT / "install.sh").read_text(encoding="utf-8"))
        self.assertIn("v%s/SKILL.md" % version,
                      (ROOT / "README.md").read_text(encoding="utf-8"))
        self.assertIn("releases/download/v%s" % version,
                      (ROOT / "SKILL.md").read_text(encoding="utf-8"))
        plugin = json.loads((ROOT / "plugins" / "blood-pdf" / ".claude-plugin" /
                             "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(plugin["version"], version)

    def test_readme_banner_has_light_and_dark_variants(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn('media="(prefers-color-scheme: dark)"', readme)
        self.assertIn("brand/readme-dark.png", readme)
        self.assertIn("brand/readme-light.png", readme)


@unittest.skipUnless(shutil.which("blood-browser"), "blood-browser not installed")
class RealEngineSmokeTests(unittest.TestCase):
    # template -> expected MediaBox width in points (paper sizes per AGENTS.md)
    EXPECTED_WIDTHS = {
        "laporan": 595.3,     # A4
        "report": 595.3,      # A4
        "proposal": 595.3,    # A4
        "invoice": 595.3,     # A4
        "quotation": 595.3,   # A4
        "surat": 595.3,       # A4
        "resume": 595.3,      # A4
        "slides": 960.1,      # 338.7mm 16:9
        "buku": 419.5,        # A5
        "certificate": 841.9, # A4 landscape
        "menu": 595.3,        # A4
        "newsletter": 595.3,  # A4
        "poster": 841.9,      # A3
    }
    EXPECTED_PAGES = {
        "laporan": 3, "report": 2, "proposal": 3, "invoice": 1, "quotation": 1,
        "surat": 1, "resume": 1, "slides": 3, "buku": 4, "certificate": 1,
        "menu": 1, "newsletter": 2, "poster": 1,
    }

    def test_render_all_templates(self):
        import re
        tmp = Path(tempfile.mkdtemp(prefix="blood-pdf-real-"))
        for name, width in self.EXPECTED_WIDTHS.items():
            out = tmp / (name + ".pdf")
            r = subprocess.run([sys.executable, str(CLI), "render", name,
                                "--data", str(ROOT / "examples" / (name + ".json")),
                                "-o", str(out)],
                               capture_output=True, text=True, cwd=str(ROOT))
            self.assertEqual(r.returncode, 0, "%s: %s %s" % (name, r.stdout, r.stderr))
            raw = out.read_bytes()
            self.assertTrue(raw.startswith(b"%PDF"), name)
            self.assertGreater(len(raw), 5000, name)
            m = re.search(rb"/MediaBox\s*\[([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\]", raw)
            self.assertIsNotNone(m, "%s: MediaBox not found" % name)
            actual_w = float(m.group(3)) - float(m.group(1))
            self.assertAlmostEqual(actual_w, width, delta=2.0,
                                   msg="%s: width %s != %s pt" % (name, actual_w, width))
            pages = len(re.findall(rb"/Type\s*/Page[^s]", raw))
            self.assertEqual(pages, self.EXPECTED_PAGES[name],
                             "%s: page count" % name)

    def test_laporan_fits_letter_as_well(self):
        import re
        tmp = Path(tempfile.mkdtemp(prefix="blood-pdf-letter-"))
        for name in ("laporan", "invoice", "surat"):
            out = tmp / (name + "-letter.pdf")
            r = subprocess.run([sys.executable, str(CLI), "render", name,
                                "--data", str(ROOT / "examples" / (name + ".json")),
                                "--paper", "Letter", "-o", str(out)],
                               capture_output=True, text=True, cwd=str(ROOT))
            self.assertEqual(r.returncode, 0, "%s: %s %s" % (name, r.stdout, r.stderr))
            raw = out.read_bytes()
            pages = len(re.findall(rb"/Type\s*/Page[^s]", raw))
            self.assertEqual(pages, self.EXPECTED_PAGES[name], "%s Letter pages" % name)


if __name__ == "__main__":
    unittest.main()
