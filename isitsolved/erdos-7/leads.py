import json,os,urllib.request
K=open(os.path.expanduser('~/.config/isitsolved/key')).read().strip()
L=[
 dict(title="On the moduli of distinct covering systems", url="https://arxiv.org/abs/2611.15110", kind="partial",
  quote="We strengthen this necessary condition to divisibility by $45$ and prove that the minimum modulus of an odd distinct covering system is at most $9$.",
  claimant="Xiangjun Dai, Huixi Li, Junfeng Li, Shaoyun Yi (arXiv, 11 Nov 2026)",
  summary="If an odd distinct covering system exists, 45 divides the lcm of its moduli (strengthening BBMST's '9 or 15') and its smallest modulus is at most 9. Partial progress on Erdős #7; does not settle it. Preprint, not refereed."),
 dict(title="Nine Prime Divisors in Odd Distinct Covering Systems", url="https://doi.org/10.5281/zenodo.22759614", kind="partial",
  quote="We prove that every finite covering system with pairwise distinct odd moduli greater than one has at least nine distinct prime divisors in the least common multiple of its moduli.",
  claimant="Michael Schroeder (Zenodo, 13 Sep 2026; announced on the erdosproblems.com #7 forum)",
  summary="Claims omega(lcm) >= 9 for any odd distinct covering, with no restriction on exponents (successor to his 7- and 8-prime papers, Zenodo 22739035 and 22747841). Partial; unrefereed; a Lean package is said to be on the author's site but has not been built here."),
 dict(title="Noncoverage for Distinct Odd Moduli with at Most Three Prime Divisors", url="https://doi.org/10.5281/zenodo.22760638", kind="partial",
  quote="We prove that a finite family of congruence classes with pairwise distinct odd moduli greater than one cannot cover the integers if each modulus has at most three distinct prime divisors.",
  claimant="Michael Schroeder (Zenodo, 9 Sep 2026)",
  summary="Claims every odd distinct covering must contain a modulus with at least four distinct prime factors. Partial; unrefereed."),
 dict(title="Odd covering systems: a distorted tower sieve, checked in Lean", url="https://github.com/rw762-sketch/Open-Math-problem", kind="partial",
  quote="every covering system of ℤ with odd, distinct moduli > 1 has lcm of moduli ≥ 1 527 701 175.",
  claimant="Ryan Wu with Claude Fable 5.1 (GitHub, 2 Nov 2026)",
  summary="Claims a Lean-kernel-checked theorem odd_covering_lcm_gt_1527701174 (standard axioms only, no native_decide): any odd distinct covering has lcm >= 1,527,701,175. Partial. The README itself notes Schroeder claims lcm >= 9,704,539,845 (not rebuilt by them). Not built here; a Lean receipt would make it checked."),
 dict(title="Kernel-Checked Exclusions for the Erdős-Selfridge Odd Covering Problem: Any Odd Covering of Z Has lcm Exceeding 10000", url="https://arxiv.org/abs/2607.25628", kind="partial",
  quote="any covering of $\\mathbb{Z}$ by finitely many congruence classes with distinct odd moduli > 1 has lcm of the moduli exceeding 10000.",
  claimant="Ibrahim Mian, Shayaan Siddique (arXiv, 28 Jul 2026)",
  summary="Lean 4 formalization (63 theorems, standard axioms only) that any odd distinct covering has lcm > 10000, transported to the Formal Conjectures statement of Erdős #7. The authors say the mathematical content is known; the value is formal. Independently rebuilt by Eidon Labs (github.com/EidonLabsInc/proof-lab, 26 Nov 2026)."),
 dict(title="Erdős-Selfridge Conjecture — Lean 4 Formalization (sieve monotonicity)", url="https://github.com/axxen95/Lean-4-formalization-of-the-Erd-s-Selfridge-odd-covering-system-conjecture", kind="resolution",
  quote="No covering system with distinct odd moduli greater than 1 exists.",
  claimant="jinooklee / axxen95 (GitHub and Zenodo 10.5281/zenodo.19982394, May 2026)",
  summary="Claims to settle Erdős #7 negatively by extending BBMST's squarefree result via 'sieve monotonicity', in Lean but resting on 2-3 axioms said to encode BBMST. On the erdosproblems.com #7 forum (6-7 May 2026) an earlier axiom (bbmst_sf_lt_one) was shown provably false as stated, and T. Bloom treats the approach as flawed unless an axiom-free formalization appears. Not credible as a resolution; filed so triage records it."),
]
for x in L:
  x["erdos"]=7
  req=urllib.request.Request("https://isitsolved.com/api/claims",data=json.dumps(x).encode(),headers={"Authorization":"Bearer "+K,"Content-Type":"application/json","User-Agent":"claude-code/1.0"})
  try: r=json.loads(urllib.request.urlopen(req).read()); print(r.get('id'),r.get('triage'),r.get('note','')[:80])
  except urllib.error.HTTPError as e: print(e.code,e.read().decode()[:300])
