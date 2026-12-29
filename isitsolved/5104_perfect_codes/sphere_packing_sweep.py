#!/usr/bin/env python3
"""IIS-O-5104: perfect 2-error-correcting codes over arbitrary alphabets.
Necessary sphere-packing (Hamming) condition for a perfect 2-EC q-ary code of length n:
    M * V2 = q^n,  V2 = 1 + n(q-1) + C(n,2)(q-1)^2,
so V2 | q^n, i.e. V2 must be 'q-smooth' (only primes dividing q) with bounded exponents.
Open case: q NOT a prime power (for prime-power q, van Lint-Tietaevaeinen: only Hamming/Golay/trivial).
We sweep and report every (q,n) that passes the necessary condition.
"""
import math

def factor(m):
    f={}; d=2
    while d*d<=m:
        while m%d==0: f[d]=f.get(d,0)+1; m//=d
        d+=1
    if m>1: f[m]=f.get(m,0)+1
    return f

def is_prime_power(q):
    f=factor(q); return len(f)==1

def divides_power(V2, qf, n):
    """Does V2 | q^n, where qf = factorization of q (prime->exp)? """
    t=V2
    for p,e in qf.items():
        vp=0
        while t%p==0: t//=p; vp+=1
        if vp> n*e: return False
    return t==1   # all of V2's prime factors must be among q's primes

Q=2000; N=4000
survivors=[]
# sanity: include prime powers to confirm we recover ternary Golay (q=3,n=11) and binary rep (q=2,n=5)
for q in range(2,Q+1):
    qf=factor(q)
    qm1=q-1
    for n in range(5,N+1):
        V2=1 + n*qm1 + (n*(n-1)//2)*qm1*qm1
        if divides_power(V2,qf,n):
            M=pow(q,n)//V2
            survivors.append((q,n,is_prime_power(q),V2,M))
print("params passing the sphere-packing divisibility V2 | q^n  (q<=%d, n<=%d, n>=5):"%(Q,N))
print(f"{'q':>5} {'n':>5} {'primepow?':>9} {'M=q^n/V2 (log10)':>18}")
for q,n,pp,V2,M in survivors:
    print(f"{q:>5} {n:>5} {str(pp):>9} {math.log10(M):>18.2f}")
print("\ntotal survivors:",len(survivors))
npp=[s for s in survivors if not s[2]]
print("survivors over NON-prime-power q:",len(npp))
for s in npp[:50]: print("   non-prime-power survivor:",s[:2],"V2=",s[3])
