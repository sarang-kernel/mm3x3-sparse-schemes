"""symk2_open_count.py -- counts of the 45 two-pair mirror-symmetric cases at p = 5 from the run logs (18 November 2026).

Usage: python symk2_open_count.py PHASE1_LOG PHASE2_LOG CASES_JSON J6_CASES OUT.json

PHASE1_LOG  the earlier run of the 45 cases at budget 137 with a per-factor shape cap of 3 and 420 s per case
            (artifacts/k2_p5_shape3.jsonl; logs/k2_p5_shape3.jsonl in the archive)
PHASE2_LOG  the Phase 2 runs without a shape cap, standard scaled mirror (freew false, job 04) and gauge-free W (freew true,
            job 05) (campaign/phase2/sym_k2/symk2.jsonl; phase2/logs/sym_k2__symk2.jsonl in the archive)
CASES_JSON  the cases prepared by track P of Phase 3 (campaign/phase3/trackP/cubes/cases.json;
            phase3/logs/trackP_cubes_cases.json in the archive)
J6_CASES    the case list of job J6 of the cluster package (hpc/jobs/J6_phase2_leftovers/symk2_cases.json in the archive;
            in the repository the copy under campaign/archive_work/mm3x3_campaign_archive/hpc/jobs/J6_phase2_leftovers)

An UNSAT of the gauge-free variant holds for every admissible multiplier, the (-2)^k multiplier of the standard variant
included (paper Section 6.5.2). The program checks the counts of the Phase 2 table (standard 42 run, 18 UNSAT, 24 TIMEOUT;
gauge-free 23 run, 10 UNSAT, 13 TIMEOUT, 19 not reached; 9 UNSAT in both), the counts that version 1.2 gave (21 empty,
24 open) and the rule that yields them, and writes the classification of every case (18 November 2026; asserts added after
review the same day)."""
import hashlib
import json
import sys


def load(path):
    return [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]


def main():
    p1, p2, cj, j6, out = sys.argv[1:6]
    r1, r2 = load(p1), load(p2)
    cases = json.load(open(cj, encoding="utf-8"))
    j6cases = json.load(open(j6, encoding="utf-8"))
    specs = [r["spec"] for r in r1]
    assert len(specs) == 45 == len(set(specs)), len(specs)
    capped = {r["spec"] for r in r1 if r["status"] == "UNSAT"}
    assert len(capped) == 3 and all(r["status"] in ("UNSAT", "TIMEOUT") for r in r1)
    at137 = [r for r in r2 if r["budget"] == 137]
    std = {r["spec"]: r["status"] for r in at137 if not r["freew"]}
    gf = {r["spec"]: r["status"] for r in at137 if r["freew"]}
    assert len(std) + len(gf) == len(at137), "a case run twice in one variant"
    assert set(std) | set(gf) <= set(specs), "a case of Phase 2 that is not one of the 45"
    gate = sorted(set(std) & capped)                  # the earlier UNSAT case re-run as a gate
    assert gate == ["1,4;13,15"] and std[gate[0]] == "UNSAT" and not set(gf) & capped, gate
    job04 = {s: v for s, v in std.items() if s not in capped}
    t04 = (len(job04), sum(v == "UNSAT" for v in job04.values()), sum(v == "TIMEOUT" for v in job04.values()))
    t05 = (len(gf), sum(v == "UNSAT" for v in gf.values()), sum(v == "TIMEOUT" for v in gf.values()))
    s_un = {s for s, v in std.items() if v == "UNSAT"}
    g_un = {s for s, v in gf.items() if v == "UNSAT"}
    both = s_un & g_un
    assert t04 == (42, 18, 24) and t05 == (23, 10, 13) and len(both) == 9, (t04, t05, len(both))
    assert set(job04) == set(specs) - capped and set(gf) <= set(job04) and len(job04) - len(gf) == 19
    uncapped = s_un | g_un                            # UNSAT without a shape cap, for the (-2)^k multiplier
    cap_only = capped - uncapped
    open_ = [s for s in specs if s not in uncapped and s not in capped]
    track = sorted(v["spec"] for v in cases.values() if v.get("kind") == "symk2")
    j6list = sorted(v["spec"] for v in j6cases.values() if v.get("kind") == "symk2")
    in_log = set(std) | set(gf)
    open_std = sum(1 for s in specs if s not in s_un and s not in capped)   # the rule 'no UNSAT with FREEW unset'
    assert track == sorted(open_) == j6list, "the prepared cases are not the open ones"
    assert t04[1] + len(capped) == 21 and len(job04) - t04[1] == 24 == open_std, "the counts of version 1.2"
    res = dict(
        description="Two-pair mirror-symmetric cases of the 138 at p = 5, budget 137 (paper Sections 6.5 and 7.3.4).",
        inputs={p: hashlib.sha256(open(p, "rb").read()).hexdigest() for p in (p1, p2, cj, j6)},
        cases=45, earlier_unsat_with_shape_cap=sorted(capped), gate_rerun_without_cap=gate,
        job04=dict(run=t04[0], unsat=t04[1], timeout=t04[2]), job05=dict(run=t05[0], unsat=t05[1], timeout=t05[2]),
        unsat_in_both=len(both), gauge_free_only=sorted(g_un - s_un),
        unsat_without_cap=len(uncapped), unsat_every_multiplier=len(g_un), unsat_only_with_shape_cap=sorted(cap_only),
        open=len(open_), open_cases=open_, specs_in_phase2_log=len(in_log),
        open_among_log=sum(1 for s in in_log if s not in uncapped),
        open_standard_variant_only=sum(1 for s in specs if s not in s_un and s not in capped),
        track_cases=len(track), track_cases_equal_open=track == sorted(open_), j6_cases_equal_open=j6list == sorted(open_),
        earlier_counts=dict(empty=t04[1] + len(capped), open=len(job04) - t04[1],
                            note="version 1.2: the 18 UNSAT of job 04 plus the 3 earlier UNSAT with the shape cap; the 42 "
                                 "cases of job 04 minus its 18 UNSAT"))
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, indent=1)
    print(json.dumps({k: res[k] for k in ("unsat_without_cap", "unsat_every_multiplier", "unsat_only_with_shape_cap",
                                          "gauge_free_only", "open", "open_among_log", "open_standard_variant_only",
                                          "track_cases_equal_open", "j6_cases_equal_open", "earlier_counts")}))


if __name__ == "__main__":
    main()
