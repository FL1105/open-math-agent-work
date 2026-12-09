import warnings; warnings.filterwarnings('ignore')
import snappy, random, sys, json, time, os
from pinch import PD, ki_name, knot_det
from twist import moves
from alex import alexander
from slice_lookup import build
S4G,_=build()
def name_s4g(X):
    # best-effort: try SnapPy identify names against the KnotInfo CSV
    try:
        for ob in X.identify():
            nm=str(ob).split('(')[0]
            for cand in (nm, nm.replace('K',''), nm.replace('_',''),
                         (nm[0:3]+'_'+nm[3:]) if len(nm)>3 else nm):
                if cand in S4G: return cand,S4G[cand]
    except Exception: pass
    return None,None
def search(task, ndiag, kmax, seed):
    rng=random.Random(seed); name=task if '_' in task else ki_name(task)
    K0=snappy.Link(PD(name)); tried=0; cands=[]
    for t in range(ndiag):
        K=K0.copy()
        if t>0: K.backtrack(steps=rng.randint(5,40)); K.simplify('basic')
        pd=K.PD_code(); B=snappy.Link(pd)
        for ci,fam,k,h,M in moves(B,kmax):
            tried+=1
            try:
                K2=snappy.Link(M.PD_code()); K2.simplify('global')
                if len(K2.crossings)==0:   # UNKNOT -> smooth Mobius band, self-certifying
                    return dict(task=task,name=name,kind='UNKNOT',diagrams=t+1,tried=tried,
                                band=[pd,ci,fam,k,h],J='unknot')
                X=K2.exterior(); cn,s4g=name_s4g(X)
                if s4g=='0':               # band to a KnotInfo smoothly-slice knot (candidate, verify later)
                    cands.append(dict(task=task,name=name,kind='SLICE_CAND',J=cn,
                                      band=[pd,ci,fam,k,h,K2.PD_code()],diagrams=t+1))
            except Exception: pass
        if cands: return dict(task=task,name=name,kind='SLICE_CAND',diagrams=t+1,tried=tried,cands=cands[:3])
    return dict(task=task,name=name,kind='none',diagrams=ndiag,tried=tried)
if __name__=='__main__':
    tasks=[l.strip() for l in open(sys.argv[1])] if os.path.exists(sys.argv[1]) else sys.argv[1].split(',')
    nd=int(sys.argv[2]) if len(sys.argv)>2 else 1500
    km=int(sys.argv[3]) if len(sys.argv)>3 else 5
    out=sys.argv[4] if len(sys.argv)>4 else 'slice_out.jsonl'
    for tk in tasks:
        tk=tk.strip()
        if not tk: continue
        t0=time.time(); r=search(tk,nd,km,seed=7)
        r['sec']=round(time.time()-t0); open(out,'a').write(json.dumps(r)+'\n')
        tag=r['kind']
        print(f"{tk}: {tag} (diag {r.get('diagrams')}, {r['sec']}s)",flush=True)
        if tag in ('UNKNOT','SLICE_CAND'): json.dump(r,open(f'slicehit_{tk}.json','w'))
