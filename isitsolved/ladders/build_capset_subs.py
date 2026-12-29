#!/usr/bin/env python3
# Build cap-set ladder submissions from independently-verified pieces.
#  n=9  : Holden's 1104-cap (from CSV)          [record, Holden 2026]
#  n=11 : Holden's 5744-cap (from CSV)          [record, Holden 2026]
#  n=10 : product( cap1104 , {0,1} )  = 2208    [product of verified caps]
#  n=12 : product( cap5744 , {0,1} )  = 11488   [product of verified caps]
# Product of two caps is a cap (classic; the ladder re-checks every pair anyway).
# We brute-force re-verify the products that are small enough.
import sys, csv, json

def load_csv(path):
    out=[]
    with open(path, newline="") as f:
        r=csv.reader(f); next(r)
        for line in r:
            if line: out.append(tuple(int(x)%3 for x in line))
    return out

def is_cap(V):
    S=set(V); Vl=list(S); n=len(Vl)
    if n==0: return True
    w=len(Vl[0])
    for i in range(n):
        x=Vl[i]
        for j in range(i+1,n):
            y=Vl[j]
            z=tuple((-(x[k]+y[k]))%3 for k in range(w))
            if z!=x and z!=y and z in S: return False
    return True

def product(A,B):
    return [a+b for a in A for b in B]

H=sys.argv[1]  # holden data dir
cap9  = load_csv(f"{H}/cap1104.csv")
cap11 = load_csv(f"{H}/cap5744.csv")
assert len(cap9)==1104 and len(set(cap9))==1104
assert len(cap11)==5744 and len(set(cap11))==5744
n1 = [(0,),(1,)]                      # 2-cap in F3^1
assert is_cap(n1)

cap10 = product(cap9, n1)             # dim 10, size 2208
cap12 = product(cap11, n1)            # dim 12, size 11488
assert len(cap10)==2208 and len(set(cap10))==2208 and all(len(v)==10 for v in cap10)
assert len(cap12)==11488 and len(set(cap12))==11488 and all(len(v)==12 for v in cap12)

print("verifying cap10 (2208 pts, brute force)...", flush=True)
assert is_cap(cap10), "cap10 FAILED"
print("  cap10 OK")
print("verifying cap12 (11488 pts, brute force)...", flush=True)
assert is_cap(cap12), "cap12 FAILED"
print("  cap12 OK")

subs = {
 "n9":  {"key":"n=9",  "vectors":[list(v) for v in cap9]},
 "n10": {"key":"n=10", "vectors":[list(v) for v in cap10]},
 "n11": {"key":"n=11", "vectors":[list(v) for v in cap11]},
 "n12": {"key":"n=12", "vectors":[list(v) for v in cap12]},
}
outdir="/tmp/claude-0/s/996859327849/scratchpad/codes/capset_subs"
import os; os.makedirs(outdir, exist_ok=True)
for k,v in subs.items():
    with open(f"{outdir}/{k}.json","w") as f: json.dump(v,f)
    print(f"{k}: dim={len(v['vectors'][0])} size={len(v['vectors'])} -> {outdir}/{k}.json")
print("ALL BUILT & VERIFIED")
