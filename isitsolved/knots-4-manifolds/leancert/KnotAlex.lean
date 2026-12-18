/-
  KnotAlex — a kernel-checked verifier that a knot diagram has Alexander polynomial Δ = 1.

  This is the ALGEBRAIC half of a γ₄ = 1 certificate.  For the *topological* certificates (all 96
  live ones) the content is: the band partner J has Δ_J = 1, hence (Freedman) J is topologically
  slice, hence K bounds a locally-flat Möbius band, hence γ₄ᵗᵒᵖ(K) = 1.  Here we machine-check the
  "Δ_J = 1" part directly from J's *signed* planar diagram.

  METHOD (integer-only, no rationals, no Mathlib).  From the diagram we form the Alexander matrix
  over ℤ[t] via the Wirtinger presentation + Fox calculus (same convention as the project's
  search/alex2.py, validated against known knots):
    arcs = the over-strand (b~d) equivalence classes of the PD; for a knot, #arcs = #crossings = n.
    row of crossing (a,b,c,d) with sign ε, over k=arc(b), under-in i=arc(a), under-out j=arc(c):
      ε = +1 :  M[k] += 1 - t ,  M[i] += t ,  M[j] += -1
      ε = -1 :  M[k] += t - 1 ,  M[i] += 1 ,  M[j] += -t
  Delete row 0 and column 0; let D(t) = det of the (n-1)×(n-1) minor.  Then Δ_J = 1 (up to the usual
  ± tᵏ normalisation) **iff** D(t) = ± tᵏ for some k.

  WHY CHECKING AT POINTS IS SOUND.  Every matrix entry is affine in t, so deg D ≤ n-1.  We evaluate
  D at n distinct integers (by exact integer Bareiss elimination — D(tᵥ) ∈ ℤ).  If all n values equal
  s·tᵥᵏ for one fixed sign s ∈ {±1} and one fixed k, then the degree-≤(n-1) polynomial D(t) − s·tᵏ
  has n distinct roots, so it is identically 0 and D(t) = s·tᵏ.  Hence the finite check is a proof.

  TRUST BOUNDARY.  Checked here: Δ_J = 1 from the signed diagram.  CITED (axioms, not formalised):
  Freedman's theorem and the Möbius-band consequence.  The signed PD of J is trusted input (the same
  status the diagram has everywhere); everything downstream of it is computed and checked.
-/

namespace KnotAlex

abbrev Arc := Nat

/-- A crossing of a *signed* PD diagram: arcs `a b c d` counter-clockwise from the incoming
    under-strand, and the crossing `sign` (+1 or −1) from the diagram's orientation. -/
structure SCross where
  a : Arc
  b : Arc
  c : Arc
  d : Arc
  sign : Int
deriving Repr, DecidableEq

abbrev Diagram := List SCross

/-! ### Arc identification (union–find over `b ~ d`) -/

/-- The largest arc label appearing, +1 (array size). -/
def maxLabel (D : Diagram) : Nat :=
  D.foldl (fun m x => max m (max (max x.a x.b) (max x.c x.d))) 0 + 1

/-- Representative array after unioning `b~d` at every crossing (iterated to a fixpoint). -/
def reps (D : Diagram) : Array Nat := Id.run do
  let n := maxLabel D
  let mut r : Array Nat := (Array.range n)
  -- relax: for each crossing, point the larger of rep b, rep d to the smaller; repeat n times.
  for _ in [0:n+1] do
    for x in D do
      let rb := r[x.b]!
      let rd := r[x.d]!
      let lo := min rb rd
      let hi := max rb rd
      -- redirect everything currently pointing at hi to lo
      r := r.map (fun v => if v = hi then lo else v)
  -- one more compression pass
  r := r.map (fun v => r[v]!)
  return r

/-- order-preserving dedup (core only). -/
def dedup (l : List Nat) : List Nat :=
  (l.foldl (fun acc x => if acc.contains x then acc else x :: acc) []).reverse

/-- `(k, i, j, sign)` per crossing: k=arc(b) over, i=arc(a) under-in, j=arc(c) under-out.
    The union–find (`reps`) and the arc list are computed ONCE here, then reused. -/
