# Lean Formalization Protocol

## Claim lock

For each obligation id:

1. Copy the **conclusion and hypotheses** from `theory/statements/` (not a stronger restatement).
2. Probability mode stays as in the skeleton (in-probability / a.s. / in-law). If Lean cannot express it yet, encode a **strictly weaker** analytic core (e.g. an integral identity) and say so in the docstring. Never encode a stronger claim.
3. Quantifiers, rates (`O`, `o`, `o_p`), and channel names (ND/SD) must match.

If the informal proof and the statement disagree, stop. Do not pick a side in Lean.

## One declaration per obligation

Tag the **main** theorem/lemma:

```lean
/-- obligation: LEM-Q1
informal: theory/proofs/M0-qd/proof.md step Q1.1
-/
theorem lemQ1_infinite_level ...
```

Satellite lemmas (Schuchman independence, overload remainder) may exist but must not use a different obligation id unless they are separate ids in `proof_obligations.json`.

## What to prove vs `sorry`

| Kind | Default |
|---|---|
| Finite-sample algebraic identities, explicit integrals, floor/rounding arithmetic | Prove |
| Named external result with a locatable source | `sorry` + `citation` |
| Local algebraic, integral, or asymptotic step | Prove. A `sorry` without an explicit external source is deleted after the proof phase |

## `sorry-meta` format

Place **immediately above** the `sorry` token (same or previous non-empty line):

```lean
-- sorry-meta: obligation_id=LEM-Q2; reason=ND bias formula; informal_step=Q2.1
sorry
```

Required keys: `obligation_id`, `reason`, `informal_step`.  
`citation` is required for a sorry that is allowed to remain. It must be a locatable external source, not a nickname:

- `Mathlib.Probability.Independence.Kernel.indepFun` (at least two components after `Mathlib` or `StatLean`)
- `arXiv:2511.20118`
- a DOI `10.xxxx/...`
- a year together with a numbered `Theorem`, `Lemma`, `Proposition`, or `Corollary`, such as `Vershynin (2018), Theorem 2.6.3`

`Schuchman`, `CLT`, `standard`, or `textbook` alone is not a source. After the module's proofs are signed closed, `scan_sorry_citations.py --apply` deletes every sorry that fails this test. It does not fill in a proof.

`inventory_sorry.py --require-meta` fails if any `sorry` lacks this line.

Do not write `sorry` inside comments or strings as a fake closure.

## Headline vs support

- **Headline:** ids matching `^THM-` (theorems in `proof_obligations.json`).
- **Support:** `LEM-*` and other ids.

These labels are for gates, not for mathematical importance.

## Repair hops

Fix only:

- type errors, missing imports, broken identifiers
- missing `sorry-meta`
- declarations that fail to typecheck

Do **not**:

- remove `sorry` without a real proof. The citation scan after the proof phase is the only step that deletes a `sorry`, and that deletion is not a proof.
- change `statements/` or `delta_spec`
- expand to out-of-scope modules
- close or block facts on `theory/fact_graph.json` (`proof-verification` only)

A statement-hash change will reopen this id and its descendants on the next graph sync. Re-encode the new statement; do not keep a stronger Lean proposition.

## Install notes (when `lake` is missing)

Windows (PowerShell), then reopen the shell:

```powershell
Invoke-WebRequest -Uri https://elan.lean-lang.org/elan-init.ps1 -OutFile elan-init.ps1
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\elan-init.ps1 -y
```

Unix:

```bash
curl https://elan.lean-lang.org/elan-init.sh -sSf | sh
```

Then run `init_lean_project.py`. New projects get Lean/mathlib v4.35.0 and pinned StatLean, and `theory/lean/.lake/packages` links to `lean_packages_v435/`. An existing v4.24 project stays on `lean_packages/`. The project keeps only `theory/lean/.lake/build`. Do not run `lake update` in the project.
