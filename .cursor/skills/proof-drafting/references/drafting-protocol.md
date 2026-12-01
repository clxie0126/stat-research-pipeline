# Proof Drafting Protocol

## Step 1 — Gather context

Read for the target module:

- `theory/proof_obligations.json` (module `obligations`, `proof_dir`, locks)
- `theory/statements/lemmas.md` / `theorems.md` for exact claim skeletons
- `theory/assumptions.md`, `theory/notation_freeze.md`
- `theory/module_schedule.md` and `dependency_graph.md`
- any existing `theory/proofs/<module>/*`
- `plans/proof_seed_index.json` when present (rewrite appendix drafts; do not paste as closed)

If a seed exists for the obligation, start from that appendix after Step 2 (normalized claim from `statements/` still wins).

## Step 2 — Normalize the claim

For each obligation id, restate:

- exact claim being proved
- assumptions (separate from conclusions)
- symbols (must appear in notation freeze or be defined locally)

Do not silently strengthen quantifiers, rates, or probability mode.

## Step 3 — Feasibility triage

Assign exactly one status per obligation:

| Status | When |
|---|---|
| `PROVABLE_AS_STATED` | Conclusion follows from listed assumptions with fillable steps |
| `PROVABLE_AFTER_WEAKENING` | Needs narrower claim or extra assumption |
| `NOT_CURRENTLY_JUSTIFIED` | Missing lemma, invalid implication, or counterexample direction |

If not `PROVABLE_AS_STATED`, **do not** invent a fake complete proof of the original claim.

## Step 4 — Dependency map

Choose a strategy (direct / contradiction / induction / reduction / coupling / inequality chain / …).

List:

1. main claim
2. intermediate lemmas (existing ids preferred)
3. named external results to cite
4. which assumptions each nontrivial step needs
5. null / boundary cases

Respect module order: do not assume later modules.

## Step 5 — Write the proof document

Prefer updating `proof.md` or the existing split-file layout in `proof_dir`.

Required content (see [PROOF_MODULE.md](../assets/templates/PROOF_MODULE.md)):

- claim + status
- assumptions / notation
- strategy + dependency map
- numbered major steps with justifications
- corrections / open risks

## Step 6 — Obligation ledger

For each nontrivial implication, add a ledger step with:

- `id`, `obligation_id`, `summary`
- `closure` ∈ {`CLOSED-LOCAL`, `CLOSED-CITED`, `BLOCKED`}
- for `CLOSED-CITED`: `citation` + `applicability` (clause, assumption map, conclusion fit)
- optional `suggested_use_tag` ∈ {`A`,`B`,`C`} (hint only)

A module may not claim overall `PROVABLE_AS_STATED` if any step is `BLOCKED`.

## Step 7 — Self-check before handoff

- [ ] Statement proved matches the obligation statement
- [ ] Every used assumption is listed
- [ ] No banned fabrication phrases (see anti-fabrication)
- [ ] Inequality directions and null special cases checked
- [ ] `status.json` matches triage
- [ ] `check_proof_coverage.py` passes for touched modules (`--require-ledger` when new)
- [ ] `sync_fact_graph.py --mark-drafted <ID>` ran; graph `closure` is `drafted` or `reopened`, never `closed`
- [ ] `statements/` unchanged unless the user approved a weakening

```bash
python .cursor/skills/proof-drafting/scripts/sync_fact_graph.py \
  --workspace workspace/reference-grounded \
  --mark-drafted LEM-THIN \
  --draft-status PROVABLE_AS_STATED \
  --check-closer
```

A statement-hash change reopens this id and all descendants. Re-draft those hops; do not treat the old ledger as graph-closed.
