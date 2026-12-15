#!/usr/bin/env python3
"""B2 - Upsilon (Y_K(t)) from SnapPy's knot Floer complex, over F2.

CORRECTNESS NOTES (derived + hand-checked on the trefoil, both t-ranges):
  SnapPy complex=True gives generators {idx:(Alexander A, Maslov M)} and differential
  arrows {(from,to):1}. In CFK^inf the arrow x->y carries U^a with
      a = (M(y) - M(x) + 1) / 2     (>= 0 integer; a=0 is a vertical arrow)
  U has (Maslov -2, i-coord -1, Alexander-coord -1). Basis element U^n x_i sits at
      i-coord = -n,  Alexander-coord = A_i - n,  Maslov = M_i - 2n,
  and its t-filtration level (Livingston) is
      f_t(U^n x_i) = (t/2)*(A_i - n) + (1 - t/2)*(-n) = (t/2)*A_i - n.
  H_*(CFK^inf) = F[U,U^-1] (one tower). Y_K(t) = -2 * min over cycles z representing the
  Maslov-0 tower generator of  max_{terms} f_t(term).  Computed by the threshold method:
  the least lambda for which C_{<=lambda} carries a Maslov-0 cycle that is nontrivial in the
  full homology.  All linear algebra is over GF(2).

This module ONLY computes Y; it records nothing. A settlement needs the bound (see caller)
AND independent re-verification (B4). Validate with `python3 upsilon.py selftest` first.
"""
import warnings; warnings.filterwarnings('ignore')
import sys
from fractions import Fraction

# ---------- GF(2) linear algebra (rows are Python ints used as bitsets) ----------
def gf2_rank(rows):
    rows = [r for r in rows if r]
    rank = 0; pivots = []
    for r in rows:
        cur = r
        for p in pivots:
            cur = min(cur, cur ^ p)  # reduce by existing pivots (pivot = lowest set bit)
        # standard elimination: reduce using pivots keyed by their lowest set bit
    # redo properly:
    pivots = {}
    rank = 0
    for r in rows:
        cur = r
        while cur:
            lb = cur & -cur
            if lb in pivots:
                cur ^= pivots[lb]
            else:
                pivots[lb] = cur; rank += 1; break
    return rank

def rank_of(vectors):
    """rank over GF(2) of a list of bitset-int vectors."""
    pivots = {}; rank = 0
    for v in vectors:
        cur = v
        while cur:
            lb = cur & -cur
            if lb in pivots:
                cur ^= pivots[lb]
            else:
                pivots[lb] = cur; rank += 1; break
    return rank

