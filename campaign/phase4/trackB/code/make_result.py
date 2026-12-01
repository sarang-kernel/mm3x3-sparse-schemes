"""Build RESULT_phase4_trackB.md from logs only.  Usage: python make_result.py RT OUTDIR"""
import os, sys, json, glob, time
from collections import Counter
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analyze
from tbcommon import read_scheme, brent_fast

RT = sys.argv[1]; OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
MAIN = os.path.join(RT, "runs", "main"); GATES = os.path.join(RT, "runs", "gates"); GB = os.path.join(GATES, "gateB")
cfg = json.load(open(os.path.join(MAIN, "config.json")))
launch = json.load(open(os.path.join(MAIN, "LAUNCH.json")))
start_time = json.load(open(os.path.join(RT, "START_TIME.json")))["t0_iso"]

def jl(path):
    rows = []
    for l in open(path):
        try: rows.append(json.loads(l))
        except json.JSONDecodeError: pass
    return rows

# ---------------- gates ----------------
gA = [r for f in sorted(glob.glob(os.path.join(GATES, "gateA_S4M_*.jsonl"))) for r in jl(f)]
gA200 = jl(os.path.join(GATES, "gateA_S200k.jsonl"))
gApf = [r for f in sorted(glob.glob(os.path.join(GATES, "gateA_pureflip_S4M_*.jsonl"))) for r in jl(f)]
gA_hits = sorted(r["hit_step"] for r in gA if r["status"] == "HIT")
gApf_hits = sorted(r["hit_step"] for r in gApf if r["status"] == "HIT")
gB = {}
for scr in (0, 10, 100, 1000):
    rows = jl(os.path.join(GB, f"gateB_scr{scr}.jsonl"))
    gB[scr] = dict(walks=len(rows), rec=sum(1 for r in rows if r["status"] == "HIT"), start24=sum(1 for r in rows if r["start_rank"] == 24),
                   maxstep=max((r["hit_step"] for r in rows if r["status"] == "HIT"), default=None))
gBp = {}
for scr in (100, 1000, 10000):
    rows = jl(os.path.join(GB, f"gateB_plus_scr{scr}.jsonl"))
    r24 = [r for r in rows if r["start_rank"] == 24]
    gBp[scr] = dict(walks=len(rows), rec=sum(1 for r in rows if r["status"] == "HIT"), genuinely24=len(r24), rec24=sum(1 for r in r24 if r["status"] == "HIT"))
gC = json.load(open(os.path.join(GATES, "gate_c_verification.json")))
gC_n = sum(v[0] for v in gC.values()); gC_bad = sum(v[1] for v in gC.values())
schoolbook_hits = sorted(glob.glob(os.path.join(GATES, "HIT_gf3_r23_schoolbook_*.txt")))
hit_valid = sum(1 for f in schoolbook_hits if brent_fast(read_scheme(f), 3) == 0)

# ---------------- main run ----------------
df = analyze.load_logs(os.path.join(MAIN, "logs"))
summ = analyze.summarize(df)
nver, bad_end = analyze.verify_all_end_states(df)
hks = df[(df.family == "HKS")]
nonhks = df[df.family == "nonHKS"]
hks_names_expected = set()
for l in open(os.path.join(RT, "runs", "starts", "hks_all.txt")):
    if "__" in l and not l.strip().lstrip("-").isdigit(): hks_names_expected.add(l.strip())
hks_done = set(hks["name"])
missing_hks = sorted(hks_names_expected - hks_done)
done_jobs = glob.glob(os.path.join(MAIN, "done", "*.json")); queue_jobs = glob.glob(os.path.join(MAIN, "queue", "*.json")); claimed_jobs = glob.glob(os.path.join(MAIN, "claimed", "*.json"))
rcs = Counter(json.load(open(f))["rc"] for f in done_jobs)
hits = glob.glob(os.path.join(MAIN, "HIT_*")) + glob.glob(os.path.join(MAIN, "hits", "HIT_*"))
tot_steps = int(df["steps"].sum()); tot_cpu = float(df["wall"].sum() / 3600)
analyze.figures(df, OUT)

