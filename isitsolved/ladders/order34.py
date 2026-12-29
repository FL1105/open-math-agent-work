#!/usr/bin/env python3
# Order-34 Golomb ruler: drop-k from a cyclic difference set, done efficiently.
# To minimize linear length = N - (max gap after cutting), remove k CONSECUTIVE marks
# (merging k+1 adjacent cyclic gaps into one) -> sliding-window max sum of (k+1) gaps.
import sys, json
sys.path.insert(0,"/tmp/claude-0/s/996859327849/scratchpad/codes")
import singer, bose
from math import gcd

def best_dropk_window(N, D, k):
    """Return (length, marks) of the shortest (|D|-k)-mark ruler, removing k consecutive marks."""
    units=[c for c in range(1,N) if gcd(c,N)==1]
    best=None
    n=len(D)
    for c in units:
        m=sorted((c*d)%N for d in D)
        gaps=[(m[(i+1)%n]-m[i])%N for i in range(n)]   # gap i is between m[i] and m[i+1]
        # window of (k+1) consecutive gaps starting at i covers gaps i..i+k (cyclic),
        # i.e. removing marks m[i+1..i+k] merges them; remaining cut starts at m[i+1+k]
        w=k+1
        for i in range(n):
            s=sum(gaps[(i+j)%n] for j in range(w))
            length=N-s
            if best is None or length<best[0]:
                best=(length, c, i)
    # reconstruct marks for the best (c,i): remove m[i+1..i+k], cut so the big gap is the wrap
    length,c,i=best
    m=sorted((c*d)%N for d in D)
    remove={ (i+1+j)%n for j in range(k) }
    kept=[m[t] for t in range(n) if t not in remove]
    start=m[(i+1+k)%n]                      # first mark after the merged gap
    marks=sorted((x-start)%N for x in kept)
    return marks

def is_golomb(marks):
    d=[marks[j]-marks[i] for i in range(len(marks)) for j in range(i+1,len(marks))]
    return len(d)==len(set(d))

cands=[]
# Singer (projective) q=37 (38 marks) drop4 ; q=41 (42) drop8
for q,k in [(37,4),(41,8)]:
    N,D=singer.singer_difference_set(q)
    marks=best_dropk_window(N,D,k)
    cands.append(("Singer q=%d drop%d"%(q,k), marks))
# Bose (affine) q=37 (37 marks) drop3 ; q=41 (41) drop7
for q,k in [(37,3),(41,7)]:
    M,B=bose.bose_set(q)
    marks=best_dropk_window(M,B,k)
    cands.append(("Bose q=%d drop%d"%(q,k), marks))

best=None
for name,marks in cands:
    ok=is_golomb(marks) and len(marks)==34
    print(f"{name}: {len(marks)} marks length={marks[-1]} golomb={is_golomb(marks)}")
    if ok and (best is None or marks[-1]<best[1][-1]): best=(name,marks)

print("best-known target: 938")
if best:
    name,marks=best
    print(f"BEST: {name} length={marks[-1]}" + ("  == BEST-KNOWN" if marks[-1]==938 else f"  (vs 938)"))
    if marks[-1]<=938:
        json.dump({"marks":marks}, open("/tmp/claude-0/s/996859327849/scratchpad/codes/golomb_subs/g34.json","w"))
        print("wrote g34.json")
