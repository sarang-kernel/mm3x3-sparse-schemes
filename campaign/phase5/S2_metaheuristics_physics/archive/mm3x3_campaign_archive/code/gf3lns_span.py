"""Exact mod-3 neighbourhood solver (SAT).  Keep 23-m products of a scheme fixed (mod 3); ask whether the m freed
products can be rebuilt so that all 729 identities hold mod 3 with total support <= budget.
Encoding: coefficient = (a: value 1, b: value 2), never both.  Product u_i v_j w_k is nonzero iff all three are
nonzero; it equals 2 iff an odd number of the three are 2.  Each identity is a mod-3 counter (one-hot state machine)
over the freed products, started at the fixed products' contribution, ending at the target.
Usage as module: solve(fixed_terms, m, budget) -> list of m terms (tuples of 27 values in 0..2) or None."""
import sys, itertools, random, time
from pysat.solvers import Solver
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
import lns
TGT = lns.TGT
def load3(p):
    rows = [list(map(int, l.split())) for l in open(p).read().split("\n")[1:] if l.strip()]
    return [tuple(v % 3 for v in r) for r in rows]
def valid3(S): return all(sum(t[i] * t[9 + j] * t[18 + k] for t in S) % 3 == tg for (i, j, k), tg in TGT.items())
sup = lambda S: sum(1 for t in S for v in t if v)
def solve(fixed, m, budget, timeout_conflicts=None, want_cnf=None, spans=None):
    pool = IDPool(); C = []
    A = [[pool.id(("a", t, c)) for c in range(27)] for t in range(m)]
    B = [[pool.id(("b", t, c)) for c in range(27)] for t in range(m)]
    for t in range(m):
        for c in range(27): C.append([-A[t][c], -B[t][c]])
        for s in range(3): C.append([A[t][9 * s + c] for c in range(9)] + [B[t][9 * s + c] for c in range(9)])  # factor nonzero
    def nz(t, c):
        z = pool.id(("z", t, c)); C.extend([[-z, A[t][c], B[t][c]], [z, -A[t][c]], [z, -B[t][c]]]); return z
    Z = [[nz(t, c) for c in range(27)] for t in range(m)]
    # --- symmetry breaking (loss-free) ---------------------------------------------------------------
    # (1) rescaling (a*u, b*v, w/(ab)) leaves the product tensor and support unchanged: force the first nonzero
    #     entry of the U factor and of the V factor to be 1 (value-1 literal A), never 2 (literal B).
    for t in range(m):
        for off in (0, 9):
            for c in range(9):
                C.append([-B[t][off + c]] + [Z[t][off + c2] for c2 in range(c)])
    # (2) the freed products are an unordered multiset: sort them by the position of the first nonzero U entry.
    for t in range(m - 1):
        for c in range(9):
            for c1 in range(c):
                C.append([-Z[t][c]] + [Z[t][c2] for c2 in range(c)] + [-Z[t + 1][c1]] + [Z[t + 1][c2] for c2 in range(c1)])
    for (i, j, k), tg in TGT.items():
        const = sum(f[i] * f[9 + j] * f[18 + k] for f in fixed) % 3
        # state one-hot s[0..2] after each freed product
        st = [pool.id(("s", i, j, k, 0, r)) for r in range(3)]
        C.append([st[const]]); [C.append([-st[r]]) for r in range(3) if r != const]
        for t in range(m):
            zu, zv, zw = Z[t][i], Z[t][9 + j], Z[t][18 + k]
            bu, bv, bw = B[t][i], B[t][9 + j], B[t][18 + k]
            n = pool.id(("n", t, i, j, k))                       # product nonzero
            C.extend([[-n, zu], [-n, zv], [-n, zw], [n, -zu, -zv, -zw]])
            sg = pool.id(("g", t, i, j, k))                      # parity of 2s among the three
            for x, y, w in itertools.product([0, 1], repeat=3):
                lits = [bu if x else -bu, bv if y else -bv, bw if w else -bw]
                C.append([-l for l in lits] + ([sg] if (x + y + w) % 2 else [-sg]))
            p_ = pool.id(("p", t, i, j, k)); q_ = pool.id(("q", t, i, j, k))   # adds 1 / adds 2
            C.extend([[-p_, n], [-p_, -sg], [p_, -n, sg], [-q_, n], [-q_, sg], [q_, -n, -sg]])
            nst = [pool.id(("s", i, j, k, t + 1, r)) for r in range(3)]
            for r in range(3):
                C.append([-st[r], p_, q_, nst[r]])               # adds 0
                C.append([-st[r], -p_, nst[(r + 1) % 3]])        # adds 1
                C.append([-st[r], -q_, nst[(r + 2) % 3]])        # adds 2
            C.append(nst); [C.append([-nst[r], -nst[r2]]) for r in range(3) for r2 in range(r + 1, 3)]
            st = nst
        C.append([st[tg]])
    # --- span restriction (sound): if flattening s of the residual has rank m, every new factor in slot s lies in
    #     its column space.  spans[s] = basis (list of 9-vectors mod 3) or None.  Encoded as x = sum_q c_q basis_q (mod 3).
    if spans:
        for s, basis in enumerate(spans):
            if basis is None: continue
            for t in range(m):
                ca = [pool.id(("ca", s, t, q)) for q in range(len(basis))]; cb = [pool.id(("cb", s, t, q)) for q in range(len(basis))]
                for q in range(len(basis)): C.append([-ca[q], -cb[q]])
                for e in range(9):
                    st = [pool.id(("ls", s, t, e, 0, r)) for r in range(3)]; C.append([st[0]]); C.append([-st[1]]); C.append([-st[2]])
                    for q, bvec in enumerate(basis):
                        coef = bvec[e] % 3
                        if coef == 0: continue
                        nst = [pool.id(("ls", s, t, e, q + 1, r)) for r in range(3)]
                        for r in range(3):
                            C.append([-st[r], ca[q], cb[q], nst[r]])                 # c_q = 0
                            C.append([-st[r], -ca[q], nst[(r + coef) % 3]])          # c_q = 1
                            C.append([-st[r], -cb[q], nst[(r + 2 * coef) % 3]])      # c_q = 2
                        C.append(nst); [C.append([-nst[r], -nst[r2]]) for r in range(3) for r2 in range(r + 1, 3)]
                        st = nst
                    a, b = A[t][9 * s + e], B[t][9 * s + e]
                    C.extend([[-st[0], -a], [-st[0], -b], [-st[1], a], [-st[2], b]])
    lits = [l for t in range(m) for c in range(27) for l in (A[t][c], B[t][c])]
    C += CardEnc.atmost(lits=lits, bound=budget, vpool=pool, encoding=EncType.seqcounter).clauses
    with Solver(name="cadical153", bootstrap_with=C) as s:
        if not s.solve(): return None
        mdl = set(l for l in s.get_model() if l > 0)
    return [tuple(1 if A[t][c] in mdl else (2 if B[t][c] in mdl else 0) for c in range(27)) for t in range(m)]
if __name__ == "__main__":
    S = load3(sys.argv[1]); m = int(sys.argv[2]); n = int(sys.argv[3]); budget_total = int(sys.argv[4]); seed = int(sys.argv[5])
    rng = random.Random(seed); assert valid3(S); t0 = time.time(); found = 0
    for trial in range(n):
        idx = sorted(rng.sample(range(23), m)); fixed = [S[i] for i in range(23) if i not in idx]
        new = solve(fixed, m, budget_total - sup(fixed))
        if new is not None:
            T = fixed + new; assert valid3(T); found += 1
            print(f"trial {trial} {idx}: SAT -> support {sup(T)}", flush=True)
            open(f"gf3lns_s{sup(T)}_{seed}_{trial}.txt", "w").write("23\n" + "".join(" ".join(str(v if v < 2 else -1) for v in t) + "\n" for t in T))
    print(f"done {n} trials m={m} budget={budget_total}: {found} SAT, {time.time()-t0:.0f}s")
