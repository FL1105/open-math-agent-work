#!/usr/bin/env python3
"""Turán's conjectured extremal construction for the (3,4)-Turán problem π(K_4^3)=5/9.
Build it on n vertices, verify K_4^3-freeness exactly, and show edge density -> 5/9.

Construction (Turán): partition V into 3 parts V_0,V_1,V_2 (indices mod 3), equal size.
A triple is an edge iff it is EITHER
  (a) transversal: one vertex in each part, OR
  (b) 'two-and-next': two vertices in V_i and one in V_{i+1 mod 3}.
"""
from itertools import combinations
import sys

def part(v, s):            # which part a vertex is in (parts are contiguous blocks of size s)
    return v // s

def is_edge(t, s):
    a,b,c = sorted(part(v,s) for v in t)
    parts = (a,b,c)
    if parts == (0,1,2):                       # transversal
        return True
    # two-and-next: multiset {i,i,i+1 mod 3}
    from collections import Counter
    cnt = Counter(parts)
    for i in range(3):
        if cnt.get(i,0)==2 and cnt.get((i+1)%3,0)==1:
            return True
    return False

def build(n):
    assert n%3==0
    s=n//3
    E=set()
    for t in combinations(range(n),3):
        if is_edge(t,s):
            E.add(t)
    return E,s

def is_K4_free(E,n):
    Eset=E
    for q in combinations(range(n),4):
        # the 4 triples of this quadruple
        faces=list(combinations(q,3))
        if all(tuple(f) in Eset for f in faces):
            return False,q
    return True,None

for n in (3,6,9,12,15,18):
    E,s=build(n)
    total=n*(n-1)*(n-2)//6
    free,wit=is_K4_free(E,n)
    dens=len(E)/total
    print(f"n={n:3d}  edges={len(E):5d}  density={dens:.6f}  K4^3-free={free}" + ("" if free else f"  witness={wit}"))
print(f"limit 5/9 = {5/9:.6f}")
