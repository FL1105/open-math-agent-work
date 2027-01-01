import FormalConjectures.GreensOpenProblems.«14»

/-! # W(3,6) = 32

Upper bound: a pruned search builds, point by point, every colouring of `1..k` with no colour-0
3-term AP and no colour-1 6-term AP; the layer at depth 32 is empty (kernel `decide`), and
`maskOf_mem_layer` shows every such colouring of `1..32` would have to appear in it.
Lower bound: an explicit colouring of `1..31` with neither kind of AP. -/

open Filter Set Topology

namespace Green14
/- ### Generic machinery for `W 3 r` (colour 0 = `false`, colour 1 = `true`). -/

/-- Bit `k - 1` of `mask` (the newest point `k`) closes no colour-0 3-AP and no colour-1 `r`-AP.
Bit `j` of `mask` is the colour of the point `j + 1`. -/
def bitOK (r k mask : ℕ) : Bool :=
  (List.range k).all fun d =>
    d == 0 ||
    ((!(decide (2 * d ≤ k - 1) && !mask.testBit (k - 1) && !mask.testBit (k - 1 - d) &&
        !mask.testBit (k - 1 - 2 * d))) &&
     (!(decide ((r - 1) * d ≤ k - 1) && (List.range r).all fun i => mask.testBit (k - 1 - i * d))))

/-- Bitmasks of all colourings of `1..k` with no colour-0 3-AP and no colour-1 `r`-AP. -/
def layer (r : ℕ) : ℕ → List ℕ
  | 0 => [0]
  | k + 1 => (layer r k).flatMap fun m => ([m, m + 2 ^ k]).filter (bitOK r (k + 1))

/-- The colouring `c` restricted to `1..k`, as a bitmask. -/
def maskOf (c : ℕ → Bool) : ℕ → ℕ
  | 0 => 0
  | k + 1 => maskOf c k + (if c (k + 1) then 2 ^ k else 0)

lemma maskOf_lt (c : ℕ → Bool) : ∀ k, maskOf c k < 2 ^ k
  | 0 => by simp [maskOf]
  | k + 1 => by
    have := maskOf_lt c k
    simp only [maskOf, pow_succ]
    split <;> omega

lemma testBit_maskOf (c : ℕ → Bool) : ∀ k j, j < k → (maskOf c k).testBit j = c (j + 1)
  | 0, j, h => by omega
  | k + 1, j, h => by
    have hlt := maskOf_lt c k
    simp only [maskOf]
    rcases Nat.lt_or_ge j k with hj | hj
    · rw [← testBit_maskOf c k j hj]
      split
      · rw [Nat.add_comm, Nat.testBit_two_pow_add_gt hj]
      · rw [Nat.add_zero]
    · have hjk : j = k := by omega
      subst hjk
      split
      · rename_i hc
        rw [Nat.add_comm, Nat.testBit_two_pow_add_eq, Nat.testBit_lt_two_pow hlt, hc]
        rfl
      · rename_i hc
        rw [Nat.add_zero, Nat.testBit_lt_two_pow hlt]
        simpa using hc

/-- `c` has no colour-0 3-AP and no colour-1 `r`-AP inside `1..N`. -/
def NoMono (r N : ℕ) (c : ℕ → Bool) : Prop :=
  (∀ a d, 1 ≤ a → 1 ≤ d → a + 2 * d ≤ N → ¬ (c a = false ∧ c (a + d) = false ∧ c (a + 2 * d) = false)) ∧
  (∀ a d, 1 ≤ a → 1 ≤ d → a + (r - 1) * d ≤ N → ¬ ∀ i < r, c (a + i * d) = true)

