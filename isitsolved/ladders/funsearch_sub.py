#!/usr/bin/env python3
# Independent reimplementation of the FunSearch 512-cap predicate in F_3^8
# (Romera-Paredes et al., Nature 625 (2024), Fig 4c / Supp E.23), transcribed from the
# Holden repo's code/verify_funsearch.py predicate. Generate the 512 points, re-verify
# with my own pair-checker, write the ladder cert.
from itertools import product
import json, os

SUPPORTS = {
    (0,1,2,3),(0,1,2,5),(0,1,2,7),(0,1,2,6),(0,1,3,7),(0,1,6,7),
    (0,3,6,7),(0,5,6,7),(0,1,5,7),(1,3,4,6),(1,4,5,6),(0,2,3,6),
    (2,3,4,7),(2,4,5,7),(0,2,6,7),(0,2,5,6),(1,2,4,7),(1,2,4,6),
    (1,3,4,7),(1,4,6,7),(1,4,5,7),(2,3,4,6),(2,4,6,7),(2,4,5,6),
}
ZERO_TRIPLES = {
    (0,4,7),(0,2,4),(0,1,4),(0,4,6),
    (1,2,6),(2,6,7),(1,2,7),(1,6,7),
}

def predicate_part(x):
    support = tuple(i for i,a in enumerate(x) if a)
    rho = sum(x[i]==x[8-i] for i in (1,2,3))
    if len(support)==8 and rho>=2:
        return 'weight 8'
    if support in SUPPORTS and rho<=1:
        return 'weight 4, rho=0' if rho==0 else 'weight 4, rho=1'
    zeros = tuple(i for i,a in enumerate(x) if a==0)
    if (zeros in ZERO_TRIPLES and rho<=1
            and x[1]*x[7]%3 != 1 and x[2]*x[6]%3 != 1):
        return 'weight 5'
    return None

def is_cap(V):
    S=set(V); Vl=list(S); n=len(Vl); w=len(Vl[0])
    for i in range(n):
        x=Vl[i]
        for j in range(i+1,n):
            y=Vl[j]
            z=tuple((-(x[k]+y[k]))%3 for k in range(w))
            if z!=x and z!=y and z in S: return (False,(x,y,z))
    return (True,None)

from collections import Counter
selected = {x:predicate_part(x) for x in product(range(3),repeat=8) if predicate_part(x) is not None}
cnt = Counter(selected.values())
print("selected:", len(selected), "| part counts:", dict(cnt))
assert len(selected)==512, len(selected)
assert sorted(cnt.values())==[128]*4, cnt
cap8 = sorted(selected)
ok,bad = is_cap(cap8); assert ok, f"512-cap INVALID {bad}"
print("FunSearch 512-cap in F_3^8: 512 distinct points, IS_CAP=True")

out="/tmp/claude-0/s/996859327849/scratchpad/codes/capset_subs"; os.makedirs(out,exist_ok=True)
json.dump({"key":"n=8","vectors":[list(v) for v in cap8]}, open(f"{out}/n8.json","w"))
print(f"wrote {out}/n8.json (512)")
