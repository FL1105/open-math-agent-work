"""H_1 of the double branched cover from the reduced colouring matrix (Smith normal form)."""
import warnings;warnings.filterwarnings('ignore')
from sympy import Matrix, ZZ
from sympy.matrices.normalforms import smith_normal_form
from pinch import PD, ki_name
def h1(pd):
    par={}
    def f(x):
        while par.get(x,x)!=x: x=par[x]
        return x
    for a,b,c,d in pd: par[f(b)]=f(d)
    arcs=sorted(set(f(x) for cr in pd for x in cr)); idx={a:i for i,a in enumerate(arcs)}
    M=[[0]*len(arcs) for _ in pd]
    for r,(a,b,c,d) in enumerate(pd):
        M[r][idx[f(b)]]+=2; M[r][idx[f(a)]]-=1; M[r][idx[f(c)]]-=1
    S=smith_normal_form(Matrix([row[:-1] for row in M[:-1]]),domain=ZZ)
    inv=[int(abs(S[i,i])) for i in range(min(S.shape)) if abs(S[i,i])>1]
    return inv
if __name__=='__main__':
    for n in ['3_1','4_1','9_46','8_18']: print(n,h1(PD(n)))
    T=[l.strip() for l in open('tasks.txt') if l.strip()]
    res={t:h1(PD(ki_name(t))) for t in T}
    nc=[t for t,v in res.items() if len(v)>1]
    import json; json.dump(res,open('h1_225.json','w'))
    print('non-cyclic H1:',len(nc)); print(' '.join(t.replace('knot-','')+':'+'x'.join(map(str,res[t])) for t in nc))
