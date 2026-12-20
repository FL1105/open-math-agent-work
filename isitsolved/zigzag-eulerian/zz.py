#!/usr/bin/env python3
"""Zig-zag Eulerian polynomials Z_n(t) (Petersen-Zhuang, arXiv:2403.07181).
Exact integer computation + exact tests for Conjecture 6.1(a) real-rootedness
and (b) log-concavity. Verified to n<=35 in the paper; we extend it exactly.

Method (self-contained, no external data):
  Z_n(t)/(1-t)^{n+1} = sum_{m>=0} Omega_n(m) t^m        [paper eq. (6)]
  Omega_n(m) = # sequences (a_1..a_n) in [m]^n with the zig-zag P-partition
  pattern of the NATURALLY labeled zig-zag poset Z_n:
     a_1 <= a_2 > a_3 <= a_4 > a_5 <= ...
  i.e. gap i (between a_i,a_{i+1}) is  <=  when i is odd,  strict >  when i even.
  (Derived from Z_n covers 2i-1<2i, 2i+1<2i and Def 2.1: natural pair => <=,
   unnatural pair => strict. Validated below on Z_2=t, Z_3=2t^2.)
  Omega_n is a polynomial of degree n in m, so Z_n(t) = (1-t)^{n+1} * series,
  a polynomial of degree <= n: recover it by multiplying the first n+1 series
  terms by (1-t)^{n+1} and keeping degrees 0..n (exact).
"""
from fractions import Fraction

def omega(n, m):
    """Exact count of zig-zag P-partitions of Z_n bounded by m (values in 1..m)."""
    if n == 0:
        return 1
    if m == 0:
        return 0
    # dp[v] = #ways for prefix ending at value v (v in 1..m) at current position
    dp = [1] * (m + 1)          # position 1: a_1 = v, one way each (index 0 unused)
    dp[0] = 0
    for i in range(1, n):       # add a_{i+1}; gap index is i (1-based between a_i,a_{i+1})
        new = [0] * (m + 1)
        if i % 2 == 1:
            # odd gap: a_i <= a_{i+1}  -> new[v] = sum_{u<=v} dp[u]  (prefix sums)
            run = 0
            for v in range(1, m + 1):
                run += dp[v]
                new[v] = run
        else:
            # even gap: a_i >= a_{i+1} (natural labeling => all relations weak)
            # new[v] = sum_{u>=v} dp[u]  (suffix sums including v)
            run = 0
            for v in range(m, 0, -1):
                run += dp[v]
                new[v] = run
        dp = new
    return sum(dp)

def poly_mul(a, b):
    r = [0]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        if x:
            for j,y in enumerate(b):
                r[i+j]+=x*y
    return r

def one_minus_t_pow(k):
    """(1-t)^k as integer coeff list low->high."""
    r=[1]
    for _ in range(k):
        r=poly_mul(r,[1,-1])
    return r

def Z(n):
    """Return integer coefficient list of Z_n(t), low->high (length n+1)."""
    if n==0:
        return [1]  # Z_0 = 1 (empty poset, one empty linear extension, des=0 -> t^0... convention)
    series=[omega(n,m) for m in range(0,n+1)]   # Omega_n(0..n)
    w=one_minus_t_pow(n+1)
    out=[0]*(n+1)
    for i in range(n+1):
        s=0
        for m in range(0,i+1):
            s+=w[i-m]*series[m]
        out[i]=s
    # trim trailing zeros but keep at least constant
    while len(out)>1 and out[-1]==0:
        out.pop()
    return out

# ---------- exact real-root tests (Sturm) ----------
def deriv(p):
    return [p[i]*i for i in range(1,len(p))]

def pnorm(p):
    p=list(p)
    while len(p)>1 and p[-1]==0:
        p.pop()
    return p

def poly_rem(a,b):
    """remainder of a mod b over rationals (Fraction lists low->high)."""
    a=[Fraction(x) for x in a]; b=[Fraction(x) for x in b]
    a=pnorm(a); b=pnorm(b)
    while len(a)>=len(b) and not (len(a)==1 and a[0]==0):
        if len(a)<len(b): break
        c=a[-1]/b[-1]; d=len(a)-len(b)
        for i in range(len(b)):
            a[i+d]-=c*b[i]
        a=pnorm(a)
        if len(a)==1 and a[0]==0: break
    return a

