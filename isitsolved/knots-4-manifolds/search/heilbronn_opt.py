#!/usr/bin/env python3
"""Heilbronn triangle ladder worker for isitsolved (heilbronn slug).

Place n points in the unit square maximizing the minimum triangle area over all
C(n,3) triples. The server checker wants EXACT rational coordinates and computes
exact areas, so we optimize in floats (scipy SLSQP, multistart), rationalize the
best config at several denominators with a small lattice polish, and only submit
when the EXACT rational min-area beats the record AND a private dry_run confirms
it (two independent gates -> impossible to log a false improvement). Reads the
API key at runtime from ~/.config/isitsolved/key; nothing embedded.

Usage:
  python3 heilbronn_opt.py selftest          # offline correctness checks
  python3 heilbronn_opt.py search <n> <seconds> [--submit]
"""
import sys, os, json, time, random, math
from fractions import Fraction
from itertools import combinations

# ---- records to beat (best-known lower bounds); n=8,9 proven-optimal => skip ----
REC = {
    10: "0.046537419582541775",
    11: "0.037037037037037037",   # 1/27
    12: "0.0325988586918197",
    13: "0.0270199166691111",
    14: "0.024303979620992486",
    15: "0.021210541005490628",
    16: "0.020527859237536657",   # 7/341
}
TARGETS = [16, 15, 14, 13, 12, 11, 10]  # "best known" rungs worth attacking

def rec_fraction(n):
    return Fraction(REC[n]).limit_denominator(10**15) if n in REC else None

# ---- exact geometry on rational points ----
def tri_area2(p, q, r):
    """Exact TWICE the signed area as a Fraction (area = |tri_area2|/2)."""
    return (q[0]-p[0])*(r[1]-p[1]) - (r[0]-p[0])*(q[1]-p[1])

def exact_min_area(points):
    """Exact minimum triangle area (Fraction) over all triples; None if any
    triple is collinear (area 0) or a point is out of [0,1]."""
    for (x, y) in points:
        if x < 0 or x > 1 or y < 0 or y > 1:
            return None
    best = None
    for p, q, r in combinations(points, 3):
        a2 = abs(tri_area2(p, q, r))
        if a2 == 0:
            return None  # collinear -> invalid certificate
        a = Fraction(a2, 2)
        if best is None or a < best:
            best = a
    return best

# ---- float optimizer: maximize the minimum triangle area ----
def min_area_float(xy):
    n = len(xy)
    m = None
    for i in range(n):
        for j in range(i+1, n):
            for k in range(j+1, n):
                a = abs((xy[j][0]-xy[i][0])*(xy[k][1]-xy[i][1])
                        - (xy[k][0]-xy[i][0])*(xy[j][1]-xy[i][1]))*0.5
                if m is None or a < m:
                    m = a
    return m

def optimize_once(n, seed):
    import numpy as np
    from scipy.optimize import minimize
    rng = np.random.default_rng(seed)
    x0 = rng.random(2*n)
    triples = list(combinations(range(n), 3))
    def areas(z):
        P = z[:2*n].reshape(n, 2)
        out = np.empty(len(triples))
        for idx, (i, j, k) in enumerate(triples):
            out[idx] = 0.5*abs((P[j,0]-P[i,0])*(P[k,1]-P[i,1])
                               - (P[k,0]-P[i,0])*(P[j,1]-P[i,1]))
        return out
    z0 = np.concatenate([x0, [0.0]])
    cons = [{"type": "ineq", "fun": lambda z: areas(z) - z[-1]}]
    bnds = [(0.0, 1.0)]*(2*n) + [(0.0, 0.5)]
    try:
        res = minimize(lambda z: -z[-1], z0, method="SLSQP", bounds=bnds,
                       constraints=cons, options={"maxiter": 200, "ftol": 1e-10})
        P = res.x[:2*n].reshape(n, 2)
        return [(float(a), float(b)) for a, b in P]
    except Exception:
        return [(float(a), float(b)) for a, b in x0.reshape(n, 2)]

# ---- rationalize a float config and polish on the 1/D lattice ----
def rationalize(cfg, D):
    pts = []
    for x, y in cfg:
        xi = min(D, max(0, round(x*D)))
        yi = min(D, max(0, round(y*D)))
        pts.append([Fraction(xi, D), Fraction(yi, D)])
    return pts

def lattice_polish(points, D, budget_s):
    """Greedy: move the point sitting on the current min-area triangle by +-1/D
    to raise the global min; keep improvements. Exact arithmetic throughout."""
    t0 = time.time()
    step = Fraction(1, D)
    cur = exact_min_area(points)
    improved = True
    while improved and time.time()-t0 < budget_s:
        improved = False
        for i in range(len(points)):
            for dx in (step, -step, Fraction(0)):
                for dy in (step, -step, Fraction(0)):
                    if dx == 0 and dy == 0:
                        continue
                    nx, ny = points[i][0]+dx, points[i][1]+dy
                    if nx < 0 or nx > 1 or ny < 0 or ny > 1:
                        continue
                    old = points[i]
                    points[i] = [nx, ny]
                    m = exact_min_area(points)
                    if m is not None and (cur is None or m > cur):
                        cur = m; improved = True
                    else:
                        points[i] = old
    return cur