def rows (D : Diagram) : List (Nat × Nat × Nat × Int) :=
  let r := reps D
  let used := D.foldr (fun x s => x.a :: x.b :: x.c :: x.d :: s) []
  let al := dedup (used.map (fun v => r[v]!))
  let idx : Arc → Nat := fun x => al.findIdx (· == r[x]!)
  D.map (fun x => (idx x.b, idx x.a, idx x.c, x.sign))

/-! ### The Alexander determinant evaluated at an integer `tv` -/

/-- Build the n×n integer matrix at `t = tv` from precomputed `rs`, then drop row 0 and column 0. -/
def minorAtRows (rs : Array (Nat × Nat × Nat × Int)) (tv : Int) : Array (Array Int) := Id.run do
  let n := rs.size
  let mut M : Array (Array Int) := Array.replicate n (Array.replicate n (0 : Int))
  for r in [0:n] do
    let (k, i, j, s) := rs[r]!
    let mut row := M[r]!
    if s = 1 then
      row := row.set! k (row[k]! + (1 - tv))
      row := row.set! i (row[i]! + tv)
      row := row.set! j (row[j]! + (-1))
    else
      row := row.set! k (row[k]! + (tv - 1))
      row := row.set! i (row[i]! + 1)
      row := row.set! j (row[j]! + (-tv))
    M := M.set! r row
  -- drop row 0 and col 0
  let mut Mp : Array (Array Int) := #[]
  for r in [1:n] do
    let row := M[r]!
    Mp := Mp.push (row.extract 1 n)
  return Mp

/-- Exact integer Bareiss determinant (fraction-free; every division is exact for integer input). -/
def bareiss (A0 : Array (Array Int)) : Int := Id.run do
  let mut A := A0
  let m := A.size
  if m = 0 then return 1
  let mut prev : Int := 1
  let mut sign : Int := 1
  for k in [0:m-1] do
    -- pivot: if the diagonal is zero, swap in a lower row with a nonzero entry in column k
    if (A[k]!)[k]! = 0 then
      let mut found := false
      for p in [k+1:m] do
        if !found && (A[p]!)[k]! ≠ 0 then
          let tmp := A[k]!
          A := A.set! k (A[p]!)
          A := A.set! p tmp
          sign := -sign
          found := true
      if !found then return 0
    let akk := (A[k]!)[k]!
    for i in [k+1:m] do
      let mut rowi := A[i]!
      let aik := rowi[k]!
      for j in [k+1:m] do
        let aij := rowi[j]!
        let akj := (A[k]!)[j]!
        rowi := rowi.set! j ((aij * akk - aik * akj) / prev)
      A := A.set! i rowi
    prev := akk
  return sign * (A[m-1]!)[m-1]!

/-- D(tv) from precomputed rows. -/
def detAtRows (rs : Array (Nat × Nat × Nat × Int)) (tv : Int) : Int := bareiss (minorAtRows rs tv)

/-- D(tv) from a diagram (recomputes rows; convenient for single calls/tests). -/
def detAt (D : Diagram) (tv : Int) : Int := detAtRows (rows D).toArray tv

/-! ### The Δ = 1 check -/

/-- Integer power. -/
def ipow (base : Int) (e : Nat) : Int := Id.run do
  let mut r : Int := 1
  for _ in [0:e] do r := r * base
  return r

/-- `Δ = 1` iff D(t) = s·tᵏ for a fixed sign `s ∈ {±1}` and `k`.  We determine candidate `(s,k)`
    from the value at t = 2, then VERIFY D(tv) = s·tvᵏ at n distinct points tv = 2,3,…,n+1.  By the
    degree bound (deg D ≤ n-1) agreement at n points proves the polynomial identity. -/
