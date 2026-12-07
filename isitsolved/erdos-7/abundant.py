# Exact integer check: odd n < 10^4 with sigma(n) >= 2n (non-deficient), and which are divisible by 45.
N=10**4
sig=[0]*N
for d in range(1,N):
    for m in range(d,N,d): sig[m]+=d
c=[n for n in range(3,N,2) if sig[n]>=2*n]
print(len(c), c)
print('divisible by 45:', len([n for n in c if n%45==0]), 'not:', [n for n in c if n%45])
