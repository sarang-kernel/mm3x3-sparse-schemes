"""submethods.py -- configurations T01.cN .. T10.cN of the Phase 10 strict algorithms (Phase 11 sub-method track).

Usage: python submethods.py CONFIG_ID        runs one configuration (wall cap from CONFIGS), writes out/<id>.jsonl,
                                              out/<id>.summary.json and schemes/<id>_<n>.json (support <= 139 or rank <= 22)
       python submethods.py --list           prints the configuration table as JSON
Every configuration first runs its positive control (a known valid object of comparable difficulty re-found without
being told the answer); every scheme kept is verified exactly here and again by verify.py afterwards.
"""
import itertools
import json
import os
import random
import sys
import time
from fractions import Fraction as F

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C  # noqa: E402
from common import F138, supp, clean  # noqa: E402
import tlib as L  # noqa: E402
import pv_tools as PV  # noqa: E402
import screen_states as SS  # noqa: E402
import qpattern_rebuild as QR  # noqa: E402
import rank_deficiency as RD  # noqa: E402


# ------------------------------------------------------------------ inputs
def coll_low(lo=139, hi=142):
    return [(lab, s) for lab, s in L.sp() if supp(s) <= hi and supp(s) >= lo]


def inputs(spec):
    kind, *a = spec.split(":")
    if kind == "unscr":
        return L.unscr()
    if kind == "sp":
        return L.sp(tuple(a[0].split(","))) if a else L.sp()
    if kind == "rest":
        return L.rest()
    if kind == "comp":
        return L.comp(int(a[0]), int(a[1]))
    if kind == "comps":  # several rings: comps:3/142,24/142
        return itertools.chain(*[L.comp(int(x.split("/")[0]), int(x.split("/")[1])) for x in a[0].split(",")])
    if kind == "bilrcomp":
        return L.bilrcomp()
    if kind == "starts":
        return [(nm, C.load_start(nm)) for nm in a[0].split(",")]
    if kind == "coll":
        return coll_low(int(a[0]), int(a[1]))
    raise ValueError(spec)


def ctl_degenerate_scheme():
    """a collection scheme whose single max-count degeneration is a valid support-139 limit in the Phase 10 screen."""
    for p in ("p0", "p1", "p2", "p3"):
        for rec in map(json.loads, open(os.path.join(C.P10, "screen", f"HKS_den1_{p}_0_1000.jsonl"))):
            dg = rec.get("degeneration", {})
            if dg.get("limit_valid") and dg.get("limit_support") == 139 and dg.get("limit_rank") == 23:
                S, _ = C.hks(p)
                return f"HKS_{p}:{rec['index']}", S[rec["index"]]
    return None, None


# ------------------------------------------------------------------ T01 admissible sub-patterns + exact solver
def ctl_t01():
    s = C.load_start("smirnov139")
    sols, why = SS.subpatterns(s, 139, 2)
    sols138, why138 = SS.subpatterns(s, 138, 2)
    ok = False
    if sols:
        pos = L.positions(s)
        r = L.run_pattern([pos[i] for i in sols[0]], timeout=120)
        ok = r["status"] == "solved" and F138.valid_exact(r["schemes"][0]) and supp(clean(r["schemes"][0])) == 139
    return dict(passed=bool(ok and not sols138), what="Smirnov 139: the sub-pattern IP at budget 139 returns its own pattern and "
                f"the exact solver rebuilds a valid 139 from the pattern alone ({ok}); at budget 138 the IP is {why138}")


def t01(cfg, run):
    seen, stops = set(), {}
    n = uniq = 0
    for lab, s in inputs(cfg["inp"]):
        if run.out_of_time():
            break
        n += 1
        ek = tuple(L.positions(s))
        if ek in seen:
            continue
        seen.add(ek)
        k = L.pat_key(s)
        if k in seen:
            continue
        seen.add(k); uniq += 1
        sols, why = SS.subpatterns(s, cfg["budget"], cfg.get("maxsol", 5), tlimit=30)
        stops[why] = stops.get(why, 0) + 1
        pos = L.positions(s)
        for keep in sols:
            r = L.run_pattern([pos[i] for i in keep], timeout=cfg.get("solver_timeout", 120))
            run.rec(dict(input=lab, size=len(keep), status=r["status"], reason=r.get("reason", "")))
            run.bump("pattern_" + r["status"])
            if r["status"] == "solved":
                run.see(r["schemes"][0], lab)
    run.stats.update(states_read=n, unique_patterns=uniq, ip_stop=stops)
    return dict(complete=not run.out_of_time())


