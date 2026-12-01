import subprocess, sys, os
HERE=os.path.dirname(os.path.abspath(__file__)); P10=os.path.dirname(HERE)
for pp in sys.argv[1:]:
    subprocess.run([sys.executable, os.path.join(P10,"descent2.py"), os.path.join(P10,"states","HKS_den1_p"+pp,"dump.txt"), "1",
                    os.path.join(HERE,"d2_HKS_p"+pp+".jsonl"), os.path.join(HERE,"special_idx_p"+pp+".json"), "3", "30"])
