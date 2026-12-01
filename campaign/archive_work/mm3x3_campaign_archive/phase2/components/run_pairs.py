import subprocess, json, sys, os, time
from concurrent.futures import ThreadPoolExecutor
jobs=json.load(open("jobs.json")); CAP=sys.argv[1]; STEPS=sys.argv[2]
def run(j):
    name,s,t=j; t0=time.time()
    r=subprocess.run(["capwalk.exe",s,t,"out/"+name,"1",STEPS,"3.0","0.5","4","0.02"],capture_output=True,text=True,env=dict(os.environ,CAP=CAP))
    open(f"out/{name}_cap{CAP}.log","w").write(r.stdout); return name
os.makedirs("out",exist_ok=True)
with ThreadPoolExecutor(6) as ex: list(ex.map(run,jobs))
open(f"DONE_cap{CAP}","w").write(time.strftime("%Y-%m-%d %H:%M"))
