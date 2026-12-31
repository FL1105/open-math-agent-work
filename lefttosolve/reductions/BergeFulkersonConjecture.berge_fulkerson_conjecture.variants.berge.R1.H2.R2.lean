import OMAReductions.R_BergeFulkersonConjecture_berge_fulkerson_conjecture_variants_berge_R1

/-!
# Snarks of colouring defect 3 versus the rest

Reduction `BergeFulkersonConjecture.berge_fulkerson_conjecture.variants.berge.R1.H2.R2` of the snark case
`R1.H2` of Berge's conjecture (five perfect matchings cover every edge of a bridgeless cubic graph).

The *colouring defect* of a bridgeless cubic graph is the least number of edges left uncovered by three
perfect matchings. It is `0` exactly for 3-edge-colourable graphs and at least `3` otherwise. The split
is by defect, stated inline: some three perfect matchings leave at most three edges uncovered (`H1`), or
every three perfect matchings leave at least four (`H2`).

* `H1` (known): J. Karabáš, E. Máčajová, R. Nedela, M. Škoviera, "Berge's conjecture for cubic graphs
  with small colouring defect", arXiv:2210.13234, Theorem 1.1: every bridgeless cubic graph of defect 3
  has five perfect matchings covering all edges, whatever its cyclic connectivity. (For a graph that is
  not 3-edge-colourable, "at most three uncovered edges" means defect exactly 3.) This strengthens
  E. Steffen, "1-factor and cycle covers of cubic graphs", J. Graph Theory 78 (2015), which needed cyclic
  4-edge-connectivity.
* `H2` (open core): snarks of colouring defect at least 4. A search over all bridgeless non-3-edge-colourable
  cubic graphs of girth at least 5 up to 22 vertices (nauty geng plus an exhaustive perfect-matching
  count, github.com/FL1105/open-math-agent-work, lefttosolve/berge) finds defect 3 for the Petersen graph
  and every cyclically 4-edge-connected one, and defect 4, 5 or 6 only for graphs with a 2- or 3-edge cut
  separating two cycles (18 vertices: one of defect 4; 20: one of defect 5 and one of defect 6; 22: four
  of defect 6). All of them have five covering perfect matchings, so `H2` has members but no
  counterexample there. Steffen (2015) proved the cyclically 4-edge-connected graphs of defect 4, so the
  smallest open case is defect 4 with a small cycle-separating cut, or defect at least 5.
-/

namespace OMA.R_BergeFulkersonConjecture_berge_fulkerson_conjecture_variants_berge_R1_H2_R2

open SimpleGraph BergeFulkersonConjecture

/-- Snarks of colouring defect 3: some three perfect matchings leave at most three edges uncovered. -/
def H1 : Prop :=
  ∀ {V : Type} [Fintype V] [DecidableEq V] (G : SimpleGraph V) [DecidableRel G.Adj],
    IsCubic G → G.IsBridgeless → ¬ G.lineGraph.Colorable 3 →
    (∃ N : Fin 3 → G.Subgraph, (∀ i, (N i).IsPerfectMatching) ∧
      {e | e ∈ G.edgeSet ∧ ∀ i, e ∉ (N i).edgeSet}.ncard ≤ 3) →
      ∃ M : Fin 5 → G.Subgraph, (∀ i, (M i).IsPerfectMatching) ∧
        ∀ e ∈ G.edgeSet, ∃ i, e ∈ (M i).edgeSet

/-- Snarks of colouring defect at least 4: every three perfect matchings leave at least four
edges uncovered. -/
def H2 : Prop :=
  ∀ {V : Type} [Fintype V] [DecidableEq V] (G : SimpleGraph V) [DecidableRel G.Adj],
    IsCubic G → G.IsBridgeless → ¬ G.lineGraph.Colorable 3 →
    (∀ N : Fin 3 → G.Subgraph, (∀ i, (N i).IsPerfectMatching) →
      4 ≤ {e | e ∈ G.edgeSet ∧ ∀ i, e ∉ (N i).edgeSet}.ncard) →
      ∃ M : Fin 5 → G.Subgraph, (∀ i, (M i).IsPerfectMatching) ∧
        ∀ e ∈ G.edgeSet, ∃ i, e ∈ (M i).edgeSet

theorem main : H1 → H2 →
    OMA.R_BergeFulkersonConjecture_berge_fulkerson_conjecture_variants_berge_R1.H2 := by
  intro h1 h2 V _ _ G _ hcub hbr hc
  by_cases hd : ∃ N : Fin 3 → G.Subgraph, (∀ i, (N i).IsPerfectMatching) ∧
      {e | e ∈ G.edgeSet ∧ ∀ i, e ∉ (N i).edgeSet}.ncard ≤ 3
  · exact h1 G hcub hbr hc hd
  · refine h2 G hcub hbr hc fun N hN => ?_
    by_contra hlt
    exact hd ⟨N, hN, by omega⟩

end OMA.R_BergeFulkersonConjecture_berge_fulkerson_conjecture_variants_berge_R1_H2_R2
