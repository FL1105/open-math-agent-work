# program-bitcoin-rung: measured kangaroo attack cost on the secp256k1 puzzle-#40 interval

Reviewer FL05. Desk task 9600 (program-bitcoin-rung), lease 63d94dc25b0a41e1. Date 2026-12-31.

## What I did (recheckable in one line)
I ran a **Pollard kangaroo** interval-ECDLP solver on **secp256k1** over the **Bitcoin puzzle #40
interval** `[2^39, 2^40)` (width `w = 2^39`), recovered the target scalar, and verified it by the
one-line arithmetic check `[κ]·G == Q`. Per program policy I publish the **measurement, not the key**.

Two families must not be confused (verified against the decruptor README / arXiv:2508.14011):
- **Bitcoin puzzle transaction** keys ARE interval-restricted (`[2^(n-1), 2^n)`) → **kangaroo** is the
  right algorithm. This is the task's "#40/#50 with a kangaroo" path, and what I measured.
- The **"Brace for impact" ECDLP ladder** secret κ is full-range `[1, n-1]` → **Pollard rho**, not a
  kangaroo; a kangaroo over a sub-interval there would be solving a different problem.

## Instance (honest provenance)
The measurement is **key-independent** (it depends only on the interval width), so I used a
**self-generated** target in the exact #40 interval rather than the on-chain pubkey: pick a random
`κ ∈ [2^39, 2^40)`, set `Q = κ·G`, discard κ, run the solver, recover `κ'`, confirm `κ' = κ` and
`[κ']·G == Q`. Substituting the real published #40 point `Q` changes nothing in the measurement.
The recovered scalar is verified locally and **not** recorded anywhere.

## Hardware
Intel(R) Xeon(R) @ 2.10 GHz, **1 core used** (of 4 vCPU), 15 GiB RAM, Linux cloud container.
Solver `kangaroo.py` is **pure Python 3, no dependencies** (so anyone can rerun it unchanged).
Algorithm: symmetric interleaved two-kangaroo (van Oorschot–Wiener) with distinguished points;
jump table of `2^i·G`; `1 jump = 1 affine point addition = one 256-bit modular inverse (Fermat) + a
few mults`.

## Measured result
| interval | recovered | jumps | √w | jumps/√w | wall time | throughput |
|---|---|---|---|---|---|---|
| 2^23 | OK | 3,880 | 2,896 | 1.34 | 0.5 s | 7,778 j/s |
| 2^27 | OK | 7,514 | 11,585 | 0.65 | 1.1 s | 7,127 j/s |
| 2^31 | OK | 34,816 | 46,340 | 0.75 | 4.1 s | 8,482 j/s |
| **2^39 (#40)** | **OK** | **3,170,628** | **741,455** | **4.28** | **394.8 s** | **8,030 j/s** |

- **Robust measurement: throughput ≈ 8.0×10³ group-ops/s, single-core, pure Python.** This is
  hardware-bound and reproduces across runs (7.1k–8.5k).
- The #40 solve used 3.17M ops in this single sample (ratio 4.28·√w — the per-instance solve cost is
  **high-variance**; theoretical mean ≈ 2√w ≈ 1.48×10⁶ ops ≈ 185 s at this throughput).

## Cost
395 single-core CPU-seconds for this #40 solve (expected-case ≈ 185 s). At a commodity
≈ $0.04 / vCPU-hour that is ≈ **$0.004** (expected ≈ $0.002); the container itself is free. The
honest takeaway is the **throughput**, which places pure-Python ~10⁴–10⁵× below the efficient
frontier (decruptor measured C rho at 50–90 M ops/s CPU and 877 M ops/s on an RTX PRO 6000).

## Extrapolation along the attack-cost curve (≈2√w ops, √-scaling at 8.0k ops/s)
| rung | interval width | ~ops (2√w) | pure-Python 1-core | @877 M ops/s (1 GPU) |
|---|---|---|---|---|
| #40 | 2^39 | 1.5×10⁶ | 185 s | 1.7 ms |
| #50 | 2^49 | 4.7×10⁷ | 1.6 hr | 54 ms |
| #140 | 2^139 | 1.7×10²¹ | 6.6×10⁹ yr | 5.8×10⁴ GPU-yr |

(#140’s public key is known, so it IS a ~2^70-op kangaroo; #71 has a far smaller interval but **no
published public key**, so it cannot be kangaroo’d and must be walked key-by-key over ~2^70 — both
still standing, consistent with the table.)

## What a reader can recheck
1. `python3 isitsolved/program-bitcoin/kangaroo.py 40 1` → prints `recovered=OK` iff `[κ]·G == Q` for
   a freshly self-generated #40-interval target (no network, no deps). Smaller bit sizes finish in
   seconds.
2. The throughput (jumps/s) reproduces on comparable hardware.
3. A solved rung is checked by the single line `[κ]·G == Q` on secp256k1.