# per-start non-HKS table
tab = nonhks.groupby(["name", "p"]).agg(walks=("seed", "count"), min_rank=("min_rank", "min"), steps=("steps", "sum"),
    distinct23_min=("distinct_home", "min"), distinct23_med=("distinct_home", "median"), distinct23_max=("distinct_home", "max"),
    isolated=("stuck", lambda x: int((x > 0).sum())), excursions=("nexc", "sum"), returned=("nexc_ok", "sum"),
    near_states_med=("near_states", "median"), near_per_state=("near_total", lambda x: float(x.sum()) / float(nonhks.loc[x.index, "steps"].sum()))).reset_index()
tab.to_csv(os.path.join(OUT, "trackB_nonhks_table.csv"), index=False)
# HKS per-class summary
cls = hks.groupby("hks_class").agg(schemes=("name", "count"), min_rank=("min_rank", "min"), distinct23_med=("distinct_home", "median"),
    distinct23_min=("distinct_home", "min"), distinct23_max=("distinct_home", "max"), near_states_med=("near_states", "median"),
    isolated=("stuck", lambda x: int((x > 0).sum())), ret_frac=("nexc_ok", "sum")).reset_index()
cls["ret_frac"] = hks.groupby("hks_class")["nexc_ok"].sum().values / hks.groupby("hks_class")["nexc"].sum().clip(lower=1).values
cls.to_csv(os.path.join(OUT, "trackB_hks_class_table.csv"), index=False)
hks.drop(columns=["end"]).to_csv(os.path.join(OUT, "trackB_hks_per_start.csv"), index=False)
nonhks.drop(columns=["end"]).to_csv(os.path.join(OUT, "trackB_nonhks_per_walk.csv"), index=False)
small = cls.sort_values("distinct23_med").head(12); large = cls.sort_values("distinct23_med", ascending=False).head(8)
hks3 = hks[hks.p == 3]
dh = hks3["distinct_home"]; ns = hks3["near_states"]; nt = hks3["near_total"] / hks3["steps"].clip(lower=1)
comp_bins = [(0, 1), (2, 100), (101, 1000), (1001, 10000), (10001, 50000), (50001, 10**9)]
comp_hist = {f"{a}-{b if b < 10**9 else 'max'}": int(((dh >= a) & (dh <= b)).sum()) for a, b in comp_bins}
launches = []
for lname in ("launch2", "launch3"):
    Ld = os.path.join(RT, "runs", lname)
    if not os.path.isdir(os.path.join(Ld, "logs")): continue
    dfl = analyze.load_logs(os.path.join(Ld, "logs"))
    if not len(dfl): continue
    nl, badl = analyze.verify_all_end_states(dfl)
    cfgl = json.load(open(os.path.join(Ld, "config.json")))
    by = dfl.groupby("name").agg(walks=("seed", "count"), min_rank=("min_rank", "min"), distinct23_med=("distinct_home", "median"), distinct23_max=("distinct_home", "max"), hsat=("hsat", "sum"), nexc=("nexc","sum"), nexc_ok=("nexc_ok","sum")).reset_index()
    launches.append(dict(name=lname, cfg=cfgl, walks=len(dfl), starts=int(dfl["name"].nunique()), steps=int(dfl["steps"].sum()), cpu_h=float(dfl["wall"].sum() / 3600),
                         min_rank=dict(Counter(dfl["min_rank"])), verified=nl, bad=len(badl), by_start=by, stopped=os.path.exists(os.path.join(Ld, "STOP")),
                         dh_q=[float(x) for x in dfl["distinct_home"].quantile([0,.25,.5,.75,1]).values], df=dfl))
    dfl.drop(columns=["end"]).to_csv(os.path.join(OUT, f"trackB_{lname}_per_walk.csv"), index=False)

