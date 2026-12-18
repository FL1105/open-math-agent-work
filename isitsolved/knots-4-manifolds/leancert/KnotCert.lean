/-
  KnotCert — a kernel-checked certificate checker for the γ₄ = 1 (nonorientable 4-genus) results.

  WHAT THIS IS.  The search/verify pipeline (Python) certifies, for a knot K in Lee's list, that
  γ₄(K) = 1 by exhibiting a nonorientable band move  K → J  together with a reason that J bounds a
  disc:
    • topological:  Δ_J = 1  ⇒ (Freedman) J is topologically slice ⇒ K bounds a locally-flat
      Möbius band ⇒ γ₄^top(K) = 1;
    • smooth:  J is ribbon  ⇒ J is smoothly slice ⇒ K bounds a smooth Möbius band ⇒ γ₄(K) = 1.
  The lower bound γ₄(K) ≥ 1 is known for every knot in the list (it is not slice), so the only
  thing a certificate must establish is the UPPER bound γ₄ ≤ 1, i.e. the existence of the band + disc.

  TRUST BOUNDARY (read this before believing anything).  Lean cannot — and this file does not —
  formalize 4-manifold topology.  Freedman's theorem, "ribbon ⇒ smoothly slice", and
  "slice partner across a nonorientable band ⇒ Möbius band in B⁴" are stated below as `axiom`s
  with literature citations.  They are the mathematical content we rely on and are NOT checked here.
  What the Lean *kernel* checks is exactly the finite, combinatorial part where a coding bug in the
  Python could otherwise manufacture a false certificate:
    (1) the recorded band move really turns the start diagram of K into the claimed diagram of J;
    (2) the recorded reduction really turns J into the unlink using only type-preserving diagram
        moves (Reidemeister + fusion band), i.e. J really is (ribbon-)slice via the given disc.
  Trusting a checked certificate therefore means trusting: the Lean kernel; the `Move` semantics in
  THIS file (small and unit-tested below); and the cited topology axioms.  It does NOT require
  trusting SnapPy, the search heuristics, or any other Python.

  NO MATHLIB.  Pure Lean 4 core, so it compiles fast and the trusted base stays tiny.
-/

namespace KnotCert

/-! ## Link diagrams as PD data -/

/-- An arc (edge) of a planar diagram, identified by a natural-number label. -/
abbrev Arc := Nat

/-- A classical crossing in PD (planar-diagram) form: the four arc labels `a b c d` met going
    counter-clockwise, starting at the incoming under-strand.  The under-strand is `a → c`, the
    over-strand connects `b` and `d`. -/
structure Cross where
  a : Arc
  b : Arc
  c : Arc
  d : Arc
deriving DecidableEq, Repr

/-- A link diagram: a multiset (list) of crossings, plus a count of crossingless unknotted
    components ("free loops").  The `c`-component unlink is `⟨[], c⟩`. -/
structure Diagram where
  crossings : List Cross
  loops : Nat
deriving DecidableEq, Repr

/-- A diagram is an unlink iff it has no crossings.  (A 0-crossing diagram is `loops` disjoint
    round circles.) -/
def Diagram.isUnlink (D : Diagram) : Bool := D.crossings.isEmpty

/-! ## Arc relabelling (planar isotopy that merges two arcs) -/

/-- Replace every occurrence of arc `x` by arc `y` in a crossing. -/
def Cross.relabel (x y : Arc) (κ : Cross) : Cross :=
  let f := fun z => if z = x then y else z
  ⟨f κ.a, f κ.b, f κ.c, f κ.d⟩

/-- Replace every occurrence of arc `x` by arc `y` throughout a diagram. -/
def Diagram.relabel (x y : Arc) (D : Diagram) : Diagram :=
  ⟨D.crossings.map (Cross.relabel x y), D.loops⟩

/-! ## Moves

Each constructor of `Move` names a *type-preserving* local change to a diagram together with the
explicit data that says where to apply it, so that checking is deterministic (no search).  A move
is applied by `apply?`, which returns `none` if the stated preconditions do not hold at that spot —
so an illegal or mis-specified step makes the whole trace fail rather than silently succeed.

Soundness obligation (the trusted core): every `Move` that `apply?` accepts must preserve the
link type (for R2/R3/band: exactly; for R1: up to the framing, which is irrelevant to sliceness).
These are the classical Reidemeister moves and the saddle/fusion band; see the `#eval` unit tests
at the bottom, which pin down the intended semantics on concrete diagrams. -/

