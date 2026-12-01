# Theory Specification Artifact Contract

## Required outputs

| Path | Required contents |
|---|---|
| `theory/README.md` | Scope lock, artifact index, entry module for proving |
| `theory/notation_freeze.md` | Symbols used by statements; collisions called out |
| `theory/assumptions.md` | Inherited assumptions + labeled technical supplements |
| `theory/statements/lemmas.md` | Lemma ids, statements, deps |
| `theory/statements/theorems.md` | Theorem ids, statements, deps |
| `theory/module_schedule.md` | Ordered modules with flags and target obligations |
| `theory/dependency_graph.md` | Edges among claims / lemmas / theorems |
| `theory/proof_obligations.json` | Authoritative obligation registry |
| `theory/fact_graph.json` | Seeded statement hashes; all `open` after this skill |
| `theory/status.json` | Gate flags and next action |

## `proof_obligations.json` minimum fields

Top-level:

- `schema_version`
- `package` = `"theory-specification"`
- `stage`
- `locks` (object)
- `sources` (paths)
- `modules` (array)
- `lemmas` (array)
- `theorems` (array)

Each module:

- `id`, `status`, `priority`, `flags`, `obligations`, `proof_dir`

Each lemma/theorem:

- `id`, `title` or `statement_ref`, `depends_on`, `claim_ids` and/or `delta_ids`, `status`

Allowed obligation/module statuses for this skill:

- `planned`
- `specified`
- `ready_to_prove`

Do **not** set `draft_proved` / `verified` here; those belong to proving and `proof-verification`.

Do **not** set fact-graph `closure=closed`. `sync_fact_graph.py` may seed nodes; only `proof-verification` / `close_facts.py` may close them.

## Assumption labeling

- `inherited:` from reference paper (cite location)
- `technical:` added for Stage-1 tractability (justify)
- `optional:` used only in some modules (e.g. S-Hom)

## Completion checklist

- [ ] Every accepted delta theory obligation has a lemma/theorem id
- [ ] Module order is acyclic given dependency graph
- [ ] Notation freeze covers all symbols in statements
- [ ] Locks match `delta_spec` / user confirmations
- [ ] `theory_specification_complete` set true only after the above
- [ ] No `theory/proofs/` written here
- [ ] If `plans/proof_seed_index.json` exists, it is listed in `proof_obligations.sources` and left `seed_later`

Optional `sources` keys when the workspace came from `proposal-bootstrap`: `research_proposal`, `proposal_manifest`, `proof_seed_index`.
