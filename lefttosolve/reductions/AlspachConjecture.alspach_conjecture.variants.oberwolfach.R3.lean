import FormalConjectures.Wikipedia.AlspachConjecture

/-!
Reduction of the Oberwolfach problem by the shape of the 2-factor `F`: split off the two
families that are already solved for every odd order.

Credit: @FL1105

* H1 (known): `F` is uniform, i.e. all its cycles have the same length. For odd `n` this is
  solved with no exceptions: Alspach, Schellenberg, Stinson and Wagner, "The Oberwolfach problem
  and factors of uniform odd length cycles", J. Combin. Theory Ser. A 52 (1989) 20-43 (for odd
  `n` all cycle lengths are odd). The Hamiltonian case `F ≅ C_n` is the special case of one cycle.
* H2 (known): `F` has exactly two cycles. Solved by Traetta, "A complete solution to the two-table
  Oberwolfach problems", J. Combin. Theory Ser. A 120 (2013) 984-997; for odd `n` the only
  exception is `C_4 + C_5`.
* H3 (open core): `F` is not uniform and has a number of cycles other than two (so at least
  three). This is where the problem is still open for general `n`.

"Uniform" is stated as: every vertex reaches the same number of vertices. "Two cycles" is stated
as: `F` has exactly two connected components.
-/

namespace OMA.R_AlspachConjecture_alspach_conjecture_variants_oberwolfach_R3

open SimpleGraph

def H1 : Prop :=
  ∀ (n : ℕ), Odd n → 3 ≤ n →
    ∀ (F : SimpleGraph (Fin n)) [DecidableRel F.Adj], (∀ v, F.degree v = 2) →
      (∀ u v : Fin n, Nat.card {w // F.Reachable u w} = Nat.card {w // F.Reachable v w}) →
      ∃ D : Fin ((n - 1) / 2) → SimpleGraph (Fin n),
        (∀ i, Nonempty (D i ≃g F)) ∧
        ∀ u v, (completeGraph (Fin n)).Adj u v ↔ ∃! i, (D i).Adj u v

def H2 : Prop :=
  ∀ (n : ℕ), Odd n → 3 ≤ n →
    ∀ (F : SimpleGraph (Fin n)) [DecidableRel F.Adj], (∀ v, F.degree v = 2) →
      Nat.card F.ConnectedComponent = 2 →
      IsEmpty (F ≃g AlspachConjecture.oberwolfachException9) →
      ∃ D : Fin ((n - 1) / 2) → SimpleGraph (Fin n),
        (∀ i, Nonempty (D i ≃g F)) ∧
        ∀ u v, (completeGraph (Fin n)).Adj u v ↔ ∃! i, (D i).Adj u v

def H3 : Prop :=
  ∀ (n : ℕ), Odd n → 3 ≤ n →
    ∀ (F : SimpleGraph (Fin n)) [DecidableRel F.Adj], (∀ v, F.degree v = 2) →
      ¬ (∀ u v : Fin n, Nat.card {w // F.Reachable u w} = Nat.card {w // F.Reachable v w}) →
      Nat.card F.ConnectedComponent ≠ 2 →
      IsEmpty (F ≃g AlspachConjecture.oberwolfachException9) →
      IsEmpty (F ≃g AlspachConjecture.oberwolfachException11) →
      ∃ D : Fin ((n - 1) / 2) → SimpleGraph (Fin n),
        (∀ i, Nonempty (D i ≃g F)) ∧
        ∀ u v, (completeGraph (Fin n)).Adj u v ↔ ∃! i, (D i).Adj u v

theorem main : H1 → H2 → H3 →
    type_of% @AlspachConjecture.alspach_conjecture.variants.oberwolfach := by
  intro h1 h2 h3 n hn h3n F _ hdeg he9 he11
  by_cases hu : ∀ u v : Fin n, Nat.card {w // F.Reachable u w} = Nat.card {w // F.Reachable v w}
  · exact h1 n hn h3n F hdeg hu
  · by_cases hc : Nat.card F.ConnectedComponent = 2
    · exact h2 n hn h3n F hdeg hc he9
    · exact h3 n hn h3n F hdeg hu hc he9 he11

end OMA.R_AlspachConjecture_alspach_conjecture_variants_oberwolfach_R3
