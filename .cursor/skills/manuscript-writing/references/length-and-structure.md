# Length and Structure (Initial Draft / Regeneration)

## Default length gate

For a fresh initial draft or an explicit regeneration pass, target:

**PDF ≥ 30 pages**, counting main text + appendix + bibliography (same `main.pdf`).

Light peer-review typo fixes do not re-trigger this gate unless the user asks to regenerate.

## Recommended page budget (approximate)

| Block | Target pages |
|---|---|
| Abstract + Intro + Related work | 6–8 |
| Setup | 3–4 |
| Asymptotics | 5–7 |
| Testing | 3–4 |
| Experiments | 4–5 |
| Discussion | 3–4 |
| Appendix (proof sketches, extra remarks) | 6–10 |
| Bibliography | 2–3 |

Adjust by content; do not pad with repetition. Prefer additional cited literature synthesis, fuller assumption discussion, module-by-module exposition, experimental interpretation, limitations, and appendix proofs drawn from `theory/proofs/`.

## Completeness checklist

- [ ] Dedicated related-work section or a Layer-2 Intro plus extended related-work subsection totaling substantial citation density
- [ ] Discussion covers limitations, open ISS, extensions, and broader implications without overclaim
- [ ] Appendix contains module-wise proof sketches (data mult/add, grad, param caveat, OLS, testing)
- [ ] `refs.bib` has a rich set of real entries actually cited
- [ ] `check_page_count.py --min-pages 30` passes

## Anti-padding rules

- Do not duplicate the same paragraph in Intro and Discussion.
- Do not paste large blocks of the reference paper.
- Do not invent theorems or numbers to fill pages.
- Extra length must come from supported exposition, literature context, and archived proof sketches.
