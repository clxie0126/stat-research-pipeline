# Proof Verification Report

**Date:**  
**Scope:** `theory/proofs/...`  
**Depth:** Triage | Focused | Full  
**Verdict:** `PASS` | `PASS_WITH_CONDITIONS` | `FAIL`

## Pass summary

| Pass | Name | Result | Notes |
|---|---|---|---|
| 0 | Index & coverage | OK / WARN / FAIL | |
| 1 | Critical path identities | OK / WARN / FAIL | |
| 2 | Support lemmas | OK / WARN / FAIL | |
| 3 | Global consistency & ledger | OK / WARN / FAIL | |
| 4 | Report & gate (informal) | done | |
| 5 | Lean sorry inventory | OK / WARN / FAIL / N/A | |

## Method

1. Coverage preflight (`check_proof_coverage.py`)  
2. Identity / algebraic re-checks  
3. `USE-*` tag rating (A/B/C), including ledger `CLOSED-CITED`  
4. Cross-module consistency  
5. Failure-pattern scan  
6. Obligation scorecard  
7. Gate decision (informal + Lean Pass5 when present)  

## Identity checks

| Claim | Check | Result |
|---|---|---|
| | | PASS / FAIL / PASS_WITH_CONDITIONS |

## Audit tags

| Tag | Modules | Rating | Action |
|---|---|---|---|
| | | A/B/C | |

## Ledger closure summary

| Module | Overall status | CLOSED-LOCAL | CLOSED-CITED | BLOCKED | Notes |
|---|---|---|---|---|---|
| | | | | | |

Coverage script: `OK` / `FAIL` (attach path to JSON out if used).

## Fact-graph closures

| ID | Graph closure | `closed_by` | Notes |
|---|---|---|---|
| | open / drafted / closed / reopened / blocked | `proof-verification` or — | Ledger `CLOSED-LOCAL` ≠ graph closed |

## Failure-pattern hits

| Pattern | Modules / obligations | Linked ISS |
|---|---|---|
| | | |

## Obligation scorecard

| ID | Verdict | Notes |
|---|---|---|
| | | |

## Lean inventory (Pass5)

| Kind | Count | Notes |
|---|---|---|
| Headline `THM-*` sorry | | |
| Support `LEM-*` sorry | | |
| Unregistered sorry | | |
| `lake_build_ok` | | |

## Issues

### ISS-01 — title
- **Severity:**
- **Status:** open | patched
- **Failure patterns:** FP-…
- **Experiment / manuscript impact:**

## Gate recommendation

- `allow_experiment_design`: true/false — reason (informal)
- `allow_manuscript_handoff`: true/false — reason (informal)
- `allow_experiment_design_lean`: true/false — reason
- `allow_manuscript_handoff_lean`: true/false — reason (`THM-*` sorry must be 0)
- `preserve_existing_gates`: true/false
- Disclosures required in handoff:
- Next skill: `experiment-runner` | `manuscript-writing` | `proof-drafting` | `lean-formalization` | `proof-orchestra` | `theory-specification`
