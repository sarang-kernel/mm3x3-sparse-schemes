"""make_sets17.py -- the set files of Phase 17 (PREREG_phase17.md Section 2), written once at the first start of
p17_driver.sh, after Phase 16's and Phase 14's drivers have ended.

Usage: python make_sets17.py P14D P16DIR OUTDIR
  P14D    the Phase 16 question folders (campaign/phase14_cores of the run tree)
  P16DIR  campaign/phase16_r6 (its sets16/manifest16.json, sets16/E16_T_all.json and q3snap.json.gz)
  OUTDIR  the folder for E17_V1.json, E17_V2.json, E17_T.json, E17_S27.json ... E17_S37.json and manifest17.json

Phase 16's rows are read per folder with summarize16.py's clean() and summarize14's final rows, in the order E16_T,
E16_XT, E16_S27 to E16_S37, E16_X.  Per orbit representative F of R's freed sextuples with removed support at most 37:
  - Phase 16's combined row is summarize16's (a later deciding row replaces a non-deciding one); if it decides F, or a
    credited Q3 row does, F is not run;
  - if a folder holding a row for F is unclean (clean except for HIT files counts as clean), F is listed under
    'unclean folder: <name>' and not run;
  - else F's finished row is its latest Phase 16 row whose status is not INTERRUPTED or ERROR (folder order); if it is
    UNDECIDED with a reason in REASONS, F goes to C17: to E17_T if F is in T_all, else to E17_S<s> by its removed
    support s; every other F is listed by the reason of its finished row (or of its combined row, or 'no row').
V1: the sets of E16_G0 whose finished row is UNDECIDED with a reason in REASONS (compared with Q3).  V2: the 10 rows of the
clean folders above with status ALL_REFUTED, cores, the second solver's UNSAT, no cap reason and a cegar time, whose time
after the cegar step (wall_s - cegar_s) is the largest below 3,600 s (compared with Phase 16).
The manifest also records, per block, whether its stratum (or T) can complete after the block (no undecided
representative outside C17), and the SHA-256 of every shard file of the E16_ folders (checked at every driver start and
by the report).  Exit 0; an exception exits 1.
"""
import glob, hashlib, json, os, sys
from itertools import combinations

HERE = os.path.dirname(os.path.abspath(__file__))
REASONS = ("second_solver_timeout", "cegar_time_limit_6000_s", "cegar_timeout_7200_s")
FOLDERS = ["E16_T", "E16_XT"] + [f"E16_S{s}" for s in range(27, 38)] + ["E16_X"]
UNFINISHED = ("INTERRUPTED", "ERROR")


def sets_sha(sets):
    return hashlib.sha256(json.dumps([tuple(F) for F in sets]).encode()).hexdigest()


def key(F):
    return ",".join(map(str, F))


def shard_digests(p14d):
    out = {}
    for f in sorted(glob.glob(os.path.join(p14d, "E16_*", "shard_*.jsonl"))):
        out[os.path.relpath(f, p14d).replace(os.sep, "/")] = hashlib.sha256(open(f, "rb").read()).hexdigest()
    return out


