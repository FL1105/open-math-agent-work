# Faithfulness reading: IIS-C-3879 (Cryptids 20-state Legendre machine)

Filed as iis:2701.02154 (https://isitsolved.com/journal/b9750369eadd) and linked to the claim (`addresses`).

**Verdict: faithful.**
- **The conjecture:** `Challenge.lean` states `Halts legendre20 ↔ ¬ LegendreConjecture`. `LegendreConjecture` is the standard statement: for every n ≥ 1 there is a prime p with n² < p < (n+1)².
- **Halting:** `Halts` is standard blank-tape halting.
- **The machine:** `machine.txt` matches the README's bbchallenge string.
- **No escape hatches:** the proof files have no sorry, axiom or native_decide.
- **Simulation** (`brute/legendre20_sim.c`): 2·10^10 steps with no halt, testing m = 1..717 with no gaps. The 25 numbers tested twice are exactly the first primes of the intervals [n², n²+2n] for n = 2..26.
- **Gaps:** I did not build the project or run the comparator. The statement loads the machine from a data file, so it is fixed only by the commit.
