"""One exact mod-p rebuild of the 138 (gfplns encoding, unchanged): free the given products, ask support <= budget.
  python m4p5worker.py P "0,2,5,9" 137      -> one JSON line"""
import sys, json, time
import gfplns_sb as gfplns
p = int(sys.argv[1]); idx = sorted(int(x) for x in sys.argv[2].split(",")); budget = int(sys.argv[3])
S = gfplns.loadp(f"ours138_mod{p}.txt", p)
assert gfplns.validp(S, p) and gfplns.sup(S) == 138
fixed = [S[i] for i in range(23) if i not in idx]
t0 = time.time()
new = gfplns.solve(p, fixed, len(idx), budget - gfplns.sup(fixed))
rec = {"p": p, "set": idx, "budget": budget, "sec": round(time.time() - t0, 2)}
if new is None:
    rec["status"] = "UNSAT"
else:
    T = list(S)
    for k, i in enumerate(idx):
        T[i] = new[k]
    fn = f"m4p{p}_s{gfplns.sup(T)}_{'-'.join(map(str, idx))}.txt"
    open(fn, "w").write("23\n" + "".join(" ".join(str(v if v <= p // 2 else v - p) for v in t) + "\n" for t in T))
    rec.update(status="SAT", support=gfplns.sup(T), valid=gfplns.validp(T, p), file=fn)
print(json.dumps(rec))
