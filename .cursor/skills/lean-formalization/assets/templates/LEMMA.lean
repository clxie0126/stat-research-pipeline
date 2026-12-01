import Mathlib.Tactic
import {{PACKAGE}}.Quantizer

/-!
Hybrid skeleton for one obligation. Replace the statement with the
Markdown skeleton (claim-lock: do not strengthen).
-/

namespace {{PACKAGE}}
namespace {{MODULE_NS}}

/-- obligation: {{OBLIGATION_ID}}
informal: theory/proofs/{{MODULE_ID}}/proof.md
-/
theorem {{DECL_NAME}} : True := by
  -- sorry-meta: obligation_id={{OBLIGATION_ID}}; reason=skeleton placeholder; informal_step=TODO
  sorry

end {{MODULE_NS}}
end {{PACKAGE}}
