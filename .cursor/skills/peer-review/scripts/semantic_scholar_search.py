#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# ///
"""Literature discovery for novelty review via Semantic Scholar.

Self-contained standard-library client. Complements arXiv MCP (full-text
preprints) and OpenAlex (journal / author-id bibliographic triage).

Source: Semantic Scholar Academic Graph + Recommendations
(https://api.semanticscholar.org). Use results for discovery and citation
neighborhoods. Verify decisive metadata and content against DOI / arXiv /
publisher records before a strong novelty judgment.

Usage:
    python semantic_scholar_search.py "quantized ReLU covariate shift" --limit 20
    python semantic_scholar_search.py "importance weighting deep regression" --year-from 2018
    python semantic_scholar_search.py --doi 10.1214/19-AOS1875
    python semantic_scholar_search.py --arxiv 1708.06633
    python semantic_scholar_search.py --similar DOI:10.1214/19-AOS1875 --limit 15
    python semantic_scholar_search.py --citations ARXIV:1708.06633 --limit 20
    python semantic_scholar_search.py --references ARXIV:1708.06633 --limit 20

Pass --api-key or set SEMANTIC_SCHOLAR_API_KEY. The script also loads
`.cursor/secrets/semantic_scholar.env` when that file exists. Do not submit
confidential manuscript prose. Authenticated keys are typically ~1 request
per second; run queries sequentially.

Output: JSON records with identifiers, venue, abstract/TLDR, and citation
counts. HTTP 429 / network failures exit non-zero.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

from load_api_secrets import get_secret, load_project_secrets

GRAPH_API = "https://api.semanticscholar.org/graph/v1"
RECS_API = "https://api.semanticscholar.org/recommendations/v1"
# Recommendations rejects some Graph fields (notably tldr).
PAPER_FIELDS_CORE = ",".join(
    [
        "paperId",
        "title",
        "year",
        "publicationDate",
        "venue",
        "publicationVenue",
        "publicationTypes",
        "citationCount",
        "influentialCitationCount",
        "authors",
        "abstract",
        "externalIds",
        "url",
        "isOpenAccess",
        "openAccessPdf",
    ]
)
PAPER_FIELDS = PAPER_FIELDS_CORE + ",tldr"
API_KEY: str | None = None


def _headers() -> dict[str, str]:
    if not API_KEY:
        raise RuntimeError("Semantic Scholar API key is required")
    return {
        "Accept": "application/json",
        "x-api-key": API_KEY,
        "User-Agent": "generate-paper-novelty-search/1.0",
    }


def _get_json(url: str, retries: int = 2) -> dict:
    last_err: Exception | None = None
    for attempt in range(retries + 1):
        req = urllib.request.Request(url, headers=_headers())
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.loads(resp.read().decode())
        except urllib.error.HTTPError as e:
            last_err = e
            if e.code == 429 and attempt < retries:
                wait = 2 * (attempt + 1)
                print(f"WARNING: Semantic Scholar 429; retrying in {wait}s", file=sys.stderr)
                time.sleep(wait)
                continue
            raise
        except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError) as e:
            last_err = e
            if attempt < retries:
                time.sleep(1.5 * (attempt + 1))
                continue
            raise
    raise RuntimeError(last_err)


def normalize_paper_id(raw: str) -> str:
    """Accept a bare DOI, arXiv id, S2 SHA, or already-prefixed S2 alias."""
    value = (raw or "").strip()
    if not value:
        raise ValueError("empty paper id")
    lower = value.lower()
    if lower.startswith(("doi:", "arxiv:", "corpusid:", "pmid:", "pmc:", "url:", "mag:")):
        prefix, _, rest = value.partition(":")
        return f"{prefix.upper()}:{rest.strip()}"
    if value.startswith("10.") and "/" in value:
        return f"DOI:{value}"
    if lower.startswith("https://doi.org/"):
        return f"DOI:{value[len('https://doi.org/'):]}"
    if lower.startswith("arxiv:"):
        return f"ARXIV:{value.split(':', 1)[1].strip()}"
    # 1708.06633 or 1708.06633v5
    compact = value.split(":")[-1].strip()
    if compact.replace("v", "").replace(".", "").isdigit() and "." in compact:
        return f"ARXIV:{compact.split('v')[0]}"
    return value


def _authors(work: dict) -> list[str]:
    names = []
    for author in work.get("authors") or []:
        name = (author or {}).get("name") or ""
        if name:
            names.append(name)
    return names


def _tldr(work: dict) -> str:
    tldr = work.get("tldr") or {}
    if isinstance(tldr, dict):
        return (tldr.get("text") or "").strip()
    return ""


def _venue(work: dict) -> str:
    venue = work.get("venue") or ""
    if venue:
        return venue
    pub = work.get("publicationVenue") or {}
    if isinstance(pub, dict):
        return pub.get("name") or ""
    return ""


def normalize_paper(work: dict | None) -> dict | None:
    if not work:
        return None
    ext = work.get("externalIds") or {}
    doi = ext.get("DOI") or ""
    arxiv = ext.get("ArXiv") or ""
    types = work.get("publicationTypes") or []
    if isinstance(types, list):
        work_type = ", ".join(str(t) for t in types if t)
    else:
        work_type = str(types or "")
    pdf = work.get("openAccessPdf") or {}
    return {
        "title": work.get("title") or "",
        "doi": doi,
        "arxiv_id": arxiv,
        "authors": _authors(work),
        "year": work.get("year"),
        "publication_date": work.get("publicationDate") or "",
        "cited_by_count": work.get("citationCount") or 0,
        "influential_citation_count": work.get("influentialCitationCount") or 0,
        "venue": _venue(work),
        "work_type": work_type,
        "is_oa": work.get("isOpenAccess"),
        "oa_pdf": (pdf.get("url") if isinstance(pdf, dict) else "") or "",
        "abstract": work.get("abstract") or "",
        "tldr": _tldr(work),
        "url": work.get("url") or "",
        "semantic_scholar_id": work.get("paperId") or "",
        "external_ids": ext,
    }


def search(
    query: str,
    limit: int = 10,
    year_from: int | None = None,
    fields_of_study: str | None = None,
) -> list[dict]:
    params = {
        "query": query,
        "limit": min(max(limit, 1), 100),
        "fields": PAPER_FIELDS,
    }
    if year_from:
        params["year"] = f"{year_from}-"
    if fields_of_study:
        params["fieldsOfStudy"] = fields_of_study
    url = f"{GRAPH_API}/paper/search?{urllib.parse.urlencode(params)}"
    data = _get_json(url)
    out = []
    for work in data.get("data") or []:
        rec = normalize_paper(work)
        if rec:
            out.append(rec)
    return out[:limit]


def get_paper(paper_id: str) -> dict | None:
    pid = urllib.parse.quote(normalize_paper_id(paper_id), safe=":")
    url = f"{GRAPH_API}/paper/{pid}?{urllib.parse.urlencode({'fields': PAPER_FIELDS})}"
    return normalize_paper(_get_json(url))


def similar_papers(paper_id: str, limit: int = 15) -> list[dict]:
    pid = urllib.parse.quote(normalize_paper_id(paper_id), safe=":")
    params = {"limit": min(max(limit, 1), 50), "fields": PAPER_FIELDS_CORE}
    url = f"{RECS_API}/papers/forpaper/{pid}?{urllib.parse.urlencode(params)}"
    data = _get_json(url)
    out = []
    for work in data.get("recommendedPapers") or []:
        rec = normalize_paper(work)
        if rec:
            out.append(rec)
    return out[:limit]


def _edge_papers(paper_id: str, kind: str, limit: int) -> list[dict]:
    pid = urllib.parse.quote(normalize_paper_id(paper_id), safe=":")
    prefix = "citingPaper" if kind == "citations" else "citedPaper"
    nested = ",".join(f"{prefix}.{field}" for field in PAPER_FIELDS_CORE.split(","))
    params = {"limit": min(max(limit, 1), 100), "fields": nested}
    url = f"{GRAPH_API}/paper/{pid}/{kind}?{urllib.parse.urlencode(params)}"
    data = _get_json(url)
    key = "citingPaper" if kind == "citations" else "citedPaper"
    out = []
    for edge in data.get("data") or []:
        rec = normalize_paper(edge.get(key) if isinstance(edge, dict) else None)
        if rec:
            out.append(rec)
    return out[:limit]


def _configure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if callable(reconfigure):
            try:
                reconfigure(encoding="utf-8", errors="replace")
            except Exception:
                pass


def emit(results: list[dict], compact: bool) -> None:
    if compact:
        for r in results:
            authors = ", ".join(r["authors"][:3])
            if len(r["authors"]) > 3:
                authors += " et al."
            ident = r["doi"] or r["arxiv_id"] or r["semantic_scholar_id"]
            print(
                f"[{r['year']}] {r['title']} | {authors} | {r['venue']} | "
                f"{ident} | Cited:{r['cited_by_count']}"
            )
        return
    print(json.dumps(results, ensure_ascii=False, indent=2))


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Novelty discovery via Semantic Scholar Academic Graph"
    )
    parser.add_argument("query", nargs="?", default=None, help="Relevance search query")
    parser.add_argument("--doi", default=None, help="Look up one paper by DOI")
    parser.add_argument("--arxiv", default=None, help="Look up one paper by arXiv id")
    parser.add_argument("--paper-id", default=None, help="Look up one paper by S2 paperId / alias")
    parser.add_argument(
        "--similar",
        default=None,
        metavar="PAPER",
        help="Recommendation neighborhood for a DOI / arXiv / S2 id",
    )
    parser.add_argument(
        "--citations",
        default=None,
        metavar="PAPER",
        help="Citing papers for a DOI / arXiv / S2 id",
    )
    parser.add_argument(
        "--references",
        default=None,
        metavar="PAPER",
        help="Referenced papers for a DOI / arXiv / S2 id",
    )
    parser.add_argument("--limit", type=int, default=10, help="Number of results (max 100)")
    parser.add_argument("--year-from", type=int, default=None, help="Keep papers from this year on")
    parser.add_argument(
        "--fields-of-study",
        default=None,
        help="Optional S2 fieldsOfStudy filter, e.g. Mathematics,Computer Science",
    )
    parser.add_argument(
        "--api-key",
        default=None,
        help="Semantic Scholar API key (else SEMANTIC_SCHOLAR_API_KEY / secrets file)",
    )
    parser.add_argument("--compact", action="store_true", help="One line per paper")
    args = parser.parse_args()

    _configure_stdio()
    load_project_secrets("semantic_scholar")
    global API_KEY
    API_KEY = (
        args.api_key
        or get_secret("SEMANTIC_SCHOLAR_API_KEY", "S2_API_KEY", files=("semantic_scholar",))
    )
    if not API_KEY:
        parser.error(
            "Semantic Scholar requires an API key; pass --api-key, set "
            "SEMANTIC_SCHOLAR_API_KEY, or add .cursor/secrets/semantic_scholar.env"
        )

    if not 1 <= args.limit <= 100:
        parser.error("--limit must be between 1 and 100")

    modes = [
        bool(args.query),
        bool(args.doi or args.arxiv or args.paper_id),
        bool(args.similar),
        bool(args.citations),
        bool(args.references),
    ]
    if sum(modes) != 1:
        parser.error(
            "provide exactly one of: a search query, --doi/--arxiv/--paper-id, "
            "--similar, --citations, or --references"
        )

    try:
        if args.query:
            results = search(args.query, args.limit, args.year_from, args.fields_of_study)
        elif args.similar:
            results = similar_papers(args.similar, args.limit)
        elif args.citations:
            results = _edge_papers(args.citations, "citations", args.limit)
        elif args.references:
            results = _edge_papers(args.references, "references", args.limit)
        else:
            paper_id = args.paper_id or (f"DOI:{args.doi}" if args.doi else f"ARXIV:{args.arxiv}")
            rec = get_paper(paper_id)
            results = [rec] if rec else []
    except urllib.error.HTTPError as e:
        body = ""
        try:
            body = e.read().decode()[:300]
        except Exception:
            body = ""
        hint = " (429 = rate-limited; wait and retry sequentially)" if e.code == 429 else ""
        extra = f" | {body}" if body else ""
        print(f"ERROR: Semantic Scholar HTTP {e.code}: {e.reason}{hint}{extra}", file=sys.stderr)
        return 1
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        print(f"ERROR: network request failed: {e}", file=sys.stderr)
        return 1
    except json.JSONDecodeError:
        print("ERROR: Semantic Scholar returned non-JSON (retry later)", file=sys.stderr)
        return 1
    except ValueError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 1

    if not results:
        print("[]" if not args.compact else "", end="" if args.compact else "\n")
        return 0
    emit(results, args.compact)
    return 0


if __name__ == "__main__":
    sys.exit(main())
