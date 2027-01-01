import sys
def newok(l,r):
    m=len(l)-1
    for d in range(1,m+1):
        if 2*d<=m and not l[m] and not l[m-d] and not l[m-2*d]: return False
        if (r-1)*d<=m and all(l[m-i*d] for i in range(r)): return False
    return True
for r in range(3,8):
    G=[[]]; sizes=[]; k=0
    while G:
        G=[l+[x] for l in G for x in (False,True) if newok(l+[x],r)]
        k+=1; sizes.append(len(G))
        if G: last=G[0]
    print("r=",r,"W=",k,"max level",max(sizes),"total",sum(sizes),"witness",''.join('B' if x else 'R' for x in last))