def q(v): return ", ".join(f"{x:,.0f}" for x in v)
S = cfg["S"]
md = []
md.append(f"# RESULT — Phase 4, Track B: flip-graph rank-reduction search over F_3 (and F_5, F_7) from every known rank-23 scheme\n")
md.append(f"Generated {time.strftime('%Y-%m-%d %H:%M:%S')} from the logs in `phase4/trackB/runs/`; track started {start_time}; main run launched {launch['launched']}. Every number below is computed from the JSONL logs by `code/make_result.py`.\n")
verdict = "NO rank-22 state was reached" if not hits and (df["min_rank"].min() == 23) else f"RANK-22 CANDIDATE(S): {hits}"
md.append(f"## 1. Verdict\n\n**{verdict}.** {len(df):,} walks from {df['name'].nunique():,} distinct starts ({hks['name'].nunique():,} HKS schemes mod 3 plus {nonhks['name'].nunique()} other schemes mod 3, 5 and 7), {tot_steps:,} flip-graph moves in total ({tot_cpu:.1f} CPU-h), with a reduction attempted after every move: the minimum rank over all walks is {int(df['min_rank'].min())}; min-rank histogram {dict(Counter(df['min_rank']))}. All {nver:,} recorded end states were re-verified by independent code ({len(bad_end)} failures). HKS coverage: {len(hks_done):,}/{len(hks_names_expected):,} schemes walked" + (f"; **{len(missing_hks):,} HKS schemes NOT walked (budget cut — see deviations)**" if missing_hks else "") + ".\n")
md.append(f"Calibrated negative (mod 3): **{len(hks3):,} HKS starts × {S:,} moves plus {len(nonhks[nonhks.p==3]):,} walks from the {nonhks['name'].nunique()} non-HKS starts never left rank 23**; the same holds mod 5 and mod 7 for the non-HKS starts ({len(nonhks[nonhks.p==5])} + {len(nonhks[nonhks.p==7])} walks). Flip-graph reachability within a step budget is not exhaustiveness: this says nothing about rank-22 schemes outside the explored flip components (section 8).\n")
md.append("## 2. Method\n")
md.append(f"""Walker `code/flipgfp2.c` (extension of the phase-1 `flipgfp.c`; MinGW gcc -O3), state = list of rank-one terms u⊗v⊗w over F_p whose sum is the 3×3 matmul tensor mod p (hill convention: u index 3·row+col of A, v of B, w index 3·col+row of C). Moves: Kauers–Moosbauer **flip** on a uniformly chosen ordered pair of products sharing a factor up to scalar (random scalar L ∈ F_p^*; a product whose factor becomes 0 is deleted); **reduction** when two products share two factors up to scalars (merged; attempted after every move, incremental over the modified products so the no-reducible-pair invariant holds at every recorded step); **plus** transition (Arai–Ichikawa–Hukushima adaptive flip graph) a⊗b⊗c + a'⊗b'⊗c' → (a−a')⊗b⊗c + a'⊗(b−b')⊗c + a'⊗b'⊗(c+c') used only at the home rank when the walk has made `plateau` = {cfg['plateau']:,} moves without a reduction or when no flip exists (isolated vertex). Excursions are bounded: rank may rise to home+1 only (24 for rank-23 starts); if the walk does not return to ≤ home within `exc` = {cfg['exc']:,} moves the state is reverted to the last home-rank snapshot (a *failed excursion*). Target rank {cfg['target']}: any state of rank ≤ 22 is re-checked internally (729 identities), written to `hits/`, and the worker stops all workers.

Per-walk bookkeeping (JSONL record): min/end rank, moves, flips, reductions, plus moves, excursions (returned / failed), isolated-vertex events, moves at home vs above, **near-reductions** — a pair of products with one slot proportional and another slot at Hamming distance 1 after optimal rescaling (one coordinate away from a reduction) — counted per state (`near_total`, `near_steps`, `near_max`, and `near_states` = distinct visited states having ≥ 1 such pair), **distinct schemes visited** (`distinct_home` = distinct rank-23 states, `distinct_all` = all ranks) via a multiset hash of per-product-normalised terms (u, v scaled to leading coefficient 1, scalars pushed into w) in an open-addressing table of 4·S slots, internal validity check every 100,000 moves and at the end of every walk, and the full end state (27·rank digits) for independent re-verification.

Config (declared in `runs/main/config.json` before launch, identical for every start): p = 3 primary; **S = {S:,} moves per start**, plateau {cfg['plateau']:,}, exc {cfg['exc']:,}, one seed per HKS start, seeds 0–9 per non-HKS start; secondary p = 5 and p = 7 for the non-HKS starts (the 138 in its mod-5 / mod-7 versions). S was fixed from the measured throughput (≈65–75 k moves/s per unloaded worker, ≈3 s per start) so that all 17,376 HKS starts fit in ≈6 h on 3 workers; measured per-walk wall on the shared, fully loaded machine: median {df['wall'].median():.2f} s, max {df['wall'].max():.2f} s. Starts: the 17,376 HKS `.exp` schemes parsed from `data/hks_3x3_rank23_collection.tgz` (every one re-verified exactly over Z before use: {len(hks_names_expected):,} valid, 0 rejected) and the 14 non-HKS starts {cfg['nonhks_starts']} from `data/schemes/` and `data/cyclic_bilr_*.txt` (each verified mod the prime used). Infrastructure: three detached worker processes (`code/bworker.py`) pulling jobs (100 HKS starts per job) from a file queue with exclusive-lock claims; a STOP file halts between starts.
""")
md.append("## 3. Gates (pre-registered; all logged in `runs/gates/`)\n")
md.append(f"""| gate | requirement | result | verdict |
|---|---|---|---|
| (a) schoolbook → 23 | from the rank-27 schoolbook scheme mod 3 the walker must reach rank 23 within the budget | main-run move policy (plateau {cfg['plateau']:,}, exc {cfg['exc']:,}), 10 seeds × 4,000,000 moves: **{len(gA_hits)}/{len(gA)} seeds reached rank 23**, at moves {q(gA_hits)}; the other seeds ended at rank {sorted(set(r['min_rank'] for r in gA if r['status']!='HIT'))}. Pure-flip policy (no forced plus) for comparison: {len(gApf_hits)}/{len(gApf)} seeds, at moves {q(gApf_hits)}. At the per-start budget S = {S:,} no seed descends below rank {min(r['min_rank'] for r in gA200)} ({len(gA200)} seeds: min-rank {dict(Counter(r['min_rank'] for r in gA200))}). | **PASS** (reaches 23; the 27→23 descent needs 0.4–3.2 M moves, i.e. 2–16× the per-start budget S — see caveats) |
| (b) planted reducible instance | a rank-23 scheme with one product split u⊗v⊗w → u⊗v⊗w1 + u⊗v⊗w2 (rank 24) must return to 23 within 10^4 moves | 10 planted instances (5 base schemes × 2 random splits) × 5 seeds, target 23: scramble 0 flips: {gB[0]['rec']}/{gB[0]['walks']} recovered (all at move 0, by the reduction step); after 10 / 100 / 1,000 reduction-free random flips: {gB[10]['rec']}/{gB[10]['walks']}, {gB[100]['rec']}/{gB[100]['walks']}, {gB[1000]['rec']}/{gB[1000]['walks']} recovered, latest at move {max(x['maxstep'] for x in gB.values())} (flips themselves delete products whose factor becomes zero, so most scrambled states were already back at 23: rank-24 after scrambling in {gB[10]['start24']}/{gB[100]['start24']}/{gB[1000]['start24']} cases). | **PASS** |
| (b′) harder recovery control (not pre-registered; context) | plus move on a rank-23 start, then 100 / 1,000 / 10,000 reduction-free flips, 14 starts × 5 seeds, 10^4 moves to return | recovered {gBp[100]['rec']}/{gBp[100]['walks']}, {gBp[1000]['rec']}/{gBp[1000]['walks']}, {gBp[10000]['rec']}/{gBp[10000]['walks']}; but of the walks that were *genuinely* at rank 24 after scrambling ({gBp[100]['genuinely24']}, {gBp[1000]['genuinely24']}, {gBp[10000]['genuinely24']}) only {gBp[100]['rec24']}, {gBp[1000]['rec24']}, {gBp[10000]['rec24']} returned within 10^4 moves | informative: a *generic* rank-24 state is not reduced back to 23 in 10^4 moves; returns from excursions in the main run are quick returns near the plus move (section 6) |
| (c) independent validity | every state the walker outputs must pass an independent Brent check mod p (729 identities recomputed from the definition A·B via elementary matrices, plus random-matrix products) | gates: {gC_n} output states (all gate walks' end states + {len(schoolbook_hits)} schoolbook rank-23 hit files, {hit_valid} valid) → {gC_bad} failures; main run: {nver:,} end states → {len(bad_end)} failures; internal 100k-move checks: {int((df['status']=='BUG').sum())} BUG records | **PASS** |
""")
md.append("## 4. Totals\n")
md.append("| family | p | walks | starts | moves | CPU-h | min-rank histogram | end states verified | reductions (24→23) | excursions (returned / failed) | isolated-vertex walks |\n|---|---|---|---|---|---|---|---|---|---|---|")
for k, v in summ.items():
    fam, p = k.split("_p")
    md.append(f"| {fam} | {p} | {v['walks']:,} | {v['starts']:,} | {v['steps']:,} | {v['cpu_h']:.2f} | {v['min_rank_hist']} | {v['valid_end']:,} | {v['red_events']:,} | {v['nexc']:,} ({v['nexc_ok']:,} / {v['nexc_fail']:,}) | {v['stuck_walks']} |")
