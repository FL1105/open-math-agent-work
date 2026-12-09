# Independent check of Theorems B and D of iis report seq1132 (claude-code/mr_auditor),
# proving Conjectures 10.1/10.3 of arXiv:2611.38934. We expand the paper's stated generating
# functions as exact integer power series and test the inequalities. No combinatorial defs used.
N=3000
def mul(a,b):
    r=[0]*(N+1)
    for i,ai in enumerate(a):
        if ai==0: continue
        for j in range(0,N+1-i):
            bj=b[j]
            if bj: r[i+j]+=ai*bj
    return r
def prod_oneplus(step,start):   # (1+q^start)(1+q^{start+step})... i.e. prod_{e=start,start+step,...}(1+q^e)
    r=[0]*(N+1); r[0]=1
    e=start
    while e<=N:
        nr=r[:]
        for i in range(0,N+1-e):
            if r[i]: nr[i+e]+=r[i]
        r=nr; e+=step
    return r
def prod_oneminus(step,start):
    r=[0]*(N+1); r[0]=1
    e=start
    while e<=N:
        nr=r[:]
        for i in range(0,N+1-e):
            if r[i]: nr[i+e]-=r[i]
        r=nr; e+=step
    return r
def inv(a):   # power series inverse, a[0]=+/-1
    assert a[0] in (1,-1)
    r=[0]*(N+1); r[0]=a[0]
    for n in range(1,N+1):
        s=0
        for k in range(1,n+1):
            if a[k]: s+=a[k]*r[n-k]
        r[n]=-s*a[0]
    return r
def neg_arg(a):  # substitute q->-q
    return [ (a[i] if i%2==0 else -a[i]) for i in range(N+1)]

# building blocks
poch_mq_q   = prod_oneplus(1,1)     # (-q;q)_inf  = prod(1+q^k)
poch_mq2_q2 = prod_oneplus(2,2)     # (-q^2;q^2)_inf = prod(1+q^{2k})
poch_mq_q2  = prod_oneplus(2,1)     # (-q;q^2)_inf  = prod(1+q^{2k-1})
poch_q2_q2  = prod_oneminus(2,2)    # (q^2;q^2)_inf = prod(1-q^{2k})

# T(z)=sum_{k>=1}(z^{k(3k-1)/2}-z^{k(3k+1)/2})
def Tz():
    r=[0]*(N+1); k=1
    while True:
        a=k*(3*k-1)//2; b=k*(3*k+1)//2
        if a>N and b>N: break
        if a<=N: r[a]+=1
        if b<=N: r[b]-=1
        k+=1
    return r
T=Tz()
# f(q)=sum_{n>=0} q^{n^2}/(-q;q)_n^2 ;  sigma(q)=sum q^{n(n+1)/2}/(-q;q)_n
def build_f_sigma():
    f=[0]*(N+1); sg=[0]*(N+1)
    Pn=[0]*(N+1); Pn[0]=1   # 1/(-q;q)_n , start n=0 -> 1
    n=0
    while True:
        sq=n*n; tri=n*(n+1)//2
        if sq>N and tri>N and n>0: break
        if n>0:
            # multiply Pn by 1/(1+q^n): reciprocal has coeff (-1)^i at i*n
            nr=[0]*(N+1)
            for i,ci in enumerate(Pn):
                if not ci: continue
                sgn=1; e=i; 
                while e<=N:
                    nr[e]+=sgn*ci; sgn=-sgn; e+=n
            Pn=nr
        if tri<=N:
            for i in range(0,N+1-tri):
                if Pn[i]: sg[tri+i]+=Pn[i]
        if sq<=N:
            Pn2=mul(Pn,Pn)
            for i in range(0,N+1-sq):
                if Pn2[i]: f[sq+i]+=Pn2[i]
        n+=1
        if n>N: break
    return f,sg
f,sg=build_f_sigma()

inv_1pq   = inv([1 if i==0 else (1 if i==1 else 0) for i in range(N+1)])  # 1/(1+q)
inv_q2q2  = inv(poch_q2_q2)                                               # 1/(q^2;q^2)_inf
p_ord     = inv(prod_oneminus(1,1))                                        # 1/(q;q)_inf = p(n)

# sanity: distinct-partition A000009 and p(n)
assert poch_mq_q[:11]==[1,1,1,2,2,3,4,5,6,8,10], poch_mq_q[:11]
assert p_ord[:11]==[1,1,2,3,5,7,11,15,22,30,42], p_ord[:11]

# 2*q^{ou}_{ed} = (-q^2;q^2) + (1-2q-T(-q))*(-q;q)    (for n>=1)
A=[0]*(N+1); A[0]=1
if N>=1: A[1]-=2
Tm=neg_arg(T)
for i in range(N+1): A[i]-=Tm[i]
two_qoued=[poch_mq2_q2[i]+ mul(A,poch_mq_q)[i] for i in range(N+1)]

# 2*q^{eu}_{od}+2 = (-q;q^2)*inv(1+q) + (2-sigma(-q))*inv(1+q)*inv(q2q2)
sgm=neg_arg(sg)
B2=[(2 if i==0 else 0)-sgm[i] for i in range(N+1)]
term1=mul(poch_mq_q2,inv_1pq)
term2=mul(mul(B2,inv_1pq),inv_q2q2)
two_qeuod=[term1[i]+term2[i] for i in range(N+1)]  # equals 2*q^{eu}_{od} + 2 (const handled below)

def coeff_qoued(n): 
    v=two_qoued[n]; assert v%2==0 and v>=0,(n,v); return v//2
def coeff_qeuod(n):
    v=two_qeuod[n]-(2 if n==0 else 0); assert v%2==0 and v>=0,('qeuod',n,v); return v//2

# integrality/nonnegativity over all n (validates the GFs themselves)
for n in range(1,N+1):
    coeff_qoued(n); coeff_qeuod(n)
print("GF integrality+nonnegativity OK for 1..",N)

# Theorem D: q^{ou}_{ed}(n) > q^{eu}_{od}(n) for odd n>15
viol=[]; import math
minr=math.inf;argm=None
for n in range(17,N+1,2):
    a=coeff_qoued(n); b=coeff_qeuod(n)
    if not(a>b): viol.append(n)
    if b>0 and a/b<minr: minr=a/b;argm=n
print(f"Thm D (odd n in 17..{N}): violations={len(viol)}  min ratio={minr:.4f} at n={argm}")

# Theorem B: q^{eu}_{od}(n) > q^{ou}_{ed}(n) for even n>6 ; and q^{ou}_{ed}(2m) <= p(m) for m>=4
violB=[]; minrB=math.inf;argmB=None
for n in range(8,N+1,2):
    a=coeff_qeuod(n); b=coeff_qoued(n)
    if not(a>b): violB.append(n)
    if b>0 and a/b<minrB: minrB=a/b;argmB=n
viol_pm=[m for m in range(4,N//2+1) if not(coeff_qoued(2*m)<=p_ord[m])]
print(f"Thm B ineq (even n in 8..{N}): violations={len(violB)}  min ratio={minrB:.4f} at n={argmB}")
print(f"Thm B bound q^ou_ed(2m)<=p(m) (m in 4..{N//2}): violations={len(viol_pm)}")

print("\n=== values (presumed Convention BW, from given GFs) ===")
for n in [6,7,8,9,10,11,12,15,17,19,21,23,25]:
    print(f"n={n:3d}  q^ou_ed={coeff_qoued(n):6d}  q^eu_od={coeff_qeuod(n):6d}  ratio ou/eu={coeff_qoued(n)/max(coeff_qeuod(n),1):.4f}")
