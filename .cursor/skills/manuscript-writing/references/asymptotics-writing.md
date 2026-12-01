# Asymptotics Writing

## Purpose

Expose ready_for_handoff asymptotic claims with correct force: proved vs sketched vs empirical.

## Organization

1. Restate the estimator / track (Quantized SGD vs OLS).
2. State assumptions explicitly (noise model, moments, step sizes, fixed \(d\)).
3. Main asymptotic statements with theorem environments only for A-rated / verified claims.
4. Decompose multiplicative vs additive quantization effects where theory supports it.
5. Compare rates / asymptotic variance to the unquantized baseline when available.
6. Flag B-rated or conditional items with “sketch / structural” language.

## Register

- Use “we prove” only with proof verification support.
- Use “we obtain the following asymptotic expansion (under …)” for locked modules.
- Never silently upgrade parameter CLT if only excess-risk or coordinate CLT is verified.
- Keep oracle vs known-\(\epsilon\) distinction visible.

Follow [anti-cliche.md](anti-cliche.md). Do not open theory subsections with “We now present the asymptotic analysis in detail.”

## Length tips (for ≥30-page drafts)

Expand: assumption discussion, intuition for each noise channel, comparison table of variance inflations (symbolic only unless simulated), and pointers to appendix proofs.
