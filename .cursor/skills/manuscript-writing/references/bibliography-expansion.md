# Bibliography Expansion

## Goal

A regenerated Stage-1 manuscript should cite a **rich** set of real references (typically 40+ entries once related work and discussion are expanded), all present in `refs.bib`.

## Protocol

1. Start from seeds already in the workspace (`refs.bib`, digest citations, Zhang–Su–Zou).
2. Add standard works the paper actually discusses: SGD CLT, Polyak–Ruppert, M-estimation, quantization/compression, linear model inference.
3. Prefer canonical bibliographic metadata (authors, year, title, venue/arXiv).
4. Every new `\cite{key}` must exist in `refs.bib`.
5. Never invent papers, authors, or years.
6. In related work and discussion, cite in clusters (2–4 keys) rather than single decorative cites.

## Verification

After expanding, run LaTeX+BibTeX and fix undefined citations. Remove unused entries only if sure they will not be cited in the same regeneration pass; keeping unused real entries is acceptable.
