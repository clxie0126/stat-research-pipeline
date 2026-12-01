# Proof Verification Audit Protocol

## Pass structure (W2)

Run in order. Triage depth may stop after Pass0 + a thin Pass1; Focused/Full must complete Pass0–Pass4 for in-scope modules. Run **Pass5** whenever `theory/lean/` exists for the module.

| Pass | Name | Actions |
|---|---|---|
| **0** | Index & order | Inventory modules, obligations, proof paths, locks; run coverage script; build dependency-respecting check order |
| **1** | Critical path | Identity/algebraic re-checks on headline theorems and load-bearing lemmas |
| **2** | Support lemmas | Check supporting obligations and cross-refs used by Pass1 |
| **3** | Global consistency & ledger | Cross-module notation/locks; audit `obligation_ledger.json` vs proof text; rate every `CLOSED-CITED` with `USE-*` |
| **4** | Report & gate (informal) | Scorecard, ISS list, FP hits, informal verdict |
| **5** | Lean inventory | `lake build` report + `sorry_inventory.json`; headline = `THM-*`, support = `LEM-*` |

## Preflight: coverage script

Before Pass1:

```bash
python .cursor/skills/proof-drafting/scripts/check_proof_coverage.py \
  --workspace workspace/reference-grounded \
  --require-ledger
```

- If coverage fails for in-scope modules: stop or narrow scope; send missing proofs/ledgers back to `proof-drafting`.
- Legacy workspaces may first run `init_module_scaffold.py --legacy-backfill` per module, then re-check.
- For Triage-only, `--require-ledger` may be omitted; record warnings in the report.
- Add `--check-fact-graph` when the graph exists. A `closed` fact with `closed_by` other than `proof-verification` is an audit FAIL.

## Fact-graph close (this skill only)

After Pass4 (and Pass5 when Lean exists) for each in-scope obligation:

```bash
python .cursor/skills/proof-verification/scripts/close_facts.py \
  --workspace workspace/reference-grounded \
  --obligation LEM-THIN \
  --verdict closed
```

`--verdict blocked` if the scorecard is FAIL / C-tagged. `sync_fact_graph.py` may reopen descendants after a statement edit; re-audit those ids. Orchestra `--mark-audit-done` will not advance until the current hop is signed.

## Report sections (required)

1. Scope / date / verdict  
2. Pass summary (0–5; mark Pass5 N/A if no Lean tree)  
3. Method summary  
4. Identity checks table  
5. `USE-*` tag audit table  
6. Ledger closure summary  
7. Fact-graph closures (`closed_by=proof-verification` only)  
8. Failure-pattern hits (see [failure-patterns.md](failure-patterns.md))  
9. Obligation scorecard  
10. Issues (`ISS-##`) with severity and status  
11. Lean sorry inventory (headline vs support)  
12. Gate recommendation (experiments / manuscript; informal and Lean columns)  

Use [PROOF_REPORT.md](../assets/templates/PROOF_REPORT.md) as the skeleton.

## Identity checks

Domain-general (every headline theorem / load-bearing lemma). Quantization-EL bullets below are examples, not a waiver.

For **each** in-scope `THM-*` / load-bearing `LEM-*`, the Pass1 table must re-derive **at least one** of:

- the displayed equality/inequality from the listed assumptions (no “standard argument”)
- the log/rate inversion used to conclude the claimed order
- the hypothesis-class object (the bound is about the class in the statement, not a surrogate left un-transferred)
- quantifier / probability-mode agreement with `theory/statements/`

Also check, when they appear in the module:

- claimed bias expressions under null and generic alternatives
- variance inflation formulas vs quantization model (mult/add)
- consistency of Track S vs Track C studentization assumptions
- whether inequalities used in power-loss bounds hold in all claimed regimes

A missing Pass1 row for a headline theorem is an audit FAIL, not `PASS_WITH_CONDITIONS`.

## Ledger cross-audit

For each in-scope `obligation_ledger.json`:

1. Every module obligation id appears in `obligations[]`
2. No `PROVABLE_*` obligation has `BLOCKED` steps
3. Each `CLOSED-CITED` step has citation + applicability; assign final `USE` A/B/C
4. Spot-check that `CLOSED-LOCAL` / `CLOSED-CITED` steps exist in the Markdown proof (FP-17 if not)
5. Drafting `suggested_use_tag` is advisory only — overwrite with auditor rating

## Tag ratings

| Rating | Meaning | Gate impact |
|---|---|---|
| A | Standard cite-OK with named references | OK for experiments and draft manuscript |
| B | Expand before camera-ready | Disclose; may allow draft manuscript |
| C | Missing or invalid load-bearing step | Blocks corresponding handoff |

## Verdict calibration

- **PASS:** all in-scope obligations pass; no open high-severity issues; no C tags
- **PASS_WITH_CONDITIONS:** usable for next stage, but open medium issues / B tags remain and must be listed
- **FAIL:** C tag, contradictory identities, or high-severity unpatched error on a headline theorem

## Lean Pass5

When `theory/lean/` is present:

```bash
python .cursor/skills/lean-formalization/scripts/inventory_sorry.py \
  --workspace workspace/reference-grounded \
  --module M0-qd \
  --require-meta --require-decls
```

Gates:

- `allow_experiment_design_lean`: `lake_build_ok` and no unregistered sorry (support/`LEM-*` sorry allowed)
- `allow_manuscript_handoff_lean`: those plus either `headline_sorry_count == 0`, or a package-wide sorry scan with `purged_count == 0` (a remaining `THM-*` sorry must cite a locatable external result)

If `reports/proof/loop_state.json` has `preserve_existing_gates: true`, write `verification/lean_status.json` only; do not overwrite informal `allow_*` in `reports/readiness_status.json`.

## Status JSON minimum

```json
{
  "proof_verification_complete": true,
  "verdict": "PASS_WITH_CONDITIONS",
  "patched_issues": [],
  "open_issues": [],
  "allow_experiment_design": true,
  "allow_manuscript_handoff": false,
  "passes_completed": ["0", "1", "2", "3", "4", "5"],
  "ledger_audit": true,
  "report": "verification/proof_verification_report.md",
  "updated_at": ""
}
```

## Interaction with results later

Proof verification does not certify simulations. After experiments, `result_verification` (or an experiment-runner postcheck) may add ISS entries; do not erase proof ISS ids when merging.

## Routing after FAIL

| Situation | Next |
|---|---|
| Missing steps / C tags / FP-09 fabrication | `proof-drafting` repair on named obligations |
| Lean kernel errors / unregistered sorry | `proof-orchestra` → `lean-formalization` repair |
| Statement too strong / FP-18 unmarked weakening | **stop and ask** (`claim_change`) → `theory-specification`. Not a 「继续」. |
| Lock / claim inventory wrong | `theory-specification` / delta locks |
