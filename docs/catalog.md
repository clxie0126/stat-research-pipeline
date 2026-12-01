# Catalog

Fifteen contracts. `humanizer-abstract` is the module `humanizer/abstract-writing`, not a fourth orchestrator. Orchestrators schedule work and write a loop-state file. They do not write proofs, Lean files, theorem statements, simulation numbers, or manuscript prose, and they do not close the fact graph.

| Skill | Class | Starts when | Authoritative artifact | Must not |
|---|---|---|---|---|
| `proposal-bootstrap` | orchestrator | A proposal file is given. | `reports/pipeline_state.json` | Write `main.tex`. |
| `proof-orchestra` | orchestrator | Theory specification is complete. | `reports/proof/loop_state.json` | Close a fact. |
| `research-orchestra` | orchestrator | A compilable generic manuscript exists. | `reports/peer-review/loop_state.json` | Rewrite a theorem. |
| `reference-grounded-research` | worker | Inputs exist, or a paper and an idea are given. | `delta/delta_spec.json` | Invent a theorem. |
| `theory-specification` | worker | Accepted deltas and a theory plan exist. | `theory/proof_obligations.json` | Write proofs. |
| `literature-evidence` | worker | Seeds or deltas exist. | `exploration/landscape_map.json` | Open `REV-*`. |
| `proof-drafting` | worker | An obligation is ready to prove. | `theory/proofs/` | Set a gate flag. |
| `lean-formalization` | worker | The proof phase is formalize or repair. | `theory/lean/` | Edit statements. |
| `proof-verification` | worker | A draft or a Lean build is ready to audit. | `verification/status.json` | Invent a missing step. |
| `experiment-runner` | worker | The experiment gate is open and a plan exists. | `experiments/results/` | Invent a percentage. |
| `manuscript-writing` | worker | A handoff gate, a review, or a prose plan says so. | `manuscript/main.tex` | Verify a `REV-*`. |
| `patterned-prose` | worker | The phase is `prose_audit`, or the user asks. | `reports/patterned-prose/.../findings.json` | Edit `main.tex`. |
| `peer-review` | worker | The phase is `review`, or the user asks. | `reports/peer-review/R{k}/review_findings.json` | Edit `main.tex`. |
| `humanizer` | worker | A clean stop, and the user says yes. | `reports/humanizer/` | Edit the generic manuscript. |
| `humanizer-abstract` | module | The humanizer pass is writing abstracts. | `reports/humanizer/abstract_audit.md` | Put the audit card in the PDF. |

Only `proof-verification` may set fact-graph `closure=closed`, by running `close_facts.py`. Only `peer-review` may mark a `REV-*` finding verified. Only `manuscript-writing` may mark a `DAI-*` finding addressed.

Paths above are under `workspace/<slug>/`.
