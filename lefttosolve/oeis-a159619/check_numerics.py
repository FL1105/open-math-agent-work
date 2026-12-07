N=200000
ones=lambda m: bin(m).count('1')
t=lambda n: 1+ (ones(n)&1)   # A001285(n): 1,2,2,1,...
a={1:4}
for n in range(1,N):
    m=a[n]+1
    while ones(m)%2!=ones(n+1)%2: m+=1
    a[n+1]=m
b={0:1}
for n in range(0,N+2):
    k=b[n]+1
    while t(k-1)!=t(n): k+=1
    b[n+1]=k
bad=[n for n in range(1,N+1) if a[n]!=b[n+1]-1]
print('mismatches',bad[:5],len(bad))
def v2(x): 
    c=0
    while x%2==0: x//=2;c+=1
    return c
f=lambda n: 2*n+3 if (n*v2(n+1))%2==0 else 2*n+2
print('formula mismatches',[n for n in range(1,N+1) if a[n]!=f(n)][:5])
print([b[n] for n in range(12)])
