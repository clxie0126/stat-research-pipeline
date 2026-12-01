---
name: proposal-bootstrap
description: >
  Turn a research_proposal_*.md into a workspace and drive the pre-manuscript
  pipeline with auto_continue_recommended (no 「继续」 prompts) until
  manuscript writing may start. Fills inputs, ingest, delta, theory plan,
  theory-specification, literature-evidence, proof-orchestra, and experiments
  when gated. Use when the user drops a research proposal, asks to auto-fill
  inputs, run until first-draft-ready, or bootstrap from
  research_proposal_softmax_VC / research_proposal_SH_shift_quant style briefs.
  Does not write manuscript/main.tex or start research-orchestra.   Halts on claim changes, missing paper ids, kill_candidate overlap, or missing Lean/lake.
---

# Proposal Bootstrap

## Core standard

- **Entry:** one `research_proposal_*.md`.
- **Stop line:** `ready_for_manuscript`. Do **not** write the paper.
- **Auto-continue:** `proceed` / `budget` decisions take the recommended default. See [auto-continue.md](references/auto-continue.md). Never wait for 「继续」.
- Pass/fail: [pass-criteria.md](references/pass-criteria.md), machine subset `check_pipeline.py`.
- Stage-1 = every §4 claim including optional, except `positioning_only`.
- Halt and ask only for `claim_change`, `external_id`, `kill_candidate`, `infra`.
- Coordinates child skills; does not invent theorems or numbers.

## When to run

User provides a proposal, or says: 从 proposal 开项目 / 自动填充 / 做到可以写初稿.

## Load references only when needed

| Need | Read |
|---|---|
| 「继续」 vs halt | [auto-continue.md](references/auto-continue.md) |
| Gate table | [pass-criteria.md](references/pass-criteria.md) |
| Heading / IDs | [proposal-schema.md](references/proposal-schema.md) |
| PDF routing | [paper-routing.md](references/paper-routing.md) |

## Scripts

```bash
python .cursor/skills/proposal-bootstrap/scripts/bootstrap_workspace.py \
  --proposal research_proposal_SH_shift_quant.md \
  --out workspace/<slug> --download
python .cursor/skills/proposal-bootstrap/scripts/check_pipeline.py \
  --workspace workspace/<slug> --write
```

Missing Base theory id → ask once (`external_id`), then `--base-arxiv` / `--base-doi`. Do not guess.

## Workflow (one run, no continue-asks)

After each hop: `check_pipeline.py --write`. If `halt_class` is `claim_change` / `external_id` / `kill_candidate` / `infra`, **stop**. Otherwise take `next`.

### 1. Inputs

`bootstrap_workspace.py`. Resume an in-progress slug; do not overwrite a finished other paper.

### 2. Ingest + delta + plans — `reference-grounded-research`

All Stage-1 claims; `acceptance_basis: research_proposal`; `literature_evidence: false` until hop 4. Skip the human blueprint ask. Set `reports/readiness_status.json` `user_confirmed` with a pipeline_state decision log, not a chat pause.

### 3. Theory-spec — `theory-specification`

Statements from §4; optional modules flagged; no `theory/proofs/`. Conflict vs appendix → halt.

### 4. Literature — `literature-evidence`

**Do this hop** (Focused=Narrow, Full=Deep). Crowded → `narrow_claim` or `defer` (log). `anticipated` / `kill_candidate` → halt.

### 5. Prove — `proof-orchestra`

All modules in schedule order. Informal draft then **Lean** (`formalize` → `lake build` → kernel `repair`). `max_repair_rounds=5` (log, do not ask). `proof-drafting` uses `seed_later`. If `lake` missing: **stop** (`infra`); do not skip Lean.

### 5b. Sorry citation scan

After in-scope modules are `module_complete`, run:

```bash
python .cursor/skills/lean-formalization/scripts/scan_sorry_citations.py \
  --workspace workspace/<paper> \
  --apply
```

Keep a sorry only when its source is a locatable external result (`Mathlib`/`StatLean` declaration, arXiv, DOI, or year plus a numbered theorem/lemma/proposition/corollary). Delete every other sorry. Do not fill the hole with a proof. Exit 1 halts the pipeline in `prove`; do not start experiments. A later scan stays failed until `theory/lean/build_report.json` records a successful `lake build` newer than the purge.

### 6. Experiments — `experiment-runner` only if plan exists **and** `allow_experiment_design`

Smoke then fullish. Theory-only proposals skip.

### 7. Stop at manuscript-ready

Require P9 in pass-criteria. Tell the user they **may** start `manuscript-writing`. Do not write `main.tex`. Do not start `research-orchestra`.

Record defaults in `reports/pipeline_state.json` `decisions[]`.

## Agent checklist

1. Parse/fill → check_pipeline
2. Halt only on `claim_change` / `external_id` / `kill_candidate` / `infra`
3. Ingest → delta → plans → theory-spec → literature → prove → sorry-citation scan → (experiments)
4. Log every auto default
5. Stop at `ready_for_manuscript`

## Nonnegotiable boundaries

- No guessed base-paper id.
- No silent theorem weaken / class-language pick.
- No `draft_proved` or fact `closed` from this skill itself.
- No manuscript prose, no review loop.
- Do not rewind finished workspaces.

## Handoff

| Output | Next |
|---|---|
| halt_class set | user (one question, then resume) |
| `phase=manuscript_ready` | user starts `manuscript-writing` |
| `phase=prove` | `proof-orchestra` (already in this run unless halted) |

## Example triggers

- “用该 research proposal 开项目，一直做到可以写初稿”
- “从 proposal 自动填充 input 和 theory plan”
- “proposal-bootstrap；中间不要问我继续”
