"""make_report12.py -- writes RESULT_phase12.md from the Phase 12 result files (campaign mm3x3).
Results are read from the result files, the start files and the ledger.  Registered constants and dated facts that no
result file holds (nbest limits, the supports of the three immobile starts, the amendments) are quoted from
PREREG_phase12.md and marked as such in the text.  References to the paper are written 'paper Section N' (numbering of
paper version 1.3); 'Section N' refers to this report.  Usage: python make_report12.py"""
import glob, hashlib, json, os, re
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results")
W3 = os.path.join(HERE, "w3")
LEDGER = os.path.join(HERE, "..", "phase11_methods", "ledger.jsonl")


def J(*p):
    f = os.path.join(*p)
    return json.load(open(f, encoding="utf-8-sig")) if os.path.exists(f) else None


def long_state():
    """State of the long run of Block 2: ('not run' | 'in progress' | 'complete', stat files, job events, decision).
    results/B2/long/jobs.jsonl is the lead's append-only registry of long-run jobs (one line per submission or end);
    each job archive is extracted into results/B2/long/ (top folder = run id); decision_long.json is the output of
    analysis/b2_decide.py --futility over the 36 units, written after unit 35."""
    B = os.path.join(RES, "B2", "long")
    lg = sorted(glob.glob(os.path.join(B, "*", "B2", "r3_u*", "stat.json")))
    jl = os.path.join(B, "jobs.jsonl")
    JL = [json.loads(x) for x in open(jl, encoding="utf-8-sig") if x.strip()] if os.path.exists(jl) else []
    dec = J(B, "decision_long.json")
    fu = (dec or {}).get("futility")
    started = {k for j in JL if j.get("event") == "ended" for k in j.get("units_started", [])}
    # the check counts only when every unit number 0 to 35 has been started (a unit killed before a checkpoint has no
    # stat.json but is a unit of the block) and the decision covers every statistic on hand
    if not (fu and started >= set(range(36)) and fu.get("units") == len(lg)):
        dec = None
    return ("complete" if dec else "in progress" if (JL or lg) else "not run"), lg, JL, dec


def n(x):
    return f"{x:,}" if isinstance(x, int) else str(x)


def sci(x):
    m, e = f"{x:.2e}".split("e")
    return f"{m} x 10^{int(e)}"


def pct(x, d=1):
    return f"{100 * x:.{d}f}"


_LED = None
def led(k):
    """Ledger entry number k."""
    global _LED
    if _LED is None:
        _LED = [json.loads(l) for l in open(LEDGER, encoding="utf-8") if l.strip()]
    e = _LED[k - 1]
    assert int(e["entry"]) == k, (k, e["entry"])
    return e


def long_end():
    """The lead's ledger entry for the interim check of the long run (method_id B2.long.futility), or None.  Its outcome
    'not_futile_no_further_block' means: the futility test failed only through walks that W2 lifted to known support-138
    classes, the condition for a further block was not met, and the long run ended with its 36 units."""
    led(1)
    es = [x for x in _LED if x.get("method_id") == "B2.long.futility"]
    return es[-1] if es else None


def long_ended(dec):
    """The B2.long.futility ledger entry if it records 'no further block' for this very decision file (SHA-256 equal), the
    decision is not futile only through walks at 138 or below (no state of rank below 23, no off-known pattern at 139 or
    below), and every long-run walk at 138 or below has a W2 lift record in a known class; otherwise None."""
    le = long_end()
    if not (dec and le and le.get("outcome") == "not_futile_no_further_block"):
        return None
    f = os.path.join(RES, "B2", "long", "decision_long.json")
    fu = dec["futility"]
    lifts = long_lifts()
    walks = {(u, r.get("walk")) for u, r in lifts}
    B = os.path.join(RES, "B2", "long")
    ev = {int(os.path.basename(os.path.dirname(s))[4:]) for s in glob.glob(os.path.join(B, "*", "B2", "r3_u*", "stat.json"))
          if json.load(open(s))["events"]["walks_le138"] > 0}
    jl = os.path.join(B, "jobs.jsonl")
    hits = {k for x in open(jl, encoding="utf-8-sig") if x.strip() for j in [json.loads(x)] if j.get("event") == "ended"
            for k in j.get("hit_units", [])} if os.path.exists(jl) else set()
    ok = (hashlib.sha256(open(f, "rb").read()).hexdigest() == le.get("decision_sha256") and not fu["futile"]
          and fu["low_rank_total"] == 0 and fu["N139_all_total"] == 0 and len(walks) == fu["walks_le138_total"]
          and {u for u, _ in walks} == ev | hits and all(lift_known(r) for _, r in lifts))
    return le if ok else None


def lift_known(r):
    """A W2 lift record that is an exact rank-23 support-138 scheme (identities and products verified) in a known class."""
    v = r.get("verify") or {}
    return bool(r.get("lifted") and r.get("known_class") and r.get("support") == 138 and v.get("rank") == 23
                and v.get("support") == 138 and v.get("identities") and v.get("products"))


def long_lifts():
    """W2 lift records of long-run walks at 138 or below: results/B2/long/<run id>/lc_uKK/lift_classify.jsonl, as
    (unit, record) pairs in unit order."""
    out = []
    for f in sorted(glob.glob(os.path.join(RES, "B2", "long", "*", "lc_u*", "lift_classify.jsonl"))):
        u = int(os.path.basename(os.path.dirname(f))[4:])
        out += [(u, json.loads(l)) for l in open(f, encoding="utf-8") if l.strip()]
    seen, one = set(), []   # one record per walk (the first), so that displays count walks
    for u, r in sorted(out, key=lambda x: x[0]):
        if (u, r.get("walk")) not in seen:
            seen.add((u, r.get("walk"))); one.append((u, r))
    return one

MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
def day_range(a, b):
    """'14 to 17 November 2026' from two ledger time stamps 'YYYY-MM-DD hh:mm:ss' of one month."""
    ya, ma, da = (int(x) for x in a[:10].split("-")); yb, mb, db = (int(x) for x in b[:10].split("-"))
    assert (ya, ma) == (yb, mb)
    return f"{da} to {db} {MONTHS[ma - 1]} {ya}"


def start_weights(fn):
    """Named starts and their walk shares in a start file (numpy is needed; None without it)."""
    try:
        import numpy as np
    except ImportError:
        return None
    z = np.load(os.path.join(HERE, "starts", fn), allow_pickle=True)
    nm = [str(x) for x in z["NAME"]]; w = z["WEIGHT"].astype(float); w = w / w.sum()
    named = {a: float(b) for a, b in zip(nm, w) if not re.fullmatch(r"hks\d+", a)}
    return dict(n=len(nm), named=named, hks_n=len(nm) - len(named), hks_share=1.0 - sum(named.values()))


def ledger_head():
    lines = [l for l in open(LEDGER, encoding="utf-8") if l.strip()]
    import hashlib
    return len(lines), hashlib.sha256(lines[-1].rstrip("\n").encode()).hexdigest()[:16]


def g00():
    out = []
    names = {"school3": "schoolbook over F3", "R3": "R family over F3", "school2": "schoolbook over F2",
             "strict3": "strict starts over F3"}
    rows = ["| run | walks | walk steps | steps per busy second | lowest support at rank 23 | walks with an accepted move at rank 23 |",
            "|---|---|---|---|---|---|"]
    for k, lab in names.items():
        s = J(RES, "G00", f"summary_{k}.json")
        if s:
            rows.append(f"| {lab} | {n(s['nwalk'])} | {sci(s['walk_steps'])} | {sci(s['walk_steps_per_busy_s'])} | "
                        f"{s['min_best_support']} | {n(s['walks_reaching_target'])} |")
    return "\n".join(rows)


def shares(c):
    """Accepted and no-partner shares of the flip tries, from a counters dict."""
    return f"{pct(c['accepted'] / c['flip_try'])} / {pct(c['no_partner'] / c['flip_try'])}"


