import FormalConjectures.GreensOpenProblems.«14»

/-! # W(3,6) = 32

Upper bound: a pruned search builds, point by point, the bitmask of every colouring of `1..k`
with no colour-0 3-term AP and no colour-1 6-term AP; `maskOf_mem_layer` shows every such
colouring of `1..32` would appear in the layer at depth 32. That layer is shown empty by kernel
`decide`: the layer at depth 12 is computed explicitly (490 colourings) and split into
6 chunks, each checked in its own theorem so the kernel's memory is released in between.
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

/-- One search step: extend every colouring of `1..k` by point `k + 1`. -/
def step (r k : ℕ) (L : List ℕ) : List ℕ :=
  L.flatMap fun m => ([m, m + 2 ^ k]).filter (bitOK r (k + 1))

/-- `n` search steps starting at depth `k`. -/
def stepN (r : ℕ) : ℕ → ℕ → List ℕ → List ℕ
  | _, 0, L => L
  | k, n + 1, L => stepN r (k + 1) n (step r k L)

lemma layer_add (r : ℕ) : ∀ n k, layer r (k + n) = stepN r k n (layer r k)
  | 0, _ => rfl
  | n + 1, k => by
    rw [show k + (n + 1) = (k + 1) + n by omega, layer_add r n (k + 1)]
    rfl

lemma stepN_append (r : ℕ) : ∀ n k (A B : List ℕ), stepN r k n (A ++ B) = stepN r k n A ++ stepN r k n B
  | 0, _, _, _ => rfl
  | n + 1, k, A, B => by
    simp only [stepN, step, List.flatMap_append]
    exact stepN_append r n (k + 1) _ _

lemma stepN_nil (r : ℕ) : ∀ n k, stepN r k n [] = []
  | 0, _ => rfl
  | n + 1, k => stepN_nil r n (k + 1)

lemma stepN_split {r k n : ℕ} (L : List ℕ) (B : ℕ) (hA : stepN r k n (L.take B) = [])
    (hB : stepN r k n (L.drop B) = []) : stepN r k n L = [] := by
  rw [← List.take_append_drop B L, stepN_append, hA, hB]
  rfl

/-- The 490 colourings of `1..12` that survive the search. -/
def L12 : List ℕ := [2532, 1508, 3556, 996, 3044, 2676, 3700, 2420, 3444, 2932, 3956, 1268, 3316, 756, 2804, 1780, 3828, 2548, 1524, 3572, 1996, 2476, 3500, 2988, 4012, 2540, 1516, 3564, 1004, 3052, 3740, 3996, 3676, 1884, 3932, 3804, 2012, 2364, 3388, 2876, 3900, 3260, 3772, 2492, 3516, 3004, 4028, 636, 2684, 1660, 3708, 2428, 3452, 892, 2940, 1916, 3964, 1490, 3538, 2002, 2674, 3698, 2418, 3442, 2930, 3954, 1266, 3314, 754, 2802, 1778, 3826, 2546, 1522, 3570, 1434, 3482, 1946, 3994, 1882, 3930, 1498, 3546, 2010, 3386, 1850, 3898, 1210, 3258, 1722, 1466, 3514, 1978, 634, 2682, 1658, 3706, 2426, 3450, 890, 2938, 1914, 3962, 1274, 3322, 762, 1786, 3430, 3942, 2534, 1510, 3558, 998, 3046, 3286, 3798, 1494, 3542, 2006, 2678, 3702, 2422, 3446, 2934, 3958, 1270, 3318, 758, 2806, 1782, 3830, 2550, 1526, 3574, 1870, 3918, 1486, 3534, 1998, 3374, 1838, 3886, 2478, 1454, 3502, 942, 1966, 3438, 1902, 3950, 2542, 1518, 3566, 1006, 3230, 3742, 1438, 3486, 1950, 3998, 3678, 1886, 3934, 3294, 3806, 1502, 3550, 2014, 2366, 3390, 830, 2878, 1854, 3902, 1214, 3262, 1726, 2494, 1470, 3518, 958, 1982, 969, 3017, 1993, 1257, 3305, 745, 2793, 1769, 3817, 2537, 1513, 3561, 1001, 3049, 3993, 857, 2905, 1881, 3929, 985, 3033, 2009, 3385, 3897, 3257, 3769, 3513, 4025, 633, 2681, 1657, 3705, 2425, 3449, 889, 2937, 1913, 3961, 1273, 3321, 761, 2809, 1785, 3833, 2981, 4005, 1253, 3301, 741, 2789, 1765, 3813, 2533, 1509, 3557, 997, 3045, 2869, 3893, 3765, 2997, 4021, 2677, 3701, 2421, 2933, 1269, 3317, 757, 2805, 1781, 3829, 2549, 2765, 3789, 973, 3021, 1997, 2477, 3501, 2989, 4013, 1261, 3309, 749, 2797, 1773, 3821, 2541, 1517, 3565, 1005, 3053, 3741, 2973, 3997, 2653, 3677, 861, 2909, 2781, 3805, 989, 3037, 2365, 3389, 2877, 3901, 3261, 3773, 2493, 3517, 3005, 4029, 637, 2685, 1661, 3709, 2429, 893, 2941, 1939, 3987, 2515, 1491, 3539, 979, 3027, 2003, 3891, 1715, 3763, 1971, 4019, 2675, 3699, 2419, 3443, 2931, 3955, 1267, 3315, 755, 2803, 1779, 3827, 2547, 1523, 3571, 1867, 3915, 2507, 1483, 3531, 971, 3019, 1995, 1643, 3691, 3435, 1899, 3947, 1259, 3307, 747, 1771, 2539, 1515, 3563, 1003, 1435, 3483, 1947, 3995, 859, 2907, 1883, 3931, 2523, 1499, 3547, 987, 3035, 2011, 3387, 1851, 3899, 1211, 3259, 1723, 1467, 3515, 1979, 635, 2683, 1659, 3707, 2427, 3451, 891, 2939, 1915, 3963, 1275, 3323, 763, 1787, 3879, 935, 2983, 1959, 4007, 3687, 3431, 3943, 1255, 3303, 743, 2791, 1767, 3815, 2535, 1511, 3559, 999, 3047, 3735, 919, 2967, 1943, 3991, 3287, 2775, 3799, 2519, 983, 3031, 2871, 3895, 1719, 3767, 951, 2999, 1975, 4023, 2679, 3703, 2423, 2935, 1271, 3319, 759, 2807, 1783, 3831, 2551, 3663, 1871, 3919, 3279, 2767, 3791, 2511, 1487, 3535, 975, 3023, 1999, 3375, 1839, 3887, 2479, 1455, 3503, 943, 1967, 1647, 3695, 3439, 1903, 3951, 1263, 3311, 751, 1775, 2543, 1519, 3567, 1007, 3231, 3743, 2463, 1439, 3487, 927, 2975, 1951, 3999, 2655, 3679, 863, 2911, 3295, 2783, 3807, 2527, 991, 3039]

