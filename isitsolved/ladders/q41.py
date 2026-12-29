#!/usr/bin/env python3
import sys, json
sys.path.insert(0, "/tmp/claude-0/s/996859327849/scratchpad/codes")
import singer
from math import gcd
from itertools import combinations

N,D = singer.singer_difference_set(41)
print("q=41: N=",N,"|D|=",len(D))

def best_drop(N,D,k):
    best=None
    units=[c for c in range(1,N) if gcd(c,N)==1]
    for c in units:
        m=sorted((c*d)%N for d in D)
        for combo in combinations(range(len(m)),k):
            s=set(combo); sub=[m[i] for i in range(len(m)) if i not in s]
            r=singer._cut(N,sub)
            if best is None or r[-1]<best[-1]: best=r
    return best

bk={40:1282,39:1252}
for k,order in [(2,40),(3,39)]:
    r=best_drop(N,D,k); L=r[-1]; ok=singer.is_golomb(r)
    print(f"order {order}: length={L} golomb={ok} best_known={bk[order]}"
          + ("  == BEST-KNOWN" if L==bk[order] else f"  (best-known {bk[order]})"))
    if ok and L<=bk[order]:
        json.dump({"marks":r}, open(f"/tmp/claude-0/s/996859327849/scratchpad/codes/golomb_subs/g{order}.json","w"))
        print(f"  wrote g{order}.json")
