# Research: natural-Blood template engine vs current mustache-lite interpreter

Branch: `exp/natural-blood-templates` (research only — do not merge without
an explicit promotion decision). Base: `main` @ `9d734de`.

## Question

Should the template layer switch from the current runtime interpreter to
"natural Blood" constructs (native `for`/`if`/`match`, `"${…}"` string
interpolation, stdlib builders), or stay as-is? If switch: is there a
measured improvement, and at what cost?

## Variants measured

- **A — current (baseline, `main`):** hand-rolled byte interpreter in
  `src/main.blood` (`render_segment`/`substitute_vars`, manual `while`
  loops, `Vec<u8>` + `append_str`/`append_bytes` helpers). Templates are
  HTML files + JSON data interpreted at runtime.
- **B — natural Blood, same semantics:** interpreter internals rewritten
  idiomatically — `std.bytes.Bytes` builder (`push_str`/`push_bytes`/
  `into_vec`), `std.bytes.find` sentinel scan, `for 0..n` ranges,
  `if x is .Obj(_)` / `let … else` guards, `str.replace` escaping,
  `push_i64` for `@index`. Template syntax/semantics unchanged.
- **B2 — B + borrow-walking lookups:** variable resolution walks
  `view Value` (`obj_field_view(v: view Value, …) -> Option<view Value>
  from { v }`) and clones only the final scalar string, instead of
  cloning whole subtrees per lookup (baseline clones the entire root
  JSON tree for every root-fallback variable inside a loop). Segment
  bodies are passed as `[u8]` views instead of copied `Vec<u8>`s.
  (One ownership lesson along the way: a recursive borrow-walk was
  refused — `view_escapes`/`LenderKilled`; the iterative view variable
  plus a `from { v }` helper is the shape the compiler accepts.)
- **C — templates-as-Blood-code (codegen):** a transpiler
  (`codegen_prototype.py`) turns a template into a Blood program:
  typed structs inferred from the example JSON (`@derive(std.Json)`),
  native `for item in data.items { … }` loops, `"${…}"` interpolation,
  escaping via one `esc()` helper. Prototyped on `invoice` (simple)
  and `laporan` (10 `{{#each}}` blocks incl. nested, ~50 fields).

## Method

- Engine-only benchmark harness (`make_engine_bench.py`): the CLI source
  compiled into a throwaway package whose `main` renders all 13 shipped
  templates with their example data in-process (no blood-browser
  process). Timing loops consume an FNV checksum of every output byte
  (materialized — no length-only dead-code elimination). Median of 3
  runs; A/B interleaved. Per-template runs via an `only` filter.
- Parity: `--keep-html` output of all 13 templates byte-compared vs
  baseline; `blood test` (8 tests incl. escaping, nested each,
  missing-keys-together); adversarial checks (script-tag data,
  wrong-type data, missing keys).
- Compile cost: `blood build --release` wall time, cold
  (`BLOOD_OBJ_CACHE=0`) and warm, in throwaway dirs.

## Results — engine layer (render_template only, ms per render, median)

| Workload | A baseline | B natural | B2 borrow | C codegen |
|---|---|---|---|---|
| `invoice` | 0.123 | 0.090 (−27%) | 0.050 (−59%) | 0.010 (12× vs A) |
| `laporan` | 2.576 | 2.352 (−9%) | 1.981 (−23%) | 0.027 (95× vs A) |
| 13-template aggregate (avg) | 0.406 | 0.351 (−14%) | 0.275 (−32%) | per-template binaries |

Checksums identical across A/B/B2 (and C per template): output bytes
are the same; only speed differs. Full render (incl. blood-browser) is
warm 0.023–0.028 s, so the engine layer is ~1.6% of end-to-end time on
average and ~9% for `laporan`. Even B2's −32% engine gain is worth
≈0.13 ms average / ≈0.6 ms worst-case per document end-to-end.

## Results — compile cost, size, complexity

| Variant | Cold build | Binary | Engine-section code lines |
|---|---|---|---|
| A CLI (1123 lines total) | 1.13 s | 606 KB | 251 |
| B CLI | 1.04 s | 623 KB | 250 (file −40 lines) |
| B2 CLI | 1.11 s | 622 KB | 303 (old `lookup_path` kept for `#each`) |
| C per template (`invoice`/`laporan`) | 0.75 s / 0.56 s | 311 KB / 376 KB each | 150 / 329 generated lines |

## Correctness / generality findings

- **A, B, B2: 13/13 templates byte-identical**, tests 8/8, escaping
  holds, missing keys still reported together
  (`missing data for placeholder: footnote, invoice.total`, exit 2).
  Arbitrary user HTML+JSON still works: nested each, `{{.}}`,
  `{{@index}}`, root fallback, raw JSON numbers rendered as-is.
- **C: byte-identical on the happy path** and escaping-safe, but the
  typed decode is brittle in ways the interpreter is not:
  - Example data has `kpis[].spark` as **strings** (`"13"`); feeding
    JSON numbers (`7`) — which baseline renders fine — makes C die
    with opaque `blood failure: std.json.Bad`.
  - Missing keys likewise collapse to one opaque `std.json.Bad`
    instead of the baseline's complete, named list.
  - Schema is inferred from *one* example: any field/type not present
    there is a generator error; every new user template would need
    transpile + compile (0.6–0.8 s cold) — inside a 0.025 s/render
    product budget that is ~30× over. Precompiling at install needs
    the Blood toolchain on the user's machine (≈9 s for 13 templates)
    and ships 13 binaries instead of 1, ending the drop-in
    "any HTML file + any JSON" model.
- **B/B2 keep every product property of A** (one binary, no toolchain
  at runtime, same template syntax). B is a wash on size/LOC; B2's
  gain comes from borrow-walking, at +52 code lines unless the
  `#each` path resolution is also consolidated onto views (its
  elements still clone into the context chain per item).

## Recommendation

1. **Keep the current template syntax and interpreter semantics (A's
   contract).** No codegen (C) for the shipped product: its 12–95×
   engine-layer speed is real but buys ≤2.5 ms on the heaviest
   template while breaking generality, error quality, and the
   no-toolchain distribution model. C remains a possible future
   "precompiled template pack" experiment only if the product ever
   ships maintainer-built templates exclusively.
2. **B2's borrow-walk is the only measured interpreter improvement
   worth considering** (−32% engine layer, byte-identical output).
   End-to-end it is ≤2.4% on the slowest template and ~0.5% average —
   below the threshold where churn risk pays. Adopt only opportunistically
   (e.g. bundled with a future `#each` consolidation), not as a
   standalone switch.
3. Natural-Blood idioms (B) are safe and marginally faster but change
   nothing measurable end-to-end; taking them is a style call, not a
   performance one.

## Decision log

- 2026-12-28 — Branch created; done criteria frozen (parity, engine
  speed, compile cost, complexity, generality). Baseline measured
  first (agg 0.406 ms/render), then B, then C (`invoice` + `laporan`),
  then B2 borrow hypothesis. Recommendation above after numbers.
  `src/main.blood` on this branch currently holds B2. A and B sources
  are kept at `variants/baseline.main.blood` (= `main`'s file) and
  `variants/naturalB.main.blood`. Not merged; `main` untouched.
