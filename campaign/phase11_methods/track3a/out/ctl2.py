
import sys, os, json
sys.path.insert(0, "track3a")
import t09c4 as T
import common as C
S, _ = C.hks("p0")
res = {}
for lab, s in (("HKS_p0:5", S[5]), ("HKS_p0:0", S[0]), ("HKS_p0:20", S[20])):
    T.CTL_P = [(t, c) for t, r in enumerate(s) for c in range(27) if r[c]]
    q = T.qbar("ctl", 300, "full")
    c = T.certificate("ctl")
    res[lab] = dict(support=C.supp(s), moduli=q.get("moduli"), equations=q.get("equations"), qbar=q["status"], cert=c["status"],
                    F3=T.fp_decide(T.CTL_P, 3, 60)["status"])
T.rec(dict(step="control_feasible_collection_patterns", **res))
