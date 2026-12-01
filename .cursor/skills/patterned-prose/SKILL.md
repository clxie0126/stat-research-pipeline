---
name: patterned-prose
description: >
  Audit statistics/data-science manuscript prose for LLM-patterned writing
  (clichés, uniform cadence, pipeline jargon, template section openers) and
  for global coherence plus academic language, in one combined scan. Emit
  DAI-* findings with paragraph-level edit specifications. Use after an
  initial compilable draft before R1, after a revision when peer-review opened
  patterned_prose minors, after an accept when research-orchestra runs the
  post-accept polish (R{k}P then R{k}V), or when the user asks to de-AI,
  check patterned prose, check coherence, or run a venue-voice audit.
  Diagnoses only; does not edit main.tex. Rewrites and claim-lock diffs are
  manuscript-writing. A later full prose and organization rewrite is
  humanizer; this skill stays the audit and the catalog for that pass.
---

# Patterned Prose (Venue-Voice + Coherence Audit)

## Core standard

- **Audit only.** Do not edit the live `main.tex` (generic `manuscript/main.tex` or a venue-fork root `main.tex`), proofs, or experiments.
- Scan **Abstract + main body**. Skip Appendix, bibliography, author responses, and proof files.
- **One hop, three layers:** AI-flavor / venue voice, global coherence, academic language. Never split AI-flavor into a separate later audit.
- Target register: calm statistics / data-science journal prose (AoS / JASA / JMLR): short sentences, few transition stacks, no hype; intro questions answered later; discussion bounded by results.
- Every actionable item gets a stable id `DAI-R{k}-##` (`R0` = pre-review; `R{k}P` / `R{k}V` = post-accept polish).
- `edit_specification` must be **paragraph-level and executable**, not “avoid furthermore.”
- Findings stay `severity: minor` and `blocks_submission: false`. Scientific breaks use `escalate_to_peer_review: true`; orchestra routes to `peer-review`.
- Do not estimate AI-use probabilities or label the paper “AI-generated.”
- Do not change scientific claims here; that lock is enforced later by `manuscript-writing` claim-lock.

## When to run

| Trigger | Round label |
|---|---|
| First compilable draft, before R1 (`research-orchestra` phase `prose_audit`, `polish_role=none`) | `R0` |
| After a revision hop, only if that review opened `patterned_prose` minors | `R{k}` matching the review just revised |
| Orchestra post-accept polish, first combined audit | `R{k}P` (`k = reviews_completed`) |
| Orchestra post-accept polish, verify combined audit | `R{k}V` |
| User asks for a de-AI / patterned-prose / venue-voice / coherence / language audit | use `R0` if no reviews yet, else current `R{k}` or `R{k}P`/`R{k}V` from `loop_state.json` |

If `reports/peer-review/loop_state.json` exists, read `polish_role` and `reviews_completed` to choose `R{k}P` vs `R{k}V`.

Do **not** scan Appendix or author-response letters. Do **not** run as an extra pass after the review loop has `phase=stopped` unless the user asks. This audit does not replace `humanizer`. After the review loop is terminal, a prose and organization rewrite belongs to `humanizer`, which reuses these catalogs and still does not edit `main.tex` from this skill.

## Load references only when needed

| Need | Read |
|---|---|
| Target register, banned stems, jargon map | [venue-voice.md](references/venue-voice.md); if `{workspace}/venue_profile.json` exists (venue fork), overlay its `voice` notes (exemplar style card after venue-adaptation confirm) |
| Em-dash, AI-vocab, and house bans (read on every audit) | [style-discipline-big4.md](references/style-discipline-big4.md) |
| Coherence chain, terminology, academic language, escalate rule | [coherence-language.md](references/coherence-language.md) |
| Scan order, finding types, edit-spec shape | [audit-protocol.md](references/audit-protocol.md) |
| Findings JSON contract | [findings.json](assets/templates/findings.json) |
| Empty-audit example | [findings_empty.json](assets/templates/findings_empty.json) |
| Markdown report skeleton | [AUDIT_REPORT.md](assets/templates/AUDIT_REPORT.md) |
| Tracker shape | [tracker.json](assets/templates/tracker.json) |

## Workspace artifacts

Default root: `workspace/reference-grounded/`

```text
reports/patterned-prose/
├── tracker.json
├── R0/
│   ├── audit.md
│   └── findings.json
├── R{k}/
├── R{k}P/                       # post-accept polish (first)
└── R{k}V/                       # post-accept polish (verify)
```

`manuscript-writing` later adds `main_before.tex` and `claim_lock.json` under the same round folder when applying findings. This skill does not write those.

