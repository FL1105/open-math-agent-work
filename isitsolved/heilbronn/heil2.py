# Heilbronn in the unit square: maximize the minimum triangle area. Epigraph SLSQP with fixed
# orientation signs (re-signed each round), random multistart + perturbation of the incumbent.
import numpy as np, itertools, sys, time, json
from scipy.optimize import minimize
n=int(sys.argv[1]); rec=float(sys.argv[2]); seed=int(sys.argv[3]); hours=float(sys.argv[4])
rng=np.random.default_rng(seed)
T=np.array(list(itertools.combinations(range(n),3)))
I,J,K=T[:,0],T[:,1],T[:,2]
def areas(P):
    x,y=P[:,0],P[:,1]
    return 0.5*((x[J]-x[I])*(y[K]-y[I])-(x[K]-x[I])*(y[J]-y[I]))
def jac_areas(P):
    x,y=P[:,0],P[:,1]; m=len(T); G=np.zeros((m,2*n))
    r=np.arange(m)
    # dA/dx_i etc.
    G[r,2*I]  +=0.5*(-(y[K]-y[I])+(y[J]-y[I]))
    G[r,2*J]  +=0.5*(y[K]-y[I])
    G[r,2*K]  +=-0.5*(y[J]-y[I])
    G[r,2*I+1]+=0.5*(-(x[J]-x[I])+(x[K]-x[I]))
    G[r,2*K+1]+=0.5*(x[J]-x[I])
    G[r,2*J+1]+=-0.5*(x[K]-x[I])
    return G
def polish(P,rounds=6):
    for _ in range(rounds):
        s=np.sign(areas(P)); s[s==0]=1
        t0=np.min(np.abs(areas(P)))
        z0=np.concatenate([P.ravel(),[t0]])
        cons={'type':'ineq','fun':lambda z: s*areas(z[:-1].reshape(n,2))-z[-1],
              'jac':lambda z: np.hstack([s[:,None]*jac_areas(z[:-1].reshape(n,2)),-np.ones((len(T),1))])}
        res=minimize(lambda z:-z[-1],z0,jac=lambda z:np.concatenate([np.zeros(2*n),[-1.0]]),
                     constraints=[cons],bounds=[(0,1)]*(2*n)+[(0,1)],method='SLSQP',options={'maxiter':400,'ftol':1e-15})
        Pn=np.clip(res.x[:-1].reshape(n,2),0,1)
        if np.min(np.abs(areas(Pn)))<=np.min(np.abs(areas(P)))+1e-15: P=Pn if np.min(np.abs(areas(Pn)))>=np.min(np.abs(areas(P))) else P; break
        P=Pn
    return P, np.min(np.abs(areas(P)))
cfg=json.load(open(f'cfg_n{n}.json')); best=np.array(cfg['points'],float); best,bv=polish(best); print('record config polished to',bv,flush=True)
t_end=time.time()+hours*3600; it=0
while time.time()<t_end:
    it+=1
    P=best.copy(); u=rng.random()
    if u<0.5: P=np.clip(P+rng.normal(0,rng.choice([0.003,0.01,0.03,0.06]),P.shape),0,1)
    else:
        idx=rng.choice(n,size=rng.integers(1,4),replace=False); P[idx]=rng.random((len(idx),2))
        P=np.clip(P+rng.normal(0,0.005,P.shape),0,1)
    # quick pre-spread: a few rounds of min-area push via polish
    P,v=polish(P)
    if v>bv+1e-13:
        bv=v; best=P.copy()
        print(f'{time.strftime("%H:%M:%S")} it {it} n={n} best {bv:.15f} record {rec} {"*** BEATS RECORD" if bv>rec+1e-12 else ""}',flush=True)
        json.dump({'n':n,'value':bv,'points':best.tolist()},open(f'best2_n{n}_s{seed}.json','w'))
print('done',it,bv,flush=True)
