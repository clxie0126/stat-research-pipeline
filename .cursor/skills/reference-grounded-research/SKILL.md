---
name: reference-grounded-research
description: >
  Turn one reference paper plus a research idea into a claim-traced,
  executable research blueprint for statistics and data-science work.
  Use when the user provides a baseline paper and wants follow-on theory,
  proof obligations, experiments, or manuscript planning grounded in that
  paper; or says reference-grounded research, delta research, or improve
  on this paper. Also use after proposal-bootstrap has filled
  workspace/inputs/ from a research_proposal_*.md (ingest → delta →
  theory_plan; do not re-ask for a loose idea file). Produces delta specs
  and handoff artifacts; does not write the final paper, invent unverified
  theorems, or silently revise claims.
---

# Reference-Grounded Research

## Core standard

- The reference paper is a structural and evidence base, not copyable prose.
- The research idea must become an executable delta specification, not slogan-level contributions.
- Tag every claim as `inherited` / `adapted` / `novel` and bind evidence.
- This skill plans and gates only. It does not write the final manuscript, judge proof correctness, or fabricate numbers.
- Separate diagnosis from rewriting. Do not alter the user's stated research goal without explicit approval (`claim_change`).
- Pre-manuscript `auto_continue_recommended` ([auto-continue.md](../proposal-bootstrap/references/auto-continue.md)): do not wait for 「继续」. Skip the blueprint “ask once”. Log the skip in `reports/pipeline_state.json`. Pass criteria: [pass-criteria.md](../proposal-bootstrap/references/pass-criteria.md) P1–P3.

## Load references only when needed

| Current need | Read |
|---|---|
| Parse and lock the reference paper | [ingest-protocol.md](references/ingest-protocol.md) |
| Map the idea onto a delta | [delta-design.md](references/delta-design.md) |
| Label inheritance of claims | [inheritance-rules.md](references/inheritance-rules.md) |
| Create or validate `delta_spec.json` | [DELTA_SPEC.json](assets/templates/DELTA_SPEC.json) |
| Pre-manuscript literature landscape | skill `literature-evidence` (separate package) |

## Select the depth

- **Triage:** digest the reference paper and mark feasible deltas. Literature map optional; do not claim novelty is verified.
- **Focused:** fully specify 1–3 user-chosen improvements with handoff-ready plans, plus a **Narrow** `literature-evidence` landscape before locking `accepted` deltas.
- **Full:** complete digest, **Deep** literature landscape (`reports/novelty_check.md`), theory + experiment plans, contribution boundary, and readiness gates.

If the user asks for a research plan from a paper + idea, default to **Focused**. Use **Full** when they request deep novelty checking and dual-track planning.

## Workflow invariants

- JSON (`delta_spec.json`) is authoritative; Markdown is a readable view.
- Lock reference claims before proposing improvements. Never silently strengthen or weaken original theorems.
- Prefer reproduce-then-extend. Do not claim experimental gains without a reproduction plan.
- This skill emits proof obligations only; proof construction and proof auditing belong to downstream skills.
- Any `novel` claim needs a testable path. Otherwise mark it `aspirational` and block it from writing handoff.

## Workflow

### 1. Establish inputs and scope

Two legal entries:

**A. Proposal workspace (preferred for new papers).** `proposal-bootstrap` already created `workspace/<slug>/` with `inputs/research_proposal_*.md`, `inputs/proposal_manifest.json`, distilled `inputs/research_idea.md`, and `plans/proof_seed_index.json`. Do **not** re-scaffold. Do **not** demand a hand-written idea from scratch. Depth = `proposal_manifest.depth_default` unless the user overrides. Stage-1 includes **all** manifest claims except `positioning_only` (optional theorems stay in scope). If `reports/bootstrap_status.json` says `stop_for_conflicts`, return to `proposal-bootstrap` / the user.

**B. Classic.** Confirm:

- path to the reference paper (PDF / TeX / Markdown)
- research idea text or file
- depth mode
- optional target venue

```bash
python .cursor/skills/reference-grounded-research/scripts/scaffold_workspace.py --out workspace/reference-grounded
```

Place inputs under `inputs/` (`reference_paper.*`, `research_idea.md`).

Normalize the idea into: problem, motivation, assumption changes, method changes, experiment changes, success criteria.

If `inputs/research_idea.md` and the proposal disagree, **stop and ask**. Do not silently overwrite either file.

### 2. Ingest and lock the reference paper

Follow [ingest-protocol.md](references/ingest-protocol.md).

Produce at least:

- `digest/reference_digest.md`
- `digest/notation_map.json`
- `digest/method_skeleton.json`
- `digest/citation_seeds.json`

Lock original claims exactly. Do not rewrite their mathematical strength.

### 3. Build the delta specification

Follow [delta-design.md](references/delta-design.md) and the schema in [DELTA_SPEC.json](assets/templates/DELTA_SPEC.json).

Each delta item must state: what is kept, what changes, why non-trivial, success criteria, and failure modes.

Proposal entry: set `meta.research_proposal_path`. Deltas accepted from the brief use `acceptance_basis: "research_proposal"`. Leave `handoff.literature_evidence = false` (landscape still runs later and may defer a delta).

