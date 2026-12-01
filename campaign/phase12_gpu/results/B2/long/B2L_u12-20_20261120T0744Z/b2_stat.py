"""b2_stat.py -- the Block 2 design statistic of one unit (PREREG 'Amendments after council round 3', Block 2 decision rules).

Usage: python b2_stat.py CKPT.npz STARTS.npz SUMMARY.json OUT.json [P=3] [PPLUS CAP]
PPLUS and CAP are the unit's configuration from the job script; they are used when summary.json is missing (a unit stopped
after its first checkpoint) and must agree with summary.json otherwise.

Ranking levels, from the first-best states (BEST_S, BEST_F) of the mobile walks that did not start from a 139 seed (start
categories 'named' and 'hks' of ckpt_census.py; the immobile starts have weight 0 in the v2 start files), in registered order:
  cand  walks whose first-best support is <= 137, plus 1 if summary.json reports a state of rank < 23
  N138  walks at support <= 138
  N139  distinct canonical support patterns off the known ones (known_keys.json) at support <= 139
  D139  distinct starts of such walks reaching support <= 139
  N140  distinct canonical patterns off the known ones at support <= 140
Two exclusions (registered with the code review loop Y1 amendment): D139 leaves out starts whose own support is already <= 139, and
the pattern counts leave out canonical patterns that are already the pattern of a start (hks2688-2690 at 140, hks1888-1889 at
141 in the v2 files), so that a walk that has not moved counts nowhere.
Events (event rule and futility; code review loop Y1 B1), over ALL walks of the unit including the 139 seeds:
  walks_le138   walks at first-best support <= 138 (each walk once; a candidate at <= 137 is included)
  walks_le137   walks at first-best support <= 137
  low_rank      1 if summary.json reports a state of rank < 23
  N139_all      distinct canonical patterns off the known ones at support <= 139 among the first-best states of all walks
Descriptive: N141 (mobile), walk counts, final rank-23 fraction (all walks and mobile walks), move counters, steps per walk.
ranked: summary.json present, --max-steps 30,000,000 reached, the four exact-check equalities hold, and the unit's census
(ck/census.json next to OUT) exists and has no support mismatch.  Without summary.json, low_rank is read from the checkpoint's
current ranks and from records.jsonl next to SUMMARY.
"""
import json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
AUD = os.path.join(os.path.dirname(HERE), "audit")
for p in (HERE, AUD):
    sys.path.insert(0, p)
from ckpt_census import masks_of, KNOWN  # noqa: E402
from rec_census import canon  # noqa: E402

SEEDS = {"smirnov139", "laneA139", "c235e139", "classD139"}
IMMOBILE = {"bilr_zfzt", "bilr_addtlone", "bilr_addtltwo"}
KNOWN_KEYS = set(KNOWN.values())
TGT = 23


def start_info(starts, P):
    S = np.load(starts); names = [str(x) for x in S["NAME"]]
    V0 = S["V"].astype(np.int64); R0 = S["RANK"]
    nz = ((V0 % P) != 0) & (np.arange(V0.shape[1])[None, :] < R0[:, None])[:, :, None, None]
    sup = nz.sum(axis=(1, 2, 3))
    keys = set()
    for k in np.where((sup <= 141) & (R0 == TGT))[0]:
        m = [int(sum(1 << (9 * s + i) for s in range(3) for i in range(9) if nz[k, t, s, i])) for t in range(TGT)]
        keys.add(canon(sorted(m)))
    return names, sup, keys


def pattern_mins(mask, B, M, exclude):
    raw = {}
    for w in np.where(mask & (B <= 141))[0]:
        key = tuple(sorted(int(x) for x in M[:TGT, w]))
        raw[key] = min(int(B[w]), raw.get(key, 999))
    out = {}
    for key, s in raw.items():
        ck = canon(list(key))
        if ck in KNOWN_KEYS or ck in exclude:
            continue
        out[ck] = min(s, out.get(ck, 999))
    return out, len(raw)