def block1():
    """Block 1 table: registered configuration, depth (steps, busy hours, accepted and no-partner shares of the flip tries,
    rank-24 share of the walks at the end) and outcome of each run."""
    rows = ["| run | track | field | start file | cap / plus cap | T range | plus probability | seed | walk steps | busy GPU hours | "
            "accepted / no-partner share of tries (percent) | walks at rank 24 at the end (percent) | lowest support at rank 23 | "
            "lowest recorded rank | records | exact checks |", "|" + "---|" * 16]
    done = []
    for g, (tr, fld) in {"G01": ("strict", "F3"), "G02": ("strict", "F3"), "G03": ("R allowed", "F3"),
                         "G04": ("strict", "F2")}.items():
        s = J(RES, g, "summary.json")
        if not s and g == "G02" and os.path.exists(os.path.join(RES, "G02", "records.jsonl")):
            e = led(556); c = e["config"]; rc = J(RES, "G02", "rc", "census.json")
            lc = [json.loads(l) for l in open(os.path.join(RES, "G02", "lc", "lift_classify.jsonl"))]
            rs = sorted(tuple(int(x) for x in k.split("/")) for k in rc["by_rank_support"])
            rows.append(f"| G02 | {tr} | {fld} | {c['starts']} | {c['cap']} / {c['cap_plus']} | {c['tmin']} to {c['tmax']} | {c['pplus']} | "
                        f"{c['seed']} | not recorded | not recorded (at most {e['budget']['wall_s'] * 0.5 / 3600:.1f}) | not recorded | "
                        f"not recorded | {min(x[1] for x in rs)} | {min(x[0] for x in rs)} | {n(rc['records'])} | end-of-run checks did not "
                        f"run; {sum(1 for x in lc if (x.get('verify') or {}).get('identities'))} records lifted and verified offline |")
            continue
        g3d = os.path.join(RES, "G03", "G03")
        if not s and g == "G03" and os.path.isdir(g3d):
            ss = [json.load(open(os.path.join(g3d, u, "summary.json"))) for u in sorted(os.listdir(g3d))
                  if os.path.exists(os.path.join(g3d, u, "summary.json"))]
            okall = all(x["verify"]["current_valid"] == x["verify"]["sample"] and x["verify"]["best_valid"] == x["verify"]["best_written"]
                        and x["verify"]["records_valid"] == x["verify"]["records"] for x in ss)
            ct = {k: sum(x["counters"][k] for x in ss) for k in ("accepted", "no_partner", "flip_try")}
            a0 = ss[0]["args"]; mr_ = min((x["min_recorded_rank"] for x in ss if x["min_recorded_rank"] is not None), default=None)
            rows.append(f"| G03 | {tr} | {fld} | {a0['starts']} | three caps, table of Section 2.2 | {a0['tmin']} to {a0['tmax']} | three values, "
                        f"table of Section 2.2 | {min(x['args']['seed'] for x in ss)} to {max(x['args']['seed'] for x in ss)} | "
                        f"{sci(sum(x['walk_steps'] for x in ss))} ({len(ss)} restarts) | {sum(x['busy_s'] for x in ss) / 3600:.1f} | "
                        f"{shares(ct)} | {pct(sum(x['rank_hist'].get('24', 0) for x in ss) / sum(x['nwalk'] for x in ss))} | "
                        f"{min(x['min_best_support'] for x in ss)} | {mr_ if mr_ is not None else 'none recorded'} | "
                        f"{n(sum(x['records_distinct'] for x in ss))} | {'all passed' if okall else 'FAILED'} |")
            continue
        if not s:
            rows.append(f"| {g} | {tr} | {fld} | not run yet |" + " |" * 12); continue
        v = s["verify"]; a = s["args"]
        ok = (v["current_valid"] == v["sample"] and v["best_valid"] == v["best_written"] and v["records_valid"] == v["records"])
        mr_ = s.get("min_recorded_rank")
        rows.append(f"| {g} | {tr} | {fld} | {a['starts']} | {a['cap']} / {a['cap_plus']} | {a['tmin']} to {a['tmax']} | {a['pplus']} | {a['seed']} | "
                    f"{sci(s['walk_steps'])} | {s['busy_s'] / 3600:.1f} | {shares(s['counters'])} | "
                    f"{pct(s['rank_hist'].get('24', 0) / s['nwalk'])} | {s['min_best_support']} | "
                    f"{mr_ if mr_ is not None else 'none recorded'} | {n(s['records_distinct'])} | {'all passed' if ok else 'FAILED'} |")
        done.append((g, s, J(RES, g, "census.json")))
    return "\n".join(rows), done


def categories():
    """First-best states by start category for the strict runs with a checkpoint census (G01, G02, G04)."""
    rows = ["| run | census | walks from the four 139 seeds / of them with best support 139 | walks from the other named starts / best at "
            "139 or below | walks from the collection / best at 139 or below | distinct collection starts reaching 139 |", "|---|---|---|---|---|---|"]
    for g, p, lab in (("G01", ("ck_fixed", "census.json"), "final checkpoint"), ("G02", ("ck", "census.json"), "checkpoint of 16:35Z, 9 minutes before the stop"),
                      ("G04", ("ck", "census.json"), "final checkpoint")):
        c = J(RES, g, *p)
        if not c or "best_by_category" not in c:
            continue
        b = c["best_by_category"]; le = lambda h: sum(v for k, v in h.items() if int(k) <= 139)
        rows.append(f"| {g} | {lab} | {n(b['seed139']['walks'])} / {n(b['seed139']['hist'].get('139', 0))} | {n(b['named']['walks'])} / "
                    f"{n(le(b['named']['hist']))} | {n(b['hks']['walks'])} / {n(le(b['hks']['hist']))} | {n(b['hks']['distinct_starts_reaching_139'])} |")
    return "\n".join(rows) if len(rows) > 2 else None


def shared_gpus():
    """Phrase on the shared GPUs of rung 2, from the config of ledger entry 564."""
    m = re.match(r"([\d, ]+) \(shared with other users' jobs at (\d+) to (\d+) percent utilization\)", led(564)["config"]["gpus"])
    assert m, led(564)["config"]["gpus"]
    u = {}
    for rg in ("rung1", "rung2"):
        u[rg] = [int(x) for x in re.findall(r"gpu \d+: (\d+) %", open(os.path.join(RES, "B2", rg, "B2_units.log")).read())]
    assert min(u["rung2"]) == int(m.group(2)) and max(u["rung2"]) == int(m.group(3)) and len(u["rung2"]) == 6 and len(u["rung1"]) == 9
    return (f"showed {m.group(2)} to {m.group(3)} percent utilisation by other users' jobs when its units started (GPUs "
            f"{m.group(1).strip()} of the node; ledger 564 and results/B2/rung2/B2_units.log, one reading per unit; "
            f"{min(u['rung1'])}{'' if min(u['rung1']) == max(u['rung1']) else ' to ' + str(max(u['rung1']))} percent at every start of rung 1)")


def rng(v, d=2):
    a, b = pct(min(v), d), pct(max(v), d)
    return a if a == b else f"{a} to {b}"


