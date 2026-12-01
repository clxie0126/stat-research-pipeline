# Revision Loop (Peer Review ↔ Manuscript Writing)

This skill stops at diagnosis. Iteration happens by alternating with `manuscript-writing` (and sometimes theory/experiments).

## Happy path

```text
R1 peer-review
  → review_findings.json (open)
  → manuscript-writing revision mode
  → author_response_R1.md + revised main.tex
  → R2 peer-review (verify / keep open / new findings)
  → ... until no blocking opens
```

## Author response contract

After revising, write `reports/peer-review/author_response_R{n}.md`:

For each finding id:

1. **Decision:** `accept` | `partial` | `reject` | `defer`
2. **Change made:** where in `main.tex` / theory / experiments
3. **Pointer:** section, theorem, table, commit note, or file path
4. **If reject/defer:** scientific reason (not “we disagree” alone)

Also update `revision_tracker.json` statuses to `addressed` (author-side) before re-review.  
Only `peer-review` may set `verified`.

## manuscript-writing revision mode

When the user says “address the peer review” or similar, `manuscript-writing` should:

1. Load latest `review_findings.json` + `revision_tracker.json`
2. Sort by severity: critical → major → minor
3. For each open item with `remedy_type = rewrite`, edit manuscript per edit specification
4. For `category: patterned_prose`, apply venue-voice via `manuscript-writing` [dai-apply.md](../../manuscript-writing/references/dai-apply.md); orchestra then runs `patterned-prose` once
5. For `new_experiment` / `new_theory` / `verification`, **do not fake a fix** — either run the upstream skill or mark `defer` with user approval
6. Refresh handoff disclosures if review demanded stronger limitation language
7. Rebuild PDF if possible
8. Draft `author_response_R{n}.md`

## Tracker fields

`reports/peer-review/revision_tracker.json` minimum:

```json
{
  "schema_version": "1.0",
  "manuscript_path": "manuscript/main.tex",
  "current_round": 1,
  "recommendation_latest": "major_revision",
  "findings": [
    {
      "id": "REV-R1-01",
      "round_opened": 1,
      "severity": "major",
      "status": "open",
      "blocks_submission": true,
      "summary": "",
      "last_update_round": 1,
      "notes": ""
    }
  ],
  "blocking_open_count": 1,
  "next_action": "manuscript-writing revision mode on open blocking findings"
}
```

## Closing criteria

`research-orchestra` owns loop stop. This skill still reports `accept` / `minor_revision` when residual scientific risk is cleared. After a clean terminal stop, ask once whether to open the `humanizer` fork at `{paper}/humanizer/`. Do not start `venue-adaptation`. Findings for the generic loop stay under `{paper}/reports/peer-review/`.

Orchestra stop (not this skill):

- first `accept` + `blocking_open_count == 0` → **do not stop**; post-accept polish (`R{k}P`/`R{k}V`) then one scientific verify review
- verify-review `accept` + `blocking_open_count == 0` → `post_accept_verified`
- `minor_revision` + `blocking_open_count == 0` does not stop; orchestra revises while the round budget remains. The scientific stop is `accept` after post-accept polish and the verify review.
- user accepts residual minor risk

Readiness memos and novelty/scorecard sections do not change closing criteria; only `blocks_submission` + recommendation + `polish_role` do.

## Anti-patterns

- Editing the paper inside `peer-review`
- Closing findings without textual evidence
- Renumbering old REV ids in later rounds
- “Fixed in spirit” responses with no location pointer
- Using re-review to demand an entirely new paper scope unrelated to Stage-1 locks
