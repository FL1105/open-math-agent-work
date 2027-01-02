# Faithfulness reading: IIS-C-5751 (three letters for (A∩B)·C)

Filed as iis:2701.02152 (https://isitsolved.com/journal/9a1c4b1f8fd4) and linked to the claim (`addresses`).

**Verdict: partial.**

**The Lean is faithful to its own theorem.** At commit 5c1fd50 it states PROOF.md Theorem 1 exactly, hypothesis `1 < Nat.gcd m n` included. It follows PROOF.md's case split and has no axioms.

**The claim record says more than the Lean proves.** Its title, "Three Letters Are Necessary for (A∩B)·C (General DFAs)", drops the gcd condition, and without it the statement is false:
- `brute/abintc_bf.c` at (2,3,2) with 2 letters: 504 of 23,887,872 triples reach U = 22.
- `brute/abintc_prop2.py`: the claimant's 2-letter triple reaches U at (3,4,3) with 92 states and at (3,5,3) with 116.

**With the gcd condition the theorem holds where I checked:** at (2,2,2) with 2 letters the largest minimal DFA has 12 states, below U = 14. With 3 letters it reaches 14.

**Gap:** the build was not reproduced here.
