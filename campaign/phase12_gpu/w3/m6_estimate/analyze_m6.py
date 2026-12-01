"""Projection of the full six-product rebuild sweep of the 138 mod 3 at budget 137 from the timing sample.

Inputs: m6_enumeration.json, m6_sample.json, m6_sample_log.jsonl (this folder) and the per-instance times of the
completed five-product sweep, m5_138_log.jsonl (campaign/m5_138; 3,066 lines, field "sec").
Per-instance cost = driver wall time (python start-up + encoding + solve), the quantity a sweep pays per instance.
Timeouts are right-censored at the wall limit; any estimate that uses them at face value is a lower bound.
Estimators of the total CPU time  N * E[t]  (N = number of uncertified orbit representatives):
  median    N * median                         (what a typical instance costs; ignores the tail)
  mean      N * sample mean                    (unbiased if nothing is censored; heavy-tail noise at n = 24)
  strat     sum over restricted-slot strata of N_s * stratum mean (strata 0/1/2 span-restricted slots)
  lognorm   N * exp(mu + sigma^2/2), censored log-normal MLE (timeouts as right-censored)
  m5shape   N * median * (mean/median of the m5 sweep)
The estimators are themselves checked on the m5 sweep: 5,000 random subsamples of its 3,066 times, of the size of the
timing sample that ran, each
projected to 3,066 instances and compared with the true total (33.4 CPU-h); the 5-95 % range of the ratio is reported.
Usage: python analyze_m6.py M5LOG  -> m6_estimate_results.json
"""
import json, math, sys
import numpy as np
from scipy import optimize, stats

WALL = 1800.0
enum = json.load(open("m6_enumeration.json"))
samp = json.load(open("m6_sample.json"))
log = [json.loads(l) for l in open("m6_sample_log.jsonl")]
m5 = np.array([json.loads(l)["sec"] for l in open(sys.argv[1])])
k6 = enum["by_k"]["6"]
N = k6["orbit_reps_uncertified"]
strata_N = {int(k): v for k, v in k6["restricted_slot_counts_over_reps"].items()}

ctrl = [r for r in log if r["phase"] == "control"]
cal = [r for r in log if r["phase"] == "calib_m5"]
smp = [r for r in log if r["phase"] == "sample"]
ran = [r for r in smp if r.get("status") in ("UNSAT", "SAT", "TIMEOUT")]
t = np.array([min(r["wall_s"], WALL) if r["status"] != "TIMEOUT" else WALL for r in ran])
cens = np.array([r["status"] == "TIMEOUT" for r in ran])


def lognorm_mle(x, c):
    lx = np.log(x)
    if not c.any():   # uncensored: closed-form MLE
        mu, s = float(lx.mean()), float(lx.std())
        return mu, s, math.exp(mu + s * s / 2)
    def nll(th):
        mu, ls = th; s = math.exp(ls)
        a = stats.norm.logpdf(lx[~c], mu, s).sum() - lx[~c].sum()
        b = stats.norm.logsf(lx[c], mu, s).sum() if c.any() else 0.0
        return -(a + b)
    r = optimize.minimize(nll, [lx.mean(), math.log(lx.std() + 1e-3)], method="Nelder-Mead",
                          options=dict(xatol=1e-6, fatol=1e-8, maxiter=4000))
    mu, s = r.x[0], math.exp(r.x[1])
    return mu, s, math.exp(mu + s * s / 2)


def estimators(x, c, nn, slots=None):
    out = dict(median=nn * float(np.median(x)), mean=nn * float(x.mean()),
               m5shape=nn * float(np.median(x)) * float(m5.mean() / np.median(m5)))
    out["lognorm"] = nn * lognorm_mle(x, c)[2]
    if slots is not None:
        tot = 0.0; ok = True
        for s_, ns in strata_N.items():
            xs = x[slots == s_]
            if len(xs) == 0: ok = False; break
            tot += ns * xs.mean()
        out["strat"] = tot if ok else None
    return out


res = dict(n_subsets=k6["subsets"], n_orbit_reps=N, n_kruskal_settled=k6["kruskal_certified"],
           n_uncertified_subsets=k6["uncertified"], n_orbit_reps_all_subsets=k6["orbit_reps_all_subsets"],
           restricted_slot_counts_over_reps=strata_N, validation_k4_k5=enum["validation"],
           seed=samp["seed"], sample_size=len(samp["sample"]), n_ran=len(ran),
           n_not_started=sum(1 for r in smp if r.get("status") == "NOT_STARTED"),
           timeouts=int(cens.sum()), any_sat=any(r.get("status") == "SAT" for r in smp + cal),
           control=ctrl[-1] if ctrl else None)
res["control_ok"] = bool(ctrl and ctrl[-1].get("status") == "SAT" and ctrl[-1].get("valid") is True
                         and ctrl[-1].get("support", 999) <= 138)
res["control_solver_status"] = ctrl[-1].get("status") if ctrl else None
try:
    ca = json.loads(open("control_assume.json").read().strip().splitlines()[-1])
except FileNotFoundError:
    ca = None
