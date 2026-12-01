"""make_sets16.py -- set files of Phase 16 (PREREG_phase16.md, Section 2): R, k = 6, freed sextuples by removed support.

Usage: python make_sets16.py R.txt LIBDIR Q3SNAP.json.gz OUTDIR
R.txt is R's scheme file of the Phase 13 instrument (phase10_search/rebuild/R.txt); LIBDIR the library folder of Phase 14
(library_index.json and L*.txt); Q3SNAP the snapshot of snapshot16.py.  Writes OUTDIR/E16_*.json (lists of freed sets,
product numbers as in R.txt) and OUTDIR/manifest16.json.  Orbit representatives are the lexicographically smallest member
of each orbit under the automorphisms of R's support pattern; the pattern maps are the row and column permutations of the
three factors (a_ij b_jk c_ki -> a_s(i)t(j) b_t(j)r(k) c_r(k)s(i)), the cyclic shift of the factors and the transpose map
(A, B, C) -> (C^T, B^T, A^T); products are unordered.  Before anything is written, R is checked to be an exact scheme of the
3x3 matrix multiplication tensor (terms a_ij b_jk c_ki) and the image of R's coefficients under every automorphism of its
pattern is checked to be an exact scheme with the same support pattern (exit 3 otherwise).  A Q3 set is credited as decided
only if its status is UNSAT or ALL_REFUTED with no cap_reason, and only if the snapshot is clean, has Q3's registered header
and was taken after Q3 had a DONE file.  TC is drawn from G0's representatives.
"""
import gzip, hashlib, json, os, random, sys
from collections import Counter
from fractions import Fraction
from itertools import combinations, permutations

DECIDED = ("UNSAT", "ALL_REFUTED")
SEED_SAMPLE = 160                     # G0 and TC samples (Section 2)


def read_txt(f):
    L = open(f).read().split("\n"); r = int(L[0])
    return [L[1 + i].split() for i in range(r)]


def pattern(rows):
    return [tuple(int(Fraction(x) != 0) for x in r) for r in rows]


def mat(v):
    return [[v[3 * i + j] for j in range(3)] for i in range(3)]


def flat(m):
    return [m[i][j] for i in range(3) for j in range(3)]


def apply(p, s, t, r, rot, tr):
    out = []
    for row in p:
        A, B, C = mat(row[:9]), mat(row[9:18]), mat(row[18:])
        if tr:
            A, B, C = [list(x) for x in zip(*C)], [list(x) for x in zip(*B)], [list(x) for x in zip(*A)]
        for _ in range(rot):
            A, B, C = B, C, A
        A2 = [[A[s[i]][t[j]] for j in range(3)] for i in range(3)]
        B2 = [[B[t[j]][r[k]] for k in range(3)] for j in range(3)]
        C2 = [[C[r[k]][s[i]] for i in range(3)] for k in range(3)]
        out.append(tuple(flat(A2) + flat(B2) + flat(C2)))
    return out


MAPS = [(s, t, r, rot, tr) for s in permutations(range(3)) for t in permutations(range(3)) for r in permutations(range(3))
        for rot in range(3) for tr in (0, 1)]


def exact_scheme(rows):
    """True if the rows (27 rational entries each) are an exact scheme of the tensor sum a_ij b_jk c_ki."""
    T = Counter()
    for row in rows:
        for a in range(9):
            if row[a] == 0:
                continue
            for b in range(9):
                if row[9 + b] == 0:
                    continue
                for c in range(9):
                    if row[18 + c] != 0:
                        T[(a, b, c)] += row[a] * row[9 + b] * row[18 + c]
    target = {(3 * i + j, 3 * j + k, 3 * k + i) for i in range(3) for j in range(3) for k in range(3)}
    return all((T[key] == 1) if key in target else (T[key] == 0) for key in set(T) | target)


def automorphisms(P):
    pos = {row: i for i, row in enumerate(P)}
    assert len(pos) == len(P), "repeated product in the pattern"
    out = {}
    for g in MAPS:
        im = apply(P, *g)
        if Counter(im) == Counter(P):
            out.setdefault(tuple(pos[row] for row in im), g)
    return out


