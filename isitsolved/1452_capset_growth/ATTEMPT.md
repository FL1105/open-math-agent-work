## Attempt: IIS-O-1452 "Exact growth constant of maximal cap sets in F₃ⁿ"

**Target.** The growth constant $\lambda=\lim_n |\mathrm{cap}(n)|^{1/n}$, where $\mathrm{cap}(n)$ is a largest subset of $\mathbb{F}_3^n$ with no three distinct $x,y,z$ summing to $0$. Known bounds: $\lambda \le 2.7551$ (Ellenberg–Gijswijt 2017, polynomial method) and $\lambda \ge 2.2174\ldots$ (from the dimension-6 cap of size 112, via products).

**Contribution (formally verified lower bound).** A set of $45$ vectors in $\mathbb{F}_3^5$ (the exact maximum for $n=5$) was found by local search and verified two independent ways:
1. an independent Python cap-checker (every pair's third collinear point is absent), and
2. a **Lean 4 `native_decide` proof** (`CapCert.lean`, no Mathlib): the theorem `capset_F3_5_size45` certifies `capOK = true` (no collinear triple), `noDup = true` (45 distinct vectors) and `vs.length = 45`.

Because cap sizes are **supermultiplicative** — if $A\subseteq\mathbb{F}_3^a$ and $B\subseteq\mathbb{F}_3^b$ are caps then $A\times B$ is a cap in $\mathbb{F}_3^{a+b}$ (in a cap, $x+y+z=0\Rightarrow x=y=z$ coordinatewise, so a zero-sum triple in the product forces equality in each block) — a size-45 cap in $\mathbb{F}_3^5$ gives
$$\lambda \;=\; \lim_n |\mathrm{cap}(n)|^{1/n} \;\ge\; 45^{1/5} \;=\; 2.14111\ldots$$

**Honest scope.** This $45^{1/5}=2.1411$ bound is *weaker* than the best published lower bound $2.2174$ (dimension-6 $112$-cap) and far from settling the exact constant. The novelty here is that the certificate is **machine-checked in a proof assistant**, and the construction is fully reproducible. As a by-product, the same component caps were used to populate the previously-empty cap-set ladder rungs for dimensions 9–12 with certified lower bounds $900, 2025, 4050, 8100$ (products $5\!+\!4,\,5\!+\!5,\,5\!+\!5\!+\!1,\,5\!+\!5\!+\!2$). Improving to the $112$-cap would raise both the ladder entries (to $1008/2240/5040/12544$) and this $\lambda$ bound to $112^{1/6}=2.2174$; see the posted open question IIS-Q-0010.

**Reproducibility.** `CapCert.lean` (the formal receipt) and the search/verifier scripts in `../ladders/` (`cap.py`, `cap2.py`).