res["control_assignment"] = ca
res["control_assignment_ok"] = bool(ca and ca.get("ok"))
if len(t):
    slots = np.array([len(r.get("restricted_slots", [])) if r["status"] != "TIMEOUT" else
                      len(next(x for x in samp["sample"] if x["order"] == r["order"])["restricted_slots"]) for r in ran])
    res.update(median_s=round(float(np.median(t)), 1), p90_s=round(float(np.percentile(t, 90)), 1),
               max_s=round(float(t.max()), 1), mean_s=round(float(t.mean()), 1), min_s=round(float(t.min()), 1),
               total_sample_cpu_s=round(float(t.sum()), 1))
    e = estimators(t, cens, N, slots)
    res["projection_cpu_h"] = {k: (round(v / 3600, 1) if v is not None else None) for k, v in e.items()}
    mu, s, m = lognorm_mle(t, cens)
    res["lognorm_fit"] = dict(mu=round(mu, 3), sigma=round(s, 3), mean_s=round(m, 1),
                              p99_s=round(math.exp(mu + 2.326 * s), 1), median_s=round(math.exp(mu), 1))
    rng = np.random.default_rng(samp["seed"])
    bs = []
    for _ in range(20000):
        ii = rng.integers(0, len(t), len(t)); bs.append(t[ii].mean())
    res["bootstrap_mean_cpu_h_5_95"] = [round(N * float(np.percentile(bs, q)) / 3600, 1) for q in (5, 95)]
    # two strata: 2 span-restricted slots vs 0-1 (the 0-slot stratum is 8 % of the reps and too thin to fit alone)
    grp = np.where(slots >= 2, 2, 1); gN = {2: strata_N.get(2, 0), 1: strata_N.get(0, 0) + strata_N.get(1, 0)}
    st2 = dict(mean=0.0, lognorm=0.0)
    for g_, ng in gN.items():
        xg, cg = t[grp == g_], cens[grp == g_]
        if len(xg) < 3:
            st2 = None; break
        st2["mean"] += ng * xg.mean(); st2["lognorm"] += ng * lognorm_mle(xg, cg)[2]
        res.setdefault("strata2_fit", {})["2_slots" if g_ == 2 else "0_or_1_slots"] = dict(
            n=int(len(xg)), timeouts=int(cg.sum()), N=int(ng), mean_s=round(float(xg.mean()), 1),
            lognorm_mean_s=round(lognorm_mle(xg, cg)[2], 1), lognorm_median_s=round(math.exp(lognorm_mle(xg, cg)[0]), 1),
            lognorm_sigma=round(lognorm_mle(xg, cg)[1], 3))
    if st2:
        res["projection_cpu_h"]["strat2_mean"] = round(st2["mean"] / 3600, 1)
        res["projection_cpu_h"]["strat2_lognorm"] = round(st2["lognorm"] / 3600, 1)
    res["by_slots"] = {int(s_): dict(n=int((slots == s_).sum()), median_s=round(float(np.median(t[slots == s_])), 1),
                                     mean_s=round(float(t[slots == s_].mean()), 1))
                       for s_ in sorted(set(slots.tolist()))}
    # estimator reliability on the m5 sweep (true total known)
    true5 = m5.sum(); n = len(t); rr = np.random.default_rng(1)
    ratios = {k: [] for k in ("median", "mean", "lognorm", "m5shape")}
    for _ in range(5000 if n >= 5 else 0):
        x = m5[rr.choice(len(m5), n, replace=False)]
        ee = estimators(x, np.zeros(n, bool), len(m5))
        for k in ratios: ratios[k].append(ee[k] / true5)
    res["m5_estimator_check"] = dict(n=n, true_cpu_h=round(true5 / 3600, 2), ratio_5_50_95={
        k: [round(float(np.percentile(v, q)), 2) for q in (5, 50, 95)] for k, v in ratios.items()})
    res["m5_sweep_stats_s"] = dict(median=float(np.median(m5)), mean=round(float(m5.mean()), 1),
                                   p90=round(float(np.percentile(m5, 90)), 1), max=float(m5.max()))
if cal:
    res["calib_m5"] = [dict(freed=r["freed"], status=r.get("status"), wall_s=r["wall_s"], sec=r.get("sec"),
                            m5_sweep_sec=r["m5_sweep_sec"]) for r in cal]
    ok = [r for r in cal if r.get("status") == "UNSAT"]
    if ok:
        res["calib_ratio_this_run_over_m5_sweep"] = round(sum(r["sec"] for r in ok) / sum(r["m5_sweep_sec"] for r in ok), 2)
res["sample"] = [dict(order=r["order"], rep_index=r.get("rep_index"), freed=r["freed"], status=r.get("status"),
                      wall_s=r.get("wall_s"), sec=r.get("sec"), encode_s=r.get("encode_s"), solve_s=r.get("solve_s"),
                      cpu_s=r.get("cpu_s"), restricted_slots=r.get("restricted_slots"), clauses=r.get("clauses"),
                      conflicts=r.get("conflicts")) for r in smp]
json.dump(res, open("m6_estimate_results.json", "w"), indent=1)
print(json.dumps({k: v for k, v in res.items() if k not in ("sample", "control")}))