def block2():
    """Block 2 ladder (and long run when present) from results/B2: definitions, unit table, decisions, disclosures."""
    B = os.path.join(RES, "B2")
    if not os.path.isdir(B):
        return None
    out = []
    rows = ["| unit | plus probability | cap | seed | busy minutes | accepted / no-partner share of tries (percent) | D139 | D139 per busy "
            "hour | N140 | N141 | mobile non-seed walks at rank 23 at the end (percent) | plus moves | ranked |", "|" + "---|" * 13]
    nun = 0; U = []
    for rung in ("rung1", "rung2"):
        for sp in sorted(glob.glob(os.path.join(B, rung, "B2", "r*_u*", "stat.json"))):
            st = json.load(open(sp)); s = json.load(open(os.path.join(os.path.dirname(sp), "summary.json"))); L = st["levels"]; nun += 1
            a = s["args"]; U.append((rung, st, s))
            rows.append(f"| {os.path.basename(os.path.dirname(sp))} | {a['pplus']} | {a['cap']}/{a['cap_plus']} | {a['seed']} | "
                        f"{s['busy_s'] / 60:.1f} | {shares(s['counters'])} | {n(L['D139'])} | {L['D139'] / (s['busy_s'] / 3600):.0f} | {L['N140']} | "
                        f"{st['descriptive']['N141']} | {pct(st['descriptive']['final_rank23_fraction_mobile'], 2)} | "
                        f"{n(s['counters']['plus'])} | {'yes' if st['ranked'] else 'no'} |")
    d1 = J(B, "rung1", "decision_rung1.json"); d2 = J(B, "rung2", "decision_rung2.json"); fl = J(B, "futility_ladder.json")
    out.append("Definitions (PREREG_phase12.md, 'Block 2 decision rules'). A unit is one run of 262,144 walks for exactly 30,000,000 "
               "steps per walk from the strict starts (second version), over F3, at T 0.3 to 2.0. Configurations are compared on the "
               "first-best states of mobile walks that did not start from a 139 seed, at five levels in this order: (1) candidates "
               "or verified results; (2) N138, walks at support 138 or below; (3) N139, distinct canonical support patterns off the "
               "known ones at support 139 or below; (4) D139, distinct non-seed starts whose walks reach support 139 or below; (5) "
               "N140, distinct canonical patterns off the known ones at support 140 or below. A raw pattern is the set of nonzero "
               "positions of a state, the canonical pattern its representative under the symmetries used by the census, and the "
               "known patterns are that of R at 138 and the one shared by the four 139 classes. One configuration ranks above "
               "another at a level when its lowest seed exceeds the other's highest seed there, and the first level that separates "
               "two configurations decides. A unit is ranked when it completed its 30,000,000 steps, its exact checks hold and its "
               "census shows no support mismatch; all 15 ladder units are ranked.\n")
    out.append(f"The ladder ran {nun} units. In every unit the levels above D139 were zero: no candidate, no walk at support 138 or "
               f"below, no state of rank below 23, and no canonical pattern off the known ones at support 139 or below among "
               f"first-best states. Table 5 gives the levels that varied; the other columns are descriptive.\n")
    out.append("\n".join(rows) + "\n")
    out.append(f"Rung 2 ran on GPUs that {shared_gpus()}, which lengthens its busy time, so busy minutes and D139 per busy hour "
               f"cannot be compared between the rungs.\n")
    r1 = [(st, s) for rung, st, s in U if rung == "rung1"]
    if r1:
        pm = [s["counters"]["plus"] for st, s in r1]; fr = [st["descriptive"]["final_rank23_fraction_mobile"] for st, s in r1]
        lb = {}
        for st, s in r1:
            lb.setdefault(s["args"]["pplus"], []).append(s["counters"]["plus"] / s["args"]["pplus"] / s["walk_steps"])
        r24 = [s["rank_hist"].get("24", 0) / s["nwalk"] for rung, st, s in U]
        lbs = [(p, pct(sum(v) / len(v), 2)) for p, v in sorted(lb.items(), reverse=True)]
        s0, q0, c23lo, e23lo = [], [], [], []; plo = min(lb)
        for rung, st, s in U:
            pr = [json.loads(l) for l in open(os.path.join(B, rung, s["args"]["out"].replace("/", os.sep), "progress.jsonl")) if l.strip()]
            s0.append(pr[0]["steps_per_walk"]); q0.append(pr[0]["counters"]["plus"] / s["counters"]["plus"])
            if rung == "rung1" and s["args"]["pplus"] == plo:
                c23lo.append(pr[0]["rank_hist"].get("23", 0) / s["nwalk"]); e23lo.append(s["rank_hist"].get("23", 0) / s["nwalk"])
        lb_txt = (f"{lbs[0][1]} percent of their steps at rank 23 at p = {lbs[0][0]}, "
                  + ", ".join(f"{x} percent at p = {p}" for p, x in lbs[1:-1]) + f" and {lbs[-1][1]} percent at p = {lbs[-1][0]}")
        out.append(f"Plus moves. A plus transition is tried with the plus probability p at each step at which a walk is at rank 23, "
                   f"so the steps spent at rank 23 are, in expectation, at least the number of accepted plus moves divided by p. Across the nine rung-1 "
                   f"units p varies twentyfold, yet the number of accepted plus moves per unit varies only from {n(min(pm))} to "
                   f"{n(max(pm))}. By the bound the walks spent at least "
                   + lb_txt + f" (means over three seeds). The bound grows as p falls, which is consistent with a "
                   f"lower plus probability buying more steps at rank 23 for about the same number of excursions to rank 24; the "
                   f"bound alone does not prove it, because no counter of the time at each rank was recorded. The share of walks "
                   f"at rank 23 at the end of a unit is a snapshot and not a time share. At the lowest p it is below the bound also "
                   f"over all walks ({rng(e23lo)} percent against {lbs[-1][1]}), because the walks are not in a steady state: by the "
                   f"first checkpoint of a unit, at {min(s0) / 1e6:.1f} to {max(s0) / 1e6:.1f} million of the 30 million steps per walk, "
                   f"{rng(q0, 0)} percent of the unit's plus moves have been made (progress.jsonl of the {len(q0)} ladder units), and "
                   f"the share of walks at rank 23 falls from then on (at the lowest p from {rng(c23lo)} percent at the first "
                   f"checkpoint to {rng(e23lo)} at the end). Most later steps of a unit are spent at rank 24 with few returns to "
                   f"rank 23; at the end of every ladder unit at least {pct(min(r24), 1)} percent of all walks were at rank 24. Each "
                   f"unit restarts its walks, so a block of units repeats this early phase once per unit.\n")
    def pairs(d):
        seen = set(); txt = []
        for p in d["pairs"]:
            k = tuple(sorted((p["a"], p["b"])))
            if k in seen:
                continue
            seen.add(k)
            txt.append(f"{cfg(p['a'], d)} against {cfg(p['b'], d)}: " + (f"{cfg(p['winner'], d)} ranks above at {p['level']}" if p["winner"] else "no separation at any level"))
        return "; ".join(txt)
    def cfg(name, d=None):
        """'0.0001/155' -> plus probability and cap pair; inside a rung only the factor that the rung varies is named."""
        pp, cap = str(name).split("/")
        if d is d1:
            return f"{pp}"
        if d is d2:
            return f"cap {cap}/{int(cap) + 5}"
        return f"plus probability {pp} at cap {cap}/{int(cap) + 5}"
    def d139(rung, pp, cap):
        return sorted(st["levels"]["D139"] for r, st, s in U if r == rung and s["args"]["pplus"] == pp and s["args"]["cap"] == cap)
    if d1:
        ref = d139("rung1", 0.002, 155); a5 = d139("rung1", 0.0005, 155); a1 = d139("rung1", 0.0001, 155)
        out.append(f"Rung 1 (plus probability at cap 155/160). Pairwise outcomes of the plus probabilities under the registered rule: {pairs(d1)}. The rule's "
                   f"outcome: {cfg(d1['choice'])} ({d1['reason']}). The margins are small: the lowest seed at 0.0005 exceeds the highest "
                   f"seed of the reference by {a5[0] - ref[-1]} starts ({n(a5[0])} against {n(ref[-1])}), and the lowest seed at 0.0001 "
                   f"by {a1[0] - ref[-1]}. Disclosure: both lower plus probabilities ranked above the reference 0.002 at D139 and did "
                   f"not separate from each other, so the registered default, not the evidence, selected the reference; the default "
                   f"was written for the case where nothing separates and did not foresee a reference ranked below both others. "
                   f"The choice was kept, because changing it after the data were read would be a rule written afterwards. With "
                   f"three seeds each the one-sided rule has a chance rate of 1/20 per comparison at one level and in one direction; "
                   f"the registration puts it at about 0.2 over the ladder. D139 is a breadth measure (distinct starts whose walks "
                   f"reach 139); it partly reflects how long walks stay at rank 23, and it has no measured relation to reaching "
                   f"support 138.\n")
    if d2:
        f23 = {}
        for r, st, s in U:
            if s["args"]["pplus"] == 0.002:
                f23.setdefault(s["args"]["cap"], []).append(st["descriptive"]["final_rank23_fraction_mobile"])
        c165 = d139("rung2", 0.002, 165); ref = d139("rung1", 0.002, 155)
        out.append(f"Rung 2 (cap at plus probability 0.002). Pairwise outcomes: {pairs(d2)}. The rule's outcome: {cfg(d2['choice'])} "
                   f"({d2['reason']}); the lowest seed at cap 165/170 exceeds the highest seed at cap 155/160 by {c165[0] - ref[-1]} "
                   f"starts. The chosen cap has the highest D139 and the lowest share of walks at rank 23 at the end of a unit ("
                   + "; ".join(f"cap {cap}: {rng(v)} percent" for cap, v in sorted(f23.items()))
                   + "), so the deciding level and this descriptive share order the caps in opposite ways. The choice rests on D139 because the "
                   "registered levels above it were zero everywhere.\n")
    if fl:
        f = fl["futility"]
        out.append(f"Futility test. Over the {f['units']} ladder units: walks at 138 or below {f['walks_le138_total']}, states of rank "
                   f"below 23 {f['low_rank_total']}, off-known patterns at 139 or below {f['N139_all_total']}. The registered rule "
                   f"stops Block 2 if no strict unit reached support 138, no candidate appeared on any track, and no off-known "
                   f"pattern at 139 or below appeared among first-best states. The rule did not say whether events of Block 1 count. "
                   f"The reading was first written down on 16 November 2026, after rung 1 and before rung 2 ran, "
                   f"and was registered on 17 November, after the ladder and before any long-run unit "
                   f"(PREREG_phase12.md, 'Futility reading and long run'): the first and third clauses refer to the "
                   f"strict units of Block 2, and the second, 'on any track', includes G02's states at support 138, which the "
                   f"registration defines as candidates. On this reading the rule is not met, and it could not have been met once "
                   f"G02 had produced its 138, whatever the ladder showed. The registration also admits a second reading: its "
                   f"sentence of 16 November, 'G02's strict 138 counts as an event of Block 1, not of the ladder', can be read as excluding G02, "
                   f"and under that reading Block 2 would have stopped here. The reading registered on 17 November is the one "
                   f"applied above.\n")
    lst, lg, JL, dec = long_state()
    e6 = led(556)["config"]; bm = [s["busy_s"] / 60 for rung, st, s in U if rung == "rung1"]
    b165 = [s["busy_s"] / 60 for rung, st, s in U if rung == "rung2" and s["args"]["cap"] == 165]
    pin = [x for x in (_LED or []) if str(x.get("method_id", "")).startswith("PREREG12.pin_B2_long")]
    st0 = min((j["run_id"][-14:-1] for j in JL if j.get("event") == "submitted" and j.get("run_id")), default=None)
    thits = sorted({k for j in JL if j.get("event") == "ended" for k in j.get("hit_units", [])})
    lsx = {"complete": "run, see below",
           "in progress": f"started on {int(st0[6:8])} {MONTHS[int(st0[4:6]) - 1]} {st0[:4]} at {st0[9:11]}:{st0[11:13]} UTC; {len(lg)} of 36 units copied back "
                          f"when this report was generated" if st0 else f"in progress; {len(lg)} of 36 units copied back",
           "not run": "not run when this report was generated"}[lst]
    out.append(f"Long run (registered; {lsx}). One block of 36 "
               f"units at plus probability 0.002 and cap 165/170 (T 0.3 to 2.0, the second start file, seeds 5300 to 5335)"
               + ((f"; ledger entry {pin[0]['entry']} pins the registration" if len(pin) == 1 else
                  f"; ledger entries {', '.join(str(p['entry']) for p in pin[:-1])} and {pin[-1]['entry']} pin the registration and "
                  f"the job scripts as run")
                 if pin else "") + f". This is about "
               f"{sci(36 * 262144 * 30000000)} walk steps, and about {36 * sum(bm) / len(bm) / 60:.0f} busy GPU hours at the rung-1 "
               f"rate on an unshared GPU ({sum(bm) / len(bm):.0f} busy minutes per unit) or {36 * min(b165) / 60:.0f} to "
               f"{36 * max(b165) / 60:.0f} at the rate of the cap-165/170 units of rung 2, which ran on shared GPUs. "
               + ("It had not started when this report was generated. " if lst == "not run" else "")
               + f"A block without an event would bound the rate of events at this configuration only. It does not test the "
               f"configuration of G02 (T {e6['tmin']} to {e6['tmax']}, cap {e6['cap']}/{e6['cap_plus']}, plus probability "
               f"{e6['pplus']}, the first start file), which produced the first strict 138 and differs from the long-run "
               f"configuration in plus probability, T range, start weights and the length of its walks (one run of "
               f"{led(556)['budget']['wall_s'] / 3600:.1f} wall hours against units of 30,000,000 steps). The registration does not rerun G02's "
               f"configuration, and the ladder did not test it.\n")
    if lg:
        sts = [json.load(open(x)) for x in lg]; sm = [json.load(open(os.path.join(os.path.dirname(x), "summary.json"))) for x in lg
                                                      if os.path.exists(os.path.join(os.path.dirname(x), "summary.json"))]
        out.append(f"Long-run result{' so far' if lst != 'complete' else ''}. {len(sts)} of 36 units "
                   f"({sum(bool(x['ranked']) for x in sts)} ranked): {sci(sum(x['walk_steps'] for x in sm))} walk steps in "
                   f"{sum(x['busy_s'] for x in sm) / 3600:.1f} busy GPU hours"
                   + (f" (over the {len(sm)} units with a summary)" if len(sm) != len(sts) else "") + "; walks at 138 or below "
                   f"{sum(x['events']['walks_le138'] for x in sts)}, states of rank below 23 "
                   f"{sum(x['events']['low_rank'] for x in sts)}, off-known patterns at 139 or below "
                   f"{sum(x['events']['N139_all'] for x in sts)}; D139 from {min(x['levels']['D139'] for x in sts)} to "
                   f"{max(x['levels']['D139'] for x in sts)} per unit.\n")
        if dec:
            fu = dec["futility"]
            nost = sorted(set(range(36)) - {int(os.path.basename(os.path.dirname(x))[4:]) for x in lg})
            par = ([f"unit{'s' if len(nost) > 1 else ''} {', '.join(map(str, nost))} of the 36 {'have' if len(nost) > 1 else 'has'} "
                    f"none and count{'' if len(nost) > 1 else 's'} as {'units' if len(nost) > 1 else 'a unit'} of the block, for the "
                    f"reason given in the harvest.json of each job"] if nost else []) + \
                  ["the scope text the tool prints was written for the ladder; the registered scope here is the long-run units"]
            out.append(f"Interim check. The futility block of analysis/b2_decide.py over the {fu['units']} long-run units with a "
                       f"statistic ({'; '.join(par)}) "
                       + (("finds no walk at 138 or below, no state of rank below 23 and no off-known canonical pattern at "
                           "139 or below, so the long run stops with this negative result." if not thits else
                           f"finds no event in the statistic files, but unit{'s' if len(thits) > 1 else ''} "
                           f"{', '.join(map(str, thits))} reported a hit (B2_units.log; jobs.jsonl) that the statistic files do "
                           f"not hold; their states go to W2 (registration), and the result is not a negative.") if fu["futile"] else
                          f"finds {fu['walks_le138_total']} walk(s) at 138 or below, {fu['low_rank_total']} state(s) of rank below "
                          f"23 and {fu['N139_all_total']} off-known pattern(s) at 139 or below. Walks at 138 or below and states "
                          f"of rank below 23 go to W2 (candidates only); a further block runs only if the block produced a "
                          f"candidate other than a known support-138 scheme, or an off-known pattern at 139 or below, and only "
                          f"after a further review of the plan (registration)."
                          + (f" The {'walk' if len(LL) == 1 else f'{len(LL)} walks'} at 138 or below (unit"
                             f"{'s' if len({u for u, _ in LL}) > 1 else ''} {', '.join(map(str, sorted({u for u, _ in LL})))}, from "
                             f"{', '.join(sorted({str(r['start']) for _, r in LL}))}) {'was' if len(LL) == 1 else 'were'} lifted "
                             f"by W2 to {'an exact scheme of a known support-138 class' if len(LL) == 1 else 'exact schemes of known support-138 classes'} "
                             f"({', '.join(sorted({c for _, r in LL for c in r['known_class']}))}) "
                             f"and no other event was recorded, so the long run produced no candidate; no further block is run, "
                             f"and the long run ended with its 36 units (ledger {le['entry']}; counting unit 10 to its last "
                             f"checkpoint, {sci(le['budget']['walk_steps'])} walk steps in {le['budget']['gpu_busy_s'] / 3600:.1f} "
                             f"busy GPU hours)." if (le := long_ended(dec)) and (LL := long_lifts())
                             else "")) + "\n")
    return "\n".join(out)


