import sys, json, subprocess, ssopt
from decimal import Decimal
a_s,c_s=sys.argv[1],sys.argv[2]; nu=int(sys.argv[3]); nphi=int(sys.argv[4])
from fractions import Fraction
val,r=ssopt.solve(float(Fraction(a_s)),float(Fraction(c_s)),64,nu=nu,nphi=nphi)
r=r/r[0]
rs=[]
for x in r:
    s=format(Decimal(repr(float(x))).quantize(Decimal('1e-18')),'f'); s=s.rstrip('0').rstrip('.') if '.' in s else s; rs.append(s)
tag='%s_%s_%d'%(a_s.replace('/','o'),c_s.replace('/','o'),nu)
w={'a':a_s,'c':c_s,'r':rs,'panels':524288}; json.dump(w,open('cand_%s.json'%tag,'w'))
out=subprocess.run(['python3','-I','../dl/c1_check.py'],input=json.dumps(w),capture_output=True,text=True).stdout
d=json.loads(out); print(tag,'grid',val,'certified',d.get('c1_lower'),d.get('error'),flush=True)
