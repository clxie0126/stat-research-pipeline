# Lean Project Layout

New projects (`init_lean_project.py`) pin:

```text
leanprover/lean4:v4.35.0
mathlib rev = v4.35.0
StatLean rev = b972a0814e305fc132179660e3b2f9f1bfaf5b92
```

The StatLean commit is the 2026-11-19 pin in `assets/v435-pin.json`. Do not float `main`. Existing papers keep `leanprover/lean4:v4.24.0` and mathlib `v4.24.0`. Do not retarget them.

Quantizer import on v4.35: `module`, then `Mathlib.Algebra.Order.Floor.Ring` and `Mathlib.Algebra.Order.Archimedean.Real.Basic`. v4.24 projects keep `Mathlib.Data.Real.Archimedean` (not `Mathlib.Data.Int.Floor`).

A StatLean import is a cited lemma when its hypotheses match. It does not discharge a local `THM-*` and it does not close the fact graph.

## Files `init_lean_project.py` writes

| Path | Role |
|---|---|
| `lean-toolchain` | Elan pin |
| `lakefile.toml` | Package, mathlib require, StatLean require |
| `lake-manifest.json` | Locked revisions copied from `lake-manifest.v435.json` |
| `.gitignore` | `.lake/` |
| `<Package>.lean` | Root importer |
| `<Package>/Quantizer.lean` | Channel maps (ND/SD) |
| `README.md` | How to build |
| `.lake/packages` | Directory junction chosen by `lean-toolchain` |

`lean-toolchain` selects the shared checkout. `v4.24` links to `<repo>/lean_packages/`. `v4.35` links to `<repo>/lean_packages_v435/` (mathlib `v4.35.0`, StatLean at the pin above, and their Lake dependencies). `init_lean_project.py` only creates the link. Do not clone another copy under the project.

Each project keeps only `theory/lean/.lake/build`: that package's build outputs and the Lean incremental cache. Dependency sources and the shared mathlib build cache stay in the selected tree.

Do not commit `.lake/`, `lean_packages/`, or `lean_packages_v435/`. `lake-manifest.json` records the pinned revisions and may be committed. Do not run `lake update` in a project; it rewrites that shared checkout for every project on the same toolchain. Populate a missing v4.35 tree with `bootstrap_v435.py`, which updates only `<repo>/_bootstrap_v435`.

## Naming

| Informal | Lean |
|---|---|
| `M0-qd` | `M0Qd` |
| `LEM-Q1` | `lemQ1_*` plus `/-- obligation: LEM-Q1 --/` |
| `THM-M1` | `thmM1_*` plus `/-- obligation: THM-M1 --/` |

Package name defaults to `QuantEL` for `quantization-EL`; override with `--package`.

## First build

From `theory/lean/`, after `init_lean_project.py` has linked `.lake/packages` to the tree for that `lean-toolchain`:

```bash
lake build
```

`lake exe cache get` is only for a missing shared mathlib build cache. It writes into `<tree>/mathlib/.lake/build`, not into the project. Run it once per shared tree, not once per project. Without that cache, mathlib compiles from source (hours). The v4.35 cache is fetched by `bootstrap_v435.py`.
