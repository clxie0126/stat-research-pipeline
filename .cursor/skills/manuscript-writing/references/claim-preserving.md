# Claim-Preserving Register

Adapted in spirit from rigorous statistics-paper writing practice; wording is project-specific.

## Meaning lock

Before returning any clean revision or new paragraph that states a technical claim, retain:

- named objects and targets
- quantifiers and conditioning
- convergence / distributional mode (`in probability`, `a.s.`, `in distribution`)
- oracle vs feasible status
- citation anchors for inherited results
- Stage-1 scope (fixed \(d\), \(B=1\), known \(\epsilon\), etc.)

A fluent paraphrase that drops any of the above is a **failed** edit. The same lock applies to DAI / venue-voice rewrites ([dai-apply.md](dai-apply.md)).

## Label scientific force correctly

| Force | Allowed verbs (examples) |
|---|---|
| Proved under stated assumptions | establish, prove, show (only if proof status allows) |
| Empirically observed | observe, report, find in simulations |
| Qualitative / schematic | suggest, indicate, organize |
| Conditional / B-rated | sketch, provide a structural decomposition, leave conditional |

Never upgrade empirical observations to theorems, or B-rated sketches to complete CLTs. Never downgrade a verb to sound more careful. `prove` must not become `show`, and `suggest` must not become `prove`, in a prose rewrite. If the verb is stronger than the recorded proof, test, or table, label **Unverified dependency:** and leave the force unchanged.

Unclumping a citation list keeps every citation key. Replacing an empty intensifier or a vague magnitude uses a number, dataset, or baseline already in the draft. Splitting an overlong sentence keeps negation, modality, quantifiers, and comparison direction.

## Unverified dependency

If presentation exposes a possible substantive gap (missing assumption, conflicting definition, unsupported citation strength), label it **Unverified dependency:** and ask for author input or defer. Do not silently invent a fix.

## Proof-completion rhetoric

In appendix proof sketches, avoid empty closure lines such as “this proves the theorem” / “this completes the proof” unless they carry mathematical content. Prefer: “This is the stated conclusion under the recorded assumptions.”

## Presentation diagnosis (allowed)

You may flag:

- thin related work
- discussion that only restates results
- notation inconsistency
- claim-strength mismatches in prose

You may **not**:

- declare the paper rejected/accepted
- assert a proof step is mathematically false without `proof-verification` artifacts
- invent counterexamples or unrun simulations