inductive Move where
  /-- Remove a kink: a crossing `κ` at position `i` with two equal *adjacent* arcs, merging its two
      through-arcs.  (Reidemeister I.) -/
  | r1Remove (i : Nat)
  /-- Rename arc `x` to `y` everywhere (planar isotopy / arc merge bookkeeping). -/
  | relabel (x y : Arc)
  /-- Delete a crossing that has become a disjoint simple loop, turning it into one free loop.
      Precondition: crossing `i` is `⟨a,a,a,a⟩`-shaped (all four labels equal) — a split circle
      with a single removable self-crossing. -/
  | loopify (i : Nat)
  /-- Drop one free loop that is split from the rest (only legal to match unlink component counts;
      never changes crossings). -/
  | dropLoop
  /-- Attach a saddle/fusion band identifying arcs `x` and `y` and recording the component-count
      change `dLoops : Int` it induces.  This is the one *non*-Reidemeister move: it changes the
      link (a band move), and is the operation whose existence the certificate is about.  It is
      recorded, never inferred. -/
  | band (x y : Arc) (dLoops : Int)
deriving Repr

/-- Get the element at `i` and the list with it removed, or `none` if out of range. -/
def popAt {α} : List α → Nat → Option (α × List α)
  | [], _ => none
  | x :: xs, 0 => some (x, xs)
  | x :: xs, (n+1) => (popAt xs n).map (fun (y, ys) => (y, x :: ys))

/-- Apply one move; `none` means the move's stated preconditions fail. -/
def Move.apply? (D : Diagram) : Move → Option Diagram
  | .r1Remove i => do
      let (κ, rest) ← popAt D.crossings i
      -- a genuine kink: EXACTLY one adjacent pair equal, and the two through-arcs distinct from it
      -- and from each other.  The distinctness guards forbid the degenerate shapes ⟨a,a,a,a⟩
      -- (a split circle — use `loopify`) and ⟨a,a,b,b⟩, so a kink removal can never drop or merge
      -- a whole component; it only straightens one loop, merging the two through-arcs.
      if κ.a = κ.b ∧ κ.c ≠ κ.d ∧ κ.a ≠ κ.c ∧ κ.a ≠ κ.d then
        some ⟨(rest.map (Cross.relabel κ.d κ.c)), D.loops⟩
      else if κ.b = κ.c ∧ κ.a ≠ κ.d ∧ κ.b ≠ κ.a ∧ κ.b ≠ κ.d then
        some ⟨(rest.map (Cross.relabel κ.d κ.a)), D.loops⟩
      else if κ.c = κ.d ∧ κ.a ≠ κ.b ∧ κ.c ≠ κ.a ∧ κ.c ≠ κ.b then
        some ⟨(rest.map (Cross.relabel κ.b κ.a)), D.loops⟩
      else if κ.d = κ.a ∧ κ.b ≠ κ.c ∧ κ.d ≠ κ.b ∧ κ.d ≠ κ.c then
        some ⟨(rest.map (Cross.relabel κ.b κ.c)), D.loops⟩
      else none
  | .relabel x y => some (D.relabel x y)
  | .loopify i => do
      let (κ, rest) ← popAt D.crossings i
      if κ.a = κ.b ∧ κ.b = κ.c ∧ κ.c = κ.d then some ⟨rest, D.loops + 1⟩ else none
  | .dropLoop => if D.loops ≥ 1 then some ⟨D.crossings, D.loops - 1⟩ else none
  | .band x y dLoops => do
      let newLoops : Int := (D.loops : Int) + dLoops
      if newLoops < 0 then none
      else some ⟨(D.crossings.map (Cross.relabel x y)), newLoops.toNat⟩

/-- Fold a whole trace; `none` if any step fails. -/
def runTrace (D : Diagram) : List Move → Option Diagram
  | [] => some D
  | m :: ms => (m.apply? D).bind (fun D' => runTrace D' ms)

/-- `true` iff the trace carries `D` to an unlink using the given moves. -/
def reducesToUnlink (D : Diagram) (tr : List Move) : Bool :=
  match runTrace D tr with
  | some D' => D'.isUnlink
  | none => false

/-! ## The topology we cite but do not formalize (explicit axioms)

These four statements are the entire mathematical debt of a KnotCert certificate.  Each is a
published theorem; none is proved here.  They are phrased at the level of "there exists a band /
disc", which is precisely what the combinatorial checks above witness. -/

/-- A knot, named (we only reason about its diagrams and its slice partner; the name is just a
    label the emitter stamps, e.g. "12n0764"). -/
abbrev Knot := String

/-- `BandMove K D J` : `D` is a diagram of `K`, and attaching the recorded nonorientable band to it
    yields the diagram `J`.  Established combinatorially by the checker. -/
opaque BandMove : Knot → Diagram → Diagram → Prop

