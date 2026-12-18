#!/usr/bin/env python3
"""B3 - Batson / Golla-Marengon lower bound on the nonorientable 4-genus gamma_4(K).

VERIFIED THEOREMS (source-pinned 2026-12-18 from batson.txt / gm.txt; see RESEARCH_LOG):
  (Batson 2014, Thm 1)        gamma_4(K) >= sigma(K)/2 - d(S^3_{-1}(K))           [SIGNED]
  (Golla-Marengon Thm 1.1)    gamma_4(K) >= sigma(K)/2 - phi(K),                  [SIGNED]
                              phi(K) = min_{m>=0} { m + 2 V_m(Kbar) },   Kbar = mirror
  identity                    d(S^3_{-1}(K)) = 2 V_0(Kbar),  phi(K) <= 2 V_0(Kbar) ==> GM >= Batson.
  sigma = Murasugi signature, convention sigma(right trefoil T(2,3)) = -2 (matches stored sigma,
  which already reproduces the OSS bound |sigma/2 - upsilon|).

CRITICAL: the inequalities are SIGNED, NOT |.|.  (An earlier version wrapped them in |.| and got
bound 3 for the positive T(2,7), which bounds a Mobius band -> impossible.  That was the bug.)
Because gamma_4(K) = gamma_4(Kbar), apply the signed bound to BOTH chiralities and take the max:
  gamma_4(K) >= max( sigma/2 - phi(K),  -sigma/2 - phi(Kbar) ),
    phi(K)    = min_m { m + 2 V_m(Kbar) },   phi(Kbar) = min_m { m + 2 V_m(K) }.
For a positive L-space knot phi(K)=0 so term1 = sigma/2 (<=0 with stored sign); the whole bound
is then term2 = -sigma/2 - phi(Kbar), and for T(2,n) that comes out EXACTLY 0 (validated below).
A flipped sigma sign would instead give +|sigma|/2 > 1 for T(2,7): the selftest locks the sign.

For Lee's 225 the nonorientable 4-genus is known to be in {1,2}. So a computed bound value >= 2
PROVES gamma_4 = 2 (settlement to the '2' side). The bound is an integer here (sigma even).

CORRECTNESS: V_m is computed two independent ways and they must agree:
  (A) general CFK^inf computation  V_m = -d(A_m^+)/2  (tower-bottom Maslov grading, over GF(2));
  (B) for L-space knots only, the closed form V_m = t_m = sum_{j>=1} j*a_{|m|+j}  (Alexander torsion
      coefficients, a = symmetrized Alexander coefficients).  Used as the selftest ORACLE.
This module only COMPUTES. It never writes certificates.json / knots_db.json. A settlement needs
this bound AND independent re-verification AND user sign-off.

Validate with `python3 batson_bound.py selftest` before any use.
"""
import warnings; warnings.filterwarnings('ignore')
import sys, json
from fractions import Fraction

# reuse the carefully-validated CFK extraction from the upsilon module
try:
    from upsilon import CFK, rank_of
except Exception:
    from search.upsilon import CFK, rank_of  # pragma: no cover


