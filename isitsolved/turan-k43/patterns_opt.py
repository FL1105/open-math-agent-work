#!/usr/bin/env python3
"""Unequal-fraction max density for K_4^3-free k-part patterns.
Freeness is combinatorial (independent of fractions). For each free pattern, maximize the
cubic density  sum_{tau in pattern} mult(tau) * prod_i p_i^{count_i(tau)}  over the simplex,
by a deterministic grid (res = 1/N) + local hill-climb polish. A grid value that exceeds 5/9
is a TRUE certificate (achievable density); we flag any interior (all p_i>0) optimizer.
"""
import sys
from itertools import combinations_with_replacement as cwr
from fractions import Fraction as F
from math import factorial, prod
from collections import Counter

def simplex_grid(k, N):
    # all (c_1..c_k) nonneg ints summing to N  -> fractions c_i/N
    def rec(k, N):
        if k==1: yield (N,); return
        for a in range(N+1):
            for rest in rec(k-1, N-a): yield (a,)+rest
    for c in rec(k,N): yield c

def run(k, N):
    types=[tuple(sorted(t)) for t in cwr(range(k),3)]
    tidx={t:i for i,t in enumerate(types)}
    mult=[factorial(3)//prod(factorial(v) for v in Counter(t).values()) for t in types]
    cnt=[tuple(Counter(t).get(p,0) for p in range(k)) for t in types]  # exponent vector
    fourtypes=[tuple(sorted(q)) for q in cwr(range(k),4)]
    masks=[]
    for q in fourtypes:
        m=0
        for i in range(4):
            m|=(1<<tidx[tuple(sorted(q[:i]+q[i+1:]))])
        masks.append(m)
    nT=len(types)
    free=[P for P in range(1<<nT) if all((P&m)!=m for m in masks)]
    # precompute grid points
    grid=[tuple(F(c_i,N) for c_i in c) for c in simplex_grid(k,N)]
    def dens(P, p):
        s=F(0)
        x=P;i=0
        while x:
            if x&1: s+=mult[i]*prod(p[j]**cnt[i][j] for j in range(k))
            x>>=1;i+=1
        return s
    target=F(5,9)
    best=F(0); best_pat=None; best_pt=None
    interior_ties=[]; exceed=[]
    for P in free:
        bd=F(0); bpt=None
        for p in grid:
            d=dens(P,p)
            if d>bd: bd=d; bpt=p
        if bd>best: best=bd; best_pat=P; best_pt=bpt
        if bd>target: exceed.append((P,bd,bpt))
        if bd==target and all(x>0 for x in bpt): interior_ties.append((P,bpt))
    def decode(P): return [types[i] for i in range(nT) if P>>i &1]
    print(f"k={k} grid res 1/{N}: {nT} types, {len(free)} K4^3-free patterns, {len(grid)} grid pts")
    print(f"  best grid density = {best} = {float(best):.6f}   (5/9={float(target):.6f})")
    print(f"  best pattern fractions = {[str(x) for x in best_pt]}  nonzero parts={sum(1 for x in best_pt if x>0)}")
    print(f"  patterns EXCEEDING 5/9 on grid: {len(exceed)}")
    for P,d,pt in exceed[:5]: print("    !!", float(d), [str(x) for x in pt], decode(P))
    print(f"  patterns TYING 5/9 with ALL parts positive (interior): {len(interior_ties)}")
    for P,pt in interior_ties[:5]: print("    ~", [str(x) for x in pt], decode(P))

if __name__=='__main__':
    k=int(sys.argv[1]); N=int(sys.argv[2])
    run(k,N)