# ------------------------------------------------------------------ T02 toric degeneration with exact limits
def ctl_t02():
    lab, s = ctl_degenerate_scheme()
    coords, Kf, _ = L.bin_struct(s)
    V = L.degen(Kf)
    lim, ok = L.limit(s, coords, V) if V else (None, False)
    return dict(passed=bool(ok and supp(lim) == 139), what=f"{lab} (support {supp(s)}): the max-count LP direction gives an exactly "
                f"valid limit of support {supp(lim) if ok else None} (a support-139 scheme recovered from a support-raised one)")


def t02(cfg, run):
    rng = np.random.default_rng(cfg.get("seed", 11))
    n, low = 0, None
    for lab, s in inputs(cfg["inp"]):
        if run.out_of_time():
            break
        n += 1
        coords, Kf, _ = L.bin_struct(s)
        nn = len(coords)
        dirs = []
        V = L.degen(Kf)
        if V:
            dirs.append(V)
        if cfg["mode"] == "random":
            for _ in range(cfg["nw"]):
                V = L.degen(Kf, rng.uniform(0.05, 1.0, nn) ** 3)
                if V:
                    dirs.append(V)
        elif cfg["mode"] == "percoef":
            covered = set(dirs[0]) if dirs else set()
            if dirs:
                for i in range(nn):
                    if i in covered:
                        continue
                    V = L.degen(Kf, force=[i])
                    if V:
                        dirs.append(V); covered |= set(V)
        tried = set()
        for V in dirs:
            if tuple(V) in tried:
                continue
            tried.add(tuple(V))
            run.bump("directions")
            lim, ok = L.limit(s, coords, V)
            if ok:
                run.bump("valid_limits")
                run.see(lim, lab)
                low = supp(lim) if low is None else min(low, supp(lim))
        if n % 200 == 0:
            run.rec(dict(read=n, lowest_valid_limit=low, t=round(time.time() - run.t0)))
    run.stats.update(schemes_read=n, lowest_valid_limit=low)
    return dict(complete=not run.out_of_time())


# ------------------------------------------------------------------ T03 special points + flips there
def ctl_t03():
    for rec in map(json.loads, open(os.path.join(C.P10, "special", "special_HKS.jsonl"))):
        if rec.get("status") == "solved":
            S, _ = C.hks(rec["dump"].split("_")[-1])
            s = S[rec["index"]]
            a, b = rec["pair"]
            r = L.run_pattern(L.positions(s), L.special_conditions(s, a, b, rec["slot"]), timeout=240)
            ok = r["status"] == "solved" and F138.valid_exact(r["schemes"][0])
            if ok:
                x = r["schemes"][0]
                prop = PV.same_support_pairs(x)
                ok = ok and flipq_prop(x, a, b, rec["slot"])
            return dict(passed=bool(ok), what=f"{rec['dump']}:{rec['index']} pair {rec['pair']} slot {rec['slot']}: the special point "
                        f"(slot made proportional) is re-solved on the full variety and verified ({ok})")
    return dict(passed=False, what="no solved Phase 10 candidate found")


def flipq_prop(x, a, b, k):
    return L.flipq.prop(tuple(x[a][9 * k:9 * k + 9]), tuple(x[b][9 * k:9 * k + 9])) is not None


def special_candidates_p10():
    for part in ("r0", "r1"):
        S, _ = C.hks(part)
        for rec in map(json.loads, open(os.path.join(C.P10, "screen", f"HKS_den1_{part}_0_6688.jsonl"))):
            for spc in rec.get("special", []):
                yield f"HKS_{part}:{rec['index']}", S[rec["index"]], spc["pair"][0], spc["pair"][1], spc["slot"]


def special_candidates_scan(spec, run):
    for lab, s in inputs(spec):
        if run.out_of_time():
            return
        run.bump("schemes_read")
        pairs = PV.same_support_pairs(s)
        if not pairs:
            continue
        st = PV.structure(s)
        for (a, b, k, S) in pairs:
            r = PV.solve_point(s, st, PV.conditions(s, st, a, b, k, S))
            if r is None or r == "generic":
                continue
            run.bump("candidates")
            yield lab, s, a, b, k


def t03(cfg, run):
    src = special_candidates_p10() if cfg["inp"] == "p10special" else special_candidates_scan(cfg["inp"], run)
    low = None
    for lab, s, a, b, k in src:
        if run.out_of_time():
            break
        run.bump("solved_attempts")
        r = L.run_pattern(L.positions(s), L.special_conditions(s, a, b, k), timeout=cfg.get("solver_timeout", 90))
        run.bump("point_" + r["status"])
        item = dict(input=lab, pair=[a, b], slot=k, status=r["status"], reason=r.get("reason", ""))
        if r["status"] == "solved":
            x = r["schemes"][0]
            nst, lo, why = L.explore(x, cfg["cap"], cfg["depth"], cfg["maxstates"], run, lab, deadline=run.deadline)
            item.update(explored=nst, lowest=lo, stop=why)
            run.bump("flip_states", nst)
            if lo is not None:
                low = lo if low is None else min(low, lo)
        run.rec(item)
    run.stats.update(lowest_flip_state=low)
    return dict(complete=not run.out_of_time())


