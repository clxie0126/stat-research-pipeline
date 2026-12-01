---
name: literature-evidence
description: >
  Build a pre-manuscript literature landscape and overlap map for
  reference-grounded research deltas using citation seeds, arXiv MCP when
  connected, Semantic Scholar, and OpenAlex-backed discovery. Use after ingest/draft deltas
  when planning novelty, competitor positioning, or citation duties; after
  proposal-bootstrap theory-spec when the user asks to continue; or when the
  user asks for a literature map, landscape check, or early novelty
  scan. A filled citation map / downloaded PDFs is not a completed landscape.
  Does not edit the manuscript, open REV-* findings, or replace
  peer-review's post-draft literature checks.
---

# Literature Evidence (Pre-Manuscript Landscape)

## Core standard

- Run **before** locking high-stakes `accepted` deltas / novel claims when possible.
- Produce a bounded **landscape map**, not a proof of firstness.
- Prefer primary records (DOI / arXiv / publisher) for decisive comparators.
- Keep conclusions `provisional` unless decisive full text was inspected.
- This skill is for **topic selection and citation planning**. Manuscript referee
  novelty and citation audits remain in `peer-review` and must still run later.
- Do **not** edit `manuscript/main.tex`, peer-review ledgers, or revision trackers.

## When to run

Upstream ready when at least one holds:

1. `digest/citation_seeds.json` exists (from `reference-grounded-research` ingest)
2. draft or proposed items exist in `delta/delta_spec.json`
3. user asks for landscape / early novelty / competitor map
4. `proposal-bootstrap` finished theory-spec — **run this hop** under `auto_continue_recommended` (no 「继续」)

Recommended companions:

- `digest/reference_digest.md`
- `delta/contribution_boundary.md`
- `inputs/research_idea.md`
- `inputs/research_proposal_*.md` and `inputs/proposal_manifest.json` when present
- downloaded citation-map PDFs under `inputs/` and `inputs/optional/`

Do **not** skip this skill because the proposal already has a citation table. If deltas were `accepted` with `acceptance_basis: research_proposal`, the map may still `defer` / `narrow_claim` / `kill_candidate`. Under `auto_continue_recommended`: `crowded` → `narrow_claim` or `defer` (log, no chat); `anticipated` / `kill_candidate` → stop and ask. Do not wait for 「继续」 to start this hop after theory-spec.

## Depth

| Mode | Use when | Expectation |
|---|---|---|
| **Narrow** | default / Focused blueprint | 3–6 query families; map top comparators per proposed delta; overlap labels for accepted candidates |
| **Deep** | Full blueprint or user asks | all Narrow outputs + denser queries + `reports/novelty_check.md` claim-by-claim notes |

If network / API keys unavailable: still write the map with `coverage: unassessed` or `provisional`, list intended queries, and do not invent external titles. Keys live in `.cursor/secrets/semantic_scholar.env` and `.cursor/secrets/openalex.env` (or the matching environment variables).

## Load references only when needed

| Need | Read |
|---|---|
| Map structure, overlap labels, gates | [landscape-protocol.md](references/landscape-protocol.md) |
| Query families, arXiv MCP, Semantic Scholar, OpenAlex, evidence ceilings | [search-operations.md](references/search-operations.md) |
| JSON contract | [landscape_map.json](assets/templates/landscape_map.json) |
| Readable report skeleton | [LANDSCAPE_REPORT.md](assets/templates/LANDSCAPE_REPORT.md) |
| Compact search log | [search_log.json](assets/templates/search_log.json) |

## Workspace artifacts

Default root: `workspace/reference-grounded/`

```text
exploration/
├── landscape_map.json       # authoritative overlap map
├── search_log.json          # queries + raw discovery notes
└── status.json              # optional gate flags
reports/
└── novelty_check.md         # required for Deep; optional readable for Narrow
digest/citation_seeds.json   # input
delta/delta_spec.json        # input (proposed/accepted deltas)
```

## Workflow

### 1. Scope claims to map

From `delta_spec.json` + idea brief, list 1–5 **claim bundles** to position
(usually one per proposed/accepted delta, plus the reference paper itself).

For each bundle record: target, regime, construction, guarantee, and the
**delta vs reference** (not only absolute novelty).

### 2. Seed and search

