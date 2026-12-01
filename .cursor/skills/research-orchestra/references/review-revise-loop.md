# Review–Revise Loop Protocol

## Round budget prompt (ask after manuscript is ready)

Send this (adapt tone; keep the choices):

> 论文初稿已可审阅。请设置 **审稿–改稿** 轮数 `N`（正整数）：
>
> - 进入 R1 之前会先做一轮 **patterned-prose** 审计（去 AI 味 **+ 连贯性 + 学术用语**，同一扫描）；若有 `DAI-*`，先改文风并做 claim-lock，再开始审稿
> - 每轮包含：审稿报告 `R{k}` →（若未停止）按意见改稿并写作者回复 → 若该轮开了 `patterned_prose` minor，再做一次同样的扩展审计（最多再改一稿）→ 进入下一轮再审
> - 若某轮科学审稿给出 **`accept`**（且无 blocking）：**不立即停止**。先做 post-accept 精修：`R{k}P` 扩展审计 → 至多一次 DAI apply → `R{k}V` 再审计 → 再做一次科学 **验证审稿**。验证审再次 `accept` 进入出口检查，不立刻停。`minor_revision` 和其他非 accept 建议不提前停，预算未用完则进入改稿。轮数用尽且 blocking 为 0 的 `minor_revision` 也进入出口检查。
> - 扩展审计不计入 `N`。验证审稿计入 `N`；若在 `RN` 才 `accept`，允许临时 +1 只给这次验证（或精修中 abort 后的科学审稿）。
> - 本循环每完成 5 次改稿（第 5、10、15、20 次）后、下一轮科学审稿之前，先做一次贡献检查点：评价学术贡献、对照目标杂志（已指定时）、给出优化方案并执行。方案若卡在未证明的主张上，交给 `proof-orchestra` 做 Lean，不在审稿循环里编造证明。检查点不计入 `N`。若第 5/10/15/20 次科学审稿因轮数用尽而停在改稿之前，先做这次检查点再停。
> - 出口检查 `E{cycle}` 只在循环收束时做一次：验证审 `accept`，或轮数用尽时无 blocking 的 minor。三问与贡献检查点相同，并判断有没有大改。没有大改才结束。有大改则执行方案，必要时 Lean；改完后自动开启下一轮，沿用原来的 `N`，从 `R0` 开始。自动再开不设次数上限。Lean 受阻时不开启下一轮。
> - 可选：`1`–`20`（用户选择上限 20；post-accept 验证可使有效轮次到 21）
> - 直接回复数字即可；回复 `default` 则使用 `N=3`
>
> 停止条件：出口检查认定没有大改（验证审过来的记 `post_accept_verified`，收束的 minor 记 `exit_gate_clear`），或你中止，或用尽 `N` 时结论仍是 major，或 minor 仍有 blocking。预算内的 minor 继续改稿。去味/连贯意见本身不停止循环。大改执行完会自动再开一轮，不把这一次算作停止。

Wait for the user reply before initializing `loop_state.json`.

## Round model (count vs label)

Keep these separate. Mixing them is what breaks continued papers (e.g. quantization-EL R14–R16).

| Concept | Field / formula | Example (new paper) | Example (quantization-EL cycle 8) |
|---|---|---|---|
| Count of scientific reviews **this loop** | `reviews_completed` | 0, 1, 2, 3 | 0, 1, 2, 3 |
| Count of revise hops **this loop** | `revises_completed` | 0, 1 | 0, 1 |
| First scientific folder index | `review_start_round` | 1 | 14 |
| Next / in-progress scientific **label** | `current_review_round` | 1, 2, 3 | 14, 15, 16 |
| Next label when `phase=review` | `review_start_round + reviews_completed` | 1+2 → R3 | 14+2 → R16 |
| Last finished label | `review_start_round + reviews_completed - 1` | 1+2-1 → R2 | 14+3-1 → R16 |
| Prose / report folder | `R{k}`, `R{k}P`, `R{k}V` | `R2P` | `R15P` |

`--mark-review-done K` and `--mark-revise-done K` take the scientific **label** `K` (the `R{k}` folder number). They increment the **count** by 1. They must **never** assign `reviews_completed = K`.

