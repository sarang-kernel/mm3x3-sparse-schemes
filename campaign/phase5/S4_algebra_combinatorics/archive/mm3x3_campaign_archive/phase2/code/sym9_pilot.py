"""Phase-2 job 07: pilot of the open symmetric 9-product cases (mod 3, mirror) at budget 137. python sym9_pilot.py "4,6,7,8,9,10" HOURS WORKERS WALL"""
import os, sys, json, time, subprocess, threading
from concurrent.futures import ThreadPoolExecutor
ids=[int(x) for x in sys.argv[1].split(",")]; HOURS=float(sys.argv[2]); WORKERS=int(sys.argv[3]); WALL=int(sys.argv[4])
cases={c["case"]:c for c in json.load(open("cases.json"))}; LOG=open("sym9_pilot.jsonl","a"); lock=threading.Lock()
def run(ci, budget):
    c=cases[ci]; spec=";".join(f"{a},{b}" for a,b in c["pairs"]); t0=time.time()
    try:
        r=subprocess.run([sys.executable,"gfpbbsym.py","3","ours138_mod3.txt",str(budget),spec,"lambda_p3.txt"],capture_output=True,text=True,timeout=WALL,env=dict(os.environ,PYTHONPATH=os.getcwd()))
        line=r.stdout.strip().splitlines()[-1] if r.stdout.strip() else "ERR "+r.stderr[-200:]; status=line.split()[0]
    except subprocess.TimeoutExpired: line,status="TIMEOUT","TIMEOUT"
    rec={"case":ci,"pairs":c["pairs"],"budget":budget,"status":status,"line":line[:200],"sec":round(time.time()-t0,1)}
    with lock: LOG.write(json.dumps(rec)+"\n"); LOG.flush()
    return rec
g=run(ids[0],138)                      # gate: budget 138 must be SAT (the 138 itself)
if g["status"]!="SAT": sys.exit("gate failed: "+g["line"])
with ThreadPoolExecutor(WORKERS) as ex: list(ex.map(lambda ci: run(ci,137), ids))
open("PILOT_DONE","w").write(time.strftime("%Y-%m-%d %H:%M"))
