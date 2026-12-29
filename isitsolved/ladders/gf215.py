#!/usr/bin/env python3
# Singer construction over GF(2^15) with base field GF(2^5) -> q=32, order-33 Golomb ruler.
# N=(2^15-1)/(2^5-1)=1057, |D|=q+1=33. Minimize linear length over multipliers (best-known 859).
from math import gcd
import json, os

P = (1<<15)|(1<<1)|1   # x^15 + x + 1  (primitive over GF(2))

def mul(a,b):
    r=0
    while b:
        if b&1: r^=a
        b>>=1; a<<=1
        if a & (1<<15): a^=P
    return r

def power(a,n):
    r=1
    while n>0:
        if n&1: r=mul(r,a)
        n>>=1; a=mul(a,a)
    return r

def order_is_max(theta):
    m=2**15-1
    for p in (7,31,151):          # 32767 = 7*31*151
        if power(theta, m//p)==1: return False
    return power(theta,m)==1

def _cut(N,m):
    k=len(m); gaps=[(m[(i+1)%k]-m[i])%N for i in range(k)]
    gi=max(range(k), key=lambda i:gaps[i]); start=m[(gi+1)%k]
    return sorted((x-start)%N for x in m)

def is_golomb(marks):
    d=[marks[j]-marks[i] for i in range(len(marks)) for j in range(i+1,len(marks))]
    return len(d)==len(set(d))

theta=2
assert order_is_max(theta), "x is not primitive for this P"
N=(2**15-1)//(2**5-1)   # 1057
# relative trace GF(2^15)->GF(2^5): Tr(y)=y ^ y^(2^5) ^ y^(2^10)
D=[]
cur=1
for i in range(N):
    y=cur
    tr = y ^ power(y,32) ^ power(y,1024)
    if tr==0: D.append(i)
    cur=mul(cur,theta)
print("N=",N,"|D|=",len(D),"(want 33)")
assert len(D)==33

best=None
for c in range(1,N):
    if gcd(c,N)!=1: continue
    m=sorted((c*d)%N for d in D)
    marks=_cut(N,m)
    if best is None or marks[-1]<best[-1]: best=marks
L=best[-1]
print(f"order 33: length={L} golomb={is_golomb(best)} best_known=859"+("  == BEST-KNOWN" if L==859 else f"  (best-known 859)"))
if is_golomb(best) and L<=859:
    json.dump({"marks":best}, open("/tmp/claude-0/s/996859327849/scratchpad/codes/golomb_subs/g33.json","w"))
    print("wrote g33.json")
