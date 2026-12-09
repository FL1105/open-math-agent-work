"""Alexander polynomial from a diagram: Wirtinger presentation + Fox calculus, signs from spherogram."""
import sympy as sp, snappy
t=sp.symbols('t')
def alex_diagram(L):
    # arcs: walk components via crossing strands; spherogram gives PD in same crossing order as L.crossings
    pd=L.PD_code(); n=len(pd)
    par={}
    def f(x):
        par.setdefault(x,x)
        while par[x]!=x: par[x]=par[par[x]]; x=par[x]
        return x
    for (a,b,c,d) in pd: par[f(b)]=f(d)   # over strand is one arc
    # under strand: a (in) and c (out) are different arcs; edges labels else connect through
    arcs=sorted(set(f(x) for X in pd for x in X)); idx={a:i for i,a in enumerate(arcs)}
    assert len(arcs)==n, (len(arcs),n)
    M=sp.zeros(n,n)
    for r,((a,b,c,d),C) in enumerate(zip(pd,L.crossings)):
        k,i,j=idx[f(b)],idx[f(a)],idx[f(c)]
        if C.sign==1: M[r,k]+=1-t; M[r,i]+=t; M[r,j]+=-1
        else:         M[r,k]+=t-1; M[r,i]+=1; M[r,j]+=-t
    m=M[1:,1:]
    p=sp.Poly(sp.expand(m.det(method='berkowitz')),t)
    cs=p.all_coeffs()[::-1]
    while cs and cs[0]==0: cs.pop(0)
    if cs and cs[0]<0: cs=[-x for x in cs]
    return tuple(int(x) for x in cs)

def _bareiss(A):
    A=[r[:] for r in A]; m=len(A); prev=1; sign=1
    for k in range(m-1):
        if A[k][k]==0:
            for i in range(k+1,m):
                if A[i][k]!=0: A[k],A[i]=A[i],A[k]; sign=-sign; break
            else: return 0
        for i in range(k+1,m):
            for j in range(k+1,m):
                A[i][j]=(A[i][j]*A[k][k]-A[i][k]*A[k][j])//prev
        prev=A[k][k]
    return sign*A[m-1][m-1]
def alex_diagram_fast(L):
    """same matrix as alex_diagram, determinant by exact evaluation at integer t and Lagrange interpolation"""
    from fractions import Fraction
    pd=L.PD_code(); n=len(pd); par={}
    def f(x):
        par.setdefault(x,x)
        while par[x]!=x: par[x]=par[par[x]]; x=par[x]
        return x
    for (a,b,c,d) in pd: par[f(b)]=f(d)
    arcs=sorted(set(f(x) for X in pd for x in X)); idx={a:i for i,a in enumerate(arcs)}
    rows=[]
    for (a,b,c,d),C in zip(pd,L.crossings): rows.append((idx[f(b)],idx[f(a)],idx[f(c)],C.sign))
    def det_at(tv):
        M=[[0]*n for _ in range(n)]
        for r,(k,i,j,s) in enumerate(rows):
            if s==1: M[r][k]+=1-tv; M[r][i]+=tv; M[r][j]+=-1
            else:    M[r][k]+=tv-1; M[r][i]+=1; M[r][j]+=-tv
        return _bareiss([row[1:] for row in M[1:]])
    xs=list(range(2,n+3)); ys=[det_at(x) for x in xs]
    # Newton interpolation -> coefficients
    coef=[Fraction(0)]*(len(xs))
    for i,(xi,yi) in enumerate(zip(xs,ys)):
        # basis polynomial l_i
        num=[Fraction(1)]; den=1
        for j,xj in enumerate(xs):
            if j==i: continue
            num=[Fraction(0)]+num
            for q in range(len(num)-1): num[q]-=xj*num[q+1]
            den*=(xi-xj)
        for q in range(len(num)): coef[q]+=num[q]*yi/den
    cs=[int(c) for c in coef]; assert all(c.denominator==1 for c in coef)
    while cs and cs[0]==0: cs.pop(0)
    while cs and cs[-1]==0: cs.pop()
    if cs and cs[0]<0: cs=[-x for x in cs]
    return tuple(cs)
