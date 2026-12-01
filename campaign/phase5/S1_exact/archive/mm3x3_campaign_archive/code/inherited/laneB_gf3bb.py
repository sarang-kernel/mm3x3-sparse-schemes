"""Backbone-guided exact check: free the 3 self-mirror products + the given mirrored pairs; budget 137 (mod 3)."""
import sys, time, gf3lns as G
S = G.load3("ours138_mod3.txt"); pi = list(map(int, open("pi.txt").read().split()))
selfm = [t for t in range(23) if pi[t] == t]
pairs = [tuple(sorted((int(a), int(b)))) for a, b in (p.split(",") for p in sys.argv[2].split(";"))]; budget = int(sys.argv[1])
idx = sorted(set(selfm) | {x for p in pairs for x in p}); fixed = [S[i] for i in range(23) if i not in idx]
t0 = time.time(); print(f"freeing {idx} ({len(idx)} products), budget for them: {budget - G.sup(fixed)}", flush=True)
new = G.solve(fixed, len(idx), budget - G.sup(fixed))
if new is None: print(f"UNSAT in {time.time()-t0:.0f}s")
else:
    T = fixed + new; assert G.valid3(T); print(f"SAT support {G.sup(T)} in {time.time()-t0:.0f}s"); open(f"gf3bb_s{G.sup(T)}.txt","w").write("23\n" + "".join(" ".join(str(v if v < 2 else -1) for v in t) + "\n" for t in T))
