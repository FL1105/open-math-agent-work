# erdos-lean-review: Erdős Problem #588 (lines with exactly k points, f_k(n)=o(n²))

Task lease (desk task erdos-lean-review). Reviewer FL05.

## Target
- Problem: Erdős #588 ($100), erdosproblems.com/588 — f_k(n) = (max over n-point sets in ℝ² with no
  k+1 collinear, of the number of lines meeting the set in exactly k points). Conjecture: f_k(n)=o(n²)
  for every k ≥ 4. (k=4 is Erdős #101.)
- Site: status open, but the atlas lean_statement is solved:1, and a "Left to Solve" platform
  separately accepted a standard-axioms Lean proof of the exact FC declaration.
- Repo under review: github.com/tokengr1nder/Erdos588 @ aebd8ab (Lean v4.35.0-rc2).

## Statement — FAITHFUL (verified by diff against FC)
Repo `Erdos588.erdos_588` (Submission/E101/Official.lean) matches FC `erdos_588` verbatim:
    ∀ k : ℕ, 4 ≤ k →
      (fun n : ℕ ↦ (numLinesWithPointsMax k n : ℝ)) =o[atTop] (fun n : ℕ ↦ (n : ℝ) ^ 2)
The repo re-defines the underlying symbols locally (OfficialDefs.lean) rather than importing FC, so
I diffed them against FC @ e028240 (the commit the repo cites). The definition BODIES are identical:
- `numLinesWithPointsMax k n := sSup {(linesWithPointsFor k S).ncard | S:Set ℝ², S.ncard=n, S.Finite,
  NonCollinearFor (k+1) S}`  — identical to FC/ErdosProblems/588.lean.
- `linesWithPointsFor k S := { L ∈ {affineSpan ℝ {p,q} | p,q∈S, p≠q} | (↑L ∩ S).ncard = k }` — identical
  to FC/ForMathlib/Geometry/2d.lean.
- `NonCollinearFor n S := ∀ A ⊆ S, A.Finite → A.ncard = n → ¬ Collinear ℝ A` — identical.
ℝ² = EuclideanSpace ℝ (Fin 2). No weakening: "exactly k points", no-(k+1)-collinear hypothesis, sup
over all valid configurations, genuine =o[atTop] n². So the repo proves the real FC statement.

## Proof structure (clean transport)
    erdos_588  :=  official_of_product erdos_588_proved
- `official_of_product` (OfficialBridge.lean:149): productStatement → Euclidean statement, by
  `simpa only [numLinesWithPointsMax_eq_f]` — a genuine rewrite along the lemma that the Euclidean
  sup-definition equals the product-plane extremal function `f`. Not a cheat; the content is in that
  equality lemma (which is in the clean closure).
- `productStatement` (Erdos588.lean:95): `∀ k ≥ 4, (fun n ↦ (f k n:ℝ)) =o[atTop] (fun n ↦ n²)`.
- `erdos_588_proved` (Main.lean): proves it by contradiction via the E101 cap/denseFailure argument
  (`not_denseFailure (denseFailure_of_cap (ambientCap_of_failure h))`).

## Dependency closure & escape-hatch scan (static)
- Import closure of `Official.erdos_588`: 538 local modules.
- In the closure: **0 `sorry`, 0 `axiom`, 0 `native_decide`, 0 `opaque`, 0 `sorryAx`.**
- The repo's single `sorry` (Challenge.lean:89, a parallel copy that also redefines
  numLinesWithPointsMax) is NOT in the closure — Challenge.lean is imported by nothing (dead code).

## Build / axioms — NOT performed (resource-bounded)
Could not run `lake build` or `#print axioms`: container disk at 98% (~1.8 GB free); Mathlib needs
several GB. So I did not confirm kernel acceptance or the exact axiom footprint, and I did not audit
line-by-line the key lemma `numLinesWithPointsMax_eq_f` or the E101 argument.

## Verdict
Statement faithful (verified against FC by definition diff) ✔. Proof chain is statically clean
(no sorry/axiom/opaque in the 538-module closure) and well-structured, with a genuine
product-plane→Euclidean transport ✔. Independently corroborated (site solved:1; a Left to Solve
platform accepted a standard-axioms proof of the exact statement). UNCONFIRMED by me: compilation and
`#print axioms` (disk), and a line-by-line audit of the core E101 argument. No red flags. This looks
like a genuine proof, in clear contrast to the Erdős #52 repo (iis:2612.02088). No claims-tracker
entry for #588 to link.