def main():
    p14d, p16, outd = sys.argv[1:4]
    sys.path.insert(0, p16)
    import summarize16 as S16
    import summarize14 as S14
    sys.path.insert(0, HERE)
    import summarize17 as S17
    manf = os.path.join(p16, "sets16", "manifest16.json")
    man, auts, sR, canon = S16.load_man(manf)
    q3, snapsha = S16.load_snap(os.path.join(p16, "q3snap.json.gz"))
    assert snapsha == man["q3_snapshot_sha256"], "Q3 snapshot differs from Phase 16's manifest"
    tall = {tuple(F) for F in json.load(open(os.path.join(p16, "sets16", "E16_T_all.json")))}
    s_of = lambda F: sum(sR[i] for i in F)
    comb, fin, where, folders, unclean = {}, {}, {}, {}, set()
    for name in FOLDERS:
        qdir = os.path.join(p14d, name)
        if not os.path.isdir(qdir):
            continue
        ok, S, by, info = S16.clean(qdir, man)
        good = bool(ok or info.get("clean_but_hit_files"))
        folders[name] = dict(clean=ok, clean_but_hit_files=info.get("clean_but_hit_files", False), rows=len(by))
        if not good:
            unclean.add(name)
        for F, r in by.items():
            c = canon(F)
            assert c == tuple(sorted(F)), (name, F)
            where.setdefault(c, []).append(name)
            if c not in comb or not S16.decided(comb[c][1]):
                comb[c] = (name, r)
            if r["status"] not in UNFINISHED:
                fin[c] = (name, r)
    reps = sorted({canon(F) for F in combinations(range(len(sR)), 6)})
    out = {"E17_T": []}
    out.update({f"E17_S{s}": [] for s in range(27, 38)})
    other, src, rsn, other_by_block = {}, {}, {}, {}
    for F in reps:
        s = s_of(F)
        if s > 37:
            continue
        if F in comb and S16.decided(comb[F][1]):
            continue
        if S16.credited(q3, F):
            continue
        blocks = (["E17_T"] if F in tall else []) + [f"E17_S{s}"]
        bad = [n for n in where.get(F, []) if n in unclean]
        if bad:
            why = "unclean folder: " + ",".join(bad)
        else:
            r = fin.get(F, comb.get(F, (None, None)))[1]
            why = S17.reason_of(r)
            if r is not None and r["status"] == "UNDECIDED" and why in REASONS:
                b = "E17_T" if F in tall else f"E17_S{s}"
                out[b].append(list(F)); src[key(F)] = fin[F][0]; rsn[key(F)] = why
                continue
        other.setdefault(why, []).append(list(F))
        for b in blocks:
            other_by_block[b] = other_by_block.get(b, 0) + 1
    g0 = os.path.join(p14d, "E16_G0")
    hdrs, byg, _ = S14.final_rows(g0)
    v1 = sorted([list(F) for F, r in byg.items() if r["status"] == "UNDECIDED" and r.get("reason") in REASONS])
    v1_rows = [dict(freed=F, reason=byg[tuple(F)]["reason"]) for F in v1]
    cand = []
    for name in FOLDERS:
        qdir = os.path.join(p14d, name)
        if not os.path.isdir(qdir) or name in unclean:
            continue
        hdrs, by, _ = S14.final_rows(qdir)
        for F, r in by.items():
            if r.get("cegar_s") is None or r.get("wall_s") is None:
                continue
            t = r["wall_s"] - r["cegar_s"]
            if (r["status"] == "ALL_REFUTED" and (r.get("cores") or 0) > 0 and r.get("xcheck_cores") == "UNSAT"
                    and r.get("cap_reason") is None and t < 3600):
                cand.append((t, tuple(sorted(F)), name))
    cand.sort(reverse=True)
    seen, v2 = set(), []
    for t, F, name in cand:
        if F not in seen:
            seen.add(F); v2.append((F, name, round(t, 1)))
        if len(v2) == 10:
            break
    out["E17_V1"] = v1
    out["E17_V2"] = [list(F) for F, _, _ in sorted(v2)]
    os.makedirs(outd, exist_ok=True)
    files = {}
    for name, sets in out.items():
        data = json.dumps(sets)
        open(os.path.join(outd, name + ".json"), "w").write(data)
        files[name] = dict(sets=len(sets), sha256=hashlib.sha256(data.encode()).hexdigest(), sets_sha256=sets_sha(sets))
    blocks = {b: dict(sets=len(out[b]), undecided_outside_c17=other_by_block.get(b, 0),
                      completable=other_by_block.get(b, 0) == 0) for b in ["E17_T"] + [f"E17_S{s}" for s in range(27, 38)]}
    m = dict(phase16_manifest_sha256=hashlib.sha256(open(manf, "rb").read()).hexdigest(), q3_snapshot_sha256=snapsha,
             reasons=list(REASONS), folders=folders, unclean_folders=sorted(unclean), files=files, blocks=blocks,
             c17_source_folder=src, c17_reason=rsn, v1_rows=v1_rows,
             v2_rows=[dict(freed=list(F), folder=name, time_after_cegar_s=t) for F, name, t in sorted(v2)],
             not_run_undecided={k: dict(sets=len(v), list=v) for k, v in sorted(other.items())},
             c17_sets=sum(len(out[b]) for b in blocks), phase16_shards=shard_digests(p14d),
             phase16_folder_rows={k: v["rows"] for k, v in folders.items()})
    json.dump(m, open(os.path.join(outd, "manifest17.json"), "w"), indent=1)
    print(json.dumps({k: v["sets"] for k, v in files.items()} | {"not_run_undecided": {k: len(v) for k, v in other.items()},
                                                                  "unclean_folders": sorted(unclean)}))


if __name__ == "__main__":
    main()
