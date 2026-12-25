"""make_figures.py - draws the two figures of the LaTeX paper (12 December 2026).

Usage: python make_figures.py STRATA21.json S38_FINAL2.json OUTDIR

Figure fig_strata.pdf: the six-product rebuild of R by removed support. Counts per stratum are read from the final report of
Phase 21 (campaign/phase21_cert/results/strata21_20261212T070629Z.json, key 'strata'); in that report the 19 sets of the
stratum 38 that Phase 20 left undecided are still 'undecided', and they are counted as ALL_REFUTED from the record of block
E21_P20 (campaign/phase21_cert/results/s38_final2.json, key 'statuses_e21_p20'), which decided all 19 with checked proofs.
The script checks that every stratum is then fully decided and that the strata hold 50,601 representatives in all.

Figure fig_filter.pdf: the Kruskal pre-filter and the speed-up of the five-product rebuild of R. The numbers are those of
Section 4.4 of the campaign report (version 1.4.1): instances certified by the filter out of 8,855 four-product and 33,649
five-product rebuild instances modulo 3, and the estimated (208 h) and measured (5.7 h) wall times with six workers.
Needs numpy and matplotlib."""
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

matplotlib.rcParams.update({"font.size": 8, "axes.titlesize": 8, "axes.labelsize": 8, "xtick.labelsize": 6,
                            "ytick.labelsize": 6, "legend.fontsize": 7, "axes.spines.top": False,
                            "axes.spines.right": False, "pdf.fonttype": 42, "font.family": "DejaVu Sans"})
C_UNSAT, C_REF, GREY = "#2b5c8a", "#e08a2e", "#888888"


def strata_figure(strata_json, s38_json, out):
    st = json.load(open(strata_json, encoding="utf-8"))["strata"]
    s38 = json.load(open(s38_json, encoding="utf-8"))
    S = sorted(int(k) for k in st)
    uns, ref, reps = [], [], []
    for s in S:
        v = st[str(s)]
        u, a = v["status"].get("UNSAT", 0), v["status"].get("ALL_REFUTED", 0)
        und = v["status"].get("undecided", 0)
        if s == 38:
            add = s38["statuses_e21_p20"].get("ALL_REFUTED", 0)
            if add != und or s38["e21_p20_decided"] != und:
                raise SystemExit("stratum 38: the sets decided by E21_P20 do not match the undecided sets")
            a += add
            und = 0
        if und or u + a != v["representatives"]:
            raise SystemExit(f"stratum {s} is not fully decided")
        uns.append(u); ref.append(a); reps.append(v["representatives"])
    if sum(reps) != 50601:
        raise SystemExit(f"the strata hold {sum(reps)} representatives, not 50,601")
    # Two panels (referee request, 25 Dec 2026): (a) counts on a log scale, so that small ALL_REFUTED counts are visible;
    # (b) the ALL_REFUTED share of each stratum.  The bands are the groups of Table 4 with the phases that decided them.
    fig, (ax, bx) = plt.subplots(2, 1, figsize=(6.3, 4.2), sharex=True, gridspec_kw=dict(height_ratios=[1.6, 1]))
    x = np.arange(len(S))
    ax.bar(x - 0.19, uns, 0.38, color=C_UNSAT, label="no admissible pattern (UNSAT)")
    ax.bar(x + 0.19, [max(r, 0.8) if r else 0 for r in ref], 0.38, color=C_REF, label="every admissible pattern refuted (ALL_REFUTED)")
    ax.set_yscale("log")
    ax.set_ylim(0.8, 3e5)
    ax.set_ylabel("orbit representatives")
    for xi, r in zip(x, reps):
        ax.text(xi, r * 1.6, f"{r:,}", ha="center", va="bottom", fontsize=5.5, rotation=90)
    for a_, b_, lab in [(27, 36, "Phases 13, 16, 17"), (37, 38, "13, 16, 17, 20, 21"), (39, 42, "Phases 13, 21")]:
        xa, xb = S.index(a_) - 0.4, S.index(b_) + 0.4
        ax.plot([xa, xb], [1.2e5, 1.2e5], color=GREY, lw=0.8, solid_capstyle="butt")
        ax.text((xa + xb) / 2, 1.4e5, lab, ha="center", va="bottom", fontsize=6.5, color="#444444")
    share = [100.0 * r / t for r, t in zip(ref, reps)]
    bx.bar(x, share, 0.72, color=C_REF)
    bx.set_ylabel("ALL_REFUTED (%)")
    bx.set_ylim(0, 100)
    h, l = ax.get_legend_handles_labels()
    bx.legend(h, l, loc="upper left", frameon=False)
    bx.set_xticks(x)
    bx.set_xticklabels([str(s) for s in S])
    bx.set_xlabel("removed support $s$ (sum of the supports in R of the six freed products)", labelpad=6)
    for a_ in (ax, bx):
        a_.margins(x=0.02)
    fig.tight_layout()
    fig.savefig(out)
    return dict(strata=len(S), representatives=sum(reps), unsat=sum(uns), all_refuted=sum(ref))


def filter_figure(out):
    labs = ["R, 4 products", "C01, 4 products", "R, 5 products", "C01, 5 products"]
    cert, tot = [7974, 7423, 27538, 24362], [8855, 8855, 33649, 33649]
    share = [100 * c / t for c, t in zip(cert, tot)]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(6.3, 2.4), gridspec_kw=dict(width_ratios=[1.6, 1]))
    xx = np.arange(4)
    a1.bar(xx, share, 0.6, color=C_UNSAT)
    for xi, v in zip(xx, share):
        a1.text(xi, v + 2, f"{v:.1f}%", ha="center", va="bottom", fontsize=7)
    a1.set_xticks(xx); a1.set_xticklabels(labs)
    a1.set_ylim(0, 105); a1.set_ylabel("settled without solver (%)")
    a1.set_title("Kruskal pre-filter, rebuild instances modulo 3", loc="left")
    a2.bar([0, 1], [208, 5.7], 0.55, color=[GREY, C_UNSAT])
    a2.text(0, 213, "208 h\n(estimate)", ha="center", va="bottom", fontsize=7)
    a2.text(1, 10.7, "5.7 h\n(measured)", ha="center", va="bottom", fontsize=7)
    a2.set_xticks([0, 1]); a2.set_xticklabels(["without filters", "with pre-filter and\nspan restriction"])
    a2.set_ylim(0, 260); a2.set_ylabel("wall time with 6 workers (h)")
    a2.set_title("Five-product rebuild of R", loc="left")
    for ax, letter in ((a1, "a"), (a2, "b")):
        ax.text(-0.12, 1.06, letter, transform=ax.transAxes, fontsize=9, fontweight="bold", va="bottom", ha="right")
    fig.tight_layout()
    fig.savefig(out)
    return dict(shares=[round(v, 1) for v in share])


if __name__ == "__main__":
    strata_json, s38_json, outdir = sys.argv[1:4]
    os.makedirs(outdir, exist_ok=True)
    r1 = strata_figure(strata_json, s38_json, os.path.join(outdir, "fig_strata.pdf"))
    r2 = filter_figure(os.path.join(outdir, "fig_filter.pdf"))
    print(json.dumps(dict(fig_strata=r1, fig_filter=r2)))
