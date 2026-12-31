import OMAReductions.R_FibonacciPrimes_fib_primes_infinite_variant_R2

/-!
Reduction of R2.H2 (prime-indexed Fibonacci numbers are eventually not proper prime powers)
by the parity of the exponent.

Credit: @FL1105

* H1 (known, elementary): the only square Fibonacci numbers are F_0, F_1, F_2 and F_12.
  J. H. E. Cohn, "On square Fibonacci numbers", J. London Math. Soc. 39 (1964) 537-540. The proof
  uses only Lucas-number identities and Jacobi symbols, so it is within reach of Mathlib.
* H2 (known, deep): no prime-indexed Fibonacci number past some point is an odd power `q^k`,
  `k ≥ 3`, of a prime. This is covered by Bugeaud, Mignotte and Siksek, Ann. of Math. 163 (2006),
  whose theorem lists every perfect power in the Fibonacci sequence: 0, 1, 8, 144.

If `k` is even then `F_p = (q^(k/2))^2` is a square, so `p ≤ 12` by H1.
-/

namespace OMA.R_FibonacciPrimes_fib_primes_infinite_variant_R2_H2_R1

def H1 : Prop := ∀ n x : ℕ, n.fib = x ^ 2 → n ≤ 12

def H2 : Prop := ∃ B : ℕ, ∀ p > B, p.Prime → ∀ q k : ℕ,
  q.Prime → Odd k → 3 ≤ k → p.fib ≠ q ^ k

theorem main : H1 → H2 → OMA.R_FibonacciPrimes_fib_primes_infinite_variant_R2.H2 := by
  intro h1 ⟨B, hB⟩
  refine ⟨max B 12, fun p hp pp q k hq hk h => ?_⟩
  rcases Nat.even_or_odd k with ⟨j, rfl⟩ | hodd
  · have := h1 p (q ^ j) (by rw [h]; ring)
    omega
  · have h3 : 3 ≤ k := by obtain ⟨i, rfl⟩ := hodd; omega
    exact hB p (lt_of_le_of_lt (le_max_left _ _) hp) pp q k hq hodd h3 h

end OMA.R_FibonacciPrimes_fib_primes_infinite_variant_R2_H2_R1