def main():
    rf, libdir, qf, outd = sys.argv[1:5]
    os.makedirs(outd, exist_ok=True)
    Rq = [tuple(Fraction(x) for x in r) for r in read_txt(rf)]
    R = pattern(read_txt(rf)); sR = [sum(r) for r in R]
    if not exact_scheme(Rq):
        sys.exit("R is not an exact scheme")
    autm = automorphisms(R); auts = sorted(autm)
    for a, g in autm.items():
        im = apply(Rq, *g)
        if not exact_scheme(im) or Counter(pattern([[str(x) for x in r] for r in im])) != Counter(R):
            sys.exit("an automorphism of R's pattern does not map R to an exact scheme on its pattern: %s" % (g,))
    canon = lambda F: min(tuple(sorted(a[i] for i in F)) for a in auts)
    reps = sorted({canon(F) for F in combinations(range(len(R)), 6)})
    s_of = lambda F: sum(sR[i] for i in F)
    qraw = gzip.open(qf).read(); snap = json.loads(qraw)
    head = snap["header"]
    if not (snap["clean"] and head["scheme"] == "R" and head["K"] == 6 and head["budget"] == 137 and head["cap"] == 1000):
        sys.exit("the Q3 snapshot is not clean or not R, k = 6, budget 137, cap 1000")
    if not snap.get("q3_done"):
        sys.exit("the Q3 snapshot was taken before Q3 had a DONE file")
    q3d, q3cpu, decided = {}, {}, set()
    for F, st, cpu, pats, cap, det in snap["rows"]:
        F = tuple(sorted(F)); assert F == canon(F), ("Q3 set not a representative", F)
        q3d[F] = (st, cpu)
        if st in DECIDED and cap is None:
            decided.add(F)
            if cpu is not None:
                q3cpu.setdefault(s_of(F), []).append(cpu)
    # the known transitions: library patterns sharing >= 18 products with an image of R's pattern
    idx = json.load(open(os.path.join(libdir, "library_index.json")))["patterns"]
    images, seen = [], set()
    for g in MAPS:
        im = apply(R, *g); key = tuple(sorted(im))
        if key not in seen:
            seen.add(key); images.append((Counter(im), im))
    replaced, pcs = set(), {}
    for p in idx:
        L = pattern(read_txt(os.path.join(libdir, p["name"] + ".txt"))); Lc = Counter(L)
        best = max(sum((ci & Lc).values()) for ci, _ in images)
        if best < 18:
            continue
        for ci, im in images:
            if sum((ci & Lc).values()) == best:
                rem = ci - Lc; F = []
                for i, row in enumerate(im):
                    if rem[row] > 0:
                        F.append(i); rem[row] -= 1
                X = min(tuple(sorted(a[i] for i in F)) for a in auts)
                replaced.add(X)
                remL = Lc - ci; out = []
                for i, row in enumerate(L):
                    if remL[row] > 0:
                        out.append(i); remL[row] -= 1
                if X not in pcs:                                     # first pattern (library order) for each replaced set
                    others = [i for i in range(len(L)) if i not in out]
                    pcs[X] = dict(pattern=p["name"], overlap=best, outside_R=out, freed=sorted(out + others[:6 - len(out)]))
                break
    T_all = [F for F in reps if any(set(X) <= {a[i] for i in F} for a in auts for X in replaced)]
    Tset = set(T_all)

    def mean_by(pred):                                               # Q3's mean CPU per credited set by stratum, for a subset
        acc = {}
        for F in decided:
            if pred(F) and q3d[F][1] is not None:
                acc.setdefault(s_of(F), []).append(q3d[F][1])
        return {s: round(sum(v) / len(v), 1) for s, v in sorted(acc.items())}
    nonid = [a for a in auts if a != tuple(range(len(R)))]
    img = lambda F: tuple(sorted(nonid[0][i] for i in F))
    rng = random.Random(SEED_SAMPLE)
    files = {}
    g0 = []
    for s in range(28, 38):
        pool = sorted(F for F in decided if s_of(F) == s)
        g0 += rng.sample(pool, min(10, len(pool)))
    costly = sorted((F for F in decided if F not in set(g0)), key=lambda F: -(q3d[F][1] or 0))[:20]
    g0m = []
    for s in range(30, 40):
        pool = sorted(F for F in decided if s_of(F) == s and img(F) != F and F not in set(g0) | set(costly))
        g0m += [img(F) for F in rng.sample(pool, min(3, len(pool)))]
    files["E16_G0"] = sorted(g0) + sorted(costly) + sorted(g0m)
    tc = []
    for s in range(30, 38):                                          # TC is drawn from G0's representatives (same sets at 137 and 138)
        pool = sorted(F for F in g0 if s_of(F) == s and img(F) != F)
        tc += rng.sample(pool, 1)
    files["E16_TC"] = sorted(tc) + sorted(img(F) for F in tc[:4])
    for X, pc in sorted(pcs.items()):
        files["E16_PC_" + pc["pattern"]] = [tuple(pc["freed"])]
    files["E16_T"] = [F for F in T_all if F not in decided]
    files["E16_T_all"] = T_all
    for s in range(27, 38):
        files[f"E16_S{s}"] = [F for F in reps if s_of(F) == s and F not in decided and F not in Tset]
    man = dict(R_file=os.path.basename(rf), R_supports=sR, automorphisms=auts, automorphisms_verified_on_R=True,
               R_exact=True, representatives=len(reps),
               q3_snapshot=os.path.basename(qf), q3_snapshot_sha256=hashlib.sha256(open(qf, "rb").read()).hexdigest(),
               q3_header=head, q3_done=snap.get("q3_done"), q3_rows=len(snap["rows"]), q3_decided=len(decided),
               g0_costly=[list(F) for F in sorted(costly)],
               q3_mean_cpu_s={s: round(sum(v) / len(v), 1) for s, v in sorted(q3cpu.items())},
               q3_mean_cpu_s_T=mean_by(lambda F: F in Tset), q3_mean_cpu_s_other=mean_by(lambda F: F not in Tset),
               replaced_sets=sorted(replaced), positive_controls={pc["pattern"]: dict(pc, replaced_set=list(X)) for X, pc in sorted(pcs.items())},
               strata={s: dict(representatives=sum(1 for F in reps if s_of(F) == s), decided_by_q3=sum(1 for F in decided if s_of(F) == s),
                               in_T=sum(1 for F in T_all if s_of(F) == s)) for s in range(27, 43)},
               files={})
    for name, sets in files.items():
        path = os.path.join(outd, name + ".json")
        data = json.dumps([list(F) for F in sets])
        open(path, "w").write(data)
        man["files"][name] = dict(sets=len(sets), sha256=hashlib.sha256(data.encode()).hexdigest(),
                                  sets_sha256=hashlib.sha256(json.dumps([tuple(F) for F in sets]).encode()).hexdigest(),
                                  removed_support=dict(sorted(Counter(s_of(F) for F in sets).items())) if not name.startswith("E16_PC") else None)
    json.dump(man, open(os.path.join(outd, "manifest16.json"), "w"), indent=1)
    print(json.dumps({k: v["sets"] for k, v in man["files"].items()}))


if __name__ == "__main__":
    main()