Do **not** set `reviews_completed` from the latest `reports/peer-review/R*` folder number. Old R1…R13 folders on a continued paper are unrelated to this loop’s count.

`round_numbering` is `"local"` when `review_start_round==1`, else `"global"`. `cycle` is optional metadata.

When `phase=review`, scripts set `current_review_round = review_start_round + reviews_completed`. They must not use `reviews_completed + 1` unless `review_start_round==1`.

## What one round counts as

```text
R0 prose        = expanded patterned-prose (AI-flavor + coherence + language); not counted in N
R0 apply        = manuscript-writing DAI apply + claim-lock, only if DAI-* open (at most once)

Review R{k}     = peer-review produces report + findings for round k   [counts]
Revise R{k}     = manuscript-writing addresses open REV-* + author_response_R{k}.md
Post-revise     = if R{k} opened patterned_prose minors:
                    expanded patterned-prose R{k} → at most one DAI apply

On accept (blocking=0), instead of stop:
R{k}P           = post-accept expanded audit                         [not counted]
P apply         = at most one DAI apply
R{k}V           = verify expanded audit                              [not counted]
V apply         = at most one DAI apply if R{k}V still has DAI-*
Verify review   = scientific peer-review                             [counts; +1 if at cap]

C{n}            = contribution checkpoint after revise n, n∈{5,10,15,20}
                  audit → optional Lean handoff → execute the plan     [not counted]
                  Also before a cap stop when reviews_completed is that n
                  and the revise has not run. Not used on an accept path.
```

Budget `max_rounds = N` ⇒ at most **N user-chosen** scientific reviews, plus **at most one** post-accept bonus scientific review when the first `accept` lands at `RN`. Budget compares **counts** (`reviews_completed` vs `max_rounds`), never folder labels.

Typical `N=3` timeline if R2 is the first `accept` (`review_start_round=1`):

1. R0 prose (± apply) → R1 review → revise 1 → (prose only if R1 had patterned_prose minors)
2. R2 review **accept** → `R2P` → apply if needed → `R2V` → apply if needed → R3 verify peer-review
3. If R3 is `accept` → exit audit `E{cycle}`. No major change → stop `post_accept_verified`. A finished major plan starts the next cycle at R0. If R3 is `major_revision` at cap → stop `max_rounds_reached` and ask to extend.

Typical continued-paper timeline if `review_start_round=14` and `N=2`:

1. R14 review → revise 14 → R15 accept → `R15P` / `R15V` → R16 verify
2. Counts stay 1, 2, 3. Labels stay 14, 15, 16.

## `loop_state.json` fields

| Field | Meaning |
|---|---|
| `max_rounds` | Effective scientific-review **count** cap (user N, or N+1 after bonus) |
| `user_max_rounds` | User-chosen N (1–20); bonus does not change this |
| `reviews_completed` | How many **scientific** reviews this loop has finished (a count, not a folder number) |
| `revises_completed` | How many revise passes this loop has finished (a count) |
| `review_start_round` | First scientific label (1 for a new paper; 14 for quantization-EL cycle 8) |
| `round_numbering` | `local` if start is 1, else `global` |
| `cycle` | Optional cycle index (metadata) |
| `phase` | `ask_rounds` \| `prose_audit` \| `prose_apply` \| `review` \| `revise` \| `stopped` |
| `current_review_round` | Scientific **label** for the next/in-progress/just-finished review |
| `last_recommendation` | From latest peer-review |
| `blocking_open_count` | From tracker |
| `stop_reason` | Null until stopped |
| `manuscript_path` | Path under workspace |
| `prose_r0_completed` | True after R0 audit (+ apply if needed) |
| `prose_round` | Integer k for current prose hop (`0` for R0; accepting **label** for `R{k}P`/`R{k}V`) |
| `prose_round_label` | `R0` \| `R{k}` \| `R{k}P` \| `R{k}V` |
| `ai_flavor_open` | Latest **scientific** review opened `patterned_prose` minors |
| `dai_open_count` | Open `DAI-*` after the current prose audit |
| `prose_apply_this_hop` | 0 or 1; cap inner apply loop per prose hop |
| `polish_role` | `none` \| `post_accept_initial` \| `post_accept_verify` \| `verify_review` \| `done` |
| `escalate_to_peer_review` | Latest DAI ledger has open escalate flags |
| `post_accept_bonus_granted` | True after the one-time N→N+1 bump |
| `contribution_checkpoint_every` | 5. Milestones are 5, 10, 15, 20 |
| `contribution_checkpoint_at` | Highest milestone already executed (0 until the first one finishes) |
| `contribution_label` | `C5` / `C10` / `C15` / `C20` while a checkpoint is in progress |
| `contribution_milestone` | The count that opened the current checkpoint |
| `contribution_resume_phase` | `review` or `stopped` — where to go after execute |
| `contribution_needs_lean` | True when the memo requires a proof-orchestra handoff |
| `contribution_lean_status` | `not_needed` / `returned` / `blocked` |
| `contribution_lean_obligations` | Obligation ids named by the memo |
| `target_venue` | Journal/conference name once known; otherwise null |
| `contribution_meets_target_venue` | `yes` / `no` / `unset` |
| `checkpoint_kind` | `periodic` for `C{n}`, `exit` for `E{cycle}`, otherwise null |
| `exit_gate_origin` | `accept` or `minor` while an exit audit is open |
| `exit_gate_restarts` | How many exit-gate major plans have already started a new cycle. Not a cap |
| `major_change` | Exit memo decision. True routes to execution; false stops the loop |

