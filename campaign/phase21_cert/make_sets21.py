"""make_sets21.py -- the set files of Phase 21 (PREREG_phase21.md Sections 3, 7 and 9).

Usage:
  python make_sets21.py sets P14D P17D P16DIR P17DIR C2DIR P20DIR OUTDIR
      written once at the first start of p21_driver.sh: E21_TC, E21_CTL, E21_H, E21_S42, E21_S41, E21_S40a-c, E21_S39a-f,
      E21_RH, E21_RH_TC and manifest21.json in OUTDIR.
  python make_sets21.py p20 P20CORES P20DIR OUTDIR
      written once after Phase 20 has ended: E21_P20.json (Phase 20's sets whose final row is UNDECIDED with a reason
      beginning second_solver_, from E20_CAL's H37 and H38 roles, E20_S37 and E20_S38) and manifest21_p20.json (also the
      other undecided sets by reason, with no route here).
  P14D    campaign/phase14_cores of the run tree (Phase 16's E16_ folders)
  P17D    campaign/phase17_cores (Phase 17's E17_ folders)
  P16DIR  campaign/phase16_r6;  P17DIR campaign/phase17_closure;  C2DIR Phase 14's C2_Q3 question folder
  P20DIR  campaign/phase20_strata (sets20/manifest20.json);  P20CORES campaign/phase20_cores (E20_ folders)

The categories are make_sets20.py's, with the same input checks (the same code, for s = 39 to 42): a representative is in
(a) if a credited Q3 row or a deciding row of Phases 16 and 17 (summarize17.combine) decides it, else in (b); the known-hard
sets are the (b) sets with a Q3 row or a C2_Q3 row.  The script asserts that these equal manifest20's counts and known-hard
sets at s = 39 to 42.  Random choices use random.Random(SEED) in a fixed order.  Exit 0; a failed check raises (exit 1).
"""
import glob, hashlib, json, os, random, sys
from itertools import combinations

SEED = 230
STRATA = (39, 40, 41, 42)
REPORT17 = "strata17_20261128T065654Z.json"
REPORT17_SHA = "3583ebb50ffce1d78a1acdbdea0b8aea16dad3c47a83b1219cc284254e0bdffd"   # ledger 627
MAN17_SHA = "80f0cc7f60ae9bb38b4041bb510e4aa04890f83da7adc49dbe3cc40d31a2e393"      # ledger 627
SNAP_SHA = "df26d1b94f4585035fd709978aa2322aee4c97d82fd29edd3e53961cf6956c63"       # ledger 609, 627
E17_SHARDS_SHA = "b3cd604f3acebd54736c3b25660b3256053040bd637df7c77476bf395d3250d3"  # ledger 627 (make_sets20.py)
MAN20_SHA = "9788c2e5952857b9dbfbd3c85855b02bef007985867e96d79c98102b7d8e0582"      # ledger 633
REPS = {39: 4104, 40: 2094, 41: 756, 42: 110}
NOROW = {39: 2904, 40: 1522, 41: 570, 42: 80}
HARD = {39: 22, 40: 28, 41: 30, 42: 5}
CTL = {39: 7, 40: 7, 41: 7, 42: 6}                        # manifest20's G20_A_COST and G20_A_RAND sets per stratum
V1_SETS, V1_DECIDED = 11, 4
G20U_CTL = 2                                               # G20_U sets per stratum in E21_CTL
SPLIT = {40: 3, 39: 6}                                     # bulk blocks of s = 40 and 39 (Section 3)
BLOCK_SEED = {"E21_TC": 231, "E21_CTL": 232, "E21_H": None, "E21_S42": 242, "E21_S41": 241, "E21_S40": 240, "E21_S39": 239,
              "E21_RH": 233, "E21_RH_TC": 234, "E21_P20": None}


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def sets_sha(sets):
    return hashlib.sha256(json.dumps([tuple(F) for F in sets]).encode()).hexdigest()


def key(F):
    return ",".join(map(str, F))


