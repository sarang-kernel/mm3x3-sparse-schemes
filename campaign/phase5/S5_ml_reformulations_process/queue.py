"""queue.py -- run slice drivers one after another (exactly one core in use), each with its own wall cap."""
import os, sys, time, json, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s5lib
jobs = json.load(open(sys.argv[1]))
st = os.path.join(s5lib.BASE, "queue_status.json")
for name, script, wall in jobs:
    t0 = time.time()
    json.dump({"running": name, "since": t0, "done": [j[0] for j in jobs[:jobs.index([name, script, wall])]]}, open(st, "w"))
    logf = open(os.path.join(s5lib.BASE, "queue_%s.log" % name), "w")
    p = subprocess.Popen([sys.executable, os.path.join(s5lib.BASE, script)], stdout=logf, stderr=subprocess.STDOUT, cwd=s5lib.BASE)
    try:
        p.wait(timeout=wall)
        status = "finished"
    except subprocess.TimeoutExpired:
        s5lib.kill(p); status = "killed_wall"
    with open(os.path.join(s5lib.BASE, "queue_done.jsonl"), "a") as fh:
        fh.write(json.dumps({"name": name, "status": status, "seconds": round(time.time() - t0, 1)}) + "\n")
json.dump({"running": None, "done": [j[0] for j in jobs]}, open(st, "w"))
