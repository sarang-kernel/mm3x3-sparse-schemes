"""#43 scored stage re-run: flipgf3 with the BO-best configuration from Smirnov and cbh, stepsB chosen so each seed FINISHES inside
the wall (flipgf3 writes its best state only on completion).  2 starts x 2 seeds x 1.2M steps, save <= 138.  Budget 12 min."""
import os, sys, time, json, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s5lib
OUT = os.path.join(s5lib.BASE, "runs_43s"); os.makedirs(OUT, exist_ok=True)
EXE = os.path.join(s5lib.BIN, "flipgf3.exe"); t0 = time.time()
xb = json.load(open(os.path.join(s5lib.BASE, "runs_43", "summary.json")))["best_config"]
res = []
for name, sf in (("smirnov", s5lib.ALLOWED["smirnov"]), ("cbh", os.path.join(s5lib.BASE, "runs_43", "start_cbh.txt"))):
    for seed in (21, 22):
        d = os.path.join(OUT, name); os.makedirs(d, exist_ok=True)
        try:
            r = subprocess.run([EXE, sf, d, str(seed), str(seed), "23", "0", "1200000", "%.3f" % xb[0], "%.3f" % xb[1], "%.4f" % xb[2], str(int(xb[3])), "138"], capture_output=True, text=True, timeout=170)
            tail = [l for l in r.stdout.splitlines() if "best support" in l]
            res.append({"start": name, "seed": seed, "tail": tail[-1:] , "finished": True})
        except subprocess.TimeoutExpired as e:
            res.append({"start": name, "seed": seed, "finished": False})
        json.dump({"config": xb, "runs": res, "files": s5lib.scan_outputs(OUT), "seconds": time.time() - t0}, open(os.path.join(OUT, "summary.json"), "w"), indent=1)
