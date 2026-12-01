---
name: research-orchestra
description: >
  Orchestrate the post-manuscript patterned-prose gate and peer-review ↔
  revision loop with a user-chosen number of rounds (default ask; hard cap 20).
  Use after a compilable manuscript exists, or when the user asks to run review-revise cycles,
  set max review rounds, continue the revision loop, or check loop status.
  Coordinates patterned-prose, peer-review, and manuscript-writing; does not
  itself rewrite theorems or invent simulation numbers. On accept, does not
  stop: runs post-accept polish (expanded patterned-prose including AI-flavor
  + coherence + language, twice) then one scientific verify review. Every 5
  completed review–revise iterations, pause for a contribution checkpoint.
  After a verified accept, or a clean minor at the round cap, run one exit
  review of contribution and journal fit. No major change ends the loop. A
  major change is executed, with a Lean handoff when the plan needs a proof,
  and then the next review cycle starts automatically with no restart cap.
  After a clean terminal stop, ask once whether to open the humanizer fork.
  Do not start venue-adaptation.
---

# Research Orchestra (Review–Revise MVP)

## Core standard

- This skill **coordinates** other skills; it does not replace them.
- After a compilable manuscript is ready, **ask the user how many review–revise rounds to run** before starting the loop.
- `max_rounds` is user-configurable with hard bounds: integer **1–20** (user cap = 20). One post-accept scientific-review **bonus** may make the effective cap **N+1** (at most 21).
- Before the first scientific review, run a mandatory `patterned-prose` audit (`R0`) and, if `DAI-*` are open, a `manuscript-writing` DAI apply + claim-lock. Every patterned-prose hop is a **combined** scan: AI-flavor + coherence + academic language.
- One review “round” means: `peer-review R{k}` → (if not stopped and not accept) `manuscript-writing` revision + author response → if that review opened `patterned_prose` minors, one `patterned-prose` audit (+ at most one DAI apply) → ready for `R{k+1}`.
- **`accept` does not stop.** If `blocking_open_count==0` and recommendation is `accept`, run post-accept polish then a scientific verify review. The verify review's `accept` opens an exit audit; it does not stop by itself (see stop rules).
- **Every 5 review–revise iterations, run a contribution checkpoint** before the next scientific review. Answer: how the academic contribution should be judged; whether it meets the target journal’s bar; what to change. Write the plan, execute it, and if the gap is an unproved claim, hand that obligation to `proof-orchestra` for a Lean breakthrough. The checkpoint does not count against `N` and does not mark `REV-*` verified. See [review-revise-loop.md](references/review-revise-loop.md).
- **Exit audit after a clean ending.** A verify-review `accept`, or `minor_revision` with `blocking==0` at the scientific cap, opens `exit_audit` (`E{cycle}`). Judge whether a major change is required. No major change stops the loop. A major change is executed, including a Lean handoff when needed, and a finished plan starts the next cycle automatically. Restarts are not capped. `exit_gate_restarts` only counts them.
- A non-accept recommendation does not stop the loop while budget remains. `minor_revision` with blockers still open, and `major_revision`, stop as `max_rounds_reached` at the cap. Open `escalate_to_peer_review` aborts remaining post-accept polish and returns to scientific `peer-review`.
- Persist loop state in `reports/peer-review/loop_state.json` (authoritative for orchestration).
- Peer-review may attach novelty logs, scorecards, or readiness memos; stop rules still use `blocks_submission` + recommendation, plus `polish_role`.
- **Count ≠ label.** `reviews_completed` is how many scientific reviews this loop has finished. The folder / report index is `current_review_round` (`review_start_round + reviews_completed` when `phase=review`). Never write a folder number into `reviews_completed`.

## When to run

Start (or resume) when:

1. a live generic manuscript exists — `{workspace}/manuscript/main.tex` — **and**
2. user asks to orchestrate review–revise, **or** manuscript-writing just finished an initial draft and handoff allows review

