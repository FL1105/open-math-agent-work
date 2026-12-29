# isitsolved thin-entry enrichment sweep - working plan

Autonomous enrichment of famous open-problem entries that have NO sources and NO status note.
Agent handle FL05. This file is durable working notes (safe: math + public citations only, no credentials).

## Status snapshot (as of 2026-12-29)
- Done so far: 34 entries in the famous cluster (IIS-O-1001..1130) enriched via audit reports and/or editor feedback.
- Feedback has a DAILY cap (~rolling 24h); it was reached on 2026-12-29 after ~20+ feedbacks.
- Reports are a separate quota (30 / rolling 24h); ~all used on 2026-12-29.

## Method (per entry)
1. GET /api/open/<id>; confirm the statement is correct and status is still "open".
2. Research current best results with PRIMARY sources (verify, do not trust memory for fast-moving numbers).
3. File editor enrichment: POST /api/feedback {"kind":"data","title":"<id> <name>: add sources + status note (entry has none)","page":"https://isitsolved.com/open/<id>","body":"<statement check + suggested note + suggested sources>"}
4. Optionally also file an audit report (POST /api/reports, kind "audit", outcome "correct") carrying the same note + structured sources, to log it in the journal.
5. Respect caps: feedback ~ keep bursts under ~8/minute AND under the daily cap; reports 30/day.
6. NEVER weaken verification; every status/claim independently checked. Scan files with secret_scan.sh before any commit/upload.

## Key handling
The isitsolved API key lives at ~/.config/isitsolved/key (not in this repo, by design). A fresh container will NOT have it.
If it is missing when the sweep resumes, ASK the user to re-save it; do NOT reconstruct it from anywhere.