def stat(ckpt, starts, summary, out, P=3, spec=None):
    Z = np.load(ckpt)
    names, ssup, start_keys = start_info(starts, P)
    which = Z["which"]
    cat = np.array(["seed" if n in SEEDS else ("immobile" if n in IMMOBILE else "mobile") for n in names])[which]
    B = Z["BEST_S"].astype(np.int64); Rk = Z["Rk"]
    allw = B < (1 << 30); mob = cat == "mobile"; reached = mob & allw
    _, M = masks_of(Z["BEST_F"])
    cm, nraw = pattern_mins(reached, B, M, start_keys)
    ca, _ = pattern_mins(allw & (B <= 139), B, M, start_keys)
    cnt = lambda d, smax: sum(1 for s in d.values() if s <= smax)
    pre139 = set(np.where(ssup <= 139)[0].tolist())
    s = json.load(open(summary)) if summary and os.path.exists(summary) else None
    low_rank = 0
    if s is not None:
        mr = s.get("min_recorded_rank"); mn = s.get("min_rank_now")
        low_rank = int((mr is not None and mr < TGT) or (mn is not None and mn < TGT))
    else:   # partial unit: current ranks in the checkpoint and the records written so far (code review loop Y2 N4)
        low_rank = int((Rk < TGT).any())
        rp = os.path.join(os.path.dirname(os.path.abspath(summary)) if summary else ".", "records.jsonl")
        if not low_rank and os.path.exists(rp):
            for line in open(rp):
                try:
                    if json.loads(line)["rank"] < TGT:
                        low_rank = 1; break
                except (ValueError, KeyError):
                    continue
    args = (s or {}).get("args", {})
    pp, cap = args.get("pplus"), args.get("cap")
    if spec is not None:
        if s is not None:
            assert float(pp) == float(spec[0]) and int(cap) == int(spec[1]), (pp, cap, spec)
        pp, cap = float(spec[0]), int(spec[1])
    ranked = False
    if s is not None and s.get("reached_max_steps"):
        v = s["verify"]
        ranked = (v["current_valid"] == v["sample"] and v["current_support_consistent"] == v["sample"]
                  and v["best_valid"] == v["best_written"] and v["records_valid"] == v["records"])
        ranked = ranked and args.get("max_steps") == 30000000
        cpath = os.path.join(os.path.dirname(os.path.abspath(out)), "ck", "census.json")
        if ranked:   # the census must exist and show no support mismatch (code review loop Y2 N5)
            ranked = os.path.exists(cpath)
            if ranked:
                c = json.load(open(cpath))
                ranked = c["current"]["support_mismatch"] == 0 and c["best"]["support_mismatch"] == 0
    cnts = (s or {}).get("counters", {})
    return dict(config=dict(pplus=pp, cap=cap, cap_plus=args.get("cap_plus"), seed=args.get("seed"),
                            max_steps=args.get("max_steps"), starts=args.get("starts")),
                ranked=bool(ranked), summary_present=s is not None, steps_per_walk=(s or {}).get("steps_per_walk"),
                busy_s=(s or {}).get("busy_s"),
                levels=dict(cand=int((reached & (B <= 137)).sum()) + low_rank, N138=int((reached & (B <= 138)).sum()),
                            N139=cnt(cm, 139), D139=int(len(set(which[reached & (B <= 139)].tolist()) - pre139)), N140=cnt(cm, 140)),
                events=dict(walks_le138=int((allw & (B <= 138)).sum()), walks_le137=int((allw & (B <= 137)).sum()),
                            low_rank=low_rank, N139_all=cnt(ca, 139)),
                descriptive=dict(N141=cnt(cm, 141), mobile_walks=int(mob.sum()), mobile_walks_reaching_23=int(reached.sum()),
                                 final_rank23_fraction=round(float((Rk == TGT).mean()), 4),
                                 final_rank23_fraction_mobile=round(float((Rk[mob] == TGT).mean()), 4) if mob.any() else None,
                                 raw_patterns_le141=nraw, counters={k: cnts.get(k) for k in ("flip_try", "accepted", "no_partner", "plus")}))


if __name__ == "__main__":
    ck, st, sm, out = sys.argv[1:5]
    P = int(sys.argv[5]) if len(sys.argv) > 5 else 3
    spec = (sys.argv[6], sys.argv[7]) if len(sys.argv) > 7 else None
    r = stat(ck, st, sm, out, P, spec); r["source"] = ck
    json.dump(r, open(out, "w"), indent=1)
    print(json.dumps(dict(levels=r["levels"], events=r["events"], ranked=r["ranked"], config=r["config"])))
