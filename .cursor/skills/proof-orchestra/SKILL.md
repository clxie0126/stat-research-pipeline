---
name: proof-orchestra
description: >
  Orchestrate per-obligation theorem-proving hops: informal proof-drafting,
  Lean formalization, lake build, kernel-error repair, then proof-verification
  Pass5 and fact-graph close. Use after theory-specification, when the user
  asks to run proof-orchestra, formalize a module, continue a prove loop, or
  pick the next obligation. Does not write proofs, Lean, or close facts itself;
  does not expand research-orchestra into theory phases.
---

# Proof Orchestra (Draft → Lean → Audit)

## Core standard

- This skill **coordinates** `proof-drafting`, `lean-formalization`, and `proof-verification`. It does not replace them.
- One hop is **one obligation id** (`LEM-*` / `THM-*`). A module is a sequence of hops. See [obligation-hops.md](references/obligation-hops.md).
- After informal drafts, run Lean hybrid formalization (`lake build` is the package kernel check; focus the write on the current id).
- Repair budget `max_repair_rounds` is integer **1–10**; auto-continue default **5**. Repair hops fix **kernel errors only**. Lean is required on the pre-manuscript path.
- Persist state in `reports/proof/loop_state.json`. Sync `theory/fact_graph.json`. **Do not** close facts.
- Do **not** start `research-orchestra` or `venue-adaptation` from this skill. The post-review prose fork is `humanizer`, and only after the review loop has stopped cleanly.

## When to run

Start (or resume) when:

1. `theory/status.json` has `theory_specification_complete: true`, **and**
2. user asks to orchestrate proving, **or** `auto_continue_recommended` is driving the pre-manuscript run

Do **not** silently start during manuscript review–revise.

Exception: start when `research-orchestra` is in `phase=proof_breakthrough` and a contribution checkpoint (`C{n}`) or an exit audit (`E{cycle}`) names obligation ids. That handoff is requested. Run those ids on the **paper root**. When this loop stops, return to `research-orchestra` (`--mark-contribution-lean-done`); do not start a review loop from here. `returned` is allowed only when `proof-verification` has closed those ids. `needs_user`, `max_repair_rounds`, `missing_toolchain`, `inventory_fail`, and `user_abort` go back as `blocked`.

If `reports/pipeline_state.json` has `policy=auto_continue_recommended`, **do not ask** for `N`: use `max_repair_rounds=5`, log the decision, then `init_proof_loop.py`. After theory-spec, proposal-bootstrap starts this hop (informal draft **and** Lean) without a 「继续」. If `lake` is missing, **stop** (`infra`); do not skip Lean. Halt and ask only on `needs_weakening` / statement clash.

## Load references only when needed

| Need | Read |
|---|---|
| Round semantics, stop rules, ask prompt | [proof-loop.md](references/proof-loop.md) |
| Per-id hops, who may close | [obligation-hops.md](references/obligation-hops.md) |
| State schema | [loop_state.json](assets/templates/loop_state.json) |

## Workspace artifacts

```text
reports/proof/
└── loop_state.json              # module + current obligation
theory/fact_graph.json           # hashes; orchestra never writes closure=closed
theory/lean/
├── build_report.json
└── sorry_inventory.json
verification/lean_status.json     # parallel gates; may preserve informal readiness
```

## Workflow

### 0. Preconditions

Confirm workspace and `--module` (default: first module in `module_schedule.md` that still has an open fact).  
Optional `--obligation` pins the hop; otherwise `next_obligation.py` picks the first open id.  
If `theory/proof_obligations.json` is missing, stop → `theory-specification`.

### 1. Ask for repair budget (skip under auto-continue)

If `loop_state.json` is missing or `max_repair_rounds` is null:

- `auto_continue_recommended` → `N=5`, log, do not wait
- otherwise **ask in chat** using the prompt in [proof-loop.md](references/proof-loop.md)

Then:

```bash
python .cursor/skills/proof-orchestra/scripts/init_proof_loop.py \
  --workspace workspace/quantization-EL \
  --module M0-qd \
  --max-repair-rounds N
```

Add `--preserve-existing-gates` when the paper already has informal experiment/manuscript handoff (pilot / do not rewind).

### 2. Drive the loop

While `phase != stopped` and `repairs_used < max_repair_rounds` (repair cap applies only to `repair` hops):

**A. `draft`** — if the current fact is already `drafted` (or the module is `draft_proved` and the fact is not `reopened`), skip. Else invoke `proof-drafting` **on this id**. Then `--mark-draft-done`.

**B. `formalize`** — invoke `lean-formalization` focused on this id (`lake build` still package-wide). Then `--mark-formalize-done`.

**C. `build`** — `check_lean_build.py`. If OK → inventory `sorry` → `--mark-build-done --ok`. If kernel FAIL → `--mark-build-done` (fail) → `repair`. If `lake` missing → `stopped` / `missing_toolchain` (do not burn repair rounds).

