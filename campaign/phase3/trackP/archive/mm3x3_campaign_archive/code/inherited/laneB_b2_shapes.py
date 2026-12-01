"""B2: shape histograms, hit counts, cancellation spectrum, needed-cell coverage."""
import sys, numpy as np, t3, itertools
from collections import Counter
for path in sys.argv[1:]:
    if path.endswith(".json"): U, V, W = t3.load_json(path)
    else: U, V, W = t3.load_txt(path)
    n = len(U); shapes = [(int(np.count_nonzero(U[t])), int(np.count_nonzero(V[t])), int(np.count_nonzero(W[t]))) for t in range(n)]
    hits = sum(a*b*c for a, b, c in shapes)
    # per-cell multiplicity
    mult = Counter(); needed_cov = Counter()
    for t in range(n):
        for i in np.nonzero(U[t])[0]:
            for j in np.nonzero(V[t])[0]:
                for k in np.nonzero(W[t])[0]:
                    mult[(i, j, k)] += 1
                    if t3.TGT[i, j, k]: needed_cov[(i, j, k)] += 1
    unw = Counter(m for c, m in mult.items() if not t3.TGT[c])
    print(f"== {path}: support {t3.support(U,V,W)}, hits {hits}")
    print("  shape histogram (|u|,|v|,|w|):", sorted(Counter(shapes).items(), key=lambda x: -x[1]))
    print("  sum-of-sizes histogram:", sorted(Counter(sum(s) for s in shapes).items()))
    print("  per-slot:", [sum(s) for s in shapes])
    print("  needed cells covered by (#slots):", sorted(Counter(needed_cov.values()).items()), "| cells covered:", len(needed_cov))
    print("  unwanted cell multiplicities:", sorted(unw.items()))
    nd = Counter(sum(1 for i in np.nonzero(U[t])[0] for j in np.nonzero(V[t])[0] for k in np.nonzero(W[t])[0] if t3.TGT[i,j,k]) for t in range(n))
    print("  needed cells per slot histogram:", sorted(nd.items()))
