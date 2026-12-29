#!/usr/bin/env python3
# Fill the remaining cap-set rungs with best-known caps, each re-verified by my own checker.
#  n=1..5 : exact maxima 2,4,9,20,45
#  n=7    : 236 (classical Hill / Calderbank-Fishburn: H at t=1, 12 signed axes at t=0, H' at t=-1)
#  n=10   : 2240 = (Hill 112-cap) x (20-cap)   [beats my earlier 2208]
from itertools import product
from math import prod
import json, os, random

def signings(supports,dim):
    pts=set()
    for sup in supports:
        for signs in product((1,2),repeat=len(sup)):
            x=[0]*dim
            for i,a in zip(sup,signs): x[i-1]=a
            pts.add(tuple(x))
    return pts
DESIGN=((1,2,3),(1,2,4),(1,3,5),(1,4,6),(1,5,6),(2,3,6),(2,4,5),(2,5,6),(3,4,5),(3,4,6))
def hill_caps():
    qplus={x for x in product((1,2),repeat=6) if prod(x)%3==1}
    H = signings(DESIGN,6) | qplus
    comps=[tuple(i for i in range(1,7) if i not in b) for b in DESIGN]
    Hp = signings(comps,6) | qplus
    return H, Hp

def is_cap(V):
    S=set(V); Vl=list(S); n=len(Vl); w=len(Vl[0])
    for i in range(n):
        x=Vl[i]
        for j in range(i+1,n):
            y=Vl[j]; z=tuple((-(x[k]+y[k]))%3 for k in range(w))
            if z!=x and z!=y and z in S: return False
    return True

def greedy_cap(n, target, tries=20000, seed=0):
    rng=random.Random(seed); pts=list(product(range(3),repeat=n))
    best=[]
    for _ in range(tries):
        rng.shuffle(pts); S=set(); L=[]
        for p in pts:
            ok=True
            for q in L:
                z=tuple((-(p[k]+q[k]))%3 for k in range(n))
                if z!=p and z!=q and z in S: ok=False; break
            if ok: S.add(p); L.append(p)
        if len(L)>len(best): best=L
        if len(best)>=target: break
    return best

cap45=[tuple(v) for v in json.load(open("caps_comp.json"))["5"]]
cap20=[tuple(v) for v in json.load(open("caps_comp.json"))["4"]]
assert len(cap45)==45 and is_cap(cap45)
assert len(cap20)==20 and is_cap(cap20)
H,Hp=hill_caps(); assert len(H)==112 and len(Hp)==112 and is_cap(H) and is_cap(Hp)

cap1=[(0,),(1,)]
cap2=[(a,b) for a in (0,1) for b in (0,1)]
cap3=greedy_cap(3, 9, seed=1)
assert len(cap3)==9, f"n3 got {len(cap3)}"
axes6=signings(((1,),(2,),(3,),(4,),(5,),(6,)),6)   # 12 signed axes in F3^6
assert len(axes6)==12
cap7 = [(1,)+x for x in H] + [(0,)+a for a in axes6] + [(2,)+x for x in Hp]
cap10 = [a+b for a in H for b in cap20]              # 112 x 20 = 2240

for name,c,dim,size in [("cap1",cap1,1,2),("cap2",cap2,2,4),("cap3",cap3,3,9),
                        ("cap4",cap20,4,20),("cap5",cap45,5,45),("cap7",cap7,7,236),
                        ("cap10",cap10,10,2240)]:
    assert len(c)==size and len(set(c))==size and all(len(v)==dim for v in c), f"{name} shape"
    assert is_cap(c), f"{name} NOT A CAP"
    print(f"{name}: dim={dim} size={size} IS_CAP=True")

out="/tmp/claude-0/s/996859327849/scratchpad/codes/capset_subs"; os.makedirs(out,exist_ok=True)
for key,c in [("n1",cap1),("n2",cap2),("n3",cap3),("n4",cap20),("n5",cap45),("n7",cap7),("n10b",cap10)]:
    k="n="+key[1:]
    json.dump({"key":k,"vectors":[list(v) for v in c]}, open(f"{out}/{key}.json","w"))
print("all remaining certs written & verified")
