"""run_config.py -- run one sub-method configuration of a slice-3 parent algorithm (T31-T40) on the track3c engine.
usage: python run_config.py CONFIG.json control|scored [WALL_OVERRIDE]
CONFIG keys: id, parent, script (parent script in slice3/, or 'track3c/<file>'), core (function name), engine (flipcore
configure dict), consts (module constants to override), control (dict), scored (dict), seed.
The parent algorithm code is imported unchanged; only its module constants, the engine (ring / multipliers / cap / plus
macros) and the start schedule differ.  Results: track3c/results/<id>_<phase>.json; schemes: P11/schemes/<id>_<n>.json.
"""
import importlib.util
import json
import os
import random
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import flipcore as fc  # noqa: E402
import harness  # noqa: E402

sys.modules["flipcore"] = fc
sys.modules["harness"] = harness

BASE = dict(ring="Z", cmax=2, tset=[1, -1], p=3, pplus=0.0)


def load_module(script):
    if script.startswith("track3c/"):
        path = os.path.join(HERE, script[len("track3c/"):])
    else:
        path = os.path.join(fc.S3, script)
    name = os.path.splitext(os.path.basename(path))[0]
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ----------------------------------------------------------------------------------------------------------- controls
def deep_control(seed, K, hi, lo):
    """a support-139 class (allowed start, chosen by seed) walked by K random integer flips (|entry| <= 2, t = +-1) confined
    to support <= hi, then continued until support >= lo.  Built with the base engine, then converted to the config ring."""
    fc.configure(BASE)
    rng = random.Random(seed)
    nm = fc.CLASSES139[seed % 4]
    st = fc.State(fc.load_start(nm))
    fc.random_walk(st, K, rng, cap_supp=hi)
    extra = 0
    while st.supp < lo and extra < 200000:
        fc.random_walk(st, 50, rng, cap_supp=hi)
        extra += 50
    assert fc.valid_int(st.prods())
    return nm, st.prods(), st.supp


def hks_control(seed, lo, hi):
    fc.configure(BASE)
    pool = harness.hks_pool(lo, hi)
    rng = random.Random(seed)
    i = pool[rng.randrange(len(pool))]
    return "hks%d" % i, fc.hks_scheme(i), int(fc.hks_supports()[i])


# ----------------------------------------------------------------------------------------------------------- starts
def expand_starts(specs, rng):
    out = []
    sup = None
    for sp in specs:
        if "file" in sp:
            out.append((sp["file"], lambda nm=sp["file"]: fc.load_start(nm)))
        elif "hks" in sp:
            out.append(("hks%d" % sp["hks"], lambda i=sp["hks"]: fc.hks_scheme(i)))
        elif "hks_range" in sp:
            if sup is None:
                sup = fc.hks_supports()
            lo, hi = sp["hks_range"]
            idx = harness.hks_pool(lo, hi)
            if sp.get("order", "random") == "support":
                idx.sort(key=lambda i: (int(sup[i]), rng.random()))
            else:
                rng.shuffle(idx)
            if sp.get("n"):
                idx = idx[: sp["n"]]
            out += [("hks%d" % i, (lambda i=i: fc.hks_scheme(i))) for i in idx]
    return out


# ----------------------------------------------------------------------------------------------------------- baseline
def baseline_greedy(st, rec, deadline, rng):
    """calibration baseline (not a registered method): steepest descent + breadth-first plateau exit search (300 states),
    3-flip random kick from the best state when stuck."""
    best = st.copy()
    rec.see(st)
    from collections import deque
    kicks = 0
    while time.time() < deadline:
        c = harness.evals(st)
        if not c:
            break
        dmin = min(e[0] for _, e in c)
        if dmin < 0:
            pick = [x for x in c if x[1][0] == dmin]
            mv, ev = pick[rng.randrange(len(pick))]
            st.apply(mv, ev)
            rec.see(st)
            rec.steps += 1
            if st.supp < best.supp:
                best = st.copy()
            continue
        seen = {hash(st.canon())}
        Q = deque([st])
        ex = None
        while Q and len(seen) < 300 and ex is None and time.time() < deadline:
            s = Q.popleft()
            for mv, ev in harness.evals(s):
                if ev[0] > 0:
                    continue
                s2 = s.copy()
                s2.apply(mv, ev)
                rec.see(s2)
                rec.steps += 1
                if ev[0] < 0:
                    ex = s2
                    break
                h = hash(s2.canon())
                if h not in seen:
                    seen.add(h)
                    Q.append(s2)
        if ex is not None:
            st = ex
            if st.supp < best.supp:
                best = st.copy()
            continue
        st = best.copy()
        fc.random_walk(st, 3, rng)
        rec.see(st)
        kicks += 1
    return dict(kicks=kicks)


# ----------------------------------------------------------------------------------------------------------- main
def call_core(M, cfg, st, rec, dl, rng):
    core = cfg["core"]
    if core == "baseline":
        return baseline_greedy(st, rec, dl, rng)
    fn = getattr(M, core)
    if core == "wl":
        return fn(st, rec, dl, rng, st.supp + int(cfg.get("wl_window", getattr(M, "W", 12))))
    if core == "gww":
        return fn([st.copy() for _ in range(M.N)], rec, dl, rng)
    if core == "grasp":
        base = st.prods()
        return fn([lambda: [list(p) for p in base]], rec, dl, rng)
    return fn(st, rec, dl, rng)


