"""b2_decide.py -- mechanical application of the Block 2 decision rules (PREREG 'Amendments after council round 3').

Usage: python b2_decide.py OUT.json --ref PPLUS CAP STAT.json [STAT.json ...] [--futility]
STAT.json files are b2_stat.py outputs (one per unit).  Units are grouped into configurations by (plus probability, cap).
Rules, in this order:
 1. Event rule: a configuration with a walk at support <= 138 (any walk, including walks from the 139 seeds; a candidate at
    <= 137 is such a walk) or a state of rank < 23 in any of its units, ranked or not, is chosen; with several, the one with
    the most such walks (events.walks_le138 + events.low_rank summed over its units; each walk counted once).  A tie at the
    top is not broken by this tool: the output lists the tied configurations and the lead decides and records it.
 2. Otherwise only ranked units count (units that completed their --max-steps), and only configurations with at least three
    ranked units are ranked.  A configuration ranks above another at a level when its lowest ranked unit exceeds the other's
    highest there; levels in order cand, N138, N139, D139, N140; the first level at which one of the two ranks above the other
    decides the pair.  The configuration that ranks above every other ranked configuration is chosen.
 3. Otherwise the reference configuration (--ref PPLUS CAP) is carried forward.
With --futility, also reports the futility test over all given units, from the all-walk events: no walk at <= 138, no state
of rank < 23, and no off-known canonical pattern at <= 139 among the first-best states of all walks means futility.
Readings fixed here (registered with the code review loop Y1 amendment): (a) on rung 2 the reference is the rung-1 choice at cap
155/160 (call with --ref PSEL 155 and include that configuration's rung-1 stat files); (b) configurations that are not ranked
are left out of 'ranks above every other'; (c) the futility output covers only the units given: it must be given every ladder unit of both rungs (a separate call over
B2/r1_u*/stat.json and B2/r2_u*/stat.json), and the lead adds G03, G04 and any other track ('no candidate on any track');
(d) a sole ranked configuration is not chosen by ranking (nothing to rank above); the reference is carried forward.
"""
import json, sys
from collections import defaultdict

LEVELS = ["cand", "N138", "N139", "D139", "N140"]


def above(a, b, lev):
    return min(u[lev] for u in a) > max(u[lev] for u in b)


def compare(a, b):
    for lev in LEVELS:
        if above(a, b, lev):
            return "A", lev
        if above(b, a, lev):
            return "B", lev
    return None, None


def main():
    args = sys.argv[1:]
    out = args.pop(0)
    assert args.pop(0) == "--ref"
    ref = (float(args.pop(0)), int(args.pop(0)))
    fut = "--futility" in args
    files = [a for a in args if a != "--futility"]
    units = [json.load(open(f)) | {"file": f} for f in files]
    groups = defaultdict(list)
    for u in units:
        if u["config"]["pplus"] is None or u["config"]["cap"] is None:
            continue
        groups[(float(u["config"]["pplus"]), int(u["config"]["cap"]))].append(u)
    res = dict(reference=list(ref), configs={}, pairs=[], choice=None, reason=None)
    skipped = [u["file"] for u in units if u["config"]["pplus"] is None or u["config"]["cap"] is None]
    for k, us in sorted(groups.items()):
        rk = [u["levels"] for u in us if u["ranked"]]
        res["configs"][f"{k[0]}/{k[1]}"] = dict(units=len(us), ranked_units=len(rk), ranked=len(rk) >= 3,
                                               events=sum(u["events"]["walks_le138"] + u["events"]["low_rank"] for u in us),
                                               levels={lev: [u["levels"][lev] for u in us] for lev in LEVELS},
                                               ranked_flags=[u["ranked"] for u in us])
    res["skipped_without_config"] = skipped
    ev = {k: c["events"] for k, c in res["configs"].items() if c["events"] > 0}
    if ev:
        top = max(ev.values()); tied = sorted(k for k, v in ev.items() if v == top)
        if len(tied) == 1:
            res["choice"], res["reason"] = tied[0], f"event rule: {top} walks at <= 138 or states of rank < 23 (all: {ev})"
        else:
            res["choice"], res["reason"] = None, f"event rule tie between {tied} at {top}: the lead decides and records (all: {ev})"
            res["tied"] = tied
    else:
        ranked = {k: [u["levels"] for u in groups[(float(k.split('/')[0]), int(k.split('/')[1]))] if u["ranked"]]
                  for k, c in res["configs"].items() if c["ranked"]}
        winners = []
        for a in ranked:
            beats_all = True
            for b in ranked:
                if a == b:
                    continue
                w, lev = compare(ranked[a], ranked[b])
                res["pairs"].append(dict(a=a, b=b, winner={"A": a, "B": b}.get(w), level=lev))
                if w != "A":
                    beats_all = False
            if beats_all and len(ranked) > 1:
                winners.append(a)
        if len(winners) == 1:
            res["choice"], res["reason"] = winners[0], "ranks above every other ranked configuration"
        else:
            res["choice"], res["reason"] = f"{ref[0]}/{ref[1]}", "no configuration ranks above every other: reference carried forward"
    if fut:
        w138 = sum(u["events"]["walks_le138"] for u in units); lr = sum(u["events"]["low_rank"] for u in units)
        n139 = sum(u["events"]["N139_all"] for u in units)
        res["futility"] = dict(futile=(w138 == 0 and lr == 0 and n139 == 0), walks_le138_total=w138, low_rank_total=lr,
                               N139_all_total=n139, units=len(units), scope="these units only: give every ladder unit of both rungs, and add G03, G04 and other tracks")
    json.dump(res, open(out, "w"), indent=1)
    print(json.dumps({k: res[k] for k in ("choice", "reason")} | ({"futility": res["futility"]} if fut else {})))


if __name__ == "__main__":
    main()
