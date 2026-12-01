"""Method 37: 'qudit QUBO over F_3' simulated classically.  Variables: 23 x 27 ternary coefficients (0,1,2 mod 3).
Hamiltonian H = #violated Brent identities mod 3 (729 cubic constraints) + MU * max(0, support - CAP).
Classical single-site Metropolis annealing (the only 'simulator' that exists for 621 qutrits).  Any zero-energy state is
written out and re-checked.  Usage: python qubo3_anneal.py outdir wall_seconds seed [start.txt|random] [CAP]
Note: laneB1 reported real-valued annealing converges to pseudo-solutions; this is the exact-F_3 version."""
import sys, os, json, time, numpy as np
OUT, WALL, SEED = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]); START = sys.argv[4] if len(sys.argv) > 4 else "random"
CAP = int(sys.argv[5]) if len(sys.argv) > 5 else 138; MU = 1.0
os.makedirs(OUT, exist_ok=True); rng = np.random.default_rng(SEED); T0 = time.time()
R = 23
TG = np.zeros((9, 9, 9), dtype=np.int64)
for i in range(9):
    for j in range(9):
        for k in range(9): TG[i, j, k] = int(i % 3 == j // 3 and j % 3 == k // 3 and k % 3 == i // 3)
def load(p):
    L = [l for l in open(p).read().splitlines() if l.strip()][1:]
    return np.array([[int(x) % 3 for x in l.split()] for l in L], dtype=np.int64)
if START == "random": X = rng.integers(0, 3, size=(R, 27))
else:
    X = load(START)
    if len(X) > R: X = X[:R]
def tensor(X): return np.einsum('ti,tj,tk->ijk', X[:, :9], X[:, 9:18], X[:, 18:]) % 3
def energy(X):
    Tn = tensor(X); viol = int((Tn != TG).sum()); sup = int((X != 0).sum()); return viol + MU * max(0, sup - CAP), viol, sup
E, viol, sup = energy(X); E=float(E); best = (E, viol, sup); log = open(os.path.join(OUT, "log.jsonl"), "a")
Temp0, Temp1 = 3.0, 0.15; it = 0; t_last = time.time()
# incremental delta: changing X[t,c] alters the tensor by a rank-one slice; recompute only affected entries
Tn = tensor(X)
while time.time() - T0 < WALL:
    it += 1; frac = min(1.0, (time.time() - T0) / WALL); Temp = Temp0 * (Temp1 / Temp0) ** frac
    t = rng.integers(R); c = rng.integers(27); old = X[t, c]; new = (old + rng.integers(1, 3)) % 3
    u, v, w = X[t, :9], X[t, 9:18], X[t, 18:]
    # contribution of product t before/after
    if c < 9:   d = np.zeros((9, 9, 9), dtype=np.int64); d[c] = (new - old) * np.outer(v, w)
    elif c < 18: d = np.zeros((9, 9, 9), dtype=np.int64); d[:, c - 9, :] = (new - old) * np.outer(u, w)
    else:        d = np.zeros((9, 9, 9), dtype=np.int64); d[:, :, c - 18] = (new - old) * np.outer(u, v)
    Tn2 = (Tn + d) % 3; viol2 = int((Tn2 != TG).sum()); sup2 = int(sup + int(new != 0) - int(old != 0))
    E2 = float(viol2 + MU * max(0, sup2 - CAP))
    if E2 <= E or rng.random() < np.exp(-(E2 - E) / Temp):
        X[t, c] = new; Tn = Tn2; E, viol, sup = E2, viol2, sup2
        if E < best[0]:
            best = (E, viol, sup)
            if viol == 0:
                fn = os.path.join(OUT, f"zero_energy_s{sup}_it{it}.txt")
                open(fn, "w").write(f"{R}\n" + "".join(" ".join(str(int(x) if x < 2 else -1) for x in row) + "\n" for row in X))
                log.write(json.dumps({"event": "ZERO", "sup": sup, "it": it, "file": fn, "t": round(time.time() - T0)}) + "\n"); log.flush()
    if time.time() - t_last > 30:
        t_last = time.time(); log.write(json.dumps({"it": it, "E": E, "viol": viol, "sup": sup, "best": best, "T": round(float(Temp), 3), "t": round(time.time() - T0)}) + "\n"); log.flush()
log.write(json.dumps({"event": "end", "it": it, "best": best, "t": round(time.time() - T0)}) + "\n"); log.close()
