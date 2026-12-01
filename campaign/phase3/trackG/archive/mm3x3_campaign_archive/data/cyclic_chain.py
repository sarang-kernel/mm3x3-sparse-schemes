import subprocess, sys, json, os, shutil, time
runs=[("start_addtlthree_F2_s147.txt","2","4","6"),("start_twofix_F2_s150.txt","2","3","3"),("start_lad_F5_s153.txt","5","3","3"),
      ("start_twofix_F2_s150.txt","2","4","5"),("start_lad_F5_s153.txt","5","4","5"),("start_addtlone_F5_s186.txt","5","3","3"),("start_zfzt_F11_s201.txt","11","3","3")]
for start,F,k,h in runs:
    if os.path.exists("STOPALL"): break
    tag=f"{start[:-4]}_k{k}"
    for f in ("log.jsonl","status.json"):
        if os.path.exists(f): os.replace(f, f"{tag}_prev_{f}") if False else None
    subprocess.run([sys.executable,"symdescent.py",start,F,k,h,"6"],stdout=open(f"driver_{tag}.out","w"),stderr=subprocess.STDOUT)
    shutil.copy("status.json",f"status_{tag}.json"); shutil.copy("log.jsonl",f"log_{tag}.jsonl")
    st=json.load(open("status.json"))
    if st["stopped_because"] and "reached" in st["stopped_because"]: break
    os.remove("log.jsonl")
open("CHAIN_DONE","w").write(time.strftime("%Y-%m-%d %H:%M"))
