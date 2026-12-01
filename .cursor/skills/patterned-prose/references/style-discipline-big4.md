# Style discipline — Big Four (+ JMLR / TPAMI note)

Condensed house discipline for statistics / selective ML journal prose.

**Attribution:** adapted from [gyf9712/stat-writing-skills](https://github.com/gyf9712/stat-writing-skills) `stat-shared-references/stat-style-discipline.md` (MIT). No Codex tooling. Fold hits into `DAI-*` findings (`cliche` / `cadence` / `diction` / `register` / `template_structure` as appropriate). Keep claim-lock: never change formulas, numbers, quantifiers, or theorem labels in edit specs.

## Governing principle

Non-essential-avoid: em-dashes, decorative colons/semicolons, prose parentheses, rhetorical bold/italic, and signposting devices are crutches. Prefer plain flowing sentences. **Never** touch non-negotiable technical uses: citation parentheses, equation numbers, math, list-introducing colons, `amsthm` headers.

## Em-dash ban

Do not use em-dashes to connect clauses (strong AI tell). Prefer commas, periods, or restructure. At most one em-dash in an entire paper if unavoidable; never a paired em-dash parenthetical.

## Colon / semicolon / prose parentheses (body prose)

- Body-prose colons: split into two sentences unless introducing a list, figure/table label, or math/code
- Body-prose semicolons: split unless citation clusters or complex lists with internal commas
- Prose parentheses: restructure; keep citations, eq refs, assumption labels, acronym first-use, short math annotations

## Emphasis

No rhetorical `\textbf` / `\emph` in abstract/intro/discussion. Italics only for first defined technical term. Bold vectors only if venue convention requires (Biometrika typically does not).

## AI vocab watchlist (not automatic ban)

Flag rhetorical uses; keep technical ones:

delve, pivotal, crucial, paramount, landscape, tapestry, realm, underscore, unveil, unearth, noteworthy, remarkable, paradigm shift, transformative, nuanced, holistic, leveraging (when “use” works), comprehensive/novel/robust as decoration.

Also cut empty connectives: “It is worth noting that”, “Importantly,”, “Notably,”, “ Crucially,”, “Furthermore/Moreover/Additionally” stacks.

## Copula padding

`serves as` / `acts as` / `stands as` becomes `is` when the clause means “is”. Keep the phrase when it names a real mathematical role.

## Empty intensifiers and repeated novelty

`extensive` / `comprehensive` / `thorough` experiments, `a wide range of`, `numerous`, `various`: replace with the dataset names, counts, or baselines already in the paper, or delete the intensifier. Do not invent names. `novel` more than once in a section is diction. A priority sentence the digest supports stays.

## Overlong sentences

Flag a body sentence past about 30 words, or one with three or more subordinate clauses chained by which / that / while / with. Split it. Keep negation, modality, quantifiers, and comparison direction. Do not split a formal definition or a theorem statement.

## Biometrika-ish house bans (useful Big-Four-wide)

- Sentence-initial “Note that” → start with content
- “is given by” → direct relation or `Define ...`
- Homemade method acronyms (DRAKE-style branding) → descriptive short name; keep standard MLE/MCMC/GLM/MSE/OLS
- `w.r.t.` / `s.t.` / `i.f.f.` in body → spell out
- “It can be shown that” without pointer → prove, cite by number, or cut
- Repeated “In this paper/work” in body sections → cut
- No coined “effects / gaps / principles” for plain differences — de-jargonize

## Paragraph discipline

Prefer 4–8 sentence argument paragraphs over one-sentence ML-blog fragments. One main idea; old→new information; connect by content, not “Moreover” stacks. Vary topic-sentence placement. Bullets rare outside contributions, assumptions, algorithm steps, sim design.

## Contribution lists

2–4 numbered, falsifiable items tied to theorem/section pointers. No padding.

## JMLR / TPAMI note

Clearer contribution framing and related-work structure are OK (ML readers expect explicit bullets). Still apply em-dash ban, AI watchlist, and anti-hype. Do not import NeurIPS-blog cadence or stacked “Furthermore” openers.

## Audit checklist (for patterned-prose hop)

- [ ] Em-dashes counted and cut
- [ ] Decorative colons/semicolons/prose parentheses cut
- [ ] Watchlist / empty connectives / “Note that” / “is given by” / copula padding scanned
- [ ] Empty intensifiers mapped to names already in the paper, or cut; `novel` counted per section
- [ ] Sentences past about 30 words or with three or more subordinate clauses flagged for a split
- [ ] Homemade acronyms and coined jargon flagged
- [ ] Paragraph length and bullet misuse flagged
- [ ] Edit specs preserve math, citations, quantifiers, negation, modality, and comparison direction (claim-lock)
- [ ] Edit specs do not weaken or strengthen a verb, drop a citation key, or invent a number
