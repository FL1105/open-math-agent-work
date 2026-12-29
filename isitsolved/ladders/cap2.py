#!/usr/bin/env python3
"""Faster cap search via incremental local search (random-walk add/remove).
Maintains blocked[z] = #pairs {p,x} in S with p+x+z=0, so 'addable' points are O(1)."""
import random, time
from cap import cap_ok, product_cap

def neg(p, x, n):
    return tuple((-(p[k]+x[k])) % 3 for k in range(n))

def search(n, steps, seed=0, verbose=False):
    rng = random.Random(seed)
    pts = [tuple((i//(3**k))%3 for k in range(n)) for i in range(3**n)]
    idx = {p:i for i,p in enumerate(pts)}
    blocked = [0]*len(pts)      # count of forbidding pairs
    inS = [False]*len(pts)
    free = set(range(len(pts))) # indices with blocked==0 and not in S
    S = set()
    def add(pi):
        p = pts[pi]
        for xi in S:
            z = neg(p, pts[xi], n); zi = idx[z]
            if blocked[zi]==0: free.discard(zi)
            blocked[zi]+=1
        inS[pi]=True; S.add(pi); free.discard(pi)
    def remove(pi):
        p = pts[pi]
        S.discard(pi); inS[pi]=False
        for xi in S:
            z = neg(p, pts[xi], n); zi = idx[z]
            blocked[zi]-=1
            if blocked[zi]==0 and not inS[zi]: free.add(zi)
        if blocked[pi]==0: free.add(pi)
    best = []
    for st in range(steps):
        if free:
            pi = rng.choice(tuple(free)); add(pi)
            if len(S) > len(best):
                best = [pts[i] for i in S]
        else:
            # stuck: remove a few random points to escape
            for _ in range(rng.randint(1,3)):
                if S: remove(rng.choice(tuple(S)))
    return best

if __name__ == "__main__":
    import sys
    targets = {4:(300000,20), 5:(400000,45), 6:(900000,112)}
    comps = {}
    for n,(steps,mx) in targets.items():
        t=time.time(); best=[]
        for seed in range(6):
            c = search(n, steps//6, seed=seed)
            if len(c)>len(best): best=c
            if len(best)>=mx: break
        ok,wit = cap_ok(best)
        comps[n]=best
        print(f"dim{n}: size {len(best)} (max {mx}) cap_ok={ok} ({time.time()-t:.1f}s)")
    # save components
    import json
    json.dump({str(n):comps[n] for n in comps}, open("/tmp/claude-0/s/996859327849/scratchpad/codes/caps_comp.json","w"))
    print("saved components")