## Syncing with peer-review tracker

After each **scientific** `peer-review` round:

1. Read `revision_tracker.json` → `blocking_open_count`, `recommendation_latest` (`--sync-from-tracker`)
2. `--mark-review-done K` with **label** `K = current_review_round` (must equal `review_start_round + reviews_completed` **before** the increment). Then `reviews_completed += 1`. Do **not** copy `K` or the latest `R*` folder number into the count.
3. Set `ai_flavor_open` from that round’s `review_findings.json`
4. Run **after-review routing** (not the old “stop on first accept”):

| Condition | Action |
|---|---|
| `blocking==0` and `accept` and `polish_role==verify_review` | `phase=exit_audit`, `exit_gate_origin=accept`, label `E{cycle}` |
| `blocking==0` and `accept` otherwise | grant bonus if `reviews_completed >= user_max_rounds`; `phase=prose_audit`, `polish_role=post_accept_initial`, label `R{k}P` with **k = the accept label** (`current_review_round`), not the count |
| non-accept, including `minor_revision` with `blocking==0`, while budget remains | `phase=revise` |
| `minor_revision`, `blocking==0`, at the review cap | `phase=exit_audit`, `exit_gate_origin=minor`, label `E{cycle}` |
| other non-accept at the review cap | `phase=stopped`, `stop_reason=max_rounds_reached`, unless `reviews_completed` is 5, 10, 15, or 20 and that milestone is still open — then `contribution_audit` first, and the stop waits until the plan has been executed |
| else if `reviews_completed >= max_rounds` | `phase=stopped`, `stop_reason=max_rounds_reached`; if this was `verify_review`, reset `polish_role=none` so a later extend + accept re-runs polish |
| else | `phase=revise`; if this was `verify_review`, set `polish_role=none` (re-enter; next accept polishes again) |

5. Do **not** auto-revise an `accept` round. Polish replaces that revise hop.

Cap checks use `reviews_completed` (count) vs `max_rounds`. Never compare `current_review_round > max_rounds` (that false-stops a global loop at R15 when N=2).

## Syncing after a prose hop

After each expanded patterned-prose audit:

1. Read `dai_open_count` and `escalate_to_peer_review` from the hop’s `findings.json` (folder = `prose_round_label`)
2. Route:

