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
        self.assertIn("Langganan Cloud &amp; Data", rendered)  # & ter-escape, bukan raw
        self.assertNotIn("{{", rendered)

    def test_missing_data_key_fails_cleanly(self):
        data = self.tmp / "bad.json"
        data.write_text(json.dumps({"company": {"name": "X"}}), encoding="utf-8")
        out = self.tmp / "x.pdf"
        r = self.run_cli("render", "invoice", "--data", str(data), "-o", str(out))
        self.assertEqual(r.returncode, 2)
        self.assertIn("data hilang", r.stderr)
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


@unittest.skipUnless(shutil.which("blood-browser"), "blood-browser tidak terpasang")
class RealEngineSmokeTests(unittest.TestCase):
    def test_render_all_templates(self):
        tmp = Path(tempfile.mkdtemp(prefix="blood-pdf-real-"))
        for name in ("laporan", "invoice", "surat"):
            out = tmp / (name + ".pdf")
            r = subprocess.run([sys.executable, str(CLI), "render", name,
                                "--data", str(ROOT / "examples" / (name + ".json")),
                                "-o", str(out)],
                               capture_output=True, text=True, cwd=str(ROOT))
            self.assertEqual(r.returncode, 0, "%s: %s %s" % (name, r.stdout, r.stderr))
            self.assertTrue(out.read_bytes().startswith(b"%PDF"), name)
            self.assertGreater(out.stat().st_size, 5000, name)


if __name__ == "__main__":
    unittest.main()
