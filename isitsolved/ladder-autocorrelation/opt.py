# p-norm continuation + L-BFGS-B for the C1 autocorrelation upper bound, N = 131072 steps.
import json, sys, time, numpy as np
from scipy.optimize import minimize
v=np.array(json.load(open('atris_int.json'))['heights'],dtype=np.float64)
x0=np.repeat(v,2); x0/=x0.mean()
N=len(x0); M=1<<(int(2*N-1).bit_length())
def conv(a,b): return np.fft.irfft(np.fft.rfft(a,M)*np.fft.rfft(b,M),M)[:2*N-1]
def true_score(x):
    c=conv(x,x); return 2*N*c.max()/x.sum()**2
def make(p):
    def f(x):
        c=conv(x,x); cm=c.max(); r=np.clip(c/cm,0,None)
        lr=np.log(np.maximum(r,1e-300)); t=np.exp(p*lr)        # r^p
        Z=t.sum(); S=x.sum()
        val=np.log(cm)+np.log(Z)/p-2*np.log(S)
        u=np.exp((p-1)*lr)/(cm*Z)                                # c^{p-1}/sum c^p
        g=2*np.fft.irfft(np.fft.rfft(u,M)*np.fft.rfft(x[::-1],M),M)[N-1:2*N-1]-2/S
        return val,g
    return f
x=x0.copy(); best=true_score(x); bestx=x.copy()
print('start',repr(best),flush=True)
p=float(sys.argv[1]) if len(sys.argv)>1 else 3e7
pmax=float(sys.argv[2]) if len(sys.argv)>2 else 2.56e10
it=int(sys.argv[3]) if len(sys.argv)>3 else 3000
while p<=pmax:
    t0=time.time()
    res=minimize(make(p),x,jac=True,method='L-BFGS-B',bounds=[(0,None)]*N,options={'maxiter':it,'maxcor':30,'ftol':0,'gtol':0})
    x=res.x; s=true_score(x)
    if s<best: best=s; bestx=x.copy(); np.save('best.npy',bestx)
    print(f'p={p:.3g} score={s!r} best={best!r} nit={res.nit} {time.time()-t0:.0f}s',flush=True)
    p*=2
np.save('best.npy',bestx); print('done',repr(best))
