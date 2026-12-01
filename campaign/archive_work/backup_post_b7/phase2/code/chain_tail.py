import subprocess, sys, json, os, shutil, time
for start,F,k,h in [("start_addtlone_F5_s186.txt","5","3","3"),("start_zfzt_F11_s201.txt","11","3","3")]:
    tag=f"{start[:-4]}_k{k}"
    if os.path.exists(f"status_{tag}.json"): continue
    if os.path.exists("log.jsonl"): os.remove("log.jsonl")
    subprocess.run([sys.executable,"symdescent2.py",start,F,k,h,"6"],stdout=open(f"driver_{tag}.out","w"),stderr=subprocess.STDOUT)
    shutil.copy("status.json",f"status_{tag}.json"); shutil.copy("log.jsonl",f"log_{tag}.jsonl")
open("TAIL_DONE","w").write(time.strftime("%Y-%m-%d %H:%M"))
