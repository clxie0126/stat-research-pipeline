# Humanizer invariants

After Stage C edits, all of the following must still match the pre-edit snapshot, except for purely typographic changes recorded in the plan:

- Numbers, including table and simulation values
- Equations and symbol strings
- Citation keys and `\ref` / `\label`
- The text of definitions, assumptions, lemmas, theorems, and corollaries
- Dataset names, model names, and technical terms already defined or cited
- Negation, modality, quantifiers, comparison direction, and claim strength, including inside a sentence that was only split
- Every citation key in a rewritten bracket. Shortening a dump does not delete keys

`may improve` must not become `improves`. `prove` must not become `show`. Do not add a new scientific assertion. On failure, revert the offending edit or restore `main_before.tex`.

## Two-abstract claim-lock

- The detailed audit abstract is written to `reports/humanizer/abstract_audit.md` and does not appear in the compiled manuscript.
- The only abstract in `manuscript/main.tex` is the journal paragraph from `abstract-writing/SKILL.md`.
- The journal abstract must not add or strengthen a claim relative to the detailed audit abstract, and must not drop an advertised main-line result or a key negative conclusion recorded there.
- Details in the journal abstract may be compressed, but advertised main-line numbers must remain, each with the comparator recorded on the audit card.
- Claim verbs in the journal abstract match the audit card. `may` stays `may`. `prove` does not become `show`.
