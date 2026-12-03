# STAT-Research-Pipeline

中文：[README.zh-CN.md](README.zh-CN.md).

Skills that carry one statistics or data-science paper from a research proposal to a compilable manuscript, then through a review–revise loop.

This project was first built and verified in Cursor. The skills and the orchestration framework can be migrated to other agent tools, such as Codex, CC, and Harness.

The contracts submitted with this package are in [`.cursor/skills/`](.cursor/skills/). They are the 2026-11-29 snapshot recorded in [`VERSION`](VERSION): fifteen contracts, with `.cursor/skills/humanizer/abstract-writing/SKILL.md` as the `humanizer-abstract` module. Bytecode caches are not included.

Open **this directory** as the Cursor project. Cursor loads these contracts from `.cursor/skills/`. The technical report is in [main.pdf](main.pdf). It states the contracts. These pages say how to start a run. Where a script and a prose note disagree, the script and the JSON file named by the skill are authoritative.

## Orchestration

![Orchestration of the skills framework](docs/orchestration.svg)

The left column is the pre-manuscript regime. It calls the proof hop on the right, one obligation at a time, and returns for the experiment decision. A later plan that sets `needs_lean` uses that same hop, then starts the next review cycle at `R0`. After a clean stop the pipeline asks once whether to open humanizer.

## Examples

[`examples/`](examples/) holds three sample papers produced with this pipeline (work drafts, not submissions):

1. [`demo1.pdf`](examples/demo1.pdf) — *Detection Boundaries and False Spectral Spikes under Dithered Quantization* (detection boundary and contiguity/singularity for dithered quantized spiked models).
2. [`demo2.pdf`](examples/demo2.pdf) — *Anti-concentration for Selected Coordinates and an Explicit Same-Sample Remainder under a Smooth Studentized-Mean Envelope* (selected-maxima anti-concentration and same-sample Kolmogorov remainders).
3. [`demo3.pdf`](examples/demo3.pdf) — *In-context ridge with an observed task prior: mean covariance, dense-regime concentration, and a plug-in alignment limit* (observed task-prior ridge, dense-regime concentration, and plug-in alignment).

On these papers, **Grok 4.7 xHigh Fast** carried out more than 95% of the work. Each paper ran about 30–60 rounds of the review–revise loop. A researcher still needs to intervene at critical branching points.

## Start

1. Put `research_proposal_<slug>.md` in this directory. A heading skeleton is in [examples/research_proposal_skeleton.md](examples/research_proposal_skeleton.md). Fill the base-paper arXiv id or DOI before the run. The pipeline does not guess it.
2. Ask Cursor to run from that proposal until a manuscript may be written.
3. `proposal-bootstrap` continues under `auto_continue_recommended` until `phase=manuscript_ready`. It writes `workspace/<slug>/` and does not write `manuscript/main.tex`.
4. When the run says manuscript writing may start, ask for the initial draft.
5. Ask for the review–revise loop and give an integer round budget from 1 to 20.
6. After a clean stop, answer the one question about the humanizer fork.

Details: [docs/usage.md](docs/usage.md). Skill index: [docs/catalog.md](docs/catalog.md). Paths: [docs/artifacts.md](docs/artifacts.md).

## Stops that wait for a person

`claim_change`, `external_id`, `kill_candidate`, and `infra`. Missing `lake` is `infra`. Lean is not skipped.

## Local files

API keys stay in the environment or in `.cursor/secrets/*.env`. Those paths are gitignored. Literature and review search read `SEMANTIC_SCHOLAR_API_KEY` and `OPENALEX_API_KEY` when a search hop runs. Paper trees under `workspace/` are gitignored.

## What a finished paper leaves on disk

A live paper has one root, `workspace/<slug>/`. The slug comes from the proposal filename. An in-progress slug is resumed. A slug that already holds a finished other paper is not overwritten.

| Directory | Writer | What it holds |
|---|---|---|
| `inputs/` | `proposal-bootstrap` | Proposal copy, distilled idea, manifest, reference PDF. |
| `digest/`, `delta/`, `plans/` | `reference-grounded-research` | Digest, delta, theory plan, and experiment plan. |
| `exploration/` | `literature-evidence` | Landscape map and search log. |
| `theory/statements/` | `theory-specification` | Lemma and theorem statements. |
| `theory/proofs/` | `proof-drafting` | Informal proofs and ledgers. |
| `theory/lean/` | `lean-formalization` | Lean sources, build report, sorry inventory. |
| `verification/` | `proof-verification` | The audit and both gates. |
| `experiments/` | `experiment-runner` | Design, runners, and result tables. |
| `manuscript/` | `manuscript-writing` | Generic `main.tex`. |
| `humanizer/` | `manuscript-writing` | The fork copy, written only after the fork is opened. |
| `reports/` | the active orchestrator | The three loop-state files, the handoff page, and the review and prose ledgers. |

One object keeps one identifier from the file that mints it until the file that cites it: `CLM-*` for a claim, `LEM-*` / `THM-*` for an obligation, `USE-A/B/C` for a step rating, `ISS-*` for an issue, `REV-*` for a referee finding, `DAI-*` for a prose finding, and `OPT-*` for a planned change.

## Contact

Contact Chuanlong Xie at clxie@bnu.edu.cn.
