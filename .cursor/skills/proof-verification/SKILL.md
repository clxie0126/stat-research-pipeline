---
name: proof-verification
description: >
  Audit draft statistical proofs for internal consistency, identity checks,
  dependency tags, obligation-ledger closure, fact-graph close, and manuscript
  readiness without silently repairing the argument. Use after proof-drafting
  produces theory/proofs/, or when the user asks to proofcheck, verify
  theorems, rate USE tags, close facts, or decide whether experiments or
  manuscript handoff are allowed. Only this skill may set fact-graph
  closure=closed. Diagnose and report; do not rewrite manuscript prose or
  invent missing proof steps as if original.
---

# Proof Verification

## Core standard

- Diagnose the **written** proof. Do not silently supply a missing argument and pretend it was there.
- Separate: statement correctness, proof validity, dependency availability, and later-use sufficiency.
- Prefer source-locked checks on `theory/proofs/**` plus statement files from `theory-specification`.
- Prefer ledgers from `proof-drafting` (`obligation_ledger.json`) when present; cross-audit closures.
- When `theory/lean/sorry_inventory.json` exists, run **Pass5** (Lean/`sorry` inventory). Kernel-checked Lean does not replace Passes 0–4 on the Markdown proofs.
- This skill is the **only** closer of `theory/fact_graph.json`. After Pass4/Pass5 on an id, run `close_facts.py`. Drafting `CLOSED-LOCAL` is not graph-closed.
- Record issues with stable ids (`ISS-##`). Patch only with explicit user-visible fix notes. Missing Pass1 identity row on a headline theorem is FAIL. Pass criteria: [pass-criteria.md](../proposal-bootstrap/references/pass-criteria.md) P7.
- This is a rigorous non-formal audit, not a Lean/kernel certificate.
- Inspired by multi-pass proofcheck methodology ([proofcheck-stat-paper](https://github.com/maweiruc/proofcheck-stat-paper), [stat-theory-skills](https://github.com/gyf9712/stat-theory-skills)); verify ≠ write ≠ review prose.

## When to run

Upstream ready when:

1. `theory/proof_obligations.json` exists
2. draft proofs exist under `theory/proofs/<module>/` (from **`proof-drafting`** or legacy drafts)
3. `theory-specification` gate is complete
4. recommended: `obligation_ledger.json` present; run coverage with `--require-ledger` for Focused/Full

If proofs are missing, stop and list missing modules → send to `proof-drafting`.

## Depth

- **Triage:** architecture map, suspicious transitions, verification plan; no final verdict
- **Focused:** target modules + transitive deps
- **Full:** all proof-required obligations in stage scope

Default to **Focused** on modules listed in `theory/status.json` / `proof_obligations.json`.

## Load references only when needed

| Need | Read |
|---|---|
| Passes, ledger rules, verdict | [audit-protocol.md](references/audit-protocol.md) |
| Fact-graph closer rules | [fact-graph.md](../proof-drafting/references/fact-graph.md) |
| FP checklist | [failure-patterns.md](references/failure-patterns.md) |
| Report skeleton | [PROOF_REPORT.md](assets/templates/PROOF_REPORT.md) |

## Workflow

### 0. Pass0 — Index & coverage

List modules, obligation ids, proof paths, and stage locks. Run:

```bash
python .cursor/skills/proof-drafting/scripts/check_proof_coverage.py \
  --workspace workspace/reference-grounded \
  --require-ledger \
  --check-fact-graph
```

Write the scope header + Pass0 result into the report.

### 1. Pass1 — Critical path identities

Re-derive key identities (bias formulas, covariance inflations, null special cases).  
Mark PASS / FAIL / PASS_WITH_CONDITIONS per identity.

### 2. Pass2 — Support lemmas

Audit supporting obligations used by the critical path; propagate failures.

### 3. Pass3 — Global consistency & ledger

- Cross-module notation and lock consistency  
- Ledger closure audit (see audit-protocol)  
- Rate each load-bearing external/standard step with `USE-*`:

  - **A** — cite-OK for stage  
  - **B** — needs expanded write-up before camera-ready  
  - **C** — blocking for current handoff goal  

- Tag matching [failure-patterns.md](references/failure-patterns.md) hits

### 4. Pass4 — Scorecard, issues, gate (informal)

For each lemma/theorem id in scope, assign a verdict and notes. Propagate failures to dependents. Then continue to Pass5 if Lean artifacts exist.

### 5. Pass5 — Lean sorry inventory (when Lean artifacts exist)

Read `theory/lean/sorry_inventory.json` and `theory/lean/build_report.json` (run `inventory_sorry.py --require-meta` if stale).

| Check | Fail if |
|---|---|
| Kernel | `lake_build_ok` is not true |
| Meta | any unregistered `sorry` |
| Decls | in-scope obligations missing `/-- obligation: ID --/` |
| Headline | any registered `sorry` with `THM-*` (blocks **manuscript** Lean gate) |

Support (`LEM-*`) `sorry` may remain if registered.

Write `verification/lean_status.json`. If `reports/proof/loop_state.json` has `preserve_existing_gates: true`, **do not** copy Lean gates onto `reports/readiness_status.json` `allow_*` fields.

Lean gate thumb rules (new papers, `preserve_existing_gates` false):

| Goal | Lean conditions | Informal still required |
|---|---|---|
| Start experiments | build OK; unregistered sorry = 0; support sorry allowed | no USE-**C** |
| Manuscript handoff | those, plus **zero** `THM-*` sorry | no USE-**C**; USE-**B** disclosed |

After Pass4/Pass5, sign each in-scope obligation that earned a non-blocking verdict:

```bash
python .cursor/skills/proof-verification/scripts/close_facts.py \
  --workspace workspace/reference-grounded \
  --obligation THM-A2 \
  --verdict closed \
  --notes "Pass4 PASS; Pass5 registered"
```

Use `--verdict blocked` when the informal or Lean audit fails that id. Do not ask drafting/Lean/orchestra to close.

Then:

- Open issues stay in `open_issues`
- If you patch a clear error, record under `patched_issues` and point to the edited proof file
- Never hide unresolved B/C tags

Write:

- `verification/proof_verification_report.md` (use updated template sections)
- `verification/status.json` fields:
  - `proof_verification_complete`
  - `verdict` ∈ {`PASS`, `PASS_WITH_CONDITIONS`, `FAIL`}
  - `allow_experiment_design`
  - `allow_manuscript_handoff`
  - `passes_completed`, `ledger_audit` (include `"5"` when Lean inventory ran)
  - `open_issues`, `patched_issues`

Rules of thumb:

| Goal | Minimum verdict | Blocking tags |
|---|---|---|
| Start experiments | `PASS_WITH_CONDITIONS` OK | no **C** |
| Manuscript handoff | `PASS` preferred; `PASS_WITH_CONDITIONS` only if caveats listed in handoff | no **C**; **B** disclosed |
| Camera-ready theory | expand all **B** or downgrade claims | no open high-severity ISS |

Update `reports/readiness_status.json` accordingly.

## Nonnegotiable boundaries

- Do not edit manuscript text in this skill.
- Do not mark verified from familiarity or “standard argument” without a tag rating.
- Do not collapse ambiguity into a mismatch without evidence.
- Do not allow manuscript handoff for `blocked` / `aspirational` claims.
- Do not treat drafting `suggested_use_tag` as final.
- Do not leave an orchestra hop unsigned: if you audited an id, close or block it on the fact graph.
- Do not treat ledger `CLOSED-LOCAL` as fact-graph `closed`.

## Handoff

| Verdict use | Next |
|---|---|
| allow experiments | `experiment-runner` |
| allow manuscript | `manuscript-writing` (claim-gated) |
| FAIL (proof gaps / C tags) | `proof-drafting` |
| FAIL (Lean kernel / unregistered sorry) | `proof-orchestra` repair / `lean-formalization` |
| FAIL / needs_weakening (statement) | **stop and ask** (`claim_change`) → `theory-specification`. Not auto-continue. |
