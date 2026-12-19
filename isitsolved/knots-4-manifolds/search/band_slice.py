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
from fractions import Fraction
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

def signature_sym(M):
    """Exact signature (#pos - #neg eigenvalues) of a symmetric integer matrix, by congruence
    diagonalization (Sylvester's law of inertia). Validated against known knot signatures."""
    A = [[Fraction(x) for x in row] for row in M]
    n = len(A); pos = neg = 0; i = 0
    while i < n:
        if A[i][i] != 0:
            p = A[i][i]
            pos += 1 if p > 0 else 0
            neg += 1 if p < 0 else 0
            for r in range(i + 1, n):
                if A[r][i] != 0:
                    f = A[r][i] / p
                    for c in range(i, n):
                        A[r][c] -= f * A[i][c]
            for c in range(i + 1, n):
                if A[i][c] != 0:
                    f = A[i][c] / p
                    for r in range(i, n):
                        A[r][c] -= f * A[r][i]
            i += 1
        else:
            jj = next((j for j in range(i + 1, n) if A[j][j] != 0), None)
            if jj is not None:
                A[i], A[jj] = A[jj], A[i]
                for r in range(n):
                    A[r][i], A[r][jj] = A[r][jj], A[r][i]
                continue
            j = next((j for j in range(i + 1, n) if A[i][j] != 0), None)
            if j is None:
                i += 1; continue
            for c in range(n):
                A[i][c] += A[j][c]
            for r in range(n):
                A[r][i] += A[r][j]
    return pos - neg

def sig_is_zero(J):
    """True if signature(J)=0 (necessary for smooth sliceness). On any failure returns True
    so a candidate is never wrongly skipped -- the filter stays lossless."""
    try:
        V = J.seifert_matrix(); n = len(V)
        return signature_sym([[V[a][b] + V[b][a] for b in range(n)] for a in range(n)]) == 0
    except Exception:
        return True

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
                # lossless pre-filter: a smoothly slice J has signature 0 (a concordance
                # invariant), so prune before the expensive ribbon search. det-square is already
                # checked; signature(J)=0 is independent and prunes many det-square non-slice J.
                if not sig_is_zero(J):
                    continue
                # attack J from BOTH angles at once: the cheap 1-band engine, then the stronger
                # 2-band engine (ribbon_two) -- previously never run in this loop. Every hit is
                # independently re-verified by apply_bandslice (which itself retries both engines
                # with fresh seeds), so deepening the search here can only help, never mis-certify.
                jpd = J.PD_code()
                r = (ribbon2.ribbon_twisted(jpd, 60, 3, seed=rng.randint(0, 10**6))
                     or ribbon2.ribbon_two(jpd, 30, 6, 2, seed=rng.randint(0, 10**6)))
                if r:
                    return dict(task=task, name=name, start=K.PD_code(),
                                band=[ci, fam, k, h], J_pd=jpd, det=int(det),
                                ribbon=r, candidates=cand)
            except Exception:
                continue
    return None

def main():
    tl, out, w, nw = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    ndiag = int(sys.argv[5]) if len(sys.argv) > 5 else 300
    kmax = int(sys.argv[6]) if len(sys.argv) > 6 else 6
    tasks = [l.strip() for l in open(tl) if l.strip()]
    _budget = int(os.environ.get("BS_BUDGET", "1100"))          # per-knot wall-clock budget
    # The lane LOOPS: it advances its OWN pass counter (fresh seeds / deeper diagrams) only AFTER a
    # full sweep of this shard's targets is complete, then re-attacks them all -- so no core idles
    # once a pass finishes, and no knot is starved mid-pass. (Decoupled from the topological te_pass,
    # which no longer advances while topo escalation is paused.) A smoothcert_ hit is permanent;
    # bsdone_<task>_p<pass> is per-pass scheduling only. Every hit is still independently re-verified
    # downstream by apply_bandslice.py -- this changes scheduling, NOT verification.
    p = int(os.environ.get("BS_PASS", "0"))
    while True:
        attempted = 0
        live = 0
        for i, tk in enumerate(tasks):
            if i % nw != w:
                continue
            if os.path.exists(os.path.join(KN, f"smoothcert_{tk}.json")):
                continue                      # permanently solved -> never re-attack
            live += 1
            if os.path.exists(os.path.join(KN, f"bsdone_{tk}_p{p}")):
                continue                      # already attempted this pass
            attempted += 1
            t0 = time.time()
            _seed = 4242 + p * 6151           # fresh bands per pass
            r = attack(tk, ndiag, kmax, seed=_seed, budget_sec=_budget)
            if r:
                json.dump(r, open(os.path.join(KN, f"smoothcert_{tk}.json"), "w"))
                open(out, "a").write(json.dumps({"task": tk, "found": True, "det": r["det"], "sec": round(time.time() - t0)}) + "\n")
                print(f"{tk}: SMOOTH-HIT det={r['det']} ({round(time.time()-t0)}s)", flush=True)
            else:
                open(os.path.join(KN, f"bsdone_{tk}_p{p}"), "w").write("")
                open(out, "a").write(json.dumps({"task": tk, "found": False, "sec": round(time.time() - t0)}) + "\n")
                print(f"{tk}: none ({round(time.time()-t0)}s)", flush=True)
        if live == 0:
            break                             # this shard's whole partition is permanently solved
        if attempted == 0:
            p += 1                            # pass complete -> advance to fresh seeds and re-sweep

if __name__ == "__main__":
    main()