lemma bitOK_maskOf {r N : ℕ} (hr : 1 ≤ r) {c : ℕ → Bool} (hc : NoMono r N c) {k : ℕ} (hk : k + 1 ≤ N) :
    bitOK r (k + 1) (maskOf c (k + 1)) = true := by
  unfold bitOK
  simp only [List.all_eq_true, List.mem_range, Bool.or_eq_true, beq_iff_eq, Bool.and_eq_true,
    Bool.not_eq_true', Bool.and_eq_false_iff, decide_eq_false_iff_not, not_le]
  intro d hd
  rcases Nat.eq_zero_or_pos d with h0 | hdpos
  · exact Or.inl h0
  right
  have e : k + 1 - 1 = k := by omega
  rw [e]
  refine ⟨?_, ?_⟩
  · by_cases h2 : 2 * d ≤ k
    · have key := hc.1 (k + 1 - 2 * d) d (by omega) hdpos (by omega)
      have e1 : k + 1 - 2 * d + d = k - d + 1 := by omega
      have e2 : k + 1 - 2 * d = k - 2 * d + 1 := by omega
      have e3 : k + 1 - 2 * d + 2 * d = k + 1 := by omega
      rw [e1, e3, e2] at key
      rw [testBit_maskOf c _ k (by omega), testBit_maskOf c _ (k - d) (by omega),
        testBit_maskOf c _ (k - 2 * d) (by omega)]
      cases hA : c (k + 1) <;> cases hB : c (k - d + 1) <;> cases hC : c (k - 2 * d + 1) <;>
        simp_all
    · first | (left; left; left; omega) | (left; left; omega) | (left; omega) | omega
  · by_cases h2 : (r - 1) * d ≤ k
    · right
      simp only [List.all_eq_false, List.mem_range, Bool.not_eq_true]
      by_contra hcon
      push_neg at hcon
      apply hc.2 (k + 1 - (r - 1) * d) d (by omega) hdpos (by omega)
      intro i hi
      have hj := hcon (r - 1 - i) (by omega)
      have hlt : (r - 1 - i) * d ≤ (r - 1) * d := Nat.mul_le_mul_right d (by omega)
      rw [testBit_maskOf c _ _ (by omega)] at hj
      have e : k - (r - 1 - i) * d + 1 = k + 1 - (r - 1) * d + i * d := by
        have : (r - 1 - i) * d + i * d = (r - 1) * d := by
          rw [← Nat.add_mul]; congr 1; omega
        omega
      rw [e] at hj
      cases h : c (k + 1 - (r - 1) * d + i * d) <;> simp_all
    · left; omega

lemma maskOf_mem_layer {r N : ℕ} (hr : 1 ≤ r) {c : ℕ → Bool} (hc : NoMono r N c) :
    ∀ k, k ≤ N → maskOf c k ∈ layer r k
  | 0, _ => by simp [maskOf, layer]
  | k + 1, hk => by
    simp only [layer, List.mem_flatMap]
    refine ⟨maskOf c k, maskOf_mem_layer hr hc k (by omega), ?_⟩
    rw [List.mem_filter]
    refine ⟨?_, bitOK_maskOf hr hc hk⟩
    simp only [maskOf]
    cases c (k + 1) <;> simp

/-- If the search comes back empty at depth `N`, every colouring has a monochromatic AP. -/
lemma not_noMono {r N : ℕ} (hr : 1 ≤ r) (hN : layer r N = []) (c : ℕ → Bool) : ¬ NoMono r N c := by
  intro hc
  have := maskOf_mem_layer hr hc N le_rfl
  rw [hN] at this
  simp at this

/-- A set that is an AP of length `L ≥ 2` contains `a + i * d` for all `i < L`, with `d > 0`. -/
lemma ap_mem {S : Set ℕ} {L : ℕ} (hL : 2 ≤ L) (h : S.IsAPOfLength (L : ℕ∞)) :
    ∃ a d, 0 < d ∧ ∀ i < L, a + i * d ∈ S := by
  obtain ⟨a, d, hc, hS⟩ := h
  refine ⟨a, d, ?_, fun i hi => ?_⟩
  · rcases Nat.eq_zero_or_pos d with rfl | hd
    · exfalso
      have hSa : S = {a} := by
        rw [hS]; ext x
        simp only [smul_zero, add_zero, Set.mem_ofPred_eq, Set.mem_singleton_iff]
        constructor
        · rintro ⟨n, _, rfl⟩; rfl
        · rintro rfl; exact ⟨0, by exact_mod_cast (by omega : 0 < L), rfl⟩
      rw [hSa] at hc
      simp at hc
      have : (L : ℕ∞) = 1 := hc.symm
      norm_cast at this
      omega
    · exact hd
  · rw [hS]
    exact ⟨i, by exact_mod_cast hi, by simp⟩

/-- The points `x + i * d`, `i < L`, of `Icc 1 N` form an AP of length `L`. -/
lemma mk_ap (N x d L : ℕ) (hd : 0 < d) (h1 : 1 ≤ x) (hL : 1 ≤ L) (h2 : x + (L - 1) * d ≤ N) :
    ∃ s : Finset (Set.Icc 1 N), ({(s' : ℕ) | s' ∈ s}).IsAPOfLength (L : ℕ∞) ∧
      ∀ y ∈ s, ∃ i < L, (y : ℕ) = x + i * d := by
  classical
  have hin : ∀ i < L, x + i * d ∈ Set.Icc 1 N := by
    intro i hi
    have : i * d ≤ (L - 1) * d := Nat.mul_le_mul_right d (by omega)
    constructor <;> omega
  let s : Finset (Set.Icc 1 N) := Finset.univ.filter fun y => ∃ i < L, (y : ℕ) = x + i * d
  have hs_mem : ∀ y, y ∈ s ↔ ∃ i < L, (y : ℕ) = x + i * d := fun y => by simp [s]
  refine ⟨s, ?_, fun y hy => (hs_mem y).1 hy⟩
  · have hset : {(s' : ℕ) | s' ∈ s} = (((Finset.range L).image fun i => x + i * d) : Set ℕ) := by
      ext v
      rw [Finset.coe_image, Set.mem_image]
      constructor
      · rintro ⟨s', hs', rfl⟩
        obtain ⟨i, hi, he⟩ := (hs_mem s').1 hs'
        exact ⟨i, by simpa using hi, he.symm⟩
      · rintro ⟨i, hi, rfl⟩
        have hi' : i < L := by simpa using hi
        exact ⟨⟨x + i * d, hin i hi'⟩, (hs_mem _).2 ⟨i, hi', rfl⟩, rfl⟩
    rw [hset]
    have inj : Function.Injective fun i => x + i * d := by
      intro i j hij
      simp only at hij
      exact Nat.eq_of_mul_eq_mul_right hd (by omega)
    refine ⟨x, d, ?_, ?_⟩
    · rw [ENat.card_coe_set_eq, Set.encard_coe_eq_coe_finsetCard,
        Finset.card_image_of_injective _ inj, Finset.card_range]
    · ext y
      simp only [Finset.coe_image, Finset.coe_range, Set.mem_image, Set.mem_Iio,
        Set.mem_ofPred_eq, smul_eq_mul]
      constructor
      · rintro ⟨i, hi, rfl⟩; exact ⟨i, by exact_mod_cast hi, rfl⟩
      · rintro ⟨i, hi, rfl⟩; exact ⟨i, by exact_mod_cast hi, rfl⟩


lemma fin2_of_ne_one : ∀ z : Fin 2, z ≠ 1 → z = 0 := by decide

/-- Bounded Boolean check that `w` has no colour-0 3-AP in `1..M`. -/
def checkRed (M : ℕ) (w : ℕ → Bool) : Bool :=
  (List.range (M + 1)).all fun a => (List.range (M + 1)).all fun d =>
    !(decide (1 ≤ a) && decide (1 ≤ d) && decide (a + 2 * d ≤ M) && !w a && !w (a + d) &&
      !w (a + 2 * d))

/-- Bounded Boolean check that `w` has no colour-1 `r`-AP in `1..M`. -/
def checkBlue (r M : ℕ) (w : ℕ → Bool) : Bool :=
  (List.range (M + 1)).all fun a => (List.range (M + 1)).all fun d =>
    !(decide (1 ≤ a) && decide (1 ≤ d) && decide (a + (r - 1) * d ≤ M) &&
      (List.range r).all fun i => w (a + i * d))

lemma noMono_of_check {r M : ℕ} (hr : 2 ≤ r) {w : ℕ → Bool} (h1 : checkRed M w = true)
    (h2 : checkBlue r M w = true) : NoMono r M w := by
  simp only [checkRed, checkBlue, List.all_eq_true, List.mem_range, Bool.not_eq_true',
    Bool.and_eq_false_iff, decide_eq_false_iff_not, not_le] at h1 h2
  refine ⟨fun a d ha hd had hcon => ?_, fun a d ha hd had hcon => ?_⟩
  · rcases h1 a (by omega) d (by omega) with ((((h | h) | h) | h) | h) | h
    all_goals first | omega | simp_all
  · have hd' : d ≤ (r - 1) * d := Nat.le_mul_of_pos_left d (by omega)
    rcases h2 a (by omega) d (by omega) with ((h | h) | h) | h
    · omega
    · omega
    · omega
    · simp only [List.all_eq_false, List.mem_range] at h
      obtain ⟨i, hi, hw⟩ := h
      simp_all

lemma upper {r N : ℕ} (hr : 2 ≤ r) (hN : layer r N = []) : N ∈ mixedMonoAPGuaranteeSet 3 r := by
  intro coloring
  classical
  by_contra hne
  rw [not_or] at hne
  obtain ⟨hl, hr'⟩ := hne
  let c : ℕ → Bool := fun x => if h : x ∈ Set.Icc 1 N then decide (coloring ⟨x, h⟩ = 1) else false
  have hc : ∀ y : Set.Icc 1 N, c y = decide (coloring y = 1) := fun y => by simp only [c, dif_pos y.2, Subtype.coe_eta]
  apply not_noMono (by omega : 1 ≤ r) hN c
  refine ⟨fun a d ha hd had hcon => ?_, fun a d ha hd had hcon => ?_⟩
  · obtain ⟨s, hs, hmem⟩ := mk_ap N a d 3 hd ha (by norm_num) (by omega)
    apply hl
    refine ⟨s, hs, fun y hy => ?_⟩
    obtain ⟨i, hi, hy'⟩ := hmem y hy
    have : c y = false := by
      rw [hy']
      interval_cases i <;> simp_all
    rw [hc] at this
    exact fin2_of_ne_one _ (by simpa using this)
  · obtain ⟨s, hs, hmem⟩ := mk_ap N a d r hd ha (by omega) had
    apply hr'
    refine ⟨s, hs, fun y hy => ?_⟩
    obtain ⟨i, hi, hy'⟩ := hmem y hy
    have : c y = true := by rw [hy']; exact hcon i hi
    rw [hc] at this
    simpa using this

lemma lower {r N : ℕ} (hr : 2 ≤ r) {w : ℕ → Bool} (hw : NoMono r (N - 1) w) :
    ∀ N' < N, N' ∉ mixedMonoAPGuaranteeSet 3 r := by
  intro N' hN' hmem
  classical
  rcases hmem (fun x => if w x then 1 else 0) with ⟨s, hs, h⟩ | ⟨s, hs, h⟩
  · obtain ⟨a, d, hd, hmem⟩ := ap_mem (le_refl _ |>.trans' (by norm_num)) hs
    have get : ∀ i < 3, 1 ≤ a + i * d ∧ a + i * d ≤ N' ∧ w (a + i * d) = false := by
      intro i hi
      obtain ⟨y, hy, hyv⟩ := hmem i hi
      have hb := y.2
      simp only [Set.mem_Icc] at hb
      have := h y hy
      rw [← hyv]
      refine ⟨hb.1, hb.2, ?_⟩
      cases hwy : w y <;> simp_all
    obtain ⟨h0a, _, h0⟩ := get 0 (by norm_num)
    obtain ⟨_, _, h1⟩ := get 1 (by norm_num)
    obtain ⟨_, h2b, h2⟩ := get 2 (by norm_num)
    simp only [zero_mul, add_zero, one_mul] at h0a h0 h1
    exact hw.1 a d h0a hd (by omega) ⟨h0, h1, h2⟩
  · obtain ⟨a, d, hd, hmem⟩ := ap_mem hr hs
    have get : ∀ i < r, 1 ≤ a + i * d ∧ a + i * d ≤ N' ∧ w (a + i * d) = true := by
      intro i hi
      obtain ⟨y, hy, hyv⟩ := hmem i hi
      have hb := y.2
      simp only [Set.mem_Icc] at hb
      have := h y hy
      rw [← hyv]
      refine ⟨hb.1, hb.2, ?_⟩
      cases hwy : w y <;> simp_all
    obtain ⟨h0a, _, _⟩ := get 0 (by omega)
    obtain ⟨_, hlast, _⟩ := get (r - 1) (by omega)
    simp only [zero_mul, add_zero] at h0a
    exact hw.2 a d h0a hd (by omega) fun i hi => (get i hi).2.2

theorem W_eq {r N : ℕ} (hr : 2 ≤ r) (hlayer : layer r N = []) {w : ℕ → Bool}
    (hred : checkRed (N - 1) w = true) (hblue : checkBlue r (N - 1) w = true) : W 3 r = N := by
  have hup := upper hr hlayer
  apply le_antisymm (Nat.sInf_le hup)
  refine le_csInf ⟨N, hup⟩ fun N' hN' => ?_
  by_contra h
  exact lower hr (noMono_of_check hr hred hblue) N' (by omega) hN'

/-- A colouring of `1..31` with no colour-0 3-AP and no colour-1 6-AP. -/
def witness6 (x : ℕ) : Bool := ([false, false, true, true, true, true, false, true, false, true, true, true, true, false, false, true, true, false, true, true, true, true, true, false, false, true, true, true, true, true, false] : List Bool).getD (x - 1) false

set_option maxHeartbeats 0 in
-- Prove exactly the statement of Green14.W_3_6; do not change it.
theorem solution : W 3 6 = 32 :=
  W_eq (by norm_num) (by decide +kernel) (w := witness6) (by decide +kernel) (by decide +kernel)

end Green14
