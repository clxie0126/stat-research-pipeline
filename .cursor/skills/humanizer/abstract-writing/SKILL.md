---
name: humanizer-abstract
description: >-
  Write the two humanizer abstracts as one inferential arc: a detailed audit
  abstract, then a claim-locked journal abstract (motivation, gap, one
  mechanism, headline evidence, licensed close). Use when humanizer Stage C
  writes or revises the abstract, or when the user asks to draft, tighten, or
  diagnose the abstract on the humanizer fork. Does not edit
  {paper}/manuscript/, register a venue abstract, or add keywords blocks.
---

# Humanizer abstract

This is the abstract skill inside `humanizer`. Stage C reads this file before writing either abstract. The generic manuscript stays read-only. Venue registration, CCS or keyword blocks, and submission cards stay out of this skill.

The shape is fused from three public abstract skills, then cut to this pipeline's claim-lock:

- Five moves as a plan, not as headings: motivation, gap, approach, results, impact ([write-abstract](https://github.com/ShaishavMaisuria/research-paper-lifecycle-skills/blob/main/skills/write-abstract/SKILL.md)).
- One inferential arc, merged when two moves say the same thing, with a result-first opening only when it is clearer ([abstract-writing](https://github.com/msimchowitz/writing-skills/tree/main/for-agents/abstract-writing)).
- Six answers before prose, one mechanism, numbers only with the comparator the manuscript already states, and a mechanical sentence pass ([abstract-writing](https://github.com/Alexyskoutnev/research-skills/tree/main/abstract-writing)).

Do not copy sentences from those repositories or from any other paper.

## What the two abstracts are

1. **Audit abstract** at `reports/humanizer/abstract_audit.md`. A structured card, not polished prose. It is the claim-lock source. It does not enter `{paper}/humanizer/main.tex`.
2. **Journal abstract**, the only abstract in `{paper}/humanizer/main.tex`. One paragraph a reader can follow without the paper. It is written only from the audit card.

The journal abstract must not add or strengthen a claim relative to the audit card, and must not drop an advertised main-line result or a key negative conclusion recorded there. Advertised numbers stay. Other detail may be compressed.

## Read the manuscript first

Read the title, the current abstract, the introduction's contribution sentences, the headline theorem or result, the conclusion, and any limitation the paper already states. For each number or comparison that might enter the abstract, name the table, theorem, or sentence it comes from. Do not infer a result, baseline, or limitation from a generic abstract pattern.

If the manuscript does not contain a number the arc seems to want, leave that magnitude out. Record the gap in the changelog. Do not write a bracketed result slot into `main.tex`.

## Audit card

Write `reports/humanizer/abstract_audit.md` from `../assets/templates/abstract_audit.md` before any journal prose. Six answers, in plain language:

1. **Problem.** The concrete task or object.
2. **Tension.** The specific missing piece or failing condition. "Prior work is limited" is not a tension.
3. **Answer.** One mechanism. Not a list of components.
4. **Evidence.** The strongest result, with the comparator, regime, and metric the manuscript uses. Pair a number only with a partner that is already in the manuscript (before/after, ours/baseline, with/without, rate and the assumption it needs).
5. **Scope.** Assumptions, the key negative or sharpness conclusion, and explicit non-claims.
6. **Close.** The implication or boundary the manuscript already supports.

Also list every advertised main-line result the journal abstract must keep. Mark claim verbs as they stand in the manuscript (`prove`, `show`, `may`, `can`). Those verbs are fixed.

## Pick one opening

Choose one. Do not stack all three closings.

| Opening | Use when |
|---|---|
| Contribution first | A theorem or one mechanism is the paper. Sentence 1 names what is proved or constructed, with the manuscript's verb. |
| Tension, then the answer | A familiar method fails a specific condition that this paper handles. One tension sentence, then the answer. |
| Familiar anchor | The paper extends a named standard object. Sentence 1 names that object; sentence 2 states the extension. |

Default for a statistics paper with both a theorem and a simulation: tension or anchor in one sentence, then the mechanism, then the headline guarantee and the one simulation comparison the manuscript advertises.

## Journal paragraph

Write one paragraph, in this order, merging a move when it repeats the previous sentence:

1. Motivation: who or what the problem is for. No "has attracted much attention."
2. Gap: the specific condition the approach addresses.
3. Approach: the method once, then the single idea that makes it work.
4. Results: the headline guarantee in words, plus the one comparison that carries it. A rate stays with its assumption. A simulation number stays with its design and baseline.
5. Close: the licensed implication, or the key negative if that is the advertised ending. Do not close by announcing code, a repository, or future work. If the last sentence only repeats the previous one at a higher level, delete it.

A result-first sentence may replace moves 1–2 when the comparison is the clearest way into the argument. The gap must still be visible in that sentence.

Length is a convention, not a venue rule: about 150–220 words, usually 6–9 sentences. Do not pad to reach it. If `main.tex` already states an abstract word limit, obey that limit instead. Do not look up a conference CFP and do not invent one.

The paragraph must stand alone:

- No `\cite`, `\ref`, `\eqref`, `\url`, or web address.
- No display math. A rate or symbol that must appear is written with the words and the number already on the audit card.
- No undefined acronym. Spell it, or omit it if the audit card can do without it.
- No "This paper presents," "On the empirical side," "On the theoretical side," or "Beyond proposing."
- "This" or "These" takes a noun: "This bound", not "This shows".

## Sentence pass

After the claim-lock check, and not before:

- The doer and the verb sit near the start of the sentence.
- One job per sentence. Split a sentence that chains "and … which … while …" only when the split keeps negation, modality, quantifiers, and comparison direction.
- Aim near 20 words. A sentence may exceed 28 words when it holds a claim and the condition that claim needs. Do not split that condition off into a stronger sentence.
- Keep the manuscript's verb. `may` stays `may`. `prove` does not become `show`, and `show` does not become `prove`. Do not delete `can` or `could` when they carry the claim's modality.
- Do not add "significantly," "novel," or a sharper comparative ("state of the art", "the first") unless that phrase is already on the audit card.
- No contractions.

## Checklist

The journal abstract is not done until every line is true:

- [ ] Audit card exists and is not pasted into `main.tex`
- [ ] A reader can state the problem and the one answer after one reading
- [ ] The gap is the condition this paper addresses
- [ ] Only one mechanism is explained
- [ ] Every number matches the manuscript source named on the card, including its comparator
- [ ] Advertised main-line results and key negatives on the card still appear
- [ ] No claim is stronger or weaker than the card
- [ ] The close is an implication or boundary from the card, not a second summary
- [ ] No citation command, undefined acronym, display math, or placeholder bracket
- [ ] Read aloud once; revise any sentence that snags, without touching the claims

## Boundaries

- Edit only `{paper}/humanizer/main.tex` and `reports/humanizer/`.
- Do not start `venue-adaptation` and do not build a registration card.
- Do not treat this pass as a way to evade an AI-use detector.
