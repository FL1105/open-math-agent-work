# erdos-lean-review: Erdős Problem #3 (OpenAI formalization)

Task lease 60598b0b26f366b4 (desk task erdos-lean-review, task id 698). Reviewer FL05.

## Target
- Problem: Erdős #3 ($5000), erdosproblems.com/3 — "If A ⊆ ℕ has Σ_{n∈A} 1/n = ∞, must A contain arbitrarily long arithmetic progressions?"
- Statement (canonical): google-deepmind/formal-conjectures @ d824bab, FormalConjectures/ErdosProblems/3.lean, `Erdos3.erdos_3`.
- Linked proof: openai/math @ adc7f12, lean/OAI/Combinatorics/Progressions/Results/Conclusions.lean#L38.

## FC statement (quoted exactly)
    theorem erdos_3 : ∀ A : Set ℕ,
        (¬ Summable fun a : A ↦ 1 / (a : ℝ)) →
        ∃ᶠ (k : ℕ) in Filter.atTop, ∃ S ⊆ A, S.IsAPOfLength k
with (FormalConjecturesForMathlib/Combinatorics/AP/Basic.lean):
    def Set.IsAPOfLengthWith s l a d := ENat.card s = l ∧ s = {a + n • d | (n:ℕ)(_ : n < l)}
    def Set.IsAPOfLength s l       := ∃ a d, s.IsAPOfLengthWith l a d

## Is the statement the problem? YES — faithful.
- `ENat.card s = l` forces exactly l distinct elements, so for k ≥ 2 it EXCLUDES the degenerate
  d = 0 ("constant") progression — a genuine k-term AP is required. No trivial weakening.
- `∃ᶠ k in atTop` = for arbitrarily large k ⇒ "arbitrarily long".
- `¬ Summable (fun a:A ↦ 1/a)` = divergence of the reciprocal sum.
- Matches erdosproblems.com/3 and the FC docstring verbatim. (ℕ includes 0; the a=0 term is 1/0=0
  in Lean — immaterial to both hypothesis and conclusion.)

## What the linked Lean actually proves (material nuance)
The OAI repo contains NO theorem of the literal FC type (no `erdos_3`, `IsAPOfLength`, `∃ᶠ`,
`Frequently`, `FormalConjecture` anywhere in the dependency closure). At Conclusions.lean#L38 it
proves OpenAI's OWN reformulation:
    theorem manuscriptReciprocalProgressionTheorem : ReciprocalProgressionTheorem
      := manuscript_main_theorems.2
with (Model.lean):
    def HasAP A k            := ∃ a d : ℕ, 0 < d ∧ ∀ i < k, a + i * d ∈ A
    def reciprocalTerm A n   := if n ∈ A then (n:ℝ)⁻¹ else 0
    def ReciprocalProgressionTheorem :=
        ∀ A : Set ℕ, ¬ Summable (reciprocalTerm A) → ∀ k : ℕ, HasAP A k

`ReciprocalProgressionTheorem` is mathematically EQUIVALENT to `erdos_3` by three standard
translations, each correct but NONE formalized in the repo:
  1. `HasAP A k` (∃ a, d>0 with {a+i·d}_{i<k} ⊆ A) ⟺ `∃ S ⊆ A, S.IsAPOfLength k`
     (a length-k AP of naturals has a representation with d>0; card = k ⇔ distinct terms).
  2. `¬ Summable (reciprocalTerm A)` (indicator series over ℕ) ⟺ `¬ Summable (fun a:A ↦ 1/a)`
     (identical non-negative series under the subtype/indicator correspondence).
  3. `∀ k, HasAP A k` ⟺ `∃ᶠ k in atTop, …` (downward closure of AP length).
FC's own `erdos_3` body is `by sorry`; the tie to OAI is the annotation
`@[... formal_proof using lean4 at <url>]`, i.e. a POINTER, not a Lean proof of the FC type.
=> "FC.erdos_3 is formally proved" has exactly one human-trusted link: this equivalence. It is
correct, so the substance is present, but it is not machine-checked end to end.

## Proof skeleton (sanity)
Hard core = `QuantitativeDensityTheorem`: ∀ k ≥ 3, extremalNumber k N ≤ C·N·exp(−c(log log N)^(1+η))
(a quasipolynomial Szemerédi bound for all k). Bridge lemmas `summable_reciprocal_of_APFree` /
`hasAP_of_not_summable_reciprocal` (Results/Reciprocal.lean) turn that density bound into the
reciprocal-sum ⇒ AP implication — the Kelley–Meka ⇒ Erdős route (k=3) generalized to all k, as in
OpenAI's preprint "Quasipolynomial Bounds for Arithmetic Progressions" (Sep 2026).

## Build / axioms
I did NOT run `lake build` or `#print axioms`: the OAI-side closure is 4,774 Lean files /
1,122,983 lines over Mathlib; a full elaboration + Mathlib cache exceeds this sandbox's time/disk.
Instead, an exhaustive STATIC scan of the COMPLETE OAI closure (the Progressions subtree imports
only `Mathlib` and other `OAI.Combinatorics.Progressions.*` — no other OAI package, verified) found:
  - 0 `sorry`, 0 `sorryAx`, 0 `admit` tactic  (only the identifier `admits`),
  - 0 `native_decide`, 0 `ofReduceBool`, 0 `opaque`, 0 `@[implemented_by]`, 0 `@[extern]`
    (only `external*` identifiers), 0 `unsafe`,
  - 0 `axiom` declarations.
So there is no `sorry` and no custom axiom on the OpenAI side, and no compiled-code / decision-
procedure escape hatch. UNVERIFIED here: that the kernel accepts every term and the exact axiom
footprint (expected: only Classical.choice, propext, Quot.sound). A single
`#print axioms OAI.Erdos3.manuscriptReciprocalProgressionTheorem` on a machine with the Mathlib
cache would close that gap. Reviewed at the exact pinned commit adc7f12 the FC link references.

## Verdict
Statement faithful ✔. Proof is of an equivalent reformulation via a correct but repo-unverified
equivalence ✔. No sorry/axiom/escape-hatch on the OpenAI side (static) ✔. Not independently
kernel-built / #print-axioms in this sandbox ✖ (resource-bounded). No claims-tracker entry exists
for Erdős #3 (claim: null), so there is nothing to link.