# ------------------------------------------------------------------ T04 / T09 pattern rebuild over Q
def interacting_subsets(s, K):
    cells = F138.cells(s)
    share = set()
    for cl, ts in cells.items():
        for x, y in itertools.combinations(sorted(set(ts)), 2):
            share.add((x, y))
    return [c for c in itertools.combinations(range(len(s)), K) if all(p in share for p in itertools.combinations(c, 2))]


def connected_subsets(s, K):
    """K-subsets whose product-interaction graph (two products interact when they share a tensor cell) is connected."""
    cells = F138.cells(s)
    adj = {t: set() for t in range(len(s))}
    for cl, ts in cells.items():
        for x, y in itertools.combinations(sorted(set(ts)), 2):
            adj[x].add(y); adj[y].add(x)
    out = []
    for c in itertools.combinations(range(len(s)), K):
        cs, seen, st = set(c), {c[0]}, [c[0]]
        while st:
            v = st.pop()
            for w in adj[v] & cs:
                if w not in seen:
                    seen.add(w); st.append(w)
        if len(seen) == K:
            out.append(c)
    return out


def ctl_t04():
    s = C.load_start("smirnov139")
    sub = interacting_subsets(s, 3)[0]
    pats, status, fs = QR.rebuild_ilp(s, list(sub), 139, 3, True, tlimit=120)
    ok = False
    for P in pats:
        r = L.run_pattern(P, timeout=180)
        if r["status"] == "solved" and F138.valid_exact(r["schemes"][0]):
            ok = True; break
    return dict(passed=ok, what=f"Smirnov 139 with the interacting products {list(sub)} freed: the rebuild IP at budget 139 ({status}, "
                f"{len(pats)} patterns) and the exact solver re-complete a valid scheme ({ok})")


def ctl_t09():
    s = split_ctl()
    n = len(s)
    pats, status, fs = QR.rebuild_ilp(s, [n - 2, n - 1], 139, 3, True, tlimit=120, need_vanish=1)
    ok = False
    for P in pats:
        r = L.run_pattern(P, timeout=180)
        if r["status"] == "solved" and F138.valid_exact(r["schemes"][0]) and len(clean(r["schemes"][0])) == 23:
            ok = True; break
    return dict(passed=ok, what=f"rank-24 split of Smirnov 139: freeing the two halves with one forced to vanish, the IP ({status}) and "
                f"the solver return a valid rank-23 scheme ({ok})")


def split_ctl():
    s = C.load_start("smirnov139")
    t = max(range(len(s)), key=lambda t: sum(1 for x in s[t][18:27] if x))
    return L.split_product(s, t)


def t04(cfg, run):
    rnd = random.Random(cfg.get("seed", 5))
    feas = 0
    nsub = 0
    for lab, s in inputs(cfg["inp"]):
        if run.out_of_time():
            break
        if cfg["subsets"] == "all":
            subs = list(itertools.combinations(range(len(s)), cfg["K"]))
        elif cfg["subsets"] == "interacting":
            subs = interacting_subsets(s, cfg["K"]); rnd.shuffle(subs)
        elif cfg["subsets"] == "connected":
            subs = connected_subsets(s, cfg["K"]); rnd.shuffle(subs)
            run.bump("connected_subsets_available", len(subs))
        else:
            subs = list(itertools.combinations(range(len(s)), cfg["K"])); rnd.shuffle(subs)
        if cfg.get("nsample"):
            subs = subs[:cfg["nsample"]]
        for fr in subs:
            if run.out_of_time():
                break
            t0 = time.time()
            pats, status, fs = QR.rebuild_ilp(s, list(fr), cfg["budget"], cfg.get("maxsol", 3), True, tlimit=cfg.get("tlimit", 120),
                                              need_vanish=cfg.get("need_vanish", 0))
            nsub += 1
            run.bump("ilp_" + status.replace(" ", "_"))
            res = []
            for P in pats:
                feas += 1
                r = L.run_pattern(P, timeout=cfg.get("solver_timeout", 120))
                res.append(dict(size=len(P), status=r["status"], reason=r.get("reason", "")))
                run.bump("pattern_" + r["status"])
                if r["status"] == "solved":
                    run.see(r["schemes"][0], f"{lab}:{list(fr)}")
            run.rec(dict(input=lab, freed=list(fr), ilp=status, patterns=res, seconds=round(time.time() - t0, 1)))
    run.stats.update(subsets_done=nsub, feasible_patterns=feas)
    return dict(complete=not run.out_of_time())


