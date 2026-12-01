"""flipgpu.py -- host driver for the GPU flip-graph walker (flipgpu_kernel.cu), Phase 12, 13 November 2026.

Usage (on the GPU host, inside gpu-run):
    python flipgpu.py --starts starts.npz --p 3 --minutes 15 --out out [options]

starts.npz holds V (n, RMAX, 3, 9) int8 coefficients already reduced mod p (rows past the rank are zero), RANK (n,),
NAME (n,) and WEIGHT (n,) (sampling weights). Walk w starts from start number W0[w] drawn with these weights.

Outputs in --out: records.jsonl (deduplicated recorded states: rank < target, or rank = target with support <=
rec_thr), best.jsonl (the lowest-support target-rank state of the best walks), summary.json (counters, rates,
support histogram of per-walk bests, exact validity check of a random sample of walks and of every record),
ckpt.npz (walk state; every 10 minutes and at the end), progress.jsonl (one line per checkpoint: the time axis of the run),
scramble_best.jsonl (with --scramble, when the scramble reached support <= rec_thr: the 100 lowest such states, kept before
BEST_S is reset).  --max-steps bounds the steps per walk (Block 2 units).
"""
import argparse, glob, hashlib, json, os, site, sys, time
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TGT = {(3 * x + y, 3 * y + z, 3 * z + x) for x in range(3) for y in range(3) for z in range(3)}
LOWRES = 4096  # top rows of REC reserved for states of rank below the target (kernel macro of the same name)


def find_cuda_path():
    """CuPy needs a CUDA root with include/ for NVRTC; use the pip-installed NVIDIA packages when no toolkit exists."""
    if os.environ.get("CUDA_PATH"):
        return os.environ["CUDA_PATH"]
    for sp in site.getsitepackages():
        for cand in sorted(glob.glob(os.path.join(sp, "nvidia", "*"))) + [os.path.join(sp, "nvidia")]:
            if os.path.exists(os.path.join(cand, "include", "cuda_runtime.h")):
                os.environ["CUDA_PATH"] = cand
                return cand
    return None


def pack(v, p):
    """v: (..., 9) ints in 0..p-1 -> uint32 masks."""
    v = np.asarray(v, dtype=np.int64)
    bits = (1 << np.arange(9, dtype=np.int64))
    if p == 3:
        pos = ((v == 1) * bits).sum(-1); neg = ((v == 2) * bits).sum(-1)
        return (pos | (neg << 16)).astype(np.uint32)
    if p == 2:
        return (((v % 2) == 1) * bits).sum(-1).astype(np.uint32)
    raise ValueError(p)


def unpack(m, p):
    m = np.asarray(m, dtype=np.int64)
    e = np.arange(9, dtype=np.int64)
    if p == 3:
        pos = (m[..., None] >> e) & 1; neg = (m[..., None] >> (e + 16)) & 1
        return (pos + 2 * neg).astype(np.int64)
    return ((m[..., None] >> e) & 1).astype(np.int64)


def valid_mod_p(V, r, p):
    """V: (RMAX, 3, 9) coefficients mod p; products 0..r-1 are used. Exact check of all 729 cells mod p."""
    U, W, X = V[:r, 0, :], V[:r, 1, :], V[:r, 2, :]
    T = np.einsum("ta,tb,tc->abc", U, W, X) % p
    tgt = np.zeros((9, 9, 9), dtype=np.int64)
    for a, b, c in TGT:
        tgt[a, b, c] = 1
    return bool((T == tgt).all())


def support_of(V, r):
    return int((V[:r] != 0).sum())