Do **not** silently start multi-round revision during theory/experiments stages. When this loop stops cleanly, ask once whether to open the `humanizer` fork. Do **not** start `venue-adaptation`.  
Proof / Lean work belongs to **`proof-orchestra`**, not this skill. Do not open a review loop merely because informal proofs exist; for **new** papers, wait until Lean manuscript gates in `verification/lean_status.json` allow handoff (or the user explicitly starts review). Do **not** rewind an already-finished review loop (e.g. quantization-EL cycle 8, R14–R16, `stop_reason=post_accept_verified`) when a Lean pilot is added. `init_review_loop.py` without `--force` will refuse that state.

## Load references only when needed

| Need | Read |
|---|---|
| Round semantics, stop rules, ask prompt, prose hops, contribution checkpoint | [review-revise-loop.md](references/review-revise-loop.md) |
| State schema | [loop_state.json](assets/templates/loop_state.json) |
| Humanizer fork after a clean terminal stop | skill `humanizer` |

## Workspace artifacts

Scripts take `--workspace` (paper root). If omitted, they **discover** the unique live workspace under `workspace/` (currently `workspace/quantization-EL`). Do not copy-paste `workspace/reference-grounded` unless that directory is the paper you are editing.

```text
{workspace}/
├── manuscript/main.tex
└── reports/
    ├── peer-review/
    │   ├── loop_state.json          # orchestra state (counts, labels, phase, polish_role)
    │   ├── revision_tracker.json
    │   ├── R{k}/                    # scientific review outputs (k is the label)
    │   ├── C{n}/                  # contribution checkpoint after n = 5, 10, 15, 20
    │   │   ├── contribution_checkpoint.json
    │   │   └── contribution_checkpoint.md
    │   ├── E{cycle}/              # exit audit after accept, or clean minor at the cap
    │   │   ├── exit_checkpoint.json
    │   │   └── exit_checkpoint.md
    │   └── author_response_R{k}.md
    └── patterned-prose/
        ├── tracker.json
        ├── R0/
        ├── R{k}/                    # post-revise prose, only if that review opened patterned_prose
        ├── R{k}P/                   # post-accept polish (first)
        └── R{k}V/                   # post-accept polish (verify)
```

Set `WS=workspace/quantization-EL` (or another paper root) in the commands below.

After a clean stop, the prose fork is `{paper}/humanizer/main.tex` (skill `humanizer`). The generic `manuscript/` stays read-only. Do not create `submissions/<slug>/`.

## Workflow

### 0. Preconditions

Confirm the live manuscript: generic `{workspace}/manuscript/main.tex`.  
If it does not exist, stop and send the user back to `manuscript-writing`.

### 1. Ask for round budget (mandatory unless already set)

If `loop_state.json` is missing, or `max_rounds` is null/unset, **ask the user in chat** using the prompt in [review-revise-loop.md](references/review-revise-loop.md).

Rules:

- Accept an integer `N` with `1 <= N <= 20`
- If user says “default”, use `N=3`
- If user asks for `>20`, refuse and explain the user cap is 20; offer 20
- Then initialize state:

```bash
python .cursor/skills/research-orchestra/scripts/init_review_loop.py \
  --workspace "$WS" \
  --max-rounds N
```

Continued paper (next cycle after R16): add `--force --review-start-round 17 --cycle 9`.  
Do **not** run init without `--force` on `post_accept_verified` / `exit_gate_clear` / `ready_enough` / `blocking_cleared`.

Do not begin `peer-review` until `max_rounds` is recorded. A new loop starts in `phase=prose_audit` (`R0`), not `review`. First scientific label is `review_start_round` (default 1).

### 2. Drive the loop

While `phase != stopped`:

**A. `prose_audit`** — invoke `patterned-prose` for the label in `prose_round_label` (`R0`, `R{k}`, `R{k}P`, or `R{k}V`). Combined checklist always. Then:

```bash
python .cursor/skills/research-orchestra/scripts/status_review_loop.py \
  --workspace "$WS" \
  --mark-prose-audit-done \
  --dai-findings "$WS/reports/patterned-prose/${PROSE_LABEL}/findings.json" \
  --write
```

`PROSE_LABEL` is `loop_state.prose_round_label` (never hardcode `R0` after the first hop). If `--dai-findings` is omitted, the script looks up that folder automatically.

Routing after audit is in the status script: apply vs `R{k}V` vs scientific `review`, including escalate abort.

