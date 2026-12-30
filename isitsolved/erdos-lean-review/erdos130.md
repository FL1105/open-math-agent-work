# erdos-lean-review: Erdős Problem #130 (integer-distance graph, infinite chromatic number)

Task lease (desk task erdos-lean-review). Reviewer FL05.

## Target
- Problem: Erdős #130 (no prize), erdosproblems.com/130. FC informal: let A ⊂ ℝ² be infinite with no
  three points collinear and no four concyclic; join two points by an edge iff they are an integer
  distance apart. Can the chromatic number be infinite? FC answer: yes — there is an infinite
  general-position set whose integer-distance graph has no finite proper colouring.
- FC formal `Erdos130.erdos_130` (FC @ d824bab):
    ∃ A : Set ℝ², A.Infinite ∧ InGeneralPosition A ∧ (IntegerDistancePlaneGraph A).chromaticNumber = ⊤
  with ℝ² = EuclideanSpace ℝ (Fin 2); InGeneralPosition := NonTrilinear ∧ NoFourConcyclic;
  IntegerDistancePlaneGraph.Adj x y := ∃ n:ℕ, 0<n ∧ dist x y = n.  (FC body is `by sorry`.)
- Site: status open, atlas lean_statement solved:1, linked (formal_proof annotation) to the repo below.
- Repo under review: github.com/williamjblair/lean-proofs @ 4f915a3, starfleet/erdos-130/Research/Basic.lean.

## What the repo actually proves (KEY FINDING)
The repo does NOT prove `Erdos130.erdos_130`. It never references FC's symbols (`EuclideanSpace`/ℝ²,
`InGeneralPosition`, `IntegerDistancePlaneGraph`, `chromaticNumber`), does not import FormalConjectures,
and contains no bridge theorem. Basic.lean proves a PARALLEL statement in its own vocabulary:
    theorem erdos130_infinite_chromatic :
      ∃ A : Set Point, A.Infinite ∧ GeneralPosition A ∧ ∀ k : ℕ, ¬ HasKColoring A k
    := InfiniteAssembly.erdos130_infinite_chromatic_solution
with local definitions (Research/Defs.lean):
- `Point := ℝ × ℝ`;  `sqDist p q := (p.1-q.1)^2 + (p.2-q.2)^2`  (explicit L², not the Prod norm).
- `GeneralPosition A := (no 3 distinct collinear) ∧ (no 4 distinct concyclic)`, with `Collinear` the
  cross-product=0 test and `Concyclic4` = a common equidistant centre.
- `Adjacent p q := p ≠ q ∧ ∃ n:ℕ, 0 < n ∧ sqDist p q = n^2`.
- `HasKColoring A k := ∃ color : A → Fin k, ∀ x y, Adjacent x.1 y.1 → color x ≠ color y`.

## Faithfulness of the reformulation — CORRECT but UNFORMALIZED
Hand-checked against FC's definitions, the encoding is semantically faithful and non-vacuous:
- `Point = ℝ×ℝ` with explicit `sqDist` is isometric to FC's `ℝ² = EuclideanSpace ℝ (Fin 2)`; the
  algebraic Collinear/Concyclic4 are Euclidean, independent of ℝ×ℝ's default sup-norm.
- `GeneralPosition` = NonTrilinear ∧ NoFourConcyclic = FC `InGeneralPosition`. ✓
- `Adjacent` uses `sqDist = n²` (n>0) ⟺ `dist = n` (n>0) = FC `IntegerDistancePlaneGraph.Adj`. ✓
- `∀ k, ¬ HasKColoring A k` = no finite proper colouring = `chromaticNumber = ⊤`. ✓ Non-vacuous: a set
  with few integer distances would be 1-colourable, so the conjunct forces a genuinely rich graph.
BUT this equivalence is nowhere formalised — not in the repo, and FC's `erdos_130` is `by sorry`. So
the recorded `solved:1` rests on a human-trusted translation between two DIFFERENT encodings (different
ambient type; `sqDist=n²` vs `dist=n`; `∀k¬HasKColoring` vs `chromaticNumber=⊤`). That trust gap is
larger than for a repo that re-uses FC's own primitives (cf. Erdős #588, where the defs were byte
-identical to FC). The translation is correct on inspection, but a reader is trusting my hand-check,
not Lean.

## Dependency closure & escape-hatch scan (static)
- Basic.lean's proof chain is self-contained: imports only `Mathlib` and `Research.*` (10 files,
  ~4,734 lines). Scan of the whole `starfleet/erdos-130` tree: **0 `sorry`, 0 `axiom`, 0 `opaque`,
  0 `native_decide`, 0 `sorryAx`.** The construction is a circles/inversion/"infinite assembly" chain
  (`InfiniteAssembly.erdos130_infinite_chromatic_solution`).

## Build / axioms — NOT performed
Could not `lake build` or `#print axioms`: container disk at 98% (~1.8 GB free), Mathlib needs several
GB. Kernel acceptance and the true axiom footprint are therefore unconfirmed, and I did not audit the
infinite-assembly construction line by line.

## Verdict
The repo's theorem is a mathematically faithful, non-vacuous, and statically clean (no
sorry/axiom/opaque) reformulation of Erdős #130. HOWEVER it does **not** prove the pinned Formal
Conjectures statement `Erdos130.erdos_130`: it is stated over a different ambient type with entirely
custom predicates and is never connected to FC's `InGeneralPosition`/`IntegerDistancePlaneGraph`/
`chromaticNumber` in Lean (FC's own `erdos_130` is `sorry`). The `solved:1` credit thus relies on an
unformalised (though, on my hand-check, correct) equivalence. Unconfirmed by me: compilation /
`#print axioms` (disk). No claims-tracker entry for #130 to link.
