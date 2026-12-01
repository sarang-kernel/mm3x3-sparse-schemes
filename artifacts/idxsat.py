"""#44 idxsat.py (adapted from cyc3sat.py): exact mod-3 search for rank-23 schemes invariant under the INDEX SHIFT (r,c)->(r+1,c+1) on A, B, X.
Products: F fixed products (u,u,u) and K orbits {(u,v,w),(v,w,u),(w,u,v)} with F + 3K = 23.  Support = 3 * (sum of nnz over generators).
  python cyc3sat.py F budget conflict_limit out.txt   -> prints JSON; writes the scheme (23 x 27, entries -1/0/1) on SAT.
Encoding follows gf3lns_sb (one-hot ternary coefficients, mod-3 counters per identity, loss-free gauge symmetry breaking)."""
import sys, json, time, itertools
from pysat.solvers import Solver
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool

def target():
    T = {}
    for i in range(9):
        for j in range(9):
            for k in range(9):
                ar, ac, br, bc, wc, wr = i // 3, i % 3, j // 3, j % 3, k // 3, k % 3
                T[(i, j, k)] = int(ac == br and bc == wc and wr == ar)
    return T
TGT = target()

SIG = [3 * ((c // 3 + 1) % 3) + ((c % 3 + 1) % 3) for c in range(9)]   # coordinate map of (r,c)->(r+1,c+1)
def shift(vec):
    """view of a vector's variables under the index shift: new[c] = old[SIG^-1 c]  (any consistent choice gives the orbit)"""
    inv = [0] * 9
    for c in range(9): inv[SIG[c]] = c
    return tuple([lst[inv[c]] for c in range(9)] for lst in vec)

def build(F, budget):
    """#44 index-pattern rule: schemes invariant under A->PAP^T, B->PBP^T, X->PXP^T with P the cyclic row/col shift.
    F fixed (shift-invariant) products + K orbits of size 3, F + 3K = 23.  budget = exact total support bound."""
    import os as _os; N = int(_os.environ.get("NRANK", "23")); K = (N - F) // 3; assert F + 3 * K == N
    pool = IDPool(); C = []
    def newvec(tag):
        A = [pool.id((tag, "a", c)) for c in range(9)]; B = [pool.id((tag, "b", c)) for c in range(9)]
        Z = []
        for c in range(9):
            C.append([-A[c], -B[c]]); z = pool.id((tag, "z", c)); C.extend([[-z, A[c], B[c]], [z, -A[c]], [z, -B[c]]]); Z.append(z)
        C.append(A + B)
        return A, B, Z
    prods = []; suplits = []
    fixed = []
    for f in range(F):
        trip = tuple(newvec(("f", f, s)) for s in range(3))
        for vec in trip:                        # shift invariance: x[c] == x[SIG[c]]
            for lst in vec[:2]:
                for c in range(9): C.extend([[-lst[c], lst[SIG[c]]], [lst[c], -lst[SIG[c]]]])
            suplits += [l for c in range(9) for l in (vec[0][c], vec[1][c])]
        # gauge: first nonzero of u and v is +1
        for vec in trip[:2]:
            A, B, Z = vec
            for c in range(9): C.append([-B[c]] + [Z[c2] for c2 in range(c)])
        fixed.append(trip); prods.append(trip)
    reps = []
    for o in range(K):
        trip = tuple(newvec(("o", o, s)) for s in range(3))
        for vec in trip[:2]:
            A, B, Z = vec
            for c in range(9): C.append([-B[c]] + [Z[c2] for c2 in range(c)])
        t1 = tuple(shift(v) for v in trip); t2 = tuple(shift(v) for v in t1)
        prods += [trip, t1, t2]; reps.append(trip)
        for vec in trip:
            for c in range(9):
                for lit in (vec[0][c], vec[1][c]):
                    # weight 3: literal plus two equivalent copies
                    suplits.append(lit)
                    for r in range(2):
                        y = pool.id(("w", lit, r)); C.extend([[-y, lit], [y, -lit]]); suplits.append(y)
    for (i, j, k), tg in TGT.items():
        st = [pool.id(("s", i, j, k, 0, r)) for r in range(3)]
        C.append([st[0]]); C.append([-st[1]]); C.append([-st[2]])
        for t, (U, V, W) in enumerate(prods):
            zu, zv, zw = U[2][i], V[2][j], W[2][k]; bu, bv, bw = U[1][i], V[1][j], W[1][k]
            n = pool.id(("n", t, i, j, k)); C.extend([[-n, zu], [-n, zv], [-n, zw], [n, -zu, -zv, -zw]])
            sg = pool.id(("g", t, i, j, k))
            for x, y, w_ in itertools.product([0, 1], repeat=3):
                lits = [bu if x else -bu, bv if y else -bv, bw if w_ else -bw]
                C.append([-l for l in lits] + ([sg] if (x + y + w_) % 2 else [-sg]))
            p_ = pool.id(("p", t, i, j, k)); q_ = pool.id(("q", t, i, j, k))
            C.extend([[-p_, n], [-p_, -sg], [p_, -n, sg], [-q_, n], [-q_, sg], [q_, -n, -sg]])
            nst = [pool.id(("s", i, j, k, t + 1, r)) for r in range(3)]
            for r in range(3):
                C.append([-st[r], p_, q_, nst[r]]); C.append([-st[r], -p_, nst[(r + 1) % 3]]); C.append([-st[r], -q_, nst[(r + 2) % 3]])
            C.append(nst); [C.append([-nst[r], -nst[r2]]) for r in range(3) for r2 in range(r + 1, 3)]
            st = nst
        C.append([st[tg]])
    C += CardEnc.atmost(lits=suplits, bound=budget, vpool=pool, encoding=EncType.seqcounter).clauses
    return C, prods, None

def decode(mdl, prods):
    S = []
    for U, V, W in prods:
        row = []
        for vec in (U, V, W):
            for c in range(9): row.append(1 if vec[0][c] in mdl else (-1 if vec[1][c] in mdl else 0))
        S.append(row)
    return S

def valid_exact(S):
    for (i, j, k), tg in TGT.items():
        if sum(r[i] * r[9 + j] * r[18 + k] for r in S) != tg: return False
    return True
def valid3(S):
    return all(sum(r[i] * r[9 + j] * r[18 + k] for r in S) % 3 == tg for (i, j, k), tg in TGT.items())



if __name__ == "__main__":
    F, budget, lim, out = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    t0 = time.time(); C, prods, _ = build(F, budget)
    rec = {"F": F, "K": (int(__import__("os").environ.get("NRANK", "23")) - F) // 3, "budget": budget, "clauses": len(C), "encode_sec": round(time.time() - t0, 1)}
    with Solver(name="cadical153", bootstrap_with=C) as s:
        s.conf_budget(lim); r = s.solve_limited()
        if r is None: rec["status"] = "LIMIT"
        elif not r: rec["status"] = "UNSAT"
        else:
            mdl = set(l for l in s.get_model() if l > 0); S = decode(mdl, prods)
            rec.update(status="SAT", valid_mod3=valid3(S), valid_exact_Z=valid_exact(S), support=sum(1 for r_ in S for v in r_ if v))
            open(out, "w").write("%d\n" % len(S) + "".join(" ".join(map(str, r_)) + "\n" for r_ in S))
    rec["sec"] = round(time.time() - t0, 1); print(json.dumps(rec), flush=True)
