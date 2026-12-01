"""Global exact search (mod 3) for rank-23 schemes invariant under the cyclic symmetry (u,v,w) -> (v,w,u).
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

def build(F, budget):
    K = (23 - F) // 3; assert F + 3 * K == 23
    pool = IDPool(); C = []
    def newvec(tag):
        A = [pool.id((tag, "a", c)) for c in range(9)]; B = [pool.id((tag, "b", c)) for c in range(9)]
        Z = []
        for c in range(9):
            C.append([-A[c], -B[c]]); z = pool.id((tag, "z", c)); C.extend([[-z, A[c], B[c]], [z, -A[c]], [z, -B[c]]]); Z.append(z)
        C.append(A + B)                                   # factor nonzero
        return A, B, Z
    gens = []                                             # generator vectors (for the support count)
    prods = []                                            # list of (A,B,Z) triples per slot
    fixed = [newvec(("f", f)) for f in range(F)]
    for u in fixed: gens.append(u); prods.append((u, u, u))
    reps = []
    for o in range(K):
        u, v, w = newvec(("o", o, 0)), newvec(("o", o, 1)), newvec(("o", o, 2)); reps.append((u, v, w)); gens += [u, v, w]
        prods += [(u, v, w), (v, w, u), (w, u, v)]
        # gauge: first nonzero of u and of v is +1 (applies consistently to the whole orbit)
        for vec in (u, v):
            A, B, Z = vec
            for c in range(9): C.append([-B[c]] + [Z[c2] for c2 in range(c)])
    # ordering of unordered sets: fixed products by first nonzero of u; orbit reps by first nonzero of u
    def order(seq):
        for t in range(len(seq) - 1):
            Z1, Z2 = seq[t][2], seq[t + 1][2]
            for c in range(9):
                for c1 in range(c):
                    C.append([-Z1[c]] + [Z1[c2] for c2 in range(c)] + [-Z2[c1]] + [Z2[c2] for c2 in range(c1)])
    order(fixed); order([r[0] for r in reps])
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
    lits = [l for g in gens for c in range(9) for l in (g[0][c], g[1][c])]
    assert budget % 3 == 0
    C += CardEnc.atmost(lits=lits, bound=budget // 3, vpool=pool, encoding=EncType.seqcounter).clauses
    return C, prods, gens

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


def gen_index(gi, F):
    """generator vector index -> generator id: fixed f -> ("F", f); orbit vectors 3 per orbit -> ("O", o)"""
    return ("F", gi) if gi < F else ("O", (gi - F) // 3)
def plant_units(gens, F, scheme_rows, free=()):
    """scheme_rows: 23 rows in generator order (F fixed rows (u,u,u), then K orbit triples). Returns unit clauses fixing all generators."""
    units = []; K = (23 - F) // 3
    vecs = [scheme_rows[f][:9] for f in range(F)]
    for o in range(K):
        r = scheme_rows[F + 3 * o]; vecs += [r[:9], r[9:18], r[18:]]
    assert len(vecs) == len(gens)
    for gi, (g, vec) in enumerate(zip(gens, vecs)):
        if gen_index(gi, F) in free: continue
        for c in range(9):
            v = vec[c] % 3
            units.append([g[0][c]] if v == 1 else [-g[0][c]]); units.append([g[1][c]] if v == 2 else [-g[1][c]])
    return units

if __name__ == "__main__":
    F, budget, lim, out = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    t0 = time.time(); C, prods, gens = build(F, budget)
    if len(sys.argv) > 5:
        rows = [list(map(int, l.split())) for l in open(sys.argv[5]).read().split("\n")[1:] if l.strip()]
        free = set()
        if len(sys.argv) > 6 and sys.argv[6]:
            for tokn in sys.argv[6].split(","): free.add((tokn[0], int(tokn[1:])))
        C += plant_units(gens, F, rows, free); rec_free = sorted(free)
    rec = {"free": sys.argv[6] if len(sys.argv) > 6 else None, "F": F, "K": (23 - F) // 3, "budget": budget, "clauses": len(C), "encode_sec": round(time.time() - t0, 1)}
    with Solver(name="cadical153", bootstrap_with=C) as s:
        s.conf_budget(lim); r = s.solve_limited()
        if r is None: rec["status"] = "LIMIT"
        elif not r: rec["status"] = "UNSAT"
        else:
            mdl = set(l for l in s.get_model() if l > 0); S = decode(mdl, prods)
            rec.update(status="SAT", valid_mod3=valid3(S), valid_exact_Z=valid_exact(S), support=sum(1 for r_ in S for v in r_ if v))
            open(out, "w").write("23\n" + "".join(" ".join(map(str, r_)) + "\n" for r_ in S))
    rec["sec"] = round(time.time() - t0, 1); print(json.dumps(rec), flush=True)
