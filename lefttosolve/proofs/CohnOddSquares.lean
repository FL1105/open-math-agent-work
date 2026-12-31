import Mathlib

open Nat

namespace CohnOdd

/-- Cassini in the form we need. -/
lemma cassini (j : ℕ) : ((fib j : ℤ) * fib (j + 2) - (fib (j + 1) : ℤ) ^ 2) = (-1) ^ (j + 1) := by
  induction j with
  | zero => simp
  | succ j ih =>
    have h2 : (fib (j + 2) : ℤ) = fib j + fib (j + 1) := by rw [fib_add_two]; push_cast; ring
    have h3 : (fib (j + 3) : ℤ) = fib (j + 1) + fib (j + 2) := by
      rw [show j + 3 = (j + 1) + 2 from rfl, fib_add_two]; push_cast; ring
    rw [show j + 1 + 2 = j + 3 from rfl, show j + 1 + 1 = j + 2 from rfl, h3]
    linear_combination (-1 : ℤ) * ih - (fib (j + 2) : ℤ) * h2

/-- `F_{2k} = F_k L_k` with `k = j + 1`, `L_k = F_j + F_{j+2}`. -/
lemma fib_double (j : ℕ) : (fib (2 * (j + 1)) : ℤ) = fib (j + 1) * (fib j + fib (j + 2)) := by
  have := fib_add j (j + 1)
  rw [show j + (j + 1) + 1 = 2 * (j + 1) by ring] at this
  rw [this]; push_cast; ring

lemma fib_double_succ (j : ℕ) (hj : Odd j) :
    (fib (2 * (j + 1) + 1) : ℤ) + 1 = fib (j + 2) * (fib j + fib (j + 2)) := by
  have h := fib_add (j + 1) (j + 1)
  rw [show j + 1 + (j + 1) + 1 = 2 * (j + 1) + 1 by ring, show j + 1 + 1 = j + 2 from rfl] at h
  have hc := cassini j
  rw [hj.add_one.neg_one_pow] at hc
  rw [h]; push_cast; linear_combination (-1 : ℤ) * hc

/-- `F_{n+2k} ≡ -F_n (mod L_k)` for even `k = j + 1`. -/
lemma shift (j : ℕ) (hj : Odd j) (n : ℕ) :
    (fib (n + 2 * (j + 1)) : ℤ) ≡ -fib n [ZMOD (fib j + fib (j + 2))] := by
  induction n using Nat.twoStepInduction with
  | zero =>
    rw [Int.modEq_iff_dvd]; simp only [zero_add, fib_zero, Nat.cast_zero, neg_zero, zero_sub]
    rw [fib_double]; exact (dvd_neg).2 (dvd_mul_left _ _)
  | one =>
    rw [Int.modEq_iff_dvd, show 1 + 2 * (j + 1) = 2 * (j + 1) + 1 by ring]
    have := fib_double_succ j hj
    simp only [fib_one, Nat.cast_one]
    exact ⟨-(fib (j + 2) : ℤ), by linear_combination -this⟩
  | more n h0 h1 =>
    have e1 : (fib (n + 2 + 2 * (j + 1)) : ℤ) = fib (n + 2 * (j + 1)) + fib (n + 1 + 2 * (j + 1)) := by
      rw [show n + 2 + 2 * (j + 1) = (n + 2 * (j + 1)) + 2 by ring, fib_add_two]; push_cast
      rw [show n + 2 * (j + 1) + 1 = n + 1 + 2 * (j + 1) by ring]
    have e2 : (fib (n + 2) : ℤ) = fib n + fib (n + 1) := by rw [fib_add_two]; push_cast; ring
    rw [e1, e2, neg_add]; exact h0.add h1

lemma shift_mul (j : ℕ) (hj : Odd j) (n t : ℕ) :
    (fib (n + 2 * (j + 1) * t) : ℤ) ≡ (-1) ^ t * fib n [ZMOD (fib j + fib (j + 2))] := by
  induction t with
  | zero => simp [Int.ModEq.refl]
  | succ t ih =>
    rw [show n + 2 * (j + 1) * (t + 1) = (n + 2 * (j + 1) * t) + 2 * (j + 1) by ring]
    refine (shift j hj _).trans ?_
    rw [pow_succ]
    have := ih.neg
    calc -(fib (n + 2 * (j + 1) * t) : ℤ) ≡ -((-1) ^ t * fib n) [ZMOD _] := this
      _ = (-1) ^ t * (-1) * fib n := by ring

lemma fib_mod_four_period (r q : ℕ) : fib (r + 6 * q) % 4 = fib r % 4 := by
  induction q with
  | zero => simp
  | succ q ih =>
    rw [← ih, show r + 6 * (q + 1) = (r + 6 * q) + 6 by ring]
    set m := r + 6 * q
    have h : fib (m + 6) = 8 * fib (m + 1) + 5 * fib m := by
      have := fib_add m 5
      rw [show m + 5 + 1 = m + 6 by ring] at this
      rw [this]; simp [fib_add_two]; ring
    rw [h]; omega