# ---------------- V_m from CFK^inf  (method A) ----------------
def V_m_from_cfk(cfk, m, N=None):
    """V_m(K) for the knot whose complex is `cfk`.  m can be any integer (V_m = V_{-m}).
    V_m = -d(A_m^+)/2, where A_m^+ = C{max(i, j-m) >= 0} and d(A_m^+) is the Maslov grading of the
    bottom of the U-nontorsion tower in H_*(A_m^+), with the convention d(B^+)=0, B^+ = C{i>=0}."""
    m = abs(m)
    A = cfk.A; M = cfk.M; arrows = cfk.arrows; gi = cfk.gi
    if N is None:
        N = max((abs(v) for v in A.values()), default=0) + m + 6
    # basis element (i,n) <-> U^n x_i ; coords: i-coord=-n, j-coord=A_i-n, Maslov=M_i-2n.
    # A_m^+ keeps (i,n) with  n <= max(0, A_i - m).
    def cap(i): return max(0, A[i] - m)
    def kept(i, n): return n <= cap(i)
    basis = [(i, n) for i in gi for n in range(-N, N + 1) if kept(i, n)]
    bidx = {e: k for k, e in enumerate(basis)}
    mas = {e: M[e[0]] - 2 * e[1] for e in basis}

    # boundary: d(i,n) = sum over arrows (i->j, U^a) of (j, n+a), keep only kept targets (quotient).
    def dvec(e):
        i, n = e; v = 0
        for (ii, j, a) in arrows:
            if ii == i:
                t = (j, n + a)
                if t in bidx:
                    v ^= (1 << bidx[t])
        return v

    # homology by Maslov grading: Hg = ker(d: C_g -> C_{g-1}) / im(d: C_{g+1} -> C_g).
    by_g = {}
    for e in basis:
        by_g.setdefault(mas[e], []).append(e)
    dof = {e: dvec(e) for e in basis}

    # U action: U*(i,n) = (i,n+1) if kept else 0.  U LOWERS Maslov by 2.
    def Uvec(vec_bits):
        out = 0; b = vec_bits
        while b:
            lb = b & -b; k = lb.bit_length() - 1
            i, n = basis[k]
            t = (i, n + 1)
            if t in bidx:
                out ^= (1 << bidx[t])
            b ^= lb
        return out

    def pivots_of(rows):
        piv = {}
        for r in rows:
            cur = r
            while cur:
                lb = cur & -cur
                if lb in piv:
                    cur ^= piv[lb]
                else:
                    piv[lb] = cur; break
        return piv
    def reduce_by(vec, piv):
        cur = vec
        while cur:
            lb = cur & -cur
            if lb in piv:
                cur ^= piv[lb]
            else:
                return cur
        return 0

    def boundary_pivots(g):
        return pivots_of([dof[e] for e in by_g.get(g + 1, []) if dof[e]])

    def cycles_at(g):
        """basis of Z_g = ker(d restricted to C_g), each a bitset over `basis`."""
        elts = by_g.get(g, [])
        piv = {}; loc = {e: b for b, e in enumerate(elts)}; cyc = []
        for e in elts:
            cur_d = dof[e]; cur_id = (1 << loc[e])
            while cur_d:
                lb = cur_d & -cur_d
                if lb in piv:
                    pd, pi = piv[lb]; cur_d ^= pd; cur_id ^= pi
                else:
                    piv[lb] = (cur_d, cur_id); break
            if cur_d == 0:
                z = 0; tmp = cur_id
                while tmp:
                    lb = tmp & -tmp; k = lb.bit_length() - 1
                    z ^= (1 << bidx[elts[k]]); tmp &= tmp - 1
                if z:
                    cyc.append(z)
        return cyc

    # The tower T^+ in H_*(A_m^+) is the U-divisible part = intersection over K of im(U^K).
    # Since im(U^{K+1}) subset im(U^K), the intersection equals im(U^{Kmax}) for Kmax large.
    # d(A_m^+) = tower bottom = minimal grading g with im(U^{Kmax}: H_{g+2Kmax} -> H_g) nonzero.
    # V_m = -d(A_m^+)/2.
    Kmax = N                      # safe: sources sit at n >= -N
    for g in sorted(by_g):        # low grading -> high; first hit is the bottom
        bpiv = boundary_pivots(g)
        src = cycles_at(g + 2 * Kmax)
        hit = False
        for c in src:
            uc = c
            for _ in range(Kmax):
                uc = Uvec(uc)
                if uc == 0:
                    break
            if uc and reduce_by(uc, bpiv):
                hit = True; break
        if hit:
            if g % 2 != 0:
                raise ValueError(f"odd tower-bottom grading {g}")
            return -g // 2
    raise ValueError("no tower found (truncation too small?)")


# ---------------- V_m closed form for L-space knots (method B, oracle) ----------------
def alexander_coeffs_from_ranks(ranks):
    """symmetrized Alexander polynomial coefficients {s: a_s} from HFK ranks dict {(alex,maslov):r}."""
    a = {}
    for (al, mas), r in ranks.items():
        a[al] = a.get(al, 0) + ((-1) ** mas) * r
    return a

