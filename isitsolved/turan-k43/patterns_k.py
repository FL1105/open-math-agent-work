#!/usr/bin/env python3
"""Generalize the pattern enumeration to k equal parts. Exact rational arithmetic.
Finds the max K_4^3-free edge density over all k-part partition patterns (equal parts)."""
import sys
from itertools import combinations_with_replacement as cwr
from fractions import Fraction as F
from math import factorial, prod
from collections import Counter

def run(k):
    types=[tuple(sorted(t)) for t in cwr(range(k),3)]
    tidx={t:i for i,t in enumerate(types)}
    def weight(t):
        c=Counter(t); mult=factorial(3)//prod(factorial(v) for v in c.values())
        return F(mult, k**3)
    W=[weight(t) for t in types]
    assert sum(W)==1, sum(W)
    fourtypes=[tuple(sorted(q)) for q in cwr(range(k),4)]
    # for each 4-type, the bitmask of its 4 sub-triple type-indices
    masks=[]
    for q in fourtypes:
        m=0
        for i in range(4):
            st=tuple(sorted(q[:i]+q[i+1:])); m|=(1<<tidx[st])
        masks.append(m)
    nT=len(types)
    best=F(0); winners=[]
    # iterate all subsets via bitmask
    for P in range(1<<nT):
        # free iff no 4-type has all its sub-triples in P
        free=True
        for m in masks:
            if (P & m)==m:
                free=False; break
        if not free: continue
        d=F(0); x=P; i=0
        while x:
            if x&1: d+=W[i]
            x>>=1; i+=1
        if d>best: best=d; winners=[P]
        elif d==best: winners.append(P)
    def decode(P):
        return [types[i] for i in range(nT) if P>>i & 1]
    print(f"k={k}: {nT} types, {len(fourtypes)} four-types, {1<<nT} patterns scanned")
    print(f"  max K4^3-free density = {best} = {float(best):.6f}   (5/9={5/9:.6f})")
    print(f"  #optimizers = {len(winners)}")
    if len(winners)<=6:
        for P in winners: print("   ", decode(P))

if __name__=='__main__':
    k=int(sys.argv[1]) if len(sys.argv)>1 else 4
    run(k)
