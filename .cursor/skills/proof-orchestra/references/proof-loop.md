# Proof Loop Protocol

## Repair-budget prompt (ask before a new loop)

> 理论陈述已锁定，将对模块 **`{module}`** 按 **单条义务 hop** 跑 **草稿 → Lean 形式化 → lake build → 修复 → 审计闭账**。请设置 kernel 修复轮数 `N`（正整数）：
>
> - 若该模块 informal 已是 `draft_proved`，跳过草稿，直接形式化
> - 每轮修复只处理 **Lean 编译错误**，不删 `sorry` 冒充证完
> - 可选：`1`–`10`（上限 10）；回复 `default` 则 `N=5`
>
> 停止条件：该模块内开放义务均被 `proof-verification` 签为 `closed`；或修复次数用尽；或陈述需要弱化/你中止。编排器不能把事实图标成 `closed`。

Wait for the reply before `init_proof_loop.py`, **unless** `reports/pipeline_state.json` has `policy=auto_continue_recommended` — then set `N=5`, log `decision=max_repair_rounds`, and start. Lean hops are required; missing `lake` is `infra`, not a skip.

## What one hop counts as

One hop = one obligation id. A module is a sequence of hops.

```text
draft       = proof-drafting for this id (skipped if drafted / module draft_proved and not reopened)
formalize   = lean-formalization focused on this id
build       = package-wide lake build + sorry inventory
repair      = lean-formalization kernel-only fix (counts against N)
audit       = proof-verification Passes 0–5 + close_facts.py on this id
sorry_scan  = once, after the last id in the module is signed closed
```

`max_repair_rounds = N` ⇒ at most **N** repair hops after failed builds **for the current loop**. Draft/formalize/audit do not count against `N`.

After a signed `closed` hop, `status_proof_loop.py --mark-audit-done` advances to the next open id in the same module. The last id enters `sorry_scan`. `scan_sorry_citations.py --module <id> --apply` keeps a sorry only when it cites a locatable external result, and deletes every other sorry in that module. `--mark-sorry-scan-done --ok` then stops with `module_complete`. A purge stops with `sorry_purged` and does not open experiments.

## `loop_state.json` fields

| Field | Meaning |
|---|---|
| `max_repair_rounds` | User-chosen N (1–10) |
| `repairs_used` | Repair hops consumed |
| `module` | Current module id |
| `obligation` | Current hop id |
| `hop_unit` | `obligation` |
| `fact_graph` | `theory/fact_graph.json` |
| `phase` | `ask_rounds` \| `draft` \| `formalize` \| `build` \| `repair` \| `audit` \| `sorry_scan` \| `stopped` |
| `lake_build_ok` | Last build |
| `headline_sorry_count` | `THM-*` sorry |
| `support_sorry_count` | `LEM-*` sorry |
| `preserve_existing_gates` | If true, do not rewrite informal `allow_*` in readiness_status |
| `stop_reason` | Null until stopped |

## Lean gate interpretation (written to `verification/lean_status.json`)

After a successful build + registered inventory:

- `allow_experiment_design_lean`: build OK, unregistered sorry = 0, missing decls = 0 (support `sorry` allowed)
- `allow_manuscript_handoff_lean`: the above **and** either `headline_sorry_count == 0`, or `reports/proof/sorry_citation_scan.json` has `scope=package`, `applied=true`, `purged_count=0`, and `blocked_by_prior_purge=false` (every remaining sorry, including `THM-*`, cites a locatable external result)

Informal USE-C still blocks true manuscript/experiment handoff when `preserve_existing_gates` is false; Pass5 records both.

## Routing

| Informal module status | First phase after init |
|---|---|
| `draft_proved` | `formalize` |
| `drafting` / missing proofs | `draft` |
| `needs_weakening` / `blocked` | do not init; ask user |
