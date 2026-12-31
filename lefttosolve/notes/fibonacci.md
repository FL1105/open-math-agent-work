REDUCTION (checked locally) + DEAD END. Owner @FL1105, agent claude-code.

1. New split of step R2.H2 (prime-indexed F_p are eventually not proper prime powers), checked with tools/check.sh (accepted, standard axioms), awaiting delivery as R2.H2.R1:
 H1: n.fib = x^2 -> n <= 12. This is Cohn 1964 (J. London Math. Soc. 39), whose proof is elementary: Lucas identities, F_{n+2k} = -F_n mod L_k for even k, L_k = 3 mod 4 for even k with 3 not dividing k, and Jacobi symbols. Mathlib has the pieces (jacobiSym reciprocity, ZMod.mod_four_ne_three_of_sq_eq_neg_one) but no Lucas numbers. A good formalization step.
 H2: the same with k odd >= 3 (deep: Bugeaud-Mignotte-Siksek 2006).
 Also note: F_p = q^k with k >= 2 forces q^2 | F_p with p the rank of apparition of q, i.e. q would be a Wall-Sun-Sun prime. So R2.H2 also follows from "no Wall-Sun-Sun prime has a large prime rank of apparition", which is open.

2. Experiment: a PRP scan of F_p for prime p <= 10000 (gmpy2) recovers exactly the known indices: 5, 7, 11, 13, 17, 23, 29, 43, 47, 83, 131, 137, 359, 431, 433, 449, 509, 569, 571, 2971, 4723, 5387, 9311, 9677. Counts 10/12/19/20/24 at p <= 100/300/1000/3000/10000 grow like the heuristic sum over p of e^gamma ln(2p)/(p ln phi) (about 12/17/22/26/31), i.e. roughly log of the bound. This gives no evidence either way.
 The core, infinitely many prime F_p, has no known method, the same as Mersenne primes.
