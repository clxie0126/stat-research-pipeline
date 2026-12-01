# Upstream adaptation note

Selected ideas were adapted from:

- Repository: https://github.com/gyf9712/stat-writing-skills (MIT License, Copyright (c) 2026 gyf9712)
- Local clone used for this edit: `/tmp/stat-writing-skills/`

## What we adapted (condensed, not verbatim dumps)

| Our artifact | Upstream source | Adaptation |
|---|---|---|
| `references/claim-support-map.md` + `assets/templates/CLAIM_SUPPORT_MAP.md` | `stat-shared-references/stat-positioning-and-claims.md` (CLAIM_SUPPORT_MAP workflow) | Claim → evidence map aligned to our claim-gated pipeline (`ready_for_handoff` / disclosed-open / aspirational); dropped PRIOR_WORK_MATRIX / TECHNICAL_RISK_REGISTER / Claude literature-cache / Codex MCP wiring |
| `references/positioning-and-claims-audit.md` | same positioning+claims file (two audits + failure modes) | Condensed Positioning Audit + Technical Claim Strength Audit; venue notes for Big Four + JMLR + TPAMI |
| `references/venue-targets-big4-jmlr-tpami.md` | `stat-shared-references/stat-venue-checklists.md` (Big Four sections; COLT noted only) | Short venue cards; **no** invented “last checked” dates; JMLR/TPAMI added with verify-official markers |
| `patterned-prose/references/style-discipline-big4.md` | `stat-shared-references/stat-style-discipline.md` | Em-dash / AI watchlist / Biometrika-ish house bans / paragraph discipline; JMLR/TPAMI framing note |
| `peer-review/references/ae-mock-review.md` + `assets/templates/MOCK_REVIEW.md` | `stat-mock-review/SKILL.md` | AE-style mock review as **optional** peer-review mode; venue list extended to JMLR + TPAMI; editorial-action **verbs** (no 1–10); complements REV-* ledger, does not replace it |

## Explicitly not adapted

- Anthropic / Codex MCP tooling (`allowed-tools`, `mcp__codex__*`, Codex dialogue prompts)
- Upstream `PRIOR_WORK_MATRIX.md` / `TECHNICAL_RISK_REGISTER.md` as required artifacts (optional if a project already has them)
- Full `stat-theory-writing.md` dump (selective ideas only via claim-strength audit)
- COLT/ALT conference packaging beyond a one-line note

## Hard gates kept (ours)

Claim-gated writing, no invented theorems or simulation numbers, claim-lock for DAI apply, and existing REV-*/DAI-* loop contracts remain authoritative.