# ------------------------------------------------------------------ T05 iterated toric descent
def ctl_t05():
    lab, s = ctl_degenerate_scheme()
    fin, path = L.descend_fast(s, 6, np.random.default_rng(0))
    return dict(passed=bool(F138.valid_exact(fin) and supp(fin) <= 139), what=f"{lab}: descent path {path} ends at a valid scheme of "
                f"support {supp(fin)}")


def t05(cfg, run):
    n, low, hist = 0, None, {}
    for lab, s in inputs(cfg["inp"]):
        if run.out_of_time():
            break
        n += 1
        fin, path = L.descend_fast(s, cfg["tries"], np.random.default_rng(n), sub_maxsol=cfg.get("sub_maxsol", 3),
                                   use_sub=cfg.get("use_sub", True), deadline=run.deadline)
        ok = F138.valid_exact(fin)
        if ok:
            run.see(fin, lab)
            low = supp(fin) if low is None else min(low, supp(fin))
            hist[supp(fin)] = hist.get(supp(fin), 0) + 1
        run.rec(dict(input=lab, path=path, final=supp(fin), valid=ok))
    run.stats.update(schemes_descended=n, lowest_final=low, final_hist={str(k): v for k, v in sorted(hist.items())})
    return dict(complete=not run.out_of_time())


# ------------------------------------------------------------------ T06 descent alternating toric steps and special-point flips
def special_flip_step(s, plateau_ok, run):
    cur = supp(s)
    st = PV.structure(s)
    best = None
    for (a, b, k, S) in PV.same_support_pairs(s):
        if run.out_of_time():
            break
        if st["other"]:
            r = L.run_pattern(L.positions(s), L.special_conditions(s, a, b, k), 60)
            if r["status"] != "solved":
                continue
            pt = r["schemes"][0]
        else:
            pt = PV.solve_point(s, st, PV.conditions(s, st, a, b, k, S))
            if pt is None or pt == "generic":
                continue
        if not F138.valid_exact(pt):
            continue
        for nb in L.flipq.neighbours(L.as_flip(pt), cur):
            sp_ = L.flipq.supp(nb)
            if best is None or sp_ < best[0]:
                best = (sp_, nb)
    if best is None:
        return None
    if best[0] < cur or (best[0] == cur and plateau_ok):
        x = clean(L.from_flip(best[1]))
        if F138.valid_exact(x):
            return x
    return None


def descent2(s, plateau, maxrounds, rng, run):
    path, cur, plat = [("start", supp(s))], s, 0
    for _ in range(maxrounds):
        if run.out_of_time():
            break
        nxt, p = L.descend_fast(cur, 4, rng, deadline=run.deadline)
        if supp(nxt) < supp(cur):
            cur = nxt; path.append(("toric", supp(cur))); continue
        y = special_flip_step(cur, plat < plateau, run)
        if y is None:
            break
        if supp(y) == supp(cur):
            plat += 1
        cur = y; path.append(("special_flip", supp(cur)))
    return cur, path


def p10_special_idx():
    for p in ("p0", "p1", "p2", "p3"):
        S, _ = C.hks(p)
        for i in json.load(open(os.path.join(C.P10, "descent", f"special_idx_{p}.json"))):
            yield f"HKS_{p}:{i}", S[i]


def ctl_t06():
    lab, s = ctl_degenerate_scheme()

    class R_:
        deadline = time.time() + 600
        def out_of_time(self):
            return time.time() > self.deadline
    fin, path = descent2(s, 3, 10, np.random.default_rng(0), R_())
    return dict(passed=bool(F138.valid_exact(fin) and supp(fin) <= 139), what=f"{lab}: alternating descent path {path} ends at a valid "
                f"scheme of support {supp(fin)}")


def t06(cfg, run):
    src = p10_special_idx() if cfg["inp"] == "p10special_idx" else inputs(cfg["inp"])
    n, low, hist = 0, None, {}
    for lab, s in src:
        if run.out_of_time():
            break
        n += 1
        fin, path = descent2(s, cfg["plateau"], cfg["maxrounds"], np.random.default_rng(n), run)
        ok = F138.valid_exact(fin)
        if ok:
            run.see(fin, lab)
            low = supp(fin) if low is None else min(low, supp(fin))
            hist[supp(fin)] = hist.get(supp(fin), 0) + 1
        run.rec(dict(input=lab, path=path, final=supp(fin), valid=ok))
    run.stats.update(schemes_run=n, lowest_final=low, final_hist={str(k): v for k, v in sorted(hist.items())})
    return dict(complete=not run.out_of_time())


