# Introduction Writing (Initial Draft Only)

Use this protocol **only when drafting the Introduction for an initial manuscript** (first compilable draft under Workflow §2). Do **not** force this five-layer rebuild when revising an existing Intro in peer-review loops unless the user explicitly requests a full Intro rewrite.

Manuscript language: English, statistics / data-science register. Keep this reference in English.

## Structural contract

Write the Introduction as **five logical layers in fixed order**. Do not reorder, merge across layers, or insert a sixth “motivation dump” layer.

| Layer | Role | Tone | Default length | Length-gate regeneration |
|---|---|---|---|---|
| 1 | Macro background: why the area matters | shared consensus + topical relevance | 1–2 paras | up to 3 paras |
| 2 | Literature map: what is known and how far it goes | objective survey + group synthesis | 1–2 paras | up to 3 paras; prefer moving dense survey to a dedicated Related Work section |
| 3 | Gap and challenge: what remains inadequate | sharp turn; forceful but scoped critique | 1–2 paras | up to 3 paras |
| 4 | Bridge to this paper’s approach | targeted, distinctive motivation | 1 para preferred (2 max) | up to 2 paras |
| 5 | Contributions + roadmap | confident, structural | 1–2 paras | 2–3 paras OK |

When regenerating toward the ≥30-page gate ([length-and-structure.md](length-and-structure.md)), keep the five-layer order but allow the longer budgets above; put the bulk of citation density in Related Work rather than bloating Layer 2.

Layer 5 may use one paragraph for contributions and one for organization (“The rest of the paper is organized as follows…”).

## Hard constraints (must-cite / no fabrication)

### Required source binding

Before writing, load and ground each layer in existing workspace artifacts. Do not invent literature, venues, years, theorems, simulation numbers, or “folklore” claims.

| Layer | Must draw from | Must cite when used |
|---|---|---|
| 1 | `digest/reference_digest.md` (problem setting); optional broad seeds in `digest/citation_seeds.json` | real bib keys only from `manuscript/refs.bib` / seeds that already exist in bib |
| 2 | `digest/reference_digest.md`, `digest/citation_seeds.json` (`core_citations`), reference paper | every nontrivial prior result named in prose |
| 3 | gap language in `delta/` (e.g. `contribution_boundary.md`, `delta_spec.json`), `reports/manuscript_handoff.md`, `reports/final_blueprint.md` | critique the **reference line and closely related tracks**, not an invented “field failure” |
| 4 | accepted / handoff-ready delta intent in `delta/` + Stage-1 locks in handoff | no new methods or estimators not present in setup/theory plans |
| 5 | `reports/manuscript_handoff.md` “May write now”, `delta_spec.json` claim statuses, verified theory/result paths | contribution bullets must not assert blocked/aspirational results as proved |

### Forbidden

- Fabricating citations, author lists, or paper titles.
- Citing only via vague “recent works” without a key when a concrete claim is made.
- Inflating Layer 3 into a global indictment of an entire discipline unrelated to this paper’s inferential / quantization / SGD–OLS scope.
- Stating numerical experiment findings in the Intro unless they already appear in `experiments/results/` and are allowed by handoff (prefer qualitative preview).
- Presenting `blocked` / `planned` / unverified theory as “we establish” / “we prove”.
- Strict mirroring of `contribution_boundary.md` wording is **not** required in Layer 5, but **scope honesty** is: do not claim out-of-stage deliverables (e.g. high-\(d\), \(B>1\), multiple testing) as completed Stage-1 contributions.

If a needed citation key is missing from `refs.bib`, add it from `citation_seeds.json` / digest only when bibliographic metadata is already available in the workspace; otherwise cite at the level the artifacts support or omit the named claim.

## Layer prompts

### Layer 1 — Macro background

**Logic task.** Tell the reader why the broad problem class matters (e.g. large-scale learning, communication-efficient optimization, statistical reliability after algorithmic estimation). Establish shared stakes before narrowing.

**Guidance cues (English stems; adapt, do not paste blindly).**

- “Modern large-scale estimation often requires …”
- “In distributed and resource-constrained settings, …”
- “A central statistical concern is whether …”

**Do.** Open with substance (object of study + why inference/reliability matters). Prefer one crisp stakes sentence over a trend parade.

**Do not (AI clichés).** Avoid empty openers such as: “In recent years, X has attracted significant attention”; “With the rapid development of …”; “In the era of big data …”; “plays a crucial role in various applications” with no mechanism.

