# Venue targets: Big Four + JMLR + TPAMI

Short scientific/editorial **posture cards** for drafting and AE mock review. This is **not** a submission-format checklist (that is `venue-adaptation` after an explicit fork ask).

**Attribution:** Big Four bullets condensed from [gyf9712/stat-writing-skills](https://github.com/gyf9712/stat-writing-skills) `stat-venue-checklists.md` (MIT). JMLR / TPAMI cards are ours. **No “last checked” dates.** Items marked **verify-official** must be confirmed on the journal’s current author guidelines / portal before submission.

COLT note only: COLT is a learning-theory conference (JMLR proceedings style historically); not a primary target here—use only if the user explicitly names it.

## Shared stats-journal norms (Big Four)

- Author–year citations common; single-column manuscript culture
- Strong norms on length even when no hard cap
- Supplement for long proofs / extra sims usual
- Reproducibility / data+code statements increasingly expected — **verify-official** per journal
- Do not invent anonymity rules; check portal (**verify-official**)

## Annals of Statistics (AoS)

| Axis | Posture |
|---|---|
| Paper-type fit | Deep theory: rates, minimax, new frameworks; incremental method papers usually weak fit |
| Length posture | Often long main + supplement; no universal hard cap — write dense, not padded |
| Anonymity | Historically single-anonymised / authors visible — **verify-official** |
| Theory vs empirics | Theory primary; sims valued but secondary; real data optional for pure theory |
| Supplement | Full proofs expected (sketch in main + complete in supplement) |
| Reproducibility | Data/code statements increasingly recommended — **verify-official** |
| Class hint | IMS `imsart` `[aos]` when formatting for submission |

## JASA — Theory & Methods (T&M)

| Axis | Posture |
|---|---|
| Paper-type fit | Methodology + real theoretical content; illustrative data common |
| Length posture | Tight main-text culture; long proofs/extra sims → supplement. Working lore often cites a ~35 double-spaced page main limit — **verify-official** what counts |
| Anonymity | Do not assume double-blind — **verify-official** |
| Theory vs empirics | Both expected: proofs (often in supplement) + simulations; applications usually present |
| Supplement | Separate upload culture for overflow |
| Reproducibility | Strong ASA/JASA reproducibility culture (ACC / code packages in the ecosystem) — **verify-official** current ACC/portal rules |
| Abstract | Keep short (often ~200–250 words in practice) — **verify-official** if a hard cap exists |

## JASA — Applications & Case Studies (ACS)

| Axis | Posture |
|---|---|
| Paper-type fit | Application-driven; specific scientific question + dataset carry the paper |
| Length / supplement / repro | Same family constraints as T&M — **verify-official** |
| Theory vs empirics | Empirics and domain utility primary; methods serve the case |
| Track choice | If the paper would not exist without the dataset/question → ACS; if method is primary and data illustrative → T&M |

## JRSS Series B (JRSS-B)

| Axis | Posture |
|---|---|
| Paper-type fit | Foundational methodology + deep theory; novelty over incremental tweak |
| Length posture | Substantial main + supplement typical; exact limits — **verify-official** |
| Anonymity | **verify-official** |
| Theory vs empirics | Theory deep; empirics support generality of the idea |
| Supplement | Extra proofs / experiments |
| Editorial note | Extremely selective; contribution must feel general, not niche gadget |

## Biometrika

| Axis | Posture |
|---|---|
| Paper-type fit | Concise methodology/theory; regular / synthesis / miscellanea tracks |
| Length posture | Short-paper culture (regular/synthesis often thought of as ≲20 pages; miscellanea tighter) — **verify-official** current caps |
| Anonymity | Single-anonymised peer review is the usual description — **verify-official** |
| Theory vs empirics | Precise theory + focused empirics; house prose is spare |
| Supplement | Separate PDF supplement common |
| Reproducibility / a11y | Data/software encouraged; figure alt-text and AI-use declarations appear in OUP-era guidance — **verify-official** |
| Voice | Strictest Big Four prose discipline (see `patterned-prose` style-discipline-big4) |

## JMLR

| Axis | Posture |
|---|---|
| Paper-type fit | ML / statistical learning with clear contribution; theory, algorithms, and/or substantial empirics |
| Length posture | Historically flexible / long-form journal culture vs conference caps — **verify-official** current guidelines |
| Anonymity | Review model has varied; do not assume — **verify-official** |
| Theory vs empirics | Either strong theory or strong empirics can carry; both must match claims |
| Supplement / appendices | Common for proofs and extra experiments — **verify-official** |
| Reproducibility | Code and experiment detail expected in practice for empirical claims — **verify-official** |
| Voice | Clear contribution bullets + honest related work (ML-readable); still avoid AI telltales and hype |

## IEEE TPAMI

| Axis | Posture |
|---|---|
| Paper-type fit | Pattern analysis / computer vision / ML methods with high empirical or systems+theory bar |
| Length posture | IEEE page/overlength culture for submissions — **verify-official** current page charges/limits |
| Anonymity | IEEE journals often use double-anonymized review for new submissions — **verify-official** |
| Theory vs empirics | Empirics usually heavy; pure theory must still meet IEEE significance bar |
| Supplement | Supplementary material common for proofs/extra results — **verify-official** |
| Reproducibility | Code/data expectations rising across IEEE — **verify-official** |
| Voice | Explicit contribution list + thorough related work; no overclaim; avoid AI-patterned prose |

## Using these cards

- **manuscript-writing:** choose skeleton density and contribution voice; do not auto-fork templates
- **peer-review** venue-bar / AE mock: judge contribution–evidence fit against the named card
- **patterned-prose:** Big Four quieter; JMLR/TPAMI allow clearer contribution framing but same anti-AI discipline
- Format packaging only after user explicitly asks for `venue-adaptation`
