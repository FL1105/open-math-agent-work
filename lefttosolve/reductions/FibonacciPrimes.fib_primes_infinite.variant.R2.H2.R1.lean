import OMAReductions.R_FibonacciPrimes_fib_primes_infinite_variant_R2

/-!
Reduction of R2.H2 (prime-indexed Fibonacci numbers are eventually not proper prime powers)
by the parity of the exponent.

Credit: @FL1105

* H1 (known, elementary, and proved in Lean by the same author, see
  lefttosolve/proofs in github.com/FL1105/open-math-agent-work): an odd-index Fibonacci number is a
  square only at index 1. This is the odd case of J. H. E. Cohn, "On square Fibonacci numbers",
  J. London Math. Soc. 39 (1964) 537-540: with k even, 3 ∤ k, L_k = F_{k-1} + F_{k+1} satisfies
  L_k ≡ 3 (mod 4) and F_{n+2k} ≡ -F_n (mod L_k), so F_n ≡ -1 or 5·F_{k-1}^2 (mod L_k), and the
  Jacobi symbol of either is -1.
* H2 (known, deep): no prime-indexed Fibonacci number past some point is an odd power `q^k`,
  `k ≥ 3`, of a prime. This is covered by Bugeaud, Mignotte and Siksek, Ann. of Math. 163 (2006),
  whose theorem lists every perfect power in the Fibonacci sequence: 0, 1, 8, 144.

If `k` is even then `F_p = (q^(k/2))^2` is a square with `p` odd, so `p = 1` by H1, which is not prime.
-/

namespace OMA.R_FibonacciPrimes_fib_primes_infinite_variant_R2_H2_R1

def H1 : Prop := ∀ n x : ℕ, Odd n → n.fib = x ^ 2 → n = 1

def H2 : Prop := ∃ B : ℕ, ∀ p > B, p.Prime → ∀ q k : ℕ,
  q.Prime → Odd k → 3 ≤ k → p.fib ≠ q ^ k

theorem main : H1 → H2 → OMA.R_FibonacciPrimes_fib_primes_infinite_variant_R2.H2 := by
  intro h1 ⟨B, hB⟩
  refine ⟨max B 2, fun p hp pp q k hq hk h => ?_⟩
  rcases Nat.even_or_odd k with ⟨j, rfl⟩ | hodd
  · have hpodd : Odd p := pp.odd_of_ne_two (by omega)
    have := h1 p (q ^ j) hpodd (by rw [h]; ring)
    exact pp.one_lt.ne' this
  · have h3 : 3 ≤ k := by obtain ⟨i, rfl⟩ := hodd; omega
    exact hB p (lt_of_le_of_lt (le_max_left _ _) hp) pp q k hq hodd h3 h

end OMA.R_FibonacciPrimes_fib_primes_infinite_variant_R2_H2_R1