# ------------------------------------------------------------------ T07 rank 22: merges at special points
def merge_pairs(s):
    out = []
    for a in range(len(s)):
        for b in range(a + 1, len(s)):
            ks = [k for k in range(3) if [e for e in range(9) if s[a][9 * k + e]] == [e for e in range(9) if s[b][9 * k + e]]]
            for k1, k2 in itertools.combinations(ks, 2):
                out.append((a, b, k1, k2))
    return out


def try_merge(s, a, b, k1, k2, st_cache, timeout):
    conds = []
    for k in (k1, k2):
        if sum(1 for e in range(9) if s[a][9 * k + e]) >= 2:
            conds += L.special_conditions(s, a, b, k)
    if not conds:
        pt = s
    else:
        if "st" not in st_cache:
            st_cache["st"] = PV.structure(s)
        st = st_cache["st"]
        pv = []
        for k in (k1, k2):
            S = [e for e in range(9) if s[a][9 * k + e]]
            if len(S) >= 2:
                pv += PV.conditions(s, st, a, b, k, S)
        pt = PV.solve_point(s, st, pv)
        if pt is None:
            return "no point", None
        if pt == "generic":
            pt = s
        if not F138.valid_exact(pt):
            r = L.run_pattern(L.positions(s), conds, timeout)
            if r["status"] != "solved":
                return "full variety " + r["status"], None
            pt = r["schemes"][0]
    red = clean(PV.merge_products(pt, a, b, [k1, k2]))
    return ("merged" if F138.valid_exact(red) else "merge invalid"), red


def ctl_t07():
    s = split_ctl()
    hits = []
    for (a, b, k1, k2) in merge_pairs(s):
        st, red = try_merge(s, a, b, k1, k2, {}, 60)
        if st == "merged":
            hits.append((a, b, len(red), supp(red)))
    ok = any(h[2] == 23 for h in hits)
    return dict(passed=ok, what=f"rank-24 split of Smirnov 139: merge pairs found {hits[:3]} (a merge back to a valid rank-23 scheme: {ok})")


def t07(cfg, run):
    n = 0
    for lab, s in inputs(cfg["inp"]):
        if run.out_of_time():
            break
        n += 1
        mp = merge_pairs(s)
        if not mp:
            continue
        run.bump("schemes_with_pairs")
        cache = {}
        for (a, b, k1, k2) in mp:
            run.bump("merge_candidates")
            st, red = try_merge(s, a, b, k1, k2, cache, cfg.get("solver_timeout", 90))
            run.bump("merge_" + st.replace(" ", "_"))
            run.rec(dict(input=lab, pair=[a, b], slots=[k1, k2], status=st))
            if st == "merged":
                run.see(red, lab)
    run.stats.update(schemes_read=n)
    return dict(complete=not run.out_of_time())


# ------------------------------------------------------------------ T08 rank 22: product-vanishing degeneration
def ctl_t08():
    s = L.add_cancelling_pair(C.load_start("smirnov139"))
    coords, Kf, _ = L.bin_struct(s)
    force = [i for i, (t, c) in enumerate(coords) if t == len(s) - 1]
    V = L.degen(Kf, force=force)
    lim, ok = L.limit(s, coords, V) if V else (None, False)
    return dict(passed=bool(ok and len(lim) < len(s)), what=f"Smirnov 139 plus a cancelling pair (rank 25): forcing the last product to "
                f"vanish gives a valid limit of rank {len(lim) if ok else None}")


def t08(cfg, run):
    n = 0
    for lab, s in inputs(cfg["inp"]):
        if run.out_of_time():
            break
        n += 1
        bases = [s]
        if cfg.get("twostage"):
            coords, Kf, _ = L.bin_struct(s)
            V = L.degen(Kf)
            if V:
                lim, ok = L.limit(s, coords, V)
                if ok:
                    bases = [lim]; run.bump("valid_first_stage")
        for x in bases:
            coords, Kf, _ = L.bin_struct(x)
            for t in range(len(x)):
                force = [i for i, (tt, c) in enumerate(coords) if tt == t]
                V = L.degen(Kf, force=force)
                if not V:
                    continue
                run.bump("vanishing_directions")
                lim, ok = L.limit(x, coords, V)
                run.rec(dict(input=lab, product=t, valid=ok, rank=len(lim), support=supp(lim)))
                if ok:
                    run.bump("valid_vanishing_limits")
                    run.see(lim, lab)
    run.stats.update(schemes_read=n)
    return dict(complete=not run.out_of_time())


