#!/usr/bin/env python3
"""Enumerate ALL 3-part partition-pattern 3-graphs (equal parts, n->inf) and find the
maximum K_4^3-free edge density.

A 'type' of a triple = sorted multiset of the part-indices (in {0,1,2}) of its 3 vertices.
There are 10 types. A pattern = a subset of the 10 types declared edges.
Asymptotic density weights (equal parts, each fraction 1/3):
  same-part (i,i,i): 1/27 each (3 types)
  two-one   (i,i,j): 1/9  each (6 types)
  transversal(0,1,2): 2/9       (1 type)  -- weights sum to 1.
A pattern contains a K_4^3 iff some 4-vertex part-assignment (any of the 15 sorted
size-4 multisets; all realizable for large equal parts) has ALL FOUR of its sub-triples'
types in the pattern. K_4^3-free = no such 4-type.
"""
from itertools import combinations_with_replacement as cwr, combinations
from fractions import Fraction as F

# the 10 triple types
types=[tuple(sorted(t)) for t in cwr(range(3),3)]
assert len(types)==10
w={}
for t in types:
    d=len(set(t))
    if d==1: w[t]=F(1,27)
    elif d==2: w[t]=F(1,9)
    else: w[t]=F(2,9)
assert sum(w.values())==1

# the 15 four-types and their 4 sub-triple-types
fourtypes=[tuple(sorted(q)) for q in cwr(range(3),4)]
assert len(fourtypes)==15
subtris={ q:[tuple(sorted(q[:i]+q[i+1:])) for i in range(4)] for q in fourtypes }

def k4free(S):
    S=set(S)
    for q in fourtypes:
        if all(st in S for st in subtris[q]):
            return False
    return True

best=F(0); winners=[]
for r in range(11):
    for S in combinations(types, r):
        if not k4free(S): continue
        d=sum(w[t] for t in S)
        if d>best:
            best=d; winners=[set(S)]
        elif d==best:
            winners.append(set(S))

print(f"max K4^3-free density over all 3-part patterns = {best} = {float(best):.6f}")
print(f"number of optimal patterns: {len(winners)}")
turan={(0,1,2),(0,0,1),(1,1,2),(0,2,2)}   # transversal + two-in-i,one-in-(i+1)
print("Turan cyclic pattern density =", sum(w[t] for t in turan), "K4free=",k4free(turan))
print("Turan pattern among optimizers:", any(W==turan for W in winners))
print("\noptimal patterns (as type-sets):")
for W in winners:
    print("  ", sorted(W))
