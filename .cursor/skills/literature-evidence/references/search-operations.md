# Search Operations (Blueprint Phase)

Discovery support for `literature-evidence`. Same evidence ceilings as careful
scholarly practice; different artifact path than peer-review.

## 1. Define the search boundary

Record in `exploration/search_log.json`:

- claim bundles / delta ids under assessment
- sources searched and search date
- publication types/years that matter
- access limits (API key missing, no full text, etc.)

Do not paste confidential manuscript prose into remote APIs. Prefer short
technical query phrases.

## 2. Preferred evidence

| Need | Preferred evidence |
|---|---|
| DOI / venue metadata | Crossref, publisher, DOI resolver |
| Stats / ML preprint | **arXiv MCP** `search_papers`, then later journal version |
| Decisive preprint content | **arXiv MCP** `get_paper_latex_section` / `read_paper_section` |
| Citation neighborhood | **Semantic Scholar** `--similar` / `--citations` / `--references`, or arXiv MCP `citation_graph` |
| Broad discovery beyond arXiv | Semantic Scholar, then OpenAlex, then primary-record verification |

Use general web search only to locate official records.

## 3. Evidence ceilings

- **Metadata:** existence, identifiers, venue, dates
- **Abstract:** coarse relevance; usually cannot settle theorem-strength distinctions
- **Decisive content:** method / assumptions / guarantee inspected

Failure to find close work is negative search evidence inside the boundary, not
proof of priority.

## 4. Query families

Build compact searches from each claim bundle:

1. target + statistical regime
2. construction + synonyms (e.g. quantized SGD / low-precision / compressed gradients)
3. guarantee + key assumptions (CLT / asymptotic normality / local power)
4. application or data type + inferential objective (testing vs risk)
5. diagnostic phrases that are truly distinctive

Also run the `expansion_queries` from `digest/citation_seeds.json` when present.

Deduplicate by DOI, then arXiv id, then normalized title/year/first author.
Link preprint and journal versions.

## 5. arXiv MCP (preferred when connected)

If Cursor exposes `arxiv` MCP tools, search and inspect there before Semantic Scholar / OpenAlex.
Use short technical phrases, not confidential manuscript prose.

1. `search_papers` with 2–4 concepts, quoted phrases, and categories
   (`stat.ML`, `stat.ME`, `math.ST`, `cs.LG`). Paginate; keep abstracts compact
   unless triage needs `abstract_mode: "full"`.
2. For a shortlist, `download_paper` + `read_paper_section`, or
   `get_paper_latex_section` when the delta hinges on assumptions or theorems.
3. `citation_graph` on the closest 1–3 comparators.
4. Log paper ids and queries in `exploration/search_log.json`.

If MCP is disconnected or a comparator has no arXiv record, continue with
Semantic Scholar and OpenAlex below and record that limit.

## 6. Semantic Scholar wrapper

Run after arXiv MCP (or immediately if MCP is down). The wrapper forwards to
`.cursor/skills/peer-review/scripts/semantic_scholar_search.py` and does not
modify peer-review files:

```bash
python .cursor/skills/literature-evidence/scripts/run_semantic_scholar_search.py \
  "quantized SGD asymptotic normality linear regression" --limit 20

python .cursor/skills/literature-evidence/scripts/run_semantic_scholar_search.py \
  "hypothesis testing after quantization low-precision training" \
  --limit 20 --year-from 2018

python .cursor/skills/literature-evidence/scripts/run_semantic_scholar_search.py \
  --similar ARXIV:1708.06633 --limit 15
```

Pass `--api-key`, set `SEMANTIC_SCHOLAR_API_KEY`, or keep
`.cursor/secrets/semantic_scholar.env`. Run queries sequentially (~1 rps).
Do not submit confidential manuscript prose.

## 7. OpenAlex wrapper

This skill reuses the existing OpenAlex client **without modifying** peer-review
files. Use it for journal-only / author-id questions, or when S2 is thin:

```bash
python .cursor/skills/literature-evidence/scripts/run_openalex_search.py \
  "quantized SGD asymptotic normality linear regression" --limit 20

python .cursor/skills/literature-evidence/scripts/run_openalex_search.py \
  "hypothesis testing after quantization low-precision training" \
  --limit 20 --year-from 2018 --sort relevance_score
```

Pass `--api-key`, set `OPENALEX_API_KEY`, or keep `.cursor/secrets/openalex.env`.
The wrapper forwards to `.cursor/skills/peer-review/scripts/academic_search.py`.

If a Semantic Scholar or OpenAlex call fails (no key, network, HTTP 429):

1. log the failure in `search_log.json`
2. set landscape `coverage` to `unassessed` or keep `provisional`
3. continue with the other backends, citation seeds, and user-supplied comparators

## 8. Persist logs

`exploration/search_log.json` minimum shape: see
[search_log.json](../assets/templates/search_log.json).

Unlike peer-review, do **not** write under `reports/peer-review/R{n}/`. Keep
blueprint-phase logs under `exploration/` so review rounds stay independent.

## 9. Stop rule

Stop after applicable query families are tried and two materially different
refinements add no comparator that changes an overlap label. Do not claim an
exhaustive literature review.
