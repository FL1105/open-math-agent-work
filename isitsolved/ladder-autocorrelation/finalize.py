# Round best.npy to integer heights (max 2^56), score exactly, write certificate.
import json, numpy as np, sys
from exact import score
x=np.load('best.npy'); x=np.maximum(x,0)
sc=(2**56-1)/x.max()
v=[int(round(t*sc)) for t in x]
s,k=score(v)
print('exact score', float(s), 'peak', k); print(s)
cert={'heights':[str(t) if t>2**53 else t for t in v]}
json.dump(cert,open('cert.json','w'))
open('cert_score.txt','w').write(f'{s.numerator}/{s.denominator}\n{float(s)!r}\npeak {k}\n')
