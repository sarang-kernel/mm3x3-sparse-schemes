"""Phase-2 cyclic cleanup: rerun TIMEOUT and unstarted instances of the four unfinished levels with a 3 h wall / 1e9-conflict limit.
Seeds log.jsonl from the chain's logs (UNSAT/SAT kept, TIMEOUT dropped) so only open instances run.  Per-level hour caps as pre-registered."""
import os, sys, json, shutil, subprocess, time
CH=r"C:\Users\saran\Documents\mm3x3-sweeps\cyclic"
levels=[("start_addtlthree_F2_s147.txt","2","4","4","log_start_addtlthree_F2_s147_k4.jsonl"),
        ("start_twofix_F2_s150.txt","2","4","8","log_start_twofix_F2_s150_k4.jsonl"),
        ("start_lad_F5_s153.txt","5","3","2","log_start_lad_F5_s153_k3.jsonl"),
        ("start_lad_F5_s153.txt","5","4","6","log_start_lad_F5_s153_k4.jsonl")]
env=dict(os.environ, CYC_LIMIT="1000000000", CYC_WALL="10800")
for start,F,k,hours,logname in levels:
    tag=f"{start[:-4]}_k{k}"
    if os.path.exists(f"status_{tag}.json"): continue
    src=os.path.join(CH,logname)
    if not os.path.exists(src): src=os.path.join(CH,"log.jsonl")   # 153 k4 still named log.jsonl if the chain was stopped mid-level
    kept=[l for l in open(src) if json.loads(l)["status"] in ("UNSAT","SAT")]
    open("log.jsonl","w").writelines(kept)
    subprocess.run([sys.executable,"symdescent2.py",start,F,k,hours,"6"],stdout=open(f"driver_{tag}.out","w"),stderr=subprocess.STDOUT,env=env)
    shutil.copy("status.json",f"status_{tag}.json"); shutil.copy("log.jsonl",f"log_{tag}.jsonl"); os.remove("log.jsonl")
open("CLEANUP_DONE","w").write(time.strftime("%Y-%m-%d %H:%M"))
