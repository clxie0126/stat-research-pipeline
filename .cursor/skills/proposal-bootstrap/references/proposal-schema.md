# Research proposal schema (title-based)

Parse by **heading titles**, not section numbers. Exemplars: `research_proposal_softmax_VC.md`, `research_proposal_SH_shift_quant.md`.

## Required regions

| Region | Match heading (after stripping `N.`) | Notes |
|---|---|---|
| Header | first `# Research Proposal` + following `##` title | Working / secondary title, **Base theory**, added ingredient(s), date |
| Motivation | `Motivation and gap` | RQs as `**RQk.**` |
| Problem | `Problem statement` | Setting; do not invent locks |
| Related work | `Related work` / `citation map` | First markdown table → citation map |
| Main claims | `Main claims` | `### Theorem/Lemma/Corollary/Proposition/Remark …` plus bold `**Corollary X**` |
| Roadmap | `Technical roadmap` | Prove order; extract `Lem S.1` etc. |
| Assumptions | `Assumption package` | Inherited vs technical |
| Experiments | `Experiments` at `##` level | Optional. Ignore appendix / addendum-only subheads unless `##` |
| Immediate next | `Immediate next step` | Informational; **does not** trim Stage-1 |
| Proof-draft map | `proof drafts (map)` | Table → `proof_draft_index` |
| Appendices | `Appendix …` | Statement + draft; unverified |

Work packages, contributions, risks, elevator pitch are optional context.

## Header fields

- `**Working title.**`, `**Secondary title.**`, `**Base theory.**`
- `**One added ingredient.**` / `**Two added ingredients.**` / `**Added ingredients.**`
- `**Date.**`

If **Base theory** has no arXiv or DOI, scan the rest of the file. Still missing → blocking conflict `missing_base_identifier`. Do **not** guess (e.g. do not invent `1708.06633` for Schmidt-Hieber). Scripts may take `--base-arxiv` / `--base-doi` after the user confirms.

## Obligation IDs

| Surface | ID |
|---|---|
| Theorem A′ | `THM-A-PRIME` |
| Corollary A′′ | `COR-A-DPRIME` |
| Lemma S.1 | `LEM-S1` |
| Corollary G.1 | `COR-G-1` |
| Proposition F | `PROP-F` |
| Remark E′ | `REM-E-PRIME` |

`(optional)` in the heading → `optional: true`. `(positioning, not a theorem)` → `positioning_only: true` (not a prove obligation).

**Stage-1 = every §4 claim including optional**, except `positioning_only`.

## Proof seeds

Map-table columns vary (`Content` vs `Theorem / Proposition`). Bind appendix letter to obligation ids. Status is always `working_draft_unverified`. Policy: `seed_later` (see skill).

## Conflicts (stop and ask if `severity=block`)

| Kind | When |
|---|---|
| `missing_base_identifier` | No arXiv/DOI for the base paper |
| `class_language_mismatch` | Same claim uses different hypothesis-class language in §4 vs appendix (e.g. \(\mathcal{F}_{\mathrm{soft}}\) vs \(\mathcal{F}_{\mathrm{quant}}\)) |
| `duplicate_obligation_id` | Two claims normalize to the same id |
| `symbol_collision` | Same symbol assigned two Stage-1 meanings without a freeze note |

Warnings (do not block): missing arXiv on a non-base citation; appendix row with no matching claim.