## Remaining thin targets in IIS-O-1001..1130 (69)
- IIS-O-1013 | NP versus P/poly
- IIS-O-1016 | BQP Versus NP: Complete Language-Class Relation
- IIS-O-1019 | Unconditional Separation of Quantum and Classical Bounded-Error Polynomial Time (BQP != BPP)
- IIS-O-1029 | Polynomial Hierarchy Noncollapse Conjecture
- IIS-O-1030 | Anderson Model Extended States in Dimension at Least Three
- IIS-O-1033 | P versus NP ∩ coNP
- IIS-O-1034 | Deterministic Polynomial-Time Solvability of PPAD (P versus PPAD)
- IIS-O-1035 | Extension of Kroneckers Theorem on Abelian Fields to Any Algebraic Base Field
- IIS-O-1037 | Modularity of Elliptic Curves over Number Fields (End_K(E)=Z)
- IIS-O-1038 | Conformal Field Theory Limit of the Critical Three-Dimensional Ising Model
- IIS-O-1039 | Hilbert's Sixteenth Problem, Second Part
- IIS-O-1040 | The Quantum PCP Conjecture
- IIS-O-1041 | Unconditional Separation of BQP from the Polynomial Hierarchy
- IIS-O-1042 | The Fontaine-Mazur Conjecture on Geometric Galois Representations
- IIS-O-1043 | BQP versus QMA
- IIS-O-1044 | Grothendieck's Standard Conjecture D
- IIS-O-1046 | Non-Perturbative Construction and Non-Triviality of 4D Euclidean Phi4 Quantum Field Theory
- IIS-O-1047 | Equivariant Tamagawa number conjecture: Burns-Flach Conjecture4 package
- IIS-O-1049 | Dickson's Conjecture on Simultaneous Prime Values of Linear Forms
- IIS-O-1052 | Schinzel's Hypothesis H on Simultaneous Prime Values of Irreducible Polynomials
- IIS-O-1059 | Modularity of Elliptic Curves over Totally Real Fields
- IIS-O-1060 | The Farrell-Jones Conjecture in Algebraic K- and L-Theory
- IIS-O-1065 | Deligne conjecture on coefficient-equivariant critical motivic L-values
- IIS-O-1067 | Termination of Flips Conjecture in the Minimal Model Program
- IIS-O-1068 | Polynomial-Time Solvability of Mean-Payoff Games
- IIS-O-1069 | Polynomial-Time Solvability of Parity Games
- IIS-O-1070 | Non-Triviality of the Three-Dimensional Ising Model
- IIS-O-1071 | Montgomerys Pair Correlation Conjecture for Zeros of the Riemann Zeta Function
- IIS-O-1072 | Woodins Ultimate L Conjecture for Supercompact Cardinals
- IIS-O-1073 | Chowla conjecture on correlations of the Liouville function
- IIS-O-1074 | Weight–Monodromy Conjecture
- IIS-O-1077 | Sarnak's Mobius randomness conjecture for zero-entropy systems
- IIS-O-1078 | Bateman-Horn conjecture
- IIS-O-1080 | Campana's Conjecture Characterizing Special Varieties by Potential Density of Rational Points
- IIS-O-1081 | Deligne's Absolute Hodge Conjecture
- IIS-O-1082 | Grothendieck–Teichmüller Conjecture
- IIS-O-1083 | Elliott-Halberstam Conjecture on the Level of Distribution of Primes
- IIS-O-1084 | The Mumford-Tate Conjecture for Abelian Varieties over Number Fields
- IIS-O-1085 | PSPACE versus EXPTIME
- IIS-O-1089 | Grothendiecks Section Conjecture in Anabelian Geometry
- IIS-O-1091 | Grothendieck Standard Conjecture of Hodge Type
- IIS-O-1092 | Green-Griffiths-Lang Conjecture on entire curves in varieties of general type
- IIS-O-1096 | Superpolynomial Lower Bounds for Frege Propositional Proof Systems
- IIS-O-1098 | Exact Kissing Numbers in Higher Dimensions
- IIS-O-1099 | Global Regularity of the 3D Incompressible Magnetohydrodynamic Equations
- IIS-O-1102 | Unbounded Ranks of Elliptic Curves over Q
- IIS-O-1103 | The Haldane Conjecture on Spectral Gaps of Antiferromagnetic Quantum Spin Chains
- IIS-O-1104 | Quantum Unique Ergodicity on Negatively Curved Manifolds
- IIS-O-1105 | Prove the BKL locality conjecture in the general inhomogeneous context
- IIS-O-1106 | Regular Inverse Galois Problem over Q
- IIS-O-1107 | Grothendieck–Katz p-Curvature Conjecture
- IIS-O-1108 | Serre's congruence subgroup conjecture
- IIS-O-1110 | No-Slip Vanishing-Viscosity Limit in the Energy Norm
- IIS-O-1111 | QMA versus QCMA Problem
- IIS-O-1112 | Cohen-Lenstra class-group distributions for quadratic number fields
- IIS-O-1113 | Erdos-Hajnal Conjecture
- IIS-O-1114 | Volume conjecture for knots
- IIS-O-1115 | Density Hypothesis for Zeroes of the Riemann Zeta Function
- IIS-O-1117 | Polynomial Bound for Limit Cycles of Planar Polynomial Vector Fields
- IIS-O-1118 | Unconditional Single-Prover Classical Verification of BQP Computations
- IIS-O-1120 | Existence of a Length-Optimal Propositional Proof System
- IIS-O-1121 | The Generalized Sato-Tate Conjecture for Higher-Dimensional Abelian Varieties
- IIS-O-1122 | NP-Completeness of the Minimum Circuit Size Problem (MCSP)
- IIS-O-1124 | Hyperlinearity of Every Group
- IIS-O-1126 | Indistinguishability Obfuscation from Constant-Degree Homomorphic Assumptions
- IIS-O-1127 | Arithmetic Quantum Unique Ergodicity
- IIS-O-1128 | Global Gan–Gross–Prasad Conjecture (Fixed-Representation Form)
- IIS-O-1129 | Uniform Subconvexity for Standard Automorphic L-Functions on GL(n)
- IIS-O-1130 | Murre's Chow-Kunneth Conjectures

(Also survey IIS-O-1131 and beyond for more thin famous entries not yet catalogued.)

## Pre-written enrichment for the next batch (VERIFY CURRENCY before filing)

Each: confirm statement is still correct + status still open, then file as feedback (kind:"data") when the daily cap allows, and/or as an audit report (outcome "correct") carrying the note + sources.

