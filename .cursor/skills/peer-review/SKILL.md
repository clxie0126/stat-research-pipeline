---
name: peer-review
description: >
  Produce an independent conference/journal-style referee report for a
  statistics or data-science manuscript, with stable finding IDs that drive
  later revision rounds. Use after a compilable draft exists, or when the user
  asks for peer review, referee report, major/minor comments, revision-oriented
  critique, novelty/citation check, first-reader sequence review, broad-interest
  assessment, scoring, or a pre-submission readiness memo. Diagnoses only; does
    not edit main.tex. Supports multi-round review against an author response and
  open findings ledger, plus arXiv MCP (preferred), Semantic Scholar, and
  OpenAlex-backed literature discovery when configured.
---

# Peer Review

## Core standard

- Act as an independent referee / AE, **not** as a co-author.
- Output a structured report + machine-readable findings ledger. **Do not edit** the live `main.tex` (generic `manuscript/main.tex` or a venue-fork root `main.tex`) in this skill.
- Every actionable objection gets a stable id (`REV-R{round}-{nn}`) so `manuscript-writing` can revise and later rounds can re-check.
- Prefer **loop compatibility** over single-shot elegance: `REV-*` ids, `review_findings.json`, `revision_tracker.json`, author responses, and `blocks_submission` remain authoritative for `research-orchestra`.
- Judge the paper as submitted: claims, proofs (**referee depth only**), experiments, writing, contribution boundary, and (when in scope) novelty vs real publications.
- Do not invent missing theorems, simulations, or citations. If evidence is absent, say so and open a finding.
- Separate this skill from `proof-verification` (line-by-line proof audit) and from `manuscript-writing` (edits).

## When to run

Upstream ready when at least one holds:

1. `manuscript/main.tex` (preferably also `main.pdf`) exists
2. user provides a manuscript path explicitly
3. re-review after an author response / revision round
4. venue fork: `{workspace}/venue_profile.json` + `{workspace}/main.tex` (`research-orchestra --workspace` is the fork root)

Recommended companions (read if present):

- `reports/manuscript_handoff.md`
- `delta/delta_spec.json` / contribution boundary
- `verification/proof_verification_report.md`
- `verification/result_verification_report.md`
- `experiments/results/fullish_summary.md`

## Depth and review modes

| Mode | Use when | Output emphasis |
|---|---|---|
| **Triage** | quick gate | readiness memo + top blocking findings |
| **Full** | default | integrated referee report + ledger |
| **Re-review** | after author response | verify prior opens; new ids only for new defects |
| **Readiness memo** | user asks pre-submission | action-first memo; still emit ledger if majors exist |
| **Focused** | one section/concern | bounded findings; no fake paper-level accept |

Recommendation labels (use one in the ledger):

- `accept`
- `minor_revision`
- `major_revision`
- `reject`
- `revise_before_external_review` (internal pre-submission)

Optional qualitative readiness categories (report prose; do not replace recommendation):

- ready for external review
- promising, but revise before submission
- substantial development required
- central claim not yet established
- assessment incomplete from supplied material

Do **not** require a venue lens. If the user names a venue or asks about selective / broad-interest fit, apply [broad-interest-lens.md](references/broad-interest-lens.md) as an optional section, not as a mandatory routing field.

## Load references only when needed

| Need | Read |
|---|---|
| Report structure, finding anatomy, severity, fact base | [review-protocol.md](references/review-protocol.md) |
| Statistical claim-chain axes | [review-framework.md](references/review-framework.md) |
| First-reader / delayed definition | [sequential-reading.md](references/sequential-reading.md) |
| Novelty + citation external check | [novelty-verification.md](references/novelty-verification.md), [academic-search-operations.md](references/academic-search-operations.md) |
| Broad-interest / high-impact framing | [broad-interest-lens.md](references/broad-interest-lens.md) |
| Numerical scores | [scoring-rubric.md](references/scoring-rubric.md) |
| Readiness memo / report sections | [report-formats.md](references/report-formats.md) |
| Multi-round revision loop with writing skill | [revision-loop.md](references/revision-loop.md) |
| Markdown report skeleton | [PEER_REVIEW_REPORT.md](assets/templates/PEER_REVIEW_REPORT.md) |
| Findings JSON contract | [review_findings.json](assets/templates/review_findings.json) |
| Author response skeleton | [AUTHOR_RESPONSE.md](assets/templates/AUTHOR_RESPONSE.md) |

## Workspace layout

```text
reports/peer-review/
├── R1/
│   ├── report.md                 # human-readable referee report
│   ├── review_findings.json      # authoritative finding ledger
│   ├── novelty_search.json       # optional arXiv / S2 / OpenAlex search log
│   └── meta.json                 # round metadata
├── R2/
│   ├── report.md
│   ├── review_findings.json
│   └── meta.json
├── revision_tracker.json         # cross-round open/closed status
├── loop_state.json               # orchestra (if active)
└── author_response_R1.md
```

Default manuscript root: `workspace/reference-grounded/`.

