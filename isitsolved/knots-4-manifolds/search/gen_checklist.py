import json, re, time, os
CD="/home/user/open-math-agent-work/isitsolved/knots-4-manifolds"
KN="/tmp/claude-0/s/996859327849/scratchpad/knots"
certs=json.load(open(os.path.join(CD,"certificates.json")))
allk=list(json.load(open(os.path.join(KN,"h1_225.json"))).keys())
lf=json.load(open(os.path.join(KN,"lf_225.json")))
cmap={c["task"]:c for c in certs}
cset=set(cmap); obstructed=set(t for t in allk if lf.get(t,[0,0,0,True])[3] is False)
def fam(t):
    m=re.match(r"knot-(\d+[an])",t); return m.group(1) if m else "?"
def num(t):
    m=re.match(r"knot-\d+[an](\d+)",t); return int(m.group(1)) if m else 0
fams=sorted(set(fam(t) for t in allk), key=lambda f:(int(re.match(r"(\d+)",f).group(1)), f[-1]))
ncert=len(cset); nobs=len([t for t in obstructed if t not in cset]); nopen=len(allk)-ncert-nobs
now=time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime())
L=[]
L.append("# Lee's 225 knots — certification ledger (save point)")
L.append("")
L.append("**Snapshot:** %s  ·  **Certified:** %d / 225  ·  **Linking-form obstructed (out of reach of this method):** %d  ·  **Still open:** %d" % (now,ncert,nobs,nopen))
L.append("")
L.append("Auto-generated save point. Each checked box is an independently re-verified certificate that the knot bounds a locally flat Mobius band in the 4-ball (topological nonorientable 4-genus gamma_4^top = 1), via a nonorientable band to the listed Alexander-polynomial-one partner J (Freedman: J is topologically slice). The authoritative machine-checked data is `certificates.json` in this directory; this file is a human-readable index into it.")
L.append("")
L.append("**Legend:**  [x] certified (gamma_4^top = 1)  .  (obstructed) = linking-form obstructed, no band to a det-1 knot can exist (second-angle ribbon target)  .  (open) = still open")
L.append("")
L.append("## Summary by family")
L.append("")
L.append("| family | total | certified | obstructed | open |")
L.append("|---|---:|---:|---:|---:|")
for f in fams:
    ts=[t for t in allk if fam(t)==f]
    c=sum(1 for t in ts if t in cset)
    o=sum(1 for t in ts if t in obstructed and t not in cset)
    L.append("| %s | %d | %d | %d | %d |" % (f,len(ts),c,o,len(ts)-c-o))
L.append("| **total** | **%d** | **%d** | **%d** | **%d** |" % (len(allk),ncert,nobs,nopen))
L.append("")
for f in fams:
    ts=sorted([t for t in allk if fam(t)==f], key=num)
    cc=sum(1 for t in ts if t in cset)
    L.append("## %s  (%d/%d certified)" % (f,cc,len(ts)))
    L.append("")
    for t in ts:
        name=t.replace("knot-","")
        if t in cset:
            e=cmap[t]; J=e.get("J_identified","?"); det=(e.get("checks") or {}).get("det","?")
            L.append("- [x] **%s** -> band to J = %s, det(J) = %s" % (name,J,det))
        elif t in obstructed:
            L.append("- [ ] %s  (obstructed - second-angle target)" % name)
        else:
            L.append("- [ ] %s  (open)" % name)
    L.append("")
open(os.path.join(CD,"CHECKLIST.md"),"w").write("\n".join(L))
print("wrote CHECKLIST.md:", ncert,"certified /",nobs,"obstructed /",nopen,"open")