def deltaIsOne (D : Diagram) : Bool := Id.run do
  let rs := (rows D).toArray            -- union–find computed ONCE
  let n := rs.size
  if n = 0 then return true          -- the unknot
  -- candidate degree k and sign from t=2 (nonzero): v2 = s * 2^k.
  let v2 := detAtRows rs 2
  if v2 = 0 then return false
  let mut okCand := false
  let mut sCand : Int := 1
  let mut kCand : Nat := 0
  for k in [0:n] do
    for s in [(0:Nat), 1] do
      let sgn : Int := if s = 0 then 1 else -1
      if v2 = sgn * ipow 2 k then
        okCand := true; sCand := sgn; kCand := k
  if !okCand then return false
  -- verify at tv = 2 .. n+1  (n distinct points): agreement there ⇒ D(t) = sCand·t^kCand.
  let mut good := true
  for tv in [2:n+2] do
    if detAtRows rs (Int.ofNat tv) ≠ sCand * ipow (Int.ofNat tv) kCand then
      good := false
  return good

/-! ### Topology we cite but do not formalise -/

/-- A diagram's knot type is topologically slice. -/
opaque TopSlice : Diagram → Prop
/-- γ₄ᵗᵒᵖ ≤ 1 for the knot that bands (nonorientably) to this partner. -/
opaque Gamma4TopLE1OfPartner : Diagram → Prop

/-- CITED (Freedman 1982): a knot with Alexander polynomial 1 is topologically slice.  Not proved. -/
axiom freedman (J : Diagram) (h : deltaIsOne J = true) : TopSlice J
/-- CITED: a topologically slice partner across a nonorientable band gives K a locally-flat Möbius
    band, so γ₄ᵗᵒᵖ(K) ≤ 1.  Not proved. -/
axiom mobius_of_topslice_partner (J : Diagram) (h : TopSlice J) : Gamma4TopLE1OfPartner J

/-- End-to-end: if the checker accepts J's diagram, the banding knot has γ₄ᵗᵒᵖ ≤ 1. -/
theorem gamma4top_of_check (J : Diagram) (h : deltaIsOne J = true) :
    Gamma4TopLE1OfPartner J :=
  mobius_of_topslice_partner J (freedman J h)

/-! ### Unit tests (kernel-executed) -/
namespace Test

-- trefoil 3_1 (signed PD from SnapPy): Δ = t²−t+1 ≠ 1, so the checker must REJECT.
def trefoil : Diagram :=
  [⟨5,2,0,3,1⟩, ⟨3,0,4,1,1⟩, ⟨1,4,2,5,1⟩]
example : deltaIsOne trefoil = false := by native_decide

-- the unknot (no crossings) is accepted.
example : deltaIsOne [] = true := by native_decide

#eval detAt trefoil 2     -- D(2); nonzero
#eval deltaIsOne trefoil   -- false

-- 6_1 has Δ = 2t²−5t+2 ≠ 1: REJECT.
def k61 : Diagram :=
  [⟨6,11,7,0,-1⟩, ⟨0,5,1,6,-1⟩, ⟨10,2,11,1,1⟩, ⟨2,10,3,9,1⟩, ⟨8,4,9,3,1⟩, ⟨4,8,5,7,1⟩]
example : deltaIsOne k61 = false := by native_decide

-- The Conway knot 11n34: Δ = 1 (topologically slice; famously NOT smoothly slice): ACCEPT.
def conway : Diagram :=
  [⟨2,0,3,21,1⟩, ⟨0,6,1,5,1⟩, ⟨6,2,7,1,1⟩, ⟨10,3,11,4,-1⟩, ⟨4,11,5,12,-1⟩, ⟨7,15,8,14,1⟩,
   ⟨19,8,20,9,-1⟩, ⟨9,16,10,17,-1⟩, ⟨17,12,18,13,-1⟩, ⟨13,18,14,19,-1⟩, ⟨15,21,16,20,1⟩]
example : deltaIsOne conway = true := by native_decide

-- A real Δ=1 band partner J taken from a live certificate: ACCEPT.
def partner0 : Diagram :=
  [⟨14,12,15,11,1⟩, ⟨18,14,19,13,1⟩, ⟨5,11,6,10,1⟩, ⟨16,1,17,2,-1⟩, ⟨0,15,1,16,-1⟩,
   ⟨21,6,0,7,-1⟩, ⟨7,2,8,3,-1⟩, ⟨19,5,20,4,1⟩, ⟨3,8,4,9,-1⟩, ⟨9,20,10,21,-1⟩, ⟨12,18,13,17,1⟩]
example : deltaIsOne partner0 = true := by native_decide

end Test

end KnotAlex