def limits():
    """Section 5: limits and deviations of Phase 12 in one place, from the registration, the ledger and the result files."""
    P = []
    e6 = led(556); e8 = led(558); e4 = led(564); g4 = J(RES, "G04", "summary.json"); g1 = J(RES, "G01", "summary.json")
    ES = J(HERE, "ENGINE_SHA256.json"); k2 = [k for k in ES if k.startswith("G03_G04")][0]
    P.append("1. Duty and choice of GPU (operational amendment of 15 November, PREREG_phase12.md). After the watchdog stopped G02, "
             "the jobs took a GPU with at least 16 GB of memory free (G03 the freest; from G04 on GPU 1 when it qualifies, otherwise "
             "the freest) and ran at duty 0.9 instead of the registered 0.5, with the user's approval, which was given for the "
             f"case that this finishes the work sooner. G04 kept its registered depth and ran {g4['args']['minutes']:.0f} instead of "
             "330 wall minutes. In G03 the higher duty was spent as depth at unchanged wall time (about 18 instead of about 10 busy "
             "minutes per restart), which lies outside the condition of the approval; the user was informed.")
    P.append(f"2. G02 has no summary. The watchdog stopped it after {e6['budget']['wall_s'] / 3600:.1f} of {e6['config']['minutes'] / 60:.1f} "
             "wall hours. Its end-of-run checks did not run, and its steps, counters and busy time are not recorded (Section 2.1).")
    P.append("3. Start files. G01 and G02 ran from the first strict start file, in which three starts lie above every cap; G04 and Block 2 "
             "ran from the second (Section 1). G01 and G02 are therefore not comparable with the later strict runs walk for walk.")
    P.append(f"4. Driver. The driver flipgpu.py changed between G02 and G03 (SHA-256 {ES['flipgpu.py'][:12]} to "
             f"{ES[k2]['flipgpu.py'][:12]}; ENGINE_SHA256.json); the kernel flipgpu_kernel.cu is the same file in every run "
             f"({ES['flipgpu_kernel.cu'][:12]}).")
    P.append(f"5. Shared GPUs. Rung 2 ran on GPUs that {shared_gpus()}, which lengthens its busy time (Section 3).")
    P.append("6. Rung 1. The registered default selected the reference configuration although both alternatives ranked above it "
             "(Section 3).")
    P.append("7. Futility rule. The rule was ambiguous about events of Block 1. Its reading was written down after rung 1 and "
             "registered after the ladder, in both cases with G02's 138 known, and the registration also admits the reading under which Block 2 would have stopped "
             "(Section 3).")
    P.append("8. Censuses. A census reads the first-best and the final state of each walk at the last checkpoint, and the recorded "
             "states in the three sampled G03 restarts; other states that a walk visited are not seen. Coefficients are written "
             "only at support 139 or below, with at most 5,000 rows at 139 per census. The census of G02 is that of its 16:35Z "
             "checkpoint.")
    P.append("9. Registered reporting items. The split of strict-track statistics by start category is given for the first-best "
             "states of G01, G02 and G04 (Section 2). The Block 2 levels are computed on mobile non-seed walks only, and their "
             "units are not split further.")
    P.append("10. Six-product sweep. No solver-run positive control passed, the UNSAT answers carry no certificate, 5 instances are "
             "undecided, and strata 0 and 1 were not run (Section 2.3). The local driver of the sweep crashed once; two answers "
             "that had exceeded 1,800 s were recovered afterwards and count as TIMEOUT (PREREG_phase12.md).")
    P.append(f"11. Engine defects and harvests. The eight issues found when the engine code was checked were fixed before the controls; "
             f"before the fix of the first of them, 66 percent of the strict control walks made an accepted move at rank 23, and "
             f"95.7 percent after it (PREREG_phase12.md). The outputs of G01 were not copied back by its own job, because a sign-in had expired, and "
             f"were copied back inside the G02 job (ledger 554).")
    P.append("12. No result of Phase 12 is re-verified in Lean. The lifted schemes were checked by verify.py over the rationals, "
             "and walk states by audit/verify_modp.py modulo p.")
    busy = {}
    busy["G00"] = sum((J(RES, "G00", f"summary_{k}.json") or {}).get("busy_s", 0) for k in ("school3", "R3", "school2", "strict3"))
    busy["G01"] = g1["busy_s"]; busy["G03"] = e8["budget"]["gpu_busy_s"]; busy["G04"] = g4["busy_s"]
    busy["the ladder"] = sum(json.load(open(x))["busy_s"] for x in glob.glob(os.path.join(RES, "B2", "rung*", "B2", "r*_u*", "summary.json")))
    lg = glob.glob(os.path.join(RES, "B2", "long", "*", "B2", "r3_u*", "summary.json"))
    if lg:
        busy["the long run"] = sum(json.load(open(x))["busy_s"] for x in lg)
    ctl = glob.glob(os.path.join(RES, "**", "ctl*", "summary.json"), recursive=True)
    busy["the controls run inside the later jobs"] = sum(json.load(open(x))["busy_s"] for x in ctl)
    tot = sum(busy.values()) / 3600; g2 = e6["budget"]["wall_s"] * 0.5 / 3600
    P.append(f"13. GPU time. The runs with a recorded busy time used {tot:.1f} busy GPU hours ("
             + ", ".join(f"{k} {v / 3600:.2f}" for k, v in busy.items()) + f"; {len(ctl)} control summaries are on file, and a control without one is not counted). G02 adds at "
             f"most {g2:.1f} (its wall time at duty 0.5), so the registered runs and their controls used at most {tot + g2:.1f} of "
             f"the 200 busy GPU hours registered for Phase 12. Development runs before the controls of G00 are not counted.")
    lst, lgs, _, _ = long_state()
    if lst != "complete":
        P.append(f"14. The long strict run registered for Block 2 had not been {'run' if lst == 'not run' else 'completed'} when "
                 f"this report was generated" + (f" ({len(lgs)} of 36 units copied back; Section 3)." if lst == "in progress"
                                                  else " (Section 3)."))
    return "\n\n".join(re.sub(r"^\d+\. ", "", p) for p in P) + "\n"   # paragraphs, not a list (house style of the paper)