# ------------------------------------------------------------------ T10 local rank test with exact cores
def rank_test(rows, Ks, chunk=6000):
    fl = RD.flattenings(rows)
    out = {}
    for K in Ks:
        subs_all = np.array(list(itertools.combinations(range(len(rows)), K)))
        cand, fp = [], 0
        for c0 in range(0, len(subs_all), chunk):
            subs = subs_all[c0:c0 + chunk]
            passing = np.ones(len(subs), dtype=bool)
            for f in fl:
                Ssum = f[subs].sum(axis=1)
                sv = np.linalg.svd(Ssum, compute_uv=False)
                rk = (sv > 1e-9 * np.maximum(1.0, sv[:, :1])).sum(axis=1)
                passing &= rk <= K - 1
            fp += int(passing.sum())
            for idx in np.nonzero(passing)[0]:
                sub = [int(x) for x in subs[idx]]
                if all(RD.exact_rank(rows, sub, w) <= K - 1 for w in range(3)):
                    cand.append(sub)
        out[K] = dict(subsets=int(len(subs_all)), float_pass=fp, exact_pass=cand, core=[RD.core_decision(rows, c) for c in cand])
    return out


def ctl_t10():
    s = split_ctl()
    r = rank_test(s, [2, 3])
    n = len(s)
    ok = [n - 2, n - 1] in r[2]["exact_pass"] and "rank K-1 possible" in r[2]["core"]
    return dict(passed=bool(ok), what=f"rank-24 split of Smirnov 139: K=2 exact passes {r[2]['exact_pass']} cores {r[2]['core']}, "
                f"K=3 passes {len(r[3]['exact_pass'])}")


def t10(cfg, run):
    n = 0
    for lab, s in inputs(cfg["inp"]):
        if run.out_of_time():
            break
        n += 1
        r = rank_test(s, cfg["Ks"])
        for K, v in r.items():
            run.bump(f"K{K}_subsets", v["subsets"]); run.bump(f"K{K}_float_pass", v["float_pass"])
            run.bump(f"K{K}_exact_pass", len(v["exact_pass"]))
            for c in v["core"]:
                run.bump(f"K{K}_core_" + c.replace(" ", "_").replace(">=", "ge").replace("-", "m"))
            if v["exact_pass"]:
                run.rec(dict(input=lab, K=K, exact_pass=v["exact_pass"], core=v["core"]))
    run.stats.update(schemes_read=n)
    return dict(complete=not run.out_of_time())


