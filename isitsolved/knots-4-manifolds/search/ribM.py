"""Ribbon Moebius band search: K --(nonorientable band)--> J --(orientable band)--> 2-comp unlink.
Surface = 2 discs + 2 bands, chi=0, nonorientable, one boundary => smooth Moebius band => gamma4(K)=1
(smoothly AND topologically).  Usage: ribM.py tasklist ndiag kmax out.jsonl [worker nworkers]"""
import warnings; warnings.filterwarnings('ignore')
import snappy, random, sys, json, time, os, math
from pinch import PD, ki_name
from twist import moves
from ribbon2 import ribbon_twisted
import numpy as np
from pinch import knot_det
def sig(L):
    V=np.array(L.seifert_matrix(),dtype=float); e=np.linalg.eigvalsh(V+V.T)
    return int((e>1e-9).sum()-(e<-1e-9).sum())
def sq(n): n=abs(int(n)); r=math.isqrt(n); return r*r==n
def search(task, ndiag, kmax, seed=11):
    rng=random.Random(seed); name=ki_name(task); K0=snappy.Link(PD(name))
    seen=set(); nJ=0; nchk=0
    for t in range(ndiag):
        K=K0.copy()
        if t>0: K.backtrack(steps=rng.randint(5,40)); K.simplify('basic')
        pd=K.PD_code(); B=snappy.Link(pd)
        for ci,fam,k,h,M in moves(B,kmax):
            try:
                J=snappy.Link(M.PD_code()); J.simplify('global'); nJ+=1
                if len(J.crossings)==0:
                    return dict(task=task,kind='UNKNOT',band=[pd,ci,fam,k,h],diagrams=t+1)
                if len(J.crossings)>22 or not sq(knot_det(J.PD_code())) or sig(J)!=0: continue
                key=(len(J.crossings),round(float(J.exterior().volume()),4))
                if key in seen: continue
                seen.add(key); nchk+=1
                r=ribbon_twisted(J.PD_code(),ndiag=10,kmax=2,seed=rng.randint(0,10**6))
                if r:
                    return dict(task=task,kind='RIBBON_MOBIUS',band=[pd,ci,fam,k,h],J_pd=J.PD_code(),
                                ribbon=[r[1],list(r[2])],diagrams=t+1)
            except Exception: pass
    return dict(task=task,kind='none',diagrams=ndiag,nJ=nJ,nJ_checked=nchk)
if __name__=='__main__':
    tasks=[l.strip() for l in open(sys.argv[1]) if l.strip()]
    nd,km,out=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
    w,nw=(int(sys.argv[5]),int(sys.argv[6])) if len(sys.argv)>6 else (0,1)
    done=set()
    if os.path.exists(out):
        for l in open(out):
            try: done.add(json.loads(l)['task'])
            except Exception: pass
    for i,tk in enumerate(tasks):
        if i%nw!=w or tk in done: continue
        t0=time.time(); r=search(tk,nd,km); r['sec']=round(time.time()-t0)
        open(out,'a').write(json.dumps(r)+'\n')
        print(f"{tk}: {r['kind']} {r.get('nJ_checked','')} ({r['sec']}s)",flush=True)
        if r['kind']!='none': json.dump(r,open(f'ribMhit_{tk}.json','w'))