| `polish_role` | escalate? | open DAI? | Next |
|---|---|---|---|
| `none` (R0 / mid-loop) | no | yes, apply unused | `prose_apply` |
| `none` | no | no | `review` (`prose_r0_completed` if R0), unless a contribution checkpoint is due |
| `none` | yes | yes, apply unused | `prose_apply` then `review` (or `C{n}` if a contribution checkpoint is due) |
| `post_accept_initial` | no | yes, apply unused | `prose_apply` |
| `post_accept_initial` | no | no | `prose_audit` with `polish_role=post_accept_verify`, label `R{k}V`, reset apply cap |
| `post_accept_initial` | yes | (apply if unused) | then `phase=review`, `polish_role=none` (abort remaining polish) |
| `post_accept_verify` | no | yes, apply unused | `prose_apply` |
| `post_accept_verify` | no | no | `phase=review`, `polish_role=verify_review` |
| `post_accept_verify` | yes | (apply if unused) | then `phase=review`, `polish_role=none` |

After DAI apply + passing claim-lock:

1. Mark applied DAI `addressed` (not `verified`)
2. If `polish_role==post_accept_initial` and not escalate → enter `R{k}V` audit (`prose_apply_this_hop=0`)
3. If escalate during post-accept → `phase=review`, `polish_role=none`
4. If `polish_role==post_accept_verify` and not escalate → `phase=review`, `polish_role=verify_review`
5. Else (R0 / mid-loop) → `phase=review`, unless a contribution checkpoint is due
6. Do **not** re-enter the same hop’s audit after apply (cap one apply per hop)

Entering `review` with `polish_role=none`, or stopping at `max_rounds_reached`, runs the contribution-checkpoint gate below. Post-accept polish (`polish_role` other than `none`) does not.

## Contribution checkpoint (every 5 iterations)

Trigger, using counts in **this** loop (not folder labels):

| Moment | Due when |
|---|---|
| After a revise hop, including its post-revise prose if any, and the next phase would be a normal scientific `review` | `revises_completed` is 5, 10, 15, or 20 and greater than `contribution_checkpoint_at` |
| A non-accept review is about to stop as `max_rounds_reached` | `reviews_completed` or `revises_completed` is 5, 10, 15, or 20 and greater than `contribution_checkpoint_at` |

`accept` goes to post-accept polish and does not open `C{n}`. A milestone already stored in `contribution_checkpoint_at` is not replayed. The checkpoint does not increment `reviews_completed` and does not count against `N`.

Phases: `contribution_audit` → (`proof_breakthrough` only if `needs_lean`) → `contribution_execute` → the deferred `review` or `max_rounds_reached` stop.

### Memo

Write both files before `--mark-contribution-audit-done`:

- `reports/peer-review/C{n}/contribution_checkpoint.json` (authoritative; template `assets/templates/contribution_checkpoint.json`)
- `reports/peer-review/C{n}/contribution_checkpoint.md` (the same answers, for a reader)

Required JSON:

| Field | Rule |
|---|---|
| `checkpoint` | `C5` / `C10` / `C15` / `C20`, equal to `contribution_label` |
| `revises_completed`, `reviews_completed` | Match `loop_state` |
| `contribution_evaluation` | Non-empty. How the academic contribution should be judged, against `delta/contribution_boundary.md` and the manuscript, not against a slogan |
| `target_venue` | `loop_state.target_venue`, or `venue_profile.json` → `venue`. Empty if neither exists. Do not invent a journal |
| `meets_target_venue` | `yes` or `no` when a venue is set; `unset` when it is not. `no` requires `venue_gap`. A blank `target_venue` is filled from `loop_state.target_venue` or `venue_profile.json` before this check, so `unset` is rejected when a venue is already on file |
| `optimization_suggestions` | Non-empty list of strings |
| `plan` | Non-empty. Each item has `id`, `action`, and `owner_skill` ∈ `manuscript-writing` / `proof-orchestra` / `experiment-runner` |
| `needs_lean` | Boolean. True only when a plan item is `proof-orchestra` and `lean_obligations` is a non-empty list of obligation ids |

The audit hop does not edit `main.tex` and does not mark `REV-*` or `DAI-*` verified. If this checkpoint preempts a skipped revise (cap stop), still-open `REV-*` are OPT items or explicitly deferred. The checkpoint is not an author response.

### Execute