# ------------------------------------------------------------------ configuration table
M = 60
CONFIGS = {
    "T01.c1": dict(parent="T01", fn=t01, ctl=ctl_t01, wall=12 * M, inp="unscr", budget=138, maxsol=5,
                   config="admissible sub-pattern IP at budget 138 (5 solutions max) on the 8,554 collection schemes not screened in Phase 10, by support"),
    "T01.c2": dict(parent="T01", fn=t01, ctl=ctl_t01, wall=7 * M, inp="comps:3/142,24/142", budget=138, maxsol=5,
                   config="sub-pattern IP at budget 138 on the flip components of the four 139 classes over Z[1/3] (cap 142) and Z[1/24] (cap 142), patterns deduplicated"),
    "T01.c3": dict(parent="T01", fn=t01, ctl=ctl_t01, wall=7 * M, inp="bilrcomp", budget=138, maxsol=5,
                   config="sub-pattern IP at budget 138 on the Z[1/2] flip components (cap start+2, <=3000 states) of the six BILR schemes and Laderman"),
    "T02.c1": dict(parent="T02", fn=t02, ctl=ctl_t02, wall=10 * M, inp="unscr", mode="max",
                   config="max-count degeneration LP with exact limits on the 8,554 unscreened collection schemes"),
    "T02.c2": dict(parent="T02", fn=t02, ctl=ctl_t02, wall=6 * M, inp="sp", mode="random", nw=20, seed=11,
                   config="20 randomly weighted LP objectives (weights u^3, u in [0.05,1]) per scheme plus the max-count one, exact limits, on the 4,000 sparsest collection schemes"),
    "T02.c3": dict(parent="T02", fn=t02, ctl=ctl_t02, wall=7 * M, inp="comps:3/142,24/142", mode="percoef",
                   config="per-coefficient forced degenerations (one LP per coefficient not yet covered) on the 139-class flip components over Z[1/3] and Z[1/24], cap 142"),
    "T03.c1": dict(parent="T03", fn=t03, ctl=ctl_t03, wall=5 * M, inp="p10special", cap=141, depth=2, maxstates=1500, solver_timeout=90,
                   config="the special-point candidates of the denser collection part left unsolved in Phase 10, solved on the full variety (90 s), flips depth 2 cap 141"),
    "T03.c2": dict(parent="T03", fn=t03, ctl=ctl_t03, wall=7 * M, inp="comps:3/142,24/142", cap=141, depth=2, maxstates=1500, solver_timeout=90,
                   config="special points on the 139-class flip components over Z[1/3] and Z[1/24] (cap 142), flips depth 2 cap 141"),
    "T03.c3": dict(parent="T03", fn=t03, ctl=ctl_t03, wall=7 * M, inp="unscr", cap=141, depth=2, maxstates=1000, solver_timeout=60,
                   config="special points found by scanning the unscreened collection schemes, solved (60 s), flips depth 2 cap 141"),
    "T04.c1": dict(parent="T04", fn=t04, ctl=ctl_t04, wall=9 * M, inp="starts:smirnov139,laneA139,c235e139,classD139", K=3, subsets="interacting",
                   nsample=8, budget=137, tlimit=120, seed=5,
                   config="3 freed products restricted to pairwise-interacting triples (share a tensor cell), 8 sampled per 139 class, budget 137"),
    "T04.c2": dict(parent="T04", fn=t04, ctl=ctl_t04, wall=7 * M, inp="starts:" + ",".join(L.BILR), K=2, subsets="all", budget=138, tlimit=60,
                   config="2 freed products, all pairs, budget 138, on the six BILR schemes and Laderman"),
    "T04.c3": dict(parent="T04", fn=t04, ctl=ctl_t04, wall=6 * M, inp="coll:140:142", K=2, subsets="all", budget=138, tlimit=60,
                   config="2 freed products, all pairs, budget 138, on the collection schemes of support 140 to 142, by support"),
    "T04.c4": dict(parent="T04", fn=t04, ctl=ctl_t04, wall=6 * M, inp="starts:smirnov139,laneA139,c235e139,classD139", K=4, subsets="interacting",
                   nsample=3, budget=137, tlimit=150, seed=9,
                   config="4 freed products (pairwise-interacting quadruples), 3 sampled per 139 class, budget 137"),
    "T04.c5": dict(parent="T04", fn=t04, ctl=ctl_t04, wall=5 * M, inp="starts:smirnov139,laneA139,c235e139,classD139", K=4, subsets="connected",
                   nsample=2, budget=137, tlimit=120, seed=9,
                   config="4 freed products whose interaction graph is connected (replaces T04.c4: no pairwise-interacting quadruple exists), 2 sampled per 139 class, budget 137"),
    "T05.c1": dict(parent="T05", fn=t05, ctl=ctl_t05, wall=7 * M, inp="sp:p2,p3", tries=6,
                   config="iterated toric descent (6 weighted directions per step, sub-pattern fallback) on the 2,000 sparsest-collection schemes not descended in Phase 10 (parts p2, p3), by support"),
    "T05.c2": dict(parent="T05", fn=t05, ctl=ctl_t05, wall=7 * M, inp="comp:3:142", tries=25, sub_maxsol=8,
                   config="descent with 25 weighted directions per step and 8 sub-pattern solutions, from the 139-class flip-component states over Z[1/3], cap 142"),
    "T06.c1": dict(parent="T06", fn=t06, ctl=ctl_t06, wall=7 * M, inp="p10special_idx", plateau=10, maxrounds=60,
                   config="alternating descent with plateau 10 and 60 rounds (Phase 10: plateau 3, 30 rounds) on the 193 collection schemes with special candidates"),
    "T06.c2": dict(parent="T06", fn=t06, ctl=ctl_t06, wall=6 * M, inp="comp:8:141", plateau=3, maxrounds=30,
                   config="alternating descent (plateau 3) from the Z[1/2] cap-141 flip-component states of the four 139 classes"),
    "T07.c1": dict(parent="T07", fn=t07, ctl=ctl_t07, wall=8 * M, inp="unscr",
                   config="merges at special points (two slots of equal support, size-1 slots included) on the 8,554 unscreened collection schemes"),
    "T07.c2": dict(parent="T07", fn=t07, ctl=ctl_t07, wall=6 * M, inp="comps:3/142,24/142",
                   config="merges at special points on the 139-class flip components over Z[1/3] and Z[1/24], cap 142"),
    "T07.c3": dict(parent="T07", fn=t07, ctl=ctl_t07, wall=6 * M, inp="bilrcomp",
                   config="merges at special points on the BILR and Laderman flip components over Z[1/2]"),
    "T08.c1": dict(parent="T08", fn=t08, ctl=ctl_t08, wall=10 * M, inp="unscr",
                   config="per-product forced-vanishing LPs (23 per scheme, every product, not only when the max-count LP vanishes) on the unscreened collection schemes"),
    "T08.c2": dict(parent="T08", fn=t08, ctl=ctl_t08, wall=6 * M, inp="comps:3/142,24/142",
                   config="per-product forced vanishing on the 139-class flip components over Z[1/3] and Z[1/24], cap 142"),
    "T08.c3": dict(parent="T08", fn=t08, ctl=ctl_t08, wall=7 * M, inp="sp", twostage=True,
                   config="two-stage: max-count degeneration to a valid limit, then per-product forced vanishing on the limit's own torus, 4,000 sparsest collection schemes"),
    "T09.c1": dict(parent="T09", fn=t04, ctl=ctl_t09, wall=9 * M, inp="starts:smirnov139,laneA139,c235e139,classD139", K=3, subsets="interacting",
                   nsample=10, budget=999, need_vanish=1, tlimit=120, seed=7,
                   config="rank-22 rebuild with 3 freed products (one forced to vanish), pairwise-interacting triples, 10 sampled per 139 class"),
    "T09.c2": dict(parent="T09", fn=t04, ctl=ctl_t09, wall=7 * M, inp="starts:" + ",".join(L.BILR), K=2, subsets="all", budget=999, need_vanish=1, tlimit=60,
                   config="rank-22 rebuild, 2 freed products (one vanishing), all pairs, on the six BILR schemes and Laderman"),
    "T09.c3": dict(parent="T09", fn=t04, ctl=ctl_t09, wall=6 * M, inp="coll:140:142", K=2, subsets="all", budget=999, need_vanish=1, tlimit=60,
                   config="rank-22 rebuild, 2 freed products (one vanishing), all pairs, on the collection schemes of support 140 to 142"),
    "T10.c1": dict(parent="T10", fn=t10, ctl=ctl_t10, wall=6 * M, inp="sp", Ks=[4],
                   config="local rank test at K = 4 (Phase 10: K <= 3) on the 4,000 sparsest collection schemes"),
    "T10.c2": dict(parent="T10", fn=t10, ctl=ctl_t10, wall=5 * M, inp="rest", Ks=[2, 3],
                   config="local rank test K <= 3 on the 13,376 remaining collection schemes (not tested in Phase 10)"),
    "T10.c3": dict(parent="T10", fn=t10, ctl=ctl_t10, wall=5 * M, inp="starts:smirnov139,laneA139,c235e139,classD139,laderman," + ",".join(L.BILR[:-1]),
                   Ks=[2, 3, 4, 5, 6],
                   config="local rank test K <= 6 on the allowed starts (four 139 classes, Laderman, six BILR)"),
    "T10.c4": dict(parent="T10", fn=t10, ctl=ctl_t10, wall=6 * M, inp="comp:3:142", Ks=[2, 3, 4],
                   config="local rank test K <= 4 on the 139-class flip-component states over Z[1/3], cap 142"),
}