# ---------- CFK model ----------
class CFK:
    def __init__(self, gens, diffs):
        # gens: {idx:(A,M)}; diffs: {(i,j):1} meaning dx_i contains x_j
        self.A = {i: g[0] for i, g in gens.items()}
        self.M = {i: g[1] for i, g in gens.items()}
        self.arrows = []  # (i, j, a) with U-power a
        for (i, j), c in diffs.items():
            if c % 2 == 0:
                continue
            a = (self.M[j] - self.M[i] + 1)
            if a % 2 != 0 or a < 0:
                raise ValueError(f"bad U-power for arrow {i}->{j}: a2={a}")
            self.arrows.append((i, j, a // 2))
        self.gi = list(gens.keys())
        self.maxA = max(abs(v) for v in self.A.values()) if self.A else 0

    def upsilon(self, t, N=None):
        """Y_K(t) for t in [0,2]."""
        if N is None:
            N = self.maxA + 4
        tf = Fraction(t).limit_denominator(10**6)
        # full basis: (i, n) for n in [-N, N]
        # index basis elements for bitsets
        def mas(i, n): return self.M[i] - 2 * n
        def ft(i, n): return Fraction(tf, 2) * self.A[i] - n
        # enumerate Maslov-0 and Maslov-1 basis elements, and the boundary map image.
        # bit index assignment over ALL Maslov--1 basis elts (targets of d from Maslov 0 and 1)
        colidx = {}
        def col(i, n):
            k = (i, n)
            if k not in colidx:
                colidx[k] = len(colidx)
            return colidx[k]
        def dvec(i, n):
            """boundary of basis elt (i,n) as a GF(2) bitset over target basis."""
            v = 0
            for (ii, j, a) in self.arrows:
                if ii == i:
                    nn = n + a
                    if -N <= nn <= N:
                        v ^= (1 << col(j, nn))
            return v
        # Maslov-0 generators, with their f_t and boundary vectors
        m0 = [(i, n) for i in self.gi for n in range(-N, N + 1) if mas(i, n) == 0]
        m1 = [(i, n) for i in self.gi for n in range(-N, N + 1) if mas(i, n) == 1]
        d0 = {(i, n): dvec(i, n) for (i, n) in m0}
        d1 = {(i, n): dvec(i, n) for (i, n) in m1}
        B = rank_of(list(d1.values()))  # boundaries into Maslov--1 (= dim of B_0 image basis... )
        # We need, among Maslov-0 ELEMENTS, cycles (dz=0) that are nontrivial (not in image of d1).
        # Work in the space spanned by Maslov-0 elements. A combination z = sum s_k e_k (e_k Maslov0)
        # is a cycle iff sum s_k d0(e_k) = 0. It is a boundary iff z in span of d1 images AS Maslov-0
        # vectors -- but d1 maps Maslov-1 -> Maslov-0, so boundaries ARE span{ d-of-m1 } expressed in
        # the Maslov-0 basis. So set up:
        #   represent each Maslov-0 element e_k as a unit vector; boundaries = { boundary images of m1 }.
        e_index = {e: k for k, e in enumerate(m0)}
        # boundary images expressed over Maslov-0 basis:
        bnd = []
        for (i, n) in m1:
            v = 0
            for (ii, j, a) in self.arrows:
                if ii == i:
                    nn = n + a
                    if (j, nn) in e_index:
                        v ^= (1 << e_index[(j, nn)])
            if v:
                bnd.append(v)
        Brank = rank_of(bnd)
        # cycles among Maslov-0 elements: kernel of the map e_k -> d0(e_k).
        # Build matrix rows = for each Maslov-0 elt its d0 vector; kernel = cycles.
        # We find the minimal lambda = max f_t over terms, s.t. there is a cycle (in C_{<=lambda})
        # that is NOT a boundary. Sweep thresholds = sorted distinct f_t of Maslov-0 elements.
        fvals = sorted(set(ft(i, n) for (i, n) in m0))
        for lam in fvals:
            sub = [e for e in m0 if ft(*e) <= lam]
            # cycles within sub: combos z (over sub) with sum d0 = 0.
            # kernel basis via: columns = sub elements, rows = their d0 vectors.
            # A nontrivial cycle not in boundaries exists iff rank(bnd) < rank(bnd + {cycles})
            # Compute cycles of sub as kernel, then test each independent cycle against bnd.
            # Easier: build the set of cycles as kernel vectors (over Maslov-0 basis bitsets).
            # kernel of map sub-> d0 :
            # We'll compute kernel by Gaussian elimination tracking combinations.
            cols = sub
            # augmented: for each col, (d0 vector, identity marker over sub-index)
            subidx = {e: b for b, e in enumerate(cols)}
            rowmap = {}  # pivot in d0-space -> (d0vec, idvec)
            cyc = []
            for e in cols:
                dv = d0[e]
                idv = (1 << subidx[e])
                cur_d, cur_id = dv, idv
                while cur_d:
                    lb = cur_d & -cur_d
                    if lb in rowmap:
                        pd, pi = rowmap[lb]
                        cur_d ^= pd; cur_id ^= pi
                    else:
                        rowmap[lb] = (cur_d, cur_id); break
                if cur_d == 0:
                    # idvec is a cycle (combination of sub elts) expressed over sub-index;
                    # convert to Maslov-0 basis bitset
                    z = 0; tmp = cur_id;
                    while tmp:
                        b = (tmp & -tmp).bit_length() - 1
                        z ^= (1 << e_index[cols[b]])
                        tmp &= tmp - 1
                    if z:
                        cyc.append(z)
            if cyc:
                if rank_of(bnd + cyc) > Brank:
                    return float(-2 * lam)
        return None  # should not happen for a valid knot complex

def from_snappy(name):
    import snappy
    h = snappy.Link(name).knot_floer_homology(complex=True)
    assert h["modulus"] == 2, "need F2 complex"
    return CFK(h["generators"], h["differentials"]), h

# ---------- validation battery ----------
def selftest():
    import snappy
    def U(cfk, t): return cfk.upsilon(t)
    ok = True
    # unknot
    c,_ = from_snappy('K1a1') if _has('K1a1') else (None,None)
    # trefoil T(2,3): Y(t) = -t on [0,1], -(2-t) on [1,2]
    c,_ = from_snappy('K3a1')
    for t,exp in [(0,0.0),(0.5,-0.5),(1.0,-1.0),(1.5,-0.5),(2.0,0.0)]:
        got=U(c,t); ok &= approx(got,exp); print(f"  T(2,3) Y({t})={got} exp {exp} {'OK' if approx(got,exp) else 'FAIL'}")
    # T(2,5): Y(t) = -2t on [0,1], -2(2-t) on [1,2]  (tau=2 L-space knot staircase)
    c,_ = from_snappy('K5a2')
    for t,exp in [(0,0.0),(0.5,-1.0),(1.0,-2.0),(1.5,-1.0)]:
        got=U(c,t); ok &= approx(got,exp); print(f"  T(2,5) Y({t})={got} exp {exp} {'OK' if approx(got,exp) else 'FAIL'}")
    # figure-8 (alternating, sigma=0, slice-like): Y == 0 for all t
    c,_ = from_snappy('K4a1')
    for t in [0.0,0.5,1.0,1.5,2.0]:
        got=U(c,t); ok &= approx(got,0.0); print(f"  fig-8 Y({t})={got} exp 0 {'OK' if approx(got,0.0) else 'FAIL'}")
    print("SELFTEST", "PASSED" if ok else "FAILED")
    return ok

def approx(a,b,tol=1e-6):
    return a is not None and abs(a-b)<tol
def _has(n):
    try:
        import snappy; snappy.Link(n); return True
    except Exception: return False

if __name__ == "__main__":
    if len(sys.argv)>1 and sys.argv[1]=="selftest":
        sys.exit(0 if selftest() else 1)
    elif len(sys.argv)>2 and sys.argv[1]=="knot":
        c,h=from_snappy(sys.argv[2])
        ts=[i/10 for i in range(0,21)]
        print({f"{t:.1f}": c.upsilon(t) for t in ts})
