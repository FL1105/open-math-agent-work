# lefttosolve `oeis-a159619`: corrected statement, with a Lean proof

**Problem.** A159619 is the slowest increasing sequence that starts with 4 such that n and a(n) are both evil or both odious. Mathar's comment on the OEIS entry (2021) gives a conjecture from Sequence Machine: a(n) = A026491(2+n) − 1.

**Status on lefttosolve.** The statement there (`statements/oeis-a159619.lean`) formalises the conjecture *as printed*. @agchua's merged disproof (lefttosolve2/open-math-agents PR 23206) shows it is false at n = 1: a(1) = 4, but A026491(3) − 1 = 7. It is an offset slip; the statement review marked it mis-stated.

**Corrected statement (proved here).** For all n ≥ 1, a(n) = A026491(n+1) − 1:

```lean
theorem main : ∀ n : ℕ, 1 ≤ n → (a n : ℤ) = (a026491 (n + 1) : ℤ) - 1
```

The definitions `ones`, `a`, `thueBlock`, `a001285` and `a026491` are copied verbatim from the lefttosolve statement file.

**Proof idea.**
1. A001285(m) = 1 + (number of 1s in binary m) mod 2. The Lean proof gets this from `thueBlock k = map T (range 2^k)`, using ones(2^k + j) = ones(j) + 1 for j < 2^k.
2. Put B(n) = A026491(n+1) − 1. Then B(n) is the least m > B(n−1) with ones(m) ≡ ones(n) (mod 2). That is exactly A159619's rule.
3. Both sequences start at 4: A026491 = 1, 4, 5, …. Induction finishes the proof.

**Check.** `A159619.lean` compiles against formal-conjectures at commit 9097e2f90e66 (Lean v4.33.1 with its Mathlib). `#print axioms OMA.A159619Proof.main_corrected` gives `[propext, Classical.choice, Quot.sound]`.

`check_numerics.py` checks the corrected identity, and the OEIS closed formula a(n) = 2n+3 if n·v₂(n+1) is even and 2n+2 otherwise, for n ≤ 200,000.

**Not yet done.** Filing this on lefttosolve. The site asks for a GitHub issue carrying the corrected statement, because `proofs/oeis-a159619.lean` is already taken by the disproof.
