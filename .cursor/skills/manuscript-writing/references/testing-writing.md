# Testing Writing

## Purpose

Develop hypothesis tests for linear functionals / single coordinates under quantization, tied to allowed claims only.

## Recommended subsections

1. Hypotheses \(H_0: a^\top\theta = c\) (or coordinate tests).
2. Test statistics (Wald / studentized) for each track with feasible variance estimators when available.
3. Asymptotic size under \(H_0\); local power / power-loss bounds if claimed and verified.
4. Comparison to unquantized OLS/SGD benchmarks (theory and/or sims).
5. Practical caveats: known \(\epsilon\), \(B=1\), fixed \(d\).

## Force control

- Size/power statements must match proof status.
- Simulation-only power findings stay in Experiments, cross-referenced here as empirical.
- Do not claim multiple-testing or high-\(d\) FDR control unless allowed.

Follow [anti-cliche.md](anti-cliche.md).

## Length tips

Add worked examples of \(a\), discussion of studentization, and a short “what fails if \(\epsilon\) is estimated” paragraph marked as open/deferred.
