# Statistical Proof Failure Patterns (Informal Audit)

Use these ids in the verification report when a defect matches. Inspired by proofcheck-stat-paper / stat-theory-skills checklists; adapted to this Stage-1 quantization + testing pipeline.

| ID | Pattern | What to look for |
|---|---|---|
| FP-01 | Quantifier slip | \(\forall/\exists\) order wrong; “for large \(n\)” vs uniform-in-\(n\); high-\(d\) claimed under fixed-\(d\) lock |
| FP-02 | Hidden assumption | Uses independence, bounded moments, or S-Hom without stating it |
| FP-03 | Null special-case leak | Bias/variance identity stated generally but only proved under \(H_0\) (or converse) |
| FP-04 | Variance inflation sign/model mismatch | Mult vs add \(\epsilon\) formula swapped; inflation factor \(<1\) without justification |
| FP-05 | Studentization track confusion | Track S vs Track C / sandwich vs oracle variance mixed |
| FP-06 | Feasible vs oracle swap | Feasible statistic claimed with oracle variance proof only |
| FP-07 | Conditioning / filtration gap | Martingale CLT or LLN used without clarifying \(\mathcal{F}_{t-1}\) measurability |
| FP-08 | Citation out of hypotheses | Named inequality/CLT applied outside its conditions (no applicability block) |
| FP-09 | Fabrication phrase | “Clearly / standard arguments” covering a load-bearing step |
| FP-10 | Dependency jump | Uses a later module’s conclusion or unproved sibling lemma |
| FP-11 | Rate / mode overclaim | In-probability vs a.s. vs \(L_2\); rate stronger than proved |
| FP-12 | Remainder neglected | \(o_p\) / \(O_p\) term dropped without dominating argument |
| FP-13 | Continuous-mapping / Slutsky misuse | Joint convergence not established before ratio/studentization |
| FP-14 | Local-power drift | Contiguous alternative scaling inconsistent with theorem statement |
| FP-15 | Multiple-testing / selection silence | Implicit data-dependent choice without accounting (if claimed) |
| FP-16 | Lock violation | Proof uses \(B>1\), growing \(d\), or unknown \(\epsilon\) against stage locks |
| FP-17 | Ledger/proof mismatch | `obligation_ledger.json` marks `CLOSED-*` but proof text lacks the step |
| FP-18 | Weakening unmarked | Argument proves a weaker claim than the theorem header |

## How to record

In `proof_verification_report.md`:

```text
### Failure-pattern hits
| Pattern | Modules / obligations | Linked ISS |
|---|---|---|
| FP-03 | M0-add / LEM-L2 | ISS-05 |
```

Severity still uses ISS + USE ratings; FP ids are diagnostic labels only.
