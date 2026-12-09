import warnings; warnings.filterwarnings('ignore')
import sys, json, time, os
from topo_quick import run
# deeper topological pass: more diagrams, larger twist range, fresh seed
nd=int(sys.argv[2]) if len(sys.argv)>2 else 1200
km=int(sys.argv[3]) if len(sys.argv)>3 else 3
out=sys.argv[4] if len(sys.argv)>4 else 'outdeep.jsonl'
for tk in sys.argv[1].split(','):
    if os.path.exists(f'twtopo_{tk}.json') or os.path.exists(f'cert/{tk}.json'): continue
    t0=time.time(); r=run(tk, ndiag=nd, kmax=km, seed=4242)
    rec=dict(task=tk,found=bool(r['topo']),diagrams=r['diagrams'],tried=r['tried'],sec=round(time.time()-t0))
    open(out,'a').write(json.dumps(rec)+'\n')
    if r['topo'] and not os.path.exists(f'twtopo_{tk}.json'): json.dump(r,open(f'twtopo_{tk}.json','w'))