def categories(p14d, p17d, p16, p17dir, c2dir):
    """make_sets20.py's input checks and categories (its code, restricted to s = 39 to 42)."""
    sys.path.insert(0, p17dir)
    import summarize17 as S17
    S16 = S17.S16
    S14 = S17.S14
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
    man16, auts, sR, canon = S16.load_man(manf16)
    q3, _ = S16.load_snap(snapf)
    reps = sorted({canon(F) for F in combinations(range(len(sR)), 6)})
    assert len(reps) == 50601 == man16["representatives"]
    s_of = lambda F: sum(sR[i] for i in F)
    new = S17.combine(p14d, p17d, man16, man17, canon, True)[0]
    dec = lambda F: S16.credited(q3, F) is not None or (F in new and S16.decided(new[F][1]))
    by_s = {}
    for F in reps:
        by_s.setdefault(s_of(F), []).append(F)
    c2rows = {canon(F): r for F, r in S14.final_rows(c2dir)[1].items()}
    cat, hard, nodec = {}, {}, {}
    for s in STRATA:
        v = by_s[s]
        b = [F for F in v if not dec(F)]
        assert len(v) == REPS[s] and len(b) == NOROW[s], (s, len(v), len(b))
        cat[s] = dict(representatives=len(v), decided=len(v) - len(b), no_deciding_row=len(b))
        nodec[s] = b
        for F in b:
            if F in q3 or F in c2rows:
                q = q3.get(F); c = c2rows.get(F)
                hard[key(F)] = dict(s=s, q3=None if q is None else dict(status=q["status"], cpu_s=q["cpu_s"], patterns=q["patterns"], cap_reason=q["cap_reason"]),
                                    c2=None if c is None else dict(status=c["status"], reason=c.get("reason"), cpu_s=c.get("cpu_s"), patterns=c.get("patterns")))
    v1 = [tuple(F) for F in json.load(open(os.path.join(p17dir, "sets17", "E17_V1.json")))]
    g0 = [tuple(sorted(F)) for F in json.load(open(os.path.join(p16, "sets16", "E16_G0.json")))]
    v1rows = {canon(F): r for F, r in S14.final_rows(os.path.join(p17d, "E17_V1"))[1].items()}
    return dict(S16=S16, q3=q3, sR=sR, canon=canon, by_s=by_s, dec=dec, cat=cat, hard=hard, nodec=nodec, v1=v1, g0=g0,
                v1rows=v1rows, man17=man17, e17=e17, c2=c2, manf16=manf16)


def write_blocks(outd, blocks):
    os.makedirs(outd, exist_ok=True)
    files = {}
    for name, (sets, budget, seed) in blocks.items():
        p = os.path.join(outd, name + ".json")
        json.dump([list(F) for F in sets], open(p, "w"))
        files[name] = dict(sets=len(sets), sha256=sha(p), sets_sha256=sets_sha(sets), budget=budget, seed=seed)
    return files


