import subprocess, sys, os
HERE=os.path.dirname(os.path.abspath(__file__)); P10=os.path.dirname(HERE)
for nm in sys.argv[1:]:
    subprocess.run([sys.executable, os.path.join(P10,"qpattern_rebuild.py"), os.path.join(HERE,nm+".txt"), os.path.join(HERE,nm+"_k3_b138_sample.jsonl"), "3", "138", "3", "20", "11", "1"])