theorem layer_12 : layer 6 12 = L12 := by decide +kernel

theorem chunk_0 : stepN 6 12 20 ((L12.drop 0).take 135) = [] := by decide +kernel

theorem chunk_1 : stepN 6 12 20 ((L12.drop 135).take 100) = [] := by decide +kernel

theorem chunk_2 : stepN 6 12 20 ((L12.drop 235).take 93) = [] := by decide +kernel

theorem chunk_3 : stepN 6 12 20 ((L12.drop 328).take 85) = [] := by decide +kernel

theorem chunk_4 : stepN 6 12 20 ((L12.drop 413).take 57) = [] := by decide +kernel

theorem chunk_5 : stepN 6 12 20 ((L12.drop 470).take 20) = [] := by decide +kernel

theorem tail_6 : stepN 6 12 20 (L12.drop 490) = [] := by
  rw [show L12.drop 490 = [] by decide +kernel]
  exact stepN_nil 6 20 12

theorem tail_5 : stepN 6 12 20 (L12.drop 470) = [] :=
  stepN_split _ 20 chunk_5 (by rw [List.drop_drop]; exact tail_6)

theorem tail_4 : stepN 6 12 20 (L12.drop 413) = [] :=
  stepN_split _ 57 chunk_4 (by rw [List.drop_drop]; exact tail_5)

theorem tail_3 : stepN 6 12 20 (L12.drop 328) = [] :=
  stepN_split _ 85 chunk_3 (by rw [List.drop_drop]; exact tail_4)

theorem tail_2 : stepN 6 12 20 (L12.drop 235) = [] :=
  stepN_split _ 93 chunk_2 (by rw [List.drop_drop]; exact tail_3)

theorem tail_1 : stepN 6 12 20 (L12.drop 135) = [] :=
  stepN_split _ 100 chunk_1 (by rw [List.drop_drop]; exact tail_2)

theorem tail_0 : stepN 6 12 20 (L12.drop 0) = [] :=
  stepN_split _ 135 chunk_0 (by rw [List.drop_drop]; exact tail_1)

theorem layer_32 : layer 6 32 = [] := by
  rw [show 32 = 12 + 20 by norm_num, layer_add, layer_12]
  simpa using tail_0

/-- A colouring of `1..31` with no colour-0 3-AP and no colour-1 6-AP. -/
def witness6 (x : ℕ) : Bool := ([false, false, true, true, true, true, false, true, false, true, true, true, true, false, false, true, true, false, true, true, true, true, true, false, false, true, true, true, true, true, false] : List Bool).getD (x - 1) false

-- Prove exactly the statement of Green14.W_3_6; do not change it.
theorem solution : W 3 6 = 32 :=
  W_eq (by norm_num) layer_32 (w := witness6) (by decide +kernel) (by decide +kernel)

end Green14