- `needs_lean=false` → `contribution_execute`.
- `needs_lean=true` → `proof_breakthrough`. Run `proof-orchestra` on the **paper root** for those ids. `--lean-status returned` only if `proof-verification` closed them. `needs_user`, `max_repair_rounds`, `missing_toolchain`, `inventory_fail`, and `user_abort` are `blocked`. Do not weaken `statements/` to obtain `returned`.
- Then `manuscript-writing` applies `manuscript-writing` items under claim-lock. A stronger theorem may appear only when `contribution_lean_status=returned` and the fact is closed. `experiment-runner` runs only for items that name it; do not invent numbers. Claim-lock FAIL stays in `contribution_execute`.
- `--mark-contribution-execute-done` resumes the next review, or the deferred cap stop. That sets `contribution_checkpoint_at` to the milestone.

```bash
python .cursor/skills/research-orchestra/scripts/status_review_loop.py \
  --workspace "$WS" \
  --mark-contribution-audit-done \
  --write

python .cursor/skills/research-orchestra/scripts/status_review_loop.py \
  --workspace "$WS" \
  --mark-contribution-lean-done \
  --lean-status returned \
  --write

python .cursor/skills/research-orchestra/scripts/status_review_loop.py \
  --workspace "$WS" \
  --mark-contribution-execute-done \
  --write
```

`--mark-contribution-audit-done` reads `reports/peer-review/{contribution_label}/contribution_checkpoint.json` when `--contribution-memo` is omitted. Pass only one contribution or exit mark per invocation. `--mark-review-done` / `--mark-revise-done` are refused during `exit_audit` and during a contribution phase.

## Exit audit

This is not the every-5 checkpoint. `C{n}` still runs inside a cycle and always executes its plan. `E{cycle}` runs once, when that cycle has reached a clean ending, and it may execute nothing.

| Moment | Route |
|---|---|
| Verify review is `accept` and `blocking==0` | `exit_audit`, origin `accept` |
| `minor_revision`, `blocking==0`, `reviews_completed >= max_rounds` | `exit_audit`, origin `minor` |
| `minor_revision` with reviews still under the cap | `revise` |
| Cap stop for `major_revision`, or for minor that still has blocking | `max_rounds_reached`, after a due `C{n}` if any |

A null `cycle` becomes 1 on the first exit audit, so the folder is `E1`. A stored cycle is kept, so quantization-EL cycle 8 writes `E8`.

### Memo

Write both files before `--mark-exit-audit-done`:

- `reports/peer-review/E{cycle}/exit_checkpoint.json` (authoritative; template `assets/templates/exit_checkpoint.json`)
- `reports/peer-review/E{cycle}/exit_checkpoint.md`

Required JSON adds `major_change` to the contribution-checkpoint fields. `checkpoint` is `E{cycle}`.

`major_change=true` when a suggestion changes a theorem statement, a proof obligation, the contribution boundary, or requires a new simulation to meet the journal bar. `needs_lean=true` forces that judgment. Wording, structure, literature organization, and prose style stay in `optimization_suggestions` with an empty `plan`.

`major_change=false` requires an empty `plan`, `needs_lean=false`, and no Lean obligations. The mark then stops:

| Origin | `stop_reason` |
|---|---|
| `accept` | `post_accept_verified` |
| `minor` | `exit_gate_clear` |

Both are terminal. `--extend` refuses them. `init_review_loop.py` without `--force` refuses them.

`major_change=true` uses the same Lean and execute hops as `C{n}`. `--mark-contribution-execute-done` on `checkpoint_kind=exit` opens the next cycle:

- `review_start_round` becomes the next scientific label
- `reviews_completed` and `revises_completed` return to 0
- `max_rounds` returns to `user_max_rounds` (the post-accept bonus does not carry over)
- `phase=prose_audit`, `prose_round_label=R0`
- `cycle` increases by 1
- `exit_gate_restarts` increases by 1

There is no restart limit. The new cycle runs R0, then scientific review. Its own clean accept or clean minor opens another exit audit. Do not ask for `N` again.

A `blocked` Lean status refuses `--mark-contribution-execute-done`. Stay in `contribution_execute`. When the obligation is later closed, `--mark-contribution-lean-done --lean-status returned` from that phase, then mark execute done. Do not put the unproved statement in the manuscript.

