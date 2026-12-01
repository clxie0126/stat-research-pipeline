# Claim-Gated Manuscript Writing

## Allowed vs forbidden claims

Read from `delta/delta_spec.json` and `reports/manuscript_handoff.md`:

| Claim status / origin | In manuscript as established result? |
|---|---|
| `inherited` + locked | Yes, with citation to reference |
| `adapted` / `novel` + `ready_for_handoff` | Yes, with Stage-1 scope stated |
| `planned` | No — omit or mark as ongoing |
| `blocked` / `aspirational` | No — Discussion/future work only if mentioned |
| open high-severity ISS on a claim | Disclose or downgrade wording |

## Contribution boundary

Mirror `delta/contribution_boundary.md`:

- Inherited backbone stays attributed to the reference paper
- Novel bullets must match accepted deltas only
- Out-of-scope items (e.g. multiple testing) stay out of abstract

## Evidence binding

| Manuscript object | Required source |
|---|---|
| Theorem-like statement | `theory/statements/*` + proof module + verification verdict |
| Simulation number | `experiments/results/tables/*.csv` or summary citing it |
| Figure | script-generated file under `manuscript/figures/` |
| Comparison claim vs reference | citation + contribution boundary language |

If evidence is missing, write “pending” in a draft comment or omit the sentence — do not approximate.

## Disclosures required when verdict is PASS_WITH_CONDITIONS

Somewhere visible (setup footnote, remark, or discussion):

- fixed-\(d\) / \(B=1\) lock
- known-\(\epsilon\) studentization assumption if used
- B-rated proof tags not expanded
- simulation regimes that weaken a hypothesis (e.g. mild H-S3)

## Section-to-claim checklist (adapt ids)

Before finishing a draft pass, check:

- [ ] Intro contributions ↔ accepted deltas only
- [ ] Each main theorem paragraph ↔ ready claim ids
- [ ] Experiment section ↔ table paths
- [ ] No blocked claim appears as a result
- [ ] Bibliography contains the reference paper and used seeds

## Style notes for statistics manuscripts

- Prefer precise quantifiers over hype (“first”, “proves completely”) when conditions remain
- Keep algorithmic track (Quantized SGD) and classical track (OLS) visually separated
- State null/alternative and studentization clearly before reporting Type I/power
