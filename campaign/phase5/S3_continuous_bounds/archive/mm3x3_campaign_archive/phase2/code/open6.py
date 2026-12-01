"""03c: the 6 unresolved mod-5 five-product instances with a 6 h wall and no conflict limit."""
import os, sys, json, time, subprocess
from concurrent.futures import ThreadPoolExecutor
sets=json.load(open("open6.json")); env=dict(os.environ,PYTHONPATH=os.getcwd()); LOG=open("log_open6.jsonl","a")
def run(s):
    t0=time.time()
    try:
        r=subprocess.run([sys.executable,"m5pworker.py","5","ours138_mod5.txt",",".join(map(str,s)),"137","2000000000"],capture_output=True,text=True,timeout=21600,env=env)
        rec=json.loads(r.stdout.strip().splitlines()[-1])
    except subprocess.TimeoutExpired: rec={"set":s,"budget":137,"status":"TIMEOUT"}
    except Exception as e: rec={"set":s,"budget":137,"status":"ERR","err":repr(e)[:200]}
    rec["wall"]=round(time.time()-t0,1); LOG.write(json.dumps(rec)+"\n"); LOG.flush(); return rec
with ThreadPoolExecutor(6) as ex: list(ex.map(run,sets))
open("OPEN6_DONE","w").write(time.strftime("%Y-%m-%d %H:%M"))
