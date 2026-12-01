"""s5lib.py -- helpers for slice S5: scoreboard logging, detached launches, output scanning + verification."""
import os, json, time, subprocess, glob, sys
BASE = r"C:\Users\saran\Documents\mm3x3-sweeps\phase5\S5_ml_reformulations_process"
ARCH = os.path.join(BASE, "archive", "mm3x3_campaign_archive")
SCHEMES = os.path.join(ARCH, "data", "schemes")
BIN = os.path.join(BASE, "bin")
GCC = r"C:\Program Files\GNU Octave\Octave-10.3.0\mingw64\bin\gcc.exe"
SCOREBOARD = os.path.join(BASE, "scoreboard_S5.jsonl")
DETACHED = 0x00000008 | 0x00000200
# allowed starts (never anything from the 138's flip component)
ALLOWED = {"smirnov": os.path.join(SCHEMES, "smirnov.txt"),
           "laderman": os.path.join(SCHEMES, "laderman.txt"),
           "school": os.path.join(SCHEMES, "school.txt"),
           "laneA139": os.path.join(SCHEMES, "laneA_139.txt")}
FORBIDDEN_FILES = {"ours138_mod3.txt", "ours138_mod5.txt", "ours138_mod7.txt", "best138_solution.json", "ctrl138_f2.txt",
                   "new139_flip_of_138.txt", "ours139.txt", "ctrl139_f3.txt", "smirnov_aligned.txt", "pi.txt", "mirror_map.txt"}

def log_method(method, decision, gate, budget, best_result, points, seconds, notes, **extra):
    row = {"method": method, "decision": decision, "gate": gate, "budget": budget, "best_result": best_result,
           "points": points, "seconds": round(seconds, 1), "notes": notes, "ts": time.strftime("%Y-%m-%d %H:%M:%S")}
    row.update(extra)
    with open(SCOREBOARD, "a") as fh:
        fh.write(json.dumps(row) + "\n")
    return row

def launch(cmd, outdir, tag, env=None, cwd=None):
    """Detached launch; stdout/stderr -> outdir/tag.log; returns Popen."""
    os.makedirs(outdir, exist_ok=True)
    logf = open(os.path.join(outdir, tag + ".log"), "w")
    p = subprocess.Popen(cmd, stdout=logf, stderr=subprocess.STDOUT, creationflags=DETACHED, env=env, cwd=cwd or outdir)
    with open(os.path.join(outdir, tag + ".pid"), "w") as fh:
        fh.write(str(p.pid))
    return p

def kill(p):
    try:
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)
    except Exception:
        pass
    try:
        p.kill()
    except Exception:
        pass

def wait_wall(p, wall_s, poll=5.0):
    t0 = time.time()
    while time.time() - t0 < wall_s:
        if p.poll() is not None:
            return "finished", time.time() - t0
        time.sleep(poll)
    kill(p)
    return "killed_wall", time.time() - t0

def read_scheme_support(path):
    sup = 0; rank = 0
    with open(path) as fh:
        lines = [l for l in fh if l.strip()]
    rank = int(lines[0].split()[0])
    for l in lines[1:1 + rank]:
        sup += sum(1 for t in l.split() if t not in ("0", "0/1"))
    return rank, sup

def scan_outputs(outdir, pattern="*.txt"):
    """Return list of (rank, support, path) for every scheme-like file in outdir."""
    out = []
    for f in glob.glob(os.path.join(outdir, "**", pattern), recursive=True):
        try:
            r, s = read_scheme_support(f)
            out.append((r, s, f))
        except Exception:
            pass
    out.sort(key=lambda x: (x[0], x[1]))
    return out

def verify_file(path):
    sys.path.insert(0, BASE)
    import verify_s5
    return verify_s5.verify(path)
