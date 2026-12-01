---
name: manuscript-writing
description: >
  Draft or revise a claim-gated statistics manuscript from verified theory and
  simulation artifacts only, with claim-preserving statistical register and
  section protocols adapted from rigorous stat-paper writing practice. Use when
  proof and result gates allow manuscript handoff; when regenerating or expanding
  main.tex toward a full Stage-1 draft (default length target ≥30 PDF pages
  including appendix and bibliography); when applying DAI-* patterned-prose
  rewrites with claim-lock; when applying a humanizer plan under that same
  claim-lock; or when addressing peer-review findings (REV-* ids)
  and writing an author response; or when research-orchestra is in
  contribution_execute and an OPT-* plan must be applied under claim-lock.
  Does not invent theorems, promote blocked claims, fabricate simulation
  numbers, or mark referee findings as verified.
---

# Manuscript Writing

## Core standard

- Write **only** from `ready_for_handoff` claims plus locked inherited backbone.
- **Claim-preserving:** do not strengthen quantifiers, rates, probability modes, oracle vs feasible status, or novelty beyond what theory/results support. See [claim-preserving.md](references/claim-preserving.md).
- Never present `blocked` / `aspirational` / unverified claims as established results.
- Numbers and figures must trace to `experiments/results/` (or generated figure scripts).
- Theory statements must trace to `theory/` + proof verification disclosures.
- Preserve Stage-1 locks (e.g. fixed \(d\), \(B=1\), OLS track, known \(\epsilon\)).
- Presentation-layer diagnosis is allowed (clarity, structure, register, missing citations for known seeds). Do **not** overturn proof validity or invent experimental outcomes.
- Draft-time register: follow [anti-cliche.md](references/anti-cliche.md) in Abstract and main body. Full venue-voice restyle is DAI apply after `patterned-prose`, with claim-lock.
- Prefer a **complete Stage-1 manuscript**: rich related work, full discussion, substantial appendix, and a dense bibliography. Default acceptance check for a fresh initial draft: **PDF length ≥ 30 pages including appendix and references** (see [length-and-structure.md](references/length-and-structure.md)).
- Define every theorem-facing symbol in the main body, not only in the appendix. The later `humanizer` fork must not leave a symbol used in its `main.tex` defined only in an appendix.
- On a venue fork (`venue_profile.json` present), edit only `{fork}/main.tex` and `{fork}/supplement.tex`. Never overwrite the generic `{paper}/manuscript/`.

## When to run

Upstream ready when **either**:

**A. Initial draft / regeneration mode**

1. `verification/status.json` → `allow_manuscript_handoff: true`
2. `reports/manuscript_handoff.md` exists (create from template if missing)
3. `delta/delta_spec.json` lists `ready_for_handoff` claims
4. simulation tables needed by the draft exist (or sections explicitly marked “pending numbers”)

**B. Revision mode (after peer-review)**

1. `reports/peer-review/R{n}/review_findings.json` exists and validates
2. open findings remain in `reports/peer-review/revision_tracker.json` (or the round ledger)
3. user asks to address the referee report / revise per `REV-*` ids

**C. DAI apply mode (after patterned-prose)**

1. `reports/patterned-prose/{R0|Rk}/findings.json` exists and validates
2. open `DAI-*` remain, **or** orchestra `phase=prose_apply`
3. user / orchestra asks to apply venue-voice rewrites

**D. Contribution-checkpoint or exit-plan execute (after C5 / C10 / C15 / C20, or E{cycle})**

1. Orchestra `phase=contribution_execute`
2. The memo exists: `reports/peer-review/C{n}/contribution_checkpoint.json`, or `reports/peer-review/E{cycle}/exit_checkpoint.json` when `checkpoint_kind=exit`
3. Apply only plan items with `owner_skill=manuscript-writing`
4. Claim-lock: do not strengthen a theorem because the checkpoint wished it were stronger. Proof items stay out unless `contribution_lean_status=returned` and that fact is closed. Do not write experiment numbers that are not in `experiments/results/`

**E. Humanizer apply**

1. `reports/humanizer/plan.md` exists
2. `humanizer` hands off the claim-locked apply, or the user asks to apply that plan
3. Same lock as DAI apply: numbers, citations, theorem text, modality, and claim strength stay fixed. Do not weaken a claim verb. A citation dump keeps every key. A missing number, dataset, or source stays out of the sentence and is a placeholder in the humanizer report. The detailed audit abstract stays in `reports/humanizer/abstract_audit.md` and does not enter `main.tex`

If initial handoff is false and this is not a revision, DAI-apply, humanizer-apply, or contribution-execute request, stop and list blocking ISS / claims.

`proposal-bootstrap` / `auto_continue_recommended` **stops before this skill**. Do not start an initial draft just because the pipeline reached `manuscript_ready`; wait for the user to ask to write the paper (that ask is the first-draft start, not a 「继续」 inside theory).

## Load references only when needed