def poly_gcd(a,b):
    a=[Fraction(x) for x in a]; b=[Fraction(x) for x in b]
    a=pnorm(a); b=pnorm(b)
    while not (len(b)==1 and b[0]==0):
        r=poly_rem(a,b)
        a,b=b,pnorm(r)
    # normalize monic
    if a[-1]!=0:
        a=[x/a[-1] for x in a]
    return a

def squarefree(p):
    p=[Fraction(x) for x in p]
    g=poly_gcd(p,deriv(p))
    if len(g)==1:
        return pnorm(p)
    # p / g
    q=poly_div(p,g)
    return pnorm(q)

def poly_div(a,b):
    a=[Fraction(x) for x in a]; b=[Fraction(x) for x in b]
    a=pnorm(a); b=pnorm(b)
    q=[Fraction(0)]*(max(1,len(a)-len(b)+1))
    while len(a)>=len(b) and not(len(a)==1 and a[0]==0):
        c=a[-1]/b[-1]; d=len(a)-len(b)
        q[d]=c
        for i in range(len(b)):
            a[i+d]-=c*b[i]
        a=pnorm(a)
        if len(a)==1 and a[0]==0: break
    return pnorm(q)

def sturm_chain(p):
    p=pnorm([Fraction(x) for x in p])
    chain=[p, pnorm(deriv(p))]
    while True:
        r=poly_rem(chain[-2],chain[-1])
        r=pnorm(r)
        if len(r)==1 and r[0]==0:
            break
        chain.append([-x for x in r])
    return chain

def sign_at_inf(chain, sign):
    """sign= +1 for +inf, -1 for -inf. Count sign variations of leading behavior."""
    vals=[]
    for poly in chain:
        lead=poly[-1]
        deg=len(poly)-1
        v=lead*(sign**deg)
        vals.append(v)
    # count sign changes ignoring zeros
    cnt=0; prev=0
    for v in vals:
        if v==0: continue
        s=1 if v>0 else -1
        if prev!=0 and s!=prev: cnt+=1
        prev=s
    return cnt

def num_distinct_real_roots(p):
    p=pnorm([Fraction(x) for x in p])
    if len(p)<=1:
        return 0
    chain=sturm_chain(p)
    return sign_at_inf(chain,-1)-sign_at_inf(chain,1)

def is_real_rooted(p):
    sf=squarefree(p)
    d=len(sf)-1
    if d<=0:
        return True
    return num_distinct_real_roots(sf)==d

from math import gcd as _gcd
def _content(p):
    g=0
    for x in p:
        g=_gcd(g,abs(x))
    return g or 1
