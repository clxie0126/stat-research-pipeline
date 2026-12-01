# Auto-continue (pre-manuscript)

From a `research_proposal_*.md` until **manuscript writing may start**, do not wait for 「继续」.

Policy id: `auto_continue_recommended`. Stop line: `ready_for_manuscript` (do **not** write `manuscript/main.tex` in this run).

## Halt classes

| Class | Meaning | Agent action |
|---|---|---|
| `proceed` | Next skill / next module / “shall I continue?” | Apply the **recommended** option; log; go |
| `budget` | Numeric cap with a documented default | Apply default; log |
| `claim_change` | Would weaken, drop, relabel, or silently pick a side on a theorem | **Stop and ask** |
| `external_id` | Missing base-paper arXiv/DOI; would guess a PDF | **Stop and ask** |
| `kill_candidate` | Landscape says the core claim is already in the literature at comparable strength | **Stop and ask** |
| `infra` | `lake` missing, download 403, API down | **Stop** (install toolchain / retry). Do not skip Lean. |

「继续」 is always `proceed`. Never use AskQuestion for `proceed` / `budget`.

## Recommended defaults

| Decision | Recommended |
|---|---|
| Workspace slug free | `workspace/<slug>` from the proposal filename |
| Slug exists with `pipeline_state` / `bootstrap_status` in progress | **Resume** that workspace |
| Slug exists as a **finished other paper** | Stop (`claim_change` / irreversible) |
| Base paper id missing | Stop (`external_id`) |
| `class_language_mismatch` / duplicate ids | Stop (`claim_change`) |
| Literature after theory-spec | **Run it.** Focused → Narrow; Full → Deep |
| `overlap=clear/adjacent` | `pursue` |
| `overlap=crowded` | `narrow_claim` if a one-line distinction exists, else `defer` that delta; **do not** delete the theorem; log |
| `overlap=anticipated` or `kill_candidate` | Stop (`kill_candidate`) |
| Proof scope | All Stage-1 modules in `module_schedule.md` order (optional modules included) |
| Lean | **Required.** Runs inside `proof-orchestra` (`formalize` → `lake build` → `repair`), not a separate pre-manuscript skill |
| `max_repair_rounds` | `5` (cap is 10) |
| Lean / `lake` missing | Stop (`infra`). Do not skip Lean or wait for 「继续」 |
| Experiments | If `plans/experiment_plan.md` exists **and** `allow_experiment_design`: smoke then fullish. If no Experiments section: skip; manuscript theory-only |
| Write the paper | **No.** Stop at `ready_for_manuscript` and tell the user they may start `manuscript-writing` |

Log every applied default in `reports/pipeline_state.json` → `decisions[]`:

```json
{
  "at": "ISO-8601",
  "decision": "max_repair_rounds",
  "halt_class": "budget",
  "applied": 5,
  "reason": "auto_continue_recommended default"
}
```

## What still blocks

- Blocking parser conflicts
- Statement vs appendix class mismatch
- Weakening `theory/statements/` or `delta_spec` claims
- Landscape `anticipated` / `kill_candidate` on a load-bearing delta
- Informal USE-**C** or fact-graph `blocked` on a headline theorem
- `lake` missing / kernel still failing after 5 repairs
- User later verbal lock that contradicts the distilled idea

After a block is resolved in chat, resume without a second 「继续」.

## Script

```bash
python .cursor/skills/proposal-bootstrap/scripts/check_pipeline.py \
  --workspace workspace/<slug> --write
```
