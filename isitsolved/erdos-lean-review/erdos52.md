# erdos-lean-review: Erdős Problem #52 (Erdős–Szemerédi sum-product conjecture)

Task lease 698 (desk task erdos-lean-review). Reviewer FL05.

## Target
- Problem: Erdős #52 ($250), erdosproblems.com/52 — the Erdős–Szemerédi sum-product conjecture
  over ℤ: for every ε∈(0,1) there is C>0 with max(|A+A|,|A·A|) ≥ C·|A|^(2−ε) for all finite A⊆ℤ.
- Site status: OPEN; the atlas lean_statement is `solved:0` (NOT accepted). The site also warns of a
  separate claim (#3855, L. Alpöge + an anonymous colleague, announced, "proofs not yet public") that
  the conjecture is settled — that announcement is unrelated to the repo reviewed here.
- Repo under review: github.com/jxzd123452/erdos-52-lean @ 82bf06a (Lean v4.35.0, Mathlib rev 56a0058).

## Statement — FAITHFUL
FC `Erdos52.erdos_52` and the repo's `Erdos52.erdos_52` (Answer.lean) are identical:
    ∀ ε : ℝ, 0 < ε → ε < 1 → ∃ C : ℝ, 0 < C ∧ ∀ A : Finset ℤ,
      (max (A + A).card (A * A).card : ℝ) ≥ C * (A.card : ℝ) ^ (2 - ε)
Uses Mathlib pointwise `A + A`, `A * A` on `Finset ℤ`; the empty set is handled (0^(2−ε)=0). The
exponent is 2−ε and C is uniform in A — i.e. the genuine conjecture, no weakening.

## Proof structure
    erdos_52  ⟸  sum_product_nonempty  ⟸  Review.sum_product_of_common_support  (common_prime_support)
    common_prime_support : CommonPrimeSupportGeneralPosition  :=  PrimeCover.covering
- `CommonPrimeSupportGeneralPosition` (V9Foundations.lean:620) is a substantive general-position /
  "common prime support" bound on rational points of the hyperplane torus {∑ xᵢ = 1}. Its own
  docstring: "Derived ... from the fiber-power truncated Vojta hypothesis."
- `PrimeCover.covering` proves it by contradiction (`obstruction` → `impossible`).

## Dependency closure & escape-hatch scan (static)
- Import closure of `Answer.erdos_52`: 617 local modules, of which **585 are
  `OAI.NumberTheory.{Vojta,Transcendence,ABC}`** — an entire Diophantine-geometry edifice pulled into
  a sum-product proof.
- In the closure: **0 `sorry`, 0 `axiom`, 0 `native_decide`, 0 `sorryAx`.** Two `opaque` constants are
  in the closure (`OAI.../ABC/Witt/Vec.lean` `setup`; `OAI.../Transcendence/Tensor/Diagonal/BoundCore.lean`
  `evalBundle`) — but **both carry genuine `rfl` witnesses** (`⟨mathEquiv.commRing, fun _ _ => rfl, …⟩`
  and `⟨_, fun _ => rfl⟩`); they are irreducibility/performance wrappers, NOT axioms, and would not
  appear in `#print axioms`.
- The repo's single `sorry` (Challenge.lean:27, a *parallel* `Erdos52Registry.integer_sum_product`) is
  NOT in the closure — `Challenge.lean` is imported by nothing (dead code).
- The repo ships extensive `#print axioms` batteries (Answer.lean, Solution.lean, Review.lean): it is
  clearly designed to be built and axiom-inspected.

## Build / axioms — NOT performed (resource-bounded)
I could not run `lake build` or the repo's `#print axioms`: the container disk is at 98%
(~1.8 GB free), the Mathlib build (rev 56a0058) needs several GB, and toolchain v4.35.0 is not
installed. So I could not confirm (a) that the project compiles at all, nor (b) its true axiom
footprint — which is exactly the check that would settle the matter and the one the repo is built
around.

## Verdict
Statement faithful ✔. The 617-file closure contains no `sorry`/`axiom`/`native_decide` and the two
`opaque`s are sound ✔. BUT the proof is **UNVERIFIED by me**: not compiled, `#print axioms` not run.
The sum-product bound is reduced to a Vojta/Diophantine "common-prime-support general position"
statement proved inside a 585-file `OAI.NumberTheory` edifice that I did not build or audit line by
line. For a famous OPEN problem (site `solved:0`) claimed through large, unusual, unrelated-looking
machinery with opaque auto-generated file names, the burden of proof is a reproducible `lake build`
plus `#print axioms` showing only the standard axioms (Classical.choice, propext, Quot.sound); that
has not been demonstrated here. The site's open status is appropriate — nothing in this review
establishes or refutes the conjecture. No claims-tracker entry exists for Erdős #52 to link (the
related claim #3855 is a different, non-public work).
