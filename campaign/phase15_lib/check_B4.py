"""check_B4.py -- compares the B4 hits file of Phase 15 (hits_B4_<stamp>.json, the same structure as hits_B3) with the
prediction of ledger entry 608 (results/B3_overlap_check_B4_prediction.json, made before B4 started).  Prints one JSON
object: per pattern the predicted and observed numbers of SOLVED orbit representatives on R's pattern, the patterns with
new-pattern or open or capped SOLVED sets, and agrees = true only if every count matches, no other pattern has R-pattern
sets and every pattern is B-complete.  Exit 0 if it agrees, 3 if not.  Usage: python check_B4.py HITS_B4.json"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
pred = json.load(open(os.path.join(HERE, "results", "B3_overlap_check_B4_prediction.json")))["B4_prediction"]
hits = json.load(open(sys.argv[1]))
want = pred["orbit_representatives_per_pattern"]
got = {p["name"]: (p.get("solved_sets") or {}).get("R_only", 0) for p in hits["patterns"]}
other = {p["name"]: {k: v for k, v in (p.get("solved_sets") or {}).items() if k != "R_only" and v} for p in hits["patterns"]}
rows = {n: dict(predicted=want.get(n, 0), observed=got.get(n, 0)) for n in sorted(set(want) | {n for n, c in got.items() if c})}
mism = {n: v for n, v in rows.items() if v["predicted"] != v["observed"]}
res = dict(prefix=hits.get("prefix"), library_patterns=hits.get("library_patterns"), b_complete=hits.get("b_complete"),
           not_b_complete=hits.get("not_b_complete"), per_pattern=rows, mismatches=mism,
           predicted_total=pred["total"], observed_total=sum(got.values()),
           other_solved={n: v for n, v in other.items() if v},
           agrees=(not mism and hits.get("b_complete") == hits.get("library_patterns") and sum(got.values()) == pred["total"]))
print(json.dumps(res, indent=1))
sys.exit(0 if res["agrees"] else 3)
