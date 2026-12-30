# erdos-lean-review: Erdős Problem #708 (Gallai/Erdős–Surányi interval-product selection, g(n) ≤ 2n)

Task lease (desk task erdos-lean-review). Reviewer FL05.

## Target
- Problem: Erdős #708 ($100), erdosproblems.com/708 — the interval-product problem (posed by Gallai
  1948, per Erdős–Surányi): let A be n distinct integers ≥ 2 with maximum M. From any M consecutive
  integers one can select at most 2n whose product is divisible by ∏A (and the constant 2 is best
  possible in the limit). Write g(n) for the needed count; the result is g(n) ≤ 2n, with the strict
  (2+ε)n form Erdős asked in 1992.
- Site: status open, prize $100. There is NO Formal Conjectures statement yet (atlas lean_statements
  is empty); the proof is registered on Palomar (PALOMAR-2026-12-24-000090) and bridged to a PENDING
  FC PR #8104. Companion preprint: doi.org/10.5281/zenodo.25175210 (Ali Romman).
- Repo under review: github.com/aliromman/math @ a287b97, conjectures/ErdosSuranyi708.

## Statement — FAITHFUL (checked against the informal problem; no FC statement exists)
Real definitions (Statement.lean):
    def window x M := Finset.Ioc x (x + M)                    -- M consecutive integers
    def Covers A B := (∏ a ∈ A, a) ∣ ∏ b ∈ B, b
    def PointwiseIntervalBound lower :=
      ∀ A : Finset ℕ, A.Nonempty → (∀ a ∈ A, lower ≤ a) → ∀ x : ℤ,
        ∃ B ⊆ Finset.Ioc x (x + (A.max' hA : ℤ)),
          B.card ≤ 2 * A.card ∧ (∏ a ∈ A, (a:ℤ)) ∣ ∏ b ∈ B, b
    def PointwiseConjecture := PointwiseIntervalBound 2
    def IntegerIntervalBound lower := ∀ ε>0, ∃ N, ∀ A (|A|≥N, all ≥ lower), ∀ x:ℤ,
        ∃ B ⊆ Ioc x (x+max'A), (B.card:ℝ) ≤ (2+ε)*A.card ∧ ∏A ∣ ∏B
    def Conjecture  := IntegerIntervalBound 2
    def Erdos1992   := ∀ ε>0, ∃ N, ∀ A (|A|>N, all ≥2), ∀ x:ℕ,
        ∃ B ⊆ window x (max'A), (B.card:ℝ) < (2+ε)*A.card ∧ Covers A B
These correctly encode #708: `window` is the run of M consecutive integers, `Covers` is product
divisibility ∏A ∣ ∏B, and the bound is |B| ≤ 2|A| (pointwise) / < (2+ε)|A| (asymptotic & 1992 strict
form). The repo proves the g(n) ≤ 2n upper-bound direction (the "2 is best possible" optimality is a
remark, not formalized — consistent with what Erdős asked).

## Proof (real, no sorry in the chain)
Proof.lean:
    theorem pointwise_resolution : PointwiseConjecture :=
      PointwiseCharge.signed_of_envelope exact_envelope (by decide : 0 < 2)
    theorem resolution : Conjecture := interval_of_pointwise pointwise_resolution
    theorem positive_inputs : IntegerIntervalBound 1 := interval_of_pointwise pointwise_positive
    theorem erdos_1992 : Erdos1992 := by …(from pointwise_resolution + nat_of_nonneg_selection)…
The argument is an explicit matching + weighted prime-power (sieve) count, documented in Argument.md
and the preprint — elementary, self-contained number theory, NOT a large unrelated edifice.

## Dependency closure & escape-hatch scan (static)
- Proof.lean closure = 29 local modules (~7,143 lines total in the package), self-contained on Mathlib.
- Scan of the closure: **0 `sorry`, 0 `axiom`, 0 `opaque`, 0 `native_decide`.**
- The repo's 3 `sorry`s all live in `Challenge.lean` (placeholder theorems `pointwise_resolution`/
  `resolution`/`erdos_1992` := by sorry, under `set_option warn.sorry false`). `Challenge.lean` is
  imported by nothing and is NOT in the proof closure — dead placeholder (same pattern as other repos).

## Build / axioms — NOT performed
Could not `lake build` / `#print axioms`: container disk at 98% (~1.8 GB free), Mathlib needs several
GB. Compilation and the exact axiom footprint are therefore unconfirmed, and I did not audit the
sieve/matching argument line by line. (This closure is small and elementary enough that a build would
be quite feasible on a machine with the Mathlib cache.)

## Verdict
Statement faithful to Erdős #708 (interval-product selection; window = M consecutive, Covers =
product divisibility, bound ≤ 2n / < (2+ε)n), checked against the informal problem and the author's
manifest/preprint since no FC statement exists yet. Proof is real and statically clean — 0
sorry/axiom/opaque in the self-contained 29-module closure; the 3 sorries are in a dead placeholder.
This is the most self-contained and elementary of the repos reviewed. UNCONFIRMED by me: compilation /
`#print axioms` (disk). No FC claims-tracker entry to link yet (FC PR #8104 pending).
