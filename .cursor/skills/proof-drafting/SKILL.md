---
name: proof-drafting
description: >
  Draft informal (Markdown) statistical proofs for ready_to_prove obligations
  under theory/proofs/, with honest provability triage, an obligation ledger,
  and fact-graph draft marks. Use after theory-specification when modules are
  ready to prove, when the user asks to write/fill proofs, or when pipeline
  phase=prove. If plans/proof_seed_index.json exists (proposal-bootstrap),
  rewrite appendix drafts into proof.md (seed_later); do not treat them as
  verified. Does not close the fact graph, set experiment or manuscript
  gates, or silently weaken claims; hand off Lean encoding to
  lean-formalization when proof-orchestra is running, otherwise auditing to
  proof-verification.
---

# Proof Drafting (Informal)

## Core standard

- Write **honest** informal proofs in Markdown under `theory/proofs/<module>/`.
- Triage before polishing: `PROVABLE_AS_STATED` | `PROVABLE_AFTER_WEAKENING` | `NOT_CURRENTLY_JUSTIFIED`.
- Close every nontrivial step in an **obligation ledger**: `CLOSED-LOCAL` | `CLOSED-CITED` | `BLOCKED`.
- Sync `theory/fact_graph.json` after a draft; `--mark-drafted` only. Ledger `CLOSED-LOCAL` is **not** graph `closed`.
- Never fabricate a missing step with “clearly / obviously / by standard arguments”.
- Do **not** set `allow_experiment_design` or `allow_manuscript_handoff` — only `proof-verification` may.
- Do **not** close the fact graph. Do **not** silently weaken statements; ask the user before rewriting `statements/` or `delta_spec`.

## When to run

Upstream ready when:

1. `theory/proof_obligations.json` exists
2. `theory-specification` gate is complete (`theory/status.json`)
3. target modules are `ready_to_prove` or user asks to (re)draft specific modules
4. or future `research-pipeline` sets `phase=prove`

If statements/locks are ambiguous, stop and ask (`claim_change`).

Under `auto_continue_recommended`, do **not** ask module scope: prove all Stage-1 modules in `module_schedule.md` order (including optional). Log `proof_scope=all_stage1_schedule_order`. Pass criteria: [pass-criteria.md](../proposal-bootstrap/references/pass-criteria.md) P6.

## Depth

- **Focused (default):** modules the user names, or first open module in `module_schedule.md`
- **Batch:** all `ready_to_prove` modules in dependency order
- **Repair:** only obligations that verification marked FAIL / C-tagged

## Load references only when needed

| Need | Read |
|---|---|
| Triage → deps → steps → self-check | [drafting-protocol.md](references/drafting-protocol.md) |
| Statement hashes, who may close | [fact-graph.md](references/fact-graph.md) |
| Banned phrases, USE pre-tags | [anti-fabrication.md](references/anti-fabrication.md) |
| Proof file skeleton | [PROOF_MODULE.md](assets/templates/PROOF_MODULE.md) |
| Ledger shape | [obligation_ledger.json](assets/templates/obligation_ledger.json) |
| Proposal appendix seeds | `plans/proof_seed_index.json` when present |

## Workspace layout

Default root: `workspace/reference-grounded/`

```text
theory/
├── proof_obligations.json
├── fact_graph.json              # hashes + draft marks; not closed here
├── module_schedule.md
├── statements/                  # do not edit unless the user approved a weakening
└── proofs/<module>/
    ├── proof.md                 # or split *.md (existing style OK)
    ├── obligation_ledger.json   # required for new/updated drafts
    └── status.json              # drafting | draft_proved | needs_weakening | blocked
```

## Workflow

### 0. Ask scope (skip under auto-continue)

If `reports/pipeline_state.json` `policy` is `auto_continue_recommended`, skip this ask and use all `ready_to_prove` modules in schedule order. Otherwise ask which modules / whether only open obligations. Do not start a full rewrite of already `draft_proved` modules unless the user requests it.

### 1. Scaffold if needed

