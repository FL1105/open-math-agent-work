#!/usr/bin/env python3
# Independent reimplementation of Holden repo's code/hill.py (standard-library, deterministic):
# the exact-maximum 112-cap in F_3^6 (Hill 1973). Then n=12 = 112-cap x 112-cap = 12544.
# Everything re-verified with my own pair-checker before writing certs.
from itertools import product
from math import prod
import json, os

DESIGN = ((1,2,3),(1,2,4),(1,3,5),(1,4,6),(1,5,6),(2,3,6),(2,4,5),(2,5,6),(3,4,5),(3,4,6))

def signings(supports, dim):
    pts=set()
    for sup in supports:
        for signs in product((1,2), repeat=len(sup)):
            x=[0]*dim
            for i,a in zip(sup,signs): x[i-1]=a
            pts.add(tuple(x))
    return pts

def hill112():
    P = signings(DESIGN,6)                                   # 80
    qplus = {x for x in product((1,2),repeat=6) if prod(x)%3==1}  # 32
    assert len(P)==80 and len(qplus)==32 and not (P & qplus)
    return P | qplus

def is_cap(V):
    S=set(V); Vl=list(S); n=len(Vl);
    if not n: return True
    w=len(Vl[0])
    for i in range(n):
        x=Vl[i]
        for j in range(i+1,n):
            y=Vl[j]
            z=tuple((-(x[k]+y[k]))%3 for k in range(w))
            if z!=x and z!=y and z in S: return (False,(x,y,z))
    return (True,None)

H = sorted(hill112())
assert len(H)==112, len(H)
ok,bad = is_cap(H); assert ok, f"112-cap INVALID {bad}"
print("Hill 112-cap in F_3^6: 112 distinct points, IS_CAP=True")

cap12 = [a+b for a in H for b in H]      # product, dim 12, 112*112=12544
assert len(cap12)==12544 and len(set(cap12))==12544 and all(len(v)==12 for v in cap12)
print("verifying n=12 product (12544 pts, brute force)...", flush=True)
ok,bad = is_cap(cap12); assert ok, f"cap12 INVALID {bad}"
print("  cap12 (112x112) IS_CAP=True")

out="/tmp/claude-0/s/996859327849/scratchpad/codes/capset_subs"
os.makedirs(out,exist_ok=True)
json.dump({"key":"n=6","vectors":[list(v) for v in H]}, open(f"{out}/n6.json","w"))
json.dump({"key":"n=12","vectors":[list(v) for v in cap12]}, open(f"{out}/n12b.json","w"))
print(f"wrote {out}/n6.json (112) and {out}/n12b.json (12544)")