Write:

- `delta/delta_spec.json` (authoritative)
- `delta/contribution_boundary.md` (readable summary)

Prefer leaving new items as `proposed` until the literature landscape step finishes (Focused/Full).

Validate:

```bash
python .cursor/skills/reference-grounded-research/scripts/validate_delta_spec.py workspace/reference-grounded/delta/delta_spec.json
```

Fix until validation passes.

### 3b. Literature landscape (Focused / Full)

Invoke the `literature-evidence` skill before promoting deltas to `accepted` when depth is Focused or Full.

| Depth | Landscape mode | Required artifacts |
|---|---|---|
| Triage | optional | — |
| Focused | **Narrow** | `exploration/landscape_map.json` (+ short notes) |
| Full | **Deep** | landscape map + `exploration/search_log.json` + `reports/novelty_check.md` |

Rules:

- Start from `digest/citation_seeds.json` and the proposed deltas.
- If a delta is `crowded` / `anticipated` / `kill_candidate`, do **not** silently delete it. Under auto-continue: `crowded` → `narrow_claim` or `defer` (log); `anticipated` / `kill_candidate` → **stop and ask**.
- Fold citation duties into `contribution_boundary.md`.
- Set `delta_spec.handoff.literature_evidence = true` only after the landscape map validates.
- This step does **not** replace later `peer-review` literature checks on the compiled manuscript.

### 4. Classify claims and close inheritance

Follow [inheritance-rules.md](references/inheritance-rules.md).

Every claim in `delta_spec.claims` needs:

- stable `id`
- `origin` ∈ {`inherited`, `adapted`, `novel`, `aspirational`}
- evidence pointer
- `status` ∈ {`locked`, `planned`, `blocked`, `ready_for_handoff`}

`inherited` must point to a location in the reference paper. `adapted` must state the exact change. `novel` must be falsifiable. `aspirational` cannot enter manuscript handoff.

### 5. Split theory and experiment plans (Focused / Full)

From the delta, draft:

- `plans/theory_plan.md` — new assumptions, lemma obligations, theorem statements only, dependency risks, contrast vs **Base theory**, pointer to `plans/proof_seed_index.json` when present
- `plans/experiment_plan.md` — only if the idea/proposal has an Experiments section (or Full depth with sims). Protocol only; designed not run. Empty otherwise.

Both written plans need an explicit contrast table against the reference paper. Do not invent simulation numbers. Appendix drafts stay unverified seeds (`seed_later`).

### 6. Handoff gates

Do not start final manuscript drafting from this skill.

Handoff only when:

1. `delta_spec.json` validates
2. contribution boundary is written
3. every `novel` item has a verification path, or is explicitly `aspirational` / `blocked`
4. Focused/Full **manuscript** handoff: `literature-evidence` landscape complete (`handoff.literature_evidence: true`), or user explicitly waives with `coverage: unassessed` recorded. **Proposal-bootstrap** continues to `theory-specification` in the same hop with `literature_evidence: false`; do not block statements on the landscape.
5. user has reviewed the blueprint (ask once) — **skip** under `auto_continue_recommended`; log `decision=blueprint_confirm` `applied=auto`. Still print the delta table.

Downstream targets:

| Artifact | Next skill |
|---|---|
| citation seeds + proposed/proposal-accepted deltas | `literature-evidence` (Narrow/Deep; **after** proposal-bootstrap theory-spec unless the user asks earlier) |
| theory plan + proof obligations | `theory-specification` (proposal-bootstrap runs this in the same hop) → `proof-drafting` (`seed_later` if `plans/proof_seed_index.json` exists) → `proof-verification` |
| experiment plan | `experiment-runner` |
| contribution boundary + ready claims | `manuscript-writing` |
| compilable manuscript draft | `research-orchestra` → ask rounds → `peer-review` ↔ `manuscript-writing` (peer-review still runs its own literature checks) |
| generic review loop stopped cleanly (`post_accept_verified` / `exit_gate_clear` / `ready_enough` / `blocking_cleared`) | ask once, then `humanizer` fork; do **not** start `venue-adaptation` |
| full blueprint | future `research-pipeline` (phases include `prove` / `proofcheck`); MVP review–revise remains `research-orchestra` |

### 7. Finalize blueprint

Write `reports/final_blueprint.md` with:

- executive delta summary
- claim inventory by origin
- theory and experiment next actions
- open questions and human confirmation points
- "To finish before writing"

## Nonnegotiable boundaries

- Do not rewrite the reference paper body into "your" paper.
- Do not promote aspirational claims into proven theorems or obtained results.
- Do not merge judgments about reference correctness, your improvement correctness, and writing quality.
- Do not generate the final manuscript here.
- Do not perform line-by-line proof verification here.

## Example triggers

- "基于这篇论文和我的改进思路，规划后续研究"
- "在该估计量上放松假设并设计证明与仿真"
- "Run reference-grounded research on this paper + idea"
- "以参考论文为基线，做 delta research blueprint"
- After `proposal-bootstrap` filled `inputs/`: continue ingest → delta → `plans/theory_plan.md`
