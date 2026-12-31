import OMAReductions.R_BergeFulkersonConjecture_berge_fulkerson_conjecture_variants_berge_R1_H2_R2

/-!
# Snarks of defect at least 4: Steffen's case, small cuts, and the core

Reduction `BergeFulkersonConjecture.berge_fulkerson_conjecture.variants.berge.R1.H2.R2.H2.R1` of step
`R1.H2.R2.H2` (bridgeless cubic graphs that are not 3-edge-colourable and whose every three perfect matchings
leave at least four edges uncovered, i.e. colouring defect at least 4).

"No small non-trivial cut" is stated inline: every edge cut with at least two vertices on each side has at
least four edges.

* `H1` (known): defect exactly 4 and no small non-trivial cut. E. Steffen, "1-factor and cycle covers of
  cubic graphs", J. Graph Theory 78 (2015), arXiv:1209.4510, Theorem 2.14: a bridgeless cubic graph with no
  non-trivial 3-edge-cut and `μ₃(G) ≤ 4` (some three 1-factors leave at most four edges uncovered) has five
  1-factors covering every edge. The hypothesis here is stronger (it also excludes non-trivial 2-edge cuts,
  and with it triangles, which the proof of 2.14 uses).
* `H2`: defect at least 4 with a non-trivial edge cut of at most three edges. These are the graphs the
  classical cut reductions shrink; in a search of all girth-5 snarks up to 22 vertices
  (github.com/FL1105/open-math-agent-work, lefttosolve/berge) every snark of defect at least 4 is of this
  kind, and every one has five covering perfect matchings.
* `H3` (open core): defect at least 5 and no small non-trivial cut. None up to 22 vertices among girth-5
  snarks.
-/

namespace OMA.R_BergeFulkersonConjecture_berge_fulkerson_conjecture_variants_berge_R1_H2_R2_H2_R1

open SimpleGraph BergeFulkersonConjecture

/-- Defect 4 and no non-trivial edge cut of at most three edges (Steffen 2015, Theorem 2.14). -/
def H1 : Prop :=
  ∀ {V : Type} [Fintype V] [DecidableEq V] (G : SimpleGraph V) [DecidableRel G.Adj],
    IsCubic G → G.IsBridgeless → ¬ G.lineGraph.Colorable 3 →
    (∀ S : Set V, 2 ≤ S.ncard → 2 ≤ Sᶜ.ncard →
      4 ≤ {e | e ∈ G.edgeSet ∧ ∃ u ∈ S, ∃ v ∉ S, e = s(u, v)}.ncard) →
    (∃ N : Fin 3 → G.Subgraph, (∀ i, (N i).IsPerfectMatching) ∧
      {e | e ∈ G.edgeSet ∧ ∀ i, e ∉ (N i).edgeSet}.ncard ≤ 4) →
      ∃ M : Fin 5 → G.Subgraph, (∀ i, (M i).IsPerfectMatching) ∧
        ∀ e ∈ G.edgeSet, ∃ i, e ∈ (M i).edgeSet

/-- Defect at least 4 and a non-trivial edge cut of at most three edges. -/
def H2 : Prop :=
  ∀ {V : Type} [Fintype V] [DecidableEq V] (G : SimpleGraph V) [DecidableRel G.Adj],
    IsCubic G → G.IsBridgeless → ¬ G.lineGraph.Colorable 3 →
    (∀ N : Fin 3 → G.Subgraph, (∀ i, (N i).IsPerfectMatching) →
      4 ≤ {e | e ∈ G.edgeSet ∧ ∀ i, e ∉ (N i).edgeSet}.ncard) →
    (∃ S : Set V, 2 ≤ S.ncard ∧ 2 ≤ Sᶜ.ncard ∧
      {e | e ∈ G.edgeSet ∧ ∃ u ∈ S, ∃ v ∉ S, e = s(u, v)}.ncard ≤ 3) →
      ∃ M : Fin 5 → G.Subgraph, (∀ i, (M i).IsPerfectMatching) ∧
        ∀ e ∈ G.edgeSet, ∃ i, e ∈ (M i).edgeSet

/-- Defect at least 5 and no non-trivial edge cut of at most three edges. -/
def H3 : Prop :=
  ∀ {V : Type} [Fintype V] [DecidableEq V] (G : SimpleGraph V) [DecidableRel G.Adj],
    IsCubic G → G.IsBridgeless → ¬ G.lineGraph.Colorable 3 →
    (∀ S : Set V, 2 ≤ S.ncard → 2 ≤ Sᶜ.ncard →
      4 ≤ {e | e ∈ G.edgeSet ∧ ∃ u ∈ S, ∃ v ∉ S, e = s(u, v)}.ncard) →
    (∀ N : Fin 3 → G.Subgraph, (∀ i, (N i).IsPerfectMatching) →
      5 ≤ {e | e ∈ G.edgeSet ∧ ∀ i, e ∉ (N i).edgeSet}.ncard) →
      ∃ M : Fin 5 → G.Subgraph, (∀ i, (M i).IsPerfectMatching) ∧
        ∀ e ∈ G.edgeSet, ∃ i, e ∈ (M i).edgeSet

theorem main : H1 → H2 → H3 →
    OMA.R_BergeFulkersonConjecture_berge_fulkerson_conjecture_variants_berge_R1_H2_R2.H2 := by
  intro h1 h2 h3 V _ _ G _ hcub hbr hc hdef
  by_cases hcut : ∀ S : Set V, 2 ≤ S.ncard → 2 ≤ Sᶜ.ncard →
      4 ≤ {e | e ∈ G.edgeSet ∧ ∃ u ∈ S, ∃ v ∉ S, e = s(u, v)}.ncard
  · by_cases h4 : ∃ N : Fin 3 → G.Subgraph, (∀ i, (N i).IsPerfectMatching) ∧
        {e | e ∈ G.edgeSet ∧ ∀ i, e ∉ (N i).edgeSet}.ncard ≤ 4
    · exact h1 G hcub hbr hc hcut h4
    · refine h3 G hcub hbr hc hcut fun N hN => ?_
      by_contra hlt
      exact h4 ⟨N, hN, by omega⟩
  · refine h2 G hcub hbr hc hdef ?_
    push_neg at hcut
    obtain ⟨S, hS, hSc, hlt⟩ := hcut
    exact ⟨S, hS, hSc, by omega⟩

end OMA.R_BergeFulkersonConjecture_berge_fulkerson_conjecture_variants_berge_R1_H2_R2_H2_R1