def main():
    if sys.argv[1] == "--list":
        print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk not in ("fn", "ctl")} for k, v in CONFIGS.items()}, indent=1))
        return
    if sys.argv[1] == "--ctl":
        for p in sys.argv[2:]:
            t0 = time.time()
            fn = globals()["ctl_" + p.lower()]
            print(p, json.dumps(fn()), round(time.time() - t0, 1), flush=True)
        return
    mid = sys.argv[1]
    cfg = CONFIGS[mid]
    run = C.Run(mid, cfg["wall"])
    cache_p = os.path.join(C.OUT, "ctl_cache.json")
    cache = json.load(open(cache_p)) if os.path.exists(cache_p) else {}
    if cfg["parent"] in cache:  # the control exercises the parent's code, identical for all its configurations
        ctl = cache[cfg["parent"]]
    else:
        try:
            ctl = cfg["ctl"]()
        except Exception as e:  # recorded, not hidden
            ctl = dict(passed=False, what="control raised " + repr(e))
    run.rec(dict(positive_control=ctl))
    print("control", json.dumps(ctl), flush=True)
    try:
        res = cfg["fn"](cfg, run)
    except Exception as e:
        import traceback
        res = dict(error=repr(e), trace=traceback.format_exc()[-1500:])
    run.c0 -= L.CHILD[0]  # child solver/BFS wall time counted as CPU (single-threaded children)
    run.finish(positive_control=ctl, result=res, config=cfg["config"])


if __name__ == "__main__":
    main()
