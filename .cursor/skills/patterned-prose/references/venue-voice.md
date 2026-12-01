# Venue Voice Card

Target: statistics / data-science journal prose in the AoS / JASA / JMLR register. Not a single model paper. Use this card for audits (`patterned-prose`) and for DAI apply (`manuscript-writing`). Every patterned-prose hop also applies [coherence-language.md](coherence-language.md) in the **same** scan (coherence + academic language + AI-flavor). Do not drop this card when auditing coherence.

## Venue fork overlay

If `{workspace}/venue_profile.json` exists, overlay `voice` (and the confirmed style-card notes after `venue-adaptation`) on top of this generic card. Keep the banned-stem and claim-lock rules. Do not copy exemplar sentences.

## Positive register

- Lead with the **object** (estimand, procedure, limit law), not a transition word.
- Prefer short declarative sentences; vary length. One claim per sentence.
- Quantifiers, modes, and oracle/feasible status stay explicit.
- Citations carry related work; do not narrate “a growing literature.”
- Contribution verbs match force: establish / derive / prove (only if allowed) vs observe / report.
- Locks, when they must be disclosed, use scientific wording: “fixed dimension \(d\)”, “known noise scale”, “a single bit budget”—not pipeline tags.

## Banned openers and hype

Do not use (or close variants) as empty scaffolding:

- In recent years / With the rapid development / In the era of big data
- has attracted (significant) attention / garnered much attention / burgeoning field
- plays a crucial / pivotal / vital role in various applications
- novel paradigm / comprehensive framework / unify all previous results
- powerful tool / seamless / groundbreaking / to the best of our knowledge we are the first (unless the digest explicitly supports priority language)
- paves the way / sheds light on / opens new avenues / of paramount importance / bridges the gap
- serves as / acts as / stands as when the clause means “is”. Keep the phrase when it names a real mathematical role

## Cadence tells

Flag when several appear in the same paragraph or as a stack across consecutive sentences:

- Furthermore / Moreover / Additionally / Importantly / Notably as sentence openers
- It is worth noting that / It should be noted that / Interestingly
- Not only … but also …
- In this section, we / We now turn to / We now present / We next discuss
- leverage / utilize / facilitate / underscore / delve / landscape (as filler)
- First, / Second, / Third, that do not distinguish content
- In conclusion, / Overall, we have shown that as a recap with no new information
- Uniform 25–40 word sentences with the same subject–verb shape for a whole paragraph
- three vague benefits or adjectives in a row that do not name distinct results
- rhetorical “not X but Y” / “not just X, but Y” when the contrast is not a stated scientific distinction

## Pipeline jargon (reader-facing)

Do not leave these in Abstract or main body. If a lock or limitation must stay, rewrite in scientific language.

| Leak | Prefer |
|---|---|
| Stage-1 / Stage-2 | name the actual regime (fixed \(d\), known \(\epsilon\), …) |
| ISS-*, open ISS | a remaining gap / an unproved step (if the paper must disclose it) |
| camera-ready / polish | omit, or “we leave … for future work” |
| USE-A / USE-B / USE-C | informal sketch / cited argument / fully expanded—as already used scientifically |
| CLM-*, REV-*, DAI-*, LEM-* as prose | theorem/lemma names the reader sees |
| ready_for_handoff / delta_spec / obligation ledger | omit |
| fullish / smoke sim | Monte Carlo design / a small pilot run |
| PASS_WITH_CONDITIONS | disclose the actual condition, not the gate name |
| blocking / MVP / orchestra | omit |

Internal labels in comments or `\label` keys are out of scope. This card is about **readable prose**.

## Template structure

Flag and request a rewrite when a section opens with:

- “We now present the necessary preliminaries in detail…”
- “The rest of this section is organized as follows” followed by a tour with no content
- Contribution lists that copy `contribution_boundary.md` verbatim
- Related work as a paper-by-paper annotated bibliography with identical “Author (year) studied X” sentences
- Contribution bullets that restate the abstract (“a novel method”, “extensive experiments”, “strong results”) instead of a result, theorem, or table already in the paper

## What good rewrite keeps

When `manuscript-writing` applies a finding, the new paragraph must still contain:

- the same named objects and citations
- the same math, numbers, theorem/table/figure pointers
- the same quantifiers and probability modes
- the same oracle vs feasible status
- evidence-tied hedges (`suggests`, `is consistent with`, `may`, `appears to`)
- passive voice where the actor is irrelevant, and the scholarly “we”
- every citation key
- no new scientific claims

Style-only: sentence cuts, opener replacement, jargon → scientific wording, rhythm.

## Do not over-correct

- Do not turn `suggests` into `prove`, or `prove` into `show`. Verb strength is a claim. Over-strong verbs are `precision` findings that escalate; the rewrite does not weaken them.
- Do not invent a dataset list, range, seed count, or baseline the draft does not already state. Empty intensifiers (`extensive experiments`, `a wide range of`, `numerous`, `various`) become names already in the paper, or the intensifier is cut.
- Do not drop citation keys to unclump a bracket list.
- This card does not freeze paragraph count. A later `humanizer` pass may still move paving lemmas.
