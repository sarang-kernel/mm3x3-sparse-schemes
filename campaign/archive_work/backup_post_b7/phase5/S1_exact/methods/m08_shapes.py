"""Method 8: decision-diagram style enumeration of factor-pattern SHAPE multisets (|u|,|v|,|w|) for 23 products with
total support <= BUDGET, filtered by necessary counting conditions, and method 65's structural check.
A ZDD over the shape alphabet is equivalent to the DP below (states = (products placed, support used, cells covered
lower bound)); we count/enumerate shape multisets, which is all that a pattern-level decision diagram can give -
no coefficient values, hence no scheme.  usage: python m08_shapes.py BUDGET OUT"""
import os, sys, json, itertools, time
from functools import lru_cache
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import common

def main():
    budget, out = int(sys.argv[1]), sys.argv[2]; os.makedirs(out, exist_ok=True); t0 = time.time()
    shapes = [(a, b, c) for a in range(1, 10) for b in range(1, 10) for c in range(1, 10)]
    shapes.sort()
    # necessary condition 1: the 27 target cells must each be hit by an odd number of products' cells; a product with
    # shape (a,b,c) hits a*b*c cells, so sum_t a_t b_t c_t >= 27 (mod-2 counting: each target cell odd, each non-target
    # even; total hits >= 27).  Necessary condition 2: inside a box U x V x W every target cell is determined by any
    # two of its indices (k = 3*(j%3)+i//3, etc.), so a product of shape (a,b,c) meets at most min(ab, bc, ca) target
    # cells, and sum_t min(a_t b_t, b_t c_t, a_t c_t) >= 27.
    N = 23
    shapes = [(a, b, c) for a in range(1, 10) for b in range(a, 10) for c in range(b, 10)]   # shape up to slot permutation
    def count(B):
        # layered DP over shapes; state (left, sup, need_match, need_cells) -> number of multisets
        layer = {(N, 0, 27, 27): 1}
        for (a, b, c) in shapes:
            s = a + b + c; mn = min(a * b, b * c, a * c); cl = a * b * c; new = {}   # target cells in a box: each (i,j) fixes k, etc.
            for (left, sup, nm, nc), cnt in layer.items():
                k = 0
                while k <= left and sup + k * s <= B:
                    key = (left - k, sup + k * s, max(0, nm - k * mn), max(0, nc - k * cl))
                    new[key] = new.get(key, 0) + cnt; k += 1
            layer = new
        return sum(cnt for (left, sup, nm, nc), cnt in layer.items() if left == 0 and nm == 0 and nc == 0)
    res = {}
    for B in (budget, budget - 1):
        res[f"shape_multisets_support_le_{B}"] = count(B)
    # method 65 structural check: enumerate all rank-1 {0,1}-tensors u x v x w whose support lies inside supp(T)
    T = common.TGT; cells = {k for k, v in T.items() if v}
    maxsub = 0
    for I in range(1, 4):   # by symmetry a u-index set of size >= 2 already fails; check sizes 1..3 exhaustively
        for U in itertools.combinations(range(9), I):
            for J in range(1, 4):
                for V in itertools.combinations(range(9), J):
                    if not all((i, j) in {(ii, jj) for (ii, jj, kk) in cells} for i in U for j in V): continue
                    Ks = [k for k in range(9) if all((i, j, k) in cells for i in U for j in V)]
                    if Ks: maxsub = max(maxsub, I * J * len(Ks))
    res["largest_rank1_subtensor_of_T_cells"] = maxsub
    res["elapsed"] = time.time() - t0
    json.dump(res, open(os.path.join(out, "result.json"), "w"), indent=1); print(json.dumps(res))

if __name__ == "__main__": main()
