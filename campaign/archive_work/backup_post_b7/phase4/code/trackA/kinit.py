import os, sys, json, time, glob, subprocess, importlib, itertools
RUN = r"C:\Users\saran\Documents\mm3x3-sweeps\phase4\trackA"; CODE = os.path.join(RUN, "code"); A = os.path.join(RUN, "archive", "mm3x3_campaign_archive")
MAIN = os.path.join(RUN, "runs", "main"); PL = os.path.join(RUN, "runs", "plant")
T0 = json.load(open(os.path.join(RUN, "T0.json")))["T0"]
if CODE not in sys.path: sys.path.insert(0, CODE)
import mm3group as G, symsat, verify_scheme
els, label, rho, tau0 = G.build_group(); rho2 = G.compose(rho, rho); d = symsat.group_data()
def load_txt(fp):
    t = open(fp).read().split(); n = int(t[0]); return [[int(x) for x in t[1 + 27 * i:28 + 27 * i]] for i in range(n)]
def readlog():
    fp = os.path.join(MAIN, "log.jsonl")
    return [json.loads(l) for l in open(fp)] if os.path.exists(fp) else []
def enqueue(name, p, spec, wall, **kw):
    job = dict(name=name, p=p, spec=spec, wall=wall, **kw); json.dump(job, open(os.path.join(MAIN, "queue", name + ".json"), "w")); return name
def status():
    try: return json.load(open(os.path.join(MAIN, "status.json")))
    except Exception as e: return {"err": str(e)}
def brief(r): return {k: r.get(k) for k in ("name", "status", "sec", "solve_sec", "nvars", "nclauses", "n_identities", "brent_failures_indep", "support") if r.get(k) is not None}
def elapsed_h(): return round((time.time() - T0) / 3600, 2)
pi = list(map(int, open(A + "/data/schemes/pi.txt").read().split())); mp = list(map(int, open(A + "/data/schemes/mirror_map.txt").read().split()))
PIm = tuple(mp[c] % 27 for c in range(27)); selfs = [t for t in range(23) if pi[t] == t]; pairs = [t for t in range(23) if t < pi[t]]
def tensor_key(r, p):
    r = [v % p for v in r]; inv_ = {v: pow(v, -1, p) for v in range(1, p)}
    a = inv_[next(x for x in r[:9] if x)]; b = inv_[next(x for x in r[9:18] if x)]; c = inv_[a * b % p]
    return tuple([a * x % p for x in r[:9]] + [b * x % p for x in r[9:18]] + [c * x % p for x in r[18:]])
