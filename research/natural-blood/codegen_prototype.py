#!/usr/bin/env python3
"""Prototype C: transpile a mustache-lite HTML template into a Blood program.

Generated program (per template):
  - typed structs inferred from the example JSON (@derive(std.Json))
  - render(Root) -> Bytes using native for-loops and "${...}" interpolation
  - main reads a JSON data file, decodes, renders HTML to stdout;
    `bench <iters> <data.json>` loops render in-process.

usage: codegen_prototype.py <template.html> <example.json> <outdir>
Research only: schema comes from ONE example; see FINDINGS.md.
"""
import json
import re
import sys
from pathlib import Path

TOKEN_RE = re.compile(r"\{\{(.*?)\}\}", re.DOTALL)
IDENT_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def parse_template(text):
    """Return node tree: ('text', s) | ('var', path) | ('each', path, children)."""
    root = []
    stack = [root]
    pos = 0
    for m in TOKEN_RE.finditer(text):
        if m.start() > pos:
            stack[-1].append(("text", text[pos:m.start()]))
        inner = m.group(1).strip()
        if inner.startswith("#each "):
            node = ("each", inner[6:].strip(), [])
            stack[-1].append(node)
            stack.append(node[2])
        elif inner == "/each":
            if len(stack) == 1:
                raise SystemExit("unbalanced {{/each}}")
            stack.pop()
        elif inner.startswith("#") or inner.startswith("/"):
            raise SystemExit(f"unsupported token {{{{{inner}}}}}")
        else:
            stack[-1].append(("var", inner))
        pos = m.end()
    if pos < len(text):
        stack[-1].append(("text", text[pos:]))
    if len(stack) != 1:
        raise SystemExit("unclosed {{#each}}")
    return root


def blood_str_literal(s):
    # $$ is a literal dollar in Blood strings; escape every $ first.
    return json.dumps(s.replace("$", "$$"), ensure_ascii=False)


class Schema:
    def __init__(self):
        self.structs = {}  # path -> (name, [(field, blood_type)])
        self.by_name = {}  # name -> path

    def struct_name(self, path):
        parts = [p for p in path.replace("[]", "").split(".") if p]
        last = parts[-1] if parts else "root"
        if path.endswith("[]") and last.endswith("s"):
            last = last[:-1]
        name = "".join(w.capitalize() for w in re.split(r"[^A-Za-z0-9]", last) if w)
        if path == "":
            name = "Root"
        if name in self.by_name and self.by_name[name] != path:
            name = name + "Obj"
        return name

    def register(self, path, value):
        name = self.struct_name(path)
        if path in self.structs:
            return name
        fields = []
        self.structs[path] = (name, fields)
        self.by_name[name] = path
        for k, v in value.items():
            if not IDENT_RE.match(k):
                raise SystemExit(f"JSON key {k!r} is not a Blood identifier (path {path})")
            fields.append((k, self.type_of(f"{path}.{k}" if path else k, v)))
        return name

    def type_of(self, path, value):
        if isinstance(value, dict):
            return self.register(path, value)
        if isinstance(value, list):
            if not value:
                return "Vec<str>"
            return f"Vec<{self.type_of(path + '[]', value[0])}>"
        if isinstance(value, bool):
            return "bool"
        if isinstance(value, int):
            return "i64" if value < 0 else "u64"
        if isinstance(value, float):
            return "f64"
        return "str"  # str, null (lossy)


def resolve(path, stack):
    """stack: [(expr, example_value)] root first. Return (blood_expr, value) or (None, None)."""
    if path == ".":
        expr, val = stack[-1]
        return expr, val
    segs = path.split(".")
    for expr, val in reversed(stack):
        if isinstance(val, dict) and segs[0] in val:
            cur, v = expr, val
            ok = True
            for s in segs:
                if isinstance(v, dict) and s in v:
                    cur = f"{cur}.{s}"
                    v = v[s]
                else:
                    ok = False
                    break
            if ok:
                return cur, v
    return None, None


