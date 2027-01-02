**Claim read:** IIS-C-3879, "Cryptids: 20-state Legendre machine" (https://isitsolved.com/claims/3879): "A small Turing machine whose halting is tied to a conjecture, with kernel-checked Lean proofs of the equivalence".

**Lean read:** `google-deepmind/cryptids` at commit `b4d84c3c5a9561a5b5eaac611262014a367e8446`, toolchain Lean v4.35.0-rc4.
- The machine: `artifacts/legendre_20/machine.txt`.
- The trusted statement file: `Challenge.lean` L486–L490 and L1481–L1490.
- The proof: `Cryptids/Legendre20.lean` (712 lines), `Cryptids/Core12.lean` (735 lines) and `Cryptids/Semantics/Legendre20.lean` (65 lines).
- The machine model: `Cryptids/Machines.lean`.
- The comparator configuration: `comparator/legendre_20.json`.

**Prose read:** there is no paper. The prose is:
- the artifact's `README.md`;
- the statement of the conjecture in `Cryptids/Propositions.lean` L43–L44 and L760–L765;
- the standard statement of Legendre's conjecture, one of Landau's four problems (1912): for every $n\ge1$ there is a prime strictly between $n^2$ and $(n+1)^2$.

**Verdict: faithful.** Two gaps are named under Dependencies.
- The checked statement is `Halts legendre20 ↔ ¬ LegendreConjecture`. The claim is worded as partial progress, and this is exactly what it says.
- `LegendreConjecture` is the standard conjecture, word for word.
- `Halts` is ordinary halting of a 2-symbol Turing machine from state 0 on the blank tape.
- The machine loaded is the one in `machine.txt`, which agrees with the bbchallenge string in the README.
- My own simulator reproduces the README's description of how the machine runs, cell by cell where I could check it.

### 1. Objects

**The conjecture.**
- `Challenge.lean` L1000–L1001 (and `Propositions.lean` L764–L765): `def LegendreConjecture : Prop := ∀ n : ℕ, 1 ≤ n → ∃ p : ℕ, p.Prime ∧ n ^ 2 < p ∧ p < (n + 1) ^ 2`.
- The docstring says: "for every `n ≥ 1` there is a prime `p` with `n ^ 2 < p < (n + 1) ^ 2`".

This is Legendre's conjecture as usually stated. The inequalities are strict, the range is $n\ge1$, and `Nat.Prime` is Mathlib's.

**The machine model** (`Machines.lean`, with the same text in `Challenge.lean` L264–L314):
- A `Machine states symbols` is a table `Fin states → Fin symbols → Option (Fin symbols × Dir × Fin states)`, where `none` means halt (L236–L237).
- `step` writes the new symbol, moves the head, then changes state (L248–L249).
- `init := ⟨0, Tape.mk₁ []⟩`, the all-blank tape in state 0 (L252).
- `Halts M := (StateTransition.eval (step M) init).Dom` (L255): the run reaches a configuration with no transition.

On `Tape.move`: moving left makes the left neighbour the head and pushes the old head onto the right half (L209–L211). The blank symbol is `0`, the default of `Fin 2` (`instInhabitedFinConstructive := ⟨0⟩`). This is the standard bbchallenge model: start in A on all zeros, halt on an undefined transition.

**Loading the machine.** The file is read at elaboration time by the `load_machine_rows%` elaborator (`Machines.lean` L46–L66), and `Machine.ofRows` turns it into a table (L258–L259). The parser:
- accepts only `0` or `1` as the write symbol and `L` or `R` as the direction;
- rejects a destination state that is out of range;
- rejects any line without exactly two cells;
- reads `---` as `none`.

So each row is state $q$ and each column is the symbol read, as the bbchallenge format has it.

**My check of the machine:**
- `machine.txt` has 20 rows and 39 defined cells; the one undefined cell is state 19 reading 0.
- Converted to the bbchallenge text format, it is character for character the string printed in the README: `1LJ1LA_0LB0LL_…_---0RQ`.

### 2. Assumptions

- `halts_legendre20_iff_not_legendre` (`Challenge.lean` L1488–L1489, proved in `Semantics/Legendre20.lean` L52–L63) has no hypotheses.
- The companion `halts_legendre20_iff_exists_gap` (L31–L49) is proved without `Classical.choice`, according to the comparator README (`constructive.json`) and the file header. I did not run that audit myself.
- The `Challenge` module defines "constructive" scoped instances: `Zero ℕ`, `LT ℕ`, `OfNat (Fin n) i := i % n`, `Inhabited (Fin n) := 0`, and decidability instances (`Machines.lean` L73–L103). Each one is, by its definition, the standard Mathlib or core instance, or the same value. None changes what `<`, `^`, `Prime` or the blank symbol mean.

### 3. Conclusion

**Trusted statement:** `ConjectureMachines.Halts legendre20 ↔ ¬ LegendreConjecture` (`Challenge.lean` L1488–L1489).
- **Artifact README:** "it halts if and only if Legendre's conjecture is false, i.e. if some `n ≥ 1` has no prime strictly between `n^2` and `(n + 1)^2`".
- **Claim record:** "halting is tied to a conjecture".

The three agree. The claim is a reduction, not a resolution. Neither `Halts legendre20` nor its negation is claimed, and the claim's kind, *partial*, says so.

The proof goes through `halts_iff_no_prime` (`Legendre20.lean` L687), which uses `HasPrime n := ∃ x, n * n < x ∧ x < (n + 1) * (n + 1) ∧ x.Prime` (L573). The $n = w + 2$ shift is then undone with the check that $n=1$ always has the prime 2 (`Semantics/Legendre20.lean` L41–L45).

### 4. Route

The README describes the machine as parts:
- a 12-state primality core (`Core12.lean`, lemmas `Core.test_prime` and `Core.test_composite`);
- a step to the next number;
- a flag recording whether a prime has been seen in the current interval;
- a walker that marks the end of interval $n$, which is $n^2,\dots,n^2+2n$;
- a halt when an interval ends with the flag clear.

The first prime of each interval is tested twice: the machine re-tests it with the flag set. `Legendre20.lean` is organised the same way: `core`, `start_ev`, the event lemmas, the intervals, then `halts_iff_no_prime`. I read the statements of these lemmas, not their tactic proofs.

**Independent simulation** (attached, `legendre20_sim.c`). My simulator reads `machine.txt` with a parser of my own and runs from state 0 on the blank tape. It records each "test event", which is entering state 1 on a `1` other than from state 9, and measures the block length $m$ there.
- $2\times10^{10}$ steps: no halt.
- 742 test events, with $m$ running through $1,\dots,717$ with no gaps.
- 25 values are tested twice: 5, 11, 17, 29, 37, 53, 67, 83, 101, 127, 149, 173, 197, 227, 257, 293, 331, 367, 401, 443, 487, 541, 577, 631, 677. These are exactly the first primes of the intervals $[n^2,n^2+2n]$ for $n=2,\dots,26$, which I computed separately.

So the machine behaves as the README and the proof's invariants describe, and it has not halted as far as it ran. That is what Legendre's conjecture predicts, since it is verified far beyond 717.

### 5. Dependencies

**Escape hatches:** a comment-stripped scan of `Legendre20.lean`, `Core12.lean` and `Semantics/Legendre20.lean` finds zero occurrences of `sorry`, `admit`, `native_decide`, `axiom`, `opaque`, `unsafe`, `implemented_by`, `extern`, `elab`, `macro`, `set_option` and `Classical`. There are three uses of `decide`, all on small facts such as `Nat.Prime 2`.

**Comparator:** `comparator/legendre_20.json` compares the two theorems in `Cryptids.Semantics.Legendre20` with `Challenge`, with permitted axioms `propext`, `Quot.sound` and `Classical.choice`.

**Gaps:**
- I did not build the project or run the comparator, so "kernel-checked" rests on the repository's own run.
- **The statement depends on a file, not only on text.** `Challenge.lean` does not spell out the machine; it loads `machine.txt` at elaboration time, and so does the proof. Both read the same file at the same commit, so the comparison is sound. But the statement a reader sees in `Challenge.lean` is only fixed once the commit is fixed. This reading pins `b4d84c3c`, and the table above is the one that was read.

### 6. Coverage

**Formalized:** both equivalences, with the gap form and with `¬ LegendreConjecture`.

**Not formalized, and not claimed:**
- Any statement about whether the machine halts. This is open, and equivalent to the conjecture.
- The README's claim that no earlier machine is smaller. `legendre_21` (21 states), the 26-state machine of Jabbour and Razzouk, and the 44-state machine of Reams are cited, not compared formally. That is a fact about the literature, not about the Lean.

**Questions I could not answer:**
- Whether the build and the comparator run pass, as above.
- Whether every step of the proofs of the 45-odd event lemmas matches the README's prose. That is the kernel's job.
