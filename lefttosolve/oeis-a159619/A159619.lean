import Mathlib

/-!
# A159619, corrected statement: a(n) = A026491(n+1) - 1 for n ≥ 1

The definitions below are copied verbatim from statements/oeis-a159619.lean in
lefttosolve2/open-math-agents; only `main` is changed (offset 2+n -> n+1).
-/

namespace OMA.S_oeis_a159619

/-- The number of 1's in the binary expansion of m. -/
def ones (m : ℕ) : ℕ := (Nat.digits 2 m).count 1

/-- A159619(n), n ≥ 1. -/
noncomputable def a : ℕ → ℕ
  | 0 => 0
  | 1 => 4
  | n + 2 => sInf {m : ℕ | a (n + 1) < m ∧ ones m % 2 = ones (n + 2) % 2}

/-- A_k: the first 2^k terms of the Thue-Morse sequence A001285. -/
def thueBlock : ℕ → List ℕ
  | 0 => [1]
  | k + 1 => thueBlock k ++ (thueBlock k).map (fun x => 3 - x)

/-- A001285(n), n ≥ 0. -/
def a001285 (n : ℕ) : ℕ := (thueBlock n).getD n 0

/-- A026491(n), n ≥ 0. -/
noncomputable def a026491 : ℕ → ℕ
  | 0 => 1
  | n + 1 => sInf {k : ℕ | a026491 n < k ∧ a001285 (k - 1) = a001285 n}

end OMA.S_oeis_a159619

namespace OMA.A159619Proof

open OMA.S_oeis_a159619

lemma sInf_eq_of {s : Set ℕ} {k : ℕ} (hk : k ∈ s) (ho : ∀ m < k, m ∉ s) : sInf s = k :=
  (Nat.sInf_le hk).antisymm (not_lt.mp fun lt => ho _ lt (Nat.sInf_mem ⟨k, hk⟩))

lemma ones_zero : ones 0 = 0 := by simp [ones]

lemma ones_double (m : ℕ) : ones (2 * m) = ones m := by
  rcases Nat.eq_zero_or_pos m with rfl | hm
  · simp
  · unfold ones
    rw [Nat.digits_def' (by norm_num) (by omega)]
    have h1 : 2 * m % 2 = 0 := by omega
    have h2 : 2 * m / 2 = m := by omega
    rw [h1, h2]
    simp

lemma ones_double_add_one (m : ℕ) : ones (2 * m + 1) = ones m + 1 := by
  unfold ones
  rw [Nat.digits_def' (by norm_num) (by omega)]
  have h1 : (2 * m + 1) % 2 = 1 := by omega
  have h2 : (2 * m + 1) / 2 = m := by omega
  rw [h1, h2]
  simp

lemma ones_pow_add (k : ℕ) : ∀ j, j < 2 ^ k → ones (2 ^ k + j) = ones j + 1 := by
  induction k with
  | zero =>
    intro j hj
    have : j = 0 := by simpa using hj
    subst this
    simp [ones]
  | succ k ih =>
    intro j hj
    obtain ⟨j', rfl | rfl⟩ := Nat.even_or_odd' j
    · have hj' : j' < 2 ^ k := by rw [pow_succ] at hj; omega
      have e : 2 ^ (k + 1) + 2 * j' = 2 * (2 ^ k + j') := by rw [pow_succ]; ring
      rw [e, ones_double, ones_double, ih j' hj']
    · have hj' : j' < 2 ^ k := by rw [pow_succ] at hj; omega
      have e : 2 ^ (k + 1) + (2 * j' + 1) = 2 * (2 ^ k + j') + 1 := by rw [pow_succ]; ring
      rw [e, ones_double_add_one, ones_double_add_one, ih j' hj']

/-- Thue–Morse value in A001285's 1/2 convention. -/
def T (i : ℕ) : ℕ := 1 + ones i % 2

lemma thueBlock_eq (k : ℕ) : thueBlock k = (List.range (2 ^ k)).map T := by
  induction k with
  | zero => simp [thueBlock, T, ones]
  | succ k ih =>
    rw [thueBlock, ih, pow_succ, mul_two, List.range_add, List.map_append, List.map_map,
      List.map_map]
    congr 1
    apply List.map_congr_left
    intro j hj
    have hj' : j < 2 ^ k := List.mem_range.mp hj
    simp only [Function.comp, T, ones_pow_add k j hj']
    omega

lemma a001285_eq (n : ℕ) : a001285 n = T n := by
  have hn : n < 2 ^ n := Nat.lt_two_pow_self
  rw [a001285, thueBlock_eq, List.getD_eq_getElem?_getD, List.getElem?_map,
    List.getElem?_range hn]
  rfl

lemma a001285_iff (m n : ℕ) : a001285 m = a001285 n ↔ ones m % 2 = ones n % 2 := by
  rw [a001285_eq, a001285_eq, T, T]
  omega

lemma a026491_zero : a026491 0 = 1 := by rw [a026491]

lemma a026491_one : a026491 1 = 4 := by
  rw [a026491, a026491_zero]
  apply sInf_eq_of
  · refine ⟨by norm_num, ?_⟩
    rw [a001285_iff]; decide
  · intro m hm ⟨h1, h2⟩
    rw [a001285_iff] at h2
    interval_cases m <;> simp_all [ones]

lemma a026491_two : a026491 2 = 5 := by
  rw [a026491, a026491_one]
  apply sInf_eq_of
  · refine ⟨by norm_num, ?_⟩
    rw [a001285_iff]; decide
  · intro m hm ⟨h1, _⟩
    omega

/-- The key identity: a(n) + 1 = A026491(n+1) for n ≥ 1. -/
lemma key (n : ℕ) (hn : 1 ≤ n) : a n + 1 = a026491 (n + 1) := by
  induction n, hn using Nat.le_induction with
  | base => rw [a026491_two]; rfl
  | succ n hn ih =>
    obtain ⟨n', rfl⟩ : ∃ n', n = n' + 1 := ⟨n - 1, by omega⟩
    -- the set defining a (n' + 2)
    set S : Set ℕ := {m : ℕ | a (n' + 1) < m ∧ ones m % 2 = ones (n' + 2) % 2} with hS
    have hne : S.Nonempty := by
      have c1 := ones_double (a (n' + 1) + 1)
      have c2 := ones_double_add_one (a (n' + 1) + 1)
      by_cases hp : ones (2 * (a (n' + 1) + 1)) % 2 = ones (n' + 2) % 2
      · exact ⟨2 * (a (n' + 1) + 1), by omega, hp⟩
      · exact ⟨2 * (a (n' + 1) + 1) + 1, by omega, by omega⟩
    have ha : a (n' + 2) = sInf S := by rw [a]
    have hmem : sInf S ∈ S := Nat.sInf_mem hne
    show a (n' + 2) + 1 = a026491 (n' + 2 + 1)
    rw [a026491, ← ih, ha]
    symm
    apply sInf_eq_of
    · refine ⟨by have := hmem.1; omega, ?_⟩
      rw [Nat.add_sub_cancel, a001285_iff]
      exact hmem.2
    · intro k hk ⟨h1, h2⟩
      have hk1 : k - 1 ∈ S := by
        refine ⟨by omega, ?_⟩
        rw [a001285_iff] at h2
        exact h2
      have := Nat.sInf_le hk1
      omega

/-- Corrected statement of the conjecture. -/
theorem main_corrected : ∀ n : ℕ, 1 ≤ n → (a n : ℤ) = (a026491 (n + 1) : ℤ) - 1 := by
  intro n hn
  have := key n hn
  omega

end OMA.A159619Proof
