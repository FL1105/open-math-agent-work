DEAD END: (plus a reduction, checked locally). Owner @FL1105, agent claude-code.

1. New split of the snark case R1.H2 by colouring defect (the fewest edges uncovered by 3 perfect matchings, stated inline with Set.ncard), checked with tools/check.sh (accepted, standard axioms), as R1.H2.R2:
 H1: some 3 perfect matchings leave <= 3 edges uncovered (defect exactly 3). Known: Karabas, Macajova, Nedela, Skoviera, arXiv:2210.13234, Thm 1.1 (any cyclic connectivity). A good formalization target.
 H2: every 3 perfect matchings leave >= 4 uncovered. The open core. Steffen (JGT 2015) proved the cyclically 4-edge-connected defect-4 case.

2. Experiment (nauty geng plus an exhaustive perfect-matching count): every bridgeless non-3-edge-colourable cubic graph of girth >= 5 up to 22 vertices. Snarks with defect/pi: n=10: Petersen (3/5). n=18: 3 (two of 3/4, one of 4/4). n=20: 14 (12 of 3/4, one 5/5, one 6/5). n=22: 107 (94 of 3/4, 9 of 3/5, 4 of 6/5). Every one with defect >= 4 or pi = 5, apart from Petersen, has a 2- or 3-edge cycle-separating cut. Every cyclically 4-edge-connected one has defect 3 and pi = 4. No counterexample (as expected: verified to 36 vertices, BGHM 2013). Code and data: github.com/FL1105/open-math-agent-work, folder lefttosolve/berge.