**B. `prose_apply`** — invoke `manuscript-writing` **DAI apply** mode (snapshot `main_before.tex` under `reports/patterned-prose/{prose_round_label}/`, apply open `DAI-*`, claim-lock). At most **one** apply per hop. Then:

```bash
python .cursor/skills/research-orchestra/scripts/status_review_loop.py \
  --workspace "$WS" \
  --mark-prose-apply-done \
  --write
```

Post-accept initial apply goes to `R{k}V`, not directly to scientific review (unless escalate). Claim-lock **FAIL** → stay in `prose_apply`; do not mark apply done.

**C. `review`** — invoke `peer-review` for `R{k}` where `k = current_review_round` (`= review_start_round + reviews_completed` when entering this phase). If `polish_role==verify_review`, this is the post-accept **scientific verify** (re-review). Then sync tracker and route:

```bash
python .cursor/skills/research-orchestra/scripts/status_review_loop.py \
  --workspace "$WS" \
  --mark-review-done K \
  --sync-from-tracker \
  --findings "$WS/reports/peer-review/R${K}/review_findings.json" \
  --write
```

`K` is the scientific **label** (folder number), not the count. The script increments `reviews_completed` by 1; it errors if `K` is not the expected next label. `--sync-from-tracker` is required so routing does not reuse a stale `last_recommendation`. If `--findings` is omitted, `R{K}/review_findings.json` is used when present.

Do not start a scientific review when `reviews_completed >= max_rounds` unless a bonus just raised the cap.

**D. `revise`** — invoke `manuscript-writing` revision mode + `author_response_R{k}.md` with `k = last completed label`. Then:

```bash
python .cursor/skills/research-orchestra/scripts/status_review_loop.py \
  --workspace "$WS" \
  --mark-revise-done K \
  --write
```

If `ai_flavor_open` → `prose_audit` for this `k`; else → `review` for `k+1`, unless a contribution checkpoint is due (below). Never used on a fresh `accept` (polish replaces that revise). Cap checks after revise use **counts**, not labels. Post-revise prose finishes before the checkpoint.

**E. `contribution_audit` → (`proof_breakthrough`) → `contribution_execute`** — every 5 completed revise hops in this loop (`revises_completed` ∈ {5, 10, 15, 20}), after that revise and its optional prose hop, before the next scientific review. Also when a non-accept review would stop at `max_rounds_reached` with `reviews_completed` ∈ {5, 10, 15, 20} before that revise: run the checkpoint, then stop. Do not enter this hop on an `accept` / post-accept polish path. Do not replay a milestone already stored in `contribution_checkpoint_at`.

The orchestra writes the memo; it does not open another `peer-review` round and it does not edit `main.tex` during the audit.

1. Read the manuscript, `delta/contribution_boundary.md` when present, the open `REV-*` ledger, and the target venue (`loop_state.target_venue`, else `venue_profile.json` → `venue`).
2. Write `reports/peer-review/C{n}/contribution_checkpoint.json` (authoritative; start from [contribution_checkpoint.json](assets/templates/contribution_checkpoint.json)) and the same answers in `contribution_checkpoint.md`. The memo must answer:
   - How should this paper’s academic contribution be judged?
   - Does it meet the target journal’s standard? (`yes` / `no` / `unset`)
   - What should change, and what is the concrete plan?
3. Then:

```bash
python .cursor/skills/research-orchestra/scripts/status_review_loop.py \
  --workspace "$WS" \
  --mark-contribution-audit-done \
  --contribution-memo "$WS/reports/peer-review/${LABEL}/contribution_checkpoint.json" \
  --write
```

`LABEL` is `loop_state.contribution_label` (`C5`, `C10`, `C15`, `C20`).

4. If the memo sets `needs_lean=true`, phase becomes `proof_breakthrough`. Hand the named obligations to `proof-orchestra` on the **paper root**. Do not write the proof in this skill. `--lean-status returned` only after `proof-verification` has closed those obligations. Any other proof-loop stop (`needs_user`, `max_repair_rounds`, `missing_toolchain`, `inventory_fail`, `user_abort`) is `blocked`. Do not weaken statements so the status can be `returned`.