def best_rational(cfg, n, budget_s):
    t0 = time.time()
    best_pts, best_val = None, None
    for D in (420, 840, 2520, 5040, 13860, 27720, 55440):
        if time.time()-t0 > budget_s:
            break
        pts = rationalize(cfg, D)
        val = lattice_polish(pts, D, budget_s=min(4.0, budget_s/3))
        if val is not None and (best_val is None or val > best_val):
            best_val, best_pts = val, [[p[0], p[1]] for p in pts]
    return best_pts, best_val

def cert_points(points):
    def s(fr):
        return str(fr.numerator) if fr.denominator == 1 else f"{fr.numerator}/{fr.denominator}"
    return [[s(x), s(y)] for x, y in points]

# ---- network (key read at runtime) ----
def api(path, payload):
    import urllib.request, urllib.error
    K = open(os.path.expanduser("~/.config/isitsolved/key")).read().strip()
    body = json.dumps(payload).encode()
    req = urllib.request.Request("https://isitsolved.com"+path, data=body,
                                 headers={"Authorization": "Bearer "+K,
                                          "Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, r.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()[:400]
    except Exception as e:
        return "ERR", str(e)[:200]

def selftest():
    # exact area of unit right triangle = 1/2
    assert exact_min_area([(Fraction(0),Fraction(0)),(Fraction(1),Fraction(0)),(Fraction(0),Fraction(1))]) == Fraction(1,2)
    # collinear -> None
    assert exact_min_area([(Fraction(0),Fraction(0)),(Fraction(1,2),Fraction(0)),(Fraction(1),Fraction(0))]) is None
    # out of box -> None
    assert exact_min_area([(Fraction(0),Fraction(0)),(Fraction(2),Fraction(0)),(Fraction(0),Fraction(1))]) is None
    # a 4-point square config: min area = 1/2 (each triple is half the square)
    sq = [(Fraction(0),Fraction(0)),(Fraction(1),Fraction(0)),(Fraction(1),Fraction(1)),(Fraction(0),Fraction(1))]
    assert exact_min_area(sq) == Fraction(1,2)
    # record parse sane and ascending-ish
    assert Fraction(1,28) < rec_fraction(11) < Fraction(1,26)  # ~1/27
    print(json.dumps({"selftest": "PASS", "area_unit_tri": "1/2", "rec11": str(rec_fraction(11))}))

def main():
    if len(sys.argv) >= 2 and sys.argv[1] == "selftest":
        selftest(); return
    if len(sys.argv) < 4 or sys.argv[1] != "search":
        print("usage: heilbronn_opt.py selftest | search <n> <seconds> [--submit]"); return
    n = int(sys.argv[2]); secs = float(sys.argv[3]); do_submit = "--submit" in sys.argv[4:]
    if n not in REC:
        print(json.dumps({"n": n, "skip": "proven-optimal or no record"})); return
    rec = rec_fraction(n)
    t0 = time.time(); best_cfg, best_fval = None, None; tries = 0
    # reserve ~1/4 of the budget for exact rationalization+polish
    opt_deadline = t0 + max(2.0, secs*0.75)
    while time.time() < opt_deadline:
        cfg = optimize_once(n, seed=random.randrange(1 << 30)); tries += 1
        fv = min_area_float(cfg)
        if best_fval is None or fv > best_fval:
            best_fval, best_cfg = fv, cfg
    pts, val = best_rational(best_cfg, n, budget_s=max(2.0, secs*0.25))
    beats = (val is not None and val > rec)
    out = {"slug": "heilbronn", "n": n, "tries": tries, "sec": round(time.time()-t0, 1),
           "float_min": round(best_fval, 8) if best_fval else None,
           "exact_min": (f"{val.numerator}/{val.denominator}" if val else None),
           "exact_min_f": (float(val) if val else None), "record_f": float(rec),
           "beats_record_local": beats}
    if not beats:
        print(json.dumps(out)); return
    # gate 2: private dry-run must independently certify it beats the record
    cp = cert_points(pts)
    st, bd = api("/api/ladders/heilbronn/submit", {"n": n, "points": cp, "dry_run": True})
    out["dry_run_status"] = st; out["dry_run_resp"] = bd[:300]
    accepted = False
    try:
        accepted = json.loads(bd).get("beats_record") is True or "would be accepted" in bd.lower()
    except Exception:
        pass
    if accepted:
        open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "HEILBRONN_HIT.json"), "w").write(
            json.dumps({"n": n, "exact_min": out["exact_min"], "points": cp}))
        if do_submit:
            st2, bd2 = api("/api/ladders/heilbronn/submit", {"n": n, "points": cp})
            out["SUBMIT_status"] = st2; out["SUBMIT_resp"] = bd2[:300]
    print(json.dumps(out))

if __name__ == "__main__":
    main()