```bash
python .cursor/skills/proof-drafting/scripts/init_module_scaffold.py \
  --workspace workspace/reference-grounded \
  --module M2
```

### 1b. Proposal seeds (`seed_later`)

If `plans/proof_seed_index.json` exists with `policy: seed_later`, for each obligation that has a seed:

1. Read the proposal appendix / `source_file` named in the seed
2. **Rewrite** into `theory/proofs/<module>/proof.md` + a new ledger
3. Re-run triage; do not copy the appendix as a closed proof
4. Keep seed `status: working_draft_unverified` until this module’s ledger is honest

If the appendix and `theory/statements/` disagree, stop and ask (`needs_weakening` / conflict). Obligations with no seed are drafted from scratch.

### 2. Draft per drafting-protocol

For each **one** obligation id (orchestra hop or schedule order):

1. Normalize claim from `statements/`
2. Feasibility triage (three statuses)
3. Dependency map
4. Numbered proof steps in `proof.md` (or split files)
5. Fill `obligation_ledger.json` step closures
6. Set module `status.json`
7. Sync the fact graph (`--mark-drafted ID`). Never `--verdict closed`.

### 3. Weakening / blockage

| Status | Action |
|---|---|
| `PROVABLE_AS_STATED` | Finish ledger; set `draft_proved` when all obligations closed |
| `PROVABLE_AFTER_WEAKENING` | Write corrected claim + reason; set `needs_weakening` + `awaiting_user`; **ask** before editing statements/delta |
| `NOT_CURRENTLY_JUSTIFIED` | Write blockage; set `blocked`; ask: downgrade claim / add assumption / pause |

### 4. Coverage check

```bash
python .cursor/skills/proof-drafting/scripts/check_proof_coverage.py \
  --workspace workspace/reference-grounded
```

Use `--require-ledger` before handing to verification for newly drafted modules. Add `--check-fact-graph` when `theory/fact_graph.json` exists.

### 5. Readiness flag

When in-scope modules are `draft_proved` and coverage passes, update `reports/readiness_status.json`:

- `proof_drafting_complete: true` (for the scoped batch)
- `next`: `lean-formalization` if `reports/proof/loop_state.json` is active; else `proof-verification`

## Agent behavior checklist

1. Ask module scope if unset (`auto_continue_recommended` ⇒ all Stage-1, no ask)  
2. Follow `module_schedule` / dependency graph (no jumping ahead)  
3. Emit ledger + status for every touched module  
4. Pre-tag suggested `USE-*` only as hints; verification owns final ratings  
5. Never mark gates for experiments/manuscript  

## Nonnegotiable boundaries

- Informal Markdown only (no Lean in this skill).
- No silent scope expansion beyond stage locks.
- No inventing simulation numbers or manuscript prose.
- `CLOSED-CITED` requires an applicability block (named result + why hypotheses hold here).
- Do not call `close_facts.py`. Do not hand-edit `closure=closed` on the fact graph.
- Do not edit `theory/statements/` to make a draft look closed.

## Handoff matrix

| Phase output | Next |
|---|---|
| `draft_proved` + coverage OK, `proof-orchestra` active | `lean-formalization` (`phase=formalize`) |
| `draft_proved` + coverage OK, no orchestra | `proof-verification` (`phase=proofcheck`) |
| `needs_weakening` | ask user → `theory-specification` if claim changes |
| `blocked` | ask user (pause / weaken / new lemma) |
| verification FAIL / Lean inventory points at informal gaps | re-enter this skill on named ISS / obligations |

Do **not** set `allow_experiment_design` or `allow_manuscript_handoff` here.

## Pipeline phases (reserved for research-pipeline)

- `prove` → this skill  
- `formalize` → `lean-formalization` (via `proof-orchestra`)  
- `proofcheck` → `proof-verification`  

## Example triggers

- “按 obligations 写 M2/M3 证明”
- “补全 theory/proofs 里 blocked 的步骤”
- “pipeline phase=prove”
- “draft informal proofs for ready_to_prove modules”
- “用 proposal 附录作为 seed_later 写 M0 证明”
