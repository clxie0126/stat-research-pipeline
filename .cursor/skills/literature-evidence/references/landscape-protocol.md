# Landscape Protocol (Pre-Manuscript)

Use this to turn discovery hits into an actionable overlap map for delta selection.

## Goal

Answer, for each proposed research delta:

1. Who is already near this target / construction / guarantee?
2. Is the delta still non-trivial relative to that neighborhood?
3. Should we `pursue`, `narrow_claim`, `defer`, or `kill_candidate`?

This is a planning gate, not a referee report.

## Overlap status labels

Use exactly one per delta (and optionally per comparator):

| Label | Meaning |
|---|---|
| `clear` | No close work found in the documented search boundary that anticipates the delta |
| `adjacent` | Nearby work exists; distinction is plausible if claim wording stays precise |
| `crowded` | Multiple close works; pursue only with a sharply narrowed claim |
| `anticipated` | A verified work already covers the core claim at comparable strength |
| `unknown` | Search not run, API unavailable, or decisive full text missing |

`clear` never means “first in history.” Prefer:

> No closer work was identified within the documented search boundary.

## Comparator fields

For each decisive or near-decisive work:

| Field | Notes |
|---|---|
| `title` | Exact title |
| `year` | Publication or preprint year |
| `doi_or_arxiv` | Persistent id when known |
| `relation` | `reference` \| `cited_seed` \| `discovered` \| `user_supplied` |
| `evidence_coverage` | `metadata` \| `abstract` \| `decisive_content` |
| `overlap_with_delta` | short note: what overlaps vs what differs |
| `verification_status` | `verified` \| `not independently verified` \| `mismatch` \| `manual_needed` |

Prefer full text when the distinction hinges on assumptions, rates, or testing vs risk.

## Delta recommendations

| `recommendation` | When |
|---|---|
| `pursue` | `clear` or `adjacent` with a writable distinction |
| `narrow_claim` | `crowded` or `adjacent` but current claim is too broad |
| `defer` | interesting but blocked by missing full text / higher-priority deltas |
| `kill_candidate` | `anticipated` at comparable strength, or user rejects the niche |

The agent must not silently delete a user-accepted goal. Under `auto_continue_recommended`: `crowded` → `narrow_claim` or `defer` (log); `anticipated` / `kill_candidate` → stop and ask. Otherwise ask before changing accepted goals; default is `deferred` / `blocked`, not deletion.

## Neighborhood clusters

Group works into 3–8 clusters, e.g.:

- reference line (risk / optimization under quantization)
- classical SGD / Polyak–Ruppert inference
- quantized training methods without inferential guarantees
- measurement-error / noisy-covariate inference
- post-selection or debiased high-dimensional inference (contrast only)

Each cluster needs: `id`, `label`, `summary`, `key_works` (ids or titles).

## Coverage levels

| `coverage` | Meaning |
|---|---|
| `unassessed` | No external search performed |
| `provisional` | Metadata/abstract search done; some distinctions unresolved |
| `decisive_subset` | At least the load-bearing comparators were content-checked |

Focused/Narrow mode may stop at `provisional`. Full/Deep should push load-bearing
comparators toward `decisive_subset` when PDFs or HTML full text are available.

## Completion gate

Landscape work is complete when:

1. `exploration/landscape_map.json` validates
2. every in-scope proposed/accepted delta has `overlap_status` + `recommendation`
3. `search_log.json` records queries (or explicit `search_unavailable`)
4. Deep mode also wrote `reports/novelty_check.md`
5. crowded/anticipated items are surfaced to the user before delta lock
