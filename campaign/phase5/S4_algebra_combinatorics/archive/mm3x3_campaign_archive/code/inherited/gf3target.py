"""Exhaustive exact check (mod 3): free the 3 self-mirror products of the 138 plus every choice of k mirrored pairs;
can the freed products be rebuilt with total support <= 137?  Usage: python3 gf3target.py k budget"""
import sys, itertools, time, gf3lns as G
S = G.load3("ours138_mod3.txt"); pi = list(map(int, open("pi.txt").read().split()))
k, budget = int(sys.argv[1]), int(sys.argv[2])
selfm = [t for t in range(23) if pi[t] == t]; pairs = sorted({tuple(sorted((t, pi[t]))) for t in range(23) if pi[t] != t})
t0 = time.time(); n = sat = 0
for ch in itertools.combinations(pairs, k):
    idx = sorted(set(selfm) | {x for p in ch for x in p}); fixed = [S[i] for i in range(23) if i not in idx]
    new = G.solve(fixed, len(idx), budget - G.sup(fixed)); n += 1
    if new is not None:
        T = fixed + new; assert G.valid3(T); sat += 1
        print(f"SAT {ch}: support {G.sup(T)}", flush=True)
        open(f"gf3target_s{G.sup(T)}_{n}.txt", "w").write("23\n" + "".join(" ".join(str(v if v < 2 else -1) for v in t) + "\n" for t in T))
    print(f"[{time.time()-t0:.0f}s] {n} done (pairs {ch}): {'SAT' if new else 'UNSAT'}", flush=True)
print(f"finished: k={k}, {n} neighbourhoods of {len(selfm)+2*k} products, budget {budget}: {sat} SAT")
