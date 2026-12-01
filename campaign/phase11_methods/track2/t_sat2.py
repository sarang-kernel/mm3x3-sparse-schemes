
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sat_rebuild import *
R=load_R()
slow=[[0, 1, 10, 21], [0, 1, 9, 18], [0, 1, 9, 19], [0, 1, 10, 20], [0, 1, 10, 18], [0, 1, 4, 22], [0, 1, 9, 10], [0, 1, 10, 19], [0, 1, 8, 10], [0, 1, 9, 20]]
res={}
for name,enc,red in [("cadical153",EncType.totalizer,False),("cadical153",EncType.totalizer,True),("glucose4",EncType.totalizer,True),("cadical153",EncType.seqcounter,True),("cadical153",EncType.kmtotalizer,True)]:
    t0=time.time(); st=[]
    for fr in slow:
        cl,y,fs=cnf_for(R, fr, 137, enc=enc, redundant=red)
        st.append(solve(cl,y,name=name) is None)
    res[f"{name}-{enc}-{red}"]=(round(time.time()-t0,1), all(st))
print(json.dumps(res))
