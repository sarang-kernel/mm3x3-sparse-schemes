
import os, sys, time, subprocess
HERE=r"C:\Users\saran\Documents\Development\mm3x3-sparse-schemes\campaign\phase11_methods\track3e"
ql=os.path.join(HERE,'out','queue.log')
while True:
    try:
        if 'queue finished' in open(ql,encoding='utf-8').read(): break
    except FileNotFoundError: pass
    time.sleep(30)
subprocess.run([sys.executable,'-u',os.path.join(HERE,'t3queue.py'),'T29.c2','T30.c2'],cwd=HERE)
