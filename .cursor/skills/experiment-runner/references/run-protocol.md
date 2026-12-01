# Experiment Runner Protocol

## Preconditions

Check, in order:

1. `verification/status.json` → `allow_experiment_design` is true **or** user requested smoke-only diagnostics
2. Design locks match theory locks (`fixed d`, `B=1`, OLS track, known \(\epsilon\`) unless explicitly revised
3. Open proof ISS that change DGP (e.g. S-Hom) are either satisfied by the simulator or disclosed

## Block policy

| Block family | Purpose | Interpret when |
|---|---|---|
| A | Risk sanity / regression vs reference motif | Always first |
| B0 | Null CLT / Type I | After A OK |
| B1 | Local power / power loss | After B0 not catastrophic |
| Contrasts | Pre-registered H-S* comparisons | With B0/B1 |

## Commands (repo-local)

From repo root `generate_paper/`:

```bash
python workspace/reference-grounded/experiments/src/run_block.py --list
python workspace/reference-grounded/experiments/src/run_block.py --block A_risk_sanity --smoke
python workspace/reference-grounded/experiments/src/run_fullish.py
```

Outputs:

- `experiments/results/tables/<block>.csv`
- `experiments/results/raw/<block>_meta.json`
- optional figures via `experiments/src/plot_figures.py`

## Summary rules

Every summary bullet should cite:

- block name
- key setting (`d`, `n`, `reps`, quantization target/model, \(\epsilon\`)
- CSV or meta path
- whether result supports / weakens a named claim or H-S hypothesis

## Failure handling

- Type I ≈ 1 under a regime theory marked invalid without correction → supports theory (document as confirmation)
- Type I ≫ α under a regime theory claims corrected level → open ISS, consider Bias_hat / V_corr / DGP bug before manuscript use
- Power flat in local alternative parameter → check DGP coding of \(\nu/\sqrt{n}\) before claiming theory failure

## Readiness flags

Set only what this skill evidenced:

- `experiment_design_complete`
- `experiment_implementation_complete`
- `experiment_smoke_passed`
- `experiment_fullish_run_complete`
- `experiment_fullish_runtime_sec` (if known)
