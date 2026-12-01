# CLAIM_SUPPORT_MAP

Paper: [title / workspace slug]
Stage: [Stage-1 draft | revision R{n} | pre-submission]
Target venues (scientific bar): [AoS | JASA T&M/ACS | JRSS-B | Biometrika | JMLR | TPAMI | …]
Updated: [YYYY-MM-DD Asia/Hong_Kong]

## Strength legend (ours)

| Strength | Meaning | Prose allowed |
|---|---|---|
| `proved` | Claim is `ready_for_handoff` / verified theorem or simulation table | “we establish / prove / show” matching the artifact |
| `disclosed-open` | Known gap; must stay disclosed, not sold as done | “we leave open / under conditions / informal sketch” |
| `aspirational` | Blocked / Stage-2 / not evidenced | **Do not** appear as established contribution |

## Map

| Claim ID | Verbatim claim (quote) | Location | Type (positioning / technical / both) | Evidence (theorem / sim table / cite) | Strength | Literature note | Status |
|---|---|---|---|---|---|---|---|
| CS1 | “…” | abstract; §1 | both | Thm X; Table Y; Author Year | proved | … | SUPPORTED |
| CS2 | “…” | §1 contrib | positioning | — | disclosed-open | … | NEEDS WORK |
| CS3 | “…” | §3 | technical | — | aspirational | — | DROP / DOWNGRADE |


Sim Evidence tip: for simulation-backed rows, cite experiment-runner ledger claim-id + `experiments/results/tables/…` (CSV + B + MCSE); smoke cannot close PRIMARY.
## Status vocabulary

- `SUPPORTED` — evidence + literature check OK
- `SUPPORTED with qualification` — OK only with the qualification already in prose
- `NEEDS WORK` — evidence or literature incomplete
- `OVERCLAIMED` — stronger than theorem/sim/prior work
- `UNVERIFIED` — “first / weaker / improves” not checked against literature
- `DROP / DOWNGRADE` — remove from abstract/contribution or weaken before draft-ready

## Sign-off (before Stage-1 draft-ready or external submission)

- [ ] No abstract/contribution bullet has strength `aspirational`
- [ ] Every `disclosed-open` item is worded as open/conditional in prose
- [ ] No row has `OVERCLAIMED` or load-bearing `UNVERIFIED`
- [ ] Qualifications for `SUPPORTED with qualification` appear in the main text
