# Pass criteria (proposal → manuscript-ready)

Machine subset is `check_pipeline.py`. Agent-only rows are still **required**; do not mark a gate green on file existence alone.

Logical invariants (all phases):

1. **No strengthening.** Quantifiers, rates, probability mode, and hypothesis class stay ≤ the proposal §4 / distilled locks.
2. **No silent side-picking.** §4 vs appendix disagreement is a block, not a rewrite.
3. **Trace.** Every Stage-1 obligation id is the same string in manifest → delta → statements → ledger → fact graph.
4. **Acyclic deps.** Module `priority` and `depends_on` form a DAG; prove in that order.
5. **Honest status.** `draft_proved` ≠ fact `closed`; `CLOSED-LOCAL` ≠ verified.

---

## P0 — Inputs (`phase=inputs`)

| Check | Pass iff |
|---|---|
| Manifest | `validate_manifest.py` OK |
| Stage-1 set | Every non-`positioning_only` §4 claim is in `claims[]` (optional kept) |
| Reference dest | ≥1 `citation_map` row with `dest=reference` |
| Base id | `base_paper.arxiv_id` or `doi` non-empty (else `external_id`) |
| Blocking conflicts | `conflicts` has no `severity=block` |
| Files | Proposal copy + `research_idea.md` + `proposal_manifest.json` + `DOWNLOAD_LOG.md` |
| Reference PDF | `inputs/reference_paper.pdf` exists and size > 0 **or** log says NEED_ID (then halt) |
| Seeds | `plans/proof_seed_index.json` validates, `policy=seed_later` |

## P1 — Ingest (`phase=ingest`)

| Check | Pass iff |
|---|---|
| Digest sections | `digest/reference_digest.md` has all ingest-protocol headings |
| Theorems | Each main theorem lists assumptions or `assumptions_unclear` |
| Notation | `notation_map.json` + `method_skeleton.json` parse |
| Seeds | `citation_seeds.json` has ≥1 `core_citations` |
| Lock | Digest does not strengthen rates vs the reference; uncertain math marked `[UNCLEAR]` |

## P2 — Delta (`phase=delta`)

| Check | Pass iff |
|---|---|
| JSON | `validate_delta_spec.py` OK |
| Coverage | Every non-positioning manifest claim id appears in some `theory_obligations` or `claim_ids` |
| Accepted body | Each `accepted` delta has non-empty `keep`, `change`, `why_nontrivial`, `success_criteria`, `failure_modes`, ≥1 obligation |
| Basis | Proposal-driven deltas have `acceptance_basis: research_proposal` |
| Literature flag | `handoff.literature_evidence` is still false until P5 |
| Boundary | `contribution_boundary.md` matches JSON inventory |
| Logic | `change` is not a notation-only rewrite; `failure_modes` would actually falsify the claim |

## P3 — Plans (`phase=plans`)

| Check | Pass iff |
|---|---|
| Theory plan | Contrast table vs **Base theory**; full Stage-1 obligation list; prove order; risks; seed index pointer |
| Order | Prove order is a linear extension of the roadmap DAG |
| Experiments | `experiment_plan.md` exists **iff** `experiments.present`; protocol only, no numbers |
| Empty sims | If no Experiments section, every delta `experiment_obligations` is `[]` |

## P4 — Theory specification (`phase=theory_spec`)

| Check | Pass iff |
|---|---|
| Artifacts | All files in theory-specification artifact-contract |
| ID map | Every accepted theory obligation ↔ ≥1 lemma/theorem id in `proof_obligations.json` |
| Statements | That id appears in `statements/lemmas.md` or `theorems.md` with quantifiers visible |
| Optional | Optional claims have `flags` containing `optional`; still scheduled |
| Positioning | `positioning_only` ids are **not** theorems |
| Graph | `fact_graph.json` seeded; all `open`; `sync_fact_graph.py --check-closer` clean |
| Status | `theory_specification_complete=true`, `statements_only=true` |
| Logic | Statement is not stronger than §4; symbols in `notation_freeze.md` |