On a venue fork, `{workspace}` is `{paper}/submissions/<slug>/`. Review `{workspace}/main.tex` (and `supplement.tex` only for cut / self-containment consistency). Write reports under `{workspace}/reports/peer-review/`. Do **not** copy `REV-*` into the generic paper-root tracker. If `venue_profile.json` exists, named-venue fit from that profile is in scope (the user already named the venue).

## Workflow

### 1. Establish round and assessment boundary

- If no prior review: start `R1`
- If `reports/peer-review/revision_tracker.json` exists with open items and user asks to re-review: start `R{n+1}`
- Record manuscript path, PDF if any, materials present/missing, and one-sentence claim in `meta.json`
- Do **not** invent a venue posture; record only what the user supplied

### 2. First-reader pass (before literature search)

Read abstract → intro contributions → setup/locks → main theorems → experiments → discussion/limitations → appendix claims **in order**.

Use [sequential-reading.md](references/sequential-reading.md). Record delayed definitions / missing preflight at the **earliest** failure point. Preserve this record when later sections or external search add knowledge a first reader would not have.

Cross-check contribution bullets against `ready_for_handoff` / blocked claims when handoff files exist.

### 3. Shared fact base (provenance × support)

For each material claim in the claim chain, label two independent axes:

1. **Provenance:** `manuscript_assertion` | `manuscript_demonstration` | `reviewer_inference` | `verified_external`
2. **Support status:** `established` | `partially_supported` | `challenged` | `not_established` | `unassessed`

Do not treat an assertion as established merely because it appears in the manuscript. Keep first-reader observations separate from post-reconstruction conclusions. See [review-protocol.md](references/review-protocol.md).

### 4. Novelty / citation check when in scope

In scope for **full** or **pre-submission** reviews, or whenever the user asks about novelty, originality, priority, related work, or citation support.

Follow [novelty-verification.md](references/novelty-verification.md) and [academic-search-operations.md](references/academic-search-operations.md):

1. verify central claim-bearing citations
2. search for uncited close work (**arXiv MCP first**, then Semantic Scholar, then OpenAlex)
3. compare contributions, not vocabulary
4. keep novelty conclusion **bounded / provisional** when coverage is thin

If no external comparison was performed, label substantive novelty `unassessed` and still judge **positioning clarity**.

When the `arxiv` MCP server is connected, follow [academic-search-operations.md](references/academic-search-operations.md) section 6: `search_papers` → `download_paper` / `get_paper_latex_section` for decisive comparators → `citation_graph` when a neighborhood is needed. Do not treat MCP search hits as established overlap until the relevant theorem/assumption text is inspected.

Then run Semantic Scholar (relevance + similar / citation neighborhood). Scripts auto-load `.cursor/secrets/semantic_scholar.env` or `SEMANTIC_SCHOLAR_API_KEY`:

```bash
python .cursor/skills/peer-review/scripts/semantic_scholar_search.py "query terms" --limit 20
python .cursor/skills/peer-review/scripts/semantic_scholar_search.py --similar ARXIV:1708.06633 --limit 15
```

OpenAlex remains the journal / author-id fallback when MCP is down or a comparator is journal-only:

```bash
python .cursor/skills/peer-review/scripts/academic_search.py "query terms" --limit 20
```

Prefer keys in `.cursor/secrets/` (`semantic_scholar.env`, `openalex.env`) or the matching environment variables. Persist a compact search log as `R{n}/novelty_search.json` when searches were run. Set `source` to the combination actually used, e.g. `arxiv-mcp+semantic-scholar+openalex`. Decisive comparators must be verified against DOI / arXiv / publisher records before a strong overlap finding.

### 5. Diagnose claim chain (referee depth)

Private one-line diagnosis:

> The paper claims **X** through **Y**; strongest at **A**, most vulnerable at **B**.

Evaluate: `problem -> target -> gap -> construction -> guarantee -> evidence -> interpretation -> boundary`.

Use [review-framework.md](references/review-framework.md). For theory: judge assumption–theorem–evidence alignment and proof-sketch transparency. **Do not** perform line-by-line proof audit; if an open ISS exists and the draft overclaims, open a REV finding that **references** the ISS id.

Optional lenses (only when requested or clearly in scope):

- broad-interest / high-impact framing → [broad-interest-lens.md](references/broad-interest-lens.md)
- numerical scores → [scoring-rubric.md](references/scoring-rubric.md) (default: no scores)

### 6. Emit findings ledger first (authoritative)

Write `reports/peer-review/R{n}/review_findings.json` using the template contract.

Each finding must include:

- `id` (e.g. `REV-R1-01`)
- `severity`: `critical` | `major` | `minor` | `typo`
- `location`
- `evidence`
- `concern`
- `why_it_matters`
- `edit_specification` (what must change — **not** insert-ready prose)
- `remedy_type`: `rewrite` | `reanalysis` | `new_theory` | `new_experiment` | `verification` | `author_decision`
- `blocks_submission`: bool
- `status`: `open` for new findings

Recommended optional fields (include when assessed):