def changes():
    """Section 6: what Phase 12 changes in the statements of the earlier phases; numbers are read from the result files."""
    P = []
    lcp = os.path.join(RES, "G02", "lc", "lift_classify.jsonl")
    if os.path.exists(lcp):
        lc = [json.loads(l) for l in open(lcp)]
        st = sorted(set(str(x.get("start")) for x in lc))
        P.append(f"A flip-graph walk without a planted core has reached support 138 from an allowed start. Before Phase 12, in "
                 f"the records of this campaign and of the lanes it inherited, the 138 had been reached only from R or schemes in "
                 f"its flip component, and by the walks with Smirnov's core planted (the inherited walkers, rerun as gates in "
                 f"Phase 1; paper Sections 3.3.6 and 5.1.1); in the scored "
                 f"sweeps of Phases 5 and 11 no method from a start allowed by the independence rule (paper Section 9.3) reached "
                 f"it. One walk of "
                 f"G02, from the collection scheme {', '.join(st)} (support 142 after a change of basis), reached the scheme of R "
                 f"modulo 3 (tested directly, Section 2.1), and its "
                 f"{n(len(lc))} recorded states lift to exact schemes in the classes of R and A. Earlier statements that "
                 f"independent starts reach 139 at best hold for Phases 1 to 11. "
                 + (f"It happened in one walk of G02, whose end-of-run checks did not run (Section 2.1), and in "
                    f"{'one walk' if len(LL6) == 1 else f'{len(LL6)} walks'} of the long run (unit"
                    f"{'s' if len({u for u, _ in LL6}) > 1 else ''} {', '.join(map(str, sorted({u for u, _ in LL6})))}, from "
                    f"{', '.join(sorted({str(r['start']) for _, r in LL6}))}; Section 3); all the lifted schemes are in known classes."
                    if long_ended(long_state()[3]) and (LL6 := long_lifts()) else
                    (f"It happened in one walk of G02, whose end-of-run checks did not run (Section 2.1), and in the long run "
                     f"(Section 3)." if long_lifts() else
                     f"It happened in one walk of one run, the schemes are known, and the end-of-run checks of that run did not run "
                     f"(Section 2.1).")))
        P.append("The earlier censuses and certificates are statements about their own move sets and neighbourhoods. The start of "
                 "the G02 walk is one of the 318 starts of the Phase 6 basin census and one of the two collection schemes of support "
                 "142 that are four-product rigid at budget 141; that walk reached the 138 from it with plus transitions at a "
                 "higher cap. Those results are not contradicted: the census does not bound walks with plus transitions at higher "
                 "caps, and the certificate concerns only schemes within four products of the start.")
    b = os.path.join(RES, "W3_bfs", "smir145.log")
    if os.path.exists(b):
        m = re.search(r"DEN (\d+) cap (\d+): component CLOSED size (\d+) edges (\d+).*?min support (\d+)", open(b).read())
        if m:
            P.append(f"Smirnov's flip component over Z[1/2] is closed at support cap 145, on the grid of denominator {m.group(1)} "
                     f"with numerators at most 64. Phase 6 had closed it at cap 144 and had only a truncated sample at cap 145. "
                     f"The closed component has {n(int(m.group(3)))} states, and its lowest support other than the seed is "
                     f"{m.group(5)}; it contains no state of support 138 or below and no rank drop. The negative answer of cap "
                     f"144 therefore extends to cap 145 on the same grid; caps of 146 and above are open.")
    m6f = os.path.join(RES, "m6", "results_stratum2_k999_final.jsonl")
    if os.path.exists(m6f):
        cK = Counter(json.loads(l)["status"] for l in open(m6f))
        P.append(f"Every instance of stratum 2 of the six-product rebuilds of R at budget 137 modulo 3 was run: "
                 f"{n(cK.get('UNSAT', 0))} of {n(sum(cK.values()))} are UNSAT without certificate, {n(cK.get('TIMEOUT', 0))} are "
                 f"undecided and {n(cK.get('SAT', 0))} are SAT. Strata 0 and 1 were not run and no solver-run positive control passed, so "
                 f"this is a search result for one stratum with {n(cK.get('TIMEOUT', 0))} instances open, and not a proof about "
                 f"six-product neighbourhoods.")
    LL8 = long_lifts() if long_ended(long_state()[3]) else []
    P.append("Among the first-best and final states censused on the strict and F2 tracks, no canonical support pattern off the "
             "known ones appears at support 139 or below: "
             + ("the states at 138 (G02 and long-run unit" + ("s " if len({u for u, _ in LL8}) > 1 else " ")
                + ", ".join(map(str, sorted({u for u, _ in LL8}))) + ") lie on the pattern of R"
                if LL8 and all(r.get("on_R_pattern") for _, r in LL8) else "the state at 138 of G02 lies on the pattern of R")
             + ", and the best states at 139 "
             "lie on the pattern shared by the four known 139 classes. The one pattern off the known ones that the R track met "
             "at 139 gave, in both raw patterns solved, exact schemes of support 139 with the trace fingerprint of class A; this "
             "is consistent with class A in a less sparse form, and equivalence was not tested.")
    lst, _, JLc, decc = long_state()
    evt = bool(decc and not decc["futility"]["futile"]) or any(j.get("hit_units") for j in JLc if j.get("event") == "ended")
    if long_ended(decc):
        evt = False   # the events were known support-138 classes and the long run ended (Section 3)
    tail = (" The long strict run of 36 units registered in PREREG_phase12.md had not been "
            + ("run" if lst == "not run" else "completed") + " when this report was generated, so Phase 12 is not complete."
            if lst != "complete" else
            " The long strict run produced events (Section 3), so Phase 12 is not complete." if evt else "")
    P.append("The main question is unchanged. Phase 12 recorded no scheme of support at most 137 and no scheme of rank 22 or "
             "less, modulo 3 or modulo 2. The walks are samples of the flip graph and decide nothing about states that they did "
             "not visit." + tail)
    return "\n\n".join(P) + "\n"


