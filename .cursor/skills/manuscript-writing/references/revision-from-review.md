# Revision From Peer Review

Use this when `peer-review` has produced a findings ledger and the user wants the manuscript updated.

## Inputs

- `reports/peer-review/R{n}/review_findings.json` (authoritative)
- `reports/peer-review/revision_tracker.json`
- `reports/peer-review/R{n}/report.md` (context)
- current live tex: generic `manuscript/main.tex`, or `{workspace}/main.tex` when `{workspace}/venue_profile.json` exists (edit `supplement.tex` only when the finding names it)

Validate findings before editing:

```bash
python .cursor/skills/peer-review/scripts/validate_review_findings.py workspace/reference-grounded/reports/peer-review/R1/review_findings.json
```

## Procedure

1. Filter `status in {open, in_progress}` (and any `addressed` items the user asks to redo).
2. Sort: `critical` → `major` → `minor` → `typo`.
3. For each finding:
   - `rewrite`: edit manuscript to satisfy `edit_specification`; note section anchors
   - `category: patterned_prose` (or edit spec names `patterned-prose`): follow [dai-apply.md](dai-apply.md) for that span; still `rewrite`, never invent theory
   - `reanalysis` / `new_experiment`: hand off to `experiment-runner` or defer
   - `new_theory` / `verification`: hand off to theory / `proof-verification` or defer
   - `author_decision`: ask the user; record decision in the response
4. Keep claim gates: a referee request cannot force writing a blocked claim as an established theorem.
5. Rebuild PDF when feasible.
6. Draft `reports/peer-review/author_response_R{n}.md` from the peer-review template.
7. Update tracker rows to `addressed` with a short note and `last_update_round`.

## Acceptance criterion per finding

A finding is ready for re-review only if the author response has:

- a decision
- a concrete location pointer
- enough detail that a referee can verify without guessing

## Stop conditions

- All blocking findings have author-side `addressed` or explicit `defer`/`wontfix` with user approval
- Then prompt: run `peer-review` re-review on round `R{n+1}`