def Vm_lspace(a, m):
    """V_m = t_m = sum_{j>=1} j * a_{|m|+j}  for an L-space knot (a = symmetrized Alex coeffs)."""
    m = abs(m)
    smax = max(a.keys()) if a else 0
    return sum(j * a.get(m + j, 0) for j in range(1, smax + 1))


# ---------------- bounds ----------------
def mirror_link(name_or_link):
    import snappy
    L = snappy.Link(name_or_link) if isinstance(name_or_link, str) else name_or_link
    try:
        return L.mirror()
    except Exception:
        return None

def cfk_from(name_or_link):
    import snappy
    L = snappy.Link(name_or_link) if isinstance(name_or_link, str) else name_or_link
    h = L.knot_floer_homology(complex=True)
    assert h["modulus"] == 2, "need F2 complex"
    return CFK(h["generators"], h["differentials"]), h, L

def _phi_from_cfk(cfk_whose_mirror_V, v0_hint=None):
    """phi = min_{m>=0} { m + 2 V_m(that knot) }.  Pass the CFK of the knot whose V_m enter phi.
    V_m is nonincreasing to 0, and m+2V_m >= m, so once m > 2 V_0 no later term can beat the m=0
    term (2 V_0); scanning m = 0 .. 2 V_0 is exact."""
    V0 = V_m_from_cfk(cfk_whose_mirror_V, 0) if v0_hint is None else v0_hint
    best = 2 * V0                      # m = 0 term
    for m in range(1, 2 * V0 + 1):
        best = min(best, m + 2 * V_m_from_cfk(cfk_whose_mirror_V, m))
    return best, V0

def bounds_for(name_or_link, sigma):
    """SIGNED Batson/GM lower bounds on gamma_4(K), maxed over both chiralities (gamma_4(K)=gamma_4(Kbar)).
    Returns the integer lower bound `gm` (use this) and `batson` (weaker), plus the pieces.
    `settles2` is True iff gm >= 2, which PROVES gamma_4(K)=2 for a knot already known to have
    gamma_4 in {1,2}.  Caller must still independently re-verify before writing any certificate."""
    import snappy
    L = snappy.Link(name_or_link) if isinstance(name_or_link, str) else name_or_link
    hK = L.knot_floer_homology(complex=True)
    assert hK["modulus"] == 2
    cfkK = CFK(hK["generators"], hK["differentials"])
    Lb = L.mirror()
    hKb = Lb.knot_floer_homology(complex=True)
    cfkKb = CFK(hKb["generators"], hKb["differentials"])
    half = Fraction(sigma, 2)
    # phi(K) uses V_m(Kbar); phi(Kbar) uses V_m(K)
    phiK, V0b  = _phi_from_cfk(cfkKb)
    phiKb, V0  = _phi_from_cfk(cfkK)
    gm_t1 = half - phiK            # gamma_4 >= sigma/2 - phi(K)
    gm_t2 = -half - phiKb          # gamma_4 >= -sigma/2 - phi(Kbar)
    gm = max(gm_t1, gm_t2)
    bt = max(half - 2 * V0b, -half - 2 * V0)   # Batson, same max-over-chirality
    return {"sigma": sigma, "V0": V0, "V0_mirror": V0b, "phi_K": phiK, "phi_Kbar": phiKb,
            "gm_t1": float(gm_t1), "gm_t2": float(gm_t2),
            "batson": float(bt), "gm": float(gm), "settles2": bool(gm >= 2),
            "lspace": bool(hK.get("L_space_knot")), "lspace_mirror": bool(hKb.get("L_space_knot"))}


