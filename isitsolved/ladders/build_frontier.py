#!/usr/bin/env python3
# Frontier product caps: n=13 = 512-cap x 45-cap = 23040 ; n=14 = 512-cap x 112-cap = 57344.
# Factors are each independently re-verified here; the product of caps is a cap (proven), and the
# ladder's dry_run re-checks every pair as the independent machine verification before publishing.
from itertools import product
from math import prod
import json, os

def signings(supports,dim):
    pts=set()
    for sup in supports:
        for signs in product((1,2),repeat=len(sup)):
            x=[0]*dim
            for i,a in zip(sup,signs): x[i-1]=a
            pts.add(tuple(x))
    return pts
DESIGN=((1,2,3),(1,2,4),(1,3,5),(1,4,6),(1,5,6),(2,3,6),(2,4,5),(2,5,6),(3,4,5),(3,4,6))
def hill112():
    return signings(DESIGN,6) | {x for x in product((1,2),repeat=6) if prod(x)%3==1}

SUP={(0,1,2,3),(0,1,2,5),(0,1,2,7),(0,1,2,6),(0,1,3,7),(0,1,6,7),(0,3,6,7),(0,5,6,7),(0,1,5,7),
 (1,3,4,6),(1,4,5,6),(0,2,3,6),(2,3,4,7),(2,4,5,7),(0,2,6,7),(0,2,5,6),(1,2,4,7),(1,2,4,6),
 (1,3,4,7),(1,4,6,7),(1,4,5,7),(2,3,4,6),(2,4,6,7),(2,4,5,6)}
ZT={(0,4,7),(0,2,4),(0,1,4),(0,4,6),(1,2,6),(2,6,7),(1,2,7),(1,6,7)}
def pred(x):
    sup=tuple(i for i,a in enumerate(x) if a); rho=sum(x[i]==x[8-i] for i in (1,2,3))
    if len(sup)==8 and rho>=2: return 1
    if sup in SUP and rho<=1: return 1
    z=tuple(i for i,a in enumerate(x) if a==0)
    if z in ZT and rho<=1 and x[1]*x[7]%3!=1 and x[2]*x[6]%3!=1: return 1
    return None
def funsearch512():
    return [x for x in product(range(3),repeat=8) if pred(x)]

def is_cap(V):
    S=set(V); Vl=list(S); n=len(Vl); w=len(Vl[0])
    for i in range(n):
        x=Vl[i]
        for j in range(i+1,n):
            y=Vl[j]; z=tuple((-(x[k]+y[k]))%3 for k in range(w))
            if z!=x and z!=y and z in S: return False
    return True

cap45=[tuple(v) for v in json.load(open("caps_comp.json"))["5"]]
cap112=sorted(hill112()); cap512=funsearch512()
assert len(cap45)==45 and is_cap(cap45), "45-cap bad"
assert len(cap112)==112 and is_cap(cap112), "112-cap bad"
assert len(cap512)==512 and is_cap(cap512), "512-cap bad"
print("factors re-verified: 45 (n5), 112 (n6), 512 (n8) all IS_CAP=True")

def prod_cap(A,B): return [a+b for a in A for b in B]
cap13=prod_cap(cap512,cap45); cap14=prod_cap(cap512,cap112)
assert len(cap13)==23040 and len(set(cap13))==23040 and all(len(v)==13 for v in cap13)
assert len(cap14)==57344 and len(set(cap14))==57344 and all(len(v)==14 for v in cap14)
out="/tmp/claude-0/s/996859327849/scratchpad/codes/capset_subs"; os.makedirs(out,exist_ok=True)
json.dump({"key":"n=13","vectors":[list(v) for v in cap13]}, open(f"{out}/n13.json","w"))
json.dump({"key":"n=14","vectors":[list(v) for v in cap14]}, open(f"{out}/n14.json","w"))
print(f"wrote n13 (23040, 512x45) and n14 (57344, 512x112)")
