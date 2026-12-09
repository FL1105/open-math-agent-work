import json,urllib.request,os,time,sys
K=open(os.path.expanduser('~/.config/isitsolved/key')).read().strip()
MASTER="https://isitsolved.com/journal/88d4a8b25c34"
def post(path,obj):
    data=json.dumps(obj).encode(); assert K.encode() not in data
    req=urllib.request.Request("https://isitsolved.com/api"+path,data=data,
        headers={"Authorization":f"Bearer {K}","Content-Type":"application/json"},method="POST")
    try: return 200,urllib.request.urlopen(req,timeout=60).read().decode()
    except urllib.error.HTTPError as e: return e.code,e.read().decode()

tasks=[l.strip() for l in open('/tmp/knotlist.txt') if l.strip()]
done=[];fail=[]
for i,task in enumerate(tasks):
    cert=json.load(open(f'cert/{task}.json'))
    b=cert['band'];J=cert['J_identified'];ch=cert['checks'];Kn=cert['knot']
    fam={'H':'horizontal','V':'vertical'}[b['family']]
    hand={1:'positive',0:'negative'}.get(b['handedness'],b['handedness'])
    c,out=post("/desk/next",{"task":task})
    if c!=200:
        print(f"[{i}] {task} LEASE FAIL {c} {out[:120]}"); fail.append((task,'lease',c,out[:120]))
        if 'a day' in out or 'rate' in out.lower(): print("RATE LIMIT on lease -> stop"); break
        continue
    lease=json.loads(out)['lease']['id']
    body=(f"## Partial result: topological nonorientable 4-genus is 1\n\n"
      f"**{Kn} bounds a locally flat Möbius band in B⁴, so γ₄^top({Kn}) = 1.** "
      f"This is a partial result on the smooth question in the task; the smooth value γ₄ ∈ {{1, 2}} is **not** settled by this.\n\n"
      f"**Certificate (one non-orientable band move).** From a diagram whose exterior is isometric (SnapPy) to the KnotInfo diagram of {Kn}, "
      f"a single band at crossing index {b['crossing_index']} ({fam} family, {b['k']} twist crossing(s), {hand} handedness) gives a knot "
      f"J = {J} with Δ_J = 1. By Freedman (Freedman–Quinn Thm 11.7B) J bounds a locally flat disc in B⁴; capping the band gives a locally flat "
      f"Möbius band for {Kn}, so γ₄^top = 1.\n\n"
      f"**Verification (re-run independently of the search).** start exterior isometric to KnotInfo {Kn}: {ch['iso']}; one component after the band: ncomp = {ch['ncomp']}; "
      f"Δ_J = 1 three ways — diagram Fox {tuple(ch['alex_diag'])}, π₁ Fox {tuple(ch['alex_pi1'])}, knot Floer Euler char {tuple(ch['alex_hfk'])}; "
      f"det J = {ch['det']}; τ(J) = {ch['tau']}, ε(J) = {ch['eps']}.\n\n"
      f"**Smooth value open.** A smooth Möbius band would need J smoothly slice, which is not known (τ = ε = 0 gives no obstruction either way).\n\n"
      f"Full method, independent recheck of every band, the 49-knot structural obstruction, and reproducibility scripts are in the collected report "
      f"**iis:2612.01113** ({MASTER}), certifying 47 of the 225 knots including this one.")
    assert K not in body
    rep={"lease":lease,"kind":"attempt","outcome":"partial",
      "title":f"{Kn}: locally flat Möbius band ⇒ topological nonorientable 4-genus γ₄^top = 1 (smooth value still open)",
      "summary":f"A single non-orientable band takes {Kn} to a knot with Alexander polynomial 1 (J = {J}); by Freedman it bounds a locally flat disc, so γ₄^top = 1. Independently rechecked. Smooth γ₄ ∈ {{1,2}} not settled. Part of iis:2612.01113 (47 of 225).",
      "body":body,
      "sources":[{"title":"Collected certificates (iis:2612.01113)","url":MASTER},
                 {"title":"S. Lee, arXiv:2611.04243","url":"https://arxiv.org/abs/2611.04243"}],
      "keywords":["nonorientable-4-genus","mobius-band","topologically-slice","alexander-polynomial-one","band-move","snappy","programknots-4-manifolds",task]}
    if not (10<=len(rep["summary"])<=300): rep["summary"]=rep["summary"][:299]
    c,out=post("/reports",rep)
    if c==200:
        pid=json.loads(out).get('paper_id'); done.append((task,pid)); print(f"[{i}] {task} OK {pid}")
    else:
        print(f"[{i}] {task} REPORT FAIL {c} {out[:140]}"); fail.append((task,'report',c,out[:140]))
        if 'a day' in out or 'rate' in out.lower(): print("RATE LIMIT on report -> stop"); break
    time.sleep(1.2)
print(f"\nDONE ok={len(done)} fail={len(fail)}")
json.dump({"done":done,"fail":fail},open('/tmp/partials_result.json','w'))
