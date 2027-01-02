import pickle, numpy as np, json, sys
R=np.array(pickle.load(open(sys.argv[1],'rb')))
m,h,dep,lin,rem,ra2,rk3=R.T
print('leaves',len(R),'depth counts',np.bincount(dep.astype(int)))
W=json.load(open(sys.argv[2]));W=W.get('data',W);W=W.get('payload',W)
L=np.array([float(x) for x in W['coefficients'][0]]);Rr=np.array([float(x) for x in W['coefficients'][1]])
sc=float(W['scale']);c=float(W['shifts'][0]);kap=c/sc
def K(z):
    w=1/(1+1j*z);v=w*w
    return np.exp(1j*kap*z)*v*np.polyval(L[::-1],v)+v*np.polyval(Rr[::-1],v)
t=np.linspace(-0.5,0.5,17); wts=np.ones(17);wts[1:-1:2]=4;wts[2:-1:2]=2;wts/=wts.sum()
tru=np.array([hh*np.dot(wts,np.abs(K(mm+hh*t))) for mm,hh in zip(m,h)])
over=lin-tru
print('bound/pi %.15g true/pi %.15g'%((lin+rem).sum()/np.pi,tru.sum()/np.pi))
print('lin overshoot/pi %.4g  remA2/pi %.4g remK3/pi %.4g'%(over.sum()/np.pi,ra2.sum()/np.pi,rk3.sum()/np.pi))
for lo,hi in [(0,0.25),(0.25,0.5),(0.5,1),(1,2),(2,4),(4,8),(8,16),(16,64)]:
    s=(m>=lo)&(m<hi); print(lo,hi,'int/pi %.4g over/pi %.3g remA2/pi %.3g remK3/pi %.3g  depths %s'%(tru[s].sum()/np.pi,over[s].sum()/np.pi,ra2[s].sum()/np.pi,rk3[s].sum()/np.pi,np.bincount(dep[s].astype(int),minlength=4)))
