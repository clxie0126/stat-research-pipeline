# Positioning + technical claim strength audit

Condensed dual audit for manuscripts aimed at **Big Four** (AoS, JASA, JRSS-B, Biometrika) **+ JMLR + IEEE TPAMI**.

**Attribution:** adapted from [gyf9712/stat-writing-skills](https://github.com/gyf9712/stat-writing-skills) `stat-positioning-and-claims.md` (MIT). Dropped Codex MCP / literature-cache protocols. Keep our claim gates.

Run this **before** declaring a Stage-1 draft ready (and again before external submission). Output: refreshed `CLAIM_SUPPORT_MAP.md` + a short audit note in handoff or chat. Do not invent missing theorems or sims.

## Venue posture (voice of claims)

| Family | Positioning / contribution voice | Evidence coupling |
|---|---|---|
| Big Four | Quieter first person; contribution bullets falsifiable and theorem-tied; less branding | Strong theorem ↔ assumption ↔ rate coupling; sims secondary at AoS, expected at JASA T&M |
| JMLR | Clear contribution bullets and related-work honesty (ML-venue readable); still no hype | Theory and/or convincing empirics both OK; state scope crisply |
| TPAMI | Clear contribution list + related-work honesty similar to selective IEEE/ML journals | Method + strong empirical / complexity evidence often expected; theory papers must still not overclaim |

## Audit A — Positioning

A positioning claim places the paper relative to literature (“first”, “unlike X”, “existing methods do not…”, “closes the gap left by Y”).

For each such sentence:

1. Is the closest prior work cited?
2. Is the delta stated correctly (and not padded into two contributions)?
3. Is the reference frame named (no empty “existing methods”)?
4. For priority language: forward-citation / search done, or softened to “to the best of our knowledge”?

Label: `SUPPORTED` | `SUPPORTED with qualification` | `OVERCLAIMED` | `UNVERIFIED` | `MISSING REFERENCE FRAME`.

## Audit B — Technical claim strength

A technical claim asserts a formal property (rate, minimax, efficiency, tightness, robustness, adaptivity, complexity, “weaker assumptions”).

For each:

1. Does the theorem / table actually prove or show that?
2. Comparative claims: line-by-line vs named prior (assumptions and rates)?
3. Loaded adjectives specified? (“robust to what?”, “efficient in which sense?”, “tight” only with matching lower bound or explicit hedge)

Align to our strengths: `proved` / `disclosed-open` / `aspirational` ([claim-support-map.md](claim-support-map.md)).

## Overclaim patterns (watchlist)

**Positioning**

| Pattern | Fix |
|---|---|
| Closest paper uncited | Cite + state delta |
| “Existing methods do not…” unnamed | Name methods + insufficiency |
| Bare “first” without search | Soften or reposition |
| “Weaker assumptions” without list | Remark/table of assumption deltas |
| Rate improvement ignoring constants | Restrict to order or state constant dependence |
| Contribution list ≠ theorems | Rewrite bullets to match proofs |
| Two bullets that are one result | Merge |

**Technical**

| Pattern | Fix |
|---|---|
| “Minimax optimal” with upper bound only | Prove/cite lower bound or say “rate-adaptive / achieves O(…)” |
| “Tight” without tightness argument | Drop or prove |
| “Efficient” unspecified | Name efficiency notion |
| “Robust” / “adaptive” / “novel” as decoration | Specify or cut |
| “Significant” non-statistical | Use important / substantial |
| Semiparametric efficiency language in a purely parametric setting | Remove or correct notion |

## Selective theory-writing reminders

(From upstream theory guide, selective only.)

- Number and name assumptions; state before first consuming theorem
- Separate model assumptions from technical regularity
- After a theorem: 1–2 prose paragraphs on rate, constants, and prior comparison — not bullet hype
- Never upgrade disclosed-open / B-rated sketches to “fully proved” in prose

## Order relative to style

1. Positioning audit  
2. Technical claim strength audit  
3. Structure / section logic  
4. `patterned-prose` / style discipline  

Polishing punctuation on an overclaim makes the overclaim louder.
