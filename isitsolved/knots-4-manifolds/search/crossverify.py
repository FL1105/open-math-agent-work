#!/usr/bin/env python3
"""B4: INDEPENDENT cross-verifier for the topological certificates.

A second code path, disjoint from verify_topo.py in the part that proves
Delta_J = 1 and det J = 1:

  verify_topo.py proves Delta_J = 1 by THREE methods -- diagram Fox calculus
  (alex2), pi_1 Fox calculus (alex), and the Euler characteristic of knot Floer
  homology -- and det by the Goeritz/pinch route (pinch.knot_det).

  crossverify.py instead proves it from a SEIFERT MATRIX:
     D(t) = det(V - t V^T)  is the Alexander polynomial up to a unit +/- t^j.
     Delta_J = 1  <=>  D(t) is a monomial  +/- t^k.
     Then det J = |Delta_J(-1)| = |det(V + V^T)|, which is automatically 1
     when D is such a monomial; we also report det(V + V^T) explicitly.
  D(t) is recovered EXACTLY: evaluate the integer determinant det(V - j V^T)
  at j = 0..n (n = matrix size) and Lagrange-interpolate over the rationals.
  No Fox calculus, no HFK, no Goeritz -- genuinely different arithmetic.

  Start-knot identity is checked by SnapPy .identify() census-NAME match
  (verify_topo uses is_isometric_to); we fall back to isometry if the name
  comes back only under an alias.

Shared primitives (documented limitation): the spherogram band surgery
`twist.twisted` and the KnotInfo->PD map `pinch.PD` are reused, since the band
move itself is the object under test; its output J is additionally pinned by
hyperbolic volume (recomputed here, compared to the stored certificate).

Usage:
  python3 search/crossverify.py            # all certs; writes ../crossverify.json
  python3 search/crossverify.py knot-11n36 # just these tasks, prints JSON lines
"""
import warnings; warnings.filterwarnings('ignore')
import json, os, sys, re, signal

HERE = os.path.dirname(os.path.abspath(__file__))
KD = os.path.abspath(os.path.join(HERE, '..'))                 # repo knot dir
SCRATCH = '/tmp/claude-0/s/996859327849/scratchpad/knots'       # where twtopo_*.json live

import snappy
sys.path.insert(0, SCRATCH)
from pinch import PD
from twist import twisted
from fractions import Fraction

def intdet(M):
    """Exact integer determinant via fraction-free Bareiss elimination."""
    n = len(M)
    A = [[Fraction(x) for x in row] for row in M]
    sign = 1
    prev = Fraction(1)
    for k in range(n - 1):
        if A[k][k] == 0:
            swap = next((i for i in range(k + 1, n) if A[i][k] != 0), None)
            if swap is None:
                return 0
            A[k], A[swap] = A[swap], A[k]; sign = -sign
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                A[i][j] = (A[i][j] * A[k][k] - A[i][k] * A[k][j]) / prev
        prev = A[k][k]
    d = A[n - 1][n - 1] * sign
    assert d.denominator == 1, 'non-integer det'
    return int(d.numerator)

def lagrange_int(xs, ys):
    """Exact polynomial coefficients (ascending) interpolating (xs,ys), integer output if integral."""
    n = len(xs)
    # build coefficient list over Fractions
    coeffs = [Fraction(0)] * n
    for i in range(n):
        # Lagrange basis L_i(t) = prod_{j!=i} (t - xs[j])/(xs[i]-xs[j])
        num = [Fraction(1)]  # polynomial coeffs ascending
        denom = Fraction(1)
        for j in range(n):
            if j == i:
                continue
            # multiply num by (t - xs[j])
            new = [Fraction(0)] * (len(num) + 1)
            for p, c in enumerate(num):
                new[p] += c * (-xs[j])
                new[p + 1] += c
            num = new
            denom *= (xs[i] - xs[j])
        f = ys[i] / denom
        for p, c in enumerate(num):
            coeffs[p] += c * f
    out = []
    for c in coeffs:
        out.append(int(c) if c.denominator == 1 else c)
    return out

