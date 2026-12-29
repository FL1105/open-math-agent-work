#!/usr/bin/env python3
# Singer planar difference set -> Golomb ruler, for prime q.
# GF(q^3) = GF(q)[x]/(x^3+Ax+B), elements as (a0,a1,a2). D={i in Z_N : Tr(theta^i)=0},
# N=q^2+q+1, theta a primitive element. D is a perfect difference set (q+1 marks, lambda=1),
# i.e. a modular Golomb ruler; cut at the largest cyclic gap for the shortest linear ruler.
import sys, json, os

def build_field(q):
    # find irreducible monic cubic x^3 + A x + B (no root in GF(q) => irreducible for deg 3)
    def has_root(A,B):
        return any((pow(t,3,q)+A*t+B)%q==0 for t in range(q))
    for B in range(1,q):
        for A in range(0,q):
            if not has_root(A,B):
                return A,B
    raise RuntimeError("no irreducible cubic")

def make_ops(q,A,B):
    # x^3 = -A x - B
    def mul(u,v):
        a0,a1,a2=u; b0,b1,b2=v
        # product coefficients up to x^4
        c0=a0*b0
        c1=a0*b1+a1*b0
        c2=a0*b2+a1*b1+a2*b0
        c3=a1*b2+a2*b1
        c4=a2*b2
        # reduce x^3 = -A x - B ; x^4 = -A x^2 - B x
        # add c3*(x^3) and c4*(x^4)
        r0=c0 - c3*B
        r1=c1 - c3*A - c4*B
        r2=c2 - c4*A
        return (r0%q, r1%q, r2%q)
    def powe(u,n):
        r=(1,0,0)
        while n>0:
            if n&1: r=mul(r,u)
            n>>=1; u=mul(u,u)
        return r
    return mul,powe

def factor(n):
    f=set(); d=2
    while d*d<=n:
        while n%d==0: f.add(d); n//=d
        d+=1
    if n>1: f.add(n)
    return f

def is_primitive(theta, order, powe):
    for p in factor(order):
        if powe(theta, order//p)==(1,0,0): return False
    return True

def singer_difference_set(q):
    A,B=build_field(q)
    mul,powe=make_ops(q,A,B)
    order=q**3-1
    # find a primitive element
    theta=None
    cands=[(0,1,0),(1,1,0),(0,0,1),(1,0,1),(0,1,1),(1,1,1),(2,1,0),(1,2,0)]
    for c in cands:
        if c==(0,0,0) or c==(1,0,0): continue
        if is_primitive(c,order,powe): theta=c; break
    if theta is None:
        # brute search
        for a0 in range(q):
            for a1 in range(q):
                for a2 in range(q):
                    c=(a0,a1,a2)
                    if c in ((0,0,0),(1,0,0)): continue
                    if is_primitive(c,order,powe): theta=c; break
                if theta: break
            if theta: break
    N=q*q+q+1
    # Tr(y)=y+y^q+y^(q^2); y in GF(q) iff a1==a2==0; Tr value is its a0.
    D=[]
    cur=(1,0,0)  # theta^0
    for i in range(N):
        y=cur
        yq=powe(y,q); yq2=powe(y,q*q)
        tr=( (y[0]+yq[0]+yq2[0])%q, (y[1]+yq[1]+yq2[1])%q, (y[2]+yq[2]+yq2[2])%q )
        assert tr[1]==0 and tr[2]==0, f"Tr not in GF(q): {tr}"
        if tr[0]==0: D.append(i)
        cur=mul(cur,theta)
    return N,sorted(D)

from math import gcd
def _cut(N,m):
    k=len(m)
    gaps=[(m[(i+1)%k]-m[i])%N for i in range(k)]
    gi=max(range(k), key=lambda i:gaps[i])
    start=m[(gi+1)%k]
    return sorted((x-start)%N for x in m)

def best_linear_ruler(N,D):
    # minimize linear length over all multipliers c (c*D mod N is still a perfect difference set)
    best=None
    for c in range(1,N):
        if gcd(c,N)!=1: continue
        m=sorted((c*d)%N for d in D)
        marks=_cut(N,m)
        if best is None or marks[-1]<best[-1]:
            best=marks
    return best

def is_golomb(marks):
    diffs=[marks[j]-marks[i] for i in range(len(marks)) for j in range(i+1,len(marks))]
    return len(diffs)==len(set(diffs))

def best_drop1_ruler(N,D):
    # drop one point (over all multipliers) to get a (|D|-1)-mark ruler of minimal length
    best=None
    k=len(D)
    for c in range(1,N):
        if gcd(c,N)!=1: continue
        m=sorted((c*d)%N for d in D)
        for drop in range(k):
            sub=m[:drop]+m[drop+1:]
            marks=_cut(N,sub)
            if best is None or marks[-1]<best[-1]:
                best=marks
    return best

if __name__=="__main__":
    best_known={30:680,32:784,38:1146}       # q+1 marks (q=29,31,37)
    best_known_drop={29:623,31:747,37:1099}   # q marks (drop 1)
    out="/tmp/claude-0/s/996859327849/scratchpad/codes/golomb_subs"; os.makedirs(out,exist_ok=True)
    for q in (29,31,37):
        N,D=singer_difference_set(q)
        assert len(D)==q+1, f"q={q}: |D|={len(D)} != {q+1}"
        marks=best_linear_ruler(N,D); n=len(marks); L=marks[-1]; bk=best_known.get(n)
        print(f"q={q}: {n} marks length={L} golomb={is_golomb(marks)} best_known={bk}"
              + ("  == BEST-KNOWN" if bk==L else ""))
        if is_golomb(marks): json.dump({"marks":marks}, open(f"{out}/g{n}.json","w"))
        d1=best_drop1_ruler(N,D); n1=len(d1); L1=d1[-1]; bk1=best_known_drop.get(n1)
        print(f"q={q}: {n1} marks (drop1) length={L1} golomb={is_golomb(d1)} best_known={bk1}"
              + ("  == BEST-KNOWN" if bk1==L1 else (f"  (best-known {bk1})" if bk1 else "")))
        if is_golomb(d1) and bk1 and L1<=bk1: json.dump({"marks":d1}, open(f"{out}/g{n1}.json","w"))
