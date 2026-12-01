# Obligation hops

One orchestra hop is **one obligation id**, not one module.

## Why

Module loops (e.g. all of `M3-support`) mix independent lemmas with theorems that depend on them. A failed or reopened `THM-B2` should not keep `LEM-THIN` closed, and a statement edit to `THM-B2` must reopen `THM-B3`.

`lake build` remains **package-wide**. Formalize/audit **focus** is the current id.

## Init

```bash
python .cursor/skills/proof-orchestra/scripts/init_proof_loop.py \
  --workspace workspace/reference-grounded \
  --module M3-support \
  --max-repair-rounds 3
```

Optional `--obligation THM-B2` pins the hop. Otherwise `next_obligation.py` picks the first open id in topological order (blocked predecessors are skipped).

`--module` may be omitted when `--obligation` is set; the graph supplies the module.

## Next hop

```bash
python .cursor/skills/proof-orchestra/scripts/next_obligation.py \
  --workspace workspace/reference-grounded \
  --module M3-support
```

Add `--require-predecessors-closed` only when you want to wait for verification signatures on lemma/theorem deps. Default drafting order is topo without waiting for `closed`.

## After audit

`proof-verification` must sign the current id with `close_facts.py` (`closed` or `blocked`) **before** `--mark-audit-done`.

Then `status_proof_loop.py --mark-audit-done --write`:

- current id not signed → `stopped` / `needs_user` (orchestra does not close)
- current id `blocked` → `stopped` / `needs_user`
- current id `closed` and another open id remains in the module → advance `obligation`, reset phase to `draft` or `formalize`
- current id `closed` and no open id left in the module → `stopped` / `module_complete`

## Orchestra must not

- call `close_facts.py`
- edit `theory/statements/`
- treat ledger `CLOSED-LOCAL` as graph `closed`
- skip to the next hop while the current fact is still `open` or `drafted`
