"""Adds the summary block to m6_estimate_results.json and writes RESULT_m6_estimate.md (numbers read from the JSON)."""
import json
import numpy as np

R = json.load(open("m6_estimate_results.json"))
N = R["n_orbit_reps"]; P = R["projection_cpu_h"]; S2 = R["strata2_fit"]
t2 = np.array([s["wall_s"] for s in R["sample"] if s["status"] == "UNSAT" and len(s["restricted_slots"] or []) >= 2])
rng = np.random.default_rng(R["seed"])
bs = [t2[rng.integers(0, len(t2), len(t2))].mean() for _ in range(20000)]
n2 = S2["2_slots"]["N"]; n01 = S2["0_or_1_slots"]["N"]
summ = dict(
    lower_bound_cpu_h=P["mean"], lower_bound_note="N x sample mean with the 5 timeouts counted at 1800 s",
    median_based_cpu_h=P["median"], median_based_note="N x sample median; the median is itself a lower bound (6th order "
                                                       "statistic censored)",
    heavy_tail_cpu_h=P["lognorm"], heavy_tail_note="N x mean of a censored log-normal fitted to all 10 times "
                                                   "(mu=%.3f, sigma=%.3f)" % (R["lognorm_fit"]["mu"], R["lognorm_fit"]["sigma"]),
    stratum_2slots_cpu_h=round(n2 * t2.mean() / 3600, 1),
    stratum_2slots_cpu_h_boot_5_95=[round(n2 * float(np.percentile(bs, q)) / 3600, 1) for q in (5, 95)],
    stratum_01slots_lower_bound_cpu_h=round(n01 * S2["0_or_1_slots"]["mean_s"] / 3600, 1),
    wall_days_at_6_workers=dict(lower_bound=round(P["mean"] / 6 / 24, 1), heavy_tail=round(P["lognorm"] / 6 / 24, 1)),
    wall_days_at_2_workers=dict(lower_bound=round(P["mean"] / 2 / 24, 1), heavy_tail=round(P["lognorm"] / 2 / 24, 1)),
    m5_sweep_cpu_h=33.4, ratio_lower_bound_to_m5=round(P["mean"] / 33.4))
R["summary"] = summ
json.dump(R, open("m6_estimate_results.json", "w"), indent=1)

samp = json.load(open("m6_sample.json"))["sample"]
slots_of = {x["order"]: len(x["restricted_slots"]) for x in samp}
rows = "\n".join(
    f"| {s['order']} | {s['rep_index']} | {','.join(map(str, s['freed']))} | {slots_of[s['order']]} "
    f"| {s['status']} | {s['wall_s'] if s['wall_s'] is not None else '-'} | {s['solve_s'] if s['solve_s'] is not None else '-'} "
    f"| {s['conflicts'] if s['conflicts'] is not None else '-'} |"
    for s in sorted(R["sample"], key=lambda r: r["order"]) if s["status"] != "NOT_STARTED")
