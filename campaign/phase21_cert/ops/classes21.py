
import json, os, sys, collections
C = sys.argv[1]; OUT = sys.argv[2]
sys.path.insert(0, os.path.join(C, "phase21_cert")); sys.path.insert(0, os.path.join(C, "phase20_strata"))
import summarize21 as S21
S20 = S21.S20
man16, canon, q3, snapsha, s_of = S20.ctx(os.path.join(C, "phase16_r6"))
names = ["E21_H", "E21_P20"] + [b for s in (42, 41, 40, 39) for b in S21.BULK[s]]
J = S21.joined(os.path.join(C, "phase21_cores"), os.path.join(C, "phase21_cert", "cert"), names)
m = S21.load(os.path.join(C, "phase21_cert", "sets21", "manifest21.json"))
roles = m["roles"]
tally = collections.Counter(); ex = collections.defaultdict(list)
for name, (hp, d) in J.items():
    for F, x in d.items():
        if roles.get(S21.key(F)) in S21.CONTROL_ROLES or x["status"] not in S21.REFUTED:
            continue
        s = s_of(canon(F)); cls = S20.classes_of(x["row"]) or ["neither"]
        k = (s, x["status"], "+".join(cls), name == "E21_P20")
        tally[k] += 1
        if "cegar" in cls and len(ex[s]) < 5:
            ex[s].append(dict(freed=list(F), block=name, status=x["status"], cegar_s=x["row"].get("cegar_s")))
out = dict(rows=[dict(s=k[0], status=k[1], cls=k[2], e21_p20=k[3], n=v) for k, v in sorted(tally.items())], examples=ex)
json.dump(out, open(OUT, "w"), indent=1)
by = collections.Counter()
for k, v in tally.items():
    by[(k[0], k[2])] += v
print(json.dumps({f"{a}:{b}": v for (a, b), v in sorted(by.items())}))
