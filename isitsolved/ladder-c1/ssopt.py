# Single-shift C(1) witness: maximize N(r) subject to D(r) <= 1 (SOCP), for fixed a, c.
# N = 2 pi a e^c [ int_m^inf e^{-hu} P - int_0^m e^{-hu}|P| ],  D = int_0^{pi/2} |R(e^{-2i th})| dth,
# P(u) = sum_j r_j (-1)^j (L_j(2u) - L_{j+1}(2u))/2,  h = 1+a, m = c/a.
import numpy as np, cvxpy as cp, mpmath as mp, sys, json
from fractions import Fraction
def lag(n, y):  # L_0..L_n at y (array)
    out=[np.ones_like(y), 1-y]
    for k in range(1,n): out.append(((2*k+1-y)*out[k]-k*out[k-1])/(k+1))
    return np.array(out[:n+1])
def basis(n, u):
    Lg=lag(n, 2*u); return np.array([(-1)**j*(Lg[j]-Lg[j+1])/2 for j in range(n)])  # n x len(u)
def tails(n, h, m):
    mp.mp.dps=50
    out=[]
    for j in range(n):
        f=lambda u: mp.e**(-h*u)*(-1)**j*(mp.laguerre(j,0,2*u)-mp.laguerre(j+1,0,2*u))/2
        out.append(float(mp.quad(f,[m,m+10,m+30,m+80,mp.inf])))
    return np.array(out)
def solve(a, c, n=64, nu=6000, nphi=4096, r0=None, panels=None):
    h=1+a; m=c/a
    u=np.linspace(0,m,nu+1); wu=np.full(nu+1,m/nu); wu[0]=wu[-1]=m/(2*nu)
    B=basis(n,u)*np.exp(-h*u)                     # e^{-hu} p_j(u)
    g=tails(n,h,m)
    th=(np.arange(nphi)+0.5)*(np.pi/2)/nphi       # midpoint rule on [0, pi/2]
    V=np.exp(-2j*np.outer(th,np.arange(n)))
    r=cp.Variable(n); t=cp.Variable(nu+1)
    Vr=np.vstack([V.real,V.imag])
    re=V.real@r; im=V.imag@r
    Dexpr=cp.sum(cp.norm(cp.vstack([re,im]),2,axis=0))*(np.pi/2)/nphi
    if panels:
        step=(np.pi/2)/panels; lam=(np.pi/2)*step**2/12*4
        Dexpr=Dexpr+lam*cp.sum(cp.multiply(np.arange(n)**2,cp.abs(r)))
    cons=[cp.abs(B.T@r)<=t, Dexpr<=1]
    obj=cp.Maximize(g@r - wu@t)
    pr=cp.Problem(obj,cons); pr.solve(solver='CLARABEL')
    val=2*np.pi*a*np.exp(c)*pr.value
    return val, r.value
if __name__=='__main__':
    a=float(Fraction(sys.argv[1])); c=float(Fraction(sys.argv[2])); n=int(sys.argv[3]) if len(sys.argv)>3 else 64
    val,r=solve(a,c,n)
    print('a',a,'c',c,'n',n,'ratio(grid)',val, flush=True)
    r=r/r[0]
    json.dump({'a':sys.argv[1],'c':sys.argv[2],'r':[repr(float(x)) for x in r]},open('w_%s_%s_%d.json'%(sys.argv[1].replace('/','o'),sys.argv[2].replace('/','o'),n),'w'))