def main():
    ne, head = ledger_head()
    T = []
    T.append("# Phase 12: GPU flip-graph walks, lifting, and the CPU work beside them\n")
    T.append(f"This report is generated by make_report12.py from the result files under campaign/phase12_gpu and from ledger "
             f"entries 546 to {ne} (campaign/phase11_methods/ledger.jsonl, head {head}), which are dated "
             f"{day_range(led(546)['added'], led(ne)['added'])}. Paths are relative to campaign/phase12_gpu. 'Section' refers to "
             f"this report and 'paper Section' to the paper.\n")
    T.append("## 1 Engine, hardware, starts and controls\n")
    T.append("Engine. The engine (flipgpu_kernel.cu, flipgpu.py) runs one random walk per CUDA thread on rank-23 and rank-24 "
             "schemes over F3 or F2. A walk moves by flips, by reductions (a vanishing product or a merge of two products lowers "
             "the rank) and by plus transitions, which raise the rank by one (Arai, Ichikawa and Hukushima 2024). A plus "
             "transition is tried with the plus probability at each step at which the rank is below the rank cap of 24. A cap is "
             "written as a pair such as 155/160: the support cap of the walk and the higher cap for the result of a plus "
             "transition. Supports of walk states are supports modulo p. At the end of each completed run the driver checks "
             "exactly a random sample of 4,096 current walk states, the lowest best states up to its nbest limit (200 in G00 to "
             "G02, 2,000 from G03 on; PREREG_phase12.md) and every recorded state. G02 ended before these checks, and its records "
             "were checked offline (Section 2.1). The engine code was checked before the controls; "
             "the eight issues found were fixed.\n")
    T.append("Hardware. The walks ran on one GPU at a time of a shared node with eight NVIDIA H100 GPUs (GPU 1 for G00 to G02; from "
             "G03 on a GPU chosen by free memory, Section 5), one job at a time, under a wrapper of the node whose watchdog stops a job when its GPU has less than 6 GB of memory free. Busy time is the time the GPU "
             "kernel runs; the driver sleeps between launches so that busy time is a fixed share of wall time, the duty (0.5 for "
             "G00 to G02, 0.9 from G03 on; Section 5). The exact computations beside the walks used up to 16 CPU cores of the same "
             "node, and part of the six-product sweep ran on the local desktop.\n")
    w1 = start_weights("starts_strict.npz"); w2 = start_weights("starts_strict_v2.npz")
    if w1 and w2:
        imm = sorted(k for k, v in w2["named"].items() if v == 0.0)
        T.append(f"Starts. The strict start file (starts/starts_strict.npz) holds {n(w1['n'])} rank-23 schemes: the {n(w1['hks_n'])} "
                 f"schemes of the collection of Heule, Kauers and Seidl, which share {pct(w1['hks_share'], 0)} percent of the walks, and "
                 f"{len(w1['named'])} named schemes with {pct(min(w1['named'].values()), 2)} percent of the walks each: the four "
                 f"support-139 schemes (Smirnov's, Lane A, c235e and class D), two collection schemes in the bases in which their support is 142 "
                 f"(hks142_C01 and hks142_nonperfect; paper Section 5.6.2), Laderman's scheme and six cyclic schemes (bilr). None derives from R; all are starts "
                 f"allowed by the independence rule of paper Section 9.3. Among the named starts is Smirnov's 139, whose planted "
                 f"core gave the 138 in the inherited work (paper Section 3.3.6); the start of the G02 walk that reached 138 "
                 f"lies outside Smirnov's core class (Section 2.1). Most walks from a 139 seed have best support 139, so "
                 f"counts at 139 are split by start category in Section 2. Three of the cyclic schemes ({', '.join(imm)}; "
                 f"supports 186, 186 and 201, PREREG_phase12.md) lie above every cap: their walks take only flips that do not "
                 f"raise the support, cannot take a plus transition and stay above the caps. They hold "
                 f"{pct(sum(w1['named'][k] for k in imm))} percent of the walks of G01 and G02. This was found "
                 f"after G01 had run. The second version of the file (starts_strict_v2.npz and its F2 copy), used by G04 and by every "
                 f"Block 2 unit, gives these three weight 0, the other ten named schemes {pct(max(w2['named'].values()), 2)} percent "
                 f"each and the collection {pct(w2['hks_share'], 1)} percent. The R track starts from 18 schemes of the family of R "
                 f"(starts/starts_R.npz).\n")
    r3 = J(RES, "G00", "summary_R3.json")
    T.append("Controls. Table 1 gives the controls of job 8fa52158 (PREREG_phase12.md); every exact check passed."
             + (f" In the R family control {n(r3['best_support_hist'].get('138', 0))} walks have best support 138; the last column "
                f"counts walks with at least one accepted move at rank 23, not walks that reached a given support." if r3 else "") + "\n")
    T.append(g00() + "\n")
    tab, done = block1()
    T.append("## 2 Block 1\n")
    T.append("Block 1 is four registered runs: two strict runs over F3 (G01, G02), restarts from the family of R (G03) and one "
             "strict pilot over F2 (G04). Table 2 gives each run's registered configuration, its depth and its outcome. The "
             "shares of accepted flips and of flip tries that found no partner are given with the walk steps, because most "
             "steps are tries that do not move the walk.\n")
    T.append(tab + "\n")
    g1 = J(RES, "G01", "summary.json")
    w1 = start_weights("starts_strict.npz")
    if g1 and w1:
        wi = sum(v for k, v in w1["named"].items() if k in ("bilr_addtlone", "bilr_addtltwo", "bilr_zfzt")); r24 = g1["rank_hist"].get("24", 0)
        T.append(f"The shares of tries and the rank-24 shares of Table 2 are taken over all walks. In G01 about "
                 f"{n(round(g1['nwalk'] * wi))} walks (by the start weights) belong to the three starts above the caps; they cannot "
                 f"take a plus transition and stay at rank 23. Among the other walks of G01 about "
                 f"{pct(r24 / (g1['nwalk'] * (1 - wi)))} percent were at rank 24 at the end, as in G04, whose start file leaves "
                 f"these starts out.\n")
    cat = categories()
    if cat:
        T.append("Table 3 splits the first-best states of the strict runs by start category (a walk's first-best state is the "
                 "first state at which it reached its lowest support at rank 23). Most best states at 139 belong to walks that "
                 "started at a 139 seed.\n")
        T.append(cat + "\n")
    lcp = os.path.join(RES, "G02", "lc", "lift_classify.jsonl")
    if os.path.exists(lcp):
        lc = [json.loads(l) for l in open(lcp)]
        cls = Counter(tuple(x.get("known_class") or ["new"])[0] for x in lc)
        st = Counter(x.get("start") for x in lc); wk = Counter(x.get("walk") for x in lc)
        T.append("### 2.1 Support 138 on the strict track (G02)\n")
        e = led(556); c = e["config"]; cs = e["notes"]["census_16_35Z"]; rc = J(RES, "G02", "rc", "census.json")
        nR = sum(1 for x in lc if (x.get("known_class") or [""])[0].startswith("R_")); nA = sum(1 for x in lc if (x.get("known_class") or [""])[0].startswith("A_"))
        assert nR + nA == len(lc), cls
        w1 = start_weights("starts_strict.npz"); w2 = start_weights("starts_strict_v2.npz")
        nun = len(glob.glob(os.path.join(RES, "B2", "rung*", "B2", "r*_u*", "stat.json")))
        vr = J(RES, "G02", "lc", "vs_R_mod3.json")
        assert vr and vr["records"] == len(lc) and vr["all_groups_are_images_of_R_mod3"] and not any(g["raw_pattern_equals_R"] for g in vr["groups"])
        gr = vr["groups"]; cA = lambda g: sum(v for k, v in g["lift_classes"].items() if k.startswith("A_")); cR = lambda g: sum(v for k, v in g["lift_classes"].items() if k.startswith("R_")); ga = lambda g: n(g["arrays"])
        T.append(f"One walk of the {n(c['nwalk'])} in G02 (walk {', '.join(str(w) for w in wk)}) reached rank 23 at support 138 modulo 3. "
                 f"Its start, by the start field of its records, is {', '.join(st)}: the collection scheme 12a3b2djm4n/i49w199c23ci-000 "
                 f"in the basis of paper Section 5.6.2, in which its support is 142. The run wrote {n(len(lc))} distinct coefficient "
                 f"arrays of this walk, all at rank 23 and support 138 and all on one raw support pattern, which is the pattern of R "
                 f"up to the slot and basis permutations of the census (results/G02/rc/census.json: {rc['distinct_raw_patterns']} raw "
                 f"pattern, {rc['canonical_off_R']} off R by canonical key). Each was re-checked modulo 3 without the engine "
                 f"(audit/verify_modp.py), Hensel-lifted to an exact scheme and checked with verify.py: "
                 f"{sum(1 for x in lc if x.get('lifted'))} lifted, "
                 f"{sum(1 for x in lc if (x.get('verify') or {}).get('identities') and (x.get('verify') or {}).get('products'))} "
                 f"verified. A direct test shows that the walk reached the scheme of R modulo 3 (audit/g02_vs_R.py, "
                 f"results/G02/lc/vs_R_mod3.json): up to the order and scaling of products the arrays are "
                 f"{vr['groups_up_to_order_and_scaling']} schemes ({' and '.join(n(g['arrays']) for g in gr)} arrays), and each is the "
                 f"image of R modulo 3 under one of the {n(vr['permutation_maps'])} slot and basis permutations combined with "
                 f"diagonal sign changes. By trace fingerprint {nR} lifts lie in the class of R (j = 1) and {nA} in the class of A. "
                 f"R and A are one scheme modulo 3 (paper Section 12.2.1), and lifts of the same group of arrays fall into both "
                 f"classes ({'; '.join(f'{cA(g)} in the class of A and {cR(g)} in the class of R among the {ga(g)}' for g in gr)}), "
                 f"so the class of a lift is fixed by the choices of the lifting, not by the walk.\n")
        T.append("Scope. The start is allowed by the independence rule (paper Section 9.3) and lies outside the core class of "
                 "Smirnov's scheme (paper Section 5.6.2). It is one of the 318 starts of the Phase 6 basin census, whose pure-flip "
                 "basins at a cap of the start support plus 8 have floors of 139 or more outside the basin of the 138 (paper "
                 "Section 11.5), and one of the two collection schemes of support 142 for which every four-product rebuild "
                 "modulo 3 at budget 141 is UNSAT (paper Section 5.6.2). The walk used plus transitions and a cap of "
                 f"{c['cap']}/{c['cap_plus']}, outside the move set of the census. The certificate concerns only schemes that differ "
                 "from the start in at most four products, so it implies that the 138 differs from this start in at least five. "
                 "Both results stand as stated; the walk shows concretely what they do not bound. The 138 itself had been reached "
                 "before without starting from R, by the inherited walks with Smirnov's core planted, which were rerun as gates in "
                 "Phase 1 (paper Sections 3.3.6 and 5.1.1). "
                 "What is new is the route: a flip-graph walk with no planted core, from a collection scheme outside Smirnov's core "
                 "class. In the scored sweeps of Phases 5 and 11, which used the independence rule, no method reached support 138. In the registration's "
                 "terms the outcome is known138: a known scheme found again.\n")
        if w1 and w2:
            T.append(f"From this start it happened once. By the start weights about {n(round(c['nwalk'] * w1['named']['hks142_nonperfect']))} walks of G02 "
                     f"began at this scheme and one reached 138; none of about as many in G01 did, and none of the about "
                     f"{n(round(c['nwalk'] * w2['named']['hks142_nonperfect']))} in each of the {nun} ladder units of Block 2 (other "
                     f"settings, 30,000,000 steps per walk). The path of the walk was not recorded."
                     + "".join(f" A walk from another start ({r['start']}, of the second start file) reached 138 in unit {u} of the "
                               f"long run, at the configuration chosen by the ladder, and its recorded state was lifted to an exact "
                               f"scheme in the known class {', '.join(r['known_class'])} (Section 3)."
                               for u, r in (long_lifts() if long_ended(long_state()[3]) else [])) + "\n")
        T.append(f"What the stop means. The host watchdog stopped G02 after {e['budget']['wall_s'] / 3600:.1f} of its "
                 f"{c['minutes'] / 60:.1f} wall hours (ledger 556). Its end-of-run checks did not run: the sample of 4,096 walk states "
                 f"and the best states were not checked, and its step and move counters and its busy time were lost, so its depth "
                 f"is not known; at duty 0.5 the wall time bounds the busy time by {e['budget']['wall_s'] * 0.5 / 3600:.1f} hours. "
                 f"The statement that G02 recorded nothing at support 137 or below and nothing at rank below 23 rests on its "
                 f"records file up to the stop and on the census of its last checkpoint (16:35Z): {n(cs['best_states'])} "
                 f"first-best states at support 139 or below, {sum(cs['best_by_support']['138'].values())} at 138 on the pattern of R "
                 f"and {n(sum(cs['best_by_support']['139'].values()))} at 139 on the known 139 pattern. For the nine minutes "
                 f"between that checkpoint and the stop the statement rests on the records alone; the driver writes at most one "
                 f"record per walk per {c['rec_gap']} steps, so a state below 138 that lasted less than that could have gone "
                 f"unrecorded there.\n")
    g3d = os.path.join(RES, "G03", "G03")
    if os.path.isdir(g3d):
        cells = {}
        for u in sorted(os.listdir(g3d)):
            sp = os.path.join(g3d, u, "summary.json")
            if not os.path.isdir(os.path.join(g3d, u)) or not os.path.exists(sp):
                continue
            s = json.load(open(sp)); a = s["args"]; v = s["verify"]
            ok = (v["current_valid"] == v["sample"] and v["best_valid"] == v["best_written"] and v["records_valid"] == v["records"])
            off = json.load(open(os.path.join(g3d, u, "ck", "off_known.json")))
            e = cells.setdefault((a["cap"], a["pplus"]), dict(units=0, busy=0.0, steps=0, b139=[], r24=[], ok=True, k139=set(), k140=set(), minb=999))
            e["units"] += 1; e["busy"] += s["busy_s"]; e["steps"] += s["walk_steps"]; e["b139"].append(s["best_support_hist"].get("139", 0))
            e["r24"].append(s["rank_hist"].get("24", 0) / s["nwalk"]); e["ok"] &= ok; e["minb"] = min(e["minb"], s["min_best_support"])
            for o in off:
                if o["set"] == "best" and o["support"] <= 139: e["k139"].add(tuple(o["canon_key"]))
                if o["set"] == "best" and o["support"] <= 140: e["k140"].add(tuple(o["canon_key"]))
        rows = ["| cap / plus probability | restarts | busy GPU hours | walk steps | lowest support | walks at 139 per restart | rank-24 share | off-known patterns at <= 139 / <= 140 | exact checks |",
                "|---|---|---|---|---|---|---|---|---|"]
        for (cap, pp), e in sorted(cells.items()):
            rows.append(f"| {cap} / {pp} | {e['units']} | {e['busy'] / 3600:.2f} | {sci(e['steps'])} | {e['minb']} | "
                        f"{min(e['b139'])} to {max(e['b139'])} | {sum(e['r24']) / len(e['r24']):.3f} | {len(e['k139'])} / {len(e['k140'])} | "
                        f"{'all passed' if e['ok'] else 'FAILED'} |")
        rcs = []
        for u in ("u00", "u04", "u08"):
            c = J(g3d, u, "rc", "census.json")
            if c:
                rcs.append(f"{u}: {n(c['records'])} records, {c['distinct_raw_patterns']} raw patterns, {c['canonical_off_R']} off R's pattern")
        T.append("### 2.2 The R track (G03)\n")
        T.append(f"G03 ran {sum(e['units'] for e in cells.values())} restarts of 20 wall minutes from the R family, cycling three caps and "
                 f"three plus probabilities (results/G03). No restart reached support 137 or rank 22; every first-best state at 138 lies "
                 f"on R's pattern. Sampled support 138 records: " + "; ".join(rcs) + ". New support 138 patterns were therefore not "
                 f"observed in first-best, final and sampled states, and the Block 2 condition for R-track hours is not met. Table 4 "
                 f"gives the nine cells of cap by plus probability.\n")
        T.append("\n".join(rows) + "\n")
    m6f = os.path.join(RES, "m6", "results_stratum2_k999_final.jsonl")
    if os.path.exists(m6f):
        K = [json.loads(l) for l in open(m6f)]
        cK = Counter(r["status"] for r in K)
        est = open(os.path.join(W3, "m6_estimate", "RESULT_m6_estimate.md"), encoding="utf-8").read()
        m6 = re.search(r"\| 6 \| ([\d,]+) \| ([\d,]+) \| [\d,]+ \| \d+ \| \*\*([\d,]+)\*\* \|", est)
        sl = re.search(r"0 slots ([\d,]+), 1 slot\s+([\d,]+), 2 slots ([\d,]+)", est)
        lo = re.search(r"at least ~([\d,]+) CPU-h", est); hi = re.search(r"\*\*~([\d,]+) CPU-h\*\*", est)
        ctl = re.search(r"Positive control, solver run .*?\*\*TIMEOUT at\s+1,800 s\*\*", est, re.S)
        e = led(559); cc = re.search(r"([\d,]+) instances also run locally with glucose4: ([\d,]+) UNSAT on both, ([\d,]+) local TIMEOUT", e["notes"]["cross_check"])
        assert m6 and sl and lo and hi and ctl and cc and sl.group(3) == n(len(K))
        T.append("### 2.3 Six-product rebuilds of R at budget 137 modulo 3 (stratum 2)\n")
        T.append(f"A six-product rebuild frees six of the 23 products of R, keeps the other 17 and asks a SAT solver for a scheme "
                 f"modulo 3 of support at most 137. Of the {m6.group(1)} subsets of six products, {m6.group(2)} are settled by the "
                 f"Kruskal filter, and the rest reduce under the mirror symmetry to {m6.group(3)} orbit representatives "
                 f"(w3/m6_estimate/RESULT_m6_estimate.md). These fall into three strata by the number of freed slots to which the "
                 f"span restriction of paper Section 4.4.2 applies: {sl.group(1)} with none (stratum 0), {sl.group(2)} with one "
                 f"(stratum 1) and {sl.group(3)} with two (stratum 2). Only stratum 2 was run; the "
                 f"{n(int(sl.group(1).replace(',', '')) + int(sl.group(2).replace(',', '')))} representatives of strata 0 and 1 were not. Every one of the {n(len(K))} "
                 f"representatives of stratum 2 was run on the shared node with cadical153 and a wall limit of 1,800 s: "
                 f"{n(cK.get('UNSAT', 0))} are UNSAT (without certificate), {n(cK.get('TIMEOUT', 0))} reached the limit and are "
                 f"undecided, {n(cK.get('SAT', 0))} are SAT, and none was left unreached. The undecided sets of freed products are "
                 f"{'; '.join('(' + ', '.join(str(x) for x in t) + ')' for t in e['notes']['timeouts'])} (ledger 559; entries 566 and 568 correct its wording). A second run "
                 f"with glucose4 on the local machine covered {cc.group(1)} of the same instances: {cc.group(2)} are UNSAT on both "
                 f"machines, {cc.group(3)} timed out locally and are UNSAT on the node, and no answer disagrees.\n")
        cf = re.search(r"Positive control, solver run \(budget 138, freed \[([\d, ]+)\]", est)
        row0 = re.search(r"\| 0 \| \d+ \| ([\d,]+) \| (\d) \| TIMEOUT \|", est)
        assert cf and row0 and row0.group(1).replace(",", ", ") == cf.group(1) and "glucose4 replaces the cadical153" in est
        T.append(f"Controls. No solver-run positive control passed. The control specified for the cost estimate, the instance at "
                 f"budget 138 with freed products ({cf.group(1)}), whose solution R is known (an instance of stratum {row0.group(2)}), "
                 f"ran once with glucose4 on the local machine and timed out at 1,800 s; it was not repeated with cadical153 on "
                 f"the node or on an instance of stratum 2. Neither solver was therefore shown to find a known six-product "
                 f"solution unaided. Two weaker controls passed: with the six freed products of R given as assumptions the budget-138 instance is satisfiable and decodes "
                 f"to R, and a five-product instance of the certified sweep was reproduced as UNSAT (results/m6/m6_ctl_assume.out, "
                 f"m6_ctl_m5_unsat.out). The result is therefore a search result for one of three strata, with "
                 f"{n(cK.get('UNSAT', 0))} uncertified UNSAT answers and {n(cK.get('TIMEOUT', 0))} open instances, and not a "
                 f"certificate. The estimate for the full sweep of all {m6.group(3)} representatives is about {lo.group(1)} to "
                 f"{hi.group(1)} CPU hours (same file; provisional).\n")
    b = os.path.join(RES, "W3_bfs", "smir145.log"); b4 = os.path.join(RES, "W3_bfs", "smir144.log")
    if os.path.exists(b):
        txt = open(b).read()
        rx = r"DEN (\d+) cap (\d+): component CLOSED size (\d+) edges (\d+) over-cap (\d+) grid-rejects (\d+) rank-drops (\d+) min support (\d+) target-reached (\d+) time (\d+)s"
        m = re.search(rx, txt); h = re.search(r"support histogram: (.*)", txt)
        m4 = re.search(rx, open(b4).read()) if os.path.exists(b4) else None
        src = open(os.path.join(W3, "bfsdy12.c"), encoding="utf-8", errors="replace").read(); cn = re.search(r"DEN=(\d+), CAPN=(\d+)", src)
        if m:
            assert cn and cn.group(1) == m.group(1) and int(m.group(7)) == 0 and int(m.group(9)) == 0
            T.append("### 2.4 Smirnov's flip component at support cap 145\n")
            T.append(f"The exact breadth-first search of the flip component of Smirnov's 139 over Z[1/2] (w3/bfsdy12.c, a copy of "
                     f"the campaign's program bfsdy.c that differs only in a compile option for the size of the hash table) works on the grid of entries n/{cn.group(1)} with "
                     f"|n| at most {cn.group(2)}; a move that leaves the grid or exceeds the support cap is rejected and counted."
                     + (f" The registered control reproduced the cap-144 closure of Phase 6 first: {n(int(m4.group(3)))} states and "
                        f"{n(int(m4.group(4)))} edges in {n(int(m4.group(10)))} s (results/W3_bfs/smir144.log)." if m4 else "") +
                     f" At support cap {m.group(2)} the component closed with {n(int(m.group(3)))} states and "
                     f"{n(int(m.group(4)))} edges in {n(int(m.group(10)))} s; {n(int(m.group(5)))} moves were rejected above the cap and "
                     f"{n(int(m.group(6)))} because they left the grid. The lowest support other than the seed is {m.group(8)} "
                     f"(histogram {h.group(1) if h else 'n/a'}), and no move lowers the rank. Within this grid and at this cap, no "
                     f"state of support 138 or below and no rank drop is reachable from Smirnov's 139. The closure is not "
                     f"re-verified in Lean.\n")
    g4 = J(RES, "G04", "summary.json"); c4 = J(RES, "G04", "ck", "census.json")
    if g4 and c4:
        b139 = c4["best"]["by_support"].get("139", {})
        T.append("### 2.5 The F2 pilot (G04)\n")
        T.append(f"G04 ran {g4['args']['minutes']:.0f} wall minutes over F2 from the strict starts ({sci(g4['walk_steps'])} walk steps, "
                 f"{g4['busy_s'] / 3600:.1f} busy GPU hours, plus probability {g4['args']['pplus']}, not calibrated on F2). Its lowest "
                 f"support at rank 23 is {g4['min_best_support']} mod 2, with {n(g4['records_distinct'])} records at 138 or below; "
                 f"{n(sum(b139.values()))} first-best states at 139, {n(b139.get('K139', 0))} of them on the known 139 pattern. Over "
                 f"F2 this is 'not found at this depth'; F2 was not used in Block 2. The registered 330 wall minutes at duty 0.5 "
                 f"were run as 190 wall minutes at duty 0.9, at about the same busy time (Section 5). G04 ran once"
                 + ("" if os.path.isdir(os.path.join(RES, "G04_try1")) or os.path.isdir(os.path.join(RES, "G04", "G04_try1")) else
                    "; the retry clause of the registration, which names the same seed, was not used") + ".\n")
    b2 = block2()
    if b2:
        T.append("## 3 Block 2\n")
        T.append(b2)
    eq = J(W3, "eq139", "eq139_summary.json")
    T.append("## 4 Support-139 classes\n")
    if eq:
        c = eq["by_class_distinct"]
        T.append(f"The {eq['files']} support-139 files of Phase 11 are {eq['distinct_schemes']} distinct schemes mod 3. "
                 f"Each was mapped by an explicit change of basis and role map onto one of the four known classes "
                 f"({c.get('classD')} onto class D, {c.get('smirnov')} onto Smirnov's, {c.get('c235e')} onto c235e, "
                 f"{c.get('laneA')} onto Lane A), in {eq['cpu_hours']} CPU hours; none is new modulo 3. The test works modulo 3, and "
                 f"equivalence modulo 3 does not imply equivalence over Q (paper Section 15.8).\n")
    lcs = J(RES, "G03", "w2_lift_control", "lift_control_summary.json")
    if lcs:
        T.append(f"G03's censuses show one canonical pattern off the known ones at support 139 next to R, in all "
                 f"{lcs['units_with_this_key']} restarts. As a lift control, {len(lcs['w2'])} of its raw patterns were solved exactly "
                 f"over Q: each gives a verified rank-23 scheme of support 139 whose trace fingerprint equals that of the known "
                 f"support-138 class A. Equal fingerprints do not prove equivalence, and no equivalence test was run; the "
                 f"result is consistent with class A in a less sparse form. Whether the pattern is that of the one-flip "
                 f"neighbours of the 138 at support 139 (paper Section 11.4.1) was not checked. It is not the pattern of the four "
                 f"139 classes, and it gives no lead toward 137 (ledger entry 565).\n")
    T.append("## 5 Limits and deviations\n")
    T.append(limits())
    T.append("## 6 What Phase 12 changes\n")
    T.append(changes())
    open(os.path.join(HERE, "RESULT_phase12.md"), "w", encoding="utf-8").write("\n".join(T))
    print("written", sum(len(t) for t in T))


if __name__ == "__main__":
    main()