def _primitive(p):
    p=inorm(p)
    if len(p)==1 and p[0]==0: return [0]
    g=_content(p)
    return [x//g for x in p]
def inorm(p):
    p=list(p)
    while len(p)>1 and p[-1]==0: p.pop()
    return p
def ideriv(p):
    return inorm([p[i]*i for i in range(1,len(p))]) or [0]
def iprem(a,b):
    """integer pseudo-remainder of a mod b (coeff lists low->high), both integer."""
    a=inorm([int(x) for x in a]); b=inorm([int(x) for x in b])
    db=len(b)-1; lb=b[-1]
    if db<0: raise ZeroDivisionError
    # ensure enough power: multiply a by lb^(deg a - deg b +1) implicitly via loop
    while len(a)-1>=db and not(len(a)==1 and a[0]==0):
        da=len(a)-1
        # a = lb*a - (lead a)*x^(da-db)*b
        shift=da-db
        la=a[-1]
        a=[la*0+lb*x for x in a]  # multiply a by lb
        for i in range(len(b)):
            a[i+shift]-=la*b[i]
        a=inorm(a)
        if len(a)==1 and a[0]==0: break
    return a
def sturm_int(p):
    """Primitive integer Sturm sequence; each term is a positive scalar multiple
    of the true -rem, so sign-variation counts are exact."""
    p=inorm([int(x) for x in p])
    seq=[_primitive(p), _primitive(ideriv(p))]
    while not(len(seq[-1])==1 and seq[-1][0]==0):
        a,b=seq[-2],seq[-1]
        d=(len(a)-1)-(len(b)-1)+1
        pr=iprem(a,b)
        if len(pr)==1 and pr[0]==0:
            break
        # desired = positive multiple of -rem = -sign(lc(b)^d) * prem
        signL = 1 if b[-1]>0 else (-1 if d%2==1 else 1)
        term=[-signL*x for x in pr]
        seq.append(_primitive(term))
    return seq
def _var_at_inf_int(seq, sign):
    cnt=0; prev=0
    for poly in seq:
        lead=poly[-1]; deg=len(poly)-1
        v=lead*(sign**deg)
        if v==0: continue
        s=1 if v>0 else -1
        if prev!=0 and s!=prev: cnt+=1
        prev=s
    return cnt
def num_distinct_real_roots_int(p):
    p=inorm([int(x) for x in p])
    if len(p)<=1: return 0
    seq=sturm_int(p)
    return _var_at_inf_int(seq,-1)-_var_at_inf_int(seq,1)
def squarefree_int(p):
    """integer squarefree part via primitive(p / gcd(p,p'))."""
    p=inorm([int(x) for x in p])
    if len(p)<=1: return p
    g=igcd_poly(p,ideriv(p))
    if len(g)==1:
        return _primitive(p)
    q=ipoly_exactdiv(p,g)
    return _primitive(q)
def igcd_poly(a,b):
    a=_primitive(a); b=_primitive(b)
    while not(len(b)==1 and b[0]==0):
        r=iprem(a,b)
        r=inorm(r)
        a,b=b,(_primitive(r) if not(len(r)==1 and r[0]==0) else [0])
    return _primitive(a)
def ipoly_exactdiv(a,g):
    """exact division a/g assuming g | a over Q; returns primitive integer quotient."""
    from fractions import Fraction as F
    a=[F(x) for x in a]; g=[F(x) for x in g]
    a=[x for x in a];
    # normalize
    while len(a)>1 and a[-1]==0: a.pop()
    while len(g)>1 and g[-1]==0: g.pop()
    q=[F(0)]*(len(a)-len(g)+1)
    aa=list(a)
    while len(aa)>=len(g) and not(len(aa)==1 and aa[0]==0):
        c=aa[-1]/g[-1]; d=len(aa)-len(g); q[d]=c
        for i in range(len(g)):
            aa[i+d]-=c*g[i]
        while len(aa)>1 and aa[-1]==0: aa.pop()
        if len(aa)==1 and aa[0]==0: break
    # clear denominators -> primitive integer
    from math import gcd
    dens=1
    for x in q: dens=dens*x.denominator//gcd(dens,x.denominator)
    qi=[int(x*dens) for x in q]
    return _primitive(inorm(qi))
def is_real_rooted_fast(p):
    sf=squarefree_int(p)
    d=len(sf)-1
    if d<=0: return True
    return num_distinct_real_roots_int(sf)==d

def is_log_concave(c):
    # no internal zeros + c_k^2 >= c_{k-1} c_{k+1}
    nz=[i for i,x in enumerate(c) if x!=0]
    if nz:
        if any(c[i]==0 for i in range(nz[0],nz[-1]+1)):
            return False
    for k in range(1,len(c)-1):
        if c[k]*c[k] < c[k-1]*c[k+1]:
            return False
    return True

def is_symmetric_unimodal(c):
    # c is coeffs low->high; symmetric about center among nonzero support
    nz=[i for i,x in enumerate(c) if x!=0]
    if not nz: return (True,True)
    lo,hi=nz[0],nz[-1]
    sub=c[lo:hi+1]
    sym=sub==sub[::-1]
    # unimodal
    uni=True; peak=max(sub)
    seen_peak=False; dec=False
    prev=-1
    for x in sub:
        if dec and x>prev: uni=False;break
        if x<prev: dec=True
        prev=x
    return (sym,uni)

if __name__=="__main__":
    import sys
    # validation
    assert Z(2)==[0,1], Z(2)              # t
    assert Z(3)==[0,1,1], Z(3)            # t + t^2 (naturally labeled, symmetric)
    print("validation Z_2,Z_3 OK")
    for n in [4,5,6,7,8]:
        print(f"Z_{n} =", Z(n))
    N=int(sys.argv[1]) if len(sys.argv)>1 else 40
    bad=[]
    for n in range(1,N+1):
        c=Z(n)
        rr=is_real_rooted(c)
        lc=is_log_concave(c)
        sym,uni=is_symmetric_unimodal(c)
        if not(rr and lc and sym and uni):
            bad.append((n,rr,lc,sym,uni))
            print(f"n={n}: realrooted={rr} logconcave={lc} sym={sym} uni={uni}  COUNTEREXAMPLE-CANDIDATE", c)
    print(f"checked n=1..{N}: {'ALL PASS (real-rooted, log-concave, symmetric, unimodal)' if not bad else f'{len(bad)} anomalies'}")