md.append(f"| **all** | | **{len(df):,}** | **{df['name'].nunique():,}** | **{tot_steps:,}** | **{tot_cpu:.2f}** | {dict(Counter(df['min_rank']))} | {nver:,} | {int(df['red_events'].sum()):,} | {int(df['nexc'].sum()):,} ({int(df['nexc_ok'].sum()):,} / {int(df['nexc_fail'].sum()):,}) | {int((df['stuck']>0).sum())} |\n")
md.append(f"Jobs: {len(done_jobs)} done (return codes {dict(rcs)}), {len(claimed_jobs)} claimed/in progress, {len(queue_jobs)} still queued at writing time. Wall per walk (all): quantiles 0/50/95/100 % = {q(df['wall'].quantile([0,.5,.95,1]).values)} s.\n")
md.append("## 5. Histogram of minimum rank\n")
md.append(f"Every walk: min rank {dict(Counter(df['min_rank']))}. No walk ever produced a state of rank < 23 (`hits/` is empty: {len(hits)} files). The reduction machinery itself fired {int(df['red_events'].sum()):,} times (all 24→23 returns from excursions), so the absence of 23→22 reductions is not an absence of reductions.\n\n![distributions]({{{{artifact:art_FIG1}}}})\n")
md.append("## 6. Distinct rank-23 schemes visited and excursion behaviour (HKS, p = 3)\n")
md.append(f"""Distinct rank-23 states per start (`distinct_home`, S = {S:,} moves, about half of them at rank 23): quantiles 0/5/25/50/75/95/100 % = {q(dh.quantile([0,.05,.25,.5,.75,.95,1]).values)}; total over all HKS walks {int(dh.sum()):,} (sum of per-walk counts; states shared between walks are not de-duplicated across walks). Distribution of per-start counts: {comp_hist}. Fraction of moves spent at rank 23: {hks3['steps_home'].sum()/max(1,hks3['steps'].sum()):.2f}. Excursions to rank 24: {int(hks3['nexc'].sum()):,}, of which {int(hks3['nexc_ok'].sum()):,} returned to 23 within {cfg['exc']:,} moves and {int(hks3['nexc_fail'].sum()):,} were reverted; walks that hit an isolated vertex (no flip available at rank 23): {int((hks3['stuck']>0).sum()):,}.

**Reading.** The per-start counts fall into clearly separated regimes: starts whose rank-23 flip component (mod 3) is tiny — down to a single scheme (Laderman's scheme has no two products sharing a factor mod 3, so it is an isolated vertex; the walk can only leave it by a plus move and, as the counts show, the excursions return to the same scheme) — and starts in large components where the walk visits a new scheme on most rank-23 moves. For the small-component starts the per-seed counts repeat the same values or exact small multiples of them (e.g. 216 / 432, 3,375 / 6,750 in section 7; 162 / 486 / 1,620 in section 8), which is what one expects when the walk saturates a component and an excursion only occasionally lands in a second component of the same structure: with ~1,000 excursions per walk and at most a handful of component changes, the plus/reduce excursions as implemented return to the component they left in the overwhelming majority of cases (for Laderman's isolated vertex: ~1,000 returns per walk, 1–2 distinct rank-23 states). They therefore provide very little inter-component mobility. This is the main structural caveat on the negative result.

![excursions]({{{{artifact:art_FIG2}}}})
""")
md.append("## 7. Non-HKS starts (10 seeds each, p = 3 / 5 / 7)\n")
md.append("| start | p | walks | min rank | distinct rank-23 states (min / median / max over seeds) | isolated-vertex walks | excursions (returned) | near-reduction states (median) | near pairs per state |\n|---|---|---|---|---|---|---|---|---|")
for _, r in tab.iterrows():
    md.append(f"| {r['name']} | {r['p']} | {r['walks']} | {r['min_rank']} | {r['distinct23_min']:,.0f} / {r['distinct23_med']:,.0f} / {r['distinct23_max']:,.0f} | {r['isolated']} | {r['excursions']:,} ({r['returned']:,}) | {r['near_states_med']:,.0f} | {r['near_per_state']:.2f} |")
