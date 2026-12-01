"""Secondary: Z3-cyclic global exact search mod 3 (search from below).
Scheme = F cube products (u,u,u) + K orbits {(u,v,w),(v,w,u),(w,u,v)}, F + 3K = 23; support = 3 * sum of generator nnz.
Encoding = the campaign's cyc3sat.build (one-hot ternary coefficients as (a,b) pairs, mod-3 counters, gauge + first-nonzero ordering),
extended with: flip (soundness), plant (units from a known cyclic scheme in generator order), lex ordering of cubes / orbit reps by full
u-vector digits (loss-free), redundant triangle counting per product (implied), and cubes on generator sizes.
Usage: python gcyc.py '<json spec>'   spec: {name, F, B, [flip:[i,j,k]], [plant_file], [plant_free: "F0,O1"], [cube:{"sizes":[...]}], [counting]}
"""
import sys, os, json, time, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pysat.solvers import Solver
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
import gverify

def target(i, j, k):
    ar, ac, br, bc, wc, wr = i // 3, i % 3, j // 3, j % 3, k // 3, k % 3
    return int(ac == br and bc == wc and wr == ar)
TGT = {(i, j, k): target(i, j, k) for i in range(9) for j in range(9) for k in range(9)}

def onehot(C, lits):
    C.append(list(lits))
    for a, b in itertools.combinations(lits, 2): C.append([-a, -b])

def count_vars(C, pool, lits, tag):
    st = [pool.id((tag, 0, 0))]; C.append([st[0]])
    for i, l in enumerate(lits):
        nst = [pool.id((tag, i + 1, kk)) for kk in range(i + 2)]
        for kk in range(i + 1):
            C.append([-st[kk], l, nst[kk]]); C.append([-st[kk], -l, nst[kk + 1]])
        onehot(C, nst); st = nst
    return st

def build(F, budget, flip=None, counting=False, cube=None):
    K = (23 - F) // 3; assert F + 3 * K == 23 and budget % 3 == 0
    pool = IDPool(); C = []
    def newvec(tag):
        A = [pool.id((tag, "a", c)) for c in range(9)]; B = [pool.id((tag, "b", c)) for c in range(9)]
        Z = []
        for c in range(9):
            C.append([-A[c], -B[c]]); z = pool.id((tag, "z", c)); C.extend([[-z, A[c], B[c]], [z, -A[c]], [z, -B[c]]]); Z.append(z)
        C.append(A + B)
        return A, B, Z
    gens, prods = [], []
    fixed = [newvec(("f", f)) for f in range(F)]
    for u in fixed: gens.append(u); prods.append((u, u, u))
    reps = []
    for o in range(K):
        u, v, w = newvec(("o", o, 0)), newvec(("o", o, 1)), newvec(("o", o, 2)); reps.append((u, v, w)); gens += [u, v, w]
        prods += [(u, v, w), (v, w, u), (w, u, v)]
        for vec in (u, v):   # gauge: first nonzero of u and v is +1 (consistent over the orbit)
            A, B, Z = vec
            for c in range(9): C.append([-B[c]] + [Z[c2] for c2 in range(c)])
    for vec in fixed:        # gauge for cubes: -u (x) -u (x) -u = -(u(x)u(x)u) over GF(3)... sign is NOT absorbable for cubes; keep both signs
        pass
    # loss-free ordering: cubes by full u digits (0<1<2 with digit = 0 / +1 / -1 encoded as (a,b)); orbit reps likewise
    def digit_lits(vec, c):   # returns [lit for value 0, 1, 2]
        A, B, Z = vec; return [-Z[c], A[c], B[c]]
    def lex_chain(seq):
        for t in range(len(seq) - 1):
            eq = pool.id(("eq", id(seq), t, 0)); C.append([eq])
            for c in range(9):
                d1, d2 = digit_lits(seq[t], c), digit_lits(seq[t + 1], c)
                for a in range(3):
                    for b in range(a): C.append([-eq, -d1[a], -d2[b]])
                if c < 8:
                    neq = pool.id(("eq", id(seq), t, c + 1))
                    for v in range(3): C.append([-eq, -d1[v], -d2[v], neq])
                    eq = neq
    lex_chain(fixed); lex_chain([r[0] for r in reps])
    COV = [[] for _ in prods]
    for (i, j, k), tg in TGT.items():
        if flip is not None and (i, j, k) == tuple(flip): tg = (1 - tg) % 3
        st = [pool.id(("s", i, j, k, 0, r)) for r in range(3)]
        C.append([st[0]]); C.append([-st[1]]); C.append([-st[2]])
        for t, (U, V, W) in enumerate(prods):
            zu, zv, zw = U[2][i], V[2][j], W[2][k]; bu, bv, bw = U[1][i], V[1][j], W[1][k]
            n = pool.id(("n", t, i, j, k)); C.extend([[-n, zu], [-n, zv], [-n, zw], [n, -zu, -zv, -zw]])
            if tg: COV[t].append(n)
            sg = pool.id(("g", t, i, j, k))
            for x, y, w_ in itertools.product([0, 1], repeat=3):
                lits = [bu if x else -bu, bv if y else -bv, bw if w_ else -bw]
                C.append([-l for l in lits] + ([sg] if (x + y + w_) % 2 else [-sg]))
            p_ = pool.id(("p", t, i, j, k)); q_ = pool.id(("q", t, i, j, k))
            C.extend([[-p_, n], [-p_, -sg], [p_, -n, sg], [-q_, n], [-q_, sg], [q_, -n, -sg]])
            nst = [pool.id(("s", i, j, k, t + 1, r)) for r in range(3)]
            for r in range(3):
                C.append([-st[r], p_, q_, nst[r]]); C.append([-st[r], -p_, nst[(r + 1) % 3]]); C.append([-st[r], -q_, nst[(r + 2) % 3]])
            onehot(C, nst); st = nst
        C.append([st[tg]])
        if tg: C.append([pool.id(("n", t, i, j, k)) for t in range(len(prods))])
    NG = None
    if counting or cube is not None:
        NG = [count_vars(C, pool, g[2], ("ng", gi)) for gi, g in enumerate(gens)]
    if counting:
        import numpy as _np
        Ft = _np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ftable.npy"))
        gidx = {id(g): gi for gi, g in enumerate(gens)}
        for t, (U, V, W) in enumerate(prods):
            cov = count_vars(C, pool, COV[t], ("cov", t)); ge = [pool.id(("covge", t, kk)) for kk in range(28)]
            for j in range(28):
                for kk in range(j + 1): C.append([-cov[j], ge[kk]])
            LE = []
            for vec in (U, V, W):
                n_ = NG[gidx[id(vec)]]; le = [pool.id(("le", t, id(vec), a)) for a in range(10)]
                for a in range(10):
                    for kk in range(a + 1): C.append([-n_[kk], le[a]])
                LE.append(le)
            for a in range(1, 10):
                for b in range(1, 10):
                    for c in range(1, 10):
                        fm = int(Ft[a, b, c])
                        if fm < 27: C.append([-LE[0][a], -LE[1][b], -LE[2][c], -ge[fm + 1]])
        C += CardEnc.atleast(lits=[l for t in range(len(prods)) for l in COV[t]], bound=27, vpool=pool, encoding=EncType.seqcounter).clauses
    if cube is not None and "sizes" in cube:   # exact nnz per generator (generator order: F cubes, then u,v,w per orbit)
        for gi, sz in enumerate(cube["sizes"]):
            if sz is not None: C.append([NG[gi][sz]])
    lits = [l for g in gens for c in range(9) for l in (g[0][c], g[1][c])]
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

