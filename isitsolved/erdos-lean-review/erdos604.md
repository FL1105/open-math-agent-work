# erdos-lean-review: Erdős Problem #604 (pinned distinct distances, weak n^{1-ε})

Task lease (desk task erdos-lean-review). Reviewer FL05.

## Target
- Problem: Erdős #604 ($500), erdosproblems.com/604 — pinned distinct distances. f(n) = least over
  n-point sets A⊂ℝ² of the max over x∈A of #{distinct distances from x to A\{x}}. Weak formulation
  (FC's erdos_604): for every ε>0, eventually n^{1-ε} ≤ f(n). FC notes this weak form "was proved by
  OpenAI [OAI26]"; the full conjecture (≫ n/√log n) is not addressed.
- FC formal erdos_604 (FC @ d824bab): ∀ ε>0, ∀ᶠ n in atTop, (n:ℝ)^(1-ε) ≤ (pinnedDistinctDistances n:ℝ).
  (FC body is `by sorry`.)
- Site: status open, atlas lean_statement solved:1 (variants sqrt_log, average solved:0).
- Repo under review: github.com/MendozaLab/erdos-experiments @ 09f72c5,
  proofs/erdos604/Erdos604Proof/ExternalApplication.lean#L17.

## Statement — FAITHFUL (defs identical to FC, over ℝ²)
Proof endpoint (ExternalApplication.lean):
    theorem erdos604_from_openai :
      ∀ ε : ℝ, 0 < ε → ∀ᶠ n : ℕ in atTop,
        (n:ℝ)^(1-ε) ≤ (Erdos604Proof.Target.pinnedDistinctDistances n : ℝ)
      := PinnedDistanceAdapter.erdos604_of_main OAI.WeakPinned.main
The repo re-declares the definitions locally (TargetDefinitions.lean) rather than importing FC, but
the bodies are identical to FC's and over the SAME type:
- `OAI.WeakPinned.Plane := EuclideanSpace ℝ (Fin 2)` = FC's ℝ². ✓
- `distinctDistancesFrom points pt := #((points.erase pt).image (dist · pt))` — identical to FC
  (FormalConjecturesForMathlib/Geometry/Metric.lean). ✓
- `pinnedDistinctDistances n := sInf {m | ∃ A:Finset Plane, #A=n ∧ A.sup (distinctDistancesFrom A)=m}`
  — identical to FC/ErdosProblems/604.lean. ✓
So erdos604_from_openai is (definitionally) FC's erdos_604, the weak n^{1-ε} formulation. No hidden
weakening: FC's erdos_604 is itself the weak statement. (Caveat: being a re-declared-but-identical
def, it is propositionally the FC statement rather than literally FC's constant; FC's erdos_604 stays
`sorry`.)

## Non-vacuity
The bound reduces (PinnedDistanceAdapter.erdos604_of_main) to `OAI.WeakPinned.main`:
    def F (n s) := if 2 ≤ n then sSup {a | ∃ P:Finset Plane, P.card=n ∧ a = pairFraction P s} else 0
    def MainStatement := ∀ s>0, Tendsto (fun n => F n s) atTop (𝓝 0)
    theorem main (s) (hs:0<s) : Tendsto (fun n => F n s) atTop (𝓝 0) := mainStatement s hs
F is the sup over ALL n-point configs of a bad-pair fraction, so `main` (F→0, uniform in configs) is
a genuine, non-trivial geometric statement — it is not vacuously zero, and a trivial/degenerate
witness cannot satisfy it. The adapter turns "bad fraction → 0" into "some pin has ≥ n^{1-ε} distinct
distances, eventually".

## Dependency closure & escape-hatch scan (static)
- The proof chain pulls in a 48-file `OAI/Geometry/PinnedDistances/*` ("OAI.WeakPinned") edifice; the
  whole proofs/erdos604 tree is 58 .lean files.
- Scan of the entire tree: **0 `sorry`, 0 `axiom`, 0 `opaque`, 0 `native_decide`.** `main`'s proof
  (`mainStatement`) is a `by_contra` using `sequence_arithmetic_model` + `arithmetic_sequence_impossible`
  over `NumberField` structures — an unusual, analytic/number-theoretic route for a distance bound.
- The repo ships Erdos604Proof/Audit.lean with a `#print axioms` battery over main and its sub-lemmas
  (clearly intended to be built and inspected).

## Build / axioms — NOT performed
Could not `lake build` or run Audit.lean's `#print axioms`: container disk at 98% (~1.8 GB free),
Mathlib needs several GB. So I did not confirm compilation or the true axiom footprint, and I did not
audit the 48-file number-field argument behind `mainStatement` line by line.

## Verdict
Statement faithful (definitions byte-identical to FC, over ℝ²; proves exactly FC's weak n^{1-ε}
erdos_604) ✔. Non-vacuous (F is a real uniform bad-fraction quantity) ✔. Statically clean — no
sorry/axiom/opaque in the 58-file closure ✔. FC attributes the weak formulation to OpenAI and the
atlas marks it solved:1 (independent corroboration). UNCONFIRMED by me: compilation / `#print axioms`
(disk), and the correctness of the large `WeakPinned` number-field edifice behind `main`. No red flags;
looks genuine, but the load-bearing edifice is unaudited here (cf. the #52 pattern, but #604 is
OpenAI-attributed and FC-recorded, unlike #52). No claims-tracker entry for #604 to link.
