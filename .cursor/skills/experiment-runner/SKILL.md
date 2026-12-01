---
name: experiment-runner
description: >
  Design, run, and summarize Stage-1 statistical simulation blocks that validate
  inferential theory (QQ, Type I error, local power), using the existing
  experiments/src runners. Use when the user asks to run smoke/fullish sims,
  implement DGP/quantization protocols, regenerate tables/figures, or prepare
  result summaries after proof-verification allows experiments. Does not invent
  numbers, rewrite theorems, or draft the full manuscript.
---

# Experiment Runner

## Core standard

- Experiments **validate** inferential claims; they do not create new theorems.
- Only run after `verification/status.json` allows experiment design/execution (or user explicitly overrides).
- Prefer the existing codebase under `workspace/reference-grounded/experiments/`.
- All reported numbers must come from `results/tables/` or generated summaries — never hand-waved.
- Respect stage locks (e.g. fixed \(d\), \(B=1\), OLS track, known \(\epsilon\), N1 DGP).

## When to run

Upstream ready when:

1. proof verification allows experiments (`verification/status.json` → `allow_experiment_design`), **or** user forces a diagnostic smoke run
2. Informal proofs were produced by **`proof-drafting`** (or legacy `theory/proofs/`) and audited by **`proof-verification`** — this skill does not draft proofs
3. `plans/experiment_plan.md` and/or `experiments/design/` exist
4. theory statements for level/power targets are available

A `plans/experiment_plan.md` written by `proposal-bootstrap` is **designed, not run**. Do not invent numbers from that protocol. Under `auto_continue_recommended`, if this gate is green, **run** smoke then fullish without waiting for 「继续」. If there is no Experiments section, skip. Pass criteria: [pass-criteria.md](../proposal-bootstrap/references/pass-criteria.md) P8.

## Load references only when needed

| Need | Read |
|---|---|
| Block order, locks, outputs, gates | [run-protocol.md](references/run-protocol.md) |

## Workspace layout

```text
experiments/
├── README.md
├── design/
│   ├── protocol.md
│   ├── design_matrix.json
│   ├── analysis_plan.md
│   └── implementation_spec.md
├── src/                    # runners already in repo
│   ├── run_block.py
│   ├── run_fullish.py
│   └── ...
└── results/
    ├── tables/
    ├── raw/
    └── fullish_summary.md
```

## Workflow

### 1. Confirm design locks

Read `experiments/design/protocol.md` (create/update if missing).  
Mirror proof caveats that affect DGP (e.g. S-Hom, N1 contrast for additive bias).

### 2. Smoke before fullish

```bash
python workspace/reference-grounded/experiments/src/run_block.py --list
python workspace/reference-grounded/experiments/src/run_block.py --block A_risk_sanity --smoke
```

If A is catastrophically broken, stop before interpreting B/C blocks.

### 3. Run main blocks

Typical Stage-1 order:

1. `A_risk_sanity`
2. `B0_*` null / level
3. `B1_*` local power
4. contrast / path-vs-OLS blocks

Examples:

```bash
python workspace/reference-grounded/experiments/src/run_block.py --block B0_null_grad --d 20 --reps 50 --max-configs 6
python workspace/reference-grounded/experiments/src/run_fullish.py
```

Use project README defaults for primary `d` / reps when doing fullish.

### 4. Summarize from artifacts only

Write/update:

- `experiments/results/fullish_summary.md` (or block summaries)
- point to concrete CSV / meta JSON paths
- flag mismatches vs pre-registered hypotheses (H-S1, H-S2, …)

### 5. Result gate notes

Update `verification/status.json` / `reports/readiness_status.json`:

- `experiment_smoke_passed`
- `experiment_fullish_run_complete`
- optionally `result_verification_complete` + verdict after checking tables against claims

Do not set `manuscript_writing` true here; that belongs to claim-gated manuscript handoff.

## Nonnegotiable boundaries

- Do not silently change N1 DGP or studentization rules to “make Type I look good” without recording an ISS and user approval.
- Do not paste fabricated percentages into summaries.
- Do not treat smoke configs as fullish evidence in manuscript tables.
- Do not expand into multiple-testing experiments while `DELTA-004` / related claims are blocked.

## Handoff

| Output | Next |
|---|---|
| tables + summary + caveats | result verification / manuscript handoff notes |
| failing smoke | fix `experiments/src` or design, re-run |
| confirmed inferential patterns | `manuscript-writing` (numbers only from tables) |
| proof/gate regression discovered | return to `proof-verification` / `proof-drafting` (do not invent fixes in tables) |
| review-loop `REV-*` asking for new sims | run here on the **paper root**; do not open a venue fork |