def plant_units(gens, F, rows, free=()):
    units = []; K = (23 - F) // 3
    dig = lambda vec: tuple(v % 3 for v in vec)
    cubes = sorted((rows[f][:9] for f in range(F)), key=dig)
    orbits = sorted(((rows[F + 3 * o][:9], rows[F + 3 * o][9:18], rows[F + 3 * o][18:]) for o in range(K)), key=lambda t: dig(t[0]))
    vecs = list(cubes)
    for u, v, w in orbits: vecs += [u, v, w]
    assert len(vecs) == len(gens)
    for gi, (g, vec) in enumerate(zip(gens, vecs)):
        tag = ("F", gi) if gi < F else ("O", (gi - F) // 3)
        if tag in free: continue
        for c in range(9):
            v = vec[c] % 3
            units.append([g[0][c]] if v == 1 else [-g[0][c]]); units.append([g[1][c]] if v == 2 else [-g[1][c]])
    return units

def main():
    a = sys.argv[1]; spec = json.load(open(a)) if os.path.exists(a) else json.loads(a)
    F, B = spec["F"], spec["B"]; t0 = time.time()
    C, prods, gens = build(F, B, flip=spec.get("flip"), counting=spec.get("counting", False), cube=spec.get("cube"))
    if spec.get("plant_file"):
        rows = gverify.load(spec["plant_file"]); free = set()
        for tok in (spec.get("plant_free") or "").split(","):
            if tok: free.add((tok[0], int(tok[1:])))
        C += plant_units(gens, F, rows, free)
    res = {"name": spec.get("name"), "F": F, "K": (23 - F) // 3, "B": B, "spec": spec, "nclauses": len(C), "build_s": round(time.time() - t0, 1)}
    t1 = time.time()
    with Solver(name="cadical153", bootstrap_with=C) as s:
        sat = s.solve(); mdl = set(l for l in s.get_model() if l > 0) if sat else None
    res["solve_s"] = round(time.time() - t1, 1); res["wall"] = round(time.time() - t0, 1); res["status"] = "SAT" if sat else "UNSAT"
    if sat:
        S = decode(mdl, prods); out_dir = spec.get("out_dir", "."); os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, f"{spec.get('name', 'cyc')}_F{F}_B{B}.txt")
        open(path, "w").write("23\n" + "".join(" ".join(map(str, r)) + "\n" for r in S))
        rows = gverify.load(path); ok3, bad3, sup = gverify.check(rows, 3); okZ, badZ, _ = gverify.check(rows, None)
        res.update({"scheme_file": path, "verified_mod3": ok3, "verified_Z": okZ, "support": sup})
    print(json.dumps(res), flush=True)

if __name__ == "__main__":
    main()
