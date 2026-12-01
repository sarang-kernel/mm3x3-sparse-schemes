"""Detached process launcher + scoreboard logger for slice S2."""
import os, subprocess, json, time
ROOT = r"C:\Users\saran\Documents\mm3x3-sweeps\phase5\S2_metaheuristics_physics"
BIN = os.path.join(ROOT, "bin"); RUNS = os.path.join(ROOT, "runs")
MINGW = r"C:\Program Files\GNU Octave\Octave-10.3.0\mingw64\bin"
SCORE = os.path.join(ROOT, "scoreboard_S2.jsonl")
PYEXE = r"C:\Users\saran\<toolhome>\conda\envs\python\python.exe"

def launch(name, cmd, env_extra=None, cwd=None):
    d = os.path.join(RUNS, name); os.makedirs(d, exist_ok=True)
    env = dict(os.environ); env["PATH"] = MINGW + ";" + env["PATH"]
    if env_extra: env.update({k: str(v) for k, v in env_extra.items()})
    out = open(os.path.join(d, "stdout.log"), "a"); err = open(os.path.join(d, "stderr.log"), "a")
    p = subprocess.Popen(cmd, stdout=out, stderr=err, env=env, cwd=cwd or d, creationflags=0x208)
    json.dump({"pid": p.pid, "cmd": cmd, "env": env_extra, "t0": time.time()}, open(os.path.join(d, "proc.json"), "w"))
    return p.pid, d

def alive(pid):
    r = subprocess.run(["powershell", "-NoProfile", "-Command", f"(Get-Process -Id {pid} -ErrorAction SilentlyContinue) -ne $null"], capture_output=True, text=True)
    return "True" in r.stdout

def kill(pid):
    subprocess.run(["powershell", "-NoProfile", "-Command", f"Stop-Process -Id {pid} -Force -ErrorAction SilentlyContinue"], capture_output=True)

def log(rec):
    rec = dict(rec); rec.setdefault("ts", time.strftime("%Y-%m-%dT%H:%M:%S"))
    with open(SCORE, "a") as f: f.write(json.dumps(rec) + "\n")

def tail(name, n=5):
    p = os.path.join(RUNS, name, "stdout.log")
    if not os.path.exists(p): return []
    return open(p).read().splitlines()[-n:]
