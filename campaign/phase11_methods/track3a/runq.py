"""runq.py -- runs configurations one after another (one core), each with a hard timeout of wall + 300 s, then verifies
every kept scheme with verify.py.  Usage: python runq.py ID [ID ...]"""
import json, os, subprocess, sys, time, glob
HERE = os.path.dirname(os.path.abspath(__file__)); WR = os.path.dirname(HERE)
sys.path.insert(0, HERE)
st_path = os.path.join(WR, "out", "runq_status.jsonl")
for mid in sys.argv[1:]:
    import importlib
    t0 = time.time()
    wall = int(json.loads(subprocess.run([sys.executable, "-c", "import sys,json;sys.path.insert(0,r'%s');import submethods as S;print(S.CONFIGS['%s']['wall'])" % (HERE, mid)], capture_output=True, text=True).stdout.strip().splitlines()[-1]))
    log = open(os.path.join(WR, "out", mid + ".stdout"), "w")
    p = subprocess.Popen([sys.executable, "-u", os.path.join(HERE, "submethods.py"), mid], stdout=log, stderr=subprocess.STDOUT, cwd=WR)
    try:
        rc = p.wait(timeout=wall + 300)
    except subprocess.TimeoutExpired:
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)
        rc = "killed"
    ver = []
    for f in sorted(glob.glob(os.path.join(WR, "schemes", mid + "_*.json"))):
        r = subprocess.run([sys.executable, os.path.join(WR, "verify.py"), f], capture_output=True, text=True)
        ver.append(json.loads(r.stdout.strip().splitlines()[-1]) if r.stdout.strip() else dict(file=f, error=r.stderr[-300:]))
    with open(st_path, "a") as fo:
        fo.write(json.dumps(dict(method_id=mid, rc=rc, wall=round(time.time() - t0, 1), verified=ver)) + "\n")
