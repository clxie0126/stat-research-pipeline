# Publication-Backed Novelty Verification

Adapted from `stat-paper-reviewer`. External search supports findings; it does not replace the `REV-*` ledger.

## 1. Decompose the claim

Extract each central novelty claim from the abstract, introduction, related work, method, and theory. Decompose it into:

- target or scientific question;
- data, information, and statistical regime;
- construction, estimator, representation, or algorithm;
- identifying and regularity assumptions;
- guarantee or formal conclusion;
- computational property;
- empirical or application scope.

Do not search only the proposed method name. New terminology may hide an established idea, while similar terminology may refer to a different target.

For reference-grounded projects, also decompose the claimed **delta vs the reference paper** separately from absolute novelty.

## 2. Build a verified comparison set

Follow [academic-search-operations.md](academic-search-operations.md). Start with the manuscript's claim-bearing citations, then search for uncited close work.

Keep these questions separate:

1. Does the cited or discovered publication exist with the reported metadata?
2. Does its content support the statement attached to it?
3. How closely does it overlap with the manuscript's claimed contribution?

Use full text when the distinction depends on assumptions, theorem scope, algorithm details, or empirical design. Do not use search snippets or citation counts as evidence of conceptual closeness.

## 3. Compare the contributions

| Work | Status and date | Target/regime | Main construction | Assumptions | Guarantee | Evidence/application | Overlap and distinction | Cited? |
|---|---|---|---|---|---|---|---|---|

Report separate fields:

- **Evidence coverage:** decisive full text inspected, abstract-limited, metadata-only, or not assessed
- **Overlap status:** distinction supported; narrower than claimed; anticipated by cited work; challenged by uncited close work; or indeterminate
- **Contribution form:** new target, construction, guarantee, evidence, application, combination, implementation, proof, extension, or interpretation
- **Citation status:** `cited by the manuscript` | `found independently and uncited` | `supplied in the packet and uncited` | not assessable

When no closer publication is identified, say:

> No closer work was identified within the documented search boundary.

Do not translate this into proof that the paper is first or unique.

## 4. Report a bounded conclusion

Report: exact claim assessed, citations verified, closest external publications, substantive comparison, evidence-coverage level, sources and query concepts, search date, access limits, and calibrated conclusion.

For every decisive publication, expose both axes:

- `Verification status:` verified / mismatch / not_found / packet-only (`not independently verified`) / manual_needed
- `Discovery/citation status:` cited by the manuscript / found independently and uncited / supplied in the packet and uncited

Keep first-reader and literature judgments separate. Persist search logs under `reports/peer-review/R{n}/novelty_search.json` when arXiv MCP, Semantic Scholar, OpenAlex, or other tools were used.

If no external comparison was performed, label literature-supported novelty `unassessed` and judge positioning clarity only.