def main():
    cfg = json.load(open(sys.argv[1]))
    phase = sys.argv[2]
    mid = cfg["id"]
    seed = int(cfg.get("seed", 0)) + (0 if phase == "scored" else 1000)
    rng = random.Random(seed)
    M = load_module(cfg["script"]) if cfg["core"] != "baseline" else None
    for k, v in cfg.get("consts", {}).items():
        setattr(M, k, v)
    info = dict(config_id=mid, phase=phase, seed=seed)
    tag = mid + "_" + phase
    if phase == "control":
        cc = cfg["control"]
        wall = float(sys.argv[3]) if len(sys.argv) > 3 else float(cc["wall"])
        insts = []
        ilist = cc["instances"]
        if ilist == "control_set":
            ilist = json.load(open(os.path.join(HERE, "control_set.json")))["instances"]
        targets = []
        for q, inst in enumerate(ilist):
            targets.append(int(inst.get("target", cc.get("target", 139))))
            if inst["kind"] == "hksidx":
                fc.configure(BASE)
                insts.append(("hks%d" % inst["hks"], fc.hks_scheme(inst["hks"]), int(fc.hks_supports()[inst["hks"]])))
            elif inst["kind"] == "deep":
                insts.append(deep_control(inst["seed"], inst["K"], inst["hi"], inst["lo"]))
            elif inst["kind"] == "hks":
                insts.append(hks_control(inst["seed"], inst["lo"], inst["hi"]))
        fc.configure(cfg.get("engine", BASE))
        recs = []
        per = wall / len(insts)
        t0 = time.time()
        allrec = fc.Recorder(tag)
        for q, (nm, prods, s0) in enumerate(insts):
            rec = fc.Recorder(tag + "_%d" % q)
            st = fc.State(prods)
            dl = min(t0 + per * (q + 1), time.time() + per)
            out = call_core(M, cfg, st, rec, dl, rng) or {}
            sm = rec.summary()
            ok = rec.best <= targets[q]
            if ok and fc.RING == "F":
                ok = fc.valid_int(fc.lift_sym(rec.best_prods))
            sm.update(instance=nm, start_support=s0, target=targets[q], passed=ok, out=out)
            recs.append(sm)
            allrec.low.update(rec.low)
            allrec.reduced.update(rec.reduced)
            allrec.best = min(allrec.best, rec.best)
        npass = sum(1 for r in recs if r["passed"])
        info.update(instances=recs, n_passed=npass, n_instances=len(recs),
                    control_passed=npass >= int(cc.get("need", len(recs))), wall_budget_s=wall,
                    cpu_s=round(time.process_time(), 1))
        saved = []
        if allrec.low or allrec.reduced:
            saved, _ = fc.save_candidates(mid, allrec, os.path.join(HERE, "out", tag), max139=0)
        info["saved"] = saved
    else:
        sc = cfg["scored"]
        wall = float(sys.argv[3]) if len(sys.argv) > 3 else float(sc["wall"])
        fc.configure(cfg.get("engine", BASE))
        rec = fc.Recorder(tag)
        deadline = time.time() + wall
        starts = expand_starts(sc["starts"], rng)
        used = []
        mode = sc.get("mode", "sequential")
        if mode == "sequential":
            q = 0
            while time.time() < deadline and not fc.stop_requested() and q < 100000:
                nm, fn = starts[q % len(starts)]
                q += 1
                st = fc.State(fn())
                if not st.pairs() and fc.PPLUS == 0:
                    used.append([nm, st.supp, "no flips"])
                    if q > 3 * len(starts):
                        break
                    continue
                r0 = fc.Recorder(tag + "_start")
                b0 = rec.best
                dl = min(deadline, time.time() + float(sc["per_start_s"]))
                out = call_core(M, cfg, st, rec, dl, rng) or {}
                used.append([nm, int(fc.State(fn()).supp), out if len(json.dumps(out, default=str)) < 400 else "..."])
        elif mode == "population":
            pool = []
            for nm, fn in starts:
                st = fc.State(fn())
                if st.pairs() or fc.PPLUS > 0:
                    pool.append(st)
            while time.time() < deadline and not fc.stop_requested():
                rng.shuffle(pool)
                pop = [s.copy() for s in pool[: M.N]]
                while len(pop) < M.N:
                    pop.append(pool[rng.randrange(len(pool))].copy())
                out = M.gww(pop, rec, min(deadline, time.time() + float(sc["per_start_s"])), rng)
                used.append(out)
            info["pool"] = len(pool)
        elif mode == "pool":
            pool = [fn for nm, fn in starts]
            out = M.grasp(pool, rec, deadline, rng)
            used.append(dict(iterations=out, pool=len(pool)))
        info["starts_used"] = used[:400]
        info["n_starts_used"] = len(used)
        sm = rec.summary()
        info.update(sm)
        info["cpu_s"] = round(time.process_time(), 1)
        saved, lift_stats = fc.save_candidates(mid, rec, os.path.join(HERE, "out", tag), max139=5)
        info["saved"] = saved
        info["lift_stats"] = lift_stats
        info["best_valid"] = fc.valid_int(rec.best_prods) if (rec.best_prods and fc.RING != "F") else None
        info["cpu_s_total"] = round(time.process_time(), 1)
    info["engine"] = dict(fc.CFG)
    info["consts"] = cfg.get("consts", {})
    os.makedirs(os.path.join(HERE, "results"), exist_ok=True)
    json.dump(info, open(os.path.join(HERE, "results", "%s.json" % tag), "w"), indent=1, default=str)
    print(json.dumps({k: info.get(k) for k in ("config_id", "phase", "best_support", "n_le138", "n_reductions",
                                               "n_distinct139", "n_passed", "control_passed", "cpu_s")}), flush=True)


if __name__ == "__main__":
    main()
