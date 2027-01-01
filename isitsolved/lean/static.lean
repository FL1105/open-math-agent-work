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

