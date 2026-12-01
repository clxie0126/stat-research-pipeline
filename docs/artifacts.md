# Artifacts

A live paper has one root, `workspace/<slug>/`. The slug comes from the proposal filename. An in-progress slug is resumed. A slug that already holds a finished other paper is not overwritten.

`workspace/` in a clone of this repository is empty. The bootstrap skill creates the paper root. Finished work is not a second live root under another name.

## Directories

| Directory | Writer | What it holds |
|---|---|---|
| `inputs/` | `proposal-bootstrap` | Proposal copy, distilled idea, manifest, reference PDF, download log. |
| `digest/` | `reference-grounded-research` | Reference digest, notation map, method skeleton, citation seeds. |
| `delta/` | `reference-grounded-research` | `delta_spec.json` and `contribution_boundary.md`. |
| `plans/` | `reference-grounded-research` | Theory plan, experiment plan, proof-seed index. |
| `exploration/` | `literature-evidence` | Landscape map and search log. |
| `theory/statements/` | `theory-specification` | Lemma and theorem statements. |
| `theory/proofs/` | `proof-drafting` | Informal proofs and ledgers. Not written at specification time. |
| `theory/lean/` | `lean-formalization` | Lean sources, build report, sorry inventory. |
| `experiments/` | `experiment-runner` | Design, runners, and result tables. |
| `verification/` | `proof-verification` | Proof report, informal gates, Lean gates. |
| `manuscript/` | `manuscript-writing` | Generic `main.tex`, bibliography, figures, PDF. |
| `humanizer/` | `manuscript-writing` | Fork `main.tex` only, and only after the fork is opened. |
| `reports/` | the active orchestrator | Loop state, handoff page, review and prose ledgers. |

`manuscript/` and `humanizer/` are different trees. A directory `submissions/<slug>/` is not created.

## Authoritative files

Where a contract names both a JSON file and a Markdown file, the JSON file is authoritative.

- `inputs/proposal_manifest.json` — parsed proposal, Stage-1 claims, depth default.
- `delta/delta_spec.json` — accepted deltas, claim tags, obligation identifiers.
- `theory/proof_obligations.json` — lemma and theorem identifiers, module order, dependencies.
- `theory/fact_graph.json` — closure.
- `plans/proof_seed_index.json` — seed policy. On the proposal path the policy is `seed_later`.
- `exploration/landscape_map.json` — overlap status.
- `verification/status.json` — informal experiment and manuscript gates.
- `verification/lean_status.json` — Lean gates.
- `reports/pipeline_state.json` — pre-manuscript state.
- `reports/proof/loop_state.json` — obligation state.
- `reports/peer-review/loop_state.json` — review-loop state.
- `reports/peer-review/revision_tracker.json` — open referee ledger.
- `reports/patterned-prose/tracker.json` and each round's `findings.json` — prose findings.

`reports/manuscript_handoff.md` lists claims that may be written and claims that are forbidden. The manuscript flag is `allow_manuscript_handoff` in `verification/status.json`.

## Identifiers

One object keeps one identifier from the file that mints it until the file that cites it.

| Family | Minted by | Role |
|---|---|---|
| `CLM-*` | proposal manifest | A Stage-1 claim. `positioning_only` claims are not theorems. |
| `LEM-*`, `THM-*` | theory specification | One proof obligation. One hop of `proof-orchestra`. |
| `USE-A/B/C` | proof verification | Auditor rating of a cited step. |
| `ISS-*` | the skill that finds the mismatch | An issue. A failed pre-registered hypothesis is an issue. |
| `REV-*` | peer review | A referee finding. |
| `DAI-*` | patterned prose | A prose finding. |
| `OPT-*` | a contribution or exit memo | One planned change. The memo names the owner skill. |

A filled citation map is not a completed landscape. A Lean file that builds is not fact-graph closure. A handoff page that exists is not `allow_manuscript_handoff`.
