#!/usr/bin/env python3
"""Second, independent smooth angle (Route 2) -- the high-leverage one.

Every topologically certified knot K bounds a NON-ORIENTABLE band to a Delta=1 (det=1) partner J;
that is exactly how the topological certificate works (J has Alexander polynomial 1, hence is
TOPOLOGICALLY slice by Freedman, giving K a locally-flat Moebius band). If such a partner J is
*also SMOOTHLY* slice (ribbon), then K bounds a genuine SMOOTH Moebius band, so gamma_4(K) = 1
SMOOTHLY -- a real resolution of Lee's question for K, strictly stronger than the topological
certificate. The smooth slice status of these Delta=1 partners is OPEN in KnotInfo (the "live
candidates"), so we pour a deep two-band ribbon search into them.

Leverage: many K share one partner J (e.g. the 40 unnamed partners, the 8 "unnamed_live"), so a
single ribbon disc for one shared J upgrades EVERY K that bands to it at once.

This lane only SEARCHES. On a ribbon hit it writes smoothupcand_<task>.json (carrying K's own
stored start diagram + band) for each K sharing that J. apply_smoothupgrade.py then INDEPENDENTLY
re-verifies (rebuild the band -> one-component J, then reconstruct a ribbon disc for J from fresh
seeds) before any certificate is touched. This script never writes to certificates.json.

Loops: a per-pass done-marker (BS_PASS rotates each driver window) means fresh seeds re-attack
every partner on later passes. Per-partner wall-clock budget (SU_BUDGET) keeps usage bounded.
"""
import warnings; warnings.filterwarnings("ignore")
import json, os, sys, time, random
import snappy, ribbon2
from band_slice import sig_is_zero          # reuse the validated exact-signature filter
from twist import twisted

KN = os.path.dirname(os.path.abspath(__file__))
CJ = "/home/user/open-math-agent-work/isitsolved/knots-4-manifolds/certificates.json"


# Partner knots that are PROVEN not smoothly slice (so a ribbon search on them is wasted):
# from knotinfo_slice.json -- K11n34 is the Conway knot (Piccirillo 2020, s=0 but not slice) and
# is shared by ~21 certified knots, so skipping it saves the single biggest chunk of wasted budget.
NOT_SLICE = {"K11n34", "K13n866", "K13n1496", "K14n7708"}


def _type_key(jpd, ident):
    """A knot-TYPE key so certified knots sharing one partner J (same knot, different diagram) are
    grouped together -- a ribbon disc for that J then upgrades all of them. Prefer the identified
    name; otherwise a geometric signature (simplified crossing number + hyperbolic volume)."""
    if ident and ident not in ("[]", "", None):
        return ("name", ident)
    J = snappy.Link(jpd); J.simplify("global")
    nc = len(J.crossings)
    if nc == 0:
        return ("unknot",)
    try:
        vol = round(float(J.exterior().volume()), 4)
    except Exception:
        vol = None
    return ("geo", nc, vol)


def live_groups():
    """Distinct Delta=1 partner J's of the certified knots, grouped BY KNOT TYPE with every
    (task, start, band) that bands to them. Keep only J with signature 0 (a concordance invariant
    that vanishes for every smoothly slice knot) and drop partners proven not smoothly slice."""
    try:
        cj = json.load(open(CJ))
    except Exception:
        return []
    groups = {}
    for c in cj:
        jpd = c.get("J_pd"); b = c.get("band"); start = c.get("start_diagram_pd")
        if not jpd or not b or not start:
            continue
        if c.get("gamma4_smooth") == 1:
            continue  # already smooth-settled
        ident = c.get("J_identified")
        if any(ns in (ident or "") for ns in NOT_SLICE):
            continue  # partner proven not smoothly slice -> a ribbon search on it is wasted
        try:
            key = _type_key(jpd, ident)
        except Exception:
            key = ("pd", json.dumps(jpd, sort_keys=True))
        g = groups.setdefault(key, {"J_pd": jpd, "ident": ident, "ks": []})
        g["ks"].append({"task": c["task"], "name": c.get("knot", c["task"]),
                        "start": start, "band": b})
    out = []
    for g in groups.values():
        try:
            J = snappy.Link(g["J_pd"]); J.simplify("global")
            if len(J.crossings) == 0:
                continue
            if not sig_is_zero(J):
                continue
            out.append(g)
        except Exception:
            continue
    return out


def deep_ribbon(jpd, seed, budget):
    """Deep TWO-band ribbon search on J, diversifying the diagram by random backtracking so the
    engine sees many presentations of the same knot. Returns a ribbon witness or None."""
    rng = random.Random(seed)
    t0 = time.time()
    J0 = snappy.Link(jpd)
    # strong direct two-band passes first
    for _ in range(4):
        if time.time() - t0 > budget:
            return None
        r = ribbon2.ribbon_two(jpd, 60, 10, 2, seed=rng.randint(0, 10**6))
        if r:
            return r
    # then backtrack-diversified presentations fed to the two-band engine
    while time.time() - t0 < budget:
        K = J0.copy()
        K.backtrack(steps=rng.randint(20, 120)); K.simplify("basic")
        if len(K.crossings) > 34:
            continue
        r = ribbon2.ribbon_two(K.PD_code(), 50, 8, 2, seed=rng.randint(0, 10**6))
        if r:
            return r
    return None


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(KN, "smoothup_out.jsonl")
    _pass = os.environ.get("BS_PASS", "0")
    budget = int(os.environ.get("SU_BUDGET", "600"))
    groups = live_groups()
    random.Random(1234 + int(_pass) * 7919).shuffle(groups)
    for g in groups:
        jpd = g["J_pd"]
        gid = str(abs(hash(json.dumps(jpd, sort_keys=True))) % (10**10))
        marker = os.path.join(KN, f"sudone_{gid}_p{_pass}")
        if os.path.exists(marker):
            continue
        if all(os.path.exists(os.path.join(KN, f"smoothupcand_{k['task']}.json")) for k in g["ks"]):
            open(marker, "w").write(""); continue
        t0 = time.time()
        seed = 8191 + int(_pass) * 6151 + (int(gid) % 99991)
        r = deep_ribbon(jpd, seed, budget)
        rec = {"group": gid, "n_ks": len(g["ks"]), "sec": round(time.time() - t0), "found": bool(r)}
        if r:
            for k in g["ks"]:
                json.dump({"task": k["task"], "name": k["name"], "start": k["start"],
                           "band": k["band"], "J_pd": jpd, "ribbon": r,
                           "route": "smooth-upgrade: ribbon disc for the Delta=1 band partner J"},
                          open(os.path.join(KN, f"smoothupcand_{k['task']}.json"), "w"))
            rec["cand_tasks"] = [k["task"] for k in g["ks"]]
            print(f"SMOOTH-UPGRADE CANDIDATE: J ribbon -> {len(g['ks'])} knot(s) ({rec['sec']}s)", flush=True)
        else:
            print(f"group {gid}: none ({rec['sec']}s, {len(g['ks'])} ks)", flush=True)
        open(out, "a").write(json.dumps(rec) + "\n")
        open(marker, "w").write("")


if __name__ == "__main__":
    main()