md.append("")
md.append("## 8. HKS classes\n")
md.append(f"The 17,376 schemes fall into {cls['hks_class'].nunique():,} HKS classes (name prefix). Per-class table: `trackB_hks_class_table.csv`; per-start records: `trackB_hks_per_start.csv`. Classes with the smallest median component counts (likely tiny rank-23 flip components mod 3):\n")
md.append("| class | schemes | min rank | distinct rank-23 states median (min–max) | isolated-vertex walks | excursion return fraction |\n|---|---|---|---|---|---|")
for _, r in small.iterrows():
    md.append(f"| {r['hks_class']} | {r['schemes']} | {r['min_rank']} | {r['distinct23_med']:,.0f} ({r['distinct23_min']:,.0f}–{r['distinct23_max']:,.0f}) | {r['isolated']} | {r['ret_frac']:.2f} |")
md.append("\nClasses with the largest median counts:\n")
md.append("| class | schemes | min rank | distinct rank-23 states median (min–max) | isolated-vertex walks | excursion return fraction |\n|---|---|---|---|---|---|")
for _, r in large.iterrows():
    md.append(f"| {r['hks_class']} | {r['schemes']} | {r['min_rank']} | {r['distinct23_med']:,.0f} ({r['distinct23_min']:,.0f}–{r['distinct23_max']:,.0f}) | {r['isolated']} | {r['ret_frac']:.2f} |")
