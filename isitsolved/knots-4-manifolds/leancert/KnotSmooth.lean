/-
  KnotSmooth — a kernel-checked necessary condition for a SMOOTH γ₄ = 1 certificate.

  A smooth certificate (from search/band_slice.py, re-verified by search/apply_bandslice.py) says:
  K bounds a SMOOTH Möbius band in B⁴ because there is a non-orientable band from K to a partner
  knot J that is SMOOTHLY SLICE, exhibited by J being RIBBON.  Hence γ₄(K) = 1 *smoothly* — a genuine
  resolution of Lee's question for K, strictly stronger than the topological (γ₄ᵗᵒᵖ) certificates.

  WHAT THIS FILE KERNEL-CHECKS.  From J's *signed* planar diagram we compute the knot determinant
  det(J) = |Δ_J(−1)| = |D(−1)| using the SAME exact-integer Alexander-matrix + Bareiss machinery that
  `KnotAlex` already carries (evaluated at the single point t = −1, where D(−1) ∈ ℤ), and we verify it
  is an ODD PERFECT SQUARE > 1.  This is precisely the decidable Fox–Milnor necessary condition that
  the in-container re-verifier (`apply_bandslice.is_odd_square`) enforces on every hit: a slice (in
  particular ribbon) knot has det a perfect square, and here it is odd and > 1 (det = 1 is the separate
  *topological* Δ_J = 1 route handled by `KnotAlex`).  The check is a self-contained integer computation
  on the stored diagram — no rationals, no Mathlib, no trust in the search.

  TRUST BOUNDARY (read this).  Unlike the topological case — where `KnotAlex` kernel-checks the FULL
  algebraic content (Δ_J = 1) and cites only Freedman — a ribbon disc is a smooth/combinatorial object
  with no simple sufficient decidable invariant (unknot/unlink recognition is not kernel-cheap).  So:
    • CHECKED here (per J, by `native_decide`): det(J) is an odd perfect square > 1.
    • CITED as input, NOT formalised: `IsRibbon J` — that J bounds a ribbon disc.  This is established
      OUTSIDE Lean by the project's independent ribbon search (search/ribbon2.py, fresh seeds, re-run in
      apply_bandslice), the same status the signed diagram itself has: trusted input.
    • CITED as axioms (standard topology): a ribbon knot is smoothly slice; a smoothly-slice partner
      across a non-orientable band gives K a smooth Möbius band, so γ₄(K) ≤ 1 smoothly.
  The kernel-checked determinant condition is folded INTO the cited `slice_of_ribbon` step, so the end
  theorem genuinely depends on the machine check: a partner whose stored diagram fails the determinant
  test yields no conclusion, even if flagged ribbon.  The determinant square condition is NECESSARY, not
  sufficient, for ribbon; the sufficiency (the ribbon disc) is the cited `IsRibbon` input.
-/

import KnotAlex
open KnotAlex

namespace KnotSmooth

/-- Knot determinant from the signed PD: det(J) = |Δ_J(−1)| = |D(−1)|, reusing `KnotAlex.detAt`
    (exact integer Bareiss evaluation of the Alexander minor at the single point t = −1). -/
def knotDet (J : Diagram) : Nat := (detAt J (-1)).natAbs

/-- `n` is an odd perfect square strictly greater than 1 — the exact decidable condition that
    `search/apply_bandslice.is_odd_square` enforces (`d > 1 ∧ d odd ∧ isqrt d ^ 2 = d`). -/
def isOddSquareGt1 (n : Nat) : Bool :=
  decide (1 < n ∧ n % 2 = 1 ∧ Nat.sqrt n * Nat.sqrt n = n)

/-- The kernel-checked necessary condition for the smooth certificate's partner J:
    det(J) is an odd perfect square > 1 (Fox–Milnor evaluated at t = −1). -/
def detIsOddSquare (J : Diagram) : Bool := isOddSquareGt1 (knotDet J)

/-! ### Topology we cite but do not formalise (the smooth trust boundary) -/

/-- J bounds a ribbon disc.  Established by the independent in-container ribbon search
    (`search/ribbon2.py`, fresh seeds), not proved here — trusted input, like the diagram. -/
opaque IsRibbon : Diagram → Prop
/-- J's knot type is smoothly slice. -/
opaque SmoothlySlice : Diagram → Prop
/-- γ₄(K) ≤ 1 *smoothly* for the knot K that bands (non-orientably) to this partner J. -/
opaque Gamma4SmoothLE1OfPartner : Diagram → Prop

/-- CITED (ribbon ⇒ smoothly slice), **restricted to partners whose stored diagram passes the
    kernel determinant check**: this ties the machine-checked `detIsOddSquare` into the citation,
    so a diagram failing the necessary condition licenses no conclusion. -/
axiom slice_of_ribbon (J : Diagram)
    (hdet : detIsOddSquare J = true) (hrib : IsRibbon J) : SmoothlySlice J
/-- CITED: a smoothly-slice partner across a non-orientable band gives K a smooth Möbius band in B⁴,
    hence γ₄(K) ≤ 1 smoothly.  Not proved. -/
axiom mobius_of_smoothslice_partner (J : Diagram)
    (h : SmoothlySlice J) : Gamma4SmoothLE1OfPartner J

/-- End-to-end: if the kernel confirms det(J) is an odd square > 1 AND the independent search found a
    ribbon disc for J, then the banding knot K has γ₄ ≤ 1 smoothly. -/
theorem gamma4smooth_of_cert (J : Diagram)
    (hdet : detIsOddSquare J = true) (hrib : IsRibbon J) :
    Gamma4SmoothLE1OfPartner J :=
  mobius_of_smoothslice_partner J (slice_of_ribbon J hdet hrib)

/-! ### Unit tests (kernel-executed) -/
namespace Test

-- 6₁ (stevedore): det = 9 = 3² (odd, > 1) and 6₁ IS ribbon ⇒ the determinant check ACCEPTS.
example : detIsOddSquare KnotAlex.Test.k61 = true := by native_decide
#eval knotDet KnotAlex.Test.k61        -- 9

-- trefoil 3₁: det = 3 (not a square) ⇒ REJECT.
example : detIsOddSquare KnotAlex.Test.trefoil = false := by native_decide
#eval knotDet KnotAlex.Test.trefoil    -- 3

-- Conway 11n34: det = 1 (the Δ=1 *topological* route, not a square > 1) ⇒ REJECT here.
example : detIsOddSquare KnotAlex.Test.conway = false := by native_decide
#eval knotDet KnotAlex.Test.conway     -- 1

-- small-number sanity on the arithmetic predicate itself
example : isOddSquareGt1 9 = true := by native_decide
example : isOddSquareGt1 25 = true := by native_decide
example : isOddSquareGt1 1 = false := by native_decide   -- excluded (det=1 is the topological case)
example : isOddSquareGt1 4 = false := by native_decide   -- even square excluded
example : isOddSquareGt1 15 = false := by native_decide  -- not a square

end Test

end KnotSmooth
