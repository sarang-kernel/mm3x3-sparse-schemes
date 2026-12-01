import json, os, subprocess, sys, time
T3=os.path.dirname(os.path.abspath(__file__)); st=os.path.join(T3,"out","queue_status.jsonl")
while True:
    if os.path.exists(st) and any(json.loads(l).get("event") in ("queue_done","stopped") for l in open(st)): break
    time.sleep(30)
subprocess.run([sys.executable, os.path.join(T3,"runq.py"), os.path.join(T3,"jobs2.json")])
