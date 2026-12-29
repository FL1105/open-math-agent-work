#!/usr/bin/env python3
# Bose (affine-plane) construction: for prime q, GF(q^2) with primitive theta,
# B = { dlog_theta(theta + b) : b in GF(q) } is a Sidon set of size q mod M=q^2-1
# (a modular Golomb ruler). Minimize linear length over multipliers and drop-k.
from math import gcd
from itertools import combinations
import json, sys

def nonresidue(q):
    for s in range(2,q):
        if pow(s,(q-1)//2,q)==q-1: return s
    raise RuntimeError

def gfq2(q):
    s=nonresidue(q)                      # x^2 = s
    def mul(u,v):
        a0,a1=u; b0,b1=v
        return ((a0*b0 + a1*b1*s)%q, (a0*b1+a1*b0)%q)
    return s,mul

def bose_set(q):
    s,mul=gfq2(q); M=q*q-1
    def powe(u,n):
        r=(1,0)
        while n>0:
            if n&1: r=mul(r,u)
            n>>=1; u=mul(u,u)
        return r
    # find primitive theta in GF(q^2)*
    def order_ok(t):
        for p in set_factor(M):
            if powe(t,M//p)==(1,0): return False
        return True
    theta=None
    for a0 in range(q):
        for a1 in range(1,q):
            t=(a0,a1)
            if order_ok(t): theta=t; break
        if theta: break
    # discrete log table
    dlog={}; cur=(1,0)
    for i in range(M):
        if cur not in dlog: dlog[cur]=i
        cur=mul(cur,theta)
    B=[]
    for b in range(q):
        y=((theta[0]+b)%q, theta[1])     # theta + b
        B.append(dlog[y])
    B=sorted(set(B))
    assert len(B)==q, f"|B|={len(B)}!={q}"
    return M,B

def set_factor(n):
    f=set(); d=2
    while d*d<=n:
        while n%d==0: f.add(d); n//=d
        d+=1
    if n>1: f.add(n)
    return f

def _cut(M,m):
    k=len(m); gaps=[(m[(i+1)%k]-m[i])%M for i in range(k)]
    gi=max(range(k), key=lambda i:gaps[i]); start=m[(gi+1)%k]
    return sorted((x-start)%M for x in m)

def is_golomb(marks):
    d=[marks[j]-marks[i] for i in range(len(marks)) for j in range(i+1,len(marks))]
    return len(d)==len(set(d))

def best(M,B,k):
    bst=None; units=[c for c in range(1,M) if gcd(c,M)==1]
    for c in units:
        m=sorted((c*d)%M for d in B)
        if k==0:
            r=_cut(M,m)
            if bst is None or r[-1]<bst[-1]: bst=r
        else:
            for combo in combinations(range(len(m)),k):
                ss=set(combo); sub=[m[i] for i in range(len(m)) if i not in ss]
                r=_cut(M,sub)
                if bst is None or r[-1]<bst[-1]: bst=r
    return bst

if __name__=="__main__":
    bk={37:1099,36:1005,35:987,34:938,41:None,40:1282}
    jobs=[(37,0,37),(37,1,36),(37,2,35),(37,3,34),(41,1,40)]
    import os; os.makedirs("golomb_subs",exist_ok=True)
    for q,k,order in jobs:
        M,B=bose_set(q)
        r=best(M,B,k); L=r[-1]; ok=is_golomb(r); target=bk.get(order)
        tag="== BEST-KNOWN" if (target and L==target) else (f"(best-known {target})" if target else "")
        print(f"q={q} drop{k} -> order {order}: length={L} golomb={ok} {tag}", flush=True)
        if ok and target and L<=target:
            json.dump({"marks":r}, open(f"golomb_subs/g{order}.json","w")); print(f"  wrote g{order}.json")
