# Patterned-Prose Audit Protocol

## Scan order

Read `main.tex` in this order, stopping before Appendix:

1. Abstract
2. Introduction
3. Related work (dedicated section or intro layer)
4. Setup / model
5. Asymptotics / main theory
6. Testing / inference
7. Experiments
8. Discussion / conclusion (main-text only)

Skip: `\appendix` and after; acknowledgements if they are boiler; bibliography; supplements stored outside main body.

Every hop uses **one combined scan**: [venue-voice.md](venue-voice.md) **and** [coherence-language.md](coherence-language.md). Do not run a second skill or a second pass for AI-flavor vs coherence.

## What to flag

Open a finding when a reader of AoS/JASA/JMLR would notice patterned LLM prose, a broken claim chain, or non-scientific wording—not for every “moreover” or every optional synonym.

| `category` | Open when |
|---|---|
| `cliche` | banned opener or hype stem, or empty stakes sentence |
| `cadence` | transition-word stack, or a paragraph of uniform LLM rhythm |
| `pipeline_jargon` | Stage-1 / ISS / camera-ready / USE-* / CLM-* / fullish / etc. in readable prose |
| `template_structure` | section filled like a template rather than argued |
| `argument_chain` | local conclusion does not follow, or clashes with an earlier assumption/theorem |
| `terminology` | core object renamed without alias, or acronym before expansion |
| `structure_alignment` | intro question/hypothesis not answered later, or discussion beyond results |
| `transition` | paragraph/section joint that hides the next inferential step |
| `register` | subjective, emotional, or colloquial voice |
| `precision` | vague many/some/about, an empty intensifier standing in for a known count, or a verb / “significantly” stronger than the cited theorem, test, or table |
| `diction` | imprecise field term, stacked empty adjectives, or “novel” more than once in a section |
| `grammar` | broken sentence, agreement, tense drift, or one padded sentence past about 30 words or with three or more subordinate clauses |
| `citation` | cite not attached to the claim, a bracket dump that never says what the closest works do, unsupported “experts argue”, or unsupported “first/prior work omitted” |

Do not flag:

- necessary technical repetition (assumption restated before a theorem)
- short “The rest of the paper is organized as follows” **roadmap** in the Introduction if it names real sections
- honest limitation language
- Appendix proof register
- a verb that the cited theorem actually licenses (`prove` on a proved claim)
- one priority sentence the digest or novelty log supports
- evidence-tied hedges (`suggests`, `is consistent with`, `may`)

## Finding anatomy

```text
id: DAI-R{k}-##          (ordinary hop)
    DAI-R{k}P-##         (post-accept polish, first audit)
    DAI-R{k}V-##         (post-accept polish, verify audit)
category: one of the table above
location: Abstract / Section N, paragraph or environment
evidence: ≤40-word quote
concern: the defect (patterned tell, broken chain, or language), not “this is AI”
edit_specification: rewrite instruction + keep-list (citations, math, numbers, quantifiers)
severity: minor
blocks_submission: false
escalate_to_peer_review: true | false
status: open
```

Set `escalate_to_peer_review: true` only per [coherence-language.md](coherence-language.md) (scientific inconsistency, unsupported discussion claim, misleading priority/citation). Style-only items stay `false`.

### Edit specification bar

Must include:

1. **Where** to rewrite (paragraph / opening / contribution list)
2. **How** (start from object X; cut transition stack; restore the missing implication; expand the acronym; attach the cite to claim Y). Replacing an intensifier names a table, dataset, or count already in the draft. A citation dump lists the keys that stay and the distinction already written beside them. An overlong sentence is split, not paraphrased into a new claim.
3. **Keep** (named citations, displays, numbers, “in probability”, oracle/feasible, negation, modality, comparison direction). Do not synonym-swap lock phrases (`for all` ↔ `for every`, `in probability` ↔ `in distribution`). Do not prescribe a weaker or stronger verb. Do not drop a citation key. Do not invent a number, range, or dataset.
4. **Acceptance** (a referee would no longer see that tell / break; claims unchanged). An escalate on verb strength asks `peer-review` to judge the verb. It does not ask DAI apply to downgrade it. An escalate may still ask to **drop or bound** an unsupported sentence that is not a locked theorem verb.

Fail the spec if it is only a banned-word list.

## Clustering

- Same paragraph, same category → one finding
- Same tell repeated in many sections → one finding with multiple locations, or one per section if the rewrite differs
- Do not emit twenty findings for twenty “Furthermore”
- Do not split AI-flavor and coherence in the same paragraph into two hops; they may be two findings if the categories differ

## Empty audit

If nothing rises to the bar, write `findings: []` and `summary` stating that Abstract + main body already sit in the target register **and** the intro–method–result–discussion chain lines up. That is a successful audit.

## Round labels

- `R0`: mandatory pre-R1 draft audit (expanded checklist)
- `R{k}`: post-revise audit after review `Rk` opened `patterned_prose` minors (expanded checklist)
- `R{k}P`: post-accept polish, first combined audit (`k` = accepting review index)
- `R{k}V`: post-accept polish, verify combined audit after at most one DAI apply

If `reports/peer-review/loop_state.json` has `polish_role = post_accept_initial` / `post_accept_verify`, use `R{k}P` / `R{k}V` with `k = reviews_completed`.

Do not renumber old `DAI-*` ids. New defects in a later audit get new ids under that round label.