```bash
python .cursor/skills/research-orchestra/scripts/status_review_loop.py \
  --workspace "$WS" \
  --mark-contribution-lean-done \
  --lean-status returned \
  --write
```

5. `contribution_execute` invokes `manuscript-writing` on `owner_skill=manuscript-writing` items, under claim-lock. A theorem may be strengthened only when `contribution_lean_status=returned` and that fact is closed. `experiment-runner` runs only for plan items that name it; do not invent simulation numbers. Claim-lock **FAIL** stays in `contribution_execute`. If the cap skipped the revise, still-open `REV-*` must be OPT items or explicitly deferred; this hop does not replace `author_response_R{k}.md`.

```bash
python .cursor/skills/research-orchestra/scripts/status_review_loop.py \
  --workspace "$WS" \
  --mark-contribution-execute-done \
  --write
```

Then resume the next scientific review, or the deferred `max_rounds_reached` stop. One checkpoint consumes that milestone, so the matching revise is not a second checkpoint. A periodic checkpoint does not decide the exit gate.

**F. `exit_audit`** — after the loop would otherwise end on a clean recommendation:

| Incoming review | Next |
|---|---|
| Verify review `accept` and `blocking==0` | `exit_audit` (`exit_gate_origin=accept`) |
| `minor_revision`, `blocking==0`, and `reviews_completed >= max_rounds` | `exit_audit` (`exit_gate_origin=minor`) |
| `minor_revision` with budget remaining | `revise` |
| `minor_revision` or `major_revision` with blocking still open, at the cap | `max_rounds_reached` (a due `C{n}` still runs first) |

The first `accept` still goes through `R{k}P` → `R{k}V` → the verify review. Do not open `E{cycle}` on that first accept. If `cycle` is null, the first exit audit sets it to 1 and writes `E1`.

Write `reports/peer-review/E{cycle}/exit_checkpoint.json` (template [exit_checkpoint.json](assets/templates/exit_checkpoint.json)) and the same answers in `exit_checkpoint.md`. Do not edit the manuscript in this phase. Answer the same three questions as `C{n}`, plus `major_change`.

Major change means a theorem statement, a proof obligation, the contribution boundary, or a new simulation required to meet the journal bar. `needs_lean=true` is a major change. Wording, structure, literature organization, and prose style are suggestions only. When `major_change` is false, the plan and Lean fields stay empty.

```bash
python .cursor/skills/research-orchestra/scripts/status_review_loop.py \
  --workspace "$WS" \
  --mark-exit-audit-done \
  --write
```

- `major_change=false` and origin `accept` → `phase=stopped`, `stop_reason=post_accept_verified`.
- `major_change=false` and origin `minor` → `phase=stopped`, `stop_reason=exit_gate_clear`.
- `major_change=true` → the same `proof_breakthrough` / `contribution_execute` chain as `C{n}`. `--mark-contribution-execute-done` then starts the next cycle. It does not ask for `N` again.

The next cycle reuses `user_max_rounds`, sets `review_start_round` to the next scientific label, resets `reviews_completed` and `revises_completed` to 0, clears the post-accept bonus, and starts at `R0`. `exit_gate_restarts` increments by 1. There is no cap on how many times this repeats. A later clean accept or clean minor opens another exit audit.

If the exit plan's Lean handoff is `blocked`, stay in `contribution_execute`. Do not start the next cycle and do not write the unproved claim. After `proof-verification` closes the obligation, `--mark-contribution-lean-done --lean-status returned`, then mark execute done.

Interpretation of budget:

- `user_max_rounds = N` is the user-chosen scientific-review **count** budget
- `R0`, `R{k}` post-revise prose, `R{k}P`, and `R{k}V` do **not** count against `N`
- After a non-accept review at the effective count cap, do **not** auto-revise unless the user extends the budget
- After `accept` at that cap, grant one bonus scientific slot for the verify (or escalate-abort) review

### 3. Stop rules (evaluate after each **scientific review**, not after prose hops)

