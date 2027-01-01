import FormalConjectures.GreensOpenProblems.«14»

/-! # W(3,3) = 9

Upper bound: all 512 colourings of `1..9` contain a monochromatic 3-term AP (kernel `decide`).
Lower bound: the colouring `RRBBRRBB` of `1..8` has none. -/

open Filter Set Topology

namespace Green14

/-- Does the list (read as a colouring of `1, …, 9`) contain a monochromatic 3-term AP? -/
def hasAP9 (l : List (Fin 2)) : Bool :=
  (List.range 9).any fun a => (List.range 9).any fun d =>
    decide (0 < d) && decide (a + 2 * d < 9) &&
      (l.getD a 0 == l.getD (a + d) 0) && (l.getD a 0 == l.getD (a + 2 * d) 0)

/-- Every 2-colouring of nine points has a monochromatic 3-term AP (512 cases). -/
lemma hasAP9_all : ∀ c0 c1 c2 c3 c4 c5 c6 c7 c8 : Fin 2,
    hasAP9 [c0, c1, c2, c3, c4, c5, c6, c7, c8] = true := by
  decide

/-- The colouring `RRBBRRBB` of `1, …, 8`. -/
def good (x : ℕ) : Fin 2 := if (x - 1) / 2 % 2 = 0 then 0 else 1

lemma good_no_ap' : ∀ a d : Fin 9, 1 ≤ a.val → 1 ≤ d.val → a.val + 2 * d.val ≤ 8 →
    ¬ (good a.val = good (a.val + d.val) ∧ good a.val = good (a.val + 2 * d.val)) := by
  decide

lemma good_no_ap (a : ℕ) (ha : a < 9) (d : ℕ) (hd : d < 9) : 1 ≤ a → 1 ≤ d → a + 2 * d ≤ 8 →
    ¬ (good a = good (a + d) ∧ good a = good (a + 2 * d)) :=
  good_no_ap' ⟨a, ha⟩ ⟨d, hd⟩

/-- A 3-term AP in `ℕ` contains `a, a + d, a + 2d` for some `d > 0`. -/
lemma ap3_mem {S : Set ℕ} (h : S.IsAPOfLength 3) :
    ∃ a d, 0 < d ∧ a ∈ S ∧ a + d ∈ S ∧ a + 2 * d ∈ S := by
  obtain ⟨a, d, hc, hS⟩ := h
  have mem : ∀ n : ℕ, n < 3 → a + n * d ∈ S := by
    intro n hn
    rw [hS]
    exact ⟨n, by exact_mod_cast hn, by simp⟩
  refine ⟨a, d, ?_, by simpa using mem 0 (by norm_num), by simpa using mem 1 (by norm_num),
    by simpa [mul_comm] using mem 2 (by norm_num)⟩
  rcases Nat.eq_zero_or_pos d with rfl | hd
  · exfalso
    have hSa : S = {a} := by
      rw [hS]
      ext x
      simp only [smul_zero, add_zero, Set.mem_ofPred_eq, Set.mem_singleton_iff]
      constructor
      · rintro ⟨n, _, rfl⟩; rfl
      · rintro rfl; exact ⟨0, by norm_num, rfl⟩
    rw [hSa] at hc
    simp at hc
  · exact hd

