# Maintainer note: a reformulation / equivalence-not-formalized gap in several "solved via Lean" Erdős entries

Reviewer: FL05 (isitsolved desk task `erdos-lean-review`, task 698). Date: 2026-12-30.
Scope: seven Lean proofs linked from erdosproblems.com / Formal Conjectures (FC) entries, read
statically (import-closure + definition comparison). Reports: iis:2612.02087–02093.

## TL;DR
This is a **transparency / verification-hygiene** observation, **not** a claim that any proof is
wrong. Across the seven entries I read, a recurring pattern is that the entry is marked *solved* and
carries a `formal_proof using lean4` annotation, but **the Lean file does not prove the pinned FC
declaration**. Instead it proves the author's/organization's *own* restatement of the problem, and
the equivalence "FC statement ↔ repo statement" is left **trusted rather than machine-checked**. In
the clearest cases FC's own declaration body is literally `:= by sorry`. I recommend surfacing this
distinction in the atlas and, ideally, requiring a Lean bridge lemma.

## Why it matters
A reader who trusts the green "solved + formal proof" badge may reasonably believe a machine has
checked a proof *of the catalogued statement*. In the reformulation cases what a machine has checked
(assuming it compiles — see caveat) is a proof of a *different, human-asserted-equivalent* statement.
The equivalence is usually mathematically immediate, but it is exactly the kind of step formalization
exists to remove from the trusted base — and in one case (#130) the repo's statement is built on
entirely custom types with **no** Lean connection to the FC declaration at all.

## The three categories I found

### A. Pinned FC statement is `sorry`; repo proves its own formulation; link is annotation-only
- **#3** (AP conjecture that a set of positive density / `∑1/a=∞`-type contains 3-APs; $5000):
  iis:2612.02087. Faithful restatement, proof statically clean (OpenAI), but FC's `erdos_3` is
  `sorry` and the OAI theorem is over OAI's own definitions; equivalence not formalized.
- **#138** (van der Waerden `W(k)^{1/k} → ∞`; $500): iis:2612.02093. OAI's `W r k =
  sInf {N | 0 < N ∧ IsRamsey (Fin r) k N}` **is** the genuine van der Waerden number (= FC's
  `monoAPNumber 2` up to 0-vs-1 indexing), and I checked the internal `CyclicAvoids`/transfer defs
  are honest (no weakened AP notion). But FC's `erdos_138` body is `sorry`; the proof is linked only
  by the `formal_proof using lean4` annotation. No `OAI.W = FC.monoAPNumber` bridge lemma exists.
- **#130** (integer-distance graphs, chromatic number; no prize): iis:2612.02090. The repo proves a
  **reformulation over custom types** (`Point := ℝ×ℝ`, custom `GeneralPosition`/`Adjacent`/
  `HasKColoring`) with **no Lean bridge** to the pinned FC statement. Hand-checked correct and
  non-vacuous, but there is nothing machine-checked tying it to FC.

### B. Repo re-declares the FC definitions locally (byte-identical), rather than importing FC
- **#604** (pinned distinct distances, weak `n^{1-ε}`; $500): iis:2612.02091. Repo re-declares
  `distinctDistancesFrom` / `pinnedDistinctDistances`; byte-identical to FC over `ℝ²`. Honest, but a
  local copy is not the same *declaration* as FC's, so again no Lean-level identity.
- **#588** (`f_k(n) = o(n²)`; $100): iis:2612.02089. Definitions byte-identical to FC @e028240;
  corroborated ("Left to Solve" accepted). Mildest case.

### C. Not a reformulation issue — a *verifiability* issue
- **#52** (sum–product / `max(A+A, A·A)`; $250): iis:2612.02088. Statement faithful, but the proof
  rests on a 617-file closure (585 files of an `OAI.NumberTheory` Vojta/ABC edifice) that is
  uncorroborated (atlas `solved:0`) and that I could not build. Static scan clean, but this one's
  risk is "large unverified dependency," distinct from the reformulation gap.
- **#708** (Gallai/Erdős–Surányi interval-product `g(n) ≤ 2n`; $100): iis:2612.02092. The clean
  counter-example to the pattern: no FC statement exists yet (bridge is a *pending* FC PR), the
  repo's own `Statement.lean` faithfully encodes the problem, and `Proof.lean` proves it with real
  terms in a self-contained 29-file closure (0 sorry/axiom/opaque). Shows the gap is avoidable.

## Important caveat on my evidence
I could **not compile** any of these or run `#print axioms`: the review container's disk was at ~98%
(~1.8 GB free) and a Mathlib build needs several GB. "Statically clean" above means I computed each
theorem's import closure and scanned it for `sorry`, `axiom`, `opaque`, `native_decide`, `sorryAx`,
`@[implemented_by]`, `@[extern]`, `unsafe` — it is **not** a compile and **not** an axiom-footprint
check. A dead-code `sorry` in an unimported file (e.g. the `Challenge.lean` placeholders in several
repos) was excluded because it is outside the proof's closure, but only a real build confirms that.

## Suggestions
1. **Distinguish badges.** In the atlas/entry metadata, separate "FC's pinned declaration is proved
   sorry-free" from "an external Lean proof of a claimed-equivalent statement is linked." The current
   single *solved + formal_proof* presentation conflates them.
2. **Require (or record the absence of) a bridge lemma.** For each `formal_proof using lean4`, the
   gold standard is a checked `theorem bridge : FC.<decl> ↔ <repo decl>` (or a definitional equality
   `FC.W = Repo.W`). Where it is missing, label the entry "equivalence not formalized."
3. **Flag the sorry-bodied FC declarations.** #3, #130, #138 have FC declaration bodies that are
   `sorry`; a reader can mistake the annotation for a proof of that declaration.
4. **Run `lake build` + `#print axioms` on each linked proof** on a machine with the Mathlib cache,
   and record the axiom footprint in the entry. This is the single highest-value check and is exactly
   what I was unable to do. Prioritize the high-value / high-surprise ones: #138 (a superexponential
   van der Waerden lower bound — extraordinary and worth a human read of the construction) and #52
   (the large uncorroborated edifice).

None of the above asserts a proof is incorrect. The point is only that the trusted base for several
"solved" entries currently includes an unformalized equivalence (and, for all of them in my pass, an
unrun compiler), and that this is cheap to make explicit.
