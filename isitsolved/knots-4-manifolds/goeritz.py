"""Goeritz matrix and linking form of the double branched cover; test whether lambda_K = <+-1/D> (cyclic),
the necessary condition (Montesinos trick) for a band move from K to a knot J with det J = 1."""
import warnings;warnings.filterwarnings('ignore')
import snappy, sympy as sp
from fractions import Fraction
from math import gcd
def goeritz(L):
    F=L.faces(); corner={}   # (crossing label, i) -> face index
    for fi,f in enumerate(F):
        for cs in f: corner[(cs[0].label,cs[1])]=fi
    # 2-colour faces: corners i, i+1 at a crossing have different colours
    adj={i:set() for i in range(len(F))}
    for c in L.crossings:
        for i in range(4):
            a,b=corner[(c.label,i)],corner[(c.label,(i+1)%4)]; adj[a].add(b); adj[b].add(a)
    col={0:0}; st=[0]
    while st:
        u=st.pop()
        for v in adj[u]:
            if v not in col: col[v]=1-col[u]; st.append(v)
            else: assert col[v]!=col[u]
    W=[i for i in range(len(F)) if col[i]==0]; wi={f:k for k,f in enumerate(W)}
    n=len(W); G=[[0]*n for _ in range(n)]
    for c in L.crossings:
        whites=[i for i in range(4) if col[corner[(c.label,i)]]==0]
        eta=1 if whites[0]%2==0 else -1
        a,b=wi[corner[(c.label,whites[0])]],wi[corner[(c.label,whites[1])]]
        if a!=b: G[a][b]-=eta; G[b][a]-=eta
    for i in range(n): G[i][i]=-sum(G[i][j] for j in range(n) if j!=i)
    return sp.Matrix(G)[1:,1:]
def linking_test(L):
    """returns (D, q, ok) where lambda(g,g)=q/D for a generator g of cyclic H1, ok = q or -q is a unit square mod D;
       returns (None,None,False) if H1 is not cyclic"""
    G=goeritz(L); D=int(abs(G.det()))
    if D==1: return 1,0,True
    Gi=G.inv(); m=G.shape[0]
    def order(v):
        w=Gi*v; o=1
        for x in w: o=o*sp.fraction(sp.nsimplify(x))[1]//gcd(o,sp.fraction(sp.nsimplify(x))[1])
        return int(o)
    cands=[sp.Matrix([1 if k==i else 0 for k in range(m)]) for i in range(m)]
    cands+= [cands[i]+cands[j] for i in range(m) for j in range(i+1,m)]
    g=next((v for v in cands if order(v)==D),None)
    if g is None: return D,None,False   # (probably) non-cyclic
    val=(g.T*Gi*g)[0]; num,den=sp.fraction(sp.nsimplify(val)); q=int(num*(D//int(den)))%D
    sq={(u*u)%D for u in range(1,D) if gcd(u,D)==1}
    return D,q,(q in sq) or ((-q)%D in sq)
if __name__=='__main__':
    for nm in ['K3a1','K4a1','K5a1','K5a2','K6a3','K7a7','K11n34']:
        L=snappy.Link(nm); print(nm,linking_test(L))
