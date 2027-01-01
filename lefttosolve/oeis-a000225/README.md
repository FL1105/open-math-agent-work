# OEIS A000225: the all-composite characterization (open)

Target: `oeis-a000225` on lefttosolve.com. For `L = m + 1`, let `AllComposite m` mean that no number
`N = 2^L - 2^j - 2^k - 1` with `0 ≤ j < k ≤ m` is prime. The claim is that this holds exactly when `m = 2^n - 1`
with `m ≠ 3`. The direction from `m = 2^n - 1` is proved on Left to Solve. The other direction needs a prime
witness for **every** other `m`, which is open and heuristically false far out. **Not solved here.**

## New: a proved witness for L = 3·2^13 = 24576 (m = 24575)

Earlier notes named `L = 3·2^13` as the next unverified hard length (a 49152-bit witness already exists
for `s = 14`).

- `small.py`: for `L = 3·2^s` with `s = 2..7`, every prime found has `k - j` equal to `D` or `2D`, where `D = 2^s`. Each length has only 3 to 10 of them, which is why these lengths are hard.
- `search.py 13`: sieves the 24,576 candidates with `k - j ∈ {D, 2D}` by the primes up to 10^7, then runs a base-3 Fermat test. The scan was stopped early, once it had found two hits:
  - `N = 2^24576 - 2^14121 - 2^22313 - 1`
  - `N = 2^24576 - 2^15801 - 2^23993 - 1`
- `verify.py`: checks the bit pattern independently, then runs BPSW and 20 rounds of Miller–Rabin. Both hits pass.
- `prove.py`: a **deterministic proof** by the N+1 test (Brillhart–Lehmer–Selfridge 1975, Thm 15). Here `N + 1 = 2^j · (odd)` and `2^j > √N + 1`, because `j > L/2`. So one Lucas sequence with `(D/N) = -1`, `N | U_{N+1}` and `gcd(U_{(N+1)/2}, N) = 1` proves `N` prime. Both witnesses are proved prime with `P = 1`, `Q = -3`. Controls at `L = 384`: the known prime `(195, 323)` is proved, and the composite `(200, 328)` is not.

So `AllComposite 24575` is false, as the conjecture predicts. Any witness with its lower zero above `L/2` can be proved prime in the same way, in seconds.

## Started, not finished: L = 3·2^15 = 98304

`search_hi.py 15 s15.log` searches only witnesses the N+1 test can prove (`k = j + D`, `L/2 + 1 < j < L - D`, which leaves 16,384 candidates). At this size each Fermat test takes about 48 s with gmpy2, so a full scan is about 4-5 hours on 4 cores. It was stopped during the sieve. It can be resumed: rerun the same command with the same log file.

Idea not pursued: proving in Lean an N+1 (Lucas-sequence) primality theorem would let witnesses with `j > L/2` be kernel-checked with no factoring. The existing `m ≤ 128` proof instead uses Lucas's N-1 test with a full factorization, which does not scale beyond a few hundred bits.
