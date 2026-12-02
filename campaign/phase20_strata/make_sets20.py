"""make_sets20.py -- the set files of Phase 20 (PREREG_phase20.md Section 3), written once at the first start of p20_driver.sh.

Usage: python make_sets20.py P14D P17D P16DIR P17DIR C2DIR OUTDIR
  P14D    campaign/phase14_cores of the run tree (Phase 16's E16_ folders)
  P17D    campaign/phase17_cores (Phase 17's E17_ folders)
  P16DIR  campaign/phase16_r6 (sets16/manifest16.json, sets16/E16_G0.json, q3snap.json.gz)
  P17DIR  campaign/phase17_closure (sets17/manifest17.json, sets17/E17_V1.json, results/strata17_20261128T065654Z.json)
  C2DIR   Phase 14's C2_Q3 question folder (Phase 14 run tree)
  OUTDIR  the folder for E20_TC.json, E20_CAL.json, E20_S37.json, E20_S38.json, E20_RH.json, E20_RH_TC.json, manifest20.json

Every representative F of R's freed sextuples (50,601, R's automorphism group of order 2) with removed support s in 37..42 is
put in category (a) if a credited Q3 row or a deciding row of Phase 16 and 17 (summarize17.combine, as Phase 17's report
reads them) decides it, else in (b).  The known-hard sets of s are the (b) sets with a Q3 row (not credited) or a C2_Q3 row;
C2_Q3's rows are not credited (as in Phases 16 and 17), their deciding rows are agreement checks.  Random choices use
random.Random(SEED) in a fixed order (strata ascending; within a stratum: TC, G20 UNSAT, G20 ALL_REFUTED).
Exit 0; a failed check raises (exit 1).
"""
import glob, hashlib, json, os, random, sys
from itertools import combinations

HERE = os.path.dirname(os.path.abspath(__file__))
SEED = 220
STRATA = range(37, 43)
REPORT17 = "strata17_20261128T065654Z.json"
REPORT17_SHA = "3583ebb50ffce1d78a1acdbdea0b8aea16dad3c47a83b1219cc284254e0bdffd"   # ledger 627
MAN17_SHA = "80f0cc7f60ae9bb38b4041bb510e4aa04890f83da7adc49dbe3cc40d31a2e393"      # ledger 627
SNAP_SHA = "df26d1b94f4585035fd709978aa2322aee4c97d82fd29edd3e53961cf6956c63"       # ledger 609, 627
# SHA-256 of json.dumps(sorted({path relative to phase17_cores: SHA-256}.items())) over the 108 E17_ shard files, computed on
# 1 December 2026 from the files as Phase 17 left them (ledger 627; recounted independently in the code review of Phase 20)
E17_SHARDS_SHA = "b3cd604f3acebd54736c3b25660b3256053040bd637df7c77476bf395d3250d3"
REPS = {37: 7962, 38: 6475, 39: 4104, 40: 2094, 41: 756, 42: 110}
NOROW = {37: 5265, 38: 4623, 39: 2904, 40: 1522, 41: 570, 42: 80}
G20_U, G20_A, G20_A_COST = 10, 7, 4
IMG_STRATA = (40, 41, 42)


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def sets_sha(sets):
    return hashlib.sha256(json.dumps([tuple(F) for F in sets]).encode()).hexdigest()


def key(F):
    return ",".join(map(str, F))


