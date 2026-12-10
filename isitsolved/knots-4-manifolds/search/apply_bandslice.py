#!/usr/bin/env python3
"""Harvest smooth certificates from band_slice.py (the det=square -> ribbon angle for the 49
linking-form-obstructed knots). A hit means K bounds a SMOOTH Moebius band (non-orientable band
to a ribbon = smoothly slice partner J), so gamma_4(K) = 1 SMOOTHLY -- a genuine resolution of
Lee's question for K, strictly stronger than the topological certificates.

Each hit is INDEPENDENTLY re-verified here, not trusted from the search:
  (i)  rebuild the band from the stored diagram+move; confirm it yields a one-component knot J
       (so the band core is one-sided / non-orientable);
  (ii) recompute det(J) and confirm it is an odd perfect square (Fox-Milnor necessary condition);
  (iii) re-find a ribbon disc for J with a FRESH ribbon2 search (new seeds), independent of the
        move stored by band_slice.
Only if all three pass is a certificate with gamma4_smooth=1 added to certificates.json."""
import warnings; warnings.filterwarnings("ignore")
import glob, json, os, sys
from math import isqrt
import snappy, ribbon2
from twist import twisted
from pinch import knot_det, ki_name

KN = os.path.dirname(os.path.abspath(__file__))
CJ = "/home/user/open-math-agent-work/isitsolved/knots-4-manifolds/certificates.json"

def is_odd_square(d):
    d = abs(int(d))
    r = isqrt(d)
    return d > 1 and r * r == d and d % 2 == 1

def reverify(h):
    name = h["name"]; ci, fam, k, hh = h["band"]
    K = snappy.Link(h["start"])
    M = twisted(K, ci, fam, k, hh)
    if len(M.link_components) != 1:
        return None, "band not one-component"
    det = knot_det(M.PD_code())
    if not is_odd_square(det):
        return None, f"det {det} not an odd square"
    J = snappy.Link(M.PD_code()); J.simplify("global")
    if len(J.crossings) == 0:
        return None, "J trivial (det would be 1)"
    # independent fresh ribbon search
    ok = False
    for s in range(6):
        if ribbon2.ribbon_twisted(J.PD_code(), 120, 3, seed=9000 + s):
            ok = True; break
        if ribbon2.ribbon_two(J.PD_code(), 40, 6, 2, seed=7000 + s):
            ok = True; break
    if not ok:
        return None, "no independent ribbon disc found"
    return dict(J_pd=J.PD_code(), det=int(det)), "ok"

def main():
    cj = json.load(open(CJ))
    have = {c["task"] for c in cj}
    added = []
    for hf in sorted(glob.glob(os.path.join(KN, "smoothcert_*.json"))):
        h = json.load(open(hf))
        task = h["task"]
        if task in have:
            continue
        res, why = reverify(h)
        if not res:
            open(os.path.join(KN, "bandslice_reject.log"), "a").write(json.dumps({"task": task, "why": why}) + "\n")
            continue
        ci, fam, k, hh = h["band"]
        cj.append({
            "knot": ki_name(task) if "knot-" in task else task,
            "task": task,
            "start_diagram_pd": h["start"],
            "band": {"crossing_index": ci, "family": fam, "k": k, "handedness": hh},
            "J_pd": res["J_pd"],
            "J_identified": "[]",
            "J_volume": None,
            "checks": {"ncomp": 1, "det": res["det"], "det_is_odd_square": True,
                       "ribbon": True, "method": "nonorientable band to a ribbon (smoothly slice) partner J, det a square"},
            "gamma4_smooth": 1,
            "gamma4_top": 1,
            "OK": True,
        })
        have.add(task); added.append(task)
    if added:
        json.dump(cj, open(CJ, "w"), indent=1)
    print(json.dumps({"added_smooth": added, "count": len(cj)}))

if __name__ == "__main__":
    main()
