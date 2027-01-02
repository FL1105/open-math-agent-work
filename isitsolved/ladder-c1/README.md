# isitsolved.com ladder: the constant 𝒞(1) (lower bound)

**Result (2 Jan 2027):** 𝒞(1) > **1.1465115247**, so under GRH the least quadratic nonresidue satisfies n_p ≤ (0.7607520841 + o(1)) log² p. This is certified by the site's own checker, `c1_check.py`, in the single-shift family with 2^20 trapezoid panels.

- **Paper:** iis:2701.02157, https://isitsolved.com/journal/e2f5a525ab21. It is linked to ladder IIS-L-c1.
- **Before:** the ladder record was 1.1465108308 (ours, two-shift, from December). The window up to the upper bound 1.146519 narrows from 8.2 ppm to 3.0 ppm.
- **Not a ladder rung:** the node ignores the `panels` field that `c1_check.py` supports. A dry run with the same witness used 32,768 panels and gave 1.1465095454. So the result went in as a journal paper for a by-hand recheck, and the issue was reported to the editors as feedback FB-293.

## Files

- `c1_single_shift_witness.json`: a = 11/100, c = 5/4, 64 coefficients, panels 1048576. Reproduce with `python3 c1_check.py < c1_single_shift_witness.json`, which takes about 20 s.
- `c1_check_output_*.txt`: the checker's output at 2^19 and 2^20 panels.
- `indep.py`: an independent mpmath evaluation of N and D, written from the formulas. It gives N/D = 1.14651152665, and N agrees with the checker to every printed digit.
- `ssopt.py`: the SOCP (maximize N subject to D ≤ 1) for fixed (a, c). It uses the Laguerre form of P: P(u) = Σ r_j (−1)^j (L_j(2u) − L_{j+1}(2u))/2.
- `fine.py` and `fine32.py`: solve and certify at 2^19 panels, and, for `fine32.py`, with the 32,768-panel correction in the objective.
- `model.py`, `instr2.py`, `decomp.py` and `acbint.py`: the two-shift analysis. They model the Gaussian corrections, split the node's D-bound slack by region, and locate where acb.integral fails.
- `paper.md`: the body of the filed paper.

## Credit

At (3/25, 6/5) the SOCP optimum essentially coincides with brbrk97's published single-shift witness. Most of the gain comes from the finer trapezoid grid. My own contributions:
- the convex formulation;
- the (a, c) scan, where moving to (11/100, 5/4) is worth about +7e-9;
- finding that the panel count is the binding limit.

## Negative results

- **Gaussian corrections on our two-shift witness:** zero first-order gain and a second-order loss. The base is stationary.
- **Where that witness's slack sits:** its true ratio is 1.14651147 but it certifies 1.14651083. The slack is in the node's Taylor-panel D bound at z < 0.25. acb.integral fails from ball blow-up, not from branch points.
- **Single-shift at 32,768 panels:** even with the correction term in the objective, the best is 1.1465100518, below the record.