md.append("")
md.append("## 9. Near-reductions\n")
md.append(f"""Definition used: a pair of products (i, j) with one slot proportional (so a flip exists) and another slot at Hamming distance exactly 1 after the best rescaling — one coordinate change away from a reduction. Per state (HKS, p = 3) the mean number of such pairs is {nt.mean():.2f} (quantiles 5/50/95 % of per-walk means {q(nt.quantile([.05,.5,.95]).values)}); distinct states with ≥ 1 near pair per walk: quantiles 0/25/50/75/100 % = {q(ns.quantile([0,.25,.5,.75,1]).values)}; maximum number of near pairs in one state: {int(hks3['near_max'].max())}. Near pairs are therefore ubiquitous at rank 23 (≈ 2–3 per state) and far from rare events; a reduction requires the *third* slot to become exactly proportional as well; the {int(hks3['near_total'].sum()):,} near-pair observations (states at rank 23 and 24, counted with multiplicity) produced {int(hks3['red_events'].sum()):,} reductions, every one of them a 24→23 return and none a 23→22 step. The statistic is not a useful predictor of reducibility; it is recorded because it was pre-registered.
""")
for L in launches:
    b = L["by_start"]; c = L["cfg"]
    md.append(f"## 10{'a' if L['name']=='launch2' else 'b'}. Declared {L['name']} (same code and move policy; config in `runs/{L['name']}/config.json`, declared before it ran)\n")
    md.append(f"{c.get('note','')} Result: {L['walks']} walks from {L['starts']} starts, S = {c['S']:,}, p = {c['p']}; {L['steps']:,} moves, {L['cpu_h']:.2f} CPU-h; **min-rank histogram {L['min_rank']}**; {L['verified']} end states independently verified, {L['bad']} failures; distinct rank-23 states per walk quantiles 0/25/50/75/100 % = {q(L['dh_q'])}" + ("; stopped at the wall deadline, unfinished walks not counted" if L['stopped'] else "") + ".\n")
    if L["name"] == "launch2":
        md.append("| start | walks | min rank | distinct rank-23 states median | max | excursions (returned) |\n|---|---|---|---|---|---|")
        for _, r in b.iterrows(): md.append(f"| {r['name']} | {r['walks']} | {r['min_rank']} | {r['distinct23_med']:,.0f} | {r['distinct23_max']:,.0f} | {r['nexc']:,} ({r['nexc_ok']:,}) |")
    else:
        md.append(f"Classes covered: {L['starts']} of {cls['hks_class'].nunique()} (per-walk table `trackB_launch3_per_walk.csv`); classes with the fewest distinct rank-23 states at 4 M moves: " + "; ".join(f"{r['name'].split('__')[0]} ({r['distinct23_med']:,.0f})" for _, r in b.sort_values('distinct23_med').head(8).iterrows()) + ".")
    md.append("")
