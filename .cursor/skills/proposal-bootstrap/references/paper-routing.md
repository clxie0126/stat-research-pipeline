# Paper routing

Every citation-map row (and each `;`-separated paper in a cell) gets `dest` ∈ {`reference`, `core`, `optional`}.

## Rules (first match)

1. **Base theory** line → `reference`. File: `inputs/reference_paper.pdf` plus a `AuthorYear.pdf` copy when the key is known.
2. Role matches `(^|[^\w])base([^\w]|$)` or `baseline` → `reference` only if it is the same paper as Base theory; otherwise `core`.
3. Role or cite looks like contrast / positioning / empirical / motivation / “not a theorem” / “optional adaptivity” / “discussion only” → `optional`.
4. The paper is named in a **Method** line of a Stage-1 claim → `core`.
5. Role mentions method, template, approximation, oracle, covering, alphabet, IW, or “glue” → `core`.
6. Else → `optional`.

## Download

| dest | Directory | Failure |
|---|---|---|
| `reference` | `inputs/` | **Blocks** bootstrap (unless user supplies a local PDF) |
| `core` | `inputs/` | Log `FAIL` / `NEED_ID`; do not block theory-spec |
| `optional` | `inputs/optional/` | Same as core |

Prefer arXiv MCP `download_paper` when connected; scripts fall back to `https://arxiv.org/pdf/<id>.pdf`. DOI / JMLR / OpenReview: try OpenAlex or a direct PDF URL; HTTP 403 → `FAIL` in `DOWNLOAD_LOG.md`, keep as a citation seed.

Do not invent an identifier. Do not download a “best guess” paper.

## After download

`literature-evidence` still runs later. A filled `inputs/` is **not** a landscape map and does **not** set `handoff.literature_evidence`.
