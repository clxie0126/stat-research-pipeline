# Inheritance Rules

Use this reference to label every research claim relative to the locked reference paper.

## Goal

Prevent silent appropriation of baseline results and prevent unverified ideas from entering manuscript handoff. Claims are tracked in `delta_spec.json` under `claims`.

## Origin labels

| Origin | Meaning | Allowed handoff |
|---|---|---|
| `inherited` | Claim is essentially the reference paper’s result or definition | Cite and reuse; do not rebrand as new |
| `adapted` | Baseline claim with an explicit, local modification | Allowed after the modification is stated and planned |
| `novel` | New claim with a falsifiable verification path | Allowed only after downstream verification skills pass |
| `aspirational` | Desired claim without a current verification path | Planning only; blocked from manuscript writing |

Exactly one origin per claim. If unsure between `adapted` and `novel`, prefer `adapted` until the change is clearly a new estimand, rate, assumption regime, or procedure.

## Required fields per claim

```json
{
  "id": "CLM-001",
  "statement": "",
  "origin": "inherited",
  "evidence": {
    "reference_location": "Theorem 2 / Section 3.1",
    "delta_ids": [],
    "notes": ""
  },
  "depends_on": [],
  "verification_path": {
    "theory": [],
    "experiment": []
  },
  "status": "locked"
}
```

### Field rules

- `id`: stable (`CLM-###`). Do not recycle ids.
- `statement`: claim-preserving paraphrase; do not strengthen.
- `evidence.reference_location`: mandatory for `inherited` and usually for `adapted`.
- `evidence.delta_ids`: mandatory for `adapted` and `novel`.
- `depends_on`: other claim ids required for this claim to make sense.
- `verification_path`: mandatory non-empty for `novel`; empty for pure `inherited` definitions is allowed.
- `status`:
  - `locked` — frozen baseline statement
  - `planned` — accepted for investigation
  - `blocked` — cannot proceed until a named issue is resolved
  - `ready_for_handoff` — only after verification path exists and gates pass

## Classification procedure

1. List candidate claims from the digest and the user’s idea.
2. For each claim, ask: “If we removed the reference paper, would this sentence still stand?”
   - No → likely `inherited` or `adapted`
   - Yes → candidate `novel` or `aspirational`
3. For `adapted`, write the diff in one line: `from … to …`.
4. For `novel`, require at least one of:
   - a precise theorem obligation
   - a precise experiment that could fail
5. If neither path exists, mark `aspirational` and `blocked` for writing handoff.

## Status transitions

```text
inherited:   locked
adapted:     planned → ready_for_handoff | blocked
novel:       planned → ready_for_handoff | blocked
aspirational: planned | blocked   (never ready_for_handoff)
```

Promotion to `ready_for_handoff` requires:

- valid `delta_spec.json`
- non-empty verification path for `novel`
- explicit keep/change text for linked deltas
- no open `blocked` dependency in `depends_on`

## Claim-preserving constraints

- Do not change probability mode (`in probability` ↔ `almost surely`) while labeling `inherited`.
- Do not drop log factors, constants’ dependence on dimension, or sparsity indices in inherited rates.
- Do not treat a corollary as the main theorem without saying so.
- Do not convert a simulation observation from the reference paper into a theorem-level inherited claim.

## Writing-boundary rule

Manuscript drafting may use:

- `inherited` claims with citation
- `adapted` / `novel` claims only if `status = ready_for_handoff`

Manuscript drafting must not use:

- `aspirational` claims as established results
- `planned` or `blocked` novel claims as if already proved or observed

## Completion gate

Inheritance labeling is complete when:

1. every accepted delta references at least one claim id
2. every `inherited` claim has a reference location
3. every `novel` claim is either falsifiable or downgraded to `aspirational`
4. no claim is marked `ready_for_handoff` without satisfying the promotion rules above