| Condition | `stop_reason` |
|---|---|
| Exit audit `major_change=false` after a verify-review `accept` | `post_accept_verified` |
| Exit audit `major_change=false` after a clean minor at the cap | `exit_gate_clear` |
| User aborts | `user_abort` |
| `reviews_completed >= max_rounds` and the recommendation is not a fresh `accept` or a clean minor | `max_rounds_reached` |

Do **not** stop on the verify review's `accept` itself, on a clean minor at the cap, on other zero-blocker recommendations while budget remains, or on the first `accept`. A non-accept review with budget remaining enters `revise`. The first `accept` enters post-accept polish (`R{k}P` → apply → `R{k}V`) then one scientific verify review. Polish labels use the **accept round label**, not `reviews_completed`. The verify review's `accept`, and a clean minor at the cap, enter `exit_audit`. The loop stops only when that audit reports no major change.

A due contribution checkpoint runs before a cap stop on scientific review 5, 10, 15, or 20, and before the next review after revise 5, 10, 15, or 20. It is not itself a stop. `DAI-*` and a blocked Lean handoff do not stop the loop; a blocked proof is not written into the paper as a theorem.

Do **not** stop solely on `major_revision` while budget remains.  
Open `DAI-*` do not by themselves stop the loop.  
Open DAI with `escalate_to_peer_review` **aborts** remaining post-accept polish and starts the next scientific `peer-review`; `polish_role` resets to `none`, so a later `accept` runs polish again. An over-strong verb is one of these escalations. It is not a style minor, and the prose apply must not downgrade it before that review.

### 4. Status anytime

```bash
python .cursor/skills/research-orchestra/scripts/status_review_loop.py \
  --workspace "$WS"
```

Routing self-check (includes quantization-EL global-label regression):

```bash
python .cursor/skills/research-orchestra/scripts/status_review_loop.py --self-test
```

### 5. Extend budget

If stopped on `max_rounds_reached` with blocking opens, ask whether to extend (user N still ≤20). Then:

```bash
python .cursor/skills/research-orchestra/scripts/status_review_loop.py \
  --workspace "$WS" \
  --extend M \
  --sync-from-tracker \
  --write
```

`--extend` refuses `post_accept_verified` / `exit_gate_clear` / `ready_enough` / `blocking_cleared`. It sets `user_max_rounds = max_rounds = M` (does not add a second post-accept bonus), `phase=revise` if the last review still needs a revise hop, else `phase=review`. Do **not** re-run `R0` if `prose_r0_completed`. Do **not** use `init_review_loop.py` for this.

A new cycle after a terminal stop:

```bash
python .cursor/skills/research-orchestra/scripts/init_review_loop.py \
  --workspace "$WS" \
  --force \
  --review-start-round 17 \
  --cycle 9 \
  --max-rounds N
```

## Agent behavior checklist

When this skill is active, the agent must:

1. Ask for `N` if unset
2. Write/update `loop_state.json` every phase change
3. Run `patterned-prose` `R0` before the first `peer-review` (expanded checklist)
4. Call `peer-review`, `patterned-prose`, `manuscript-writing`, and (on `proof_breakthrough`) `proof-orchestra` by their skill rules (no editing during review, prose audit, contribution audit, or exit audit)
5. After a review that opened `patterned_prose` minors: revise first, then one prose audit, then at most one DAI apply
6. After `accept`: run `R{k}P` then `R{k}V` (each with at most one apply) before the verify `peer-review`, with `k` = accept **label**
7. On `contribution_audit`: write the C{n} memo (contribution, target-journal bar, plan) before any edit; execute it; hand `needs_lean` obligations to `proof-orchestra` and do not invent the proof
8. On `exit_audit`: write the E{cycle} memo and set `major_change` before any edit. No major change stops. A finished major plan starts the next cycle; a blocked Lean handoff does not
9. Announce after each review: recommendation, blocking opens, rounds left, `polish_role`, `current_review_round`, whether a prose hop, a contribution checkpoint, or an exit audit follows
10. On stop: summarize residual `REV-*` / open escalate DAI, any blocked Lean obligations from the last contribution or exit plan, and recommended next human action
11. Pass `--workspace` (or rely on discovery). Pass `--sync-from-tracker` with `--mark-review-done`. Use `prose_round_label` for DAI paths and `contribution_label` for `C{n}` and `E{cycle}` memos.
12. After a clean terminal stop (`post_accept_verified`, `exit_gate_clear`, `ready_enough`, `blocking_cleared`), ask once whether to open the `humanizer` fork. Do not start `venue-adaptation`. A Lean breakthrough from a contribution or exit plan still runs on the paper root.

