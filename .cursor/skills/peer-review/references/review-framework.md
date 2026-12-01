# Statistical Review Framework

Use these axes after the first-reader pass. Prioritize issues that threaten the claim chain. Open `REV-*` findings for actionable defects.

## 1. Contribution identity and positioning

Ask whether a statistically trained reader can state one central contribution after the abstract and introduction.

Check:

- meaningful statistical / inferential / computational / interpretive target;
- gap as missing capability, not only asserted absence of papers;
- dependency chain among identity, estimator, theorem, and application;
- claimed distinction located precisely (target, regime, construction, guarantee, evidence, interpretation);
- fair description of closest cited literature;
- when novelty is in scope, whether external search finds closer work.

Distinguish clarity of positioning from actual novelty. Without external comparison, assess positioning only and label substantive novelty unassessed.

## 2. Statistical target and method

Reconstruct separately:

1. population target or scientific quantity
2. identification / oracle object
3. feasible estimator or procedure
4. nuisance or plug-in approximation
5. numerical implementation
6. reported empirical output

Ask whether the algorithm implements the stated estimator, whether the main theorem applies to the implemented object, and whether tuning/choices have statistical meaning.

## 3. Assumptions, validity, and theory

Group assumptions by role: scientific/identifying; statistical/asymptotic; computational; proof-dependent regularity.

For the theorem story: foundational vs central vs refinement; scopes and quantifiers; oracle vs feasible; interpretation match; limitations stated with the claim.

**Referee depth only:** unclear proof ≠ incorrect proof. Proof-level objections must identify the unsupported step or dependency at manuscript level, or reference an ISS from `proof-verification`. Do not perform exhaustive line audit here.

## 4. Numerical evidence and application

Map each central claim:

| Claim | Provenance | Support status | Required support | Evidence shown | Gap |
|---|---|---|---|---|---|

Evaluate metrics, uncertainty, competitors, information budgets, robustness, Monte Carlo error, and reproducibility details. Do not treat agreement on one observed dataset as accuracy validation when truth is unavailable.

## 5. Exposition, navigation, and reproducibility

Assess whether the reader can recover the central claim and boundary, section roles, notation, theorem purposes, and the route from assumptions to guarantee to evidence. Use [sequential-reading.md](sequential-reading.md) for order failures.

Report exposition problems only when they materially affect comprehension of a consequential claim, claim traceability, validity assessment, evidentiary interpretation, reproducibility, or reviewer confidence.

## 6. Priority synthesis

Default rank:

1. correctness, validity, or target mismatch
2. contribution identity and novelty positioning
3. assumptions and theorem–method alignment
4. evidence for the headline claim
5. application meaning and practical calibration
6. consequential exposition / navigation / reproducibility

Remedy types must match the ledger: rewrite, reanalysis, new_theory, new_experiment, verification, author_decision.
