# The claimant's Proposition 2 triple: a = cyclic shift, b = transposition (0 1) on A and B;
# on C, b sends 1 to 0 and fixes the rest. Start 0, final = {last}. Letters 0=a, 1=b.
import sys
def cyc(q): return [(i+1)%q for i in range(q)]
def transp(q): return [1,0]+list(range(2,q))
def cmap(q): return [0,0]+list(range(2,q))
def sc(m,n,p):
    A=[cyc(m),transp(m)]; B=[cyc(n),transp(n)]; C=[cyc(p),cmap(p)]
    FA,FB,FC={m-1},{n-1},{p-1}
    def acc(a,b): return a in FA and b in FB
    s0=(0,0,frozenset([0]) if acc(0,0) else frozenset())
    seen={s0:0}; order=[s0]; tr=[]
    for st in order:
        a,b,S=st; row=[]
        for l in range(2):
            a2,b2=A[l][a],B[l][b]; S2={C[l][x] for x in S}
            if acc(a2,b2): S2.add(0)
            t=(a2,b2,frozenset(S2))
            if t not in seen: seen[t]=len(order); order.append(t)
            row.append(seen[t])
        tr.append(row)
    cls=[1 if (st[2]&FC) else 0 for st in order]
    while True:
        keys=[(cls[h],)+tuple(cls[t] for t in tr[h]) for h in range(len(order))]
        m_={k:i for i,k in enumerate(sorted(set(keys)))}; new=[m_[k] for k in keys]
        if len(set(new))==len(set(cls)): break
        cls=new
    return len(set(new))
for (m,n,p) in [(3,4,3),(3,3,3),(4,4,3),(3,5,3),(4,6,3)]:
    from math import gcd
    U=(m*n-1)*2**p+2**(p-1)
    print((m,n,p),"gcd",gcd(m,n),"sc",sc(m,n,p),"U",U)
