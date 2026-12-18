#!/usr/bin/env python3
"""Small-case data for Conjecture 3 of arXiv:2512.10413 (Hodor-Sordyl).

Conjecture 3 (paraphrase): there is a single function f : N -> N such that every poset P
has a local realizer of frequency exactly ldim(P) and size at most f(dim(P)). The point of
interest is therefore, for a poset P:

    dim(P)   = Dushnik-Miller dimension (min # full linear extensions realizing P),
    ldim(P)  = local dimension (min frequency over local realizers),
    sigma(P) = min SIZE (number of partial linear extensions) among local realizers that
               achieve the optimal frequency ldim(P).

Conjecture 3 says sigma(P) is bounded by a function of dim(P) alone. The hard/interesting
regime is posets with ldim(P) < dim(P) (achieving the lower frequency needs partial, not
full, extensions). This module computes the triple exactly for small posets with z3, and
independently re-verifies every realizer it finds with the general checker below, so an
upper bound it prints is a verified certificate, never solver output taken on faith.

Method. For a fixed number of parts K we encode "is there a local realizer with K parts and
max frequency F" in z3 (each part is a partial linear extension = integer positions
respecting the poset on the elements it contains) and MINIMIZE F. Sweeping K upward:
  - ldim(P)  = min over K of minF(K)   (minF is non-increasing in K: empty parts are free),
  - sigma(P) = the smallest K at which minF(K) first equals ldim(P).
Because minF is non-increasing and bounded below by 2 (any incomparable pair forces >=2),
the sweep stops at the frequency-2 floor or when minF plateaus; a hard part-cap bounds the
lower-bound claim (flagged in output when the cap is hit before the floor).

Usage:
  python3 conj3_data.py selftest        # validate dim/ldim on posets with known values
  python3 conj3_data.py table           # compute + print the small-case table (JSON too)
"""
import sys, json, itertools, time

try:
    import z3
except Exception:
    z3 = None


# ----------------------------- poset representation -----------------------------
class Poset:
    """Ground set 0..n-1 with a strict order given by `less` = {(x,y): x <_P y}."""
    def __init__(self, n, less, name=""):
        self.n = n
        self.less = set(less)
        self.name = name
        self._close()

    def _close(self):
        # transitive closure, so `less` is a genuine strict partial order
        less = set(self.less)
        changed = True
        while changed:
            changed = False
            for (a, b) in list(less):
                for (c, d) in list(less):
                    if b == c and (a, d) not in less and a != d:
                        less.add((a, d)); changed = True
        for (a, b) in less:
            assert (b, a) not in less, f"not antisymmetric: {a},{b} in {self.name}"
        self.less = less

    def comparable(self, x, y):
        return (x, y) in self.less or (y, x) in self.less

    def incomp_ordered(self):
        """Ordered incomparable pairs (x,y), x!=y, both orientations present."""
        return [(x, y) for x in range(self.n) for y in range(self.n)
                if x != y and not self.comparable(x, y)]

    def comparable_pairs(self):
        return list(self.less)  # (x,y) with x<y


# ----------------------------- general realizer checker -----------------------------
def check_realizer(P, ples):
    """Independent check that `ples` (list of lists of elements) is a local realizer of P.
    Returns (ok, frequency, reason). Mirrors the B_n checker but for an arbitrary poset."""
    n = P.n
    pos = []
    for p in ples:
        if len(set(p)) != len(p):
            return False, None, "duplicate element in a part"
        for e in p:
            if e < 0 or e >= n:
                return False, None, "element out of range"
        pos.append({e: i for i, e in enumerate(p)})
    # each part must respect the poset on the elements it contains
    for k, d in enumerate(pos):
        for (x, y) in P.less:
            if x in d and y in d and not (d[x] < d[y]):
                return False, None, f"part {k} reverses comparable {x}<{y}"
    # every pair co-occurs; incomparable pairs witnessed both ways; comparable never reversed
    for x in range(n):
        for y in range(x + 1, n):
            xb = any((x in d and y in d and d[x] < d[y]) for d in pos)  # x before y somewhere
            yb = any((x in d and y in d and d[y] < d[x]) for d in pos)  # y before x somewhere
            if P.comparable(x, y):
                less_xy = (x, y) in P.less
                if less_xy and not (xb and not yb):
                    return False, None, f"comparable {x}<{y} not witnessed/clean"
                if (not less_xy) and not (yb and not xb):
                    return False, None, f"comparable {y}<{x} not witnessed/clean"
            else:
                if not (xb and yb):
                    return False, None, f"incomparable {{{x},{y}}} missing an orientation"
    freq = 0
    for e in range(n):
        c = sum(1 for d in pos if e in d)
        freq = max(freq, c)
    return True, freq, "ok"


