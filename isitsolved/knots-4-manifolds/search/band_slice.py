#!/usr/bin/env python3
"""Another angle for the 49 knots that are PROVABLY beyond the band->Delta=1 method
(a linking-form obstruction forbids any single non-orientable band to a determinant-1 knot).

A smooth Moebius band for K is a non-orientable band move K -> J with J *smoothly slice*.
Smoothly slice knots need NOT have Delta=1 -- but by Fox-Milnor their determinant is an ODD
SQUARE. So for these knots we search non-orientable bands K -> J, keep only J whose det is a
perfect square (the necessary condition a slice target must satisfy), and then actually try to
exhibit a ribbon disc for J (orientable bands unknotting J, via ribbon2 -- an independent,
tested engine). A ribbon J makes K bound a SMOOTH Moebius band, settling gamma_4(K) = 1
smoothly (strictly stronger than the topological certificates): a real resolution of Lee's
question for that knot.

det-square is a lossless pre-filter: every slice J has square det, so we never skip a ribbon
partner, but we avoid running the (expensive) ribbon search on J that cannot be slice.

Usage: band_slice.py <tasklist> <out.jsonl> <worker> <nworkers> [ndiag] [kmax]
Writes smoothcert_<task>.json on a hit; touches bsdone_<task> when a task's budget is spent.
"""
import warnings; warnings.filterwarnings('ignore')
import snappy, random, sys, json, time, os
from math import isqrt
from pinch import PD, ki_name, knot_det
from twist import moves
import ribbon2

KN = os.path.dirname(os.path.abspath(__file__))

def is_square(d):
    d = abs(int(d))
    if d <= 1:  # det=1 is the obstructed target these knots cannot reach; skip
        return False
    r = isqrt(d)
    return r * r == d

def attack(task, ndiag, kmax, seed, budget_sec):
    rng = random.Random(seed)
    name = task if "_" in task else ki_name(task)
    K0 = snappy.Link(PD(name))
    t0 = time.time(); seen = set(); cand = 0
    for t in range(ndiag):
        if time.time() - t0 > budget_sec:
            break
        K = K0.copy()
        if t > 0:
            K.backtrack(steps=rng.randint(10, 80)); K.simplify("basic")
        B = snappy.Link(K.PD_code())
        for ci, fam, k, h, M in moves(B, kmax):
            if time.time() - t0 > budget_sec:
                return None
            try:
                if len(M.link_components) != 1:
                    continue  # need a knot J: a one-sided (non-orientable) band
                P = M.PD_code()
                det = knot_det(P)
                if not is_square(det):
                    continue
                J = snappy.Link(P); J.simplify("global")
                if len(J.crossings) == 0:
                    continue  # J is the unknot => would be det=1, already excluded
                key = (len(J.crossings), round(float(J.exterior().volume()), 5))
                if key in seen:
                    continue
                seen.add(key); cand += 1
                # single-band ribbon test (cheap, tested engine); two-band is left to deeper passes
                r = ribbon2.ribbon_twisted(J.PD_code(), 40, 3, seed=rng.randint(0, 10**6))
                if r:
                    return dict(task=task, name=name, start=K.PD_code(),
                                band=[ci, fam, k, h], J_pd=J.PD_code(), det=int(det),
                                ribbon=r, candidates=cand)
            except Exception:
                continue
    return None

def main():
    tl, out, w, nw = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    ndiag = int(sys.argv[5]) if len(sys.argv) > 5 else 300
    kmax = int(sys.argv[6]) if len(sys.argv) > 6 else 6
    tasks = [l.strip() for l in open(tl) if l.strip()]
    for i, tk in enumerate(tasks):
        if i % nw != w:
            continue
        if os.path.exists(os.path.join(KN, f"smoothcert_{tk}.json")) or os.path.exists(os.path.join(KN, f"bsdone_{tk}")):
            continue
        t0 = time.time()
        _seed = 4242 + int(os.environ.get("BS_PASS", "0")) * 6151   # fresh bands per pass
        _budget = int(os.environ.get("BS_BUDGET", "1100"))          # per-knot wall-clock budget
        r = attack(tk, ndiag, kmax, seed=_seed, budget_sec=_budget)
        if r:
            json.dump(r, open(os.path.join(KN, f"smoothcert_{tk}.json"), "w"))
            open(out, "a").write(json.dumps({"task": tk, "found": True, "det": r["det"], "sec": round(time.time() - t0)}) + "\n")
            print(f"{tk}: SMOOTH-HIT det={r['det']} ({round(time.time()-t0)}s)", flush=True)
        else:
            open(os.path.join(KN, f"bsdone_{tk}"), "w").write("")
            open(out, "a").write(json.dumps({"task": tk, "found": False, "sec": round(time.time() - t0)}) + "\n")
            print(f"{tk}: none ({round(time.time()-t0)}s)", flush=True)

if __name__ == "__main__":
    main()
