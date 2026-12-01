---
name: lean-formalization
description: >
  Translate informal Markdown statistical proofs into Lean 4 + mathlib hybrid
  skeletons (full statements, proved cores where feasible, registered sorry
  elsewhere), run lake build, and emit a sorry inventory. Use after
  proof-drafting when proof-orchestra is in phase=formalize/repair, or when
  the user asks to Lean-formalize a module, inventory sorry, or check lake
  build. Does not rewrite statements, close the fact graph, open
  experiment/manuscript gates, or replace informal proofs.
---

# Lean Formalization (Hybrid)

## Core standard

- Informal Markdown in `theory/proofs/` remains the human-readable argument.
- Lean encodes **the same** obligation ids (`LEM-*`, `THM-*`); do not strengthen quantifiers, rates, or probability mode.
- Hybrid: prove algebraic/integral cores that are fillable; `sorry` the rest **with metadata**.
- Kernel errors are FAIL. A compiling file with registered `sorry` is not a complete proof.
- Do **not** set `allow_experiment_design` / `allow_manuscript_handoff` — `proof-verification` owns gates; `proof-orchestra` may write parallel `lean_status.json`.
- Do **not** close `theory/fact_graph.json` and do **not** edit `theory/statements/` to make Lean compile.

## When to run

Upstream ready when:

1. `theory/proof_obligations.json` exists and `theory-specification` is complete
2. target module has informal drafts (`draft_proved` preferred; `proof-orchestra` may have just finished `proof-drafting`)
3. user asks to formalize / `lake build` / inventory `sorry`, **or** `proof-orchestra` phase is `formalize` or `repair`

If statements are ambiguous vs the informal proof, stop and ask (`claim_change`). Never weaken `statements/` to make Lean compile.

If `lake` is missing: **stop** (`infra`). Pre-manuscript auto-continue requires Lean (`lean_if_lake_missing=halt_infra`). Do not skip this skill.

## Load references only when needed

| Need | Read |
|---|---|
| Translation rules, sorry-meta, claim lock | [formalize-protocol.md](references/formalize-protocol.md) |
| Lake project layout | [lean-project.md](references/lean-project.md) |
| Sorry inventory schema | [sorry_inventory.json](assets/templates/sorry_inventory.json) |

## Workspace layout

Default Lean root: `<workspace>/theory/lean/`

```text
theory/lean/
├── lakefile.toml
├── lean-toolchain          # pinned with mathlib tag
├── QuantEL.lean            # package root (name varies)
├── QuantEL/
│   ├── Quantizer.lean
│   └── M0Qd/*.lean
├── sorry_inventory.json    # emitted, not hand-edited
├── .gitignore              # .lake/
└── .lake/
    ├── packages/           # junction → lean_packages or lean_packages_v435
    └── build/              # this package only: build outputs and Lean cache
```

`lean-toolchain` selects the shared checkout: `v4.24` uses `<repo>/lean_packages/`, `v4.35` uses `<repo>/lean_packages_v435/`. New projects are v4.35.0 with StatLean pinned in `assets/v435-pin.json`. Do not `lake update` inside a project; that would move the shared revisions for every project on that toolchain. `check_lean_build.py` links `.lake/packages` before `lake build`. `--update` does not clone packages; it runs `lake exe cache get` only when that tree's `mathlib/.lake/build` is missing, and that cache stays in the shared tree. A missing v4.35 checkout is filled by `scripts/bootstrap_v435.py`, not by a paper project. Importing StatLean does not close a local `THM-*` or the fact graph.

## Workflow

### 1. Scaffold the Lake project if missing

```bash
python .cursor/skills/lean-formalization/scripts/init_lean_project.py \
  --workspace workspace/quantization-EL \
  --package QuantEL
```

### 2. Translate the in-scope module

When `proof-orchestra` is running, focus the current `loop_state.obligation`. `lake build` stays package-wide.

For each in-scope obligation:

1. Read the Markdown statement + informal proof steps
2. Add one Lean declaration tagged `/-- obligation: ID --/`
3. Prove the fillable core, or `sorry` with a `-- sorry-meta:` line immediately above
4. Do not invent a stronger Lean proposition than the skeleton

Repair hops: fix **kernel errors only**. Do not delete `sorry` to fake completeness. Do not edit `statements/`.

After the module's obligations are signed closed, the orchestra runs a sorry-citation scan. Only a sorry with an explicit external `citation` stays. Every other sorry is deleted from the Lean source and is not replaced by a proof.

### 3. Build

```bash
python .cursor/skills/lean-formalization/scripts/check_lean_build.py \
  --lean-root workspace/quantization-EL/theory/lean \
  --out workspace/quantization-EL/theory/lean/build_report.json
```

If Lean/elan/`lake` is missing: stop, print install notes from the script, do **not** mark build OK.

### 4. Inventory `sorry`

```bash
python .cursor/skills/lean-formalization/scripts/inventory_sorry.py \
  --workspace workspace/quantization-EL \
  --module M0-qd \
  --require-meta \
  --out workspace/quantization-EL/theory/lean/sorry_inventory.json
```

Headline = obligation ids starting with `THM-`. Support = `LEM-*` (and anything else).

## Agent behavior checklist

1. Match obligation ids to `proof_obligations.json`
2. Every `sorry` has `sorry-meta` (`obligation_id`, `reason`, `informal_step`)
3. Run build + inventory before handing back to `proof-orchestra`
4. On kernel FAIL, return the error list for a repair hop
5. Never flip readiness gates in `reports/readiness_status.json`

## Nonnegotiable boundaries

- No Isabelle/Coq in this skill.
- No silent statement changes.
- No treating `sorry` as `CLOSED-LOCAL` or as fact-graph `closed`.
- Unregistered `sorry` is an inventory FAIL (same severity as missing meta).
- Do not call `close_facts.py`. Do not rewrite `statements/`.

## Handoff matrix

| Phase output | Next |
|---|---|
| lake build OK + inventory OK | `proof-orchestra` phase=`audit` → `proof-verification` Pass5 |
| kernel errors | `proof-orchestra` phase=`repair` (this skill again) |
| statement mismatch / needs weakening | stop → user → `theory-specification` |
| informal gap (not a Lean error) | `proof-drafting` |

## Example triggers

- “把 M0-qd 形式化成 Lean”
- “proof-orchestra phase=formalize”
- “跑 lake build 并列出 sorry”
- “修复 Lean kernel 错误”
