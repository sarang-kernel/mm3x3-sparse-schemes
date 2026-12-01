import subprocess, sys, os
HERE=os.path.dirname(os.path.abspath(__file__)); P10=os.path.dirname(HERE)
for nm in sys.argv[1:]:
    subprocess.run([sys.executable, os.path.join(P10,"qpattern_rebuild.py"), os.path.join(HERE,nm+".txt"), os.path.join(HERE,nm+"_k2_rank22.jsonl"), "2", "999", "2", "0", "1", "1", "1"])
