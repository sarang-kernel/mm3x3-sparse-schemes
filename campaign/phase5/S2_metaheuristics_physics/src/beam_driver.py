"""Method 14: beam search over partial schemes (mod 3), product by product.
State = set of chosen rank-one products; residual R = T - sum (mod 3).  Oracle = sum of the three flattening ranks of R over
F_3 (a lower bound on the residual CP rank); tie-break by support.  Candidate pool = normalised products of the allowed
schemes (Smirnov, Lane A 139, HKS c235e, Laderman, HKS 142s, C01, BILR cyclic) and their 6 role images (cyclic/transpose).
When the residual flattening bound <= m_left <= 5, the remaining m_left products are SAT-completed exactly (fixed_worker).
  python beam_driver.py outdir wall_seconds beam_width pool_files...
"""
import sys, os, json, time, itertools, subprocess, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); PY = sys.executable
OUT, WALL, BW = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]); FILES = sys.argv[4:]
os.makedirs(OUT, exist_ok=True); T0 = time.time(); LOG = open(os.path.join(OUT, "log.jsonl"), "a")
def log(d): d["t"] = round(time.time() - T0, 1); LOG.write(json.dumps(d) + "\n"); LOG.flush()
TG = np.zeros((9, 9, 9), dtype=np.int64)
for i in range(9):
    for j in range(9):
        for k in range(9): TG[i, j, k] = int(i % 3 == j // 3 and j % 3 == k // 3 and k % 3 == i // 3)
def rank3(M):
    M = M.copy() % 3; r = 0; rows, cols = M.shape
    for c in range(cols):
        piv = [i for i in range(r, rows) if M[i, c]]
        if not piv: continue
        M[[r, piv[0]]] = M[[piv[0], r]]; M[r] = (M[r] * M[r, c]) % 3   # inverse of 1 is 1, of 2 is 2
        for i in range(rows):
            if i != r and M[i, c]: M[i] = (M[i] - M[i, c] * M[r]) % 3
        r += 1
        if r == rows: break
    return r
def flat_bound(R): return rank3(R.reshape(9, 81)) + rank3(np.transpose(R, (1, 0, 2)).reshape(9, 81)) + rank3(np.transpose(R, (2, 0, 1)).reshape(9, 81))
def norm(p):
    u, v, w = p[:9] % 3, p[9:18] % 3, p[18:] % 3
    cu = next(x for x in u if x); cv = next(x for x in v if x)
    return tuple((u * cu) % 3) + tuple((v * cv) % 3) + tuple((w * cu * cv) % 3)
def tr(v): return v.reshape(3, 3).T.reshape(9)
def images(p):  # role maps on tr(U V W^T): (u,v,w)->(v,w,u),(w,u,v) and transposes (w,v^T,u) ... use the six verified maps
    u, v, w = p[:9], p[9:18], p[18:]
    yield np.concatenate([u, v, w]); yield np.concatenate([v, w, u]); yield np.concatenate([w, u, v])
    yield np.concatenate([tr(w), tr(v), tr(u)]); yield np.concatenate([tr(u), tr(w), tr(v)]); yield np.concatenate([tr(v), tr(u), tr(w)])
pool = {}
for f in FILES:
    rows = [np.array([int(x) for x in l.split()]) % 3 for l in open(f).read().splitlines()[1:] if l.strip()]
    for p in rows:
        for q in images(p):
            # every role image of a rank-one term is a rank-one term, so no check is made here (comment
            # corrected 2 November 2026; it read as if a check were made); store normalised
            pool[norm(q)] = np.array(norm(q))
P = list(pool.values()); PT = [np.einsum('i,j,k->ijk', p[:9], p[9:18], p[18:]) % 3 for p in P]; PS = [int((p != 0).sum()) for p in P]
log({"event": "pool", "size": len(P)})
beam = [(flat_bound(TG), 0, [], TG.copy())]
depth = 0; best_bound = 99; sat_hits = 0
while time.time() - T0 < WALL and depth < 23:
    cand = {}
    for b, s, chosen, R in beam:
        if time.time() - T0 > WALL: break
        used = set(chosen)
        for idx in range(len(P)):
            if idx in used: continue
            R2 = (R - PT[idx]) % 3; fb = flat_bound(R2)
            key = tuple(sorted(chosen + [idx]))
            if key in cand: continue
            cand[key] = (fb, s + PS[idx], list(key), R2)
    if not cand: break
    ranked = sorted(cand.values(), key=lambda x: (x[0], x[1]))[:BW]
    beam = ranked; depth += 1; best_bound = ranked[0][0]
    log({"event": "depth", "depth": depth, "best_bound": best_bound, "best_sup": ranked[0][1], "cands": len(cand)})
    # exact completion attempts when the flattening bound says few products remain
    for fb, s, chosen, R in ranked:
        m_left = 23 - depth
        if fb <= m_left <= 5 and s + 3 * m_left <= 138:
            fixed = [[int(x) for x in P[i]] for i in chosen]
            try:
                r = subprocess.run([PY, os.path.join(HERE, "fixed_worker.py"), json.dumps(fixed), str(m_left), "138", "2000000"], capture_output=True, text=True, timeout=120)
                line = [l for l in r.stdout.splitlines() if l.startswith("{")]; rec = json.loads(line[-1]) if line else {"status": "ERR"}
            except subprocess.TimeoutExpired: rec = {"status": "TIMEOUT"}
            rec.update(event="complete", depth=depth, m=m_left, fixed_sup=s); 
            if rec.get("status") == "SAT":
                sat_hits += 1; fn = os.path.join(OUT, f"beam_sat_s{rec['support']}_{sat_hits}.txt")
                open(fn, "w").write("23\n" + "".join(" ".join(str(v if v < 2 else -1) for v in t) + "\n" for t in rec["scheme"])); rec["file"] = fn
            rec.pop("scheme", None); log(rec)
log({"event": "end", "depth": depth, "best_bound": best_bound, "sat_hits": sat_hits, "beam_sups": [s for _, s, _, _ in beam]})
