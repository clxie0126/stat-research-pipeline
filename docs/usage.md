# Usage

Open this repository as the Cursor project root. Scripts are invoked from that root and take the paper root as `--workspace`.

## Four turns

**Pre-manuscript.** Place one `research_proposal_*.md` at the repository root and ask to run until a manuscript may be written. Phrases the bootstrap skill matches include: 从 proposal 开项目, 自动填充, 做到可以写初稿.

`proposal-bootstrap` drives inputs, ingest, delta, plans, theory specification, the literature map, proving, the package sorry scan, and experiments when a plan exists and the experiment gate is open. Decisions of class `proceed` or `budget` take the documented default and are logged in `reports/pipeline_state.json`. The repair budget default is 5. The hard cap is 10.

The run stops at `ready_for_manuscript` / `phase=manuscript_ready`. It does not write `manuscript/main.tex` and it does not start `research-orchestra`.

**Draft.** Ask for the initial draft only after that stop, and only when `verification/status.json` has `allow_manuscript_handoff: true`. `manuscript-writing` is the writer of `workspace/<slug>/manuscript/main.tex`.

**Review.** Ask for the review–revise loop and give `N`, an integer from 1 to 20. If `N` is missing, `research-orchestra` asks before the loop starts. `R0` is a patterned-prose audit and does not count against `N`. The first `accept` is followed by post-accept prose hops and one scientific verify review. Every five completed revisions, a contribution checkpoint is written before the next scientific review.

**Humanizer.** After `reports/peer-review/loop_state.json` has `phase=stopped` and `stop_reason` is `post_accept_verified`, `exit_gate_clear`, `ready_enough`, or `blocking_cleared`, the orchestrator asks once: 审稿环已经结束。要开 humanizer 分叉吗？ Yes copies the generic manuscript to `workspace/<slug>/humanizer/` and revises only that copy. The generic `manuscript/` stays read-only. No answer leaves both trees unchanged. The question is not asked after the first draft, during an open loop, or on `max_rounds_reached` or `user_abort`.

## Halts

On the pre-manuscript path the run stops and asks for `claim_change`, `external_id`, `kill_candidate`, or `infra`. A missing base-paper arXiv id or DOI is `external_id` and is not guessed. Missing `lake` is `infra`. A sorry scan that deletes a non-external sorry stops as `sorry_purged` and does not open experiments.

A proposal with no `## Experiments` section skips `experiment-runner`. The manuscript must not claim simulation results.

## What a person does not say

Do not ask the pre-manuscript run to continue hop by hop. Do not ask it to write the paper. Do not name a journal in order to open a submission fork. `venue-adaptation` is not in this export.

## Checks

```bash
python .cursor/skills/proposal-bootstrap/scripts/bootstrap_workspace.py \
  --proposal research_proposal_<slug>.md \
  --out workspace/<slug> --download
python .cursor/skills/proposal-bootstrap/scripts/check_pipeline.py \
  --workspace workspace/<slug> --write
```

`check_pipeline.py --write` runs after each pre-manuscript hop. Rows the script does not check are still required by `pass-criteria.md`.
