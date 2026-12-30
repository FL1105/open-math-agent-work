# erdos-lean-review: Erdős Problem #138 (van der Waerden W(k)^{1/k} → ∞)

Task lease (desk task erdos-lean-review). Reviewer FL05.

## Target
- Problem: Erdős #138 ($500), erdosproblems.com/138 — in [Er80] Erdős asks whether
  lim_{k→∞} W(k)^{1/k} = ∞, where W(k) is the 2-colour van der Waerden number (least N such that
  every 2-colouring of {1,…,N} has a monochromatic k-term AP). Known bounds: lower ~2^k (Berlekamp
  W(p+1) ≥ p·2^p), upper a tower (Gowers). A *superexponential* lower bound is what "→∞" needs.
- Site: status open, prize $500. FC records it solved:1, formal_proof via lean4 at
  openai/math .../ProgressionColoring/Main.lean#L12. FC refs: [OAI26] OpenAI "Quantitative
  Superexponential Bounds for van der Waerden Numbers" (Sep 2026 preprint) and, separately,
  [CFS26] Campos–Fox–Schildkraut "A new lower bound for two-color van der Waerden numbers" (2026).
- FC statement file: google-deepmind/formal-conjectures ErdosProblems/138.lean @ d824bab.
- Repo under review: github.com/openai/math @ adc7f12, lean/OAI/Combinatorics/ProgressionColoring.

## Statement — FAITHFUL (FC statement is proved via an equivalent OAI-local formulation)
FC (138.lean):
    def monoAP_guarantee_set r k := {N | ∀ coloring : Finset.Icc 1 N → Fin r, ContainsMonoAPofLength coloring k}
    noncomputable def monoAPNumber r k := sInf (monoAP_guarantee_set r k)
    noncomputable abbrev W : ℕ → ℕ := monoAPNumber 2
    theorem erdos_138 : atTop.Tendsto (fun k => (W k : ℝ)^(1/(k:ℝ))) atTop := by sorry   -- FC body is sorry
OAI (Model.lean) its own van der Waerden number:
    def MonoAP c k a d := ∀ j < k, c (a + j*d) = c a
    def HasMonoAP c k N := ∃ a d, 0 < d ∧ a + (k-1)*d < N ∧ MonoAP c k a d
    def IsRamsey α k N := ∀ c : ℕ → α, HasMonoAP c k N
    noncomputable def W (r k : ℕ) := sInf {N | 0 < N ∧ IsRamsey (Fin r) k N}
OAI's `W r k` is the genuine van der Waerden number (least N forcing a mono k-AP in every
r-colouring of an N-element window; d>0). It equals FC's `monoAPNumber r k` up to 0- vs 1-indexing of
the window, which does not change the minimal N. So the Lean statement OAI proves —
`kthRoot_tendsto (r:=2) : Tendsto (fun k => (W 2 k)^(1/k)) atTop atTop` (Main.lean) — faithfully
captures Erdős #138. CAVEAT (reformulation pattern, as in #3/#130): OAI proves it for OAI's own `W`;
FC's `erdos_138` (whose body is `sorry`) is linked only by the `formal_proof using lean4` annotation.
The equality OAI.W = FC.monoAPNumber is mathematically immediate but is NOT formalised/bridged in Lean.

## The content, and all key definitions are HONEST (no weakening)
Main.lean chain: kthRoot_tendsto ← kthRoot_tendsto_of_cyclicLowerBound ← exists_cyclic_coloring.
    -- CyclicBasic.lean
    def CyclicAvoids (C : ZMod N → α) (k) := ∀ a d, d ≠ 0 → ¬ (∀ j < k, C (a + j*d) = C a)
    -- CyclicWitness.lean
    theorem exists_cyclic_coloring : ∃ K, ∀ k ≥ K, ∃ N, 2 ≤ N ∧ (k:ℝ)^((1/100000)*k) ≤ N ∧
        ∃ C : ZMod N → Bool, CyclicAvoids C k
    -- UniformTransfer.lean
    theorem uniform_lower_of_cyclicLowerBound (CyclicLowerBound c) :
        ∃ K, ∀ k ≥ K, ∀ r ≥ 2, (k:ℝ)^(c*k*(Nat.log 2 r)) < (W r k : ℝ)
`CyclicAvoids` is the honest "the Bool-colouring of ZMod N has NO monochromatic k-AP for ANY nonzero
common difference" — not restricted to primitive/coprime d. The transfer concludes about the honest
`W` above, via `cyclic_binary_color_lower` (a product/tensor of log₂r independent binary colourings,
giving W r k > N^(log₂ r) — the standard product-colouring lower bound). So nothing is weakened: the
result really is W(2,k) > k^(k/100000), i.e. a SUPEREXPONENTIAL lower bound on 2-colour van der
Waerden numbers, whose core is an explicit cyclic AP-free 2-colouring of Z/NZ with N ≥ k^(k/100000).

## Dependency closure & escape-hatch scan (static)
- ProgressionColoring is self-contained: no `import OAI.*` outside the subtree. 115 files, ~14,837 lines.
- Scan of the whole subtree: **0 `sorry`, 0 `axiom`, 0 `opaque`, 0 `native_decide`.**

## Build / axioms / line-audit — NOT performed
Could not `lake build` / `#print axioms` (container disk at 98%, ~1.8 GB; Mathlib needs several GB).
I did NOT line-audit the cyclic construction (CyclicWitness/CyclicColoring/CyclicModel/
DigitProductBounds/…), which is where all the mathematical weight sits. Compilation, the exact axiom
footprint, and the correctness of the construction's counting are therefore UNCONFIRMED by me.

## Verdict
Statement faithful to Erdős #138 (OAI's `W` is the genuine van der Waerden number; the proved
`kthRoot_tendsto` is exactly W(2,k)^{1/k}→∞, though bridged to FC's `sorry` body only by annotation,
not by a formal `OAI.W = FC.monoAPNumber` lemma). Every load-bearing definition (`CyclicAvoids`, `W`,
the transfer target) is honest — I specifically checked for a weakened AP notion and found none.
Static closure clean (0 sorry/axiom/opaque, self-contained 115 files). The result is EXTRAORDINARY —
a superexponential lower bound on 2-colour van der Waerden numbers, far beyond prior known (~2^k)
bounds, resolving the open $500 problem if correct; FC attributes it to OpenAI [OAI26] and records it
solved. UNCONFIRMED by me: compilation, `#print axioms`, and the correctness of the ~115-file cyclic
construction. This is the review where an independent build + human read of the construction matters
most; I confirmed faithfulness and definitional honesty but not the mathematics.
