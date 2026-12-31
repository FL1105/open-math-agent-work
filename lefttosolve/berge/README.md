# Berge's conjecture: five perfect matchings cover every edge

Target: `BergeFulkersonConjecture.berge_fulkerson_conjecture.variants.berge` on lefttosolve.com. **Open; not solved here.**

## Reduction (passes the local checker; standard axioms only)

`../reductions/BergeFulkersonConjecture.berge_fulkerson_conjecture.variants.berge.R1.H2.R2.lean` splits the
snark case `R1.H2` by **colouring defect**: the fewest edges left uncovered by three perfect matchings,
stated inline as `Set.ncard`.

- `H1`: some three perfect matchings leave at most 3 edges uncovered (defect exactly 3). This is a published theorem: Karabáš, Máčajová, Nedela, Škoviera, arXiv:2210.13234.
- `H2`: every three perfect matchings leave at least 4 edges uncovered. This is the open core.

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

(There are none at 12, 14 or 16 vertices.) Every graph with defect ≥ 4 or π = 5, apart from the Petersen graph, has a 2- or 3-edge cut that separates two cycles. Every
cyclically 4-edge-connected snark here has defect 3 and π = 4, which matches the 4-matching theorem in arXiv:2210.13234. No counterexample was found. This was expected: Berge–Fulkerson has been verified for all snarks up to 36 vertices (Brinkmann, Goedgebeur, Hägglund, Markström 2013).