| Need | Read |
|---|---|
| Claim gates, evidence binding | [claim-gated-writing.md](references/claim-gated-writing.md) |
| Claim-preserving / register rules | [claim-preserving.md](references/claim-preserving.md) |
| Claim-support map | [claim-support-map.md](references/claim-support-map.md), [CLAIM_SUPPORT_MAP.md](assets/templates/CLAIM_SUPPORT_MAP.md) |
| Positioning and claim-strength audit | [positioning-and-claims-audit.md](references/positioning-and-claims-audit.md) |
| Big Four / JMLR / TPAMI posture | [venue-targets-big4-jmlr-tpami.md](references/venue-targets-big4-jmlr-tpami.md) |
| Upstream adaptation note | [UPSTREAM_ADAPTATION.md](references/UPSTREAM_ADAPTATION.md) |
| Inline anti-cliché (draft time) | [anti-cliche.md](references/anti-cliche.md) |
| Apply DAI-* / patterned_prose rewrites | [dai-apply.md](references/dai-apply.md) |
| Length, skeleton, bibliography density | [length-and-structure.md](references/length-and-structure.md) |
| Introduction (five-layer) | [introduction-writing.md](references/introduction-writing.md) |
| Setup | [setup-writing.md](references/setup-writing.md) |
| Related work expansion | [related-work.md](references/related-work.md) |
| Asymptotics / theory exposition | [asymptotics-writing.md](references/asymptotics-writing.md) |
| Testing section | [testing-writing.md](references/testing-writing.md) |
| Experiments prose | [experiments-writing.md](references/experiments-writing.md) |
| Discussion / limitations | [discussion-writing.md](references/discussion-writing.md) |
| Appendix / proof sketches | [appendix-writing.md](references/appendix-writing.md) |
| Bibliography expansion protocol | [bibliography-expansion.md](references/bibliography-expansion.md) |
| Handoff page template | [MANUSCRIPT_HANDOFF.md](assets/templates/MANUSCRIPT_HANDOFF.md) |
| Addressing referee findings | [revision-from-review.md](references/revision-from-review.md) |

## Workspace layout

```text
manuscript/
├── README.md
├── main.tex
├── refs.bib
├── figures/
└── main.pdf
reports/manuscript_handoff.md
```

## Workflow

### 1. Build / refresh handoff page

Create or refresh `reports/manuscript_handoff.md` with allowed/forbidden claims, locks, artifact paths, and target skeleton (including length goal).

### 2. Draft or expand `main.tex` claim-by-claim

Map sections to `CLM-###`. For regeneration toward the length target, follow [length-and-structure.md](references/length-and-structure.md). While drafting Abstract and main body, obey [anti-cliche.md](references/anti-cliche.md) (banned openers, cadence stacks, pipeline jargon). Do **not** run a full venue-voice restyle here; that is DAI apply after `patterned-prose`.

Default skeleton (initial / regeneration):

1. Introduction — [introduction-writing.md](references/introduction-writing.md) (allow longer layers when targeting ≥30 pages; still keep layer order)
2. Related work — [related-work.md](references/related-work.md) (may be a dedicated section)
3. Setup — [setup-writing.md](references/setup-writing.md)
4. Asymptotics — [asymptotics-writing.md](references/asymptotics-writing.md)
5. Testing — [testing-writing.md](references/testing-writing.md)
6. Experiments — [experiments-writing.md](references/experiments-writing.md)
7. Discussion — [discussion-writing.md](references/discussion-writing.md)
8. Appendix — [appendix-writing.md](references/appendix-writing.md)

Load only the section references needed for the current pass.

### 3. Expand bibliography and wire evidence

- Follow [bibliography-expansion.md](references/bibliography-expansion.md): grow `refs.bib` from seeds + verified real works; cite densely in related work and discussion.
- Tables/figures: only from experiment outputs.
- Proof sketches: from `theory/proofs/*` with status tags; never upgrade B-rated items to “fully proved.”

### 4. Presentation diagnosis (optional, non-referee)

Before finishing an initial draft, you may list presentation issues (structure gaps, thin discussion, sparse citations, register slips) under a short **Presentation notes** comment in the handoff or chat. Do not assign accept/reject scores; that is `peer-review`.

### 5. Build check and length gate

```bash
cd workspace/reference-grounded/manuscript
pdflatex main.tex && bibtex main && pdflatex main.tex && pdflatex main.tex
python ../../../.cursor/skills/manuscript-writing/scripts/check_page_count.py main.pdf --min-pages 30
```

(From repo root, prefer:)

```bash
python .cursor/skills/manuscript-writing/scripts/check_page_count.py workspace/reference-grounded/manuscript/main.pdf --min-pages 30
```

For a fresh initial draft / regeneration, **do not** mark the manuscript complete until the PDF has at least 30 pages (appendix + bibliography included), unless the user explicitly waives the length gate.

### 6. Gate flags

Update `reports/readiness_status.json`:

- `manuscript_writing: true` when a compilable draft exists for allowed claims
- `manuscript_path`, `manuscript_pdf`, `manuscript_pages` when known
- `next`: `research-orchestra` (ask review–revise rounds, then patterned-prose R0; R0 is AI-flavor + coherence + language)

