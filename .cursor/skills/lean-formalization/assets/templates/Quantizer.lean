module

import Mathlib.Algebra.Order.Archimedean.Real.Basic
import Mathlib.Algebra.Order.Floor.Ring

/-!
Infinite-level mid-rise quantizers (ND / subtractive dither SD).
Finite-level / overload is recorded on the lemma that needs it, not here.
-/

namespace {{PACKAGE}}

/-- Mid-rise no-dither quantizer (infinite codebook). -/
noncomputable def ndQuantizerInf (Δ z : ℝ) : ℝ :=
  Δ * ⌊z / Δ + 1 / 2⌋

/-- Subtractive-dither quantizer (infinite codebook), dither sample `u`. -/
noncomputable def sdQuantizerInf (Δ z u : ℝ) : ℝ :=
  Δ * ⌊(z + u) / Δ + 1 / 2⌋ - u

/-- ND residual. -/
noncomputable def ndError (Δ z : ℝ) : ℝ :=
  ndQuantizerInf Δ z - z

/-- SD residual at dither `u`. -/
noncomputable def sdError (Δ z u : ℝ) : ℝ :=
  sdQuantizerInf Δ z u - z

end {{PACKAGE}}
