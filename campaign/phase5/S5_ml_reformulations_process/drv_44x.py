"""EXTENDED (40 min per F, cadical153) #44 Program synthesis of index-pattern rules -- the rule family actually searched: products generated from generators by the index
shift (r,c)->(r+1,c+1) applied to A, B, X simultaneously (idxsat.py, exact mod-3 SAT, support <= 137, F fixed shift-invariant products +
K size-3 orbits, F+3K=23, F in {2,5,8,11}).  Gate: rank-27 schoolbook (F=0,K=9,budget 81) recovered and verified exactly (done in-kernel,
105 s).  Budget: 20 min wall (declared): 5 min / 1.5M conflicts per F.  Start: nothing."""
import os, sys, time, json, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s5lib
OUT = os.path.join(s5lib.BASE, "runs_44x"); os.makedirs(OUT, exist_ok=True)
t0 = time.time(); res = []
for F in (2, 5, 8):
    out = os.path.join(OUT, "idx_F%d.txt" % F)
    try:
        r = subprocess.run([sys.executable, os.path.join(s5lib.BASE, "idxsat.py"), str(F), "137", "100000000", out], capture_output=True, text=True, timeout=2400)
        rec = json.loads(r.stdout.strip().splitlines()[-1]) if r.stdout.strip() else {"F": F, "status": "ERROR", "err": r.stderr[-300:]}
    except subprocess.TimeoutExpired:
        rec = {"F": F, "status": "TIMEOUT_40min"}
    rec["wall"] = round(time.time() - t0, 1); res.append(rec)
    json.dump(res, open(os.path.join(OUT, "summary.json"), "w"), indent=1)
