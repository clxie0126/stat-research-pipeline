# Review Report Formats

These formats deliver reviewer diagnosis, prioritized objections, and edit specifications. They do not produce revised manuscript text.

An edit specification states what must change, where, why it matters, and what support or verification is needed. It is not insert-ready prose.

## Default integrated review

Use [PEER_REVIEW_REPORT.md](../assets/templates/PEER_REVIEW_REPORT.md). Every actionable finding must also appear in `review_findings.json` with a `REV-R{k}-##` id.

## Pre-submission readiness memo

Organize around action (may lead the human report when the user asks for readiness):

1. submit now or revise first (maps to recommendation label)
2. strongest reviewer-facing asset
3. main acceptance risks (cite `REV-*` ids)
4. changes possible by rewriting or reorganization
5. changes requiring new analysis, theory, evidence, or verification
6. optional broad-interest / framing note (no mandatory venue lens)
7. recommended revision order (ends the memo)

Still emit/update `review_findings.json` and `revision_tracker.json` when actionable findings exist, so the orchestra loop can continue.

## Focused review

For a request limited to one section or concern:

1. scope and question reviewed
2. concise diagnosis
3. up to five prioritized `REV-*` findings
4. concrete edit specifications
5. unassessed dependencies

Do not force a paper-level accept from a partial excerpt.

## Multiple lenses

Use multiple lenses only when requested. Keep a shared fact base and vary weighting (statistical validity; contribution/theory; evidence; broad significance). Do not invent reviewer personas or confidential knowledge.

## Finding anatomy reminder

See [review-protocol.md](review-protocol.md). For literature-based findings, cite the verified publication and state verification status and discovery/citation status as separate axes.