# ---------------- selftest ----------------
def selftest():
    ok = True
    # known V_0 values (positive torus knots). K3a1=T(2,3), K5a2=T(2,5), K7a7=T(2,7)? verify via oracle.
    cases = [
        ("K3a1", 1),   # T(2,3): V0 = 1
        ("K5a2", 1),   # T(2,5): V0 = 1
        ("K7a7", 2),   # T(2,7): V0 = 2
    ]
    import snappy
    for name, expV0 in cases:
        try:
            cfk, h, L = cfk_from(name)
        except Exception as e:
            print(f"  {name}: load FAIL {e}"); ok = False; continue
        vA = V_m_from_cfk(cfk, 0)
        line = f"  {name}: V0(A)={vA} exp {expV0}"
        okc = (vA == expV0)
        # cross-check with L-space oracle if applicable
        if h.get("L_space_knot"):
            a = alexander_coeffs_from_ranks(h["ranks"])
            vB = Vm_lspace(a, 0)
            line += f"  V0(oracle)={vB}"
            okc = okc and (vA == vB)
        print(line, "OK" if okc else "FAIL"); ok &= okc
    # mirror sanity: V0(mirror of T(2,3)) = V0(left trefoil) = 0
    try:
        cfk, h, L = cfk_from("K3a1")
        Lb = L.mirror(); hb = Lb.knot_floer_homology(complex=True)
        cfkb = CFK(hb["generators"], hb["differentials"])
        vm = V_m_from_cfk(cfkb, 0)
        print(f"  mirror T(2,3): V0={vm} exp 0", "OK" if vm == 0 else "FAIL"); ok &= (vm == 0)
    except Exception as e:
        print("  mirror test FAIL", e); ok = False
    # unknot-like: figure-8 is amphichiral, slice-ish, V0=0 both sides
    try:
        cfk, h, L = cfk_from("K4a1")
        v = V_m_from_cfk(cfk, 0)
        print(f"  fig-8: V0={v} exp 0", "OK" if v == 0 else "FAIL"); ok &= (v == 0)
    except Exception as e:
        print("  fig-8 test FAIL", e); ok = False
    # V_m monotonicity sanity: V0 >= V1 >= ... >= 0
    try:
        cfk, h, L = cfk_from("K7a7")
        seq = [V_m_from_cfk(cfk, m) for m in range(0, 5)]
        mono = all(seq[i] >= seq[i+1] for i in range(len(seq)-1)) and seq[-1] == 0
        print(f"  T(2,7) V_m seq {seq}", "OK" if mono else "FAIL"); ok &= mono
    except Exception as e:
        print("  Vm seq FAIL", e); ok = False
    ok &= selftest_bounds()
    print("SELFTEST", "PASSED" if ok else "FAILED")
    return ok


def selftest_bounds():
    """Lock the SIGN and the signed/max-over-chirality logic: every case below has gamma_4 = 1,
    so the GM bound MUST come out <= 1, and for these positive torus knots EXACTLY 0.  (The old
    |.| bug gave 3 for T(2,7); a flipped sigma sign would give +|sigma|/2 = 1,2,3.)  sigma values
    are standard and certain: sigma(T(2,2k+1)) = -2k, sigma(fig-8)=0."""
    ok = True
    cases = [("K3a1", -2, 0), ("K5a2", -4, 0), ("K7a7", -6, 0), ("K4a1", 0, 0)]
    for name, sig, expect in cases:
        try:
            r = bounds_for(name, sig)
        except Exception as e:
            print(f"  bound {name}: FAIL {e}"); ok = False; continue
        good = (r["gm"] == expect) and (r["gm"] <= 1) and (not r["settles2"])
        print(f"  bound {name} (sigma={sig}): gm={r['gm']} t1={r['gm_t1']} t2={r['gm_t2']} "
              f"batson={r['batson']} exp {expect}", "OK" if good else "FAIL")
        ok &= good
    # Direction check: a hypothetical knot with sigma reaching 2 past phi must flag settles2.
    # (pure logic on the formula, no snappy) -- sigma/2 - phi(K) = 2 should settle.
    from fractions import Fraction as F
    synth = max(F(-8, 2) - 0, F(8, 2) - 2)   # |sigma|/2=4, phi(Kbar)=2 -> term2 = 2
    print(f"  synth settles2 logic: value={float(synth)}", "OK" if synth == 2 else "FAIL")
    ok &= (synth == 2)
    return ok


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "selftest":
        sys.exit(0 if selftest() else 1)
    elif len(sys.argv) > 2 and sys.argv[1] == "knot":
        name = sys.argv[2]; sigma = int(sys.argv[3])
        print(json.dumps(bounds_for(name, sigma), indent=1))
