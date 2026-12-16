#!/usr/bin/env python3
"""Harvest SMOOTH upgrades from smoothup_lane.py (Route 2: a ribbon disc for the Delta=1 band
partner J of an already topologically-certified knot K). A confirmed hit means K bounds a genuine
SMOOTH Moebius band, so gamma_4(K) = 1 smoothly -- strictly stronger than its topological cert.

Each candidate is INDEPENDENTLY re-verified here, NOT trusted from the search:
  (i)  rebuild the band from K's stored (start diagram, band); confirm it yields a ONE-component
       knot J (so the band core is one-sided / non-orientable -- a Moebius band, not an annulus);
  (ii) reconstruct a ribbon disc for J with a FRESH ribbon2 search (new seeds, both the 1-band and
       2-band engines), independent of the witness stored by the lane. A ribbon disc is an explicit
       proof that J is smoothly slice; no determinant hypothesis is used -- the reconstructed disc
       IS the proof.
Only if both pass is the knot's certificate upgraded in place with gamma4_smooth = 1. This mirrors
the rigor of apply_bandslice.reverify; it never weakens it (that gate is untouched) and only ever
ADDS a gamma4_smooth field / method note to an entry -- existing fields are preserved. Rejections
are logged to smoothupgrade_reject.log; certificates.json is written atomically.
"""
import warnings; warnings.filterwarnings("ignore")
import glob, json, os
import snappy, ribbon2
from twist import twisted

KN = os.path.dirname(os.path.abspath(__file__))
CJ = "/home/user/open-math-agent-work/isitsolved/knots-4-manifolds/certificates.json"


def _ribbon_exists(jpd):
    """Independently reconstruct a ribbon disc for J (fresh seeds, both engines). Same seed count
    and params as the proven apply_bandslice.reverify gate, so cost stays bounded: a genuinely
    ribbon J is caught early (fast True); a non-ribbon J exhausts the seeds and returns False."""
    for s in range(6):
        if ribbon2.ribbon_twisted(jpd, 120, 3, seed=9000 + s):
            return True
        if ribbon2.ribbon_two(jpd, 40, 6, 2, seed=7000 + s):
            return True
    return False


def reverify(h):
    start = h.get("start"); b = h.get("band")
    if not start or not isinstance(b, dict):
        return None, "missing start/band"
    try:
        ci, fam, k, hh = b["crossing_index"], b["family"], b["k"], b["handedness"]
    except Exception:
        return None, "band fields malformed"
    try:
        K = snappy.Link(start)
        M = twisted(K, ci, fam, k, hh)
    except Exception as e:
        return None, f"band reconstruction failed: {e}"
    if len(M.link_components) != 1:
        return None, "band not one-component (not a non-orientable band to a knot)"
    J = snappy.Link(M.PD_code()); J.simplify("global")
    if len(J.crossings) == 0:
        # J is the unknot -> trivially smoothly slice; the non-orientable band gives a smooth
        # Moebius band for K. (Topo certs exclude unknot partners, so this essentially never fires.)
        return dict(J_pd=M.PD_code(), note="partner simplifies to the unknot (slice)"), "ok"
    jpd = J.PD_code()
    if not _ribbon_exists(jpd):
        return None, "no independent ribbon disc for J"
    return dict(J_pd=jpd, note="ribbon disc for J reconstructed independently"), "ok"


def main():
    try:
        cj = json.load(open(CJ))
    except Exception as e:
        print(json.dumps({"added_smooth": [], "err": str(e)})); return
    by_task = {c.get("task"): c for c in cj}
    upgraded = []
    for hf in sorted(glob.glob(os.path.join(KN, "smoothupcand_*.json"))):
        try:
            h = json.load(open(hf))
        except Exception:
            continue
        task = h.get("task")
        c = by_task.get(task)
        if c is None:
            continue                       # only upgrade knots that are already certified
        if c.get("gamma4_smooth") == 1:
            continue                       # already upgraded
        res, why = reverify(h)
        if not res:
            open(os.path.join(KN, "smoothupgrade_reject.log"), "a").write(
                json.dumps({"task": task, "why": why}) + "\n")
            continue
        # UPGRADE IN PLACE: add smooth fields, preserve every existing field.
        c["gamma4_smooth"] = 1
        c.setdefault("gamma4_top", 1)
        c["smooth_upgrade"] = {
            "route": "non-orientable band to a SMOOTHLY slice (ribbon) Delta=1 partner J",
            "J_pd": res["J_pd"],
            "note": res["note"],
            "reverified": True,
        }
        # independent evidence file for the repo
        json.dump({"task": task, "knot": c.get("knot", task),
                   "start_diagram_pd": c.get("start_diagram_pd"), "band": c.get("band"),
                   "J_pd": res["J_pd"], "gamma4_smooth": 1, "reverified": True,
                   "method": "Route 2: ribbon disc for the Delta=1 band partner J (independently reconstructed)"},
                  open(os.path.join(KN, f"smoothupcert_{task}.json"), "w"))
        upgraded.append(task)
    if upgraded:
        tmp = CJ + ".tmp"
        json.dump(cj, open(tmp, "w"), indent=1)
        os.replace(tmp, CJ)
    print(json.dumps({"added_smooth": upgraded}))


if __name__ == "__main__":
    main()
