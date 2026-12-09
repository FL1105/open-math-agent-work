import warnings; warnings.filterwarnings('ignore')
import snappy, random, sys, json, time
from pinch import PD, ki_name, knot_det
from twist import moves
from alex import alexander
def run(task, ndiag=300, kmax=2, seed=11):
    rng=random.Random(seed); name=task if '_' in task else ki_name(task)
    K0=snappy.Link(PD(name)); tried=0
    for t in range(ndiag):
        K=K0.copy()
        if t>0: K.backtrack(steps=rng.randint(5,40)); K.simplify('basic')
        pd=K.PD_code(); B=snappy.Link(pd)
        for ci,fam,k,h,M in moves(B,kmax):
            tried+=1
            try:
                P=M.PD_code()
                if abs(knot_det(P))!=1: continue
                K2=snappy.Link(P); K2.simplify('global')
                if len(K2.crossings)==0: continue   # unknot would be a smooth hit; handled by main search
                if alexander(K2.exterior())==(1,):
                    return dict(task=task,name=name,diagrams=t+1,tried=tried,topo=[(pd,ci,fam,k,h,K2.PD_code())])
            except Exception: pass
    return dict(task=task,name=name,diagrams=ndiag,tried=tried,topo=[])
if __name__=='__main__':
    for tk in sys.argv[1].split(','):
        t0=time.time(); r=run(tk)
        print(json.dumps(dict(task=tk,found=bool(r['topo']),diagrams=r['diagrams'],sec=round(time.time()-t0))),flush=True)
        if r['topo'] and not __import__('os').path.exists(f'twtopo_{tk}.json'): json.dump(r,open(f'twtopo_{tk}.json','w'))
