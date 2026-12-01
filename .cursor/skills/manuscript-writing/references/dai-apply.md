# DAI Apply (Venue-Voice Rewrite)

Use when `patterned-prose` has produced open `DAI-*` findings, or when a `REV-*` finding has `category: patterned_prose` / points to skill `patterned-prose`.

This is a **rewrite** of Abstract + main body for venue voice, global coherence, and academic language. Appendix, proofs, and author responses stay out of scope. Every DAI hop may mix AI-flavor categories with coherence/language categories; apply them in one pass.

## Inputs

- `reports/patterned-prose/{R0|Rk|RkP|RkV}/findings.json` (authoritative for DAI apply)
- optionally `REV-*` with `category: patterned_prose` from the current review ledger
- current live tex: generic `manuscript/main.tex`, or `{workspace}/main.tex` when `{workspace}/venue_profile.json` exists
- [venue-voice.md](../../patterned-prose/references/venue-voice.md)
- [coherence-language.md](../../patterned-prose/references/coherence-language.md)
- [claim-preserving.md](claim-preserving.md)

Validate DAI findings first:

```bash
python .cursor/skills/patterned-prose/scripts/validate_findings.py \
  workspace/reference-grounded/reports/patterned-prose/R0/findings.json
```

## Procedure

1. Snapshot **before** any edit:

   Copy the live `main.tex` → `{workspace}/reports/patterned-prose/{round}/main_before.tex` (generic `manuscript/main.tex`, or fork-root `main.tex`). On a venue fork, also leave `supplement.tex` out of DAI unless a finding names it.

2. Filter `status in {open, in_progress}`. Apply `DAI-*` (and patterned_prose `REV-*` if this hop is a combined revise+apply; prefer DAI specs when both exist).

3. For each finding, rewrite the named span. AI-flavor items follow [venue-voice.md](../../patterned-prose/references/venue-voice.md); coherence/language items follow [coherence-language.md](../../patterned-prose/references/coherence-language.md):
   - lead with the object, not a transition
   - cut cliché / cadence stack / template opener
   - replace pipeline jargon with scientific wording
   - restore missing implications; unify terminology; drop or bound discussion sentences that results do not support
   - replace vague quantity words with numbers, datasets, or baselines already in the draft, or cut the empty intensifier; fix tense/grammar; attach citations to the claim they support
   - a citation dump keeps every key and states a distinction the related-work prose already gives
   - split a padded sentence past about 30 words or with three or more subordinate clauses; keep negation, modality, quantifiers, and comparison direction
   - **keep** citations, math, numbers, quantifiers, oracle vs feasible, theorem/table/figure pointers, evidence-tied hedges, method passive, and “we”
   - do **not** add claims, invent numbers, ranges, or datasets, strengthen or weaken force, drop a citation key, or touch Appendix
   - if the finding escalates because a verb is stronger than the recorded proof, test, or table, rewrite only the surrounding tell and **leave the verb**; leave that finding `open`
   - if `escalate_to_peer_review` is true and the fix needs new theory/experiments, **do not fake it**: leave the finding `open` and let orchestra return to `peer-review`

4. Intensity is **heavy** at paragraph level, not a banned-word swap. Do not paste insert-ready text from the audit (the audit must not have supplied it). Write new sentences that satisfy the edit specification.

5. Claim-lock **must pass** before leaving this hop:

```bash
python .cursor/skills/patterned-prose/scripts/check_claim_lock.py \
  --before workspace/reference-grounded/reports/patterned-prose/R0/main_before.tex \
  --after workspace/reference-grounded/manuscript/main.tex \
  --out workspace/reference-grounded/reports/patterned-prose/R0/claim_lock.json \
  --round-label R0
```

6. If verdict is `FAIL`: restore from `main_before.tex` or repair the rewrite until PASS. Do **not** hand off to `peer-review` on a failed lock.

7. Mark applied `DAI-*` as `addressed` in `findings.json` and `tracker.json`. Do not mark them `verified`.

8. Rebuild PDF when feasible.

## Failure modes

| Symptom | Action |
|---|---|
| Claim-lock FAIL | repair or revert; stay in orchestra `prose_apply` |
| Finding wants a new theorem/number | refuse; leave finding open and note Unverified dependency |
| `escalate_to_peer_review` and cannot fix without new evidence | leave `open`; orchestra aborts remaining post-accept polish |
| Over-strong verb (`prove` / `significantly` beyond the cited theorem, test, or table) | leave the verb; leave the finding `open`; do not downgrade it |
| Only Appendix looks patterned | ignore (out of scope) |

## Combined revise hop

When orchestra is in `revise` and the ledger also has `patterned_prose` minors: address scientific `REV-*` first in this hop, using this file only for those style minors. The post-revise `patterned-prose` audit + DAI apply (separate hop, cap one) catches residuals. Do **not** skip the snapshot/claim-lock if you perform a DAI apply in `prose_apply`.