/-- Three points `x, x + d, x + 2d` of `Icc 1 N` form a 3-term AP. -/
lemma mk_ap (N x d : ℕ) (hd : 0 < d) (h1 : 1 ≤ x) (h2 : x + 2 * d ≤ N) :
    ∃ s : Finset (Icc 1 N), ({(s' : ℕ) | s' ∈ s}).IsAPOfLength 3 ∧
      ∀ y ∈ s, (y : ℕ) = x ∨ (y : ℕ) = x + d ∨ (y : ℕ) = x + 2 * d := by
  classical
  let p0 : Icc 1 N := ⟨x, by constructor <;> omega⟩
  let p1 : Icc 1 N := ⟨x + d, by constructor <;> omega⟩
  let p2 : Icc 1 N := ⟨x + 2 * d, by constructor <;> omega⟩
  refine ⟨{p0, p1, p2}, ?_, ?_⟩
  · have hset : {(s' : ℕ) | s' ∈ ({p0, p1, p2} : Finset (Icc 1 N))} =
        (({x, x + d, x + 2 * d} : Finset ℕ) : Set ℕ) := by
      ext y
      simp only [Set.mem_ofPred_eq, Finset.mem_insert, Finset.mem_singleton, Finset.coe_insert,
        Finset.coe_singleton, Set.mem_insert_iff, Set.mem_singleton_iff]
      constructor
      · rintro ⟨s', hs', rfl⟩
        rcases hs' with rfl | rfl | rfl <;> simp [p0, p1, p2]
      · rintro (rfl | rfl | rfl)
        · exact ⟨p0, Or.inl rfl, rfl⟩
        · exact ⟨p1, Or.inr (Or.inl rfl), rfl⟩
        · exact ⟨p2, Or.inr (Or.inr rfl), rfl⟩
    rw [hset]
    refine ⟨x, d, ?_, ?_⟩
    · rw [ENat.card_coe_set_eq, Set.encard_coe_eq_coe_finsetCard]
      rw [Finset.card_insert_of_notMem (by simp; omega),
        Finset.card_insert_of_notMem (by simp; omega), Finset.card_singleton]
      rfl
    · ext y
      simp only [Finset.coe_insert, Finset.coe_singleton, Set.mem_insert_iff,
        Set.mem_singleton_iff, Set.mem_ofPred_eq, smul_eq_mul]
      constructor
      · rintro (rfl | rfl | rfl)
        · exact ⟨0, by norm_num, by simp⟩
        · exact ⟨1, by norm_num, by simp⟩
        · exact ⟨2, by norm_num, by ring⟩
      · rintro ⟨n, hn, rfl⟩
        have hn' : n < 3 := by exact_mod_cast hn
        interval_cases n <;> simp [mul_comm]
  · intro y hy
    simp only [Finset.mem_insert, Finset.mem_singleton] at hy
    rcases hy with rfl | rfl | rfl <;> simp [p0, p1, p2]

lemma nine_mem : 9 ∈ mixedMonoAPGuaranteeSet 3 3 := by
  intro coloring
  classical
  let f : ℕ → Fin 2 := fun x => if h : x ∈ Icc 1 9 then coloring ⟨x, h⟩ else 0
  have hf : ∀ x (h : x ∈ Icc 1 9), f x = coloring ⟨x, h⟩ := fun x h => by simp only [f, dif_pos h]
  have key := hasAP9_all (f 1) (f 2) (f 3) (f 4) (f 5) (f 6) (f 7) (f 8) (f 9)
  simp only [hasAP9, List.any_eq_true, List.mem_range, Bool.and_eq_true, decide_eq_true_eq,
    beq_iff_eq] at key
  obtain ⟨a, ha, d, hd, ⟨⟨hd0, had⟩, e1⟩, e2⟩ := key
  obtain ⟨s, hs, hmem⟩ := mk_ap 9 (a + 1) d hd0 (by omega) (by omega)
  -- the three colours agree
  have g : ∀ i, i < 9 → [f 1, f 2, f 3, f 4, f 5, f 6, f 7, f 8, f 9].getD i 0 = f (i + 1) := by
    intro i hi
    interval_cases i <;> rfl
  rw [g a ha, g (a + d) (by omega)] at e1
  rw [g a ha, g (a + 2 * d) (by omega)] at e2
  have hcol : ∀ y ∈ s, coloring y = f (a + 1) := by
    intro y hy
    rw [← hf y y.2]
    rcases hmem y hy with h | h | h <;> rw [h]
    · rw [e1]; congr 1; omega
    · rw [e2]; congr 1; omega
  rcases Fin.exists_fin_two.mp ⟨f (a + 1), rfl⟩ with h0 | h1
  · exact Or.inl ⟨s, hs, fun y hy => (hcol y hy).trans h0⟩
  · exact Or.inr ⟨s, hs, fun y hy => (hcol y hy).trans h1⟩

lemma lt_nine_not_mem (N : ℕ) (hN : N < 9) : N ∉ mixedMonoAPGuaranteeSet 3 3 := by
  intro hmem
  have hno : ∀ (s : Finset (Icc 1 N)) (c : Fin 2), ({(s' : ℕ) | s' ∈ s}).IsAPOfLength 3 →
      ¬ ∀ x ∈ s, good (x : ℕ) = c := by
    intro s c hs hall
    obtain ⟨a, d, hd, ha, had, ha2d⟩ := ap3_mem hs
    obtain ⟨x0, hx0, rfl⟩ := ha
    obtain ⟨x1, hx1, e1⟩ := had
    obtain ⟨x2, hx2, e2⟩ := ha2d
    have b0 := x0.2; have b2 := x2.2
    simp only [Set.mem_Icc] at b0 b2
    apply good_no_ap x0 (by omega) d (by omega) b0.1 hd (by omega)
    refine ⟨?_, ?_⟩
    · rw [hall x0 hx0, ← e1, hall x1 hx1]
    · rw [hall x0 hx0, ← e2, hall x2 hx2]
  rcases hmem (fun x => good x) with ⟨s, hs, h⟩ | ⟨s, hs, h⟩
  · exact hno s 0 hs h
  · exact hno s 1 hs h

-- Prove exactly the statement of Green14.W_3_3; do not change it.
theorem solution : W 3 3 = 9 := by
  apply le_antisymm (Nat.sInf_le nine_mem)
  refine le_csInf ⟨9, nine_mem⟩ fun N hN => ?_
  by_contra h
  exact lt_nine_not_mem N (by omega) hN

end Green14
