# Logic consistency

Use this on every Stage C audit, in the same pass as prose, blocked verbs, and organization. Scope is the abstract plus the main body. Stop at `\appendix`. Enter the appendix only when a main-text sentence sends the reader there and the appendix then says something else.

This check is about whether the argument follows. It is not a search for missing transition words. A paragraph that already continues the same object, quantifier, and claim does not need a bridge sentence. A smooth `Furthermore` that changes the object or the claim is still a jump.

## Full-text consistency

Read the abstract, the introduction's stated argument, each later section, and the concluding remarks as one chain.

Flag a clash when a later sentence does not match an earlier one on any of these:

- the object (estimand, test, region, procedure)
- the scope (known versus estimated target, which hypotheses, which groups)
- what a procedure returns
- a negative conclusion (a withdrawn limit, a theorem that does not cover a display, a comparison that does not hold in every row)
- a number, direction of comparison, or quantifier already fixed earlier

The introduction and the concluding remarks must be able to stand as the same argument. A result named in the abstract must be the result the body actually gives.

Do not treat two correct statements about different objects as a clash. Name the two sentences and the point at which they diverge.

## Local transitions

Walk the main text paragraph by paragraph, including the joint between the last paragraph of a section and the first paragraph of the next.

A joint is natural when the next paragraph does one of these, and the reader can see which:

- continues the same object and claim
- states why the next object is the one required by the previous paragraph
- marks an explicit turn (a restriction, a negative result, a different procedure) with the old object still in view

Flag a logical jump when the next paragraph starts a new claim, object, or conclusion that the previous paragraph did not set up, and no sentence states the link. One finding per broken joint. Record the last sentence of the previous paragraph and the first sentence of the next.

These are jumps:

- a theorem, table, or dataset appears with no sentence saying what question it answers
- a conclusion in the next paragraph uses a condition, a target, or a procedure the previous paragraph did not leave in play
- the next paragraph answers a different question while the prose presents it as the consequence of the previous one
- a section opens by restarting the paper, or by treating the previous result as a different estimand

These are not jumps:

- a new section that the previous paragraph already named
- a short paragraph that only specifies notation for the object just introduced
- a missing `However` or `Therefore` when the logical relation is already in the two sentences

## What an edit may do

If the missing link is already in the draft (an earlier sentence, a theorem, or a table), the plan may add or move a bridge sentence that only restates that link. Keep the numbers, citation keys, quantifiers, negation, and claim strength.

If the two sides really contradict, or the link would need a fact the draft does not contain, record the joint and leave both sentences. Do not reconcile them by changing a theorem, inventing a step, or weakening a verb.
