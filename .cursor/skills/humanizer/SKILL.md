---
name: humanizer
description: >-
  Standalone fork after research-orchestra has stopped cleanly. Ask once
  whether to open the humanizer fork. On yes, copy the generic manuscript
  into {paper}/humanizer/ and revise that fork under claim-lock (two
  abstracts; full-text logical consistency and paragraph-to-paragraph
  jumps; move paving lemmas and supporting catalogs only when they
  interrupt the main line). The journal abstract is written by
  abstract-writing/SKILL.md: one inferential arc, claim-locked to a detailed
  audit abstract. Leave {paper}/manuscript/ unchanged. Do not start
  venue-adaptation. Do not auto-run. Not for evading AI-use detectors or
  disclosure.
---
# Humanizer (Stage C)

Revise prose and organizational logic on a fork of the generic manuscript, only after research-orchestra has stopped cleanly and the user agrees. This is an editing aid for clarity, scholarly voice, and argument order. It is **not** a detector-evasion tool, and it does not remove any duty to disclose AI assistance when a venue requires it.

Design of this skill follows the shared pattern in several public academic-writing skills: audit before rewriting, lock scientific content, then verify invariants. Useful references (do not copy their text into the manuscript): [academic-humanizer](https://github.com/AIScientists-Dev/academic-humanizer), [humanize-paper](https://github.com/SyntaxSmith/humanize-paper), [Academic-Humanizer](https://github.com/junbolian/Academic-Humanizer), [Academic-DeAI](https://github.com/syq-cmdi/Academic-DeAI), and [ashgreat/humanizer](https://github.com/ashgreat/humanizer). Sentence-level AI-tell catalogs already in `patterned-prose` should be reused, not duplicated from scratch.

## Core principle

The human voice of a statistics paper is neutral, precise, and evidence-bound — usually "we", with every claim no stronger than its proof or table. The job is to (1) remove formulaic AI tells without casualizing the register, and (2) make the **organizational logic** readable: motivation before the method, each section carrying a reason, results ordered by the argument rather than by when work happened. The main text should follow the paper's advertised main line; paving lemmas and supporting catalogs belong in the appendix when they interrupt that line. The same pass checks that the argument is one chain from the abstract through the concluding remarks, and that each paragraph follows the previous one without a logical jump.

## When to run

This skill is a separate module. It does not replace a phase inside `research-orchestra`. It runs only after that loop has finished.

Ask once when generic `reports/peer-review/loop_state.json` has `phase=stopped` and `stop_reason` is `post_accept_verified`, `exit_gate_clear`, `ready_enough`, or `blocking_cleared`. Suggested question: 审稿环已经结束。要开 humanizer 分叉吗？

- **Yes:** create or resume `{paper}/humanizer/` as below, then run the process on that fork.
- **No, or no answer yet:** do not copy and do not edit. Do not start `venue-adaptation`.
- Do not ask after the first draft, during an open review loop, or on `max_rounds_reached` / `user_abort`.
- A later request for a humanizer / 去套话 / 组织逻辑 pass is a yes.

## Fork

The generic manuscript stays read-only.

1. Source is `{paper}/manuscript/` (`main.tex` plus the bib, figures, and local inputs it needs to compile).
2. Destination is `{paper}/humanizer/`. Copy those files once. If `humanizer/main.tex` already exists, resume it; do not overwrite unless the user asks to regenerate the fork.
3. Edit only `{paper}/humanizer/main.tex`. Never write the generic `{paper}/manuscript/main.tex`.
4. Reports stay at `{paper}/reports/humanizer/`. The snapshot is a copy of the fork, not of the generic manuscript.
5. Do not create `submissions/<slug>/`. Do not start `venue-adaptation`. Do not open a new review loop on the fork.

## Two abstracts (required)

Stage C must produce two abstracts. Read and follow [abstract-writing/SKILL.md](abstract-writing/SKILL.md) before writing either one. That skill is the abstract module of this fork: an audit card first, then one journal paragraph (motivation, gap, one mechanism, headline evidence, licensed close).

1. **Detailed audit abstract**, written to `reports/humanizer/abstract_audit.md` from `assets/templates/abstract_audit.md`. Keep the six answers, advertised numbers, necessity or sharpness results, and explicit non-claims. Use it to check that the journal abstract and the main-text spine do not drop or strengthen claims. It does **not** go into the compiled manuscript.
2. **Journal abstract**, the only abstract in `{paper}/humanizer/main.tex`. Details may be compressed. Advertised main-line numbers and the key negative conclusions on the audit card must remain. Do not add claims.

The journal abstract must not add or strengthen a claim relative to the audit card, and must not drop an advertised main-line result or a key negative conclusion recorded there.

## Organization: main line and appendix

When auditing and planning structure, use `references/organization-checks.md` and apply the following moves only when they do not change what the paper claims.

- Keep the main text on the advertised main line.
- Move paving lemmas (technical lemmas used only to prove a main theorem, and not advertised as contributions) to the appendix, with a citation from the main text. Keep the lemma statement text unchanged.
- Move supporting catalogs (further named-class readings, long lists of parallel designs, and similar inventories) to the appendix. Leave a short pointer or table in the main text, together with any key negative conclusions that belong on the main line.
- Necessity or sharpness results that are part of the advertised argument may stay in compressed form in the main text; move the full statements to the appendix if they are long.
- If informal lemma names (for example S.k) already exist, keep those titles and `\label`s. Prefer frozen display numbers so existing reports stay aligned.
- Do not change theorem, lemma, definition, or assumption statement text, numbers, citations, or claim strength.
- Consolidating a fragmented appendix is optional and is not required in a default Stage C pass.

## Process (do not mix the steps)

1. **Snapshot.** Copy `{paper}/humanizer/main.tex` to `reports/humanizer/main_before.tex`. If an author writing sample exists (prior accepted papers the user named), note it for voice calibration; otherwise use the Big Four / named-venue scholarly register already in `patterned-prose`.

2. **Audit, do not edit yet.** Write `reports/humanizer/audit.md` and `reports/humanizer/findings.json` covering prose, blocked verbs, organization, and logic:
   - **Prose.** Reuse `patterned-prose` catalogs (stock phrases, uniform cadence, template openers, typographic emphasis, coined undefined labels, work-log language, stacked hedges, empty contrasts, copula padding, empty intensifiers, repeated “novel”, citation dumps, overlong sentences). Do not estimate AI-use probabilities or label the paper "AI-generated."
   - **Blocked verbs.** If a prose verb or “significantly” is stronger than the theorem, test, or table it is attached to, record the sentence as blocked. Do not plan a weaker verb. A verb the cited theorem actually licenses is not blocked.
   - **Organization.** Use `references/organization-checks.md`. Check whether the motivation arrives before the solution; whether the introduction and conclusion frame the same argument; whether each section carries a distinct reason; whether design choices answer a stated requirement; whether results and examples are ordered by their role in the argument rather than by chronology or implementation history; whether technical work-log detail, paving lemmas, or supporting catalogs are sitting in the main argument when they belong in the appendix; and whether the journal abstract is still missing or is only the audit card pasted into `main.tex`. Diagnose the abstract with [abstract-writing/SKILL.md](abstract-writing/SKILL.md).
   - **Logic.** Use `references/logic-consistency.md`. Check full-text consistency, then walk the abstract and main body paragraph by paragraph. A joint is a jump when the next paragraph starts a claim, object, or conclusion the previous paragraph did not set up and no sentence states the link. A missing transition word is not itself a jump. Record each broken joint with the two sentences. If the two sides contradict, or the link is not already in the draft, leave both sentences.

3. **Plan.** Write `reports/humanizer/plan.md` from `assets/templates/plan.md`: the edits to make, in order (structure and the two abstracts first if those are wrong, then logic joints, then sentence-level prose). The plan must list both abstracts, every lemma or catalog to be moved, every logic joint (full-text clash or paragraph jump), and every blocked verb sentence. Each edit must say what is preserved (numbers, citations, theorem text, claim strength, modality, negation, quantifiers, comparison direction). A bridge sentence may only restate a link already in the draft. Blocked verb sentences, and joints whose two sides really contradict, are not edits: both sides stay.

4. **Apply.** Hand the plan to `manuscript-writing` in a claim-locked apply mode (the same discipline as DAI apply). Write the audit card to `reports/humanizer/abstract_audit.md` and replace the abstract in `{paper}/humanizer/main.tex` with the journal paragraph from [abstract-writing/SKILL.md](abstract-writing/SKILL.md). Structure moves are allowed only when they do not change what the paper claims. Do not invent names, numbers, quotations, sources, or examples. Do not weaken or strengthen a verb. An empty intensifier or vague magnitude becomes a name, count, or baseline already in the draft, or the intensifier is cut. A citation dump keeps every citation key and may say only a distinction the draft already states. Splitting an overlong sentence keeps negation, modality, quantifiers, and comparison direction. If a sentence needs evidence the draft does not have, mark a visible placeholder in the report and leave the claim unchanged; do not fabricate the evidence. A logic bridge may only restate a link already in the draft. Do not insert a connective to hide a contradiction.

5. **Verify invariants.** After edits, check `references/invariants.md`:
   - Every number, equation, citation key, `\ref`/`\label`, definition/assumption/theorem statement, and dataset or model name is unchanged unless the plan recorded a purely typographic fix
   - Negation, modality, quantifiers, comparison direction, and claim strength are unchanged (`may improve` must not become `improves`; `prove` must not become `show`)
   - No new scientific assertion was added
   - The two-abstract claim-lock in that file passes: short abstract versus detailed audit abstract; the detailed abstract is not in the compiled manuscript
   Run any claim-lock script already used by `patterned-prose` / `manuscript-writing`. On failure, revert the offending edit and repair, or restore `main_before.tex`.

6. **Report.** Write `reports/humanizer/changelog.md` in this order:
   - **What changed.** Both abstracts, the lemma-move list, logic joints that received a bridge already present in the draft, and prose edits grouped by tell type, with a count for each type.
   - **Left unchanged.** Blocked over-strong verbs (quote, why the recorded proof or table is weaker, sentence unchanged). Logic joints left because the two sides contradict or the draft has no link to restate. Sentences that needed a number, dataset, or source the draft does not contain, with the report placeholder. Citation keys that were kept while a dump was rewritten.
   - **Invariants.** Pass or fail against `references/invariants.md`.
   Stage C ends when the plan is executed and invariants pass. If invariants cannot be restored, stop and report; do not declare Stage C done.

## Hard rules

- Do not change theorems, proofs, tables, simulation numbers, or citations. Do not drop a citation key to shorten a bracket list.
- Do not weaken or strengthen claim verbs (`prove` must not become `show`; `may improve` must not become `improves`). Record an over-strong verb as blocked and leave it.
- Do not casualize the prose, and do not add slang, emoji, or blog transitions. A paragraph joint is not repaired by adding `Furthermore` or `Therefore` when the objects or claims do not follow.
- Do not skip `references/logic-consistency.md`. A clean section outline is not a pass on paragraph joints.
- Keep legitimate hedging and the scholarly "we."
- Do not run GPTZero or other AI detectors, and do not optimize for a detector score.
- Do not start `venue-adaptation`, and do not write a journal submission fork.
- Existing `patterned-prose` hops stay audit-only inside the review loop. They do not replace this fork.
- Skipping this module ends the pipeline at the generic manuscript. It does not open `venue-adaptation`.
- Always produce both abstracts. Never put the detailed audit abstract into the compiled manuscript.
