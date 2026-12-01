---
name: theory-specification
description: >
  Convert an accepted research delta into statement-level theory artifacts for
  statistics and data-science papers: notation freeze, assumptions, lemmas,
  theorems, module schedule, dependency graph, and machine-readable proof
  obligations. Use after reference-grounded-research when the user asks to
  formalize theory, write theorem statements, build proof obligations, or
  prepare a proving schedule; or in the same hop as proposal-bootstrap after
  delta + theory_plan exist. Does not write full proofs, run simulations, or
  draft manuscript prose.
---

# Theory Specification

## Core standard

- Produce **statement-level** theory only: definitions, assumptions, lemmas, theorems, and proving order.
- Do **not** write complete proofs here. Emit obligations for later **`proof-drafting`**, then `proof-orchestra` → `lean-formalization` / `proof-verification`. First slice does **not** emit Lean stubs.
- Do **not** invent numerical results or manuscript prose.
- Respect user locks from `delta/delta_spec.json` and prior confirmations (e.g. fixed \(d\), \(B=1\), OLS track).
- JSON (`theory/proof_obligations.json`) is authoritative for obligation IDs; Markdown is the readable view.
- After the registry exists, seed `theory/fact_graph.json` with `sync_fact_graph.py`. All facts stay `open`. This skill must not close the graph.

## When to run

Upstream ready when:

1. `delta/delta_spec.json` validates and accepted deltas exist (including `acceptance_basis: research_proposal`)
2. `plans/theory_plan.md` exists (or can be drafted from delta theory obligations)
3. user confirmed stage locks / accepted deltas, **or** `proposal-bootstrap` is driving the hop and `reports/bootstrap_status.json` has no blocking conflicts

Stop and ask if accepted deltas or locks are ambiguous (`claim_change`), or if the proposal and distilled idea disagree on a theorem object.

Do not pause for 「继续」 when `reports/pipeline_state.json` has `policy=auto_continue_recommended`. Pass criteria: [pass-criteria.md](../proposal-bootstrap/references/pass-criteria.md) P4.

If `plans/proof_seed_index.json` exists, record it in `proof_obligations.json` → `sources` (`research_proposal`, `proposal_manifest`, `proof_seed_index`). Do **not** copy appendix drafts into `theory/proofs/`. Optional claims get modules with `flags: ["optional"]` and stay in Stage-1.

## Workspace layout

Default root: `workspace/reference-grounded/`

```text
theory/
├── README.md
├── notation_freeze.md
├── assumptions.md
├── statements/
│   ├── lemmas.md
│   └── theorems.md
├── module_schedule.md
├── dependency_graph.md
├── proof_obligations.json
├── fact_graph.json          # seeded open; never closed here
└── status.json
```

## Load references only when needed

| Need | Read |
|---|---|
| Required files and field contracts | [artifact-contract.md](references/artifact-contract.md) |
| Obligation JSON shape | [proof_obligations.json](assets/templates/proof_obligations.json) |

## Workflow

### 1. Lock scope

Record in `theory/status.json` and `proof_obligations.json` → `locks`:

- dimension / batch regime
- classical comparison track (e.g. OLS)
- quantization targets in scope
- accepted delta IDs

Do not expand scope beyond accepted deltas without user approval.

### 2. Freeze notation and assumptions

- `notation_freeze.md`: symbols, spaces, estimators, test statistics
- `assumptions.md`: inherited reference assumptions vs technical supplements (`S-*`)
- Mark every supplement as `technical` and say why it is needed

### 3. Write statement-level lemmas and theorems

- `statements/lemmas.md`, `statements/theorems.md`
- Each item needs: id, informal goal, precise statement skeleton, dependencies, linked claim/delta ids
- Preserve quantifiers, rates, and probability mode; do not silently strengthen
- Source statements from `delta_spec` / `theory_plan`, and from the proposal §4 + appendix **statement** blocks when present. If §4 and an appendix disagree, stop (`class_language_mismatch`); do not pick a side.

### 4. Build module schedule and dependency graph

- `module_schedule.md`: ordered proving modules (e.g. M0-mult → … → M5)
- `dependency_graph.md`: claim / lemma / theorem edges
- Prefer one quantization regime per early module before combining
- Follow `plans/theory_plan.md` / proposal roadmap order. Optional theorems still get modules.

### 5. Emit machine-readable obligations

Fill `theory/proof_obligations.json` from the template contract.

Every accepted theory obligation in `delta_spec` must map to at least one lemma/theorem id.

Seed the fact graph (still all `open`):

```bash
python .cursor/skills/proof-drafting/scripts/sync_fact_graph.py \
  --workspace workspace/reference-grounded \
  --check-closer
```

### 6. Gate

Set in `theory/status.json`:

- `theory_specification_complete: true`
- `statements_only: true` until proofs begin elsewhere
- `next_recommended`: first proving module

Update `reports/readiness_status.json` → `theory_specification_complete: true`.

## Nonnegotiable boundaries

- No full proofs, no simulation numbers, no Related Work essay.
- No promoting `aspirational` / `blocked` claims into theorems.
- No changing user locks quietly.
- No `closure=closed` on the fact graph.
- Handoff proving work to **`proof-drafting`** (informal Markdown proofs + ledgers); then **`proof-orchestra`** (Lean hybrid + audit). Do not generate Lean files in this skill.
- Do not create `theory/proofs/<module>/proof.md` here even when a proposal appendix exists.

## Handoff

| Artifact | Next |
|---|---|
| `proof_obligations.json` + module schedule | `proof-drafting` → `theory/proofs/<module>/` → `proof-orchestra`. If `plans/proof_seed_index.json` exists, drafting uses `seed_later`. |
| completed draft proofs + ledgers | `lean-formalization` if orchestra is running; else `proof-verification` |
| experiment-facing statements (level/power) | `experiment-runner` design inputs (after verification gates) |
