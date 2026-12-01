# Obligation Fact Graph

Content-addressed ledger for `LEM-*` / `THM-*` / `PROP-*` ids. Inspired by shared-fact-graph discipline (plan elsewhere; verify here), not a replacement for `lake build` or Passes 0–4.

## Authority split

| Artifact | Who writes | What it means |
|---|---|---|
| `theory/statements/*.md` | `theory-specification` (user-approved edits) | Claim text. Hash source. |
| `theory/proof_obligations.json` | `theory-specification` | Id registry + `depends_on` edges |
| `theory/proofs/<module>/obligation_ledger.json` | `proof-drafting` | Informal step closures (`CLOSED-LOCAL` / `CLOSED-CITED` / `BLOCKED`) |
| `theory/fact_graph.json` | `sync_fact_graph.py` + `close_facts.py` | Statement hashes, draft marks, **graph** closure |
| Lean `sorry-meta` | `lean-formalization` | Kernel-checked cores vs registered gaps |

`CLOSED-LOCAL` on a ledger step is **not** `closure=closed` on the fact graph.

## Who may close

Only **`proof-verification`** may set `closure` to `closed` or `blocked`, and only through:

```bash
python .cursor/skills/proof-verification/scripts/close_facts.py \
  --workspace workspace/reference-grounded \
  --obligation THM-A2 \
  --verdict closed \
  --notes "Pass4 PASS; Pass5 registered"
```

`proof-drafting`, `lean-formalization`, `proof-orchestra`, and `theory-specification` must not call this script and must not hand-edit `closed_by`.

Allowed `closed_by` value: `proof-verification`.

## Draft marks

After finishing an informal proof for one id:

```bash
python .cursor/skills/proof-drafting/scripts/sync_fact_graph.py \
  --workspace workspace/reference-grounded \
  --mark-drafted THM-A2 \
  --draft-status PROVABLE_AS_STATED
```

`--mark-drafted` may move `open` / `reopened` → `drafted`. It cannot close. It errors if the fact is already `closed` (run sync first if the statement changed and the fact was cascade-reopened).

## Sync and cascade reopen

```bash
python .cursor/skills/proof-drafting/scripts/sync_fact_graph.py \
  --workspace workspace/reference-grounded \
  --check-closer
```

Rebuilds nodes from the obligation registry and hashes from `theory/statements/` (fallback: JSON title + deps).

If a fact's `statement_hash` or `predecessor_hashes` differs from the previous graph:

1. that fact leaves `closed` / `drafted` → `reopened`
2. every descendant along `depends_on` edges is reopened the same way

Assumption ids (`A-*`, `S-*`) are hashed when present in `assumptions.md`. Missing assumption text does not by itself cascade.

## Schema (per fact)

| Field | Meaning |
|---|---|
| `id` | Obligation id |
| `kind` | `lemma` / `theorem` / `proposition` |
| `module` | Module owning the id |
| `depends_on` | Registry edges (may include assumption ids) |
| `statement_hash` | `sha256:` of normalized statement body |
| `hashed_from` | `statements` or `registry_title` |
| `draft_status` | Informal triage hint |
| `closure` | `open` \| `drafted` \| `closed` \| `reopened` \| `blocked` |
| `closed_by` | `proof-verification` or null |
| `predecessor_hashes` | Hashes of dependency statements |

## Coverage

`check_proof_coverage.py --check-fact-graph` fails if any `closure=closed` fact has `closed_by` other than `proof-verification`. Ledger step closures are unchanged.
