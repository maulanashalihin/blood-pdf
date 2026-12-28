#!/usr/bin/env python3
"""Build an isolated template-engine benchmark binary from src/main.blood.

Copies the CLI source into a throwaway Blood package, renames its `main`
to `cli_main_unused`, and adds a bench main that renders all 13 shipped
templates with their example data N times in-process (no blood-browser).
Prints per-template output length + a byte checksum on the first pass so
variants can be checked for identical output, then loops.

usage: make_engine_bench.py [--src src/main.blood] [--bin /tmp/engine-bench] [--workdir /tmp/engine-bench-work]
"""
import argparse
import shutil
import subprocess
import sys
import time
from pathlib import Path

TEMPLATES = [
    "laporan", "report", "proposal", "invoice", "quotation", "surat",
    "resume", "slides", "buku", "certificate", "menu", "newsletter", "poster",
]

BENCH_BLOOD = '''
fn bench_checksum(data: [u8]) -> u64 {
    let acc: u64 = 1469598103934665603u64
    for b in data {
        acc = (acc ^ b.to_u64()).wrapping_mul(1099511628211u64)
    }
    acc
}

pub fn main() -> u8 needs { std.sys.Env, std.sys.Fs, std.sys.Stdio } fails { CliFail, std.sys.IoError, std.Malformed, std.Overflow } {
    provide { std.sys.Host } {
        let args = std.os.args()
        let iters: u64 = if args.len() > 0u64 { std.num.parse_u64(args[0].clone())? } else { 200u64 }
        let names: Vec<str> = Vec.new()
__NAMES__
        let cases: Vec<(Vec<u8>, Value)> = Vec.new()
        let only: str = if args.len() > 1u64 { args[1].clone() } else { "".clone() }
        for n in names.clone() {
            if !only.is_empty() && n != only {
                continue
            }
            let tpl = std.sys.Fs.read(std.path.join("templates".clone(), "${n}.html"))?
            let raw = std.sys.Fs.read(std.path.join("examples".clone(), "${n}.json"))?
            let root = match parse_json(raw.clone()) {
                .Some(v) => v,
                .None => Value.Null,
            }
            cases.push((tpl, root))
        }
        // correctness pass: one render each, print length + checksum
        let total_check: u64 = 0u64
        for ci in 0..cases.len() {
            let out = render_template(cases[ci].0, cases[ci].1)?
            let c = bench_checksum(out.view_of())
            total_check = total_check.wrapping_add(c)
            std.sys.Stdio.write_out("case len=${out.len()} check=${c}\\n")?
        }
        // timing passes (no checksum inside the loop)
        let total_len: u64 = 0u64
        let renders: u64 = 0u64
        for _ in 0..iters {
            for ci in 0..cases.len() {
                let out = render_template(cases[ci].0, cases[ci].1)?
                total_len = total_len.wrapping_add(bench_checksum(out.view_of()))
                renders = renders + 1u64
            }
        }
        std.sys.Stdio.write_out("renders=${renders} total_len=${total_len} cases_check=${total_check} iters=${iters}\\n")?
        0u8
    }
}
'''


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default="src/main.blood")
    ap.add_argument("--bin", default="/tmp/engine-bench")
    ap.add_argument("--workdir", default="/tmp/engine-bench-work")
    args = ap.parse_args()

    src_text = Path(args.src).read_text(encoding="utf-8")
    assert src_text.count("pub fn main()") == 1, "expected exactly one pub fn main"
    src_text = src_text.replace("pub fn main()", "pub fn cli_main_unused()", 1)

    work = Path(args.workdir)
    if work.exists():
        shutil.rmtree(work)
    (work / "src").mkdir(parents=True)
    (work / "package.blood").write_text(
        'Package {\n    name: "blood_pdf"\n    version: "0.0.0"\n'
        '    entry: "blood_pdf.bench"\n    src: "src"\n    deps: []\n'
        '    toolchain: "0.0.25"\n}\n',
        encoding="utf-8",
    )
    names_block = "\n".join(f'        names.push("{n}".clone())' for n in TEMPLATES)
    bench_code = BENCH_BLOOD.replace("__NAMES__", names_block)
    (work / "src" / "main.blood").write_text(src_text + bench_code, encoding="utf-8")
    t0 = time.perf_counter()
    r = subprocess.run(
        ["blood", "build", "--release", "-o", args.bin, "blood_pdf.main"],
        cwd=work, capture_output=True, text=True,
    )
    dt = time.perf_counter() - t0
    print(r.stdout[-2000:] if r.stdout else "", end="")
    print(r.stderr[-2000:] if r.stderr else "", file=sys.stderr, end="")
    print(f"build_seconds={dt:.3f} bin={args.bin} rc={r.returncode}")
    return r.returncode


if __name__ == "__main__":
    raise SystemExit(main())
