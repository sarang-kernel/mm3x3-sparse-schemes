"""process_run.py -- Phase 12: summary metrics, census digest and a draft ledger entry for one flipgpu.py run (15 Nov 2026).

Usage: python process_run.py RUN_DIR [CENSUS_DIR] --id G01 --job JOB_ID --track strict --start "..." [--out OUT.json]
       [--frag FRAGMENT.jsonl]
RUN_DIR holds summary.json (and records.jsonl, best.jsonl); CENSUS_DIR holds census.json and off_known.json of ckpt_census.py.
Metrics: walk steps, busy and wall seconds, rate, acceptance and no-partner fractions (of flip tries), plus moves per flip try,
final rank shares, best-support histogram, records by (rank, support), the exact-check block, and from the census the
current/best support histograms by known pattern, the number of off-known patterns by support, and the best histogram and
rank histogram by start category.  The ledger entry is a draft (outcome best_support_N, or the hit class if a hit) and is
only written when --frag is given; the lead reviews it and merges it with ledger.py.
"""
import argparse, json, os
from collections import Counter


def metrics(run):
    s = json.load(open(os.path.join(run, "summary.json")))
    c = s.get("counters", {}); ft = max(c.get("flip_try", 0), 1)
    rh = {int(k): v for k, v in s.get("rank_hist", {}).items()}; nw = max(sum(rh.values()), 1)
    v = s["verify"]
    ok = (v["current_valid"] == v["sample"] and v["current_support_consistent"] == v["sample"] and v["best_valid"] == v["best_written"]
          and v["records_valid"] == v["records"])
    return dict(walk_steps=s["walk_steps"], busy_s=s["busy_s"], wall_s=s["wall_s"], scramble_busy_s=s.get("scramble_busy_s"),
                walk_steps_per_busy_s=s["walk_steps_per_busy_s"], steps_per_walk=s.get("steps_per_walk"),
                acceptance=round(c.get("accepted", 0) / ft, 4), no_partner=round(c.get("no_partner", 0) / ft, 4),
                rejected=round(c.get("rejected", 0) / ft, 4), plus_per_flip_try=c.get("plus", 0) / ft,
                vanish=c.get("vanish"), merge=c.get("merge"),
                rank_share={r: round(n / nw, 4) for r, n in sorted(rh.items())},
                best_support_hist=s.get("best_support_hist"), min_best_support=s.get("min_best_support"),
                min_rank_now=s.get("min_rank_now"), min_recorded_rank=s.get("min_recorded_rank"),
                records_total=s.get("records_total"), records_distinct=s.get("records_distinct"),
                records_by_rank_support=s.get("records_by_rank_support"), records_dropped_buffer=s.get("records_dropped_buffer"),
                scramble_min_best_support=s.get("scramble_min_best_support"), verify=v, exact_checks_passed=ok,
                args=s.get("args"))


def census(cd):
    c = json.load(open(os.path.join(cd, "census.json")))
    off = json.load(open(os.path.join(cd, "off_known.json")))
    offc = Counter((o["set"], o["support"]) for o in off)
    canon = {}
    for o in off:
        canon.setdefault((o["set"], o["support"]), set()).add(tuple(o["canon_key"]))
    return dict(max_support=c.get("max_support"), current=c["current"], best=c["best"],
                off_known_raw={f"{k[0]}_{k[1]}": n for k, n in sorted(offc.items())},
                off_known_canonical={f"{k[0]}_{k[1]}": len(v) for k, v in sorted(canon.items())},
                best_by_category=c.get("best_by_category"), off_known_states_written=c.get("off_known_states_written"),
                off_known_states_dropped_cap=c.get("off_known_states_dropped_cap"))


def outcome(m, thr=137):
    if m["min_recorded_rank"] is not None and m["min_recorded_rank"] < 23 or (m["min_rank_now"] or 99) < 23:
        return "candidate_rank22_modp"
    if m["min_best_support"] is not None and m["min_best_support"] <= thr:
        return "candidate137_modp"
    return f"best_support_{m['min_best_support']}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run"); ap.add_argument("census", nargs="?")
    ap.add_argument("--id", required=True); ap.add_argument("--job", default=None); ap.add_argument("--track", default="strict")
    ap.add_argument("--start", default=None); ap.add_argument("--out", default=None); ap.add_argument("--frag", default=None)
    a = ap.parse_args()
    m = metrics(a.run); cz = census(a.census) if a.census else None
    res = dict(id=a.id, job=a.job, metrics=m, census=cz, outcome_draft=outcome(m))
    if a.out:
        json.dump(res, open(a.out, "w"), indent=1)
    if a.frag:
        args = m["args"] or {}
        e = dict(track=a.track, method_id=a.id, algorithm="flipgpu walk (sol loop approved engine)",
                 principle="GPU flip-graph random walks over F_P with flips, vanishing, merges and plus transitions",
                 config={k: args.get(k) for k in ("p", "nwalk", "steps", "minutes", "tgt", "rank_cap", "cap", "cap_plus", "pplus", "tmin",
                                                  "tmax", "rec_thr", "rec_gap", "seed", "scramble", "starts", "max_steps")} | dict(job=a.job),
                 start=a.start, independent=(a.track == "strict"),
                 budget=dict(wall_s=m["wall_s"], gpu_busy_s=m["busy_s"], walk_steps=m["walk_steps"]),
                 outcome=res["outcome_draft"], best_support=m["min_best_support"], best_rank=23, verified=m["exact_checks_passed"],
                 positive_control=None,
                 notes=dict(acceptance=m["acceptance"], no_partner=m["no_partner"], rank_share=m["rank_share"],
                            off_known_canonical=(cz or {}).get("off_known_canonical")))
        open(a.frag, "a").write(json.dumps(e) + "\n")
    print(json.dumps(dict(id=a.id, outcome=res["outcome_draft"], min_best_support=m["min_best_support"],
                          exact_checks_passed=m["exact_checks_passed"], acceptance=m["acceptance"], no_partner=m["no_partner"],
                          rank_share=m["rank_share"], off_known_canonical=(cz or {}).get("off_known_canonical"))))


if __name__ == "__main__":
    main()
