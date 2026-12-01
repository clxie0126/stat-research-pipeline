# Related Work

## Purpose

Locate the paper among quantization, SGD asymptotics, M-estimation, and high-dimensional inference literatures—without claiming Stage-1 results for deferred regimes.

## Structure

1. **Quantization for learning / communication** — data, gradient, and parameter quantization; multiplicative vs additive models; cite Zhang–Su–Zou and related distributed learning works.
2. **SGD and stochastic approximation asymptotics** — Polyak–Ruppert averaging, CLTs for SGD, online estimation.
3. **Inference after optimization / M-estimation** — Wald/score tests, sandwich variance, asymptotic efficiency.
4. **Quantization and compressed sensing / hashing** (brief) — distinguish compression-for-storage from training-time quantization noise.
5. **Hypothesis testing under communication constraints** — if cited carefully; note differences from our OLS/SGD tracks.
6. **Positioning sentence** — what we add: testing under quantization noise with explicit multiplicative/additive decompositions, Stage-1 fixed-\(d\) locks.

## Citation density

Aim for dense but honest citation: each paragraph should cite multiple real works from `refs.bib`. Prefer synthesis over laundry lists.

## Scope honesty

When mentioning high-\(d\), \(B>1\), or federated settings, mark them as related literature or future work—not Stage-1 theorems.

## Register

Follow [anti-cliche.md](anti-cliche.md). Synthesize method families; do not write a uniform “Author (year) studied X” template for every citation. Do not leak pipeline tags into related-work prose.
