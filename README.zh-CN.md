# STAT-Research-Pipeline

[English](README.md)

这套技能把一篇统计学或数据科学论文，从一份已经写好的研究提案送到可编译手稿，再送进审稿—修订环。

本项目最初在 Cursor 中搭建并进行验证。可以把 skills 和编排框架迁移到其他 agent 工具上使用，如 Codex、CC、Harness 等。

随包提交的合同在 [`.cursor/skills/`](.cursor/skills/)。它们是 [`VERSION`](VERSION) 所记的 2026-11-29 快照：十五份合同，其中 `.cursor/skills/humanizer/abstract-writing/SKILL.md` 是 `humanizer-abstract` 模块。字节码缓存不在本快照里。

把**本目录**作为 Cursor 项目打开。Cursor 从 `.cursor/skills/` 加载这些合同。技术报告陈述这些合同。本页说明如何开一次运行。脚本与说明文字不一致时，以脚本和该技能点名的 JSON 文件为准。

## 编排

![技能框架的编排](docs/orchestration.svg)

左列是稿前阶段。它一次一个义务地调用右侧的证明跳，然后回到实验决定。后来设置 `needs_lean` 的计划使用同一次跳，再从 `R0` 开始下一轮审改。干净停止后，流水线只问一次是否打开 humanizer。

## 样例论文

[`examples/`](examples/) 中放了三篇由本流水线产出的样例论文（工作草稿，非投稿稿）：

1. [`demo1.pdf`](examples/demo1.pdf) — *Detection Boundaries and False Spectral Spikes under Dithered Quantization*（抖动量化尖峰模型的检测边界与邻接/奇异性）。
2. [`demo2.pdf`](examples/demo2.pdf) — *Anti-concentration for Selected Coordinates and an Explicit Same-Sample Remainder under a Smooth Studentized-Mean Envelope*（选定坐标极大值的反集中，以及同一样本 Kolmogorov 余项）。
3. [`demo3.pdf`](examples/demo3.pdf) — *In-context ridge with an observed task prior: mean covariance, dense-regime concentration, and a plug-in alignment limit*（观测任务先验下的 in-context ridge、稠密体制集中与 plug-in 对齐极限）。

这三篇中，**Grok 4.7 xHigh Fast** 完成了超过 95% 的工作；每篇论文大约进行了 30–60 轮审稿—改稿循环。研究人员仍需在关键的分叉节点介入。

## 开始

1. 把 `research_proposal_<slug>.md` 放在本目录。标题骨架见 [examples/research_proposal_skeleton.md](examples/research_proposal_skeleton.md)。开跑前填好基论文的 arXiv 号或 DOI。流水线不猜测这个标识。
2. 让 Cursor 从这份提案跑到可以写手稿。`proposal-bootstrap` 能识别的说法包括：从 proposal 开项目、自动填充、做到可以写初稿。
3. `proposal-bootstrap` 在 `auto_continue_recommended` 下继续，直到 `phase=manuscript_ready`。它写入 `workspace/<slug>/`。手稿留到下一步。
4. 运行说明可以写手稿，且 `verification/status.json` 中 `allow_manuscript_handoff` 为真之后，再要求写初稿。执笔的是 `manuscript-writing`，文件是 `workspace/<slug>/manuscript/main.tex`。
5. 要求审稿—修订环，并给出 1 到 20 的整数轮数。未给轮数时，`research-orchestra` 会先问。回答 `default` 则轮数为 3。
6. 干净停机之后，回答关于 humanizer 分叉的那一个问题。

细则：[docs/usage.md](docs/usage.md)。技能索引：[docs/catalog.md](docs/catalog.md)。路径：[docs/artifacts.md](docs/artifacts.md)。

## 四轮

**稿前。** `proposal-bootstrap` 依次做输入、消化、delta、计划、理论规格、文献图、证明、全包 sorry 扫描；实验计划存在且实验门打开时，再跑实验。`proceed` 和 `budget` 采用文档中的默认值，并记入 `reports/pipeline_state.json`。修补预算默认 5，硬上限 10。停在 `ready_for_manuscript` / `phase=manuscript_ready`。这一轮不写 `manuscript/main.tex`，也不启动 `research-orchestra`。

**初稿。** 只在上一轮停下、且 `allow_manuscript_handoff` 为真时要求。作者是 `manuscript-writing`。