def state_key(V, r):
    rows = sorted(tuple(V[t].reshape(-1).tolist()) for t in range(r))
    return hashlib.sha256(repr(rows).encode()).hexdigest()[:20]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--starts", required=True); ap.add_argument("--p", type=int, default=3)
    ap.add_argument("--nwalk", type=int, default=1 << 18); ap.add_argument("--steps", type=int, default=2000)
    ap.add_argument("--minutes", type=float, default=15.0); ap.add_argument("--tgt", type=int, default=23)
    ap.add_argument("--rank-cap", type=int, default=24); ap.add_argument("--cap", type=int, default=160)
    ap.add_argument("--cap-plus", type=int, default=170); ap.add_argument("--pplus", type=float, default=0.002)
    ap.add_argument("--tmin", type=float, default=0.3); ap.add_argument("--tmax", type=float, default=2.0)
    ap.add_argument("--rec-thr", type=int, default=138); ap.add_argument("--rec-gap", type=int, default=500)
    ap.add_argument("--rec-cap", type=int, default=200000); ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--scramble", type=int, default=0, help="steps at temperature --scramble-t before the run")
    ap.add_argument("--scramble-t", type=float, default=50.0); ap.add_argument("--scramble-cap", type=int, default=160)
    ap.add_argument("--out", default="out"); ap.add_argument("--nbest", type=int, default=200)
    ap.add_argument("--nverify", type=int, default=4096)
    ap.add_argument("--max-steps", type=int, default=0,
                    help="stop after this many steps per walk (0: wall limit only); equal-length Block 2 units (council round 3)")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    open(os.path.join(a.out, "progress.jsonl"), "w").close()   # one run per folder: start the time axis empty
    cuda_path = find_cuda_path()
    import cupy as cp
    duty = float(os.environ.get("GPU_DUTY", "0.5")); mem_gb = float(os.environ.get("GPU_MEM_GB", "8"))
    cp.get_default_memory_pool().set_limit(size=int(mem_gb * 2 ** 30 * 0.9))
    S = np.load(a.starts, allow_pickle=False)
    V0, R0, W0 = S["V"].astype(np.int64) % a.p, S["RANK"].astype(np.int64), S["WEIGHT"].astype(np.float64)
    names = [str(x) for x in S["NAME"]]
    RMAX = V0.shape[1]
    for k in range(len(R0)):
        assert valid_mod_p(V0[k], R0[k], a.p), ("start not valid mod p", names[k])
    src = open(os.path.join(HERE, "flipgpu_kernel.cu")).read()
    assert a.rec_cap > 2 * LOWRES, ("rec_cap must exceed", 2 * LOWRES)
    mod = cp.RawModule(code=src, options=("-DP=%d" % a.p, "-DRMAX=%d" % RMAX, "-DLOWRES=%d" % LOWRES, "--use_fast_math"))
    kern = mod.get_function("walk")
    rng = np.random.default_rng(a.seed)
    nw = a.nwalk
    which = rng.choice(len(R0), size=nw, p=W0 / W0.sum())
    packed0 = pack(V0, a.p)  # (n, RMAX, 3)
    S0 = np.array([support_of(V0[k], R0[k]) for k in range(len(R0))], dtype=np.int64)

    def init_walks(starts_idx):
        Fh = packed0[starts_idx]  # (m, RMAX, 3)
        return Fh, R0[starts_idx], S0[starts_idx]

    Fh, Rh, Sh = init_walks(which)
    F = cp.asarray(np.ascontiguousarray(Fh.transpose(1, 2, 0).reshape(RMAX * 3, nw)), dtype=cp.uint32)
    Rk = cp.asarray(Rh, dtype=cp.int32); Sp = cp.asarray(Sh, dtype=cp.int32)
    RNG = cp.asarray(rng.integers(1, 2 ** 63 - 1, size=nw, dtype=np.int64).astype(np.uint64))
    T = cp.asarray(np.exp(rng.uniform(np.log(a.tmin), np.log(a.tmax), size=nw)).astype(np.float32))
    BEST_S = cp.full(nw, 1 << 30, dtype=cp.int32); BEST_F = cp.zeros((RMAX * 3, nw), dtype=cp.uint32)
    last_rec = cp.full(nw, -(1 << 30), dtype=cp.int32)
    RECW = 4 + 3 * RMAX
    REC = cp.zeros((a.rec_cap, RECW), dtype=cp.uint32); nrec = cp.zeros(2, dtype=cp.int32)
    stats = cp.zeros(8, dtype=cp.uint64)
    block = 128; grid = (nw + block - 1) // block

    def launch(nsteps, temp, cap, cap_plus, pplus, rec_thr, rank_cap):
        kern((grid,), (block,), (F, Rk, Sp, RNG, temp, np.int32(nw), np.int32(nsteps), np.int32(a.tgt), np.int32(rank_cap),
                                np.int32(cap), np.int32(cap_plus), np.float32(pplus), np.int32(rec_thr), np.int32(a.rec_gap),
                                REC, nrec, np.int32(a.rec_cap), BEST_S, BEST_F, stats, last_rec))

    t_start = time.time(); busy = 0.0; busy_scr = 0.0
    seen = {}; recf = open(os.path.join(a.out, "records.jsonl"), "w")
    n_rec_total = 0; n_rec_dropped = [0, 0]; launches = 0; steps_done = 0

    def harvest():
        nonlocal n_rec_total
        n0, n1 = (int(x) for x in nrec.get())
        if n0 == 0 and n1 == 0:
            return
        m0 = min(n0, a.rec_cap - LOWRES); m1 = min(n1, LOWRES)
        n_rec_dropped[0] += n0 - m0; n_rec_dropped[1] += n1 - m1
        H = np.concatenate([REC[a.rec_cap - m1:].get(), REC[:m0].get()]); nrec.fill(0)
        for row in H:
            w, r, sp, it = int(row[0]), int(row[1]), int(row[2]), int(row[3])
            V = unpack(row[4:].reshape(RMAX, 3), a.p)
            k = state_key(V, r)
            n_rec_total += 1
            if k in seen:
                continue
            seen[k] = (r, sp)
            recf.write(json.dumps(dict(key=k, walk=w, rank=r, support=sp, start=names[int(which[w])],
                                       V=V[:r].tolist())) + "\n")
        recf.flush()

    scr_min = None   # lowest best support reached during the scramble, kept before BEST_S is reset (council round 3)
    scr_written = scr_valid = 0
    if a.scramble > 0:  # diversify: hot walk under a support cap; only rank-below-target rows are recorded
        Thot = cp.full(nw, a.scramble_t, dtype=cp.float32)
        done = 0
        while done < a.scramble:
            n = min(a.steps, a.scramble - done); t0 = time.time()
            launch(n, Thot, a.scramble_cap, a.scramble_cap, 0.0, -1, a.rank_cap); cp.cuda.Device().synchronize()
            dt = time.time() - t0; busy += dt; busy_scr += dt; done += n
            harvest()
            time.sleep(dt * (1 - duty) / max(duty, 1e-3))
        bs = int(BEST_S.min()); scr_min = bs if bs < (1 << 30) else None
        if scr_min is not None and scr_min <= a.rec_thr:   # keep the 100 lowest such states before the reset (code review loop W1 N4)
            Bs = BEST_S.get(); BFs = BEST_F.get().reshape(RMAX, 3, nw).transpose(2, 0, 1)
            sel = np.where(Bs <= a.rec_thr)[0]; sel = sel[np.argsort(Bs[sel], kind="stable")][:100]
            with open(os.path.join(a.out, "scramble_best.jsonl"), "w") as fs:
                for w in sel:
                    V = unpack(BFs[w], a.p)
                    ok = bool(valid_mod_p(V, a.tgt, a.p) and support_of(V, a.tgt) == int(Bs[w]))
                    scr_written += 1; scr_valid += ok
                    fs.write(json.dumps(dict(walk=int(w), rank=a.tgt, support=int(Bs[w]), valid=ok,
                                             start=names[int(which[w])], V=V[: a.tgt].tolist())) + "\n")
        BEST_S.fill(1 << 30); stats.fill(0)
    last_ckpt = time.time(); deadline = t_start + a.minutes * 60

    def checkpoint(tag):
        tmp = os.path.join(a.out, "ckpt.tmp.npz")
        np.savez_compressed(tmp, F=F.get(), Rk=Rk.get(), Sp=Sp.get(), RNG=RNG.get(), BEST_S=BEST_S.get(),
                            BEST_F=BEST_F.get(), last_rec=last_rec.get(), T=T.get(), which=which)
        os.replace(tmp, os.path.join(a.out, "ckpt.npz"))
        # progress.jsonl: one line per checkpoint, the time axis of the run (review of 15 November 2026)
        Bc, Rc = BEST_S.get(), Rk.get(); m = Bc < (1 << 30)
        line = dict(tag=tag, wall_s=round(time.time() - t_start, 1), busy_s=round(busy, 1), scramble_busy_s=round(busy_scr, 1),
                    launches=launches,
                    steps_per_walk=steps_done, counters=dict(zip(["flip_try", "no_partner", "accepted", "rejected", "vanish",
                                                                   "merge", "plus"], stats.get().tolist()[:7])),
                    rank_hist={int(k): int(v) for k, v in zip(*np.unique(Rc, return_counts=True))},
                    best_hist={int(k): int(v) for k, v in zip(*np.unique(Bc[m], return_counts=True))},
                    records_total=n_rec_total, records_distinct=len(seen), records_dropped=list(n_rec_dropped))
        with open(os.path.join(a.out, "progress.jsonl"), "a") as fp:
            fp.write(json.dumps(line) + "\n")

    while time.time() < deadline and (a.max_steps <= 0 or steps_done < a.max_steps):
        n = a.steps if a.max_steps <= 0 else min(a.steps, a.max_steps - steps_done)
        t0 = time.time()
        launch(n, T, a.cap, a.cap_plus, a.pplus, a.rec_thr, a.rank_cap)
        cp.cuda.Device().synchronize()
        dt = time.time() - t0; busy += dt; launches += 1; steps_done += n
        harvest()
        if time.time() - last_ckpt > 600:
            checkpoint("periodic"); last_ckpt = time.time()
        time.sleep(dt * (1 - duty) / max(duty, 1e-3))
    harvest(); recf.close(); checkpoint("final")
    # summaries and exact checks
    st = stats.get().tolist(); Rh, Sh, Bh = Rk.get(), Sp.get(), BEST_S.get()
    Fh = F.get().reshape(RMAX, 3, nw).transpose(2, 0, 1); BFh = BEST_F.get().reshape(RMAX, 3, nw).transpose(2, 0, 1)
    vs = rng.choice(nw, size=min(a.nverify, nw), replace=False)
    cur_ok = 0; cur_supp_ok = 0
    for w in vs:
        V = unpack(Fh[w], a.p); r = int(Rh[w])
        cur_ok += valid_mod_p(V, r, a.p); cur_supp_ok += (support_of(V, r) == int(Sh[w]))
    best_ok = 0; nb = 0
    order = np.argsort(Bh)[: a.nbest]
    with open(os.path.join(a.out, "best.jsonl"), "w") as fb:
        for w in order:
            if Bh[w] >= (1 << 30):
                continue
            V = unpack(BFh[w], a.p); r = a.tgt
            ok = valid_mod_p(V, r, a.p) and support_of(V, r) == int(Bh[w]); best_ok += ok; nb += 1
            fb.write(json.dumps(dict(walk=int(w), rank=r, support=int(Bh[w]), valid=bool(ok), start=names[int(which[w])],
                                     V=V[:r].tolist())) + "\n")
    rec_ok = 0; rec_n = 0
    for line in open(os.path.join(a.out, "records.jsonl")):
        d = json.loads(line); V = np.zeros((RMAX, 3, 9), dtype=np.int64); V[: d["rank"]] = np.array(d["V"])
        rec_ok += valid_mod_p(V, d["rank"], a.p) and support_of(V, d["rank"]) == d["support"]; rec_n += 1
    hb = {}
    for b in Bh.tolist():
        if b < (1 << 30):
            hb[b] = hb.get(b, 0) + 1
    wall = time.time() - t_start
    summ = dict(args=vars(a), cuda_path=cuda_path, nwalk=nw, launches=launches, steps_per_walk=steps_done,
                walk_steps=steps_done * nw, wall_s=round(wall, 1), busy_s=round(busy, 1), scramble_busy_s=round(busy_scr, 1),
                walk_steps_per_busy_s=round(steps_done * nw / max(busy - busy_scr, 1e-9)),
                min_recorded_rank=min((v[0] for v in seen.values()), default=None),
                scramble_min_best_support=scr_min, scramble_best_written=scr_written, scramble_best_valid=scr_valid,
                reached_max_steps=bool(a.max_steps > 0 and steps_done >= a.max_steps),
                counters=dict(zip(["flip_try", "no_partner", "accepted", "rejected", "vanish", "merge", "plus"], st[:7])),
                rank_hist={int(k): int(v) for k, v in zip(*np.unique(Rh, return_counts=True))},
                min_rank_now=int(Rh.min()), best_support_hist=dict(sorted(hb.items())),
                walks_reaching_target=int((Bh < (1 << 30)).sum()), min_best_support=int(Bh.min()) if (Bh < (1 << 30)).any() else None,
                records_total=n_rec_total, records_distinct=len(seen), records_dropped_buffer=n_rec_dropped[0], records_dropped_low_rank=n_rec_dropped[1],
                records_by_rank_support=sorted({(v[0], v[1]) for v in seen.values()}),
                verify=dict(sample=len(vs), current_valid=int(cur_ok), current_support_consistent=int(cur_supp_ok),
                            best_written=nb, best_valid=int(best_ok), records=rec_n, records_valid=int(rec_ok)),
                starts=len(R0), start_names=sorted(set(names))[:30])
    json.dump(summ, open(os.path.join(a.out, "summary.json"), "w"), indent=1)
    print(json.dumps({k: summ[k] for k in ["walk_steps", "busy_s", "walk_steps_per_busy_s", "min_best_support", "min_rank_now", "min_recorded_rank",
                                         "records_dropped_buffer", "records_dropped_low_rank", "scramble_min_best_support",
                                         "verify"]}))
    v = summ["verify"]
    if v["current_valid"] < v["sample"] or v["current_support_consistent"] < v["sample"] or \
            v["best_valid"] < v["best_written"] or v["records_valid"] < v["records"]:
        print("EXACT CHECK FAILED", json.dumps(v)); sys.exit(2)


if __name__ == "__main__":
    main()