**After the first compilable draft (not mid-revision):** hand off to `research-orchestra`, which must ask how many review–revise rounds (`1`–`5`, default `3`), then run `patterned-prose` `R0` **before** R1. Do not ask about `humanizer` here. That ask waits until the review loop has stopped cleanly.

### 7. Revision mode (peer-review loop)

Peer-review findings may include optional `evidence_status`, `reader_sequence`,
`category`, and novelty-related notes. Treat `edit_specification` + `remedy_type`
as authoritative for edits; do not invent citations from novelty search logs.

For `category: patterned_prose` (or edit specs that name `patterned-prose`), rewrite with [dai-apply.md](references/dai-apply.md) / venue voice, still claim-preserving. The same apply path handles coherence/language `DAI-*` (`argument_chain`, `terminology`, `structure_alignment`, `transition`, `register`, `precision`, `diction`, `grammar`, `citation`). Do not treat those minors as blocking theory/experiment work unless orchestra has `escalate_to_peer_review` and the fix is not a rewrite. A `REV-*` whose edit specification explicitly bounds a sentence to a recorded theorem, test, or table is an authorized claim edit. DAI apply and humanizer apply still must not weaken a verb on their own.

Follow [revision-from-review.md](references/revision-from-review.md). Length gate does not force re-expansion during a light typo fix unless the user requests regeneration.

### 8. DAI apply mode (patterned-prose)

Follow [dai-apply.md](references/dai-apply.md): snapshot `main_before.tex`, apply open `DAI-*`, run `check_claim_lock.py`. **Do not** proceed to `peer-review` (or to `R{k}V`) if claim-lock is `FAIL`. After PASS, orchestra decides the next hop (`review`, `R{k}V`, or escalate abort).

A `humanizer` plan uses this same apply on the fork `{paper}/humanizer/main.tex` only. Snapshot that file to `reports/humanizer/main_before.tex`. Write the audit card only to `reports/humanizer/abstract_audit.md`, and put the journal paragraph in the fork, following `humanizer/abstract-writing/SKILL.md`. Do not edit `{paper}/manuscript/`. Claim-lock `FAIL` stays in this hop. After `PASS`, `humanizer` runs its invariant check before it declares the pass done.

### 9. Contribution-checkpoint execute

Apply `OPT-*` items whose `owner_skill` is `manuscript-writing`. Snapshot `main_before.tex` under `reports/peer-review/C{n}/` or `reports/peer-review/E{cycle}/` and run `check_claim_lock.py`. Claim-lock **FAIL** stays in this hop; do not tell the orchestra to mark the checkpoint executed. Do not absorb `proof-orchestra` items into the prose. A `blocked` Lean handoff means the hoped-for theorem stays out of the manuscript. On an exit plan, do not mark execute done while Lean is blocked: that mark is what starts the next review cycle.

## Nonnegotiable boundaries

- No writing CLM-blocked content as theorems or “we show”.
- No recycling reference-paper prose; cite and rephrase.
- No new numerical claims not present in result tables.
- No silent scope expansion (high-\(d\), \(B>1\), multiple testing) into Stage-1 contributions.
- Do not perform referee scoring here; use `peer-review`.
- Do not mark REV findings `verified` here.
- Do not invent bibliographic entries; every `\cite` must resolve in `refs.bib` to a real work.
- DAI apply and humanizer apply must not change formulas, table numbers, quantifiers, or theorem labels, and must not downgrade or upgrade claim verbs. Over-strong verbs stay for `peer-review`. Claim-lock FAIL blocks handoff.
- Do not restyle Appendix or author responses under DAI apply.

## Handoff

| Output | Next |
|---|---|
| compilable **initial** draft (≥30 pp default) | `research-orchestra` (ask `max_rounds`, then `patterned-prose` R0) |
| DAI apply + claim-lock PASS | orchestra next (`review`, or post-accept `R{k}V` if `polish_role` was `post_accept_initial`) |
| DAI apply + claim-lock FAIL | stay in DAI apply; repair or revert |
| humanizer plan + claim-lock PASS | `humanizer` invariant check |
| humanizer plan + claim-lock FAIL | stay in the apply; repair or revert |
| author_response + revised draft | orchestra: `patterned-prose` if `ai_flavor_open`, else `peer-review` (or `C{n}` if a contribution checkpoint is due) |
| contribution-checkpoint execute + claim-lock PASS | orchestra `--mark-contribution-execute-done` |
| contribution-checkpoint execute + claim-lock FAIL | stay in `contribution_execute`; repair or revert |
| camera-ready blockers | `proof-drafting` / `proof-verification` for B tags |
| deferred deltas | keep out of abstract/contribution bullets |
| generic orchestra clean terminal stop | ask once, then `humanizer` fork at `{paper}/humanizer/`; do not start `venue-adaptation` |
| review-loop `new_theory` / new sims | paper-root `proof-orchestra` / `experiment-runner`; do not open a venue fork |
