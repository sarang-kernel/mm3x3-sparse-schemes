"""summarize10.py -- aggregates every Phase 10 result file into results/summary10.json (used by make_report10.py)."""
import glob
import json
import os
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results")


def jl(p):
    return [json.loads(l) for l in open(p) if l.strip()] if os.path.exists(p) else []


def screen_summary(files):
    recs = [x for f in files for x in jl(f)]
    ok = [x for x in recs if "error" not in x]
    vl = [x for x in ok if x["degeneration"].get("limit_valid")]
    subs = [r for x in ok for r in x["subpatterns"]["results"]]
    return dict(states=len(recs), errors=len(recs) - len(ok),
                support_min=min((x["support"] for x in ok), default=None), support_max=max((x["support"] for x in ok), default=None),
                moduli=dict(sorted(Counter(x["moduli"] for x in ok).items())),
                multi_cells=dict(sorted(Counter(x["multi_cells"] for x in ok).items())),
                with_same_support_pairs=sum(x["same_support_pairs"] > 0 for x in ok),
                generic_proportional=sum(x["generic_prop"] for x in ok), special_candidates=sum(x["special_prop"] for x in ok),
                merges=sum(len(x["merges"]) for x in ok), merges_valid=sum(1 for x in ok for m in x["merges"] if m.get("merged_valid")),
                product_vanish_directions=sum(len(x.get("product_vanish", [])) for x in ok),
                product_vanish_valid=sum(1 for x in ok for p in x.get("product_vanish", []) if p.get("limit_valid")),
                degeneration_directions=sum(1 for x in ok if x["degeneration"].get("vanish", 0) > 0),
                valid_limits=len(vl), valid_limit_support=dict(sorted(Counter(x["degeneration"]["limit_support"] for x in vl).items())),
                subpattern_le_budget_states=sum(1 for x in ok if x["subpatterns"]["found"]),
                subpattern_sizes=dict(sorted(Counter(r["size"] for r in subs).items())),
                subpattern_stop=dict(Counter(x["subpatterns"]["stop"] for x in ok)))


def main():
    out = {}
    fm = json.load(open(os.path.join(HERE, "family_more", "verify.json")))
    c62 = json.load(open(os.path.join(HERE, "s138_62_classes.json")))
    out["family"] = dict(new_members=len(fm["members"]), pq=fm["pq"], candidates=fm["candidates"],
                         all_ok=all(m["valid_exact"] and m["support"] == 138 and m["rank"] == 23 and m["all_products_nonzero"] for m in fm["members"]),
                         max_height=max(m["height"] for m in fm["members"]), total_classes=c62["count"],
                         sources=dict(Counter(v["source"] for v in c62["schemes"].values())),
                         distinct_j=len({v["j"] for v in c62["schemes"].values()}))
    out["modp"] = json.load(open(os.path.join(RES, "modp_patterns.json")))
    out["modp"].pop("items", None)
    groups = {"R_component_Z[1/2]_cap142": "R_den8_cap142_*.jsonl", "R_component_Z[1/24]_cap141": "R_den24_cap141_*.jsonl",
              "139_components_Z[1/2]_cap141": "[SLC]*_den8_cap141_*.jsonl", "HKS_sparsest_4000": "HKS_den1_p*.jsonl",
              "HKS_remaining": "HKS_den1_r*.jsonl"}
    out["screen"] = {g: screen_summary(sorted(glob.glob(os.path.join(HERE, "screen", pat)))) for g, pat in groups.items()}
    for nm in ("special_R", "special_HKS"):
        L = jl(os.path.join(HERE, "special", nm + ".jsonl"))
        low = [l for x in L for l in x.get("low", [])]
        out[nm] = dict(candidates=len(L), status=dict(Counter(x["status"] for x in L)),
                       reasons=dict(Counter(x["reason"][:60] for x in L)), explored=sum(x.get("explored", 0) for x in L),
                       low_support=len(low), low_valid=sum(1 for l in low if l["valid"]), low_new_pattern=sum(1 for l in low if not l["r_pattern"]))
    D = [x for f in sorted(glob.glob(os.path.join(HERE, "descent", "HKS_p*.jsonl"))) for x in jl(f)]
    okd = [x for x in D if "path" in x]
    out["descent"] = dict(schemes=len(D), errors=len(D) - len(okd), final_min=min((x["final_support"] for x in okd), default=None),
                          final_hist=dict(sorted(Counter(x["final_support"] for x in okd).items())),
                          drop_hist=dict(sorted(Counter(x["path"][0] - x["path"][-1] for x in okd).items())),
                          all_valid=all(x["valid"] for x in okd), rank_reduced=sum(1 for x in okd if x["final_rank"] < 23))
    D2 = [x for f in sorted(glob.glob(os.path.join(HERE, "descent", "d2_*.jsonl"))) for x in jl(f)]
    ok2 = [x for x in D2 if "path" in x]
    out["descent2"] = dict(schemes=len(D2), errors=len(D2) - len(ok2), final_min=min((x["final_support"] for x in ok2), default=None),
                           final_hist=dict(sorted(Counter(x["final_support"] for x in ok2).items())),
                           special_flip_steps=sum(1 for x in ok2 for st in x["path"] if st[0] == "special_flip"),
                           all_valid=all(x["valid"] for x in ok2))
    for extra in ("r_component_patterns", "support139_classes"):
        p = os.path.join(RES, extra + ".json")
        if os.path.exists(p):
            out[extra] = json.load(open(p))
    rb = {}
    for f in sorted(glob.glob(os.path.join(HERE, "rebuild", "*.jsonl"))):
        L = jl(f)
        rb[os.path.basename(f)[:-6]] = dict(subsets=len(L), ilp=dict(Counter(x["ilp"] for x in L)),
                                            patterns=dict(Counter(p["status"] for x in L for p in x["patterns"])),
                                            solved_valid=sum(1 for x in L for p in x["patterns"] if p.get("valid")))
    out["rebuild"] = rb
    rd = {}
    for f in sorted(glob.glob(os.path.join(HERE, "rank_deficiency_*.json"))):
        d = json.load(open(f))
        ks = sorted({int(k) for v in d.values() for k in v})
        rd[os.path.basename(f)[:-5]] = dict(schemes=len(d), **{f"K{k}": dict(subsets=sum(v[str(k)]["subsets"] for v in d.values()),
                                                                             float_pass=sum(v[str(k)]["float_pass"] for v in d.values()),
                                                                             exact_pass=sum(len(v[str(k)]["exact_pass"]) for v in d.values()),
                                                                             core=dict(Counter(c for v in d.values() for c in v[str(k)].get("core", []))))
                                                                for k in ks})
    out["rank_deficiency"] = rd
    json.dump(out, open(os.path.join(RES, "summary10.json"), "w", newline="\n"), indent=1)
    print(json.dumps(out)[:3000])


if __name__ == "__main__":
    main()