def emit_nodes(nodes, stack, example, lines, depth, counter):
    indent = "    " * depth
    for node in nodes:
        kind = node[0]
        if kind == "text":
            if node[1]:
                lines.append(f"{indent}out.push_str({blood_str_literal(node[1])})")
        elif kind == "var":
            path = node[1]
            if path == "@index":
                lines.append(f"{indent}out.push_u64(idx{counter['depth'] - 1})")
                continue
            expr, val = resolve(path, stack)
            if expr is None:
                raise SystemExit(f"unresolved path {{{{{path}}}}} (not in example schema)")
            if isinstance(val, str):
                lines.append(f"{indent}out.push_str(esc({expr}))")
            elif isinstance(val, (int, float, bool)):
                lines.append(f'{indent}out.push_str(esc("${{{expr}}}"))')
            else:
                lines.append(f"{indent}// {{{{{path}}}}} is {type(val).__name__}: baseline emits empty")
        else:
            path, children = node[1], node[2]
            expr, val = resolve(path, stack)
            if expr is None or not isinstance(val, list):
                raise SystemExit(f"#each path {path!r} does not resolve to a list in the example")
            d = counter["depth"]
            counter["depth"] += 1
            elem = val[0] if val else ""
            lines.append(f"{indent}let idx{d}: u64 = 0u64")
            lines.append(f"{indent}for item{d} in {expr} {{")
            lines.append(f"{indent}    idx{d} = idx{d} + 1u64")
            emit_nodes(children, stack + [(f"item{d}", elem)], example,
                       lines, depth + 1, counter)
            lines.append(f"{indent}}}")
            counter["depth"] -= 1


def generate(template_name, tpl_path, json_path, outdir):
    text = Path(tpl_path).read_text(encoding="utf-8")
    example = json.loads(Path(json_path).read_text(encoding="utf-8"))
    if not isinstance(example, dict):
        raise SystemExit("example root must be an object")
    nodes = parse_template(text)
    schema = Schema()
    schema.register("", example)
    body = []
    emit_nodes(nodes, [("data", example)], example, body, 1, {"depth": 0})

    ns = "gen_" + re.sub(r"[^A-Za-z0-9]", "_", template_name)
    out = []
    out.append(f"/// GENERATED by codegen_prototype.py from {tpl_path} — research prototype, do not ship.")
    out.append(f"namespace {ns}")
    out.append("")
    for path, (name, fields) in schema.structs.items():
        out.append(f"@derive(std.Json) pub struct {name} {{")
        for fname, ftype in fields:
            out.append(f"    {fname}: {ftype},")
        out.append("}")
        out.append("")
    out.append("fn esc(s: str) -> str {")
    out.append('    s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("\\"", "&quot;").replace("\'", "&#x27;")')
    out.append("}")
    out.append("")
    out.append("fn bench_checksum(data: [u8]) -> u64 {")
    out.append("    let acc: u64 = 1469598103934665603u64")
    out.append("    for b in data {")
    out.append("        acc = (acc ^ b.to_u64()).wrapping_mul(1099511628211u64)")
    out.append("    }")
    out.append("    acc")
    out.append("}")
    out.append("")
    out.append("fn render(data: Root) -> std.bytes.Bytes {")
    out.append("    let out = std.bytes.Bytes.with_capacity(16384)")
    out.extend(body)
    out.append("    out")
    out.append("}")
    out.append("")
    out.append("pub fn main() -> u8 needs { std.sys.Env, std.sys.Fs, std.sys.Stdio } fails { std.sys.IoError, std.Malformed, std.json.Bad, std.Overflow } {")
    out.append("    provide { std.sys.Host } {")
    out.append("        let args = std.os.args()")
    out.append('        if args.len() > 0u64 && args[0] == "bench" {')
    out.append("            let iters: u64 = std.num.parse_u64(args[1].clone())?")
    out.append("            let data = render_input(args[2].clone())?")
    out.append("            let total: u64 = 0u64")
    out.append("            for _ in 0..iters {")
    out.append("                total = total.wrapping_add(bench_checksum(render(data).view_of()))")
    out.append("            }")
    out.append('            std.sys.Stdio.write_out("bench renders=${iters} total_check=${total}\\n")?')
    out.append("            return 0u8")
    out.append("        }")
    out.append("        let data = render_input(args[0].clone())?")
    out.append("        std.sys.Stdio.write_out(render(data))?")
    out.append("        0u8")
    out.append("    }")
    out.append("}")
    out.append("")
    out.append("fn render_input(path: str) -> Root needs { std.sys.Fs } fails { std.sys.IoError, std.Malformed, std.json.Bad } {")
    out.append("    let text = std.sys.Fs.read_text(path)?")
    out.append("    std.json.decode<Root>(text)?")
    out.append("}")
    out.append("")

    outdir = Path(outdir)
    (outdir / "src").mkdir(parents=True, exist_ok=True)
    (outdir / "src" / "main.blood").write_text("\n".join(out), encoding="utf-8")
    (outdir / "package.blood").write_text(
        f'Package {{\n    name: "{ns}"\n    version: "0.0.0"\n'
        f'    entry: "{ns}.main"\n    src: "src"\n    deps: []\n'
        f'    toolchain: "0.0.25"\n}}\n',
        encoding="utf-8",
    )
    print(f"generated {outdir}/src/main.blood ({len(out)} lines)")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit("usage: codegen_prototype.py <template> <example.json> <outdir>")
    name = Path(sys.argv[1]).stem
    generate(name, sys.argv[1], sys.argv[2], sys.argv[3])
