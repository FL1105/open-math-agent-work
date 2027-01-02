import sys; sys.path.insert(0, "/tmp/claude-0/s/814867558396/scratchpad/iis/c1w/work")
import json, time, pickle
from flint import arb, ctx
import normrec
ctx.prec=128
W=json.load(open('../dl/entry_ours.json')); W=W.get('data',W)['payload']
left,right=[[arb(b) for b in row] for row in W['coefficients']]
REC=[]
D=normrec._norm_panels_rec(REC,left,right,arb(W['scale']),arb(W['shifts'][0]),[])
pickle.dump(REC,open('rec_base.pkl','wb')); print(D,len(REC))
