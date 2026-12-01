import subprocess, sys, os, time
T3=r"C:\Users\saran\Documents\Development\mm3x3-sparse-schemes\campaign\phase11_methods\track3d"; SM=os.path.join(T3,"smoke")
jobs=[("flipcfg.py",c,"scored",25) for c in ["T41.c1","T41.c2","T42.c1","T43.c1","T45.c1","T48.c1","T49.c1","T49.c2"]]
jobs+=[("patcfg.py","T46.c1","control",60),("patcfg.py","T50.c1","control",60),("t47cfg.py","T47.c1","control",60),("t44cfg.py","T44.c1","scored",20),("patcfg.py","T46.c1","scored",25),("patcfg.py","T50.c1","scored",25),("t47cfg.py","T47.c1","scored",30)]
for scr,cid,mode,w in jobs:
    t0=time.time()
    r=subprocess.run([sys.executable,os.path.join(T3,scr),cid,mode,os.path.join(SM,cid+"_"+mode+".json"),str(w),"1"],capture_output=True,text=True)
    open(os.path.join(SM,"smoke.log"),"a").write("%s %s rc=%d %.1fs OUT=%s ERR=%s\n"%(cid,mode,r.returncode,time.time()-t0,r.stdout.strip()[-500:],r.stderr.strip()[-1500:]))
open(os.path.join(SM,"smoke.done"),"w").write("done")