Do not write `theory/proofs/` here.

## P5 — Literature (`phase=literature`)

| Check | Pass iff |
|---|---|
| Map | `exploration/landscape_map.json` validates |
| Coverage | Focused: `provisional` OK; Full: `novelty_check.md` exists |
| Per delta | Every **accepted** delta has `overlap_status` ≠ `unknown` without reason |
| Load-bearing comparators | At least one of `arxiv-mcp` / full-text / abstract recorded in `search_log` |
| Crowded | Recommendation is `narrow_claim` or `defer`, logged under auto-continue |
| Anticipated / kill | **Not** auto-passed — halt |
| Flag | `handoff.literature_evidence=true` only after the map validates |

Citation-map PDFs ≠ landscape.

## P6 — Informal proofs (`phase=prove`, draft hop)

| Check | Pass iff |
|---|---|
| Coverage | `check_proof_coverage.py --require-ledger --check-fact-graph` OK for in-scope modules |
| Seed policy | Appendix used as rewrite source; ledger rebuilt; not pasted as closed |
| Triage | Each obligation has `PROVABLE_*` or honest `NOT_CURRENTLY_JUSTIFIED` |
| Steps | Every nontrivial step has `CLOSED-LOCAL` (named identity) or `CLOSED-CITED` (applicability block) |
| No silent weaken | `statements/` unchanged unless a prior `claim_change` ask succeeded |
| Logic | Quantifiers in the proof match the statement; inversion of logs/rates is written |

## P7 — Audit / Lean (`phase=prove`, audit hop)

| Check | Pass iff |
|---|---|
| Passes | Informal Pass0–4 complete for in-scope ids |
| Identities | Pass1 table has ≥1 re-derived identity/inequality **per headline theorem** (not “standard”) |
| USE tags | No undisclosed **C**; **B** listed |
| Close | Each audited id signed `closed` or `blocked` by `proof-verification` |
| Lean | **Required.** `theory/lean/` exists; `lake build` OK; no unregistered `sorry`; a remaining `sorry` must be an explicit external citation |
| Sorry scan | `reports/proof/sorry_citation_scan.json` has `scope=package`, `applied=true`, `purged_count=0`, and `blocked_by_prior_purge=false` before experiments |
| Lean toolchain | `lake` on PATH. If missing: pipeline `halt_class=infra` (do not skip) |
| Verdict | Experiments: no **C**. Manuscript: no **C**; **B** disclosed; informal `PASS` or listed `PASS_WITH_CONDITIONS` **and** Lean manuscript gate |

Only this skill may set fact-graph `closed`.

## P8 — Experiments (`phase=experiments`, skip if no plan)

| Check | Pass iff |
|---|---|
| Gate | `allow_experiment_design` true (informal **and** Lean experiment gate) |
| Order | Smoke before fullish; smoke catastrophe ⇒ do not interpret later blocks |
| Numbers | Tables under `experiments/results/`; no hand-waved percentages |
| Mismatch | Pre-registered hypothesis fails ⇒ ISS, not a rewritten theorem |
| Theory-only | Skipped cleanly; manuscript must not claim simulation results |

## P9 — Manuscript-ready (`phase=manuscript_ready`) — **stop line**

| Check | Pass iff |
|---|---|
| `verification/status.json` | `allow_manuscript_handoff=true` |
| Lean | `verification/lean_status.json` `allow_manuscript_handoff_lean=true` (no `THM-*` sorry, unless the package sorry scan kept it as an explicit external citation) |
| Claims | ≥1 `ready_for_handoff` non-aspirational claim; blocked not presented as theorems |
| Handoff page | `reports/manuscript_handoff.md` lists allowed/forbidden claims |
| Sims | Either result tables exist, **or** theory-only lock + “no numbers” in handoff |
| Pipeline | `check_pipeline.py` reports `phase=manuscript_ready` with no failed required gates |

Then **stop**. `manuscript-writing` is a separate user-visible step (or a later explicit ask). Do not auto-start `research-orchestra`.