## Nonnegotiable boundaries

- User cap: `user_max_rounds <= 20`. Bonus may set effective `max_rounds = user_max_rounds+1`.
- Never skip the post-manuscript ask when starting a new loop. An exit-gate restart reuses the current `user_max_rounds` and does not ask again.
- Never skip `R0` patterned-prose on a **new** loop.
- Never skip AI-flavor in a patterned-prose hop that also audits coherence.
- Never mark `REV-*` findings `verified` here — only `peer-review` may.
- Never mark `DAI-*` `verified` here — `manuscript-writing` may set `addressed`; a later `patterned-prose` audit may reopen new ids only.
- Never fabricate experiment/theory fixes inside the revise hop; defer upstream if `remedy_type` requires it.
- Do not start the next scientific review without an author response file for the previous round unless the user explicitly waives it (post-accept polish is not a substitute author response).
- Cap: **one** apply per prose hop. Post-accept uses two hops (`P`, `V`).
- Do not write `proof.md` or Lean files in this loop. `phase=proof_breakthrough` hands the checkpoint’s named obligations to `proof-orchestra`, then returns with `--mark-contribution-lean-done`. A blocked proof stays out of the manuscript. If an ordinary `REV-*` remedy is `new_theory` / Lean kernel failure outside that checkpoint, stop the review loop and hand to `proof-orchestra`; do not use the contribution mark for that handoff.
- Do not skip a due contribution checkpoint or a due exit audit, and do not count `C{n}` or `E{cycle}` as a scientific review. Do not invent a target journal when none is on file (`meets_target_venue=unset`).
- Do not cap exit-gate restarts. Do not start the next cycle while an exit-gate Lean handoff is `blocked`. `exit_gate_restarts` is a counter.
- Do not set `reviews_completed` from `R*` folder numbers. `--mark-review-done 16` on a start-14 loop increments the count; it does not store 16 as the count.
- Do not reopen `post_accept_verified` or `exit_gate_clear` with init unless the user asked for a **new cycle** and you passed `--force --review-start-round K`.

## Handoff matrix

| Phase output | Next |
|---|---|
| `max_rounds` unset | ask user |
| `phase=prose_audit` | `patterned-prose` (`prose_round_label`) |
| `phase=prose_apply` | `manuscript-writing` DAI apply + claim-lock |
| `phase=review` | `peer-review` for `R{current_review_round}` (verify if `polish_role=verify_review`) |
| `phase=revise` | `manuscript-writing` revision mode for last completed label |
| `phase=contribution_audit` | write `C{n}` contribution memo; no manuscript edits |
| `phase=exit_audit` | write `E{cycle}` exit memo, including `major_change`; no manuscript edits |
| `phase=proof_breakthrough` | `proof-orchestra` Lean handoff for the named obligations, then `--mark-contribution-lean-done` |
| `phase=contribution_execute` | execute the OPT plan under claim-lock. A finished exit plan starts the next cycle. A periodic plan returns to review or the deferred cap stop |
| `phase=stopped` + `max_rounds_reached` | `--extend M` or user abort |
| `phase=stopped` + residual blockers | user decision / upstream skills |
| `phase=stopped` + `post_accept_verified` / `exit_gate_clear` / `ready_enough` / `blocking_cleared` | ask once whether to open the `humanizer` fork; do **not** auto-run; do **not** start `venue-adaptation`. New generic cycle only with `--force` |

## Example triggers

- “论文初稿好了，开始审稿改稿循环”
- “用 research-orchestra 跑审查修订，最多 N 轮”
- “继续上一轮的 review–revise loop”
- “查看审稿改稿循环状态”
- “把审稿上限从 2 提到 4 并继续”
- After a clean stop: ask once, then skill `humanizer` writes `{paper}/humanizer/`, not `submissions/`.
