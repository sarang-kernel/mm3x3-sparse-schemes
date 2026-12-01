"""Run the rung ladder for one prime sequentially: python gladder.py <run_dir> <p> <B1,B2,...> [refine_s] [leaf_s] [cap_h]
Stops climbing when a rung does not end UNSAT."""
import sys, os, json, subprocess
run_dir, p, Bs = sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3].split(",")]
rest = sys.argv[4:]
HERE = os.path.dirname(os.path.abspath(__file__))
for B in Bs:
    subprocess.run([sys.executable, os.path.join(HERE, "grung.py"), run_dir, p, str(B)] + rest)
    st = json.load(open(os.path.join(run_dir, "rungs", f"rung_p{p}_B{B}.json")))
    with open(os.path.join(run_dir, "ladder.log"), "a") as f: f.write(json.dumps({"p": p, "B": B, "final": st["final"], "elapsed_s": st["elapsed_s"], "n_cubes": st["n_cubes"], "counts": st["counts"]}) + "\n")
    if st["final"] != "UNSAT": break
