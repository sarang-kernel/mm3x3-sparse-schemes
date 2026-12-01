
import sys, os, time, json
sys.path.insert(0, os.path.join(os.getcwd(), "track3a"))
import common as C
import pv_tools as PV, screen_states as SS
t=time.time(); S, idx = C.hks("r1"); print("load", round(time.time()-t,1), len(S), len(idx))
print("supports r1 head", [C.supp(S[i]) for i in (0,299,300,1000,3000,6687)])
S0, i0 = C.hks("r0"); print("supports r0", [C.supp(S0[i]) for i in (0,4521,4522,6687)])
for i in (300, 2000, 5000):
    s = S[i]
    t=time.time(); st, pairs, flips, merges = PV.special_analysis(s); a=time.time()-t
    t=time.time(); dg = PV.degeneration(s, st); b=time.time()-t
    t=time.time(); sols, why = SS.subpatterns(s, 138, 5); c=time.time()-t
    print(i, C.supp(s), "special", round(a,2), len(flips), len(merges), "degen", round(b,3), dg.get("vanish"), "sub", round(c,2), why)
