import warnings; warnings.filterwarnings('ignore')
import sys, json, time, os
from topo_quick import run
# Deeper topological band search for the uncertified knots: find a band to ANY Delta=1 knot
# (computed directly, so unnamed trivial partners count) => new gamma4^top = 1 certificate.
tasklist, nd, km, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
w, nw = (int(sys.argv[5]), int(sys.argv[6])) if len(sys.argv) > 6 else (0, 1)
tasks = [l.strip() for l in open(tasklist) if l.strip()]
done = set()
if os.path.exists(out):
    for l in open(out):
        try: done.add(json.loads(l)['task'])
        except Exception: pass
for i, tk in enumerate(tasks):
    if i % nw != w or tk in done or os.path.exists(f'twtopo_{tk}.json'): continue
    t0 = time.time(); r = run(tk, ndiag=nd, kmax=km, seed=91)
    rec = dict(task=tk, found=bool(r['topo']), diagrams=r['diagrams'], tried=r['tried'], sec=round(time.time()-t0))
    open(out, 'a').write(json.dumps(rec) + '\n')
    print(f"{tk}: {'TOPO-HIT' if r['topo'] else 'none'} ({rec['sec']}s, tried {rec['tried']})", flush=True)
    if r['topo']:
        json.dump(r, open(f'twtopo_{tk}.json', 'w'))
        json.dump(r, open(f'topohit_{tk}.json', 'w'))