# ----------------------------- z3: Dushnik-Miller dimension -----------------------------
def dimension(P, kmax=12):
    """Exact dim(P): min # of full linear extensions L_1..L_K with intersection P."""
    n = P.n
    incs = P.incomp_ordered()
    if not incs:
        return 1  # a chain (or singleton)
    for K in range(2, kmax + 1):
        s = z3.Solver()
        posv = [[z3.Int(f"p_{k}_{e}") for e in range(n)] for k in range(K)]
        for k in range(K):
            for e in range(n):
                s.add(posv[k][e] >= 0, posv[k][e] < n)
            s.add(z3.Distinct(posv[k]))
            for (x, y) in P.less:
                s.add(posv[k][x] < posv[k][y])
        # every incomparable unordered pair reversed in some extension (both orders appear)
        done = set()
        for (x, y) in incs:
            if (y, x) in done:
                continue
            done.add((x, y))
            s.add(z3.Or([posv[k][x] < posv[k][y] for k in range(K)]))
            s.add(z3.Or([posv[k][y] < posv[k][x] for k in range(K)]))
        if s.check() == z3.sat:
            return K
    return None  # exceeded kmax


# ----------------------------- z3: feasibility of a freq-<=F realizer with K parts ---------
def feasible(P, F, K, timeout_ms=120000):
    """Is there a local realizer of P with K parts and max frequency <= F?
    Returns (status, ples): status in {"sat","unsat","unknown"}; ples the witness if sat.
    Empty/size-1 parts are allowed but useless, so feasibility is monotone in K."""
    n = P.n
    s = z3.Solver()
    s.set("timeout", timeout_ms)
    inv = [[z3.Bool(f"in_{k}_{e}") for e in range(n)] for k in range(K)]
    pos = [[z3.Int(f"q_{k}_{e}") for e in range(n)] for k in range(K)]
    for k in range(K):
        for e in range(n):
            s.add(pos[k][e] >= 0, pos[k][e] < n)
        for e in range(n):
            for e2 in range(e + 1, n):
                s.add(z3.Implies(z3.And(inv[k][e], inv[k][e2]), pos[k][e] != pos[k][e2]))
        for (x, y) in P.less:
            s.add(z3.Implies(z3.And(inv[k][x], inv[k][y]), pos[k][x] < pos[k][y]))
    for x in range(n):
        for y in range(x + 1, n):
            xb = z3.Or([z3.And(inv[k][x], inv[k][y], pos[k][x] < pos[k][y]) for k in range(K)])
            yb = z3.Or([z3.And(inv[k][x], inv[k][y], pos[k][y] < pos[k][x]) for k in range(K)])
            if P.comparable(x, y):
                s.add(xb if (x, y) in P.less else yb)
            else:
                s.add(xb); s.add(yb)
    for e in range(n):
        s.add(z3.Sum([z3.If(inv[k][e], 1, 0) for k in range(K)]) <= F)
    r = s.check()
    if r == z3.sat:
        m = s.model()
        ples = []
        for k in range(K):
            elems = [e for e in range(n) if z3.is_true(m[inv[k][e]])]
            elems.sort(key=lambda e: m[pos[k][e]].as_long())
            if len(elems) >= 2:
                ples.append(elems)
        return "sat", ples
    return ("unsat" if r == z3.unsat else "unknown"), None


