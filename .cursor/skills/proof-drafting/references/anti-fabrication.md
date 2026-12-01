# Anti-Fabrication Rules

## Banned gap-hiders

Do **not** use these (or close paraphrases) to skip a load-bearing step:

- clearly / obviously / trivial(ly)
- it can be shown / it is easy to see
- by standard arguments / similarly / likewise (without a reduction)
- as usual / routine calculation (without displaying the calculation)
- well-known that (without a named theorem + applicability)

If a step is routine but nontrivial for the reader, either expand it or mark `CLOSED-CITED` with a named result.

## Citation discipline

`CLOSED-CITED` requires:

1. **Name** of the result (paper theorem, textbook lemma, or standard named inequality)
2. **Applicability block:** which hypotheses of that result are used, how they are verified here, and what conclusion is imported
3. No citation outside its hypotheses

Vague “by CLT” without Lindeberg/Lyapunov (or stage-locked substitute) is not closed — use `BLOCKED` or expand.

## Suggested `USE-*` pre-tags (hints only)

When drafting, you may set `suggested_use_tag` on ledger steps:

| Tag | Meaning for drafting hint |
|---|---|
| A | Named standard result with applicability filled |
| B | Expandable sketch; OK to draft but flag for camera-ready |
| C | Missing or invalid — must be `BLOCKED` or fixed before claiming provable |

**Final A/B/C ratings belong to `proof-verification`.** Drafting tags are advisory.

## Weakening honesty

If the written argument only proves a weaker claim:

1. Set obligation status `PROVABLE_AFTER_WEAKENING`
2. State the corrected claim explicitly
3. Prove the corrected claim
4. Ask the user before changing `statements/` or `delta_spec`

Never present a weakened proof as if it established the original theorem.
