# Proofs

`CohnOddSquares.lean`: `CohnOdd.fib_odd_sq : Odd n → n.fib = x ^ 2 → n = 1`, the odd case of
Cohn (1964). It compiles against the formal-conjectures pin (Lean 4.33.1 and Mathlib), with
axioms propext, Classical.choice and Quot.sound only. It proves H1 of
`reductions/FibonacciPrimes.fib_primes_infinite.variant.R2.H2.R1.lean` (H1 is exactly this statement).

Check from a formal-conjectures checkout: `lake env lean CohnOddSquares.lean`.