def freq_cap(F, n):
    """Sound part-count cap for deciding a frequency-<=F realizer: useful parts have >=2
    elements, so total incidences <= F*n give at most floor(F*n/2) parts."""
    return max(2, (F * n) // 2)


def ldim_sigma(P, timeout_ms=120000):
    """RIGOROUS ldim and sigma via the sound part-count cap.
      ldim = least F>=2 with a freq-<=F realizer (F-1 shown infeasible at its sound cap);
      sigma = least #parts achieving freq <= ldim.
    Every sat realizer is independently re-verified. lb='exact' when both the feasibility
    at ldim and the infeasibility at ldim-1 are decided (no z3 'unknown')."""
    n = P.n
    if not P.incomp_ordered():
        return {"ldim": 1, "sigma": 1, "realizer": [list(_chain_order(P))], "lb": "exact"}
    exact = True
    ldim = None; ldim_ples = None
    prev_unsat = True  # F=1 is infeasible whenever an incomparable pair exists
    for F in range(2, n + 1):
        st, ples = feasible(P, F, freq_cap(F, n), timeout_ms)
        if st == "sat":
            ok, fr, reason = check_realizer(P, ples)
            assert ok and fr <= F, f"bad realizer {reason} ({P.name}, F={F})"
            ldim = F; ldim_ples = ples
            if not prev_unsat:
                exact = False  # F-1 was 'unknown', not a clean infeasibility
            break
        prev_unsat = (st == "unsat")
    if ldim is None:
        return {"ldim": None, "sigma": None, "realizer": None, "lb": "unresolved"}
    # sigma: least #parts reaching freq <= ldim (feasibility monotone in K)
    sigma = None; sigma_ples = ldim_ples
    for K in range(2, freq_cap(ldim, n) + 1):
        st, ples = feasible(P, ldim, K, timeout_ms)
        if st == "sat":
            ok, fr, reason = check_realizer(P, ples)
            assert ok and fr <= ldim, f"bad sigma realizer {reason} ({P.name}, K={K})"
            sigma = K; sigma_ples = ples
            break
        if st == "unknown":
            exact = False
    return {"ldim": ldim, "sigma": sigma, "realizer": sigma_ples,
            "lb": "exact" if exact else "unknown-gap"}


def _chain_order(P):
    return sorted(range(P.n), key=lambda e: sum(1 for x in range(P.n) if (x, e) in P.less))


# ----------------------------- poset families -----------------------------
def chain(n):
    return Poset(n, [(i, j) for i in range(n) for j in range(n) if i < j], f"chain_{n}")

def antichain(n):
    return Poset(n, [], f"antichain_{n}")

def standard_example(n):
    """S_n: minimals a_0..a_{n-1} (ids 0..n-1), maximals b_0..b_{n-1} (ids n..2n-1),
    a_i < b_j iff i != j. The canonical poset of dimension n (n>=2)."""
    less = []
    for i in range(n):
        for j in range(n):
            if i != j:
                less.append((i, n + j))
    return Poset(2 * n, less, f"S_{n}")

def boolean(n):
    """B_n: subsets of [n] by inclusion; element = bitmask 0..2^n-1."""
    N = 1 << n
    less = [(a, b) for a in range(N) for b in range(N) if a != b and (a | b) == b]
    return Poset(N, less, f"B_{n}")

def boolean1(n):
    """B^1_n (paper's family): nonempty subsets of [n]; A <= B iff |A|=1 and A subset B.
    Only singletons sit below the sets that contain them; everything else is an antichain."""
    subsets = [m for m in range(1, 1 << n)]  # nonempty
    idx = {m: i for i, m in enumerate(subsets)}
    less = []
    for A in subsets:
        if bin(A).count("1") == 1:  # singleton
            for B in subsets:
                if A != B and (A | B) == B:
                    less.append((idx[A], idx[B]))
    return Poset(len(subsets), less, f"B1_{n}")


# ----------------------------- selftest + table -----------------------------
def selftest():
    assert z3 is not None, "z3 required"
    # dimension sanity (known values)
    assert dimension(chain(4)) == 1
    assert dimension(antichain(2)) == 2
    assert dimension(antichain(5)) == 2
    assert dimension(standard_example(2)) == 2
    assert dimension(standard_example(3)) == 3
    assert dimension(standard_example(4)) == 4
    assert dimension(boolean(2)) == 2
    assert dimension(boolean(3)) == 3
    assert dimension(boolean1(3)) == 3
    # ldim sanity: any poset with an incomparable pair has ldim >= 2; dim realizer gives <= dim
    r = ldim_sigma(antichain(3))
    assert r["ldim"] == 2 and r["sigma"] == 2, r
    # a dimension-2 poset: ldim must be 2 and sigma 2 (the two full extensions)
    r2 = ldim_sigma(standard_example(2))
    assert r2["ldim"] == 2 and r2["sigma"] == 2, r2
    print("conj3_data selftest OK")


def table():
    assert z3 is not None, "z3 required"
    posets = [chain(3), antichain(3), antichain(4),
              standard_example(2), standard_example(3), standard_example(4),
              standard_example(5), standard_example(6), standard_example(7),
              standard_example(8), standard_example(9),
              boolean(2), boolean(3), boolean(4),
              boolean1(2), boolean1(3), boolean1(4)]
    rows = []
    for P in posets:
        t0 = time.time()
        d = dimension(P)
        ls = ldim_sigma(P)
        dt = time.time() - t0
        row = {"poset": P.name, "n": P.n, "dim": d,
               "ldim": ls["ldim"], "sigma": ls["sigma"], "lb": ls["lb"],
               "ldim_lt_dim": (ls["ldim"] is not None and d is not None and ls["ldim"] < d),
               "sec": round(dt, 1)}
        rows.append(row)
        print(f"{P.name:12} n={P.n:3} dim={d}  ldim={ls['ldim']} ({ls['lb']})  "
              f"sigma={ls['sigma']}  {'[ldim<dim]' if row['ldim_lt_dim'] else ''}  {dt:.1f}s",
              flush=True)
    out = {"generated_at": int(time.time()), "rows": rows,
           "note": "ldim/sigma upper bounds are independently re-verified realizers; "
                   "lb=floor means ldim=2 is unconditional, lb=<=K.. means optimal under the part cap."}
    with open(__file__.replace("conj3_data.py", "conj3_data.json"), "w") as fh:
        json.dump(out, fh, indent=1)
    print("\nwrote conj3_data.json")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "selftest"
    if cmd == "selftest":
        selftest()
    elif cmd == "table":
        table()
    else:
        print("usage: conj3_data.py [selftest|table]")
