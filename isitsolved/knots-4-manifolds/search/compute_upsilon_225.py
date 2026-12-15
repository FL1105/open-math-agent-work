#!/usr/bin/env python3
"""B2 runner: Upsilon bound |Y(1) - sigma/2| for all 225 open knots.

Convention (validated): Y(1) from upsilon.py (standard, matches tau); sigma = -sig(V+V^T)
from SnapPy's seifert_matrix (its convention is the negative of standard). Validated by:
15 alternating knots (crossings 5-13) ALL give bound exactly 0, and trefoil/T(2,5)/fig-8 Y
match closed forms.

SAFETY TRIPWIRE: every one of the 225 has gamma_4 <= 2 (known). So a correct pipeline must
emit bound <= 2 for all 225. Any bound >= 3 means the computation is WRONG -> do not trust,
record nothing, flag loudly. A bound == 2 is a settlement candidate (gamma_4 = 2), to be
independently re-verified (B4) before being recorded.

Writes upsilon_225.json. Per-knot SIGALRM timeout so one slow knot can't stall the run.
Usage: python3 compute_upsilon_225.py [timeout_sec_per_knot]
"""
import warnings; warnings.filterwarnings('ignore')
import json, os, signal, sys
import numpy as np, snappy, upsilon

CD = "/home/user/open-math-agent-work/isitsolved/knots-4-manifolds"
KN = "/tmp/claude-0/s/996859327849/scratchpad/knots"
DB = os.path.join(CD, "knots_db.json")
OUT = os.path.join(KN, "upsilon_225.json")

class TO(Exception): pass
def _alarm(s, f): raise TO()
signal.signal(signal.SIGALRM, _alarm)

def sigma(nm):
    V = np.array(snappy.Link(nm).seifert_matrix(), dtype=float)
    S = V + V.T; e = np.linalg.eigvalsh(S)
    return -int(round(sum(1 for x in e if x > 1e-9) - sum(1 for x in e if x < -1e-9)))

def one(nm, budget):
    signal.alarm(budget)
    try:
        c, h = upsilon.from_snappy(nm)
        u1 = c.upsilon(1.0)
        sg = sigma(nm)
        b = abs(u1 - sg / 2.0)
        return {"sigma": sg, "u1": u1, "bound": b, "tau": h["tau"]}
    finally:
        signal.alarm(0)

def main():
    budget = int(sys.argv[1]) if len(sys.argv) > 1 else 120
    db = json.load(open(DB))
    names = [r["name"] for r in db["knots"]]
    prev = {}
    if os.path.exists(OUT):
        try: prev = json.load(open(OUT)).get("results", {})
        except Exception: prev = {}
    res = dict(prev)
    done = 0; cand = []; bug = []; fail = []
    for name in names:
        if name in res and res[name].get("bound") is not None:
            continue
        snm = "K" + name
        try:
            r = one(snm, budget)
            res[name] = r
            if r["bound"] >= 2 - 1e-9: cand.append((name, r["bound"]))
            if r["bound"] >= 3 - 1e-9: bug.append((name, r["bound"]))
        except TO:
            res[name] = {"bound": None, "err": "timeout"}; fail.append(name)
        except Exception as e:
            res[name] = {"bound": None, "err": str(e)[:80]}; fail.append(name)
        done += 1
        if done % 10 == 0:
            json.dump({"results": res, "note": "B2 upsilon bound"}, open(OUT, "w"), indent=1)
    json.dump({"results": res, "candidates_ge2": cand, "bugs_ge3": bug,
               "failures": fail, "note": "B2 upsilon bound |Y(1)-sigma/2|"},
              open(OUT, "w"), indent=1)
    print(json.dumps({"computed": len([v for v in res.values() if v.get('bound') is not None]),
                      "candidates_ge2": cand, "bugs_ge3": bug, "failures": len(fail)}))

if __name__ == "__main__":
    main()
