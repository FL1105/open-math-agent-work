#!/usr/bin/env python3
"""Harvest smooth upgrades. For each smoothhit_<rep>.json, independently re-confirm that the
partner J bounds a ribbon disk (fresh ribbon2 search, not the stored move), then for every
certified knot whose partner J is isometric to the representative's J, record a SMOOTH upgrade:
K -> J (certified non-orientable band) + ribbon disk for J => smooth Moebius band => gamma_4 = 1
smoothly. Sets gamma4_smooth=1 on those certificates.json entries and prints the upgraded tasks.
Idempotent; safe to re-run."""
import warnings; warnings.filterwarnings('ignore')
import glob, json, os, sys, snappy, ribbon2

HERE = os.path.dirname(os.path.abspath(__file__))
CJ = "/home/user/open-math-agent-work/isitsolved/knots-4-manifolds/certificates.json"

def is_ribbon(J_pd, budget=20):
    for s in range(budget):
        if ribbon2.ribbon_twisted(J_pd, 250, 3, 1000 + s):
            return True
        if ribbon2.ribbon_two(J_pd, 50, 6, 2, 2000 + s):
            return True
    return False

def main():
    cj = json.load(open(CJ))
    by_task = {c["task"]: c for c in cj}
    upgraded = []
    hits = sorted(glob.glob(f"{HERE}/smoothhit_*.json"))
    for hf in hits:
        h = json.load(open(hf))
        rep = h["rep_task"]; J = h["J_pd"]; group = h.get("group_tasks", [rep])
        if not is_ribbon(J):
            print(json.dumps({"rep": rep, "reconfirm": False})); continue
        Erep = snappy.Link(J).exterior()
        for task in group:
            e = by_task.get(task)
            if not e or e.get("gamma4_smooth") == 1:
                continue
            # confirm this member's partner J is the same knot as the representative's J
            try:
                same = snappy.Link(e["J_pd"]).exterior().is_isometric_to(Erep)
            except Exception:
                same = False
            if not same:
                print(json.dumps({"task": task, "skipped": "J not isometric to rep"})); continue
            e["gamma4_smooth"] = 1
            e["smooth_ribbon"] = {"rep_task": rep, "kind": h.get("kind")}
            upgraded.append(task)
    if upgraded:
        json.dump(cj, open(CJ, "w"), indent=1)
    print(json.dumps({"upgraded": upgraded, "n": len(upgraded)}))

if __name__ == "__main__":
    main()
