#!/usr/bin/env python3
# Kissing-number ladder: explicit integer configurations (equal norm, pairwise dot <= N/2),
# each proving tau(d) >= m, independently verified here.
#   d=1 : 2    (+/-1)
#   d=3 : 12   D3 minimal vectors            (exact kissing number)
#   d=4 : 24   D4 minimal vectors            (exact)
#   d=5 : 40   D5 minimal vectors            (exact)
#   d=8 : 240  E8 root system                (exact kissing number)
# Classical lattices (D_n; E8 Korkine-Zolotareff). We only certify the configurations.
from itertools import combinations, product
import json, os

def Dn(n):
    """Minimal vectors of D_n: two nonzero coords, each +/-1. Count 2n(n-1), norm^2=2."""
    V=[]
    for i,j in combinations(range(n),2):
        for si in (1,-1):
            for sj in (1,-1):
                v=[0]*n; v[i]=si; v[j]=sj; V.append(tuple(v))
    return V

def E8():
    """240 roots, scaled to integer norm^2 = 8.
    type A: two coords +/-2, rest 0  (112).  type B: all +/-1, even # of -1 (128)."""
    V=[]
    for i,j in combinations(range(8),2):
        for si in (2,-2):
            for sj in (2,-2):
                v=[0]*8; v[i]=si; v[j]=sj; V.append(tuple(v))
    for signs in product((1,-1),repeat=8):
        if signs.count(-1)%2==0:
            V.append(tuple(signs))
    return V

def check_kissing(V):
    """Equal squared norm; every distinct pair has dot <= N/2 (exact integers)."""
    norms={sum(c*c for c in v) for v in V}
    assert len(norms)==1, f"unequal norms: {sorted(norms)[:5]}"
    N=norms.pop()
    assert len(set(V))==len(V), "duplicate vectors"
    m=len(V)
    for i in range(m):
        a=V[i]
        for j in range(i+1,m):
            b=V[j]
            d=sum(a[k]*b[k] for k in range(len(a)))
            if 2*d>N:                     # dot > N/2  => angle < 60 deg
                return False,(a,b,d,N)
    return True,(None,None,None,N)

configs={1:[(1,),(-1,)], 3:Dn(3), 4:Dn(4), 5:Dn(5), 8:E8()}
expect={1:2,3:12,4:24,5:40,8:240}
out="/tmp/claude-0/s/996859327849/scratchpad/codes/kissing_subs"; os.makedirs(out,exist_ok=True)
for d,V in configs.items():
    assert len(V)==expect[d], f"d={d}: got {len(V)} want {expect[d]}"
    ok,(a,b,dot,N)=check_kissing(V)
    assert ok, f"d={d} FAILED: {a}.{b}={dot} > {N}/2"
    print(f"d={d}: m={len(V)} norm^2={N} VALID (all distinct pairs dot <= N/2)")
    json.dump({"dimension":d,"vectors":[list(v) for v in V]}, open(f"{out}/d{d}.json","w"))
print("all kissing certs built & verified")
