import sys
d='/tmp/claude-0/s/814867558396/scratchpad/iis/w3r/'
r=int(sys.argv[1]); WN=int(sys.argv[2]); D=int(sys.argv[3]); BUDGET=int(sys.argv[4])
wit={6:"RRBBBBRBRBBBBRRBBRBBBBBRRBBBBBR",7:"RBRBBBBRBBRBBBBBRRBBBRBBBBBBRRBRBBBBRBRBBBBBB"}
def bit(m,j): return (m>>j)&1==1
def bitOK(r,k,m):
    M=k-1
    for dd in range(1,k):
        if 2*dd<=M and not bit(m,M) and not bit(m,M-dd) and not bit(m,M-2*dd): return False
        if (r-1)*dd<=M and all(bit(m,M-i*dd) for i in range(r)): return False
    return True
def step(k,L): return [x for m in L for x in (m,m+2**k) if bitOK(r,k+1,x)]
G=[0]
for k in range(D): G=step(k,G)
# subtree node counts
def sub(m):
    L=[m]; tot=0
    for k in range(D,WN):
        L=step(k,L); tot+=len(L)
    assert not L
    return tot+1
sizes=[sub(m) for m in G]
chunks=[]; s=0; cur=0; start=0
for i,z in enumerate(sizes):
    if cur+z>BUDGET and i>start:
        chunks.append((start,i-start)); start=i; cur=0
    cur+=z
chunks.append((start,len(G)-start))
print("D",D,"masks",len(G),"total nodes",sum(sizes),"chunks",len(chunks),file=sys.stderr)
STATIC=open(d+'static.lean').read()
common=open(d+'CommonBits.lean').read(); spec=open(d+'Spec.lean').read()
bl='['+', '.join('true' if ch=='B' else 'false' for ch in wit[r])+']'
n=WN-D
out=[f"""import FormalConjectures.GreensOpenProblems.«14»

/-! # W(3,{r}) = {WN}

Upper bound: a pruned search builds, point by point, the bitmask of every colouring of `1..k`
with no colour-0 3-term AP and no colour-1 {r}-term AP; `maskOf_mem_layer` shows every such
colouring of `1..{WN}` would appear in the layer at depth {WN}. That layer is shown empty by kernel
`decide`: the layer at depth {D} is computed explicitly ({len(G)} colourings) and split into
{len(chunks)} chunks, each checked in its own theorem so the kernel's memory is released in between.
Lower bound: an explicit colouring of `1..{WN-1}` with neither kind of AP. -/

open Filter Set Topology

namespace Green14
{common}
{spec}
"""+STATIC+f"""/-- The {len(G)} colourings of `1..{D}` that survive the search. -/
def L{D} : List ℕ := [{', '.join(map(str,G))}]

theorem layer_{D} : layer {r} {D} = L{D} := by decide +kernel
"""]
for i,(s0,ln) in enumerate(chunks):
    out.append(f"theorem chunk_{i} : stepN {r} {D} {n} ((L{D}.drop {s0}).take {ln}) = [] := by decide +kernel\n")
tot=len(G)
out.append(f"theorem tail_{len(chunks)} : stepN {r} {D} {n} (L{D}.drop {tot}) = [] := by\n  rw [show L{D}.drop {tot} = [] by decide +kernel]\n  exact stepN_nil {r} {n} {D}\n")
for i in range(len(chunks)-1,-1,-1):
    s0,ln=chunks[i]
    out.append(f"theorem tail_{i} : stepN {r} {D} {n} (L{D}.drop {s0}) = [] :=\n  stepN_split _ {ln} chunk_{i} (by rw [List.drop_drop]; exact tail_{i+1})\n")
out.append(f"""theorem layer_{WN} : layer {r} {WN} = [] := by
  rw [show {WN} = {D} + {n} by norm_num, layer_add, layer_{D}]
  simpa using tail_0

/-- A colouring of `1..{WN-1}` with no colour-0 3-AP and no colour-1 {r}-AP. -/
def witness{r} (x : ℕ) : Bool := ({bl} : List Bool).getD (x - 1) false

-- Prove exactly the statement of Green14.W_3_{r}; do not change it.
theorem solution : W 3 {r} = {WN} :=
  W_eq (by norm_num) layer_{WN} (w := witness{r}) (by decide +kernel) (by decide +kernel)

end Green14
""")
open(d+f'C3_{r}.lean','w').write('\n'.join(out))
