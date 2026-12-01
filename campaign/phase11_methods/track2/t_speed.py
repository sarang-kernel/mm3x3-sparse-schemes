
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cpsat_rebuild import *
R=load_R()
trip=[[7, 8, 21],[3, 9, 15],[6, 13, 16],[5, 12, 19],[5, 6, 11],[0, 7, 9]]
for obj,lin in [(False,None),(False,2),(True,2)]:
    t0=time.time(); st=[]
    for fr in trip:
        pats, s_, fsup, sec = admissible(R, fr, 137, maxsol=1, objective=obj, lin=lin); st.append((s_,sec))
    print(obj, lin, round(time.time()-t0,1), st)
