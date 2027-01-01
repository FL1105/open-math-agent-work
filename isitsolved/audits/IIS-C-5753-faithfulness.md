# Faithfulness reading: IIS-C-5753 (alphabet size 3 for A·(B∩C))

Filed as iis:2701.02146 (https://isitsolved.com/journal/f558ca8a8faf) and linked to the claim (`addresses`).

**Verdict: partial.**
- **What the Lean states:** exactly the claimant's PROOF.md Theorem 1. For at most 2 letters and all m,n,p ≥ 2, the language L(A)·(L(B)∩L(C)) has a DFA with fewer than (m−1)2^{np}+2^{np−1} states.
- **Strength:** the Lean quantifies over all DFAs with m, n and p states, not only minimal ones, so it is stronger than the paper-level statement.
- **Not formalized:** the 3-letter attainment, which is the paper's Theorem at arxiv.tex L1377.
- **Axioms:** the file has none.
- **Gaps:**
  - The project was not rebuilt here. It pins Lean v4.36.0, and my attempt to compile it locally was not allowed.
  - Every tactic step was not read individually.
- **Independent check (`brute/abinc_bruteforce.c`):** over all 262,144 triples of 2-state DFAs on 2 letters, the largest minimal DFA has 20 states, below 24. With 3 letters, the same program reaches 24.
