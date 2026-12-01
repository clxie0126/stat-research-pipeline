# Coherence and Academic Language Card

Use this card on **every** patterned-prose hop (R0, mid-loop `R{k}`, post-accept `R{k}P` / `R{k}V`), **in the same scan** as [venue-voice.md](venue-voice.md). Do not split into a second audit.

Target: a first reader can follow the claim chain without jumps, and the prose stays in a calm statistics / data-science register. This is still **audit-only**. Do not edit `main.tex`.

## A. Global coherence

### `argument_chain`

Flag when a paragraph’s conclusion does not follow from the local premises, or contradicts an earlier assumption, theorem statement, or lock.

- Missing step between claim and cited display / table
- Conclusion that needs a condition the paper has not invoked
- Direct clash with a numbered assumption or theorem

**Escalate** (`escalate_to_peer_review: true`) when the break is scientific (wrong implication, lock violated, theorem used outside its hypotheses). Do not escalate a merely abrupt sentence that is still valid.

### `terminology`

Flag when a core object (estimand, channel, procedure, rate, oracle vs feasible status) is renamed without definition, or when an abbreviation is used before its first expansion.

- Same object, two names, no alias sentence
- Acronym on first use without the expanded form
- Alias that a reader could take as a different estimator
- Elegant variation: cycling synonyms for one estimand, procedure, or rate with no alias sentence

Do **not** escalate wording-only aliases. Escalate only if the rename silently changes the estimand or the oracle/feasible distinction.

### `structure_alignment`

Check that questions / hypotheses in the Introduction are answered in methods, results, and discussion; discussion must not introduce claims the results do not support.

- Intro bullet with no later counterpart
- Discussion causal story or “policy implication” that the tables/theorems do not underwrite
- Result stated in the abstract that the experiment section never reports

**Escalate** when discussion or abstract adds a result-unsupported scientific claim. Do not escalate a missing forward-reference that is still answered later.

### `transition`

Flag missing or misleading bridges between paragraphs or sections when the reader cannot see why the next object appears.

- Section openers that restart the paper
- A theorem block with no sentence stating what it is for
- Result → discussion jump that treats a table as a different estimand

Transitions are almost never escalate-worthy. Prefer one finding per broken joint, not a tour of every section break.

## B. Academic language

### `register`

Replace subjective, emotional, or colloquial phrasing with a calm, third-person or restrained first-person scientific voice. Do not force clumsy passive stacks.

Examples to flag: “very interesting”, “we think”, “surprisingly”, “obviously”, “it is clear that”.

Overlap: empty hype openers stay `cliche` (venue-voice). Use `register` for tone that is informal or editorial rather than a banned stem.

### `precision`

Vague quantity / degree / frequency words must become numbers, ranges, or statistical phrasing when the manuscript already has the figure; otherwise use a tighter qualifier (“tends to”, “suggests”, “under these conditions”).

Flag:

- “many”, “some”, “about”, “quite small”, “high accuracy”, “somewhat”, “relatively”, “fairly”, “a large improvement” when a table, theorem, or seed summary already supplies the scale
- Empty intensifiers standing in for a count or list the paper already gives: extensive / comprehensive / thorough experiments, a wide range of, numerous, various
- A prose verb stronger than the theorem, test, or table it is attached to: prove, demonstrate, establish, confirm, guarantee, and “significantly” with no test or number. If the cited theorem actually proves the claim, do not flag “prove”

The edit specification names the figure, metric, and strongest comparator **already written** in the draft. It does not invent a range, dataset, or baseline. If that figure is absent, cut the intensifier or keep a tighter qualifier that adds no fact. Do **not** prescribe a weaker verb. The over-strong verb stays in the sentence.

**Escalate** (`escalate_to_peer_review: true`) when the verb or “significantly” is stronger than the theorem, test, or table it points at, when no such support is cited, or when vague wording **hides or contradicts** a reported number. A hedge that already matches the evidence (`suggests`, `is consistent with`, `may`) is not a finding and is not escalate. Softening a qualitative remark is not escalate. DAI apply and `humanizer` must not downgrade the verb.

### `diction`

Prefer the field’s standard or more precise term; do not repeat the same empty adjective (“important”, “significant” as hype, “novel”) across adjacent paragraphs. Flag “novel” more than once in a section. A single priority sentence that the digest or novelty log supports is not a diction finding.

Do not synonym-swap lock phrases (`in probability` ↔ `in distribution`, `for all` ↔ `for every`). That is a claim-lock failure, not a diction win.

### `grammar`

Fix broken or overlong sentences, subject–verb disagreement, and tense drift. Preferred tense (English stats papers): methods and Monte Carlo **past**; interpretation in discussion **present** or **present perfect**. Vary sentence length.

Also flag one body sentence past about 30 words, or one with three or more subordinate clauses chained by which / that / while / with, when the stack is padding rather than a displayed hypothesis. The edit splits it. Negation, modality, quantifiers, and comparison direction stay. Do not split a formal definition or a theorem statement.

Do not escalate grammar.

### `citation`

Citation must sit next to the claim it supports. Flag “we are the first / prior work did not consider …” unless the digest or novelty log can underwrite it; recommend softening or a bounded claim.

Flag a citation dump: several keys in one bracket and no sentence saying what the closest one or two do. The edit keeps **every** citation key and states a distinction already present in the related-work prose. Do not drop keys to shorten the list. Flag “experts argue” / “it is widely known” with no cite. Do not invent the missing source.

**Escalate** when a priority/firstness sentence is stated as fact without support, when a citation is attached to the wrong claim in a way that would mislead a referee about related work, or when an unsupported “experts argue” sentence is stated as fact. Ordinary dumps and “consider adding a cite” notes stay non-escalate.

## Escalate rule (nonnegotiable)

`escalate_to_peer_review` is **true** only for defects that a scientific referee would treat as validity / interpretation / novelty problems, not for style. A verb or “significantly” stronger than the cited theorem, test, or table is this kind of defect. A citation dump, an overlong sentence, and a repeated “novel” are not.

- DAI findings remain `severity: minor` and `blocks_submission: false`
- Orchestra, not this skill, aborts post-accept polish and returns to `peer-review`
- Do not invent a `REV-*` id here

## Combined scan (one hop)

In one pass over Abstract + main body:

1. Venue-voice / AI-flavor (`cliche`, `cadence`, `pipeline_jargon`, `template_structure`)
2. Coherence (`argument_chain`, `terminology`, `structure_alignment`, `transition`)
3. Academic language (`register`, `precision`, `diction`, `grammar`, `citation`)

Cluster same paragraph + same category into one finding. Empty `findings` is valid if both the register and the claim chain already hold.