def main():
    p14d, p17d, p16, p17dir, c2dir, outd = sys.argv[1:7]
    sys.path.insert(0, p17dir)
    import summarize17 as S17
    S16 = S17.S16
    man17f = os.path.join(p17dir, "sets17", "manifest17.json")
    manf16 = os.path.join(p16, "sets16", "manifest16.json")
    snapf = os.path.join(p16, "q3snap.json.gz")
    rep17 = os.path.join(p17dir, "results", REPORT17)
    assert sha(man17f) == MAN17_SHA, "manifest17 differs from ledger 627"
    assert sha(rep17) == REPORT17_SHA, "the Phase 17 report differs from ledger 627"
    assert sha(snapf) == SNAP_SHA, "the Q3 snapshot differs"
    man17 = json.load(open(man17f))
    assert sha(manf16) == man17["phase16_manifest_sha256"], "manifest16 differs from manifest17"
    for rel, h in man17["phase16_shards"].items():
        assert sha(os.path.join(p14d, *rel.split("/"))) == h, "Phase 16 shard file differs: " + rel
    now16 = {os.path.relpath(f, p14d).replace(os.sep, "/") for f in glob.glob(os.path.join(p14d, "E16_*", "shard_*.jsonl"))}
    assert now16 == set(man17["phase16_shards"]), "Phase 16 shard files differ from manifest17's list"
    e17 = {os.path.relpath(f, p17d).replace(os.sep, "/"): sha(f) for f in sorted(glob.glob(os.path.join(p17d, "E17_*", "shard_*.jsonl")))}
    c2 = {os.path.basename(f): sha(f) for f in sorted(glob.glob(os.path.join(c2dir, "shard_*.jsonl")))}
    assert e17 and c2, "no E17 or C2_Q3 shard files"
    assert hashlib.sha256(json.dumps(sorted(e17.items())).encode()).hexdigest() == E17_SHARDS_SHA, "Phase 17 shard files differ from ledger 627"
    S14 = S17.S14
    man16, auts, sR, canon = S16.load_man(manf16)
    q3, _ = S16.load_snap(snapf)
    reps = sorted({canon(F) for F in combinations(range(len(sR)), 6)})
    assert len(reps) == 50601 == man16["representatives"]
    s_of = lambda F: sum(sR[i] for i in F)
    sigma = auts[1]
    img = lambda F: tuple(sorted(sigma[i] for i in F))
    new = S17.combine(p14d, p17d, man16, man17, canon, True)[0]
    dec = lambda F: S16.credited(q3, F) is not None or (F in new and S16.decided(new[F][1]))
    by_s = {}
    for F in reps:
        by_s.setdefault(s_of(F), []).append(F)
    low = sum(len(v) for s, v in by_s.items() if 27 <= s <= 36)
    assert low == 29100, low
    assert all(dec(F) for s, v in by_s.items() if s <= 36 for F in v), "a representative of s <= 36 is undecided"
    c2rows = {canon(F): r for F, r in S14.final_rows(c2dir)[1].items()}
    cat, hard = {}, {}
    for s in STRATA:
        v = by_s[s]
        b = [F for F in v if not dec(F)]
        assert len(v) == REPS[s] and len(b) == NOROW[s], (s, len(v), len(b))
        cat[s] = dict(representatives=len(v), decided=len(v) - len(b), no_deciding_row=len(b))
        for F in b:
            if F in q3 or F in c2rows:
                q = q3.get(F); c = c2rows.get(F)
                hard[key(F)] = dict(s=s, q3=None if q is None else dict(status=q["status"], cpu_s=q["cpu_s"], patterns=q["patterns"], cap_reason=q["cap_reason"]),
                                    c2=None if c is None else dict(status=c["status"], reason=c.get("reason"), cpu_s=c.get("cpu_s"), patterns=c.get("patterns")))
    v1 = [tuple(F) for F in json.load(open(os.path.join(p17dir, "sets17", "E17_V1.json")))]
    g0 = [tuple(sorted(F)) for F in json.load(open(os.path.join(p16, "sets16", "E16_G0.json")))]
    excl = {canon(F) for F in v1} | {canon(F) for F in g0}
    cred = lambda F, st: (S16.credited(q3, F) or {}).get("status") == st
    # rehearsal sets (Section 9): fixed before the controls so that the controls can exclude them
    s42a = sorted([F for F in by_s[42] if S16.credited(q3, F) and F not in excl], key=lambda F: -q3[F]["cpu_s"])[:2]
    v1reason = {key(r["freed"]) if isinstance(r, dict) else key(r[0]): r for r in man17.get("v1_rows", [])}
    v1_cegar = [F for F in v1 if "cegar" in json.dumps(v1reason.get(key(F), ""))][:1]   # by Phase 16's reason (Section 9)
    assert len(v1_cegar) == 1, "no V1 set of the cegar class"
    many = sorted([F for F in reps if S16.credited(q3, F) and (q3[F]["patterns"] or 0) >= 400 and F not in excl and F not in s42a],
                  key=lambda F: -q3[F]["cpu_s"])[:1]
    e17t = [r for r in S14.final_rows(os.path.join(p17d, "E17_T"))[1].values() if r["status"] in S16.REFUTED]
    longest = max(e17t, key=lambda r: (r.get("wall_s") or 0) - (r.get("cegar_s") or 0))
    rng = random.Random(SEED)
    tc, cal, roles = [], [], {}
    rh_tc = None
    for s in STRATA:
        pool_u = [F for F in by_s[s] if cred(F, "UNSAT") and F not in excl and F not in s42a and F not in many]
        pool_a = [F for F in by_s[s] if cred(F, "ALL_REFUTED") and F not in excl and F not in s42a and F not in many]
        t = rng.choice([F for F in pool_u if s not in IMG_STRATA or img(F) != F])
        tc.append(t); roles[key(t)] = "TC"
        if s in IMG_STRATA:
            tc.append(img(t)); roles[key(img(t))] = "TC_IMG"
        if s == 42:
            rh_tc = t
        pool_u = [F for F in pool_u if F != t]
        gu = sorted(rng.sample(pool_u, G20_U))
        cost = sorted(pool_a, key=lambda F: -q3[F]["cpu_s"])[:G20_A_COST]
        rest = [F for F in pool_a if F not in cost]
        ga = cost + sorted(rng.sample(rest, min(G20_A - len(cost), len(rest))))
        for F in gu:
            roles[key(F)] = "G20_U"
        for F in ga:
            roles[key(F)] = "G20_A_COST" if F in cost else "G20_A_RAND"
        cal += gu + ga
        if s in IMG_STRATA:
            iF = next(F for F in gu if img(F) != F)
            cal.append(img(iF)); roles[key(img(iF))] = "G20_IMG"
    for k, h in sorted(hard.items()):
        if h["s"] in (37, 38):
            F = tuple(map(int, k.split(",")))
            cal.append(F); roles[k] = "H%d" % h["s"]
    hk = {tuple(map(int, k.split(","))) for k, h in hard.items()}
    blocks = {"E20_TC": (tc, 138, 221), "E20_CAL": (cal, 137, 222),
              "E20_S37": ([F for F in by_s[37] if not dec(F) and F not in hk], 137, 237),
              "E20_S38": ([F for F in by_s[38] if not dec(F) and F not in hk], 137, 238),
              "E20_RH": (s42a + v1_cegar + many + [tuple(longest["freed"])], 137, 225),
              "E20_RH_TC": ([rh_tc], 138, 226)}
    assert len(set(map(tuple, cal))) == len(cal) and len(set(tc)) == len(tc)
    os.makedirs(outd, exist_ok=True)
    files = {}
    for name, (sets, budget, seed) in blocks.items():
        p = os.path.join(outd, name + ".json")
        json.dump([list(F) for F in sets], open(p, "w"))
        files[name] = dict(sets=len(sets), sha256=sha(p), sets_sha256=sets_sha(sets), budget=budget, seed=seed)
    m = dict(seed=SEED, R_supports=sR, report17=REPORT17, report17_sha256=REPORT17_SHA, manifest17_sha256=MAN17_SHA,
             manifest16_sha256=sha(manf16), q3_snapshot_sha256=SNAP_SHA, phase16_shards=man17["phase16_shards"],
             phase17_shards=e17, c2_q3_shards=c2, c2_dir=os.path.abspath(c2dir), categories=cat, known_hard=hard,
             known_hard_counts={s: sum(1 for h in hard.values() if h["s"] == s) for s in STRATA}, roles=roles,
             rehearsal=dict(s42_costliest=[list(F) for F in s42a], v1_cegar=[list(F) for F in v1_cegar],
                            patterns_400=[list(F) for F in many], e17t_longest=list(longest["freed"]),
                            e17t_longest_status=longest["status"], tc42=list(rh_tc)),
             files=files)
    json.dump(m, open(os.path.join(outd, "manifest20.json"), "w"), indent=1)
    print(json.dumps(dict(files={k: v["sets"] for k, v in files.items()}, known_hard=m["known_hard_counts"], categories=cat)))


if __name__ == "__main__":
    main()