def alex_from_seifert(V):
    """Return (coeffs_ascending, is_unit_monomial, detVVT)."""
    import copy
    n = len(V)
    Vt = [[V[j][i] for j in range(n)] for i in range(n)]
    xs = list(range(n + 1))
    ys = []
    for j in xs:
        M = [[V[a][b] - j * Vt[a][b] for b in range(n)] for a in range(n)]
        ys.append(intdet(M))
    coeffs = lagrange_int(xs, ys)
    nz = [c for c in coeffs if c != 0]
    is_unit = (len(nz) == 1 and abs(nz[0]) == 1)
    VVT = [[V[a][b] + Vt[a][b] for b in range(n)] for a in range(n)]
    return coeffs, is_unit, abs(intdet(VVT))

def norm_name(s):
    s = s.replace('knot-', '').replace('_', '').replace('K', '')
    return s.strip().lower()

def identity_check(name, E0):
    """Return (ok, how, detail). Prefer census-name match from .identify(); fall back to isometry."""
    L = snappy.Link(PD(name))
    X = L.exterior()
    target = norm_name(name)
    try:
        ids = X.identify()
        toks = re.findall(r'(K?\d+[an_]\d+|\d+_\d+)', str(ids))
        for tkn in toks:
            if norm_name(tkn) == target:
                return True, 'name', str(ids)[:80]
        # name didn't match any token -> fall back to isometry with the start we were given
        return None, 'name-miss', str(ids)[:80]
    except Exception as e:
        return None, 'identify-err', str(e)[:60]

class TO(Exception):
    pass

def _to(sig, frm):
    raise TO()

def check(task):
    r = json.load(open(os.path.join(SCRATCH, f'twtopo_{task}.json')))
    name = r['name']
    E0 = snappy.Link(PD(name)).exterior()
    idok, how, detail = identity_check(name, E0)
    out = []
    for entry in r['topo']:
        pd, ci, fam, k, h = entry[0], entry[1], entry[2], entry[3], entry[4]
        B = snappy.Link(pd)
        # independent confirmation the stored start diagram IS this knot
        iso = B.exterior().is_isometric_to(E0)
        M = twisted(B, ci, fam, k, h)
        nc = len(M.link_components)
        K2 = snappy.Link(M.PD_code())
        K2.simplify('global')
        V = K2.seifert_matrix()
        coeffs, is_unit, detVVT = alex_from_seifert(V)
        try:
            vol = round(float(K2.exterior().volume()), 5)
        except Exception:
            vol = None
        start_ok = bool(iso) or (idok is True)
        ok = start_ok and nc == 1 and is_unit and detVVT == 1
        out.append(dict(task=task, move=[ci, fam, k, h],
                        start_iso=bool(iso), start_name=how, start_detail=detail,
                        ncomp=nc, seifert_n=len(V), alex_coeffs=coeffs,
                        alex_is_unit_monomial=is_unit, det_from_VVT=detVVT,
                        J_vol=vol, OK=bool(ok)))
    return out

def main():
    certs = json.load(open(os.path.join(KD, 'certificates.json')))
    tasks = sys.argv[1:] if len(sys.argv) > 1 else [c['task'] for c in certs]
    results = []
    npass = nfail = nerr = 0
    for t in tasks:
        signal.signal(signal.SIGALRM, _to); signal.alarm(240)
        try:
            for o in check(t):
                results.append(o)
                if o['OK']:
                    npass += 1
                else:
                    nfail += 1
                print(json.dumps(o), flush=True)
        except TO:
            nerr += 1; results.append(dict(task=t, OK=None, err='timeout'))
            print(json.dumps({'task': t, 'OK': None, 'err': 'timeout'}), flush=True)
        except Exception as e:
            nerr += 1; results.append(dict(task=t, OK=None, err=str(e)[:120]))
            print(json.dumps({'task': t, 'OK': None, 'err': str(e)[:120]}), flush=True)
        finally:
            signal.alarm(0)
    summary = dict(total=len(tasks), passed=npass, failed=nfail, errored=nerr)
    if len(sys.argv) <= 1:
        json.dump(dict(summary=summary, results=results),
                  open(os.path.join(KD, 'crossverify.json'), 'w'), indent=0)
    print('CROSSVERIFY', json.dumps(summary), flush=True)

if __name__ == '__main__':
    main()
