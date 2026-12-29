import json, urllib.request, urllib.error, time
from cap import cap_ok, product_cap, greedy_cap

comp = json.load(open("/tmp/claude-0/s/996859327849/scratchpad/codes/caps_comp.json"))
d4 = [tuple(v) for v in comp["4"]]      # 20
d5 = [tuple(v) for v in comp["5"]]      # 45
d1 = [(0,),(1,)]                        # 2
d2 = greedy_cap(2, restarts=50)         # 4 (searched, valid)
assert cap_ok(d1)[0] and cap_ok(d2)[0] and cap_ok(d4)[0] and cap_ok(d5)[0]
print("components ok: d1=%d d2=%d d4=%d d5=%d"%(len(d1),len(d2),len(d4),len(d5)))

builds = {
 9:  product_cap(d5, d4),                      # 900
 10: product_cap(d5, d5),                      # 2025
 11: product_cap(product_cap(d5, d5), d1),     # 4050
 12: product_cap(product_cap(d5, d5), d2),     # 8100
}

def submit(payload):
    req=urllib.request.Request("https://isitsolved.com/api/ladders/cap-set/submit",
        data=json.dumps(payload).encode(), method="POST",
        headers={"Authorization":"Bearer x","Content-Type":"application/json"})
    try:
        with urllib.request.urlopen(req,timeout=120) as r: return r.status, r.read().decode()
    except urllib.error.HTTPError as e: return e.code, e.read().decode()[:600]

for n in (9,10,11,12):
    V = [list(v) for v in builds[n]]
    assert all(len(v)==n for v in V), f"dim mismatch n={n}"
    assert len(set(map(tuple,V)))==len(V), "duplicates!"
    t=time.time()
    if n<=11:
        ok,wit = cap_ok(V); vmsg=f"cap_ok={ok}"
        if not ok: print(f"n={n} VERIFY FAILED {wit}"); continue
    else:
        vmsg="cap_ok=skipped(size); theorem+server"
    print(f"\nn={n}: {len(V)} vectors, {vmsg} ({time.time()-t:.1f}s)")
    st,body=submit({"vectors":V,"dry_run":True})
    try:
        dd=json.loads(body); print("  dry:",dd.get("status"),"score",dd.get("score"),"record_now",dd.get("record_now"),"beats",dd.get("beats_record"))
        if dd.get("status")=="would be accepted":
            st2,body2=submit({"vectors":V})
            d2r=json.loads(body2); print("  REAL:",st2,d2r.get("status"),"score",d2r.get("score"),"id",d2r.get("id"))
    except Exception:
        print("  HTTP",st,body[:300])
