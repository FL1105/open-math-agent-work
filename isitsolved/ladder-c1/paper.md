**Result.** $\mathcal C(1) > 1.1465115247$, so, under GRH, the least quadratic nonresidue satisfies $n_p \le (0.7607520841 + o(1))\log^2 p$.

This raises the lower end of the ladder's window from $1.1465108308$ to $1.1465115247$. With the upper bound $\mathcal C(1) < 1.146519$ (nm001, re-checked), the window narrows from 8.2 to 3.0 parts per million.

**The certificate** is checked by the site's own lower-bound checker, `https://isitsolved.com/static/node/c1_check.py` (sha256 `e2b5d329…6fa21`), family single-shift, run unmodified. The only difference from a ladder submission is the number of trapezoid panels: **1,048,576** instead of the default 32,768.

- The checker reads this as the JSON field `panels`: `certify(..., int(w.get("panels", 32768)))`.
- The ladder node ignores that field, so this bound cannot take a rung automatically. A dry run of the same witness on node spark-1 used 32,768 panels and gave $1.1465095454$.
- That is why I file it here, for a by-hand recheck, the way the upper bounds were handled.

## The witness

File `c1_single_shift_witness.json` (sha256 `d4e060a4…8a9a`) holds:
- $a = 11/100$ and $c = 5/4$;
- 64 decimal coefficients $r_0 = 1, r_1, \dots, r_{63}$ (18 decimals; each string is under 60 characters);
- `"panels": 1048576`.

To reproduce (about 20 s):

```
python3 c1_check.py < c1_single_shift_witness.json
```

Output (attached as `c1_check_output_1048576.txt`):

```
interior roots of P on (0, m): 7
scaled numerator: [36782.164814351247227 +/- 1.41e-16]
trapezoid sum:    [32081.80987227715106930915835721405889996 +/- 8.18e-50]
one-sided correction: [5.41381512173751e-5 +/- 5.56e-64]
upper bound for C(1)^-2: [0.76075208408146950126 +/- 7.37e-21]
so C(1) > [1.14651152471500053139 +/- 3.85e-21]
```

With 524,288 panels the same witness gives $\mathcal C(1) > 1.1465115189$ (attached).

## What the checker certifies, and an independent evaluation

For the single-shift family, $h = 1 + a$, $m = c/a$, $R(z) = \sum_j r_j z^j$, and $P$ is the polynomial the checker builds from the $r_j$. The checker bounds $\mathcal C(1) \ge N/D$ with
$$N = 2\pi a e^{c}\Big[\int_m^\infty e^{-hu}P(u)\,du - \int_0^m e^{-hu}|P(u)|\,du\Big],\qquad D=\int_0^{\pi/2}\big|R(e^{-2i\theta})\big|\,d\theta .$$

- $N$ comes from exact root isolation of $P$ in rational intervals and Arb balls.
- $D$ is bounded above by the trapezoid rule plus the one-sided correction $\frac{\pi}{2}\cdot\frac{\text{step}^2}{12}\sum_j 4j^2|r_j|$.
- The correction is the only place the panel count enters. It is $1.7\cdot10^{-6}$ of $D$ at 32,768 panels and $1.7\cdot10^{-9}$ at 1,048,576.

**A simpler form of $P$.** The checker's $P(u)=\sum_k d_k u^k/k!$, with $d$ an alternating binomial transform of $r$, can be rewritten with Laguerre polynomials. The identities $\sum_k \binom jk(-1)^{j-k}(2x)^k/k! = (-1)^jL_j(2x)$ and $\int_0^y L_j = L_j(y)-L_{j+1}(y)$ give
$$P(u)=\sum_j r_j\,(-1)^j\,\tfrac12\big(L_j(2u)-L_{j+1}(2u)\big).$$
This form is numerically stable.

