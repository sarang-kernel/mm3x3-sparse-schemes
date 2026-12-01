"""Method 107: belief propagation + decimation on the Brent CSP mod 3 (rank 23, 621 ternary variables, 729 cubic-sum factors).
Factor (i,j,k): sum_t u[t,i] v[t,j] w[t,k] = T[i,j,k] (mod 3).  Messages are distributions over F_3; the factor->variable
message is computed exactly via the distribution of each product term (product of three independent F_3 variables) and
prefix/suffix convolutions over the 23 terms (sum mod 3).  Variable beliefs include a sparsity prior P(0)=P0.  Decimation:
after NIT damped iterations fix the DEC most polarised free variables to their argmax; repeat until all fixed.  The final
assignment is checked (violations, support); zero-violation assignments are written as schemes.  Random restarts until wall.
  python bp3_decimate.py outdir wall_seconds seed [P0] [NIT] [DEC]"""
import sys, os, json, time, numpy as np
OUT, WALL, SEED = sys.argv[1], float(sys.argv[2]), int(sys.argv[3])
P0 = float(sys.argv[4]) if len(sys.argv) > 4 else 0.5; CLAMP = (sys.argv[7], int(sys.argv[8])) if len(sys.argv) > 8 else None; NIT = int(sys.argv[5]) if len(sys.argv) > 5 else 40; DEC = int(sys.argv[6]) if len(sys.argv) > 6 else 12
os.makedirs(OUT, exist_ok=True); rng = np.random.default_rng(SEED); T0 = time.time(); LOG = open(os.path.join(OUT, "log.jsonl"), "a")
def log(d): d["t"] = round(time.time() - T0, 1); LOG.write(json.dumps(d) + "\n"); LOG.flush()
R = 23
TG = np.zeros((9, 9, 9), dtype=np.int64)
for i in range(9):
    for j in range(9):
        for k in range(9): TG[i, j, k] = int(i % 3 == j // 3 and j % 3 == k // 3 and k % 3 == i // 3)
tgt = TG.reshape(729)
I = np.repeat(np.arange(9), 81); J = np.tile(np.repeat(np.arange(9), 9), 9); K = np.tile(np.arange(9), 81)   # factor -> (i,j,k)
MUL = (np.arange(3)[:, None] * np.arange(3)[None, :]) % 3                                              # a*b mod 3
def conv(a, b):  # a,b: (...,3) distributions over Z3 -> distribution of sum
    out = np.zeros_like(a)
    for s in range(3):
        for x in range(3): out[..., s] += a[..., x] * b[..., (s - x) % 3]
    return out
def prod_dist(pa, pb):  # distribution of a*b
    out = np.zeros_like(pa)
    for x in range(3):
        for y in range(3): out[..., MUL[x, y]] += pa[..., x] * pb[..., y]
    return out
def run_once():
    # beliefs b[t, c, val]; messages factor->var stored per (factor, slot, t): M[729, 3, 23, 3]
    prior = np.array([P0, (1 - P0) / 2, (1 - P0) / 2])
    fixed = np.full((R, 27), -1); M = np.ones((729, 3, R, 3)) / 3
    if CLAMP:
        rows = np.array([[int(x) % 3 for x in l.split()] for l in open(CLAMP[0]).read().splitlines()[1:] if l.strip()])
        fixed[:CLAMP[1]] = rows[:CLAMP[1]]
    M *= 1 + 0.2 * rng.random(M.shape); M /= M.sum(-1, keepdims=True)
    nfree = R * 27
    while nfree > 0 and time.time() - T0 < WALL:
        for it in range(NIT):
            # variable beliefs from all factor messages: variable (t,c) with c=i (slot0) receives from factors with I==i, etc.
            logb = np.log(prior)[None, None, :].repeat(R, 0).repeat(27, 1).copy()
            for slot, idxarr in enumerate((I, J, K)):
                lm = np.log(M[:, slot, :, :] + 1e-12)                       # (729, 23, 3)
                for c in range(9):
                    logb[:, 9 * slot + c, :] += lm[idxarr == c].sum(0)
            fx = fixed >= 0
            logb[fx] = -30; logb[fx, fixed[fx]] = 0
            B = np.exp(logb - logb.max(-1, keepdims=True)); B /= B.sum(-1, keepdims=True)    # (23,27,3)
            # variable->factor messages (cavity): belief / incoming message
            Mn = np.empty_like(M)
            for slot, idxarr in enumerate((I, J, K)):
                Bs = B[:, 9 * slot + idxarr, :].transpose(1, 0, 2)          # (729,23,3): belief of var in this slot per factor
                cav = Bs / (M[:, slot] + 1e-12); cav /= cav.sum(-1, keepdims=True)
                Mn[:, slot] = cav
            Vu, Vv, Vw = Mn[:, 0], Mn[:, 1], Mn[:, 2]                        # cavity dists of the three vars of each term
            term = prod_dist(prod_dist(Vu, Vv), Vw)                           # (729,23,3) distribution of each term
            pre = np.empty_like(term); suf = np.empty_like(term)
            delta = np.zeros(3); delta[0] = 1
            acc = np.broadcast_to(delta, (729, 3)).copy()
            for t in range(R): pre[:, t] = acc; acc = conv(acc, term[:, t])
            acc = np.broadcast_to(delta, (729, 3)).copy()
            for t in range(R - 1, -1, -1): suf[:, t] = acc; acc = conv(acc, term[:, t])
            rest = conv(pre, suf)                                              # distribution of the sum of the other 22 terms
            need = (tgt[:, None, None] - np.arange(3)[None, None, :]) % 3       # value the term must take for target: (729,1,3)
            # message to u-var: m(x) = sum_{y,z} Vv(y) Vw(z) rest[target - x*y*z]
            Mout = np.empty_like(M)
            for slot in range(3):
                others = [Mn[:, s] for s in range(3) if s != slot]
                pyz = prod_dist(others[0], others[1])                          # dist of product of the other two vars
                m = np.zeros((729, R, 3))
                for x in range(3):
                    for q in range(3):   # term value = x*q
                        tv = MUL[x, q]
                        m[:, :, x] += pyz[:, :, q] * np.take_along_axis(rest, ((tgt[:, None] - tv) % 3)[:, :, None].repeat(R, 1), 2)[:, :, 0]
                m += 1e-9; m /= m.sum(-1, keepdims=True); Mout[:, slot] = m
            M = 0.5 * M + 0.5 * Mout
        # decimate the most polarised free variables
        pol = B.max(-1); pol[fixed >= 0] = -1
        order = np.argsort(pol.reshape(-1))[::-1][:DEC]
        for o in order:
            t, c = divmod(int(o), 27); fixed[t, c] = int(B[t, c].argmax())
        nfree = int((fixed < 0).sum())
        X = np.where(fixed >= 0, fixed, B.argmax(-1))
        Tn = np.einsum('ti,tj,tk->ijk', X[:, :9], X[:, 9:18], X[:, 18:]) % 3
        viol = int((Tn != TG).sum()); sup = int((X != 0).sum())
        log({"event": "decimation", "nfree": nfree, "viol_current_argmax": viol, "sup": sup, "mean_pol": float(pol[pol >= 0].mean()) if nfree else None})
    X = np.where(fixed >= 0, fixed, B.argmax(-1)); Tn = np.einsum('ti,tj,tk->ijk', X[:, :9], X[:, 9:18], X[:, 18:]) % 3
    viol = int((Tn != TG).sum()); sup = int((X != 0).sum())
    return viol, sup, X
restart = 0; best = (9999, None)
while time.time() - T0 < WALL:
    restart += 1; viol, sup, X = run_once()
    log({"event": "restart_end", "restart": restart, "viol": viol, "sup": sup})
    if viol < best[0]: best = (viol, sup)
    if viol == 0:
        fn = os.path.join(OUT, f"bp_zero_s{sup}_r{restart}.txt")
        open(fn, "w").write(f"{R}\n" + "".join(" ".join(str(int(x) if x < 2 else -1) for x in row) + "\n" for row in X)); log({"event": "ZERO", "file": fn, "sup": sup})
log({"event": "end", "restarts": restart, "best_viol_sup": best})