- `evidence_status`: `{ "provenance": "...", "support_status": "..." }`
- `reader_sequence`: earliest failure / delayed resolution note
- `category`: e.g. `validity` | `novelty` | `evidence` | `exposition` | `citation` | `broad_interest` | `patterned_prose`
- For `patterned_prose`: `severity` is `minor`, `blocks_submission` is `false`, and `edit_specification` must name skill `patterned-prose` (specific tell + keep-list). Do not estimate AI-use probabilities. Do not write “this is AI-generated” as the concern.

Validate:

```bash
python .cursor/skills/peer-review/scripts/validate_review_findings.py workspace/reference-grounded/reports/peer-review/R1/review_findings.json
```

### 7. Write the human report from the ledger

Create `report.md` from [PEER_REVIEW_REPORT.md](assets/templates/PEER_REVIEW_REPORT.md) / [report-formats.md](references/report-formats.md).

Priority findings must reference finding ids. Include consequential first-reader and novelty sections when assessed. End with a **Revision sequence** ordered by dependency (critical/major first).

For a readiness-only request, you may lead with the readiness memo structure, but still keep `review_findings.json` as the machine contract when actionable findings exist.

### 8. Update cross-round tracker

Create/update `reports/peer-review/revision_tracker.json`:

- union of findings across rounds
- statuses: `open` | `in_progress` | `addressed` | `verified` | `wontfix` | `deferred`
- `next_action`: usually handoff to `manuscript-writing` with the open major/critical list

### 9. Stop for revision (do not edit the paper here)

Tell the user:

1. recommendation (+ optional readiness category)
2. count of critical/major/minor opens
3. path to `report.md` + `review_findings.json`
4. novelty coverage note (`assessed` / `provisional` / `unassessed`)
5. next step: if orchestra is active, follow `loop_state.phase` (`revise`, post-accept `R{k}P` polish, or stop). Otherwise run **manuscript-writing** in revision mode against open findings, then produce `author_response_R{n}.md`, then re-review. A first `accept` is not a stop when orchestra is running.

## Re-review rules

On `R{n+1}`:

1. Read `author_response_R{n}.md` and the revised manuscript (author response may be absent on a post-accept verify review that followed polish rather than a revise hop; then review the polished `main.tex` and the `R{n}P`/`R{n}V` audits)
2. For each previously open finding, set `verified`, keep `open`, or downgrade with reason
3. Only open new ids for **new** defects (do not renumber old ones)
4. Re-run novelty search only if novelty findings remain open or the contribution claim changed materially
5. Recommendation should reflect residual risk, not the original R1 score alone
6. If `loop_state.polish_role==verify_review`, this is the post-accept scientific verify: check that polish did not drift claims, and that leftover escalate DAI no longer hide a validity problem
7. If the latest patterned-prose ledger has open `escalate_to_peer_review` items, judge them scientifically and open `REV-*` only when still valid; do not copy DAI ids. An over-strong verb or an unsupported “significantly” is `category: evidence` or `validity`, not `patterned_prose`. The edit specification either points the sentence at a theorem, test, or table that already licenses the verb, or asks the author to bound the sentence to that record. It does not prescribe a style swap from `prove` to `show`.

## Nonnegotiable boundaries

- Do not modify `main.tex`, proofs, or experiment code inside this skill.
- Do not provide full replacement paragraphs; give edit specifications.
- Do not treat `PASS_WITH_CONDITIONS` as a free pass — require disclosure findings if the draft hides them.
- Do not demand out-of-scope work (e.g. blocked multiple-testing delta) as if it were Stage-1 mandatory, unless the manuscript already claims it.
- Do not close a finding as `verified` without checking the revised text/artifact.
- Do not perform exhaustive proof checking or decide mathematical correctness of every step.
- Do not infer novelty from the manuscript's own claim alone; without external comparison, mark novelty unassessed.
- Do not invent venue fit or require a venue lens field.
- Do not claim exhaustive literature search; keep search boundaries explicit.
- Patterned LLM prose may be a **minor** writing finding (`category: patterned_prose`) with an edit spec that points to `patterned-prose`. Do **not** estimate AI-use probabilities or label the paper “AI-generated.” Do **not** promote style tells to critical/major. Do **not** file an over-strong verb as `patterned_prose`.

## Handoff

| Output | Next |
|---|---|
| open critical/major findings | `manuscript-writing` revision mode + author response (or `research-orchestra` revise phase) |
| open `patterned_prose` minors only (no blockers) | still revise if budget remains; orchestra then runs `patterned-prose` |
| all blocking findings `verified` and recommendation `accept` | orchestra post-accept polish (`R{k}P` → `R{k}V`) then one scientific verify review; first `accept` is not the loop stop |
| all blocking findings `verified` and recommendation `minor_revision` | orchestra continues the revise loop until `accept` or the round cap |
| open DAI with `escalate_to_peer_review` | scientific re-review; convert to `REV-*` only if still valid after any DAI apply |
| needs new theory/experiment | return to `theory-specification` / `experiment-runner`, then revise manuscript |
| after any round when orchestra is active | update `loop_state.json` via `research-orchestra` status script |
| generic loop clean terminal stop | ask once, then `humanizer` fork; do not start `venue-adaptation` |
| scientific gap (`new_theory` / new sims) | paper-root `proof-orchestra` / `experiment-runner`; do not open a venue fork |