### Layer 2 — Literature and known progress

**Logic task.** Summarize what prior work has done and how strong the existing guarantees are. Prefer **group synthesis** (method families / result types) over a paper-by-paper annotated bibliography.

**Guidance cues.**

- “A substantial body of work studies …”
- “For unquantized / full-precision procedures, it is known that …”
- “Related lines develop …, typically focusing on excess risk / optimization error rather than …”
- “In parallel, classical measurement-error and compressed-sensing perspectives address …”

**Do.** Cluster citations; state the **type** of guarantee (optimization, excess risk, CLT, testing) honestly. Anchor the reference paper and closest neighbors from `citation_seeds.json`.

**Do not.** Fake completeness (“all prior work”); attribute theorems the digest does not support; turn this layer into the gap rant (save for Layer 3).

### Layer 3 — Gap and open challenge (logical cliff)

**Logic task.** Execute the sharp turn: despite Layer 2 progress, a **scoped** inferential / methodological gap remains. This is the Introduction’s critical hinge.

**Guidance cues (must feel forceful, not theatrical).**

- “Nevertheless, these results leave open …”
- “What remains unavailable is a …”
- “Existing analyses stop short of …”
- “Consequently, practitioners lack …”

**Do.** Name the missing object precisely (e.g. studentized limits after quantization noise; testing theory under a stated track; conditions under Stage-1 locks). Keep the critique **directly tied** to this paper’s problem—no exaggerated claim that “the field has ignored statistics.”

**Do not.** Soft hedges that erase the cliff (“it would also be interesting if …”); personal attacks; gaps that the rest of the paper does not attempt to address even partially.

### Layer 4 — Bridge to this paper’s solution

**Logic task.** Move from “what is missing” to “what we pursue here,” emphasizing targeting and distinctiveness relative to the reference line—without a full theorem dump.

**Guidance cues.**

- “To close this gap, we develop …”
- “Our approach specifically targets …”
- “Departing from excess-risk guarantees alone, we …”
- “Under a Stage-1 regime with …, we study …”

**Do.** State the estimand/algorithm track and the inferential goal in one breath. Mention distinctive modeling choices only if locked in artifacts (e.g. additive vs multiplicative quantization noise, OLS vs quantized SGD).

**Do not.** Promise universality; preview every lemma; use slogan marketing (“novel paradigm”, “breakthrough”).

### Layer 5 — Contributions and organization

**Logic task.** Announce concrete deliverables with measured confidence, then give a short roadmap of later sections.

**Guidance cues.**

- “Our main contributions are as follows.”
- “First, … Second, … Third, …”
- “We complement the theory with simulations that …”
- “The rest of the paper is organized as follows. Section 2 …”

**Do.** Use contribution bullets or numbered sentences that match what the initial draft will actually contain (theory modules + experiment blocks allowed by handoff). Confidence ≠ hype: prefer “we establish / we derive / we document” under stated conditions.

**Do not.** Copy `contribution_boundary.md` verbatim as mandatory; also do not contradict Stage-1 locks. Avoid “to the best of our knowledge, we are the first …” unless the digest/boundary explicitly supports priority language.

## Anti-cliché and style checklist

Reject or rewrite if the Intro relies on:

- “ garnered/attracted much attention”, “burgeoning field”, “pivotal role”
- “powerful tool”, “seamless”, “leverage”, “utilize” stacks
- “comprehensive framework” / “unify all previous results” without evidence
- Rhetorical questions as filler (“But what if quantization breaks inference?”)
- Emoji, bold marketing fragments, or blog-post cadence

Prefer: precise objects, quantifiers, named model classes, and citation-backed comparisons.

## Self-check before leaving the Introduction

- [ ] Five layers present in order; each layer ≤ 2 paragraphs
- [ ] Layer 3 is a clear logical cliff scoped to this paper
- [ ] Layer 4 names this paper’s targeted response
- [ ] Layer 5 lists only draft-supported contributions + a short roadmap
- [ ] Every concrete prior-result claim has a real `\cite{...}` key
- [ ] No fabricated venues, numbers, or blocked “we prove” statements
- [ ] No banned AI-template openers or hype phrases above
- [ ] English remains technical and calm (stats/DS voice)
- [ ] Also obey [anti-cliche.md](anti-cliche.md) (pipeline jargon, cadence stacks)
