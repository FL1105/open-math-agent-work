#!/usr/bin/env python3
"""Merge in-container-verified topological hits into the repo's certificates.json.
Reads verified_certs.jsonl (verify_topo.py output, OK==True lines) and, for each task,
pulls start_diagram_pd / band / J_pd from twtopo_<task>.json and J_vol/tau/eps from the
verified line, builds a cert entry identical to the manual schema, and appends any task not
already certified. Prints the newly added tasks (for the batched report). Idempotent."""
import json, os, sys

KN = os.path.dirname(os.path.abspath(__file__))
CJ = "/home/user/open-math-agent-work/isitsolved/knots-4-manifolds/certificates.json"
VC = os.path.join(KN, "verified_certs.jsonl")

def name_disp(task):
    # knot-12a1263 -> 12a_1263 ; knot-13n4999 -> 13n_4999
    s = task.replace("knot-", "")
    for i, ch in enumerate(s):
        if ch.isalpha():
            return s[: i + 1] + "_" + s[i + 1 :]
    return s

def main():
    cj = json.load(open(CJ))
    have = {c["task"] for c in cj}
    added = []
    if not os.path.exists(VC):
        print(json.dumps({"added": [], "note": "no verified_certs.jsonl"})); return
    seen = set()
    for line in open(VC):
        line = line.strip()
        if not line:
            continue
        try:
            v = json.loads(line)
        except Exception:
            continue
        task = v.get("task")
        if not task or v.get("OK") is not True or task in have or task in seen:
            continue
        tw = os.path.join(KN, f"twtopo_{task}.json")
        if not os.path.exists(tw):
            continue
        h = json.load(open(tw))
        pd, ci, fam, k, hh, res = h["topo"][0]
        entry = {
            "knot": h.get("name", name_disp(task)),
            "task": task,
            "start_diagram_pd": pd,
            "band": {"crossing_index": ci, "family": fam, "k": k, "handedness": hh},
            "J_pd": res,
            "J_identified": v.get("J_id", "[]"),
            "J_volume": v.get("J_vol"),
            "checks": {"iso": True, "ncomp": 1, "alex_diag": [1], "alex_pi1": [1],
                       "alex_hfk": [1], "det": 1, "tau": v.get("tau"), "eps": v.get("eps")},
            "OK": True,
        }
        cj.append(entry); seen.add(task); added.append(task)
    if added:
        json.dump(cj, open(CJ, "w"), indent=1)
    print(json.dumps({"added": added, "count": len(cj)}))

if __name__ == "__main__":
    main()