lemma fib_mod_five_period (r q : ℕ) : fib (r + 20 * q) % 5 = fib r % 5 := by
  induction q with
  | zero => simp
  | succ q ih =>
    rw [← ih, show r + 20 * (q + 1) = (r + 20 * q) + 20 by ring]
    set m := r + 20 * q
    have h : fib (m + 20) = 6765 * fib (m + 1) + 4181 * fib m := by
      have := fib_add m 19
      rw [show m + 19 + 1 = m + 20 by ring] at this
      rw [this]; norm_num [fib_add_two]; ring
    rw [h]; omega

lemma lucas_mod_four (j : ℕ) (hj : Odd j) (h3 : ¬ 3 ∣ j + 1) : (fib j + fib (j + 2)) % 4 = 3 := by
  obtain ⟨q, r, hr, rfl⟩ : ∃ q r, r < 6 ∧ j = r + 6 * q := ⟨j / 6, j % 6, Nat.mod_lt _ (by norm_num), by omega⟩
  rw [Nat.add_mod, fib_mod_four_period, show r + 6 * q + 2 = (r + 2) + 6 * q by ring, fib_mod_four_period]
  have hodd : r % 2 = 1 := by rcases hj with ⟨a, ha⟩; omega
  have h5 : r ≠ 5 := by rintro rfl; exact h3 ⟨2 * q + 2, by ring⟩
  interval_cases r <;> simp_all [fib_add_two]

lemma lucas_mod_five (j : ℕ) (hj : Odd j) : (fib j + fib (j + 2)) % 5 = 2 ∨ (fib j + fib (j + 2)) % 5 = 3 := by
  obtain ⟨q, r, hr, rfl⟩ : ∃ q r, r < 20 ∧ j = r + 20 * q := ⟨j / 20, j % 20, Nat.mod_lt _ (by norm_num), by omega⟩
  rw [Nat.add_mod, fib_mod_five_period, show r + 20 * q + 2 = (r + 2) + 20 * q by ring, fib_mod_five_period]
  have hodd : r % 2 = 1 := by rcases hj with ⟨a, ha⟩; omega
  interval_cases r <;> simp_all [fib_add_two]

lemma coprime_fib_lucas (j : ℕ) : Nat.Coprime (fib j) (fib j + fib (j + 2)) := by
  rw [show fib j + fib (j + 2) = fib (j + 1) + 2 * fib j by rw [fib_add_two]; ring]
  rw [Nat.coprime_add_mul_right_right]
  exact fib_coprime_fib_succ j

lemma odd_part_double (j : ℕ) :
    (fib (2 * j + 1) : ℤ) ≡ 5 * (fib j : ℤ) ^ 2 [ZMOD (fib j + fib (j + 2))] := by
  rw [Int.modEq_iff_dvd]
  have h1 := fib_two_mul_add_one j
  have h2 : (fib (j + 2) : ℤ) = fib j + fib (j + 1) := by rw [fib_add_two]; push_cast; ring
  refine ⟨(2 * fib j - fib (j + 1) : ℤ), ?_⟩
  rw [h1, h2]; push_cast; ring