def main_sets(p14d, p17d, p16, p17dir, c2dir, p20dir, outd):
    m20f = os.path.join(p20dir, "sets20", "manifest20.json")
    assert sha(m20f) == MAN20_SHA, "manifest20 differs from ledger 633"
    m20 = json.load(open(m20f))
    C = categories(p14d, p17d, p16, p17dir, c2dir)
    S16, q3, canon, by_s, sR = C["S16"], C["q3"], C["canon"], C["by_s"], C["sR"]
    s_of = lambda F: sum(sR[i] for i in F)
    for s in STRATA:                                       # equal to Phase 20's categories and known-hard sets
        assert {k: C["cat"][s][k] for k in C["cat"][s]} == m20["categories"][str(s)], ("categories differ from manifest20", s)
    hard20 = {k: v for k, v in m20["known_hard"].items() if v["s"] in STRATA}
    assert C["hard"] == hard20, "known-hard sets differ from manifest20"
    assert all(sum(1 for v in C["hard"].values() if v["s"] == s) == HARD[s] for s in STRATA)
    roles20 = m20["roles"]
    rh20 = {tuple(F) for v in m20["rehearsal"].values() if isinstance(v, list) and v and isinstance(v[0], list) for F in v}
    rh20 |= {tuple(m20["rehearsal"][k]) for k in ("e17t_longest", "tc42")}
    excl = {canon(F) for F in C["v1"]} | {canon(F) for F in C["g0"]} | {tuple(map(int, k.split(","))) for k in roles20} | rh20
    cred = lambda F, st: (S16.credited(q3, F) or {}).get("status") == st
    rng = random.Random(SEED)
    tc = []
    for s in STRATA:                                       # Section 3: E21_TC
        pool = [F for F in by_s[s] if cred(F, "UNSAT") and F not in excl]
        tc.append(rng.choice(pool))
    ctl = sorted(tuple(map(int, k.split(","))) for k, r in roles20.items() if r in ("G20_A_COST", "G20_A_RAND") and s_of(tuple(map(int, k.split(",")))) in STRATA)
    for s in STRATA:
        assert sum(1 for F in ctl if s_of(F) == s) == CTL[s], ("E21_CTL", s)
    v1all = sorted({canon(F) for F in C["v1"]})
    v1dec = [F for F in v1all if C["v1rows"].get(F, {}).get("status") == "ALL_REFUTED"]
    assert len(v1all) == V1_SETS and len(v1dec) == V1_DECIDED, (len(v1all), v1dec)
    assert all(cred(F, "ALL_REFUTED") for F in v1all), "a V1 set without a credited Q3 ALL_REFUTED row"
    ctl += v1all
    for s in STRATA:                                       # 2 of manifest20's G20_U sets per stratum (Section 3)
        gu = sorted(tuple(map(int, k.split(","))) for k, r in roles20.items() if r == "G20_U" and s_of(tuple(map(int, k.split(",")))) == s)
        assert len(gu) == 10, ("G20_U", s, len(gu))
        ctl += sorted(rng.sample(gu, G20U_CTL))
    hk = {tuple(map(int, k.split(","))): v["s"] for k, v in C["hard"].items()}
    H = []
    for s in sorted(STRATA, reverse=True):                 # descending s, random within s
        hs = sorted(F for F, t in hk.items() if t == s)
        rng.shuffle(hs)
        H += hs
    bulk = {s: [F for F in C["nodec"][s] if F not in hk] for s in STRATA}
    blocks = {"E21_TC": (tc, 138, BLOCK_SEED["E21_TC"]), "E21_CTL": (ctl, 137, BLOCK_SEED["E21_CTL"]), "E21_H": (H, 137, None),
              "E21_S42": (bulk[42], 137, BLOCK_SEED["E21_S42"]), "E21_S41": (bulk[41], 137, BLOCK_SEED["E21_S41"])}
    for s, n in ((40, SPLIT[40]), (39, SPLIT[39])):
        b = list(bulk[s])
        random.Random(BLOCK_SEED["E21_S%d" % s]).shuffle(b)
        for i in range(n):
            blocks["E21_S%d%s" % (s, "abcdef"[i])] = (b[i::n], 137, BLOCK_SEED["E21_S%d" % s])
    inblocks = set(tc) | set(ctl)                          # Section 9: credited sets outside every role and block
    r233, r234 = random.Random(BLOCK_SEED["E21_RH"]), random.Random(BLOCK_SEED["E21_RH_TC"])
    rh = [r233.choice([F for F in by_s[s] if cred(F, "ALL_REFUTED") and F not in excl and F not in inblocks]) for s in (40, 41)]   # s = 42 has none
    rh_tc = r234.choice([F for F in by_s[42] if cred(F, "UNSAT") and F not in excl and F not in inblocks])
    blocks["E21_RH"] = (rh, 137, BLOCK_SEED["E21_RH"])
    blocks["E21_RH_TC"] = ([rh_tc], 138, BLOCK_SEED["E21_RH_TC"])
    allb = [F for n, (v, b, sd) in blocks.items() if n not in ("E21_RH", "E21_RH_TC") for F in v]
    assert len(allb) == len(set(allb)), "a set is in two blocks"
    assert sum(len(blocks[n][0]) for n in blocks if n.startswith("E21_S")) + len(H) == sum(NOROW.values())
    assert all(not C["dec"](F) for n in blocks if n.startswith("E21_S") or n == "E21_H" for F in blocks[n][0])
    assert len(ctl) == 46 and all(C["dec"](F) for F in tc + ctl), "E21_CTL: 46 controls, each with a deciding row"
    files = write_blocks(outd, blocks)
    roles = {key(F): "TC" for F in tc}
    roles.update({key(F): ("V1_DECIDED" if F in v1dec else "V1_PILOT" if F in v1all else roles20[key(F)]) for F in ctl})
    roles.update({key(F): "H%d" % hk[F] for F in H})
    m = dict(seed=SEED, manifest20_sha256=MAN20_SHA, R_supports=sR, categories=C["cat"], known_hard=C["hard"], roles=roles,
             ctl_expected={key(F): S16.credited(q3, F)["status"] for F in ctl},
             pilot_v1=sorted(key(F) for F in v1all if F not in v1dec), rehearsal=dict(h=[list(F) for F in rh], tc=list(rh_tc)),
             files=files, order=["E21_TC", "E21_CTL", "E21_H", "E21_S42", "E21_S41", "E21_P20"] +
             ["E21_S40" + c for c in "abc"] + ["E21_S39" + c for c in "abcdef"])
    json.dump(m, open(os.path.join(outd, "manifest21.json"), "w"), indent=1)
    print(json.dumps(dict(files={k: v["sets"] for k, v in files.items()}, categories=C["cat"])))
    return 0


def main_p20(p20cores, p20dir, outd):
    """Section 7: Phase 20's second-solver time-outs (final rows of E20_CAL's H37/H38, E20_S37, E20_S38)."""
    m20f = os.path.join(p20dir, "sets20", "manifest20.json")
    assert sha(m20f) == MAN20_SHA, "manifest20 differs from ledger 633"
    m20 = json.load(open(m20f))
    sys.path.insert(0, p20cores)
    import summarize14 as S14
    take, other = [], {}
    for q in ("E20_CAL", "E20_S37", "E20_S38"):
        d = os.path.join(p20cores, q)
        if not glob.glob(os.path.join(d, "shard_*.jsonl")):
            continue
        for F, r in sorted(S14.final_rows(d)[1].items()):
            if q == "E20_CAL" and m20["roles"].get(key(F)) not in ("H37", "H38"):
                continue
            if r["status"] == "UNDECIDED":
                why = str(r.get("reason") or "")
                if why.startswith("second_solver_"):
                    take.append(tuple(F))
                else:
                    other.setdefault(why or "no_reason", []).append(key(F))
    files = write_blocks(outd, {"E21_P20": (take, 137, None)})
    json.dump(dict(manifest20_sha256=MAN20_SHA, files=files, other_undecided=other), open(os.path.join(outd, "manifest21_p20.json"), "w"), indent=1)
    print(json.dumps(dict(E21_P20=len(take), other={k: len(v) for k, v in other.items()})))
    return 0


if __name__ == "__main__":
    a = sys.argv
    if a[1] == "sets":
        sys.exit(main_sets(*a[2:9]))
    if a[1] == "p20":
        sys.exit(main_p20(*a[2:5]))
    sys.exit("usage: see the docstring")