**审稿。** 给出轮数 \(N\)（1–20）。`R0` 是文风审计，不计入 \(N\)。第一次 `accept` 之后还有接受后的文风处理，以及一次科学复核。每完成五轮修订，下一轮科学审稿前写一份贡献检查点。

**Humanizer。** `reports/peer-review/loop_state.json` 的 `phase=stopped`，且 `stop_reason` 为 `post_accept_verified`、`exit_gate_clear`、`ready_enough` 或 `blocking_cleared` 时，编排器问一次：审稿环已经结束。要开 humanizer 分叉吗？同意后，通用手稿被复制到 `workspace/<slug>/humanizer/`，只改这份副本；通用 `manuscript/` 保持只读。尚未回答时，两棵树都保持原样。初稿刚写完、审稿环仍开着、或停因为 `max_rounds_reached`、`user_abort` 时，不问这个问题。

稿前这一轮按默认值自己往下走，不必逐跳说「继续」，也不在这一轮要求写论文。

## 会停下来等人的情况

稿前路径只在四类情形停下并询问：`claim_change`、`external_id`、`kill_candidate`、`infra`。

基论文没有 arXiv 号或 DOI 属于 `external_id`，标识留待人填写。缺少 `lake` 属于 `infra`。Lean 照常执行，不跳过。sorry 扫描若删掉了非外部引用的 sorry，停在 `sorry_purged`，实验不开始。

提案没有 `## Experiments` 一节时跳过 `experiment-runner`。随后的手稿不声称模拟结果。

## 检查

在本目录下执行。`--workspace` 是论文根目录。

```bash
python .cursor/skills/proposal-bootstrap/scripts/bootstrap_workspace.py \
  --proposal research_proposal_<slug>.md \
  --out workspace/<slug> --download
python .cursor/skills/proposal-bootstrap/scripts/check_pipeline.py \
  --workspace workspace/<slug> --write
```

每一跳稿前步骤之后运行 `check_pipeline.py --write`。脚本未覆盖的行仍以 [`.cursor/skills/proposal-bootstrap/references/pass-criteria.md`](.cursor/skills/proposal-bootstrap/references/pass-criteria.md) 为准。

## 本地文件

API 密钥放在环境变量或 `.cursor/secrets/*.env`。这些路径已被 gitignore。文献检索和审稿检索在搜索跳运行时读取 `SEMANTIC_SCHOLAR_API_KEY` 和 `OPENALEX_API_KEY`。`workspace/` 下的论文目录已被 gitignore。

## 一篇论文写成之后，磁盘上有什么

活论文根是 `workspace/<slug>/`。slug 来自提案文件名。进行中的 slug 会续跑。已经放着另一篇完成论文的 slug 不会被覆盖。

| 目录 | 谁写 | 放什么 |
|---|---|---|
| `inputs/` | `proposal-bootstrap` | 提案副本、蒸馏想法、清单、基论文 PDF |
| `digest/`、`delta/`、`plans/` | `reference-grounded-research` | 消化、delta、理论计划与实验计划 |
| `exploration/` | `literature-evidence` | 景观图和检索日志 |
| `theory/statements/` | `theory-specification` | 引理和定理陈述 |
| `theory/proofs/` | `proof-drafting` | 非正式证明和账本 |
| `theory/lean/` | `lean-formalization` | Lean 源、构建报告、sorry 清单 |
| `verification/` | `proof-verification` | 审计和两套门 |
| `experiments/` | `experiment-runner` | 设计、运行脚本、结果表 |
| `manuscript/` | `manuscript-writing` | 通用 `main.tex` |
| `humanizer/` | `manuscript-writing` | 分叉副本，只在分叉打开后写入 |
| `reports/` | 当前编排器 | 三份 loop state、交接页、审稿和文风账本 |

同一个对象从铸造它的文件到引用它的文件使用同一个标识：`CLM-*` 是主张，`LEM-*` / `THM-*` 是证明义务，`USE-A/B/C` 是步骤评级，`ISS-*` 是问题，`REV-*` 是审稿发现，`DAI-*` 是文风发现，`OPT-*` 是计划中的改动。

## 联系

欢迎联系：Chuanlong Xie (clxie@bnu.edu.cn)
