# Experiments Writing

## Purpose

Report simulations that support (not invent) Stage-1 claims.

## Rules

- Every number in a table/figure caption must come from `experiments/results/` or generated scripts.
- Describe design: \(n,d\), noise model, bit budget / \(\epsilon\), seeds, metrics (Type I, power, MSE).
- Separate **design** from **findings**; findings use observe/report language.
- Do not claim “confirming the CLT” unless the design truly assesses distributional approximation (QQ, coverage)—prefer “consistent with” when appropriate.

## Structure

1. Setup and implementation notes
2. Size / Type I error
3. Power / local alternatives
4. Variance inflation vs unquantized baseline
5. Ablations (multiplicative vs additive; data vs grad vs param) if present
6. Limitations of the Monte Carlo design

## Length tips

Expand interpretation paragraphs and failure modes; avoid repeating table numbers in prose more than once.

Follow [anti-cliche.md](anti-cliche.md). Do not write “the simulations comprehensively demonstrate” or leak `fullish` / `smoke` into the main text.
