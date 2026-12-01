import psutil, subprocess, sys, os
try:
    psutil.Process(16504).wait()
except psutil.NoSuchProcess:
    pass
subprocess.run([sys.executable, "-u", os.path.join("track3a", "runq.py"), "T04.c5"])