```bash
python .cursor/skills/research-orchestra/scripts/status_review_loop.py \
  --workspace "$WS" \
  --mark-exit-audit-done \
  --write
```

`--mark-exit-audit-done` reads `reports/peer-review/{contribution_label}/exit_checkpoint.json` when `--exit-memo` is omitted.

If claim-lock **FAIL**: stay in `prose_apply`; do not advance.

Escalate findings that cannot be fixed without new theory/experiments stay `open`; `peer-review` may open `REV-*` from them. Do not treat DAI escalate as `blocks_submission`.

## User messages between hops

Keep them short:

- After ask: “已记录 max_rounds=N，先做 R0 patterned-prose（AI 味+连贯+用语）审计。”
- After R0 audit: “R0：open DAI=…，escalate=…。进入 DAI 改稿 / 或进入 R{start} 审稿。”
- After review: “R{k} 结论：…；blocking=…；剩余科学审稿=…。若 accept：进入 R{k}P 精修 / 若已是验证审稿且仍 accept：进入出口检查 E{cycle} / 若是轮数用尽的无 blocking minor：进入出口检查 / 否则改稿或停止：…。”
- At an exit audit: “E{cycle}：贡献评价…；目标杂志…；是否达标…；大改=是/否。没有大改则结束。有大改则执行方案，改完后自动开启下一轮。”
- After an exit plan: “E{cycle} 已执行；Lean=不需要/已闭合/受阻。受阻则留在执行阶段。已完成则进入 cycle … 的 R0，审稿从 R{k} 开始。”
- After `R{k}P` / `R{k}V`: “精修审计 …；escalate=是/否。下一跳：apply / R{k}V / 验证审稿 / 中止精修回科学审稿。”
- After revise: “已完成对 R{k} 的改稿与 author_response；准备去味+连贯审计 / 贡献检查点 C{n} / 或准备 R{k+1}。”
- At a contribution checkpoint: “C{n}：贡献评价…；目标杂志…；是否达标…。方案 OPT-…。下一跳：执行 / 或先交 proof-orchestra（义务…）。”
- After the plan: “C{n} 已执行；Lean=不需要/已闭合/受阻。下一跳：R{k} / 或因轮数用尽停止。”

## Extending N

If stopped with blockers and `user_max_rounds < 20`, ask:

> 仍有 blocking 意见。是否把上限从 N 提高到 M（≤20）并继续？

If the post-accept **verify** review used the +1 bonus and was not `accept`, the effective cap is already `user_max_rounds+1` (up to 21). Still ask before continuing.

On yes, run `status_review_loop.py --extend M --write` (not `init_review_loop.py`). That updates `user_max_rounds = max_rounds = M`, keeps `post_accept_bonus_granted` as-is (does **not** add a second bonus), clears `stop_reason`, sets `phase=revise` if `blocking_open_count > 0` and this loop has not yet revised the last review (`revises_completed < reviews_completed`), else `phase=review`. Do not reset `prose_r0_completed`. `M` must be `> user_max_rounds` and `> reviews_completed`.

`--extend` **refuses** `post_accept_verified` / `exit_gate_clear` / `ready_enough` / `blocking_cleared`. A new cycle after those stops is `init_review_loop.py --force --review-start-round K --max-rounds N`.

`init_review_loop.py` without `--force` also refuses in-progress loops, terminal stops, and `max_rounds_reached` (point the agent at `--extend`).

## After terminal stop (humanizer fork)

When `phase=stopped` and `stop_reason` is `post_accept_verified`, `exit_gate_clear`, `ready_enough`, or `blocking_cleared`:

1. Do **not** rewind this loop.
2. Ask once whether to open the `humanizer` fork. Do **not** auto-run it.
3. On yes, hand off to skill `humanizer`. It copies the generic manuscript into `{paper}/humanizer/` and edits only that fork.
4. Do **not** start `venue-adaptation`. Do **not** create `submissions/<slug>/`. Do **not** init a review loop on the fork.

Scientific gaps (`new_theory`, new sims) still return to paper-root `proof-orchestra` / `experiment-runner` during the review loop. They do not open a venue fork.