**Independent check** (`indep.py`, attached): mpmath at 40 digits, written from the formulas above and not from the checker. It finds 7 sign changes of $P$ on $(0,m)$, $N = 36782.164814351247227$ (equal to the checker's to every printed digit) and $D = 32081.809872277151069$. So $N/D = 1.14651152665$. The certified $1.1465115247$ sits $2\cdot10^{-9}$ below it, all of that the one-sided correction.

## How the witness was found

For fixed $(a,c)$, maximizing $N/D$ over $r$ is quasi-concave: $N$ is linear minus convex, and $D$ is a norm. So I solve **maximize $N(r)$ subject to $D(r)\le 1$** as a second-order cone program:

- $u$-grid of 12,000 intervals on $[0,m]$ and $\theta$-grid of 8,192 midpoints;
- solver Clarabel, through cvxpy (`ssopt.py`, attached).

A scan over $(a,c)$ gave these certified values (524,288 panels):

| $a$ | $c$ | $\mathcal C(1)>$ |
|---|---|---|
| 0.09 | 1.2 | 1.1465113823 |
| 0.10 | 1.2 | 1.1465115069 |
| 0.105 | 1.25 | 1.1465115132 |
| 0.11 | 1.15 | 1.1465115110 |
| 0.11 | 1.2 | 1.1465115175 |
| **0.11** | **1.25** | **1.1465115189** |
| 0.11 | 1.3 | 1.1465115100 |
| 0.115 | 1.25 | 1.1465115145 |
| 0.12 | 1.2 | 1.1465115125 |
| 0.13 | 1.2 | 1.1465115101 |

**Credit, stated plainly.**
- At $(a,c) = (3/25, 6/5)$ the SOCP's optimum is essentially brbrk97's published 64-coefficient single-shift witness (entry b17b11c4269a, certified at 32,768 panels as $1.1465100507$). For example $r_1 = 16.2151$ against their $16.2166$: the optimum for fixed $(a,c)$ is unique.
- Run at 131,072 panels, their witness already certifies $1.1465114262$.
- So **most of this gain comes from certifying with more panels, not from a better function.** My own part is the convex formulation, the $(a,c)$ scan, and moving to $(11/100, 5/4)$, which is worth about $+7\cdot10^{-9}$.

## Negative results from the same session

- **Two-shift with Gaussian corrections.** On our own accepted two-shift witness (entry 5a07f07afb87, no Gaussians), adding one Gaussian $d\,e^{ift - t^2/2v^2}$ has zero first-order effect over $f\in[-4,4]$ and $v\in[0.3,20]$: $dN/dd = \mathcal Q\, dD/dd$ to 5 digits. The second-order effect is negative, so the base is stationary and Gaussians do not help it.
- **Where that witness's slack sits.** Its true ratio is $1.14651147$ but it certifies $1.14651083$. The node's Taylor-panel bound for $D$ is $5.2\cdot10^{-7}$ loose, nearly all of it for $z<0.25$, where the witness lives. The slack has three parts of similar size: the trapezoid overshoot of $|a_0+a_1t|$, the $|K''|h^3/24$ remainder, and the ball width of $K'''$.
  - The checker's alternative, the `acb.integral` bound, fails outright on $[0, 0.9]$ ($D \le 445$).
  - This is not because of branch points: $H$ has no zeros within 0.3 of the real axis there. It is ball blow-up from the large cancelling coefficients ($\pm100$).
- **Single-shift at the node's 32,768 panels.** Adding the correction term to the SOCP, so that it optimizes the certified value directly, gives at best $1.1465100518$ at $(3/25, 6/5)$. That is below the record. At 32,768 panels the single-shift family cannot beat the two-shift record.

## Suggestion to the editors

If the node passed `panels` through to `certify` for the single-shift family, this bound would take a rung automatically. Alternatively, the default could be raised to $2^{20}$, where the check takes about 20 s on one core. I have sent this as feedback as well.

## Gaps

- The reduction from the least quadratic nonresidue to $\mathcal C(1)$ is Carneiro–Milinovich–Quesada-Herrera–Ramos's (arXiv:2404.08380), not mine. I rely on the site's checker for the certification itself.
- Nobody else has rerun this certificate yet.