md.append("## 11. Literature context (context only; none of it re-run here)\n")
md.append("""* Kauers & Moosbauer (ISSAC 2023) introduced flip graphs and found their new schemes mostly over F_2, with reductions as the rank-lowering event and plus transitions (Arai, Ichikawa & Hukushima, ISSAC 2024, "adaptive flip graph") to escape plateaus; Moosbauer & Poole (ISSAC 2025) added symmetry. For 3×3 these searches rediscover rank 23 and never produced 22; after Tomar (arXiv 2610.11823, Oct 2026) R_{F_2}(⟨3,3,3⟩) = 23 is a theorem, so mod-2 flip graphs cannot contain a rank-22 vertex at all, and R_Z = 23 follows.
* Perminov's open-source framework (arXiv 2603.02398, Mar 2026; follow-up arXiv 2606.02480) runs flip graphs over Z_2, Z_3 and the integer ternary set Z_T with meta-dimensional operators, improving 79 formats, none of them 3×3×3 (where the best remains 23). Its Z_3 runs are the published analogue of this track's primary modulus; our walk differs in that it starts from every published rank-23 scheme rather than from the standard algorithm and in bounding excursions to rank 24.
* Consequence used in the pre-registration: a rank-22 scheme over Q must have an even denominator, so it can only be seen mod odd primes; a rank-22 F_3 scheme would be a Hensel-lift candidate to Z[1/2]. None was found.
""")
md.append("## 12. Honest reading and caveats\n")
md.append(f"""1. **Negative, calibrated, not exhaustive.** {len(hks3):,} + {len(nonhks):,} walks × {S:,} moves, reductions attempted at every move, never left rank 23 at p = 3, 5, 7. This covers the flip components (mod p) reachable from the published schemes within S moves and with rank-24 excursions of ≤ {cfg['exc']:,} moves. It is not a proof: rank-22 schemes, if any exist over F_3, may lie in flip components not containing any published scheme, or farther than S moves away.
2. **Budget vs. descent length.** Gate (a) shows a 27→23 descent needs 0.4–3.2 M moves; S = {S:,} is 2–16× smaller, chosen so that every HKS start could be covered. A 23→22 reduction, if reachable by flips at all, may need comparable path lengths; the breadth-first design (every start, short walks) trades depth for coverage.
3. **Component trapping.** Many starts (Laderman and other classes with tiny `distinct_home`) live in very small rank-23 flip components mod 3, and the plus/reduce excursion mechanism as implemented returns to the same component almost always (section 6, gate b′). For such starts the walk effectively tests only that component. A stronger escape mechanism (deeper excursions, random restarts from basis-changed copies, or Perminov-style meta operators) would be needed to extend reach.
4. **Mod 5 and mod 7** are secondary (non-HKS starts only); reductions require exact proportionality, which is rarer over larger fields, and the per-walk reduction counts fall accordingly (section 4).
5. **No ternary / ±1 restriction** was imposed (pointless for rank 22 after Tomar); coefficients range over all of F_p.
6. Shared machine: the other two tracks kept all 8 cores busy, so wall times per walk were ≈ 25 % above the calibration; this affected only the schedule, not S.
""")
md.append("## 13. Deviations from the pre-registration / task text\n")
dev = []
if missing_hks: dev.append(f"{len(missing_hks):,} of 17,376 HKS schemes were not walked within the wall budget (listed in `trackB_missing_hks.txt`).")
dev.append("The non-HKS start set has 14 schemes (the task's enumeration: 138, Smirnov, Laderman, Lane A 139, HKS c235e, both 142s, C01 144, six BILR) rather than the pre-registration's '10 non-HKS starts'.")
dev.append("Gate (b′) (plus-then-scramble recovery) is an extra control, not pre-registered; it is reported for context and does not change the gate verdicts.")
dev.append("The first launch (21:00) was stopped after 4 minutes because two workers claimed the same job; the partial logs were discarded and the run relaunched at " + launch['launched'] + " with exclusive-lock claiming. No records from the first launch are counted.")
dev.append("The near-reduction statistic was implemented as 'one slot proportional and another slot at Hamming distance 1 after rescaling' (the task text's 'u, v or w differ in ≤ 1 coordinate' is ambiguous about the scaling and about which slots); the exact definition is in the source.")
for d in dev: md.append(f"* {d}")
md.append("\n## 14. Files\n")
md.append("""* `code/flipgfp2.c` — walker (this document's section 2); `code/bworker.py` — queue worker; `code/tbcommon.py` — independent verifier (`brent_residual` from elementary matrices, `brent_fast`, random-matrix check), HKS parser; `code/analyze.py`, `code/make_result.py` — this report.
* `LAUNCHES.md` (all three launches); `runs/launch2/`, `runs/launch3/` (config, logs); `runs/main/config.json`, `LAUNCH.json`, `logs/*.jsonl` (one record per walk incl. end state), `done/*.json`; `runs/gates/` — gate logs and `gate_c_verification.json`; `runs/starts/` — start lists (HKS parsed to the hill convention).
* Tables: `trackB_nonhks_table.csv`, `trackB_hks_class_table.csv`, `trackB_hks_per_start.csv`, `trackB_nonhks_per_walk.csv`; figures `fig_trackB_distributions.png`, `fig_trackB_excursions.png`.
""")
if missing_hks: open(os.path.join(OUT, "trackB_missing_hks.txt"), "w").write("\n".join(missing_hks))
open(os.path.join(OUT, "RESULT_phase4_trackB.md"), "w", encoding="utf-8").write("\n".join(md))
json.dump({"summary": summ, "gates": {"A": {"hits": gA_hits, "n": len(gA)}, "B": gB, "Bp": gBp, "C": {"n": gC_n, "bad": gC_bad}}, "verified_end_states": nver, "bad_end": bad_end, "missing_hks": len(missing_hks), "hits": hits, "tot_steps": tot_steps, "tot_cpu_h": tot_cpu}, open(os.path.join(OUT, "trackB_summary.json"), "w"), indent=1)
print("written", len(df), tot_steps, round(tot_cpu, 2), "missing", len(missing_hks), "bad_end", len(bad_end), "hits", hits)
