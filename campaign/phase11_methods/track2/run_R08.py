
import subprocess, sys, os
PY=sys.executable
for args in [["drive","k3b137","out/logs/R08_k3b137.jsonl"],["drive","k3b138new","out/logs/R08_k3b138new.jsonl","120","1"],["drive","k4b137","out/logs/R08_k4b137.jsonl","400","1"]]:
    subprocess.run([PY,"track2/cpsat_rebuild.py"]+args)
open("out/logs/R08_done.txt","w").write("done")
