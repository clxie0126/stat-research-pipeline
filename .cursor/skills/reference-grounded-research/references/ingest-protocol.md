# Ingest Protocol

Use this reference when parsing and locking a baseline statistics / data-science paper for reference-grounded research.

## Goal

Produce a source-locked digest of the reference paper so later delta design cannot silently rewrite the baseline claims, notation, or experimental protocol.

## Preferred sources

1. LaTeX source (best)
2. Markdown export
3. PDF only (disclose transcription uncertainty)

If only PDF is available, extract text carefully and mark uncertain math as `[UNCLEAR]`. Do not invent missing assumptions to make the paper look complete.

## Extraction checklist

Create or update these artifacts under `workspace/reference-grounded/digest/`.

### 1. `reference_digest.md`

Required sections, in order:

1. **Bibliographic lock** — title, authors, year, venue, identifier (DOI/arXiv), local path, content hash if available
2. **Problem setting** — estimand / prediction target / testing goal; data regime; why it matters
3. **Notation and probability space** — sample size, dimension, parameter space, noise model
4. **Definitions** — numbered list with short paraphrases, not copied paragraphs
5. **Assumptions** — label each assumption (`A1`, `A2`, …) with the exact mathematical role
6. **Main methods** — estimator / procedure / algorithm skeleton
7. **Main theorems / propositions** — statement-level paraphrase; preserve quantifiers, rates, and probability mode (`in probability`, `a.s.`, `in distribution`)
8. **Proof architecture (high level)** — lemma chain only; do not verify proofs here
9. **Experiments** — data, baselines, metrics, replication factors, reported conclusions
10. **Stated limitations** — from discussion/conclusion; do not invent extra weaknesses unless flagged as analyst notes
11. **Reusable assets** — citation seeds, datasets, code links, templates worth inheriting

### 2. `notation_map.json`

Minimal shape:

```json
{
  "symbols": [
    {
      "symbol": "n",
      "meaning": "sample size",
      "type": "integer",
      "source": "Section 2"
    }
  ],
  "spaces": [
    {
      "name": "parameter_space",
      "notation": "\\Theta",
      "source": "Section 2"
    }
  ],
  "warnings": []
}
```

Rules:

- One symbol, one primary meaning. Record collisions in `warnings`.
- Prefer manuscript notation over “cleaner” rewrites.
- If the paper overloads a symbol, keep both senses and mark conflict.

### 3. `method_skeleton.json`

Minimal shape:

```json
{
  "estimand": "",
  "procedure_steps": [],
  "tuning_parameters": [],
  "computational_notes": [],
  "baseline_comparators": [],
  "source_sections": []
}
```

Capture the operational recipe a later experiment skill could reproduce, not marketing language.

### 4. `citation_seeds.json`

Minimal shape:

```json
{
  "core_citations": [
    {
      "key": "",
      "reason": "definition|method|theory|experiment|dataset",
      "supports_claim_ids": []
    }
  ],
  "expansion_queries": []
}
```

Seed later literature expansion. Do not claim novelty checks are complete at ingest time.

## Locking rules

- Paraphrase prose; quote math statements only when needed for precision.
- Never strengthen rates, weaken assumptions, or drop quantifiers while “summarizing.”
- If a theorem’s assumptions are scattered, collect them explicitly and cite locations.
- Separate **paper-stated facts** from **analyst inferences**. Prefix inferences with `NOTE:`.
- Do not judge proof correctness during ingest. Only record the claimed dependency order.

## Completion gate

Ingest is complete only when:

1. `reference_digest.md` contains all required sections
2. `notation_map.json` and `method_skeleton.json` exist and parse as JSON
3. every main theorem in the digest has an assumptions list or an explicit `assumptions_unclear` flag
4. unresolved notation/assumption issues are listed under digest warnings

After the gate passes, proceed to delta design.
