import warnings; warnings.filterwarnings('ignore')
import snappy, random, sys, json, time, os
from pinch import PD, ki_name, knot_det
from twist import moves
from alex import alexander
MAXSEC=float(os.environ.get('TOPO_MAXSEC','90'))   # per-knot wall-clock cap -> breadth-first over the open list (hits arrive <~30s)
def run_deep(task, ndiag, kmax, seed):
    rng=random.Random(seed); name=task if '_' in task else ki_name(task)
    K0=snappy.Link(PD(name)); tried=0; t_start=time.time()
    for t in range(ndiag):
        if time.time()-t_start > MAXSEC:          # time budget spent; yield the core to the next knot
            return dict(task=task,name=name,diagrams=t,tried=tried,topo=[])
        K=K0.copy()
        if t>0:
            K.backtrack(steps=rng.randint(10,140))                       # wider range -> more diverse diagrams
            K.simplify('basic' if rng.random()<0.5 else 'global')        # alternate representative, bounded size
        B=snappy.Link(K.PD_code())
        for ci,fam,k,h,M in moves(B,kmax):
            tried+=1
            try:
                P=M.PD_code()
                if abs(knot_det(P))!=1: continue
                K2=snappy.Link(P); K2.simplify('global')
                if len(K2.crossings)==0: continue
                if alexander(K2.exterior())==(1,):
                    return dict(task=task,name=name,diagrams=t+1,tried=tried,topo=[(K.PD_code(),ci,fam,k,h,K2.PD_code())])
            except Exception: pass
    return dict(task=task,name=name,diagrams=ndiag,tried=tried,topo=[])
if __name__=='__main__':
    tl,nd,km,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
    w,nw=(int(sys.argv[5]),int(sys.argv[6])) if len(sys.argv)>6 else (0,1)
    tasks=[l.strip() for l in open(tl) if l.strip()]; done=set()
    if os.path.exists(out):
        for l in open(out):
            try: done.add(json.loads(l)['task'])
            except Exception: pass
    for i,tk in enumerate(tasks):
        if i%nw!=w or tk in done or os.path.exists(f'twtopo_{tk}.json'): continue
        t0=time.time(); r=run_deep(tk,nd,km,seed=1234 + int(os.environ.get('TOPO_PASS','0'))*7919 + nd*101 + km*7)   # fresh diagram stream per PASS (not just per level)
        open(out,'a').write(json.dumps(dict(task=tk,found=bool(r['topo']),diagrams=r['diagrams'],tried=r['tried'],sec=round(time.time()-t0)))+'\n')
        print(f"{tk}: {'TOPO-HIT' if r['topo'] else 'none'} ({round(time.time()-t0)}s)",flush=True)
        if r['topo']: json.dump(r,open(f'twtopo_{tk}.json','w')); json.dump(r,open(f'topohit_{tk}.json','w'))
