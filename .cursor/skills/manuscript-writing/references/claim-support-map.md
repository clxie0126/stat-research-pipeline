# CLAIM_SUPPORT_MAP — how to build and maintain

Use while drafting or revising Abstract, introduction contribution bullets, theorem statements that use comparative language, related work, and discussion.

**Attribution:** adapted (condensed) from [gyf9712/stat-writing-skills](https://github.com/gyf9712/stat-writing-skills) `stat-shared-references/stat-positioning-and-claims.md` (MIT). Wired to **our** claim-gated pipeline; not a verbatim dump.

## Why it exists

Two failure modes kill Big Four / JMLR / TPAMI submissions more often than punctuation:

1. Weak positioning vs a close prior paper
2. Technical claims stronger than theorem / simulation / literature support

The map is the living table that binds each sold claim to evidence **before** prose is allowed to say “we establish”.

## Where it lives

- Working file: `reports/CLAIM_SUPPORT_MAP.md` (preferred) or project-root `CLAIM_SUPPORT_MAP.md`
- Empty skeleton: [CLAIM_SUPPORT_MAP.md](../assets/templates/CLAIM_SUPPORT_MAP.md)
- Cross-links: `reports/manuscript_handoff.md`, `delta/delta_spec.json` (`ready_for_handoff` / blocked), `verification/*`, `experiments/results/`

Do **not** invent PRIOR_WORK_MATRIX / TECHNICAL_RISK_REGISTER as hard requirements. If those files already exist in a project, cite their row ids in the Literature / Evidence columns; otherwise use theorem ids, sim table paths, and verified citations.

## Strength tags (ours — nonnegotiable)

| Strength | Source of truth | Allowed contribution language |
|---|---|---|
| `proved` | `ready_for_handoff` claim, closed proof verification, or numbered result table | establish / prove / show / derive (matching force) |
| `disclosed-open` | open ISS, B-rated sketch, pending numbers marked as such | leave open / conditional / informal sketch — never as done |
| `aspirational` | blocked / Stage-2 / no artifact | **omit** from abstract and contribution bullets |

These map loosely to upstream Status values (`SUPPORTED` ≈ proved + verified literature; `SUPPORTED with qualification` ≈ proved with prose hedge; `OVERCLAIMED` / `UNVERIFIED` must be fixed before Stage-1 draft-ready).

## Workflow

### 1. Extract claims

From abstract, intro contributions, comparative theorem remarks, related work, discussion: list every **positioning** claim (“first”, “unlike”, “closes the gap”) and every **technical** claim (rate, assumption weakening, efficiency, tightness, robustness). Quote verbatim.

### 2. Bind evidence

For each claim, fill Evidence: theorem/lemma id, simulation table/figure path, and/or load-bearing citation. If no row exists in handoff / delta, either add evidence work upstream or downgrade the claim.

### 3. Literature for comparative / priority language

Load-bearing citations (comparative “weaker than X”, “improves on Y”, “first to”) need statement-level check against the cited paper (theorem, not abstract alone). Prefer arXiv MCP / OpenAlex / Semantic Scholar via existing `peer-review` novelty tooling when in scope. Mark `UNVERIFIED` until checked. Prefer “to the best of our knowledge” over bare “we are the first” when search is thin.

### 4. Fix overclaims before polish

For `OVERCLAIMED` / `aspirational` sold as done: soften verb, add qualification **in main prose**, cite contradicting prior and reposition, or drop. Do not leave “TODO: fix overclaim”.

### 5. Maintain across revisions

On peer-review revision or DAI apply: refresh rows touched by `REV-*` / claim edits. Archive a snapshot with each external submission. The map does **not** authorize inventing theorems or simulation numbers.

## Sign-off (Stage-1 draft ready)

Before setting `manuscript_writing: true` as a full Stage-1 draft (or before external submission):

- No contribution bullet is `aspirational` or `OVERCLAIMED`
- Every `disclosed-open` is worded as open/conditional
- No load-bearing `UNVERIFIED` comparative claim remains in abstract/intro
- Map path recorded in `reports/manuscript_handoff.md`

## Interaction with other skills

- Built/updated in **manuscript-writing**; audited in positioning pass; AE mock review may cite CS# ids
- Does not replace `claim-preserving.md` / `claim-gated-writing.md`
- Style polish (`patterned-prose`) runs **after** claim strength is honest — polishing an overclaim is worse
- Sim-backed Evidence cells cite the block name, the CSV or meta path, and the claim those rows support, as in [run-protocol.md](../../experiment-runner/references/run-protocol.md). This map does not replace the result tables.