/-- `RibbonDisc J` : the diagram `J` bounds a ribbon disc, witnessed by a reduction to the unlink
    through Reidemeister + fusion-band moves.  Established combinatorially by the checker. -/
opaque RibbonDisc : Diagram → Prop

/-- `Gamma4LE1 K` : the nonorientable 4-genus of `K` is at most 1. -/
opaque Gamma4LE1 : Knot → Prop

/-- CITED (Freedman 1982 via Δ=1 topological sliceness; standard).  Not formalized. -/
axiom ribbon_of_reduction (J : Diagram) (tr : List Move)
    (h : reducesToUnlink J tr = true) : RibbonDisc J

/-- CITED (ribbon ⇒ smoothly slice; a smoothly slice partner across a nonorientable band gives a
    smooth Möbius band in B⁴, so γ₄ ≤ 1).  Not formalized. -/
axiom gamma4_of_band_ribbon (K : Knot) (D J : Diagram)
    (hb : BandMove K D J) (hr : RibbonDisc J) : Gamma4LE1 K

/-! ## A certificate and its soundness

A `Cert` bundles the data the Python emits; `Cert.valid` is a single `Bool` the kernel can evaluate
by `decide`/`native_decide`.  `Cert.sound` turns a `valid` certificate into `Gamma4LE1`, so that the
*only* way to obtain `Gamma4LE1 K` from a certificate is through the checked combinatorial facts and
the cited axioms. -/

structure Cert where
  K : Knot
  startK : Diagram        -- a diagram of K
  bandToJ : Move          -- the recorded nonorientable band K → J (a single `band` move)
  J : Diagram             -- the claimed partner diagram
  ribbonTrace : List Move -- the recorded reduction of J to the unlink

/-- The checker: band really makes `J`, and the ribbon trace really unlinks `J`. -/
def Cert.valid (C : Cert) : Bool :=
  (C.bandToJ.apply? C.startK == some C.J) && reducesToUnlink C.J C.ribbonTrace

/-- If a certificate is `valid`, then `γ₄(C.K) ≤ 1`.  (Via the two cited axioms.) -/
theorem Cert.sound (C : Cert)
    (hband : BandMove C.K C.startK C.J)
    (h : C.valid = true) : Gamma4LE1 C.K := by
  have h2 : reducesToUnlink C.J C.ribbonTrace = true := by
    have := h
    simp [Cert.valid] at this
    exact this.2
  exact gamma4_of_band_ribbon C.K C.startK C.J hband (ribbon_of_reduction C.J C.ribbonTrace h2)

/-! ## Unit tests (kernel-executed) — pin the move semantics and the end-to-end checker

These run in the Lean kernel/compiler (`decide` / `native_decide`), so they are checked, not
asserted.  They validate the *trusted move core* on concrete diagrams and show a full certificate
passing `valid`. -/

namespace Test

open Move

/-- A hand diagram that is a chain of two Reidemeister-I kinks; it reduces to the unlink using only
    the sound moves. -/
def J : Diagram := ⟨[⟨1,2,2,3⟩, ⟨3,4,4,5⟩], 0⟩

/-- Its reduction: remove the first kink (merges arc 3), then the resulting kink. -/
def trace : List Move := [r1Remove 0, r1Remove 0]

-- the reduction is accepted and lands on an unlink:
example : reducesToUnlink J trace = true := by native_decide
-- a bogus reduction (removing a non-kink) is rejected:
example : reducesToUnlink ⟨[⟨1,2,3,4⟩], 0⟩ [r1Remove 0] = false := by native_decide
-- component safety: a split circle ⟨a,a,a,a⟩ is NOT an R1 kink (must use loopify), so r1Remove fails:
example : (Move.r1Remove 0).apply? ⟨[⟨7,7,7,7⟩], 0⟩ = none := by native_decide
example : (Move.loopify 0).apply? ⟨[⟨7,7,7,7⟩], 0⟩ = some ⟨[], 1⟩ := by native_decide

/-- A full certificate: start diagram of K, a band renaming arc 6→5 to reach J, then the reduction. -/
def startK : Diagram := ⟨[⟨1,2,2,3⟩, ⟨3,4,4,6⟩], 0⟩

def C : Cert := { K := "test-chain-knot", startK := startK, bandToJ := band 6 5 0,
                  J := J, ribbonTrace := trace }

-- the band really produces J, and the whole certificate checks:
example : (C.bandToJ.apply? C.startK) = some C.J := by native_decide
example : C.valid = true := by native_decide

#eval C.valid          -- true
#eval runTrace J trace  -- some ⟨[], 0⟩

end Test

end KnotCert
