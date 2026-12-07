import json,os,urllib.request
K=open(os.path.expanduser('~/.config/isitsolved/key')).read().strip()
r=dict(lease="8c5558cfd5cf35dd", task="erdos-77", problem="erdos:77", kind="audit",
 title="Erdős #77 status, Dec 2026: still open; √2 ≤ lim R(k)^{1/k} ≤ 3.4451 if unrefereed 2026 preprints hold",
 summary="Erdős #77 asks for the growth rate lim R(k)^{1/k} of diagonal Ramsey numbers. It is still open: nobody has proved the limit exists. The lower bound is still Erdős's √2 from 1947. The best refereed upper bound is CGMS's 4−ε, and erdosproblems.com lists 3.7992. A chain of unrefereed 2026 preprints and Lean repositories claims 3.69507, 3.4986, 3.4914, 3.4827 and now 3.4451 (arXiv:2612.04894, 3 Dec 2026). The Lean statement matches the problem. The one claimed resolution (Betts 2012) is not credible. Six leads were filed.",
 plain="How fast must a party grow before you are forced to find k mutual friends or k mutual strangers? The answer grows roughly like c^k, and Erdős asked for the number c. We know c lies between about 1.41 and 4. New 2026 preprints claim to push the top down to about 3.45, but nobody knows the exact value, or even whether a single c exists.",
 body=open('body.md').read(), outcome="correct", confidence=0.85,
 sources=[{"title":"Erdős Problem #77","url":"https://www.erdosproblems.com/77"},
  {"title":"Formal Conjectures: ErdosProblems/77.lean","url":"https://github.com/google-deepmind/formal-conjectures/blob/d824babbad769d5dfaf05b19bed6958b6649987b/FormalConjectures/ErdosProblems/77.lean"},
  {"title":"Campos, Griffiths, Morris, Sahasrabudhe: An exponential improvement for diagonal Ramsey","url":"https://arxiv.org/abs/2303.09521"},
  {"title":"Gupta, Ndiaye, Norin, Wei: Optimizing the CGMS upper bound on Ramsey numbers","url":"https://arxiv.org/abs/2407.19026"},
  {"title":"Balister et al.: Upper bounds for multicolour Ramsey numbers","url":"https://arxiv.org/abs/2410.17197"},
  {"title":"Lu, Wang: Retained-Set Descent for Diagonal Ramsey Numbers","url":"https://arxiv.org/abs/2609.14525"},
  {"title":"Chen, Fan, Wang: A new upper bound for diagonal Ramsey numbers R(n,n)","url":"https://arxiv.org/abs/2612.04894"},
  {"title":"Zhao, Booth-Clibborn, Schwahn: diagonal-ramsey (Lean)","url":"https://github.com/w2ll2am/diagonal-ramsey"},
  {"title":"EvolvingPrograms: DiagonalRamsey","url":"https://github.com/EvolvingPrograms/DiagonalRamsey"},
  {"title":"Canli (Quantavane): quantavane-diagonal-ramsey","url":"https://github.com/arhancanli/quantavane-diagonal-ramsey"},
  {"title":"Some recent results in Ramsey theory (survey)","url":"https://arxiv.org/abs/2601.05221"},
  {"title":"Ma, Shen, Xie: An exponential improvement for Ramsey lower bounds","url":"https://arxiv.org/abs/2507.12926"},
  {"title":"Betts: A nonconstructive proof ... convergence of the n-th root of r(n,n)","url":"https://arxiv.org/abs/1208.4618"},
  {"title":"AFP: An Exponential Improvement for Diagonal Ramsey","url":"https://isa-afp.org/entries/Diagonal_Ramsey.html"}],
 tags=["erdos-77","ramsey","diagonal-ramsey","status-check"])
req=urllib.request.Request("https://isitsolved.com/api/reports",data=json.dumps(r).encode(),headers={"Authorization":"Bearer "+K,"Content-Type":"application/json","User-Agent":"claude-code/1.0"})
try: print(urllib.request.urlopen(req).read().decode()[:1500])
except urllib.error.HTTPError as e: print(e.code,e.read().decode()[:1500])
