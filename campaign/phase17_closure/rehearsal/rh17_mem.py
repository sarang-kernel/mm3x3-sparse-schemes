"""rh17_mem.py -- samples, every 30 s, the summed resident memory of the process tree of the shard of a rehearsal
question (command line 'r14c.py run .../QNAME ...') and writes the peak as JSON when no such process is left."""
import json, os, subprocess, sys, time
q, outp = sys.argv[1], sys.argv[2]
peak, peak_at, seen, t0 = 0, None, False, time.time()
while True:
    ps = subprocess.run(["ps", "-u", str(os.getuid()), "-o", "pid=,ppid=,rss=,args="], capture_output=True, text=True).stdout.splitlines()
    rows = []
    for l in ps:
        p = l.split(None, 3)
        if len(p) >= 3:
            rows.append((int(p[0]), int(p[1]), int(p[2]), p[3] if len(p) > 3 else ""))
    roots = {pid for pid, pp, rss, a in rows if "r14c.py run " in a and ("/" + q + " ") in a}
    kids = {}
    for pid, pp, rss, a in rows:
        kids.setdefault(pp, []).append(pid)
    tree, stack = set(), list(roots)
    while stack:
        x = stack.pop()
        if x not in tree:
            tree.add(x); stack += kids.get(x, [])
    rss = sum(r for pid, pp, r, a in rows if pid in tree)
    if roots:
        seen = True
        if rss > peak:
            peak, peak_at = rss, round(time.time() - t0)
    elif seen or time.time() - t0 > 600:
        break
    time.sleep(30)
os.makedirs(os.path.dirname(outp), exist_ok=True)
json.dump(dict(question=q, peak_rss_gib=round(peak / 1048576, 3), peak_at_s=peak_at, sampled_every_s=30), open(outp, "w"))
print(json.dumps(dict(question=q, peak_rss_gib=round(peak / 1048576, 3))))
