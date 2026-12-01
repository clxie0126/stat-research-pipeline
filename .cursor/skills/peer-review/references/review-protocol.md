# Peer Review Protocol

## Report structure (Full)

1. **Review setup** — materials, round, assessment boundary, one-sentence paper claim
2. **Overall recommendation** — one label + 3–6 sentence justification; optional readiness category
3. **Requested scorecard** — only if user asked; see [scoring-rubric.md](scoring-rubric.md)
4. **Summary for the editor** — contribution in plain language; main obstacle
5. **Main strengths** — up to 3 concrete strengths (omit if none)
6. **Priority findings** — Critical → Major → selected Minor, each citing `REV-R*-*`
7. **First-reader sequence** — delayed definitions / earliest failures when consequential
8. **Novelty and citation evidence** — when assessed; else state `unassessed`
9. **Experiments and evidence** — claim × provenance × support status
10. **Theory / proof referee notes** — high-level; defer line audits to `proof-verification`
11. **Broad-interest lens** — only when requested or selective/general venue named
12. **Writing / organization** — clarity, claim traceability, overclaim risk; optional `patterned_prose` minors (cliché / cadence / pipeline jargon / template structure) pointing to `patterned-prose`
13. **Assessment boundary** — what was not checked
14. **Revision sequence** — ordered actions referencing finding ids

For readiness-memo-first requests, lead with the action structure in [report-formats.md](report-formats.md), then attach the same ledger.

## Fact base: provenance × support status

Label material claims on two independent axes. Do not collapse them.

| Provenance | Meaning |
|---|---|
| `manuscript_assertion` | Stated in the paper without demonstrated support in the reviewed material |
| `manuscript_demonstration` | Supported by a theorem, proof sketch, table, figure, or explicit derivation in the manuscript |
| `reviewer_inference` | Reviewer-constructed implication; never treat as manuscript fact |
| `verified_external` | Confirmed against an external record or full text |

| Support status | Meaning |
|---|---|
| `established` | Evidence in the reviewed scope adequately supports the claim |
| `partially_supported` | Some support exists; a material gap remains |
| `challenged` | Evidence contradicts or undermines the claim |
| `not_established` | Claim is material but lacks needed support |
| `unassessed` | Outside reviewed scope or verification not performed |

Compact claim map (include in report when helpful):

| Claim | Provenance | Support status | Required support | Evidence shown | Gap |
|---|---|---|---|---|---|

Use the same labels in finding `evidence_status` when present.

## Finding anatomy

### [Severity] Title (`REV-R1-01`)

- **Location:** section / theorem / figure / table / manuscript-wide
- **Evidence:** what the manuscript states or shows
- **Evidence status:** provenance × support status
- **Reader sequence:** what was known at that point (when relevant)
- **Concern:** exact mismatch or omission
- **Why it matters:** validity, novelty, level/power interpretation, or reviewer trust
- **Edit specification:** required change and acceptance criterion
- **Remedy type:** rewrite / reanalysis / new_theory / new_experiment / verification / author_decision

## Severity guide

| Severity | Use when | `blocks_submission` |
|---|---|---|
| `critical` | Central claim unsupported, wrong theorem use, blocked claim sold as result, fatal experiment contradiction | usually `true` |
| `major` | Important gap, missing disclosure of Stage-1 locks/conditions, weak local-power story, unclear novelty vs reference, delayed definition that breaks the claim chain | often `true` |
| `minor` | Fixable clarity, missing citation, table wording, organization, patterned-prose / venue-voice tells | usually `false` |
| `typo` | Local language/notation glitch | `false` |

Map upstream "Moderate" concerns to `major` if they impair interpretation of a central claim, otherwise `minor`.

## Scorecard

Include only when the user requests scores. Follow [scoring-rubric.md](scoring-rubric.md).

Default dimensions (integer 1–5 or `N/A`):

- Contribution identity and positioning
- Literature-supported novelty (requires external comparison; else `N/A`)
- Statistical validity and assumptions
- Method–theory coherence
- Evidence and reproducibility
- Interpretation and relevance
- Reviewer readability
- Broad significance (only if that lens is in scope)

Do not average into a fake accept probability unless the user explicitly requests a judgmental forecast and it is labeled as such.

## Pre-submission checklist (always scan)

- [ ] Contributions match accepted deltas / ready claims
- [ ] Blocked claims not presented as theorems
- [ ] Stage locks disclosed
- [ ] Simulation numbers trace to tables
- [ ] Limitations mention open ISS / B-rated proof tags when relevant
- [ ] Reference paper credited for inherited backbone
- [ ] Central citations exist / match metadata (when novelty in scope)
- [ ] First-reader delayed definitions do not hide the main object
- [ ] Residual LLM-patterned prose in Abstract/main body, if flagged, is `patterned_prose` minor only (never a blocker)

## Patterned prose (optional minors)

On a full review, scan Abstract + main body for venue-voice failures: clichés, cadence stacks, pipeline jargon, template openers. If they would make a referee suspect LLM boilerplate:

- Open a `minor` finding with `category: patterned_prose` and `blocks_submission: false`
- `edit_specification` must name skill `patterned-prose` and state the tell + what to keep (math, numbers, citations, quantifiers)
- Concern names the **tell**, not “this is AI-generated”
- Do not estimate AI-use probabilities
- Do not scan Appendix or author responses for this category

Orchestra will run `patterned-prose` after the revise hop when such minors exist.

## Relationship to proof-verification

- `proof-verification`: source-locked proof audit, ISS ids, allow/deny gates
- `peer-review`: submission-facing referee critique, REV ids, revision sequence

Peer-review may comment on assumption–theorem–evidence alignment at referee depth. It must not re-derive line-by-line proof audits. If a proof ISS is still open and the manuscript overclaims, open a REV finding that **references** the ISS id.