/-- A number that is `≡ a` modulo `m` with `J(a | m) = -1` is not a square. -/
lemma not_sq_of_jacobi {N : ℕ} {a : ℤ} {m : ℕ} (h : (N : ℤ) ≡ a [ZMOD m]) (hJ : jacobiSym a m = -1)
    (x : ℕ) (hx : N = x ^ 2) : False := by
  have h1 : jacobiSym (N : ℤ) m = -1 := by rw [jacobiSym.mod_left' h]; exact hJ
  rw [hx, Nat.cast_pow, jacobiSym.pow_left] at h1
  nlinarith [sq_nonneg (jacobiSym (x : ℤ) m)]

/-- Cohn (1964), odd case: an odd-index Fibonacci number is a square only at index 1. -/
theorem fib_odd_sq (n x : ℕ) (hn : Odd n) (hx : n.fib = x ^ 2) : n = 1 := by
  by_contra hne
  have hn3 : 3 ≤ n := by rcases hn with ⟨a, rfl⟩; omega
  -- write (n ± 1)/2 = 3^e * k with 3 ∤ k; then k is even
  have key : ∀ m : ℕ, 0 < m → 2 ∣ m → ∃ e j : ℕ, Odd j ∧ ¬ 3 ∣ j + 1 ∧ m = 3 ^ e * (j + 1) := by
    intro m hm h2
    obtain ⟨e, k, hk3, rfl⟩ := Nat.exists_eq_pow_mul_and_not_dvd hm.ne' 3 (by norm_num)
    have hk2 : 2 ∣ k := (Nat.Coprime.dvd_of_dvd_mul_left
      (Nat.Coprime.pow_right e (by norm_num : Nat.Coprime 2 3)) h2)
    have hk0 : 0 < k := Nat.pos_of_ne_zero (by rintro rfl; simp at hm)
    refine ⟨e, k - 1, ?_, by rwa [Nat.sub_add_cancel hk0], by rw [Nat.sub_add_cancel hk0]⟩
    obtain ⟨c, rfl⟩ := hk2; exact ⟨c - 1, by omega⟩
  have hodd3 : ∀ e : ℕ, Odd (3 ^ e) := fun e => Odd.pow (by decide)
  rcases Nat.even_or_odd ((n - 1) / 2) with hev | hod
  · -- n ≡ 1 (mod 4): F_n ≡ -F_1 = -1 (mod L_k), and L_k ≡ 3 (mod 4)
    obtain ⟨e, j, hj, h3, hm⟩ := key ((n - 1) / 2) (by omega) (even_iff_two_dvd.mp hev)
    have hn' : n = 1 + 2 * (j + 1) * 3 ^ e := by
      have : n - 1 = 2 * ((n - 1) / 2) := by rcases hn with ⟨a, rfl⟩; omega
      rw [hm] at this; rw [show 1 + 2 * (j + 1) * 3 ^ e = 1 + 2 * (3 ^ e * (j + 1)) by ring]; omega
    have hc : (fib n : ℤ) ≡ -1 [ZMOD ((fib j + fib (j + 2) : ℕ) : ℤ)] := by
      have := shift_mul j hj 1 (3 ^ e)
      rw [← hn', (hodd3 e).neg_one_pow] at this; push_cast; simpa using this
    have h4 := lucas_mod_four j hj h3
    have hLodd : Odd (fib j + fib (j + 2)) := Nat.odd_iff.mpr (by omega)
    have hJ : jacobiSym (-1) (fib j + fib (j + 2)) = -1 := by
      rw [jacobiSym.at_neg_one hLodd, ZMod.χ₄_nat_three_mod_four h4]
    exact not_sq_of_jacobi hc hJ x hx
  · -- n ≡ 3 (mod 4): F_n ≡ F_{2k-1} ≡ 5 F_{k-1}^2 (mod L_k), and J(5 | L_k) = -1
    obtain ⟨e, j, hj, h3, hm⟩ := key ((n + 1) / 2) (by omega)
      (by rcases hod with ⟨a, ha⟩; rcases hn with ⟨b, hb⟩; exact ⟨(n + 1) / 4, by omega⟩)
    have hn' : n = (2 * j + 1) + 2 * (j + 1) * (3 ^ e - 1) := by
      have h1 : n + 1 = 2 * ((n + 1) / 2) := by rcases hn with ⟨a, rfl⟩; omega
      rw [hm] at h1
      have he : 1 ≤ 3 ^ e := Nat.one_le_pow _ _ (by norm_num)
      zify [he] at h1 ⊢; linarith
    have heven : Even (3 ^ e - 1) := by
      rcases hodd3 e with ⟨c, hc⟩; exact ⟨c, by omega⟩
    have hc : (fib n : ℤ) ≡ 5 * (fib j : ℤ) ^ 2 [ZMOD ((fib j + fib (j + 2) : ℕ) : ℤ)] := by
      have := shift_mul j hj (2 * j + 1) (3 ^ e - 1)
      rw [← hn', heven.neg_one_pow, one_mul] at this
      push_cast; exact this.trans (odd_part_double j)
    have h4 := lucas_mod_four j hj h3
    have hLodd : Odd (fib j + fib (j + 2)) := Nat.odd_iff.mpr (by omega)
    have hJ : jacobiSym (5 * (fib j : ℤ) ^ 2) (fib j + fib (j + 2)) = -1 := by
      rw [jacobiSym.mul_left, jacobiSym.sq_one' (by
        have := coprime_fib_lucas j
        rw [Int.gcd_natCast_natCast]; exact this), mul_one]
      have hr := jacobiSym.quadratic_reciprocity_one_mod_four (a := 5) (b := fib j + fib (j + 2))
        (by norm_num) hLodd
      rw [show ((5 : ℕ) : ℤ) = 5 by norm_num] at hr
      rw [hr, jacobiSym.mod_left]
      rcases lucas_mod_five j hj with h5 | h5
      · rw [show (((fib j + fib (j + 2) : ℕ) : ℤ) % ((5 : ℕ) : ℤ)) = 2 by omega]; norm_num
      · rw [show (((fib j + fib (j + 2) : ℕ) : ℤ) % ((5 : ℕ) : ℤ)) = 3 by omega]; norm_num
    exact not_sq_of_jacobi hc hJ x hx

end CohnOdd
