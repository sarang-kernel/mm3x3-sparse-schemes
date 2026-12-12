
import json, os, sys, collections
C = sys.argv[1]
sys.path.insert(0, os.path.join(C, "phase21_cert")); sys.path.insert(0, os.path.join(C, "phase20_strata"))
import summarize21 as S21
S20 = S21.S20
names = ["E21_H", "E21_P20"] + [b for s in (42, 41, 40, 39) for b in S21.BULK[s]]
J = S21.joined(os.path.join(C, "phase21_cores"), os.path.join(C, "phase21_cert", "cert"), names)
m = S21.load(os.path.join(C, "phase21_cert", "sets21", "manifest21.json"))
c = collections.Counter()
for name, (hp, d) in J.items():
    for F, x in d.items():
        if m["roles"].get(S21.key(F)) in S21.CONTROL_ROLES or x["status"] != "UNSAT":
            continue
        r = x["row"]
        nc = len(r.get("cores_list") or []); k = r.get("cores") or 0
        ceg = "cegar" in S20.classes_of(r)
        c[("cores_list>0" if nc else "cores_list=0", "cores>0" if k else "cores=0", "cegar" if ceg else "-")] += 1
print(json.dumps({"|".join(k): v for k, v in sorted(c.items())}))
