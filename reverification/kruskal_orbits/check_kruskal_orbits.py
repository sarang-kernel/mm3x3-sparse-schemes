"""reverification/kruskal_orbits/check_kruskal_orbits.py

Independent recomputation (Python, written for the re-verification and sharing no code with the study) of the two
reductions that the rebuild sweeps of the 138 rely on before any solver is called.

Kruskal filter.  For a set I of five products, let U, V, W be the families of their three factors and k_U, k_V, k_W
their Kruskal ranks over F_p (the largest k such that every k of the vectors are linearly independent).  When
k_U + k_V + k_W >= 2*5 + 2 = 12, Kruskal's theorem (valid over every field) says that the residual tensor has rank 5
and a unique decomposition of rank 5, so no rebuild of these five products changes the support.  The study certified
27,538 of the 33,649 five-subsets this way mod 3 (kruskal_certified.json in campaign/m5_138, with k-ranks) and 13,831
mirror-orbit representatives mod 5 (campaign/phase2/m5_p5).

Mirror orbits.  The product permutation pi (pi.txt) is induced by a mirror of the tensor (the transposition composed with
permutation matrices): the unsigned mirror maps product t of the mod-3 file of the 138 to product pi[t] up to rescaling,
and the same mirror with signs does so for the mod-5 file (the two files differ by a sign change of some coordinates).
Both facts, that pi is an involution, and that each mirror preserves validity and support modulo p for every scheme are
kernel-checked theorems of campaign/lean/mm3x3_lean_verification/Mm3x3Verify/Symmetry.lean (mirror3_fixes_138_mod3,
mirror5_fixes_138_mod5, pi_involution, mirror3_transport, mirror5_transport).  The sweeps send one subset per pi-orbit
to the solver.  This script checks that each list of representatives contains exactly one subset of every orbit of its
universe.

Usage:  python check_kruskal_orbits.py      (writes results/kruskal_orbits.json; about ten minutes)
"""
import json
import os
import time
from itertools import combinations

HERE = os.path.dirname(os.path.abspath(__file__))
ORIG = os.path.join(os.path.dirname(HERE), "rebuild_lrat", "original")


def load_mod(path, p):
    rows = [list(map(int, l.split())) for l in open(path).read().split("\n")[1:] if l.strip()]
    return [tuple(v % p for v in r) for r in rows]


def rank_mod(vecs, p):
    M = [[x % p for x in v] for v in vecs]
    r = 0
    for c in range(len(M[0]) if M else 0):
        piv = next((i for i in range(r, len(M)) if M[i][c]), None)
        if piv is None:
            continue
        M[r], M[piv] = M[piv], M[r]
        inv = pow(M[r][c], -1, p)
        M[r] = [(x * inv) % p for x in M[r]]
        for i in range(len(M)):
            if i != r and M[i][c]:
                f = M[i][c]
                M[i] = [(a - f * b) % p for a, b in zip(M[i], M[r])]
        r += 1
    return r


def krank(vecs, p):
    k = 0
    for size in range(1, len(vecs) + 1):
        if all(rank_mod([vecs[i] for i in c], p) == size for c in combinations(range(len(vecs)), size)):
            k = size
        else:
            break
    return k


def kranks(S, I, p):
    return [krank([S[i][9 * s:9 * s + 9] for i in I], p) for s in range(3)]


def cover(universe, reps, pi):
    img = lambda I: tuple(sorted(pi[i] for i in I))
    U = set(universe)
    R = [tuple(sorted(r)) for r in reps]
    orbits = {}
    for I in universe:
        orbits.setdefault(min(I, img(I)), set()).update({I, img(I)})
    hit = set()
    for r in R:
        hit |= {r, img(r)}
    return dict(universe=len(U), closed_under_pi=all(img(I) in U for I in U), reps=len(R), distinct_reps=len(set(R)),
                orbits=len(orbits), one_rep_per_orbit=all(len(set(R) & o) == 1 for o in orbits.values()),
                reps_cover_universe=hit >= U, reps_inside_universe=hit <= U)


def main():
    t0 = time.time()
    S3 = load_mod(os.path.join(ORIG, "m5_138", "ours138_mod3.txt"), 3)
    S5 = load_mod(os.path.join(ORIG, "m5_p5", "ours138_mod5.txt"), 5)
    pi = list(map(int, open(os.path.join(ORIG, "m5_138", "pi.txt")).read().split()))
    pi5 = list(map(int, open(os.path.join(ORIG, "m5_p5", "pi.txt")).read().split()))
    subs5 = list(combinations(range(23), 5))
    subs4 = list(combinations(range(23), 4))
    K3 = {I: kranks(S3, I, 3) for I in subs5}
    K5 = {I: kranks(S5, I, 5) for I in subs5}
    cert3 = {I for I, k in K3.items() if sum(k) >= 12}
    cert5 = {I for I, k in K5.items() if sum(k) >= 12}
    stored3 = {tuple(sorted(x[0])): tuple(x[1]) for x in json.load(open(os.path.join(ORIG, "m5_138", "kruskal_certified.json")))}
    stored5 = {tuple(sorted(x)) for x in json.load(open(os.path.join(ORIG, "m5_p5", "kruskal_certified.json")))}
    reps5_all = [tuple(sorted(x)) for x in json.load(open(os.path.join(ORIG, "m5_p5", "sets.json")))]
    reps5_solver = [r for r in reps5_all if r not in stored5]
    reps3 = [tuple(sorted(x)) for x in json.load(open(os.path.join(ORIG, "m5_138", "sets.json")))]
    m4 = json.load(open(os.path.join(ORIG, "m4_p5", "m4_sets.json")))
    reps4 = [tuple(sorted(x)) for x in m4["phase1"] + m4["phase2"]]
    rest3 = [I for I in subs5 if I not in cert3]
    rest5 = [I for I in subs5 if I not in cert5]
    out = dict(
        pi=pi, pi_files_identical=pi == pi5,
        kruskal_mod3=dict(subsets=len(subs5), certified=len(cert3), equals_stored_set=cert3 == set(stored3),
                          stored_kranks_agree=all(tuple(K3[I]) == stored3[I] for I in stored3)),
        kruskal_mod5=dict(certified=len(cert5), same_set_as_mod3=cert5 == cert3,
                          stored_reps=len(stored5), stored_reps_all_certified=stored5 <= cert5,
                          stored_reps_are_the_certified_reps=stored5 == {r for r in reps5_all if r in cert5}),
        orbits_m5mod3=cover(rest3, reps3, pi),
        orbits_m5mod5_all=cover(subs5, reps5_all, pi5),
        orbits_m5mod5_solver=cover(rest5, reps5_solver, pi5),
        m5mod5_solver_reps_equal_m5mod3_reps=sorted(reps5_solver) == sorted(reps3),
        orbits_m4mod5=cover(subs4, reps4, pi),
        seconds=round(time.time() - t0, 1),
    )
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    json.dump(out, open(os.path.join(HERE, "results", "kruskal_orbits.json"), "w"), indent=1)
    print(json.dumps(out))


if __name__ == "__main__":
    main()
