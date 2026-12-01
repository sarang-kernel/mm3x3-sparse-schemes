"""Aggregate Track B logs -> tables (CSV/JSON) and figures.  Everything computed from the JSONL logs."""
import os, sys, json, glob
from collections import Counter, defaultdict
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tbcommon import decode_end, brent_fast, random_matrix_check

def load_logs(logdir):
    rows = []
    for f in sorted(glob.glob(os.path.join(logdir, "*.jsonl"))):
        job = os.path.basename(f)[:-6]
        for l in open(f):
            try: d = json.loads(l)
            except json.JSONDecodeError: continue
            d["job"] = job; rows.append(d)
    df = pd.DataFrame(rows)
    if len(df):
        df["family"] = np.where(df["job"].str.startswith("hks_"), "HKS", "nonHKS")
        df["hks_class"] = df["name"].str.split("__").str[0].where(df["family"] == "HKS", df["name"])
        # dedupe (name, p, seed) keeping the first record (identical deterministic reruns)
        df = df.drop_duplicates(subset=["name", "p", "seed"], keep="first").reset_index(drop=True)
    return df

def verify_all_end_states(df, max_n=None):
    """Independent verification of every recorded end state (gate c on the main run)."""
    bad = []; n = 0
    for i, r in df.iterrows():
        if not isinstance(r.get("end"), str) or not r["end"]: continue
        s = decode_end(r["end"]); n += 1
        if len(s) != r["end_rank"] or brent_fast(s, int(r["p"])) != 0 or not random_matrix_check(s, int(r["p"]), trials=5):
            bad.append((r["name"], int(r["p"]), int(r["seed"])))
        if max_n and n >= max_n: break
    return n, bad

def summarize(df):
    out = {}
    for (fam, p), g in df.groupby(["family", "p"]):
        out[f"{fam}_p{p}"] = dict(
            walks=int(len(g)), starts=int(g["name"].nunique()), steps=int(g["steps"].sum()), cpu_h=float(g["wall"].sum() / 3600),
            min_rank_hist={int(k): int(v) for k, v in g["min_rank"].value_counts().sort_index().items()},
            status=dict(Counter(g["status"])), valid_end=int(g["valid_end"].sum()),
            red_events=int(g["red_events"].sum()), plus=int(g["plus"].sum()), nexc=int(g["nexc"].sum()), nexc_ok=int(g["nexc_ok"].sum()), nexc_fail=int(g["nexc_fail"].sum()),
            distinct_home_total=int(g["distinct_home"].sum()), distinct_all_total=int(g["distinct_all"].sum()),
            distinct_home_q=[float(x) for x in g["distinct_home"].quantile([0, .05, .25, .5, .75, .95, 1]).values],
            near_states_q=[float(x) for x in g["near_states"].quantile([0, .05, .25, .5, .75, .95, 1]).values],
            near_total_q=[float(x) for x in g["near_total"].quantile([0, .05, .25, .5, .75, .95, 1]).values],
            near_per_state_mean=float((g["near_total"] / g["steps"].clip(lower=1)).mean()),
            steps_home_frac=float(g["steps_home"].sum() / max(1, g["steps"].sum())), stuck_walks=int((g["stuck"] > 0).sum()),
            hsat=int(g["hsat"].sum()), wall_q=[float(x) for x in g["wall"].quantile([0, .5, .95, 1]).values])
    return out

def figures(df, outdir):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    try:
        from figure_style import apply_figure_style; apply_figure_style()
    except Exception: pass
    h = df[(df.family == "HKS") & (df.p == 3)]
    fig, axes = plt.subplots(1, 3, figsize=(13, 3.8))
    ax = axes[0]; vc = df.groupby(["p"])["min_rank"].value_counts().unstack(fill_value=0)
    vc.T.plot(kind="bar", ax=ax, width=0.8); ax.set_xlabel("minimum rank reached"); ax.set_ylabel("walks"); ax.set_title("Min rank per walk, all starts"); ax.legend(title="p")
    ax = axes[1]; ax.hist(h["distinct_home"], bins=50, color="#4C72B0"); ax.set_xlabel("distinct rank-23 schemes visited per start"); ax.set_ylabel("HKS starts"); ax.set_title("Distinct rank-23 schemes (HKS, p=3)")
    ax = axes[2]; ax.hist(h["near_states"], bins=50, color="#DD8452"); ax.set_xlabel("distinct states with >=1 near-reduction pair"); ax.set_ylabel("HKS starts"); ax.set_title("Near-reductions (HKS, p=3)")
    fig.tight_layout(); fig.savefig(os.path.join(outdir, "fig_trackB_distributions.png"), dpi=150); plt.close(fig)
    # excursion statistics
    fig, ax = plt.subplots(figsize=(5.5, 3.8))
    ax.hist((h["nexc_ok"] / h["nexc"].clip(lower=1)), bins=40, color="#55A868"); ax.set_xlabel("fraction of rank-24 excursions returning to 23 within 10^4 moves"); ax.set_ylabel("HKS starts")
    fig.tight_layout(); fig.savefig(os.path.join(outdir, "fig_trackB_excursions.png"), dpi=150); plt.close(fig)

if __name__ == "__main__":
    run = sys.argv[1]; df = load_logs(os.path.join(run, "logs"))
    print(len(df)); print(json.dumps(summarize(df), indent=1)[:3000])