1. Start from `digest/citation_seeds.json` (`core_citations` + `expansion_queries`).
2. Run discovery **arXiv MCP first** when the `arxiv` server is connected
   (`search_papers` → section/LaTeX read for shortlisted comparators →
   `citation_graph` as needed). Then Semantic Scholar (relevance + similar /
   citing neighborhood). Use OpenAlex when MCP is down, S2 is thin, or the
   neighborhood is journal-only / author-id based (wrappers do not modify
   peer-review files):

```bash
python .cursor/skills/literature-evidence/scripts/run_semantic_scholar_search.py \
  "query text" --limit 20 --year-from 2015
python .cursor/skills/literature-evidence/scripts/run_semantic_scholar_search.py \
  --similar ARXIV:1708.06633 --limit 15
python .cursor/skills/literature-evidence/scripts/run_openalex_search.py \
  "query text" --limit 20 --year-from 2015
```

3. Persist compact results into `exploration/search_log.json` (`source`:
   `arxiv-mcp`, `semantic-scholar`, `openalex`, or a `+` join of those run).
4. Follow [search-operations.md](references/search-operations.md) for query
   families, dedupe, and evidence ceilings.

### 3. Build the landscape map

Write `exploration/landscape_map.json` from the template. Every proposed or
accepted delta in scope needs an entry under `delta_overlap` with:

- `overlap_status`
- closest comparators (with identifiers when known)
- `citation_duty` notes
- `recommendation` ∈ {`pursue`, `narrow_claim`, `defer`, `kill_candidate`}

Also fill `neighborhood` (clustered nearby lines of work) and
`coverage` ∈ {`unassessed`, `provisional`, `decisive_subset`}.

Validate:

```bash
python .cursor/skills/literature-evidence/scripts/validate_landscape_map.py \
  workspace/reference-grounded/exploration/landscape_map.json
```

### 4. Readable report

- **Narrow:** short `reports/novelty_check.md` or a landscape section inside
  `reports/final_blueprint.md` is enough if the JSON validates.
- **Deep:** full `reports/novelty_check.md` using [LANDSCAPE_REPORT.md](assets/templates/LANDSCAPE_REPORT.md).

Never write “this is the first paper on X” unless the search boundary and
evidence ceiling explicitly support a weaker, bounded wording.

### 5. Gate and hand back

Update `exploration/status.json` (create if missing):

```json
{
  "literature_evidence_complete": true,
  "depth": "narrow",
  "coverage": "provisional",
  "landscape_map": "exploration/landscape_map.json",
  "blocking_crowded_deltas": [],
  "updated_at": "ISO-8601"
}
```

Set `delta_spec.handoff.literature_evidence` to `true` only when the map
validates and every **accepted** delta in scope has a non-`unknown`
`overlap_status` **or** an explicit `unknown` with reason `search_unavailable`
/ `needs_full_text`.

Handoff:

| Output | Next |
|---|---|
| crowded / kill_candidate on a proposed delta | return to `reference-grounded-research` (revise or defer delta) |
| pursue / narrow_claim | continue blueprint → `theory-specification` / plans |
| Deep novelty notes | cite duties into `contribution_boundary.md` |
| compilable manuscript later | `peer-review` still runs its own literature checks |

## Relationship to peer-review

| Concern | This skill | `peer-review` |
|---|---|---|
| When | blueprint / delta selection | after compilable draft |
| Artifact | `exploration/landscape_map.json` | `R{n}/novelty_search.json` + `REV-*` |
| May edit manuscript? | no | no |
| Opens findings? | no | yes |
| Blocks submission? | no (only advises delta accept/defer) | yes via `blocks_submission` |

Do not skip peer-review novelty because an early landscape exists. Early maps
may be stale relative to the submitted claims.

## Nonnegotiable boundaries

- Do not fabricate papers, DOIs, or abstracts.
- Do not mark absolute novelty as proven from a failed search.
- Do not open or close `REV-*` ids.
- Do not weaken or strengthen theorem statements; only advise claim scope.
- Do not treat citation counts as conceptual closeness.

## Example triggers

- “对当前 delta 做文献地图 / landscape”
- “选题前查一下有没有人做过量化 SGD 推断”
- “Run literature-evidence narrow map before accepting deltas”
- “Full blueprint 需要 novelty_check”
- “proposal-bootstrap 之后做 Narrow landscape”