**D. `repair`** — invoke `lean-formalization` repair mode. Increment `repairs_used`. Back to `build`. If budget exhausted still failing → `stopped` / `max_repair_rounds`.

**E. `audit`** — invoke `proof-verification` Passes 0–5 **on this id**. Verification must run `close_facts.py`. Then `--mark-audit-done`. If the id is signed `closed` and the module has another open id, the state advances to that hop. If it was the last open id, phase becomes `sorry_scan`, not `module_complete`. Orchestra never closes the graph. If `preserve_existing_gates`, do **not** edit `reports/readiness_status.json` allow_* flags.

**F. `sorry_scan`** — after the last id in the module is signed closed. Run:

```bash
python .cursor/skills/lean-formalization/scripts/scan_sorry_citations.py \
  --workspace workspace/quantization-EL \
  --module M0-qd \
  --apply
```

A sorry stays only when its `citation` (or, when that field is empty, its `reason`) is a locatable external source: a `Mathlib` or `StatLean` declaration of at least two components, an arXiv id, a DOI, or a year plus a numbered theorem, lemma, proposition, or corollary. Every other sorry whose obligation is in this module is deleted. Do not write a replacement proof in this hop. Then:

```bash
python .cursor/skills/proof-orchestra/scripts/status_proof_loop.py \
  --state workspace/quantization-EL/reports/proof/loop_state.json \
  --mark-sorry-scan-done --ok --write
```

Pass `--ok` only when the script exits 0. A purge is `--mark-sorry-scan-done` without `--ok` (`stop_reason=sorry_purged`). Do not open experiments. The deleted sorry is not a finished proof. A later scan stays failed until `check_lean_build.py` writes a successful `build_report.json` newer than the purge. Before experiments, proposal-bootstrap runs the same script once more **without** `--module`, so the report scope is `package`.

### 3. Stop rules (after build fail with no budget, or after audit)

| Condition | `stop_reason` |
|---|---|
| last open id signed closed, then the sorry scan exits 0 | `module_complete` |
| sorry scan deleted a non-external sorry | `sorry_purged` |
| audit done but current id not signed by verification | `needs_user` |
| kernel still failing after N repairs | `max_repair_rounds` |
| unregistered sorry / missing decls after build | `inventory_fail` |
| `needs_weakening` / statement clash / blocked fact | `needs_user` |
| `lake` missing | `missing_toolchain` |
| User aborts | `user_abort` |

### 4. Status anytime

```bash
python .cursor/skills/proof-orchestra/scripts/status_proof_loop.py \
  --state workspace/quantization-EL/reports/proof/loop_state.json
```

## Agent behavior checklist

1. Ask for `N` if unset (`auto_continue_recommended` ⇒ 5, no ask)
2. Update `loop_state.json` on every phase change
3. Skip draft when already `draft_proved`
4. Call child skills by their rules (this skill does not write `proof.md` or `.lean`)
5. Announce after each hop: obligation id, phase, lake OK, sorry counts, repairs left
6. On stop: summarize Lean gates vs informal gates; if preserved, say so
7. Never call `close_facts.py` or edit `theory/statements/`

## Nonnegotiable boundaries

- Hard cap: `max_repair_rounds <= 10`.
- Never skip the ask on a new loop **unless** `auto_continue_recommended` applied the default `N=5` and logged it.
- Never rewrite theorems here; never invent simulation numbers.
- Never mark informal `REV-*` / `ISS-*` verified.
- Never weaken `statements/` to pass `lake build`.
- Never set fact-graph `closure=closed`. Only `proof-verification` may.
- `research-orchestra` stays post-manuscript except for a contribution-checkpoint handoff (`phase=proof_breakthrough`), which may enter this skill and must return to that checkpoint. Do not open a review loop from here. Do not start `venue-adaptation`. After a clean review stop, the prose fork is `humanizer`.
- If a review-loop `REV-*` remedy is `new_theory`, run here on the **paper root**. Do not open a venue fork.

## Handoff matrix

| Phase output | Next |
|---|---|
| `max_repair_rounds` unset | ask user |
| `phase=draft` | `proof-drafting` |
| `phase=formalize` or `repair` | `lean-formalization` |
| `phase=build` | `check_lean_build.py` + inventory |
| `phase=audit` | `proof-verification` then `close_facts.py` |
| `phase=sorry_scan` | `scan_sorry_citations.py --apply` for this module |
| `phase=stopped` + `module_complete` | next module (ask) or the package-wide sorry scan, then experiments/manuscript per **lean_** gates |
| `phase=stopped` + `sorry_purged` | re-formalize the purged obligations; do not start experiments |
| `phase=stopped` + `needs_user` | `theory-specification` / user |

## Example triggers

- “对 M0-qd 跑 proof-orchestra”
- “开始 Lean 形式化循环”
- “继续定理证明编排”
- “查看证明循环状态”