ns = [s for s in sorted(R["sample"], key=lambda r: r["order"]) if s["status"] == "NOT_STARTED"]
ca = R["control_assignment"]; cal = R["calib_m5"]
md = f"""# RESULT: cost of a complete six-product rebuild sweep of the 138 mod 3 at budget 137 (measured estimate; sweep not run)

Phase 12 W3, 14 Nov 2026.  **No budget-137 instance answered SAT** (5 UNSAT, 5 TIMEOUT, 14 not started).  All numbers
below that rest on the timing sample are **provisional**: 10 of the 24 drawn instances ran, and 5 of those 10 hit the
1,800 s limit.

## 1. Instances (exact, from the m5mod3 construction)
| k | subsets | Kruskal-settled | remaining | pi-fixed | orbit reps sent to the solver |
|---|---|---|---|---|---|
| 4 | 8,855 | 7,974 | 881 | | 442 (4,465 orbits of all subsets) |
| 5 | 33,649 | 27,538 | 6,111 | | 3,066 |
| 6 | {R['n_subsets']:,} | {R['n_kruskal_settled']:,} | {R['n_uncertified_subsets']:,} | 56 | **{N:,}** |

- Construction as in campaign/m5_138: Kruskal filter k_U + k_V + k_W >= 2k + 2 (14 for k = 6) over F_3 with the
  krank code of reverification/kruskal_orbits/check_kruskal_orbits.py (verbatim; a cached version agrees with it on
  2,000 random subsets per k); the remaining subsets are closed under the mirror involution pi.txt and one subset per
  orbit is kept (the lexicographically smaller of I and pi(I)).
- Check of the construction: at k = 5 it reproduces original/m5_138/kruskal_certified.json exactly (same 27,538 subsets,
  same k-ranks) and sets.json exactly (the same 3,066 representatives); at k = 4 it gives 7,974 (OPTIMIZATION.md) and
  4,465 orbits (the m4 reps).
- Span-restricted slots over the {N:,} k = 6 reps: 0 slots {R['restricted_slot_counts_over_reps']['0']:,}, 1 slot
  {R['restricted_slot_counts_over_reps']['1']:,}, 2 slots {R['restricted_slot_counts_over_reps']['2']:,}.  (For m = 5 the
  split of the 3,066 reps was 74 / 882 / 2,110, so far fewer six-product instances get two restricted slots.)

## 2. Encoder, solver, controls
- Encoder: original/m5_138/gf3lns_span.py, ours138_mod3.txt and pi.txt copied byte-for-byte (SHA-256 equal); rank_basis
  and spans_for verbatim from m5worker.py; lns.py replaced by a stand-in with the verbatim TGT definition.  The copies
  regenerate the CNFs of three stored m5mod3 instances (reps 2927, 3053, 2444) with the body SHA-256 values recorded
  in rebuild_lrat/results/m5mod3.jsonl (validate_encoder.json).
- m6worker.py = m5worker.py in span mode for six freed products; glucose4 replaces the cadical153 hard-coded in
  gf3lns_span (the original m5 sweep used cadical153); no conflict limit, the driver kills a worker at 1,800 s wall.
  PySAT 1.9.dev15 from the conda env 'python' (Python 3.11): the env 'mm3x3' has no PySAT.
- Positive control, solver run (budget 138, freed {R['control']['freed']}, the first sampled rep): **TIMEOUT at
  1,800 s** (no answer).  The specified control therefore did not pass as a solver run.
- Positive control by assignment (control_assume.py): R's six freed products in the encoder's normal form, given to
  glucose4 as assumptions on the coefficient literals, complete to a model of the budget-138 CNF in {ca['solve_s']} s;
  decoded scheme valid mod 3, support {ca['support']}, equal to R's normal form.  So the six-product encoding admits
  the known solution; the solver just does not find it unaided within 30 minutes.
- Calibration (4 random m = 5 reps from the m5 sweep log, budget 137): all UNSAT; solve time this run / m5 sweep =
  **{R['calib_ratio_this_run_over_m5_sweep']}** (glucose4 under today's load, 6 cores busy with another job, vs
  cadical153 with 6 workers in October).  Python start-up adds ~5-12 s per instance under this load.

## 3. Timing sample (seed {R['seed']}, random.Random(seed).sample over the {N:,} reps, 24 drawn, run in draw order)
| order | rep index | freed | span slots | status | wall s | solve s | conflicts |
|---|---|---|---|---|---|---|---|
{rows}

Not started (start deadline 1.25 h of the second launch reached): orders {ns[0]['order']}-{ns[-1]['order']}
({len(ns)} instances).  Draw order is random, so the 10 that ran are a random sample of the reps.
Span-slot counts of the 10 that ran: 0 slots 1, 1 slot 5, 2 slots 4 (timeouts: slots of orders 0, 5, 7, 8, 9 =
1, 1, 1, 1, 0).

By stratum: 2 restricted slots 4/4 UNSAT, {', '.join(str(x) for x in sorted(t2))} s (mean {t2.mean():.0f} s);
0-1 restricted slots 1/6 UNSAT (346 s), 5/6 TIMEOUT.

## 4. Projection of the full sweep ({N:,} instances)
| estimator | CPU-h | note |
|---|---|---|
| N x sample mean (timeouts at 1,800 s) | **{P['mean']:,}** | lower bound; bootstrap 5-95 %: {R['bootstrap_mean_cpu_h_5_95'][0]:,}-{R['bootstrap_mean_cpu_h_5_95'][1]:,} |
| N x sample median | {P['median']:,} | median {R['median_s']} s is itself a lower bound |
| stratified (2 / 0-1 slots) mean | {P['strat2_mean']:,} | lower bound |
| censored log-normal, pooled | **{P['lognorm']:,}** | heavy-tail-aware; mu = {R['lognorm_fit']['mu']}, sigma = {R['lognorm_fit']['sigma']} (median {R['lognorm_fit']['median_s']} s, mean {R['lognorm_fit']['mean_s']} s) |
| censored log-normal, stratified | {P['strat2_lognorm']:,} | not usable: 5 of 6 in the 0-1-slot stratum censored |
| 2-slot stratum only ({n2:,} reps) | {summ['stratum_2slots_cpu_h']} | bootstrap 5-95 %: {summ['stratum_2slots_cpu_h_boot_5_95'][0]}-{summ['stratum_2slots_cpu_h_boot_5_95'][1]} (n = 4) |
| 0-1-slot stratum ({n01:,} reps) | >= {summ['stratum_01slots_lower_bound_cpu_h']:,} | lower bound only |

- Headline: the full six-product sweep costs **at least ~{P['mean']:,.0f} CPU-h** (about {summ['wall_days_at_6_workers']['lower_bound']}
  days wall at 6 workers, {summ['wall_days_at_2_workers']['lower_bound']} days at 2), i.e. >= {summ['ratio_lower_bound_to_m5']}x the
  33.4 CPU-h of the five-product sweep.  The heavy-tail (log-normal) estimate is **~{P['lognorm']:,.0f} CPU-h**
  (~{summ['wall_days_at_6_workers']['heavy_tail']} days at 6 workers).
- Honest uncertainty: the lower bound is solid in direction but carries sampling noise (bootstrap 5 % point
  {R['bootstrap_mean_cpu_h_5_95'][0]:,} CPU-h).  Above it the sample gives no upper bound: half the instances ran past
  30 minutes, so the tail beyond 1,800 s is unobserved and the log-normal figure is an extrapolation whose sigma is set
  by the censoring fraction; it could be off by a factor of several in either direction, and a fraction of the 0-1-slot
  instances may not finish in hours at all.  For scale, on the completed m5 sweep the mean and log-normal estimators applied to random
  10-instance subsamples (no censoring) land within a factor of ~0.4-2.0 of the true total (5-95 %: mean 0.39-2.04,
  log-normal 0.39-1.85), so even the uncensored part of this estimate is good to about a factor of 2.  The median
  estimator is biased low there (0.28-0.83).  The same check says nothing about the m5shape estimator (0.67-2.02):
  it takes its mean/median ratio from the m5 sweep itself, so for it the check is circular.
- The measured times are for today's load (calibration factor {R['calib_ratio_this_run_over_m5_sweep']} vs the m5 sweep);
  on the m5-sweep machine state the lower bound would be roughly {P['mean'] / R['calib_ratio_this_run_over_m5_sweep']:,.0f} CPU-h.
- What is cheap: the 7,219 reps with two span-restricted slots (44 %) project to ~{summ['stratum_2slots_cpu_h']} CPU-h
  (~{summ['stratum_2slots_cpu_h'] / 6 / 24:.1f} days at 6 workers).  The cost sits in the 9,140 reps with 0-1 restricted slots.

## Files (this folder)
validate_encoder.py / validate_encoder.json; m6common.py; enumerate_m6.py -> m6_enumeration.json, m6_reps_unsettled.json,
m6_sample.json; m6worker.py; run_sample.py -> m6_sample_log.jsonl (first launch: control TIMEOUT; second launch with
`nocontrol`: calibration + sample), m6_status.json, wlogs/; control_assume.py -> control_assume.json; calib.json;
analyze_m6.py -> m6_estimate_results.json; make_report.py -> this file.  Inputs: gf3lns_span.py, lns.py, ours138_mod3.txt,
pi.txt (copies), m5_138_log.jsonl (copy of campaign/m5_138's log).
"""
open("RESULT_m6_estimate.md", "w", encoding="utf-8").write(md)
print(json.dumps(summ))
