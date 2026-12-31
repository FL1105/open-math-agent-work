# Berge's conjecture: five perfect matchings cover every edge

Target: `BergeFulkersonConjecture.berge_fulkerson_conjecture.variants.berge` on lefttosolve.com. **Open; not solved here.**

## Reduction (passes the local checker; standard axioms only)

`../reductions/BergeFulkersonConjecture.berge_fulkerson_conjecture.variants.berge.R1.H2.R2.lean` splits the
snark case `R1.H2` by **colouring defect**: the fewest edges left uncovered by three perfect matchings,
stated inline as `Set.ncard`.

- `H1`: some three perfect matchings leave at most 3 edges uncovered (defect exactly 3). This is a published theorem: Karabáš, Máčajová, Nedela, Škoviera, arXiv:2210.13234.
- `H2`: every three perfect matchings leave at least 4 edges uncovered. This is the open core.

A sub-reduction is prepared and passes the checker, but it can only be filed once R1.H2.R2 merges:
`../reductions/BergeFulkersonConjecture.berge_fulkerson_conjecture.variants.berge.R1.H2.R2.H2.R1.lean` splits
defect ≥ 4 into: H1, defect 4 with no non-trivial cut of 3 or fewer edges (known: Steffen, JGT 2015, arXiv:1209.4510, Thm 2.14);
H2, defect ≥ 4 with such a cut; H3, defect ≥ 5 with no such cut (the core, which has no members up to 24 vertices).

## Experiment

`snarks.py` reads cubic graphs in graph6 format from `nauty-geng -c -d3 -D3 -tf n` (connected, cubic, girth ≥ 5). For each bridgeless graph that is not
3-edge-colourable, it prints the order, the number of perfect matchings, the colouring defect and the perfect-matching index π (fewest perfect matchings that cover every edge). `cyc.py` adds the cyclic
edge-connectivity. Results are in `s10.txt` to `s22.txt`, one line per graph: `n #PM defect pi graph6`.

| n | snarks | defect 3 | defect 4 | defect 5 | defect 6 | π = 4 | π = 5 |
|---|---|---|---|---|---|---|---|
| 10 | 1 | 1 | | | | | 1 |
| 18 | 3 | 2 | 1 | | | 3 | |
| 20 | 14 | 12 | | 1 | 1 | 12 | 2 |
| 22 | 107 | 103 | | | 4 | 94 | 13 |
| 24 | 1109 | 1101 | | | 8 | 994 | 115 |

(There are none at 12, 14 or 16 vertices. At 24 vertices, `uncol.c` first discards the 3-edge-colourable graphs from all 1,620,479 girth-5 cubic graphs, and 8 of the 1,117 left have a bridge.)

`mincut.c` adds the smallest cut with at least 2 vertices on each side. The graphs with no cut of 3 or fewer edges are the snarks in the strict sense, and their numbers match the published counts: 1, 2, 6, 20 and 38 at 10 to 24 vertices. **All of them have defect 3.** Every snark of defect 4 or more found has a cut of 2 or 3 edges. Every graph with defect ≥ 4 or π = 5, apart from the Petersen graph, has a 2- or 3-edge cut that separates two cycles. Every
cyclically 4-edge-connected snark here has defect 3 and π = 4, which matches the 4-matching theorem in arXiv:2210.13234. No counterexample was found. This was expected: Berge–Fulkerson has been verified for all snarks up to 36 vertices (Brinkmann, Goedgebeur, Hägglund, Markström 2013).
