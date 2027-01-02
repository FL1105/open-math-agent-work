# Fast float model of the c1_check.py two-shift objective: C(1) >= N/D.
# F^(t) = base(t) + sum d exp(i f t - t^2/(2 v^2));  D = int_R |F^(t)| dt
# N = base_n + sum 2 pi d e^{f/2+1/(8v^2)} - int_0^inf e^{s/2}(add + |w+add| - |w|) ds
import json, numpy as np, mpmath as mp
from math import factorial
mp.mp.dps=40
W=json.load(open('../dl/entry_ours.json')); W=W.get('data',W)['payload']
scale=float(W['scale']); c=float(W['shifts'][0])
L=[mp.mpf(x) for x in W['coefficients'][0]]; R=[mp.mpf(x) for x in W['coefficients'][1]]
Lf=np.array([float(x) for x in L]); Rf=np.array([float(x) for x in R])
pos=[b/mp.factorial(2*k-1) for k,b in enumerate(L,1)]
def wfun(s):   # base inverse-transform piece on s in [0,2c]
    s=mp.mpf(s)
    if s>=2*c: return mp.mpf(0)
    u=(2*c-s)/(2*scale); return u*mp.e**(-u)*mp.polyval(pos[::-1],u*u)
# grids for s in [0,8]
NS=16001; S=np.linspace(0,8,NS); hs=S[1]-S[0]
Wg=np.array([float(wfun(s)) for s in S])
ES=np.exp(S/2)
def base_t(t):
    v=(1+2j*scale*t)**-2
    pl=np.polyval(Lf[::-1],v); pr=np.polyval(Rf[::-1],v)
    return scale/np.pi*v*(np.exp(2j*c*t)*pl+pr)
T=np.linspace(-45,45,180001); ht=T[1]-T[0]; Bt=base_t(T); aBt=np.abs(Bt)
def trap(y,h): return h*(y.sum()-(y[0]+y[-1])/2)
def deltas(g):
    g=np.asarray(g).reshape(-1,3); dN=0.0; G=np.zeros_like(Bt); add=np.zeros_like(S)
    for d,f,v in g:
        dN+=2*np.pi*d*np.exp(f/2+1/(8*v*v))
        G=G+d*np.exp(1j*f*T-T*T/(2*v*v))
        add=add+d*v*np.sqrt(2*np.pi)*np.exp(-(v*(S-f))**2/2)
    dN-=trap(ES*(add+np.abs(Wg+add)-np.abs(Wg)),hs)
    from scipy.special import erfc
    for d,f,v in g:
        mass=2*np.pi*np.exp(f/2+1/(8*v*v)); dN-=abs(d)*mass*erfc((8-f-1/(2*v*v))*v/np.sqrt(2))
    dD=trap(np.abs(Bt+G)-aBt,ht)
    return dN,dD
def base_nd():
    full=sum(2*scale*mp.e**sh*sum(b/(1+scale)**(2*n) for n,b in enumerate(row,1)) for sh,row in ((c,L),(0,R)))
    y=lambda u: u*mp.polyval(pos[::-1],u*u)
    corr=lambda u: mp.e**(-(1+scale)*u)*(y(u)+abs(y(u)))
    pts=list(mp.linspace(0,c/scale,200))
    I=mp.quad(corr,pts)
    N0=full-2*scale*mp.e**c*I
    H=lambda z: (lambda w: w*w*(mp.polyval(L[::-1],w*w)+mp.e**(-1j*c*z/scale)*mp.polyval(R[::-1],w*w)))(1/(1+1j*z))
    return N0,None
if __name__=='__main__':
    N0,_=base_nd(); print('N0',N0)
    Z=np.linspace(0,400,800001); w=1/(1+1j*Z)
    Hz=w*w*(np.polyval(Lf[::-1],w*w)+np.exp(-1j*c*Z/scale)*np.polyval(Rf[::-1],w*w))
    D0=trap(np.abs(Hz),Z[1]-Z[0])/np.pi; print('D0',D0,'ratio',float(N0)/D0)
    print('D0 via t-grid (truncated 45)',trap(aBt,ht))