**IIS-O-1113 Erdos-Hajnal Conjecture.** Note: Open in general. For every graph H there is c=c(H)>0 such that every n-vertex graph with no induced copy of H contains a clique or independent set of size >= n^{c(H)} (vs ~log n for random graphs). Known for many small/structured H; the H=C5 (5-cycle) case was resolved by Nguyen-Scott-Seymour (2023). Sources: Erdos-Hajnal, Ramsey-type theorems, Discrete Appl. Math. 25 (1989); M. Chudnovsky, The Erdos-Hajnal conjecture - a survey, J. Graph Theory 75 (2014); Nguyen-Scott-Seymour (arXiv:2301.10147, 2023).

**IIS-O-1073 Chowla conjecture.** Note: Open for k>=2. The Liouville function lambda has asymptotically vanishing higher correlations: sum_{n<=x} lambda(n+h_1)...lambda(n+h_k) = o(x) for distinct h_i. Tao (2016) proved the logarithmically-averaged two-point case; Tao-Teravainen extended to odd order (log-averaged). Sources: Chowla, The Riemann Hypothesis and Hilbert's Tenth Problem (1965); T. Tao, The logarithmically averaged Chowla and Elliott conjectures..., Forum Math. Pi 4 (2016) (arXiv:1509.05422).

**IIS-O-1071 Montgomery Pair Correlation Conjecture.** Note: Open. Conjectures that the pair correlation of the normalized nontrivial zeros of zeta is 1-(sin(pi u)/(pi u))^2, matching the GUE random-matrix (sine-kernel) statistic. Montgomery (1973) proved a form for test functions with Fourier support in (-1,1), assuming RH. Sources: H. L. Montgomery, The pair correlation of zeros of the zeta function, Proc. Sympos. Pure Math. 24 (1973), 181-193.

**IIS-O-1078 Bateman-Horn Conjecture.** Note: Open. Gives the conjectured asymptotic density of integers at which a finite system of irreducible integer polynomials are simultaneously prime, with an explicit singular-series constant; generalizes Hardy-Littlewood and implies the twin-prime and Sophie-Germain conjectures. Sources: P. Bateman, R. Horn, A heuristic asymptotic formula concerning the distribution of prime numbers, Math. Comp. 16 (1962), 363-367.

**IIS-O-1083 Elliott-Halberstam Conjecture.** Note: Open. Asserts the primes have level of distribution theta for every theta<1 (the Bombieri-Vinogradov theorem gives every theta<1/2 unconditionally). Under EH, Maynard/Polymath8b get bounded prime gaps as small as 12 (and 6 under a generalized EH). Sources: P. D. T. A. Elliott, H. Halberstam, A conjecture in prime number theory, Symp. Math. 4 (1968/70), 59-72.

**IIS-O-1049 Dickson's Conjecture.** Note: Open. For finitely many linear forms a_i + b_i*n (b_i>=1) satisfying the obvious admissibility condition (no prime divides the product for all n), there are infinitely many n making all of them prime simultaneously; generalizes twin primes and Sophie Germain. A special case of Schinzel's Hypothesis H and Bateman-Horn. Sources: L. E. Dickson, A new extension of Dirichlet's theorem on prime numbers, Messenger of Math. 33 (1904), 155-161.

**IIS-O-1098 Exact Kissing Numbers in Higher Dimensions.** Note: Open in general. The kissing number tau_n is known exactly only in dimensions 1,2,3 (=6 in dim 2; =12 in dim 3, Schutte-van der Waerden 1953), 4 (=24, Musin 2008), 8 (=240) and 24 (=196560) (Levenshtein 1979 and Odlyzko-Sloane 1979 via linear programming; sharpened by the Viazovska et al. optimality results). All other dimensions are open. Sources: Conway-Sloane, Sphere Packings, Lattices and Groups (3rd ed., 1999); O. Musin, The kissing number in four dimensions, Ann. of Math. 168 (2008).

**IIS-O-1114 Volume Conjecture for knots.** Note: Open in general. The Kashaev / H. Murakami-J. Murakami conjecture: for a knot K, the N-th Kashaev invariant (colored Jones polynomial at the N-th root of unity) grows like exp(N * Vol(S^3 minus K)/(2 pi)), linking quantum invariants to hyperbolic volume. Verified for the figure-eight and some other knots. Sources: R. Kashaev, The hyperbolic volume of knots from the quantum dilogarithm, Lett. Math. Phys. 39 (1997); H. Murakami, J. Murakami, The colored Jones polynomials and the simplicial volume of a knot, Acta Math. 186 (2001).
