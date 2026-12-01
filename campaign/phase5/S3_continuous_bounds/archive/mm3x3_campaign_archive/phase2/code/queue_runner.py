import json, os, sys, time, subprocess
Q="queue.json"; ST="queue_status.json"
def load():
    for _ in range(50):
        try: return json.load(open(Q))
        except Exception: time.sleep(0.2)
def save(q):
    json.dump(q, open(Q+".tmp","w"), indent=1); os.replace(Q+".tmp", Q)
while True:
    if os.path.exists("QUEUE_STOP"): break
    q=load(); job=next((j for j in q if not j.get("done") and not j.get("running")), None)
    if job is None: time.sleep(60); continue
    job["running"]=True; job["started"]=time.strftime("%Y-%m-%d %H:%M"); save(q)
    out=open(os.path.join(job["cwd"], f"queue_{job['name']}.out"),"a")
    t0=time.time()
    try: rc=subprocess.run(job["cmd"], cwd=job["cwd"], stdout=out, stderr=subprocess.STDOUT, env=dict(os.environ, PYTHONPATH=job["cwd"], **job.get("env", {}))).returncode
    except Exception as e: rc=repr(e)
    q=load(); j=next(j for j in q if j["name"]==job["name"]); j.update(done=True, running=False, rc=rc, finished=time.strftime("%Y-%m-%d %H:%M"), hours=round((time.time()-t0)/3600,2)); save(q)
open("QUEUE_DONE","w").write(time.strftime("%Y-%m-%d %H:%M"))
