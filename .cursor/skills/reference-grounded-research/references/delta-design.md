# Delta Design

Use this reference to convert a research idea into an executable difference specification relative to the locked reference paper.

## Goal

Turn vague improvement language into concrete delta items with keep/change contracts, success criteria, and failure modes. The authoritative artifact is `delta/delta_spec.json`.

## Inputs required

- Completed ingest artifacts (`reference_digest.md`, notation/method maps)
- User research idea (`inputs/research_idea.md` or chat brief)
- Optional locked brief: `inputs/research_proposal_*.md` + `inputs/proposal_manifest.json` (from `proposal-bootstrap`)
- Chosen depth: Triage / Focused / Full

If a proposal manifest exists, enumerate one delta per shippable Stage-1 claim (including optional; skip `positioning_only`). Set `acceptance_basis: research_proposal` when accepting from that brief. Do not drop optional theorems to match "Immediate next step".

## Design procedure

### 1. Normalize the idea

Rewrite the idea as five fields before inventing deltas:

1. **Target gap** — what the reference paper leaves open
2. **Proposed change** — assumption, estimator, proof goal, or experiment
3. **Intended gain** — faster rate, weaker conditions, better finite-sample behavior, etc.
4. **Non-triviality reason** — why this is not a cosmetic rewrite
5. **Verification path** — theorem obligation and/or experiment that could falsify the claim

If any field is missing, ask one focused question. Do not guess a contribution the user did not authorize.

### 2. Enumerate delta items

Create one delta item per independently shippable change. Prefer fewer sharp items over a bundled mega-claim.

Typical families for statistics / data science:

- assumption relaxation or regime extension
- new estimator / debiasing / regularization
- rate improvement or high-probability bound
- identifiability / causal assumption change
- computational acceleration with statistical guarantee preserved
- simulation protocol extension or real-data study
- robustness / misspecification analysis

### 3. Fill each delta item

For every item, populate:

| Field | Meaning |
|---|---|
| `id` | Stable id, e.g. `DELTA-001` |
| `family` | One of the families above |
| `summary` | One sentence |
| `keep` | Exactly what is inherited from the reference |
| `change` | Exact mathematical or experimental change |
| `why_nontrivial` | Why reviewers should care |
| `depends_on_reference` | Sections / theorem ids in the baseline |
| `claim_ids` | Related claim ids |
| `theory_obligations` | Lemmas/theorems to prove (statements only) |
| `experiment_obligations` | Simulations/data checks required |
| `success_criteria` | Measurable acceptance conditions |
| `failure_modes` | How this delta can fail honestly |
| `risk_level` | `low` / `medium` / `high` |
| `status` | `proposed` / `accepted` / `blocked` / `deferred` |

### 4. Build contribution boundary

Also write `delta/contribution_boundary.md` with:

1. **Inherited backbone** — what remains the reference paper’s contribution
2. **Adapted pieces** — modified but not wholly new
3. **Novel pieces** — only items with verification paths
4. **Out of scope** — attractive ideas explicitly not pursued now
5. **Credit and citation duties** — what must be cited when writing later

This file is a human-facing contract. It must not invent results.

### 5. Depth-specific expectations

**Triage**

- 1–5 candidate delta items
- coarse success criteria
- literature landscape optional
- status mostly `proposed`

**Focused**

- 1–3 delta items with full fields
- run `literature-evidence` in **Narrow** mode on proposed items before marking them `accepted`
- fold citation duties / narrowed claims from `exploration/landscape_map.json`
- theory and/or experiment obligations filled
- contribution boundary complete
- validate JSON before handoff

**Full**

- all Focused requirements
- run `literature-evidence` in **Deep** mode
- plus novelty/overlap notes in `reports/novelty_check.md`
- plus dual-track `plans/theory_plan.md` and `plans/experiment_plan.md`

Early landscape maps advise delta lock only. They do not replace post-manuscript literature checks in `peer-review`.

## Anti-patterns

- “We improve performance” with no metric or baseline protocol
- Changing notation only and calling it a method contribution
- Claiming “first” without a landscape / novelty check at Focused or Full depth
- Mixing three theorem goals into one delta item
- Treating reproduction of the reference paper as a novel contribution
- Writing proof text inside `theory_obligations` instead of statement-level obligations

## Validation

After writing `delta_spec.json`:

```bash
python .cursor/skills/reference-grounded-research/scripts/validate_delta_spec.py workspace/reference-grounded/delta/delta_spec.json
```

Do not proceed to handoff while validation fails.

## Completion gate

Delta design is complete when:

1. `delta_spec.json` validates against the template contract
2. every `accepted` item has non-empty `keep`, `change`, `success_criteria`, and at least one obligation
3. contribution boundary exists and matches the JSON inventory
4. user has confirmed the accepted deltas, or explicitly deferred confirmation to later
