# Academic Search Operations

Use this after the sequential first-reader pass so external knowledge does not overwrite the original reading record.

## 1. Define the search boundary

Record:

- the exact novelty, priority, or citation-support claim being assessed;
- manuscript sections and bibliography available;
- publication types and dates that matter;
- sources searched, search date, and access limits;
- whether full text, abstracts, or metadata alone were inspected.

Check central claim-bearing references by default. Audit the entire bibliography only when the user asks or repeated reference problems justify expansion.

## 2. Prefer structured scholarly evidence

| Need | Preferred evidence |
|---|---|
| DOI and journal metadata | Crossref, publisher page, or DOI resolver |
| Statistics / ML / CS preprint | **arXiv MCP** (`search_papers`, then versioned arXiv record) → later journal/conference record |
| Decisive preprint content | **arXiv MCP** `get_paper_latex_section` / `read_paper_section` (not abstract alone) |
| Citation neighborhood | **Semantic Scholar** `--similar` / `--citations` / `--references`, or arXiv MCP `citation_graph` |
| Broad discovery beyond arXiv | Semantic Scholar relevance search, then OpenAlex, then primary-record verification |
| Conference publication | Official proceedings, DOI, or conference archive |

Prefer primary records. Use general web search to locate official records, not as the sole basis for a strong novelty conclusion.

## 3. Apply evidence ceilings

- **Metadata:** existence, identifiers, venue, dates only
- **Abstract:** coarse relevance; usually cannot settle fine assumption/theorem distinctions
- **Decisive content:** method/theorem/assumptions/experiment inspected
- **Documented search neighborhood:** bounded novelty judgment after applicable query families

If only metadata or abstracts are available for a decisive distinction, mark that distinction provisional or unassessed. Failure to find close work is negative search evidence, not proof of firstness.

## 4. Verify the manuscript's own citations first

For each central claim-bearing citation:

1. Extract title, authors, year, venue, identifier
2. Resolve DOI, arXiv ID, or exact title + first author
3. Compare retrieved metadata with the manuscript entry
4. Classify: `verified` | `mismatch` | `not_found` | `suspicious` | `manual_needed`
5. Inspect abstract and, when material, the cited content
6. Separately judge whether the publication supports the attached statement

## 5. Search for uncited close work

Build several compact searches from the decomposed claim:

1. target + statistical regime
2. construction + synonyms
3. guarantee + key assumptions
4. application / data type + methodological objective
5. diagnostic technical phrases when genuinely distinctive

Deduplicate by DOI, then arXiv ID, then normalized title/year/first author. Treat preprint and later journal versions as linked versions.

## 6. arXiv MCP (preferred when connected)

If Cursor exposes `arxiv` MCP tools, use them **before** Semantic Scholar / OpenAlex. Do not paste confidential manuscript prose into queries; use short technical phrases.

Typical loop:

1. `search_papers` — 2–4 concepts, quoted phrases, field prefixes (`ti:`, `abs:`, `au:`), and categories such as `stat.ML`, `stat.ME`, `math.ST`, `cs.LG`. Default page is 5; raise `max_results` (cap 50) and paginate with `start=next_start`. Use `abstract_mode: "full"` only when the snippet is not enough to triage.
2. `get_abstract` — one paper after a compact search (skip if the search already returned full abstracts).
3. `download_paper` then `get_paper_outline` / `read_paper_section`, or `list_paper_latex_sections` / `get_paper_latex_section` when the claim distinction is in assumptions, theorems, or proofs. Page with `next_start`; do not request unbounded full text unless necessary.
4. `citation_graph` — references and citing papers for a shortlist of decisive comparators.
5. `export_citations` — BibTeX from arXiv metadata when a citation must be recorded.

Record MCP queries and paper ids in `R{n}/novelty_search.json` (`source` includes `arxiv-mcp` when used). Inspected LaTeX/section text is the ceiling for a strong overlap finding; search hits and abstracts are not.

If the MCP server is disconnected, rate-limited, or a needed paper has no arXiv record, continue with Semantic Scholar and OpenAlex below and say so in the log.

## 7. Semantic Scholar (required when the key is available)

After arXiv MCP — or immediately if MCP is down — run the bundled Semantic Scholar client. It covers journal + preprint records, recommendations, and citation edges that arXiv search misses.

```bash
python .cursor/skills/peer-review/scripts/semantic_scholar_search.py "target method statistical regime" --limit 20
python .cursor/skills/peer-review/scripts/semantic_scholar_search.py "guarantee key assumption" --limit 20 --year-from 2015
python .cursor/skills/peer-review/scripts/semantic_scholar_search.py --similar ARXIV:1708.06633 --limit 15
python .cursor/skills/peer-review/scripts/semantic_scholar_search.py --citations DOI:10.1214/19-AOS1875 --limit 20
```

Use `--doi` / `--arxiv` / `--paper-id` to resolve a manuscript citation to a canonical S2 record before comparing metadata.

The client reads `SEMANTIC_SCHOLAR_API_KEY`, `--api-key`, or `.cursor/secrets/semantic_scholar.env`. Authenticated keys are typically ~1 request/second: run queries **sequentially**, do not fire them in parallel. Do not submit confidential manuscript prose. S2 TLDR / abstracts are triage only.

## 8. Bundled OpenAlex fallback

If arXiv MCP tools are unavailable, after Semantic Scholar when journal-only / author-id coverage is needed, or when S2 is thin on a bibliographic question:

```bash
python .cursor/skills/peer-review/scripts/academic_search.py "target method statistical regime" --limit 20
python .cursor/skills/peer-review/scripts/academic_search.py "guarantee key assumption" --limit 20 --sort relevance_score
python .cursor/skills/peer-review/scripts/academic_search.py "method application" --year-from 2020 --limit 20
```

Set `OPENALEX_API_KEY` in the environment, pass `--api-key`, or keep `.cursor/secrets/openalex.env`. Do not submit confidential manuscript prose. Name-based author resolution is heuristic; prefer ORCID / OpenAlex author ID for decisive author searches.

Semantic Scholar and OpenAlex are for discovery. Verify decisive candidates against DOI / publisher / arXiv before opening a strong novelty finding. If network or keys are unavailable, report that external verification was not performed and keep novelty provisional or unassessed.

Save a compact log to `reports/peer-review/R{n}/novelty_search.json`:

```json
{
  "search_date": "YYYY-MM-DD",
  "source": "arxiv-mcp+semantic-scholar+openalex",
  "queries": [{"query": "...", "backend": "semantic-scholar", "limit": 20, "result_count": 0}],
  "decisive_comparators": [],
  "coverage": "provisional"
}
```

Join only the backends that actually ran. Typical labels: `arxiv-mcp`, `semantic-scholar`, `openalex`, or a `+` combination.

## 9. Compare and stop responsibly

Build the comparison matrix in [novelty-verification.md](novelty-verification.md). Stop after applicable query families have been searched and two materially different refinements add no candidate that changes the comparison. Do not claim an exhaustive search.
