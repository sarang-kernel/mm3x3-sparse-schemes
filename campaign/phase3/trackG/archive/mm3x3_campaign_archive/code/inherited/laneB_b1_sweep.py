"""B1(a): single-sided GL3(F3) sweep over the sandwich orbit; report support distribution and minima."""
import sys, numpy as np, t3
from collections import Counter
p = 3; G = list(t3.gl3_modp(p)); I = np.eye(3, dtype=np.int64); inv = lambda M: t3.inv_modp(M, p)
print("GL3(F3) size", len(G))
for path in sys.argv[1:]:
    U, V, W = t3.load_txt(path); assert t3.valid_modp(U, V, W, p)
    base = t3.support(U % p, V % p, W % p); print(f"== {path}: support {base}")
    for side in "PQR":
        hist = Counter(); best = (10**9, None)
        for g in G:
            P, Q, R = (g, I, I) if side == "P" else (I, g, I) if side == "Q" else (I, I, g)
            U2, V2, W2 = t3.sandwich(U, V, W, P, Q, R, inv)
            s = t3.support(U2 % p, V2 % p, W2 % p); hist[s] += 1
            if s < best[0]: best = (s, g.copy())
        low = sorted(hist.items())[:6]
        print(f"  side {side}: min {best[0]}  lowest supports {low}")
        if best[0] < base:
            print("  !!! sparser point found:\n", best[1])
