#!/usr/bin/env python3
"""Targeted smooth-upgrade search. For every certified topological cert whose partner knot J
has tau = eps = 0 (a necessary condition for J to be smoothly slice), search J for a ribbon
disk (J -> 2-comp -> unlink, via ribbon2). If J is smoothly slice then, since K -> J is a
certified non-orientable band, K bounds a *smooth* Moebius band => gamma_4(K) = 1 smoothly
(strictly stronger than the existing topological certificate).

Partners are grouped by rounded exterior volume so each distinct J is searched once; a hit on a
representative upgrades every knot sharing that J (confirmed isometric at harvest).

usage: smooth178.py <seed> <worker> <nworkers> [budget_rounds]
Writes smoothhit_<reptask>.json on success.
"""
import warnings; warnings.filterwarnings('ignore')
import json, os, sys, random, collections, snappy, ribbon2

CJ = "/home/user/open-math-agent-work/isitsolved/knots-4-manifolds/certificates.json"
HERE = os.path.dirname(os.path.abspath(__file__))

def representatives():
    d = json.load(open(CJ))
    cand = [x for x in d if x.get("checks", {}).get("tau") == 0 and x.get("checks", {}).get("eps") == 0]
    groups = collections.OrderedDict()
    for x in cand:
        key = round(float(x.get("J_volume") or 0), 4)
        groups.setdefault(key, []).append(x)
    reps = []
    for key, xs in groups.items():
        reps.append({"vol": key, "rep_task": xs[0]["task"], "J_pd": xs[0]["J_pd"],
                     "group_tasks": [y["task"] for y in xs]})
    return reps

def main():
    seed = int(sys.argv[1]); w = int(sys.argv[2]); nw = int(sys.argv[3])
    budget = int(sys.argv[4]) if len(sys.argv) > 4 else 10
    reps = representatives()
    rng = random.Random(seed * 10007 + w)
    for idx, rep in enumerate(reps):
        if idx % nw != w:
            continue
        task = rep["rep_task"]
        if os.path.exists(f"{HERE}/smoothhit_{task}.json") or os.path.exists(f"{HERE}/smoothdone_{task}"):
            continue
        J = rep["J_pd"]
        found = None
        for r in range(budget):
            s = rng.randint(0, 10**7)
            out = ribbon2.ribbon_twisted(J, 200, 3, s)
            if out:
                found = ("one-band", out); break
            out = ribbon2.ribbon_two(J, 40, 6, 2, s)
            if out:
                found = ("two-band", out); break
            print(f"w{w} vol{rep['vol']} {task} round{r} none", flush=True)
        if found:
            json.dump({"rep_task": task, "vol": rep["vol"], "J_pd": J,
                       "group_tasks": rep["group_tasks"], "kind": found[0], "ribbon": found[1]},
                      open(f"{HERE}/smoothhit_{task}.json", "w"))
            print(f"SMOOTH HIT {task} vol{rep['vol']} {found[0]}", flush=True)
        else:
            open(f"{HERE}/smoothdone_{task}", "w").close()
            print(f"w{w} vol{rep['vol']} {task} exhausted budget {budget}", flush=True)

if __name__ == "__main__":
    main()