## Workflow

### 1. Confirm scope and round

- Manuscript: default `manuscript/main.tex`; if `{workspace}/venue_profile.json` exists, use `{workspace}/main.tex`
- Cut the scan at `\appendix`, `\begin{appendix}`, or the first appendix `\section`
- Set `round` / `round_label` (`R0`, `R{k}`, `R{k}P`, `R{k}V`)
- For `R{k}P` / `R{k}V`, integer `round` is `k`; ids use the `P` / `V` suffix

### 2. Combined audit of Abstract + main body

Follow [audit-protocol.md](references/audit-protocol.md) against [venue-voice.md](references/venue-voice.md) **and** [coherence-language.md](references/coherence-language.md) in one read.

Finding types (exactly one `category` per finding):

| Layer | `category` |
|---|---|
| AI-flavor | `cliche`, `cadence`, `pipeline_jargon`, `template_structure` |
| Coherence | `argument_chain`, `terminology`, `structure_alignment`, `transition` |
| Language | `register`, `precision`, `diction`, `grammar`, `citation` |

Cluster nearby sentences into **one** finding when they share a cause. Prefer fewer, sharper findings over a token laundry list.

If the scanned text already holds on all three layers, emit **zero** findings and say so in `summary`. Empty `findings` is valid.

### 3. Write the ledger first

`reports/patterned-prose/{round_label}/findings.json`

Each finding:

- `id` (`DAI-R0-01`, `DAI-R2P-03`, `DAI-R2V-01`, …)
- `category` as above
- `location` (section + paragraph / environment)
- `evidence` (short quote)
- `concern`
- `edit_specification` (what to rewrite, what must be kept: citations, math, quantifiers, numbers)
- `severity`: `minor`
- `blocks_submission`: `false`
- `escalate_to_peer_review`: `true` only for scientific breaks (see coherence-language)
- `status`: `open`

Validate:

```bash
python .cursor/skills/patterned-prose/scripts/validate_findings.py \
  workspace/reference-grounded/reports/patterned-prose/R0/findings.json
```

### 4. Write the human report

`audit.md` from [AUDIT_REPORT.md](assets/templates/AUDIT_REPORT.md). Priority findings must cite `DAI-*` ids. State escalate count explicitly.

### 5. Update tracker and hand off

Create/update `reports/patterned-prose/tracker.json`. Count `status in {open, in_progress}`. Count escalate flags separately.

Tell the user:

1. round label, open `DAI-*` count, escalate count
2. paths to `audit.md` + `findings.json`
3. next: if open count > 0 → `manuscript-writing` **DAI apply** mode + claim-lock; orchestra then routes (verify audit, peer-review, or escalate abort). If open count = 0 and no escalate → orchestra next phase (`review`, `R{k}V`, or post-accept verify peer-review)

## Nonnegotiable boundaries

- Do not edit `main.tex`.
- Do not supply insert-ready replacement paragraphs (that is `manuscript-writing`).
- Do not open findings on Appendix, proofs, or author responses.
- Do not promote style issues to critical/major or `blocks_submission: true`.
- Do not invent scientific gaps as if this were `peer-review`; if a sentence is both AI-patterned and claim-wrong, describe the prose defect and set `escalate_to_peer_review` when the break is scientific.
- Edit specs must not prescribe a weaker or stronger verb, invent a number, range, or dataset, or drop a citation key. An over-strong verb escalates; the sentence’s force stays for `peer-review`.
- Do not run GPTZero or other detectors.
- At most **one** audit hop per orchestra inner apply cycle (orchestra enforces this). Post-accept polish is two named audits (`P` then `V`), each with at most one apply.
- Never skip the AI-flavor layer in order to “only do coherence,” or the reverse.

## Handoff

| Output | Next |
|---|---|
| open `DAI-*`, no escalate | `manuscript-writing` DAI apply + claim-lock; orchestra may then run `R{k}V` or `peer-review` |
| any `escalate_to_peer_review: true` | still DAI apply if rewrites are claim-preserving; orchestra **aborts** remaining post-accept polish and starts `peer-review` |
| zero open findings | orchestra next: `peer-review` (R1 after `R0`; `R{k}V` after `R{k}P`; verify peer-review after `R{k}V`) |
| orchestra active | update `loop_state.json` via `research-orchestra` status script |

## Example triggers

- “对初稿做 patterned-prose / 去 AI 味审计”
- “查一下前后逻辑一致性和学术用语”
- research-orchestra phase `prose_audit` (including post-accept `R{k}P` / `R{k}V`)
- “R2 开了 patterned_prose minor，改稿后再审一遍文风”
