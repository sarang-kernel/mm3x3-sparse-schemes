
import os, json, time, subprocess, sys, psutil
def lrat_monitor(RB, env, hours=6.0, poll=300, total=3066):
    res = os.path.join(RB, "results", "m5mod5.jsonl"); mlog = os.path.join(RB, "monitor_11nov.jsonl")
    def count():
        return sum(1 for l in open(res, encoding="utf-8") if l.strip())
    def alive():
        n = 0
        for p in psutil.process_iter(['name', 'cmdline']):
            try:
                nm = (p.info['name'] or '').lower(); cl = ' '.join(p.info['cmdline'] or [])
                if 'cadical' in nm or ('python' in nm and ('rebuild_cert.py' in cl or 'run_queue.py' in cl)): n += 1
            except Exception: pass
        return n
    t0 = time.time(); c0 = count(); restarts = 0; last_change = time.time(); last = c0
    while time.time() - t0 < hours * 3600:
        time.sleep(poll)
        c = count(); a = alive()
        if c != last: last_change = time.time(); last = c
        rec = dict(t=time.strftime("%Y-%m-%d %H:%M:%S"), done=c, procs=a, cpu=psutil.cpu_percent(interval=1))
        if c >= total:
            rec["event"] = "complete"; open(mlog, "a").write(json.dumps(rec) + "\n"); break
        if a == 0 and not os.path.exists(os.path.join(RB, "STOP")):
            lg = os.path.join(RB, "queue_resume_11nov_r%d.out" % (restarts + 1))
            subprocess.Popen([sys.executable, "run_queue.py", "5"], cwd=RB, env=env, stdout=open(lg, "w"), stderr=subprocess.STDOUT,
                             creationflags=0x00000008 | 0x00000200)
            restarts += 1; rec["event"] = "relaunched"
        open(mlog, "a").write(json.dumps(rec) + "\n")
    c = count()
    return dict(start=c0, end=c, gained=c - c0, hours=round((time.time() - t0) / 3600, 2), restarts=restarts,
                rate_per_h=round((c - c0) / max(1e-9, (time.time() - t0) / 3600), 1), remaining=total - c)
