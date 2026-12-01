"""MAP-Elites over core classes (idea 5). python mapelites.py HOURS WORKERS  (see PREREG.md)
Cell = perfect-pairing core class (canonical under the 1296 group) or, for non-perfect schemes, the cell-multiplicity profile.
Elite = lowest-support valid rank-23 mod-3 scheme in that cell. Parents are drawn UNIFORMLY over cells."""
import os, sys, json, time, random, shutil, subprocess, threading, glob, re
from concurrent.futures import ThreadPoolExecutor
import classify_cores as CC
HOURS, WORKERS = float(sys.argv[1]), int(sys.argv[2]); DEADLINE = time.time() + HOURS * 3600
STEPS, T0, T1, PPLUS, L = 300000, 1.0, 0.3, 0.003, 30
lock = threading.Lock(); os.makedirs("elites", exist_ok=True)
def key(fp):
    r = CC.classify(fp)
    return (("P:" + repr(r["core_class"])) if r["perfect_pairing"] else ("N:" + repr(sorted(r["cell_multiplicity"].items())))), r["support"]
arch = json.load(open("archive.json")) if os.path.exists("archive.json") else {}
state = {"started": time.time(), "deadline": DEADLINE, "mutations": 0, "insertions": 0, "improvements": 0, "stopped_because": None}
def save_state():
    state["cells"] = len(arch); state["best_by_cell"] = sorted((v["support"], v["tag"]) for v in arch.values())[:40]
    for _ in range(50):
        try:
            json.dump(arch, open("archive.json.tmp", "w")); os.replace("archive.json.tmp", "archive.json")
            json.dump(state, open("status.json.tmp", "w")); os.replace("status.json.tmp", "status.json"); return
        except PermissionError: time.sleep(0.1)
def offer(fp, origin, log):
    k, sup = key(fp)
    with lock:
        cur = arch.get(k)
        if cur is None or sup < cur["support"]:
            tag = cur["tag"] if cur else f"cell{len(arch):04d}"
            dst = os.path.join("elites", f"{tag}_s{sup}.txt"); shutil.copy(fp, dst)
            arch[k] = {"support": sup, "file": dst, "tag": tag, "origin": origin}
            state["insertions"] += 1; state["improvements"] += (cur is not None)
            log.write(json.dumps({"t": round(time.time() - state["started"]), "cell": tag, "new_cell": cur is None,
                                  "from": cur["support"] if cur else None, "to": sup, "origin": origin}) + "\n"); log.flush()
            if sup <= 137: state["stopped_because"] = f"support {sup} in {tag} ({dst})"
def mutate(wid, log):
    rng = random.Random(wid * 1000003 + int(time.time()))
    wd = f"work{wid}"; os.makedirs(wd, exist_ok=True)
    while time.time() < DEADLINE and not state["stopped_because"] and not os.path.exists("STOP"):
        with lock: cells = list(arch.items())
        k, parent = rng.choice(cells); seed = rng.randrange(1, 10**8)
        for f in glob.glob(os.path.join(wd, "*.txt")): os.remove(f)
        r = subprocess.run(["flipgf3.exe", parent["file"], wd, str(seed), str(seed), "23", "0", str(STEPS), str(T0), str(T1), str(PPLUS), str(L), "999"],
                           capture_output=True, text=True, env=dict(os.environ, GAUGE_EVERY="20000", SAVEFINAL="1"))
        if "BUG" in r.stdout:
            with lock: state["stopped_because"] = f"walker BUG: {r.stdout[-200:]}"; save_state()
            return
        for f in glob.glob(os.path.join(wd, "RANK*.txt")):
            dst = os.path.join("elites", "RANKHIT_" + os.path.basename(f)); shutil.copy(f, dst)
            with lock: state["stopped_because"] = f"rank < 23 file {dst}"
        for f in glob.glob(os.path.join(wd, "*_r23_*.txt")): offer(f, parent["tag"], log)
        with lock: state["mutations"] += 1; save_state()
def main():
    log = open("log.jsonl", "a")
    if not arch:
        for f in sorted(glob.glob("seeds/*.txt")): offer(f, "seed", log)
    for f in sorted(glob.glob("seeds2/*.txt")): offer(f, "hks_seed", log)
    save_state()
    with ThreadPoolExecutor(WORKERS) as ex: list(ex.map(lambda w: mutate(w, log), range(WORKERS)))
    if not state["stopped_because"]: state["stopped_because"] = "deadline" if time.time() >= DEADLINE else "STOP file"
    save_state()
if __name__ == "__main__": main()
