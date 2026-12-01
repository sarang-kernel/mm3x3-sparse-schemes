"""summarize17.py -- reports of Phase 17 (PREREG_phase17.md, Section 6): closure of Phase 16's time-outs with raised limits.

Usage (P14D = campaign/phase14_cores, P17D = campaign/phase17_cores, P16DIR = campaign/phase16_r6 of the run tree,
MAN17 = campaign/phase17_closure/sets17/manifest17.json):
  python summarize17.py v2 P17D P14D P16DIR MAN17       V2 (E17_V2) against Phase 16's rows: a decided row must have Phase
                                                        16's status (pattern and core counts are reported, not compared).
                                                        Exit 0; 3 on a disagreement; 4 on a scheme of support <= 137; 2 if
                                                        the folder is unclean, a set has no row or fewer than V2_MIN_DECIDED
                                                        are decided.
  python summarize17.py v1 P17D P16DIR MAN17 [--partial]
                                                        V1 (E17_V1) against Q3 by G0's rule (same final status; where Q3's
                                                        row has no cap reason, no more patterns than Q3's).  Exit 3 on a
                                                        disagreement or a recorded second-solver disagreement, 4 on a scheme
                                                        of support <= 137, 2 if unclean, else 0; the class flags (second
                                                        solver: V1_MIN_SECOND decided and agreeing; cegar: V1_MIN_CEGAR; a
                                                        class with no V1 set is unchecked) are reported, a shortfall does
                                                        not fail.  --partial: the rows so far, while V1 runs (exit 4, 3 or
                                                        0; cleanliness is not judged).
  python summarize17.py pilot P17D MAN17 PILOTROWS      the pilot sets' E17_T rows against the pilot rows (decided rows: same
                                                        status; counts reported).  Exit 0, 3 (disagreement), 1 (not all run).
  python summarize17.py project P17D P16DIR MAN17 CAP_H W NAME
                                                        the gate of block NAME: its sets not yet run x the mean CPU per set of
                                                        the reference rows of their class, x 1.2, plus one wave (min(W, sets)
                                                        x the larger class mean), within CAP_H minus the CPU of the E17_
                                                        folders other than E17_V1 (whose own cap is reserved by the driver).
                                                        Exit 0 if it fits, 1 if not.
  python summarize17.py cleanq P17D NAME MAN17          as summarize16's cleanq, with Phase 17's header expectations.
  python summarize17.py interrupted P17D NAME           CPU of the INTERRUPTED and ERROR rows of a folder (all rows, not only
                                                        final ones), printed as JSON.
  python summarize17.py strata P14D P17D P16DIR MAN17 OUT
                                                        statements for T and every stratum from Q3's credited rows, Phase
                                                        16's rows (read by summarize16's rules) and Phase 17's C17 rows.
                                                        Exit 2 on SOLVED rows, HIT files or conflicting rows, 5 if a Phase 16
                                                        shard file differs from manifest17 or the limits of
                                                        ../phase17_cores/r14c.py differ from LIMITS, else 0.
  python summarize17.py regress P14D P16DIR OUT16 OUT17 with no Phase 17 row: summarize16's strata output and this script's,
                                                        compared field by field except the folders' live CPU (exit 0 if
                                                        equal, 1 if not).
Phase 17's folders are clean when summarize13 finds consistent headers, every shard and no conflicting duplicate, every
refuted row with cores has the second solver's UNSAT, there is no HIT file, and the header has scheme R, K 6, budget 137,
pattern cap 5,000, the set file's name and digest of MAN17 and the code SHA-256 of ../phase17_cores/controls.json
(P17_CONTROLS overrides the path, for the synthetic test only).  A Phase 17 row replaces Phase 16's combined row only for
a set of manifest17's C17 list whose combined Phase 16 row does not decide it; any other C17 row is a conflict.  V1 decides
how Phase 17 rows are used: until E17_V1 has a DONE file they give provisional statements, after a V1 failure (E17_V1's
FAILED file, or a failed evaluation) or after a recorded second-solver disagreement in any Phase 17 folder none.  The
programme rule is met only by closures of classes that V1 checked.
Every command exits 9 on an exception.
"""
import glob, hashlib, io, contextlib, json, os, re, sys
from itertools import combinations

HERE = os.path.dirname(os.path.abspath(__file__))
P16DIR_DEFAULT = os.path.join(HERE, "..", "phase16_r6")
REASONS = ("second_solver_timeout", "cegar_time_limit_6000_s", "cegar_timeout_7200_s")
RAISED = ("second_solver_timeout", "cegar_time_limit_42000_s", "cegar_timeout_43200_s")
SECOND, CEGAR = "second_solver", "cegar"
LIMITS = dict(XCORE_TIMEOUT=43200, CEGAR_TIME_LIMIT=42000, CERT_END=43000, CEGAR_TIMEOUT=43200)
OLD_LIMITS = dict(XCORE_TIMEOUT=3600, CEGAR_TIME_LIMIT=6000, CERT_END=7000, CEGAR_TIMEOUT=7200)
UNRAISED = dict(DECIDE_TIMEOUT=900, SET_DECIDE_BUDGET=14400, CERT_LIMIT=900, XCHECK_TIMEOUT=3600, PATTERN_CAP=5000)
V1_MIN_SECOND = 5                 # of V1's second-solver sets (all of them if fewer), decided and agreeing with Q3
V1_MIN_CEGAR = 2                  # of V1's cegar-class sets (all of them if fewer)
V2_MIN_DECIDED = 8                # of V2's sets (all of them if fewer)
FALLBACK_H = 28.0                 # per-set estimate without a reference row: 12 h cegar + 12 h second solver + 4 h decisions
CAP_H, CAP_MAX = 2500.0, 4000.0   # the phase cap and the registered ceiling of an amendment (as p17_driver.sh)
E17_C = ["E17_T"] + [f"E17_S{s}" for s in range(27, 38)]


def _paths(p16dir):
    for p in (os.path.join(p16dir, "..", "phase13_patterns"), os.path.join(p16dir, "..", "phase14_cores"),
              os.path.join(p16dir, "..", "phase15_lib"), p16dir):
        if p not in sys.path:
            sys.path.insert(0, p)


_paths(P16DIR_DEFAULT)
import summarize13 as S13
import summarize14 as S14
import summarize16 as S16

REFUTED = S16.REFUTED
decided, credited, load_man, load_snap = S16.decided, S16.credited, S16.load_man, S16.load_snap


def cls(reason):
    if reason == "second_solver_timeout":
        return SECOND
    if reason in ("cegar_time_limit_6000_s", "cegar_timeout_7200_s"):
        return CEGAR
    raise ValueError("not a Phase 17 reason: %r" % (reason,))


def reason_of(r):
    """A row's undecided reason: its reason field, else its status, with pattern-level reasons for a row whose patterns
    reached a decision limit (DECIDE_TIMEOUT, SET_DECIDE_BUDGET)."""
    if r is None:
        return "no row"
    if r["status"] == "UNDECIDED" and r.get("reason"):
        return r["reason"]
    if r["status"] == "UNDECIDED":
        rs = sorted({p.get("reason") or "?" for p in r.get("detail", []) if p.get("verdict") == "undecided"})
        return "patterns_undecided:" + ",".join(rs)
    if r["status"] == "NOT_EXHAUSTED":
        return "NOT_EXHAUSTED:" + str(r.get("cap_reason"))
    return r["status"]


def label17(r):
    """The label of a set whose current row is a Phase 17 row that does not decide it."""
    if r["status"] in ("INTERRUPTED", "ERROR"):
        return "interrupted or errored in Phase 17, not at a limit (%s)" % r["status"]
    why = reason_of(r)
    return why + (" (at the raised limits)" if why in RAISED else " (Phase 17 row)")


def load17(manf):
    return json.load(open(manf))


def controls17():
    return json.load(open(os.environ.get("P17_CONTROLS") or os.path.join(HERE, "..", "phase17_cores", "controls.json")))["code_sha256"]


def clean17(qdir, man17):
    name = os.path.basename(qdir)
    S = S13.summarize(qdir)
    hdrs, by, _ = S14.final_rows(qdir)
    hp = S["params"] or {}
    code = controls17()
    fset = man17["files"].get(name)
    hdr_ok = bool(fset) and (hp.get("scheme") == "R" and hp.get("K") == 6 and hp.get("budget") == 137 and hp.get("cap") == 5000
                             and hp.get("code_sha256") == code and hp.get("sets_file") == name + ".json"
                             and hp.get("sets_sha256") == fset.get("sets_sha256"))
    no_x = sum(1 for r in by.values() if r["status"] in REFUTED and (r.get("cores") or 0) > 0 and r.get("xcheck_cores") != "UNSAT")
    ok_nohit = (bool(hp) and hdr_ok and S["headers_consistent"] and S["shards_with_header"] == list(range(hp.get("nshards", 0)))
                and not S["conflicting_duplicates"] and no_x == 0)
    ok = ok_nohit and not S["hit_files"]
    return ok, S, by, dict(header_ok=hdr_ok, code_sha256=code, rows_with_cores_without_xcheck_unsat=no_x,
                           clean_but_hit_files=ok_nohit and not ok)


def hits_of(r):
    if r["status"] != "SOLVED":
        return []
    return [dict(freed=list(r["freed"]), kind=k, support=s) for k, s, v in S16.solved_kinds(r) if v and s <= 137]


def time_after_cegar(r):
    return round((r.get("wall_s") or 0) - (r.get("cegar_s") or 0), 1) if r.get("cegar_s") is not None else None


def quiet(f, *a):
    with contextlib.redirect_stdout(io.StringIO()) as b:
        rc = f(*a)
    return rc, b.getvalue()


def second_disagrees(qdir):
    """True if a shard file of the folder records a second-solver disagreement."""
    for f in glob.glob(os.path.join(qdir, "shard_*.jsonl")):
        with open(f, errors="replace") as h:
            if any('"second solver disagrees' in l for l in h):
                return True
    return False


def v1(p17d, p16dir, manf, partial=False):
    m = load17(manf)
    man16, auts, sR, canon = load_man(os.path.join(p16dir, "sets16", "manifest16.json"))
    q3, sha = load_snap(os.path.join(p16dir, "q3snap.json.gz"))
    assert sha == m["q3_snapshot_sha256"], "Q3 snapshot differs from manifest17"
    sets = [tuple(F) for F in json.load(open(os.path.join(os.path.dirname(manf), "E17_V1.json")))]
    rsn = {tuple(x["freed"]): x["reason"] for x in m["v1_rows"]}
    if partial and not os.path.isdir(os.path.join(p17d, "E17_V1")):
        print(json.dumps(dict(qdir="E17_V1", partial=True, rows=0)))
        return 0
    ok, S, by, info = clean17(os.path.join(p17d, "E17_V1"), m)
    res = dict(qdir="E17_V1", clean=ok, **info, rows=len(by), sets=len(sets), missing=[list(F) for F in sets if F not in by],
               agree={SECOND: 0, CEGAR: 0}, decided={SECOND: 0, CEGAR: 0}, total={SECOND: 0, CEGAR: 0}, disagree=[], hits=[],
               rows_table=[])
    for F in sets:
        c = cls(rsn[F]); res["total"][c] += 1
        r = by.get(F)
        if r is None:
            continue
        res["hits"] += hits_of(r)
        q = credited(q3, canon(F))
        res["rows_table"].append(dict(freed=list(F), phase16_reason=rsn[F], status=r["status"], reason=None if decided(r) else reason_of(r),
                                      patterns=r.get("patterns"), cores=r.get("cores"), q3_status=(q or {}).get("status"),
                                      q3_patterns=(q or {}).get("patterns"), time_after_cegar_s=time_after_cegar(r),
                                      cpu_h=round((r.get("cpu_s") or 0) / 3600, 2)))
        if not decided(r):
            continue
        res["decided"][c] += 1
        if q is None:
            continue
        more = q.get("cap_reason") is None and r.get("patterns") is not None and q.get("patterns") is not None and r["patterns"] > q["patterns"]
        if r["status"] != q["status"] or more:
            res["disagree"].append(dict(freed=list(F), new=r["status"], q3=q["status"], patterns_new=r.get("patterns"), patterns_q3=q.get("patterns")))
        else:
            res["agree"][c] += 1
    res["second_class_checked"] = res["total"][SECOND] >= 1 and res["agree"][SECOND] >= min(V1_MIN_SECOND, res["total"][SECOND])
    res["cegar_class_checked"] = res["total"][CEGAR] >= 1 and res["agree"][CEGAR] >= min(V1_MIN_CEGAR, res["total"][CEGAR])
    res["second_solver_disagrees"] = second_disagrees(os.path.join(p17d, "E17_V1"))
    res["partial"] = partial
    res["passed"] = ok and not res["disagree"] and not res["hits"] and not res["second_solver_disagrees"]
    print(json.dumps(res))
    if res["hits"]:
        return 4
    if res["disagree"] or res["second_solver_disagrees"]:
        return 3
    if partial:
        return 0
    return 0 if ok else 2


def v2(p17d, p14d, p16dir, manf):
    m = load17(manf)
    sets = [tuple(F) for F in json.load(open(os.path.join(os.path.dirname(manf), "E17_V2.json")))]
    src = {tuple(x["freed"]): x["folder"] for x in m["v2_rows"]}
    ok, S, by, info = clean17(os.path.join(p17d, "E17_V2"), m)
    res = dict(qdir="E17_V2", clean=ok, **info, rows=len(by), sets=len(sets), missing=[list(F) for F in sets if F not in by],
               decided=0, agree_status=0, equal_counts=0, disagree=[], hits=[], rows_table=[])
    cache = {}
    for F in sets:
        r = by.get(F)
        if r is None:
            continue
        res["hits"] += hits_of(r)
        name = src[F]
        if name not in cache:
            cache[name] = S14.final_rows(os.path.join(p14d, name))[1]
        p = cache[name][F]
        eq = r.get("patterns") == p.get("patterns") and r.get("cores") == p.get("cores")
        res["rows_table"].append(dict(freed=list(F), folder=name, status=r["status"], status16=p["status"], patterns=r.get("patterns"),
                                      patterns16=p.get("patterns"), cores=r.get("cores"), cores16=p.get("cores"),
                                      time_after_cegar_s=time_after_cegar(r), time_after_cegar16_s=time_after_cegar(p),
                                      cpu_h=round((r.get("cpu_s") or 0) / 3600, 2)))
        if not decided(r):
            continue
        res["decided"] += 1
        if r["status"] != p["status"]:
            res["disagree"].append(dict(freed=list(F), new=r["status"], p16=p["status"], equal_counts=eq))
        else:
            res["agree_status"] += 1; res["equal_counts"] += eq
    res["passed"] = not res["disagree"] and not res["hits"] and ok and not res["missing"] and res["decided"] >= min(V2_MIN_DECIDED, len(sets))
    print(json.dumps(res))
    if res["hits"]:
        return 4
    if res["disagree"]:
        return 3
    return 0 if res["passed"] else 2


def pilot(p17d, manf, pilotf):
    rows = [json.loads(l) for l in open(pilotf) if l.strip()]
    prow = {tuple(sorted(r["freed"])): r for r in rows if not r.get("header")}
    hdrs, by, _ = S14.final_rows(os.path.join(p17d, "E17_T"))
    res = dict(pilot_sets=len(prow), run=0, decided=0, agree_status=0, equal_counts=0, disagree=[], rows_table=[])
    for F, p in sorted(prow.items()):
        r = by.get(F)
        if r is None:
            continue
        res["run"] += 1
        eq = r.get("patterns") == p.get("patterns") and r.get("cores") == p.get("cores")
        res["rows_table"].append(dict(freed=list(F), status=r["status"], pilot_status=p["status"], patterns=r.get("patterns"),
                                      pilot_patterns=p.get("patterns"), cores=r.get("cores"), pilot_cores=p.get("cores"),
                                      time_after_cegar_s=time_after_cegar(r), pilot_time_after_cegar_s=time_after_cegar(p)))
        if decided(r) and decided(p):
            res["decided"] += 1
            if r["status"] != p["status"]:
                res["disagree"].append(dict(freed=list(F), new=r["status"], pilot=p["status"]))
            else:
                res["agree_status"] += 1; res["equal_counts"] += eq
    print(json.dumps(res))
    if res["disagree"]:
        return 3
    return 0 if res["run"] == len(prow) else 1


def cpu_h_of(p17d, names):
    return sum(json.load(open(f))["cpu_s"] for n in names for f in glob.glob(os.path.join(p17d, n, "cpu_*.json"))) / 3600


def e17_names(p17d):
    return sorted(os.path.basename(d) for d in glob.glob(os.path.join(p17d, "E17_*")) if os.path.isdir(d))


def project(p17d, p16dir, manf, cap_h, w, name):
    """Gate of a C17 block.  Per set, the estimate is the mean CPU of the reference rows of its class (second solver or
    cegar): the three pilot rows (second solver), E17_V1's finished rows of each class, and the finished rows of the C17
    folders run so far other than this block's (E17_V2's rows are not used: by selection they finished under the old
    limits); a class without a reference row uses FALLBACK_H.  While a class has no C17 reference row its mean is at
    least the pilot rows' mean (second solver) or FALLBACK_H (cegar).  The block's sets with a final row other than
    INTERRUPTED or ERROR are not counted.  It fits if the CPU of the E17_ folders other than E17_V1, plus 1.2 x the
    projection, plus one wave (min(w, sets) x the larger class mean) is at most cap_h."""
    m = load17(manf)
    rsn = {tuple(map(int, k.split(","))): v for k, v in m["c17_reason"].items()}
    v1r = {tuple(x["freed"]): x["reason"] for x in m["v1_rows"]}
    ref = {SECOND: [], CEGAR: []}
    nc17 = {SECOND: 0, CEGAR: 0}
    for l in open(os.path.join(HERE, "pilot", "E17_P_rows.jsonl")):
        r = json.loads(l)
        if not r.get("header"):
            ref[SECOND].append(r.get("cpu_s") or 0)
    pilot_mean = sum(ref[SECOND]) / len(ref[SECOND]) / 3600 if ref[SECOND] else FALLBACK_H
    fin = lambda r: r["status"] not in ("INTERRUPTED", "ERROR")
    if os.path.isdir(os.path.join(p17d, "E17_V1")):
        for F, r in S14.final_rows(os.path.join(p17d, "E17_V1"))[1].items():
            if fin(r) and F in v1r:
                ref[cls(v1r[F])].append(r.get("cpu_s") or 0)
    for other in E17_C:
        if other == name or not os.path.isdir(os.path.join(p17d, other)):
            continue
        for F, r in S14.final_rows(os.path.join(p17d, other))[1].items():
            if fin(r) and F in rsn:
                ref[cls(rsn[F])].append(r.get("cpu_s") or 0); nc17[cls(rsn[F])] += 1
    mean = {c: (sum(v) / len(v) / 3600 if v else FALLBACK_H) for c, v in ref.items()}
    floor = {SECOND: pilot_mean, CEGAR: FALLBACK_H}
    mean = {c: (max(v, floor[c]) if nc17[c] == 0 else v) for c, v in mean.items()}
    todo = [tuple(F) for F in json.load(open(os.path.join(os.path.dirname(manf), name + ".json")))]
    qdir = os.path.join(p17d, name)
    if os.path.isdir(qdir):
        by = S14.final_rows(qdir)[1]
        todo = [F for F in todo if F not in by or not fin(by[F])]
    n = {c: sum(1 for F in todo if cls(rsn[F]) == c) for c in (SECOND, CEGAR)}
    proj = sum(n[c] * mean[c] for c in n)
    wave = min(w, len(todo)) * max(mean[c] for c in n if n[c]) if todo else 0.0
    used = cpu_h_of(p17d, [x for x in e17_names(p17d) if x != "E17_V1"])
    fits = used + 1.2 * proj + wave <= cap_h
    print(json.dumps(dict(question=name, sets=len(todo), sets_by_class=n, mean_cpu_h={c: round(v, 2) for c, v in mean.items()},
                          reference_rows={c: len(v) for c, v in ref.items()}, reference_rows_c17=nc17, projection_h=round(proj, 1), wave_h=round(wave, 1),
                          used_h_without_V1=round(used, 1), cap_h=cap_h, fits=fits)))
    return 0 if fits else 1


def cleanq(p17d, name, manf):
    m = load17(manf)
    ok, S, by, info = clean17(os.path.join(p17d, name), m)
    print(json.dumps(dict(qdir=name, clean=ok, **info, missing=S["missing_count"], status=S["all"]["status"])))
    if not info["header_ok"]:
        return 4
    if not (ok or info["clean_but_hit_files"]):
        return 2
    if S["missing_count"]:
        return 3
    return 6 if info["clean_but_hit_files"] else 0


def interrupted(p17d, name):
    """CPU of every INTERRUPTED or ERROR row of a folder (all attempts), from its shard files."""
    tot, n = 0.0, 0
    for f in glob.glob(os.path.join(p17d, name, "shard_*.jsonl")):
        for l in open(f):
            try:
                r = json.loads(l)
            except ValueError:
                continue
            if not r.get("header") and r.get("status") in ("INTERRUPTED", "ERROR"):
                tot += r.get("cpu_s") or 0; n += 1
    print(json.dumps(dict(qdir=name, rows=n, cpu_h=round(tot / 3600, 2))))
    return 0


def combine(p14d, p17d, man16, man17, canon, use17=True):
    """Phase 16's rows by summarize16's rules (folder order, a later deciding row replacing a non-deciding one), then
    Phase 17's C17 rows: a C17 row replaces the combined Phase 16 row of a set in manifest17's C17 list that the
    Phase 16 row does not decide; any other C17 row is a conflict."""
    names = ["E16_T", "E16_XT"] + [f"E16_S{s}" for s in range(27, 38)] + ["E16_X"]
    new, folders, hits, solved, conflicts, replaced = {}, {}, [], [], [], []
    for name in names:
        qdir = os.path.join(p14d, name)
        if not os.path.isdir(qdir):
            continue
        ok, S, by, info = S16.clean(qdir, man16)
        folders[name] = dict(clean=ok, **info, rows=len(by), status=S["all"]["status"], cpu_h=S["cpu_h_shards"], hit_files=S["hit_files"])
        hits += [name + "/" + h for h in S["hit_files"]]
        for F, r in by.items():
            c = canon(F)
            assert c == tuple(sorted(F)), ("freed set of a T, stratum or X folder is not a representative", F)
            if r["status"] == "SOLVED":
                solved.append(dict(qdir=name, freed=list(F)))
            if c in new and decided(r) and decided(new[c][1]) and (r["status"] == "SOLVED") != (new[c][1]["status"] == "SOLVED"):
                conflicts.append(dict(freed=list(F), rows=[new[c][0], name]))
            if c not in new or not decided(new[c][1]):
                new[c] = (name, r)
    listed = set(man17["c17_reason"]) if man17 is not None else set()
    for name in (E17_C if man17 is not None else []):           # read for SOLVED rows and HIT files even when not used
        qdir = os.path.join(p17d, name)
        if not os.path.isdir(qdir) or not glob.glob(os.path.join(qdir, "shard_*.jsonl")):
            continue                                             # a block not started (at most a STOP file)
        ok, S, by, info = clean17(qdir, man17)
        folders[name] = dict(clean=ok, **info, rows=len(by), status=S["all"]["status"], cpu_h=S["cpu_h_shards"], hit_files=S["hit_files"],
                             rows_used=use17)
        hits += [name + "/" + h for h in S["hit_files"]]
        for F, r in by.items():
            c = canon(F)
            assert c == tuple(sorted(F)), ("freed set of a C17 folder is not a representative", F)
            if r["status"] == "SOLVED":
                solved.append(dict(qdir=name, freed=list(F)))
            if not use17:
                continue
            old = new.get(c)
            if ",".join(map(str, c)) not in listed or (old is not None and decided(old[1])):
                conflicts.append(dict(freed=list(F), rows=[old[0] if old else None, name],
                                      note="C17 row for a set that is not in manifest17's list or that Phase 16 decided"))
                continue
            replaced.append(dict(freed=list(F), phase16=old[0] if old else None, phase16_reason=man17["c17_reason"][",".join(map(str, c))],
                                 phase17=name, status=r["status"]))
            new[c] = (name, r)
    return new, folders, hits, solved, conflicts, replaced


def cap_record(f=None):
    """The phase cap in force: CAP_H, or the amendment in cap17_amendment ('<cap> ledger=<entry>', CAP_H <= cap <= CAP_MAX),
    with the file's content and SHA-256 (the driver halts at its start on a malformed amendment)."""
    f = f or os.path.join(HERE, "cap17_amendment")
    if not os.path.isfile(f):
        return dict(cap_in_force_h=CAP_H, cap_amendment=None)
    b = open(f, "rb").read()
    t = b.decode("utf-8", "replace")
    m = re.fullmatch(r"([0-9]+(?:\.[0-9]+)?) (ledger=[A-Za-z0-9._-]+)\n?", t)
    ok = bool(m) and CAP_H <= float(m.group(1)) <= CAP_MAX
    return dict(cap_in_force_h=float(m.group(1)) if ok else None,
                cap_amendment=dict(content=t[:200], sha256=hashlib.sha256(b).hexdigest(), valid=ok))


def r14c_limits(p17d):
    t = open(os.path.join(p17d, "r14c.py"), encoding="utf-8").read()
    return {k: int(re.search(r"^%s = (\d+) " % k, t, re.M).group(1)) for k in LIMITS}


def v_state(p17d, p14d, p16dir, manf):
    """{part: (state, result)} for V1 and V2.  V1: 'none' if manifest17 lists no V1 set; 'failed' if E17_V1 has a FAILED
    file (written by the driver on a validation failure: a disagreement with Q3, a recorded second-solver disagreement, a
    hit or an unclean folder, also among the rows so far); 'pending' until E17_V1 has a DONE file; then 'passed' or
    'failed' by the evaluation.  V2: 'pending' until DONE, then 'passed' or 'failed'.  An exception of an evaluation (an
    operational error) gives 'pending' with the exception text, so statements stay provisional or unused."""
    out = {}
    for part in ("v1", "v2"):
        q = os.path.join(p17d, "E17_V1" if part == "v1" else "E17_V2")
        if part == "v1" and load17(manf)["files"]["E17_V1"]["sets"] == 0:
            out[part] = ("none", None)
            continue
        if part == "v1" and os.path.isfile(os.path.join(q, "FAILED")):
            out[part] = ("failed", dict(failed_file=open(os.path.join(q, "FAILED"), errors="replace").read()[:2000]))
            continue
        if not os.path.isfile(os.path.join(q, "DONE")):
            out[part] = ("pending", None)
            continue
        try:
            rc, txt = quiet(v1, p17d, p16dir, manf) if part == "v1" else quiet(v2, p17d, p14d, p16dir, manf)
        except Exception as e:
            out[part] = ("pending", dict(evaluation_error=repr(e)[:500]))
            continue
        out[part] = ("passed" if rc == 0 else "failed", json.loads(txt))
    return out


def strata(p14d, p17d, p16dir, manf, outp, with17=True):
    man17 = load17(manf) if with17 else None
    manf16 = os.path.join(p16dir, "sets16", "manifest16.json")
    q3, snapsha = load_snap(os.path.join(p16dir, "q3snap.json.gz"))
    man16, auts, sR, canon = load_man(manf16)
    assert snapsha == man16["q3_snapshot_sha256"], "snapshot digest differs from the manifest"
    reps = sorted({canon(F) for F in combinations(range(len(sR)), 6)})
    s_of = lambda F: sum(sR[i] for i in F)
    errors, vs, use17, code17, sd17, unused_why = [], {}, False, "", [], None
    if man17 is not None:
        assert snapsha == man17["q3_snapshot_sha256"], "snapshot digest differs from manifest17"
        for rel, h in man17["phase16_shards"].items():
            f = os.path.join(p14d, *rel.split("/"))
            if not os.path.isfile(f) or hashlib.sha256(open(f, "rb").read()).hexdigest() != h:
                errors.append("Phase 16 shard file differs from manifest17: " + rel)
        for f in sorted(glob.glob(os.path.join(p14d, "E16_*", "shard_*.jsonl"))):
            rel = os.path.relpath(f, p14d).replace(os.sep, "/")
            if rel not in man17["phase16_shards"]:
                errors.append("Phase 16 shard file not in manifest17: " + rel)
        if r14c_limits(p17d) != LIMITS:
            errors.append("limits of phase17_cores/r14c.py differ from LIMITS")
        vs = v_state(p17d, p14d, p16dir, manf)
        sd17 = [n for n in e17_names(p17d) if second_disagrees(os.path.join(p17d, n))]
        use17 = vs["v1"][0] != "failed" and vs["v2"][0] == "passed" and not sd17
        unused_why = ("a second-solver disagreement in Phase 17 (" + ", ".join(sd17) + ")" if sd17 else
                      "V1 failed" if vs["v1"][0] == "failed" else "V2 not passed" if vs["v2"][0] != "passed" else None)
        code17 = controls17()
    new, folders, hits, solved, conflicts, replaced = combine(p14d, p17d, man16, man17, canon, use17)
    cset = {tuple(sorted(x["freed"])) for x in conflicts}
    v1res = vs.get("v1", (None, None))[1] or {}
    unchecked = set()
    if man17 is not None and vs["v1"][0] == "passed":
        if not v1res.get("second_class_checked"):
            unchecked.add(SECOND)
        if not v1res.get("cegar_class_checked"):
            unchecked.add(CEGAR)
    if man17 is not None and vs["v1"][0] == "none":
        unchecked = {SECOND, CEGAR}
    provisional = man17 is not None and use17 and vs["v1"][0] == "pending"
    listed = set(man17["c17_reason"]) if man17 is not None else set()
    nr = {}                                                      # sets listed by manifest17 as not run, by reason
    if man17 is not None:
        for k, v in man17.get("not_run_undecided", {}).items():
            nr.update({tuple(F): k for F in v["list"]})
    rows17 = set()                                               # sets with a row in a C17 folder, used or not
    if man17 is not None:
        for name in E17_C:
            if glob.glob(os.path.join(p17d, name, "shard_*.jsonl")):
                rows17 |= {canon(F) for F in S14.final_rows(os.path.join(p17d, name))[1]}

    def decide(group):
        src = {"q3": 0, "p16": 0, "p17": 0, "none": 0}; st = {}; refuted_rows = []; used = set(); closed = []; why_list = {}
        for F in group:
            if F in cset:
                src["none"] += 1; st["conflict"] = st.get("conflict", 0) + 1; continue
            if F in new and decided(new[F][1]):
                name, r = new[F]; used.add(name)
                if name.startswith("E17_"):
                    src["p17"] += 1; closed.append(F)
                else:
                    src["p16"] += 1
            elif credited(q3, F):
                r = q3[F]; src["q3"] += 1
            else:
                src["none"] += 1; st["undecided"] = st.get("undecided", 0) + 1
                k16 = "undecided: " + ((new[F][1].get("reason") or new[F][1]["status"]) if F in new else "no row in this phase")
                st[k16] = st.get(k16, 0) + 1                             # as summarize16's status keys
                if F in new and new[F][0].startswith("E17_"):
                    why = "undecided: " + label17(new[F][1])
                elif ",".join(map(str, F)) in listed:
                    why = "undecided: " + man17["c17_reason"][",".join(map(str, F))] + (
                        f" (Phase 17 rows not used: {unused_why})" if (F in rows17 and not use17) else " (not run in Phase 17)")
                elif F in nr:
                    why = "undecided: " + nr[F]                          # the manifest's reason (as listed at the first start)
                else:
                    why = "undecided: " + (reason_of(new[F][1]) if F in new else "no row in this phase")
                why_list.setdefault(why, []).append(list(F))
                continue
            st[r["status"]] = st.get(r["status"], 0) + 1
            if r["status"] == "ALL_REFUTED":
                refuted_rows.append(r)
        complete = (src["none"] == 0 and set(st) <= set(REFUTED) and all(folders[u]["clean"] for u in used))
        fc, covers = S13.field_class(refuted_rows)
        return src, st, sorted(used), complete, fc, sorted(closed), why_list

    def no_check(closed):
        return {c: sum(1 for F in closed if cls(man17["c17_reason"][",".join(map(str, F))]) == c) for c in sorted(unchecked)}

    def stmt(where, fc, src, closed):
        scope = "over every field" if fc == "every field" else f"(field class: {fc})"
        t = (f"no scheme of rank at most 23 (freed products may vanish) and support at most 137 {scope} keeps exactly the supports of "
             f"the 17 products of R outside any freed sextuple {where} (uncertified UNSAT answers of one solver with the second-solver "
             f"checks of PREREG_phase16.md Section 3; {src['q3']} of the representatives rest on Phase 13 Q3's rows and instrument, "
             f"{src['p16']} on Phase 16's rows and {src['p17']} on Phase 17's rows")
        if src["p17"]:
            lim = ", ".join(f"{k} {v}" for k, v in LIMITS.items())
            t += (f", obtained with the limits raised to {lim} s (code SHA-256 {code17[:16]}..., list digest "
                  f"{hashlib.sha256(json.dumps([list(F) for F in closed]).encode()).hexdigest()[:16]}...)")
            nc = {c: v for c, v in no_check(closed).items() if v}
            if nc:
                t += "; closed without an agreement check of their class in V1: " + ", ".join(f"{v} {c.replace('_', '-')}-class sets" for c, v in nc.items())
        t += ")"
        return ("PROVISIONAL (V1 pending): " + t) if (provisional and src["p17"]) else t

    out = {"T": {}, "strata": {}, "folders": folders, "solved_rows": solved, "hit_files": hits, "conflicts": conflicts,
           "q3_snapshot_sha256": snapsha}
    if man17 is not None:
        out["phase17"] = dict(limits=LIMITS, old_limits=OLD_LIMITS, unraised_limits=UNRAISED, code_sha256=code17,
                              manifest17_sha256=hashlib.sha256(open(manf, "rb").read()).hexdigest(), errors=errors,
                              v1_state=vs["v1"][0], v2_state=vs["v2"][0], phase17_rows_used=use17, rows_unused_reason=unused_why,
                              second_solver_disagreements_in=sd17, provisional=provisional,
                              v1_second_class_checked=v1res.get("second_class_checked"), v1_cegar_class_checked=v1res.get("cegar_class_checked"),
                              replaced=len(replaced), closed_table=[], undecided_table=[], **cap_record(),
                              interrupted_cpu_h={n: json.loads(quiet(interrupted, p17d, n)[1])["cpu_h"] for n in e17_names(p17d)})
    T_all = [tuple(F) for F in json.load(open(os.path.join(p16dir, "sets16", "E16_T_all.json")))]

    def entry(group, where):
        src, st, used, complete, fc, closed, why_list = decide(group)
        e = dict(representatives=sum(src.values()), source=src, status=st, folders=used, complete=complete,
                 field_class=fc if complete else None, statement=stmt(where, fc, src, closed) if complete else None)
        if man17 is not None:
            e["closed_by_phase17"] = len(closed)
            e["closed_list_sha256"] = hashlib.sha256(json.dumps([list(F) for F in closed]).encode()).hexdigest()
            e["closed_without_class_check"] = no_check(closed)
            e["unchecked_classes"] = sorted(c for c, v in e["closed_without_class_check"].items() if v)
            e["provisional"] = bool(provisional and closed)
            e["undecided_by_reason"] = {k: dict(sets=len(v), list=v) for k, v in sorted(why_list.items())}
        return e
    out["T"] = entry(T_all, "whose orbit contains a sextuple containing one of the seven replaced sets")
    for s in range(min(map(s_of, reps)), max(map(s_of, reps)) + 1):
        out["strata"][s] = entry([F for F in reps if s_of(F) == s], f"whose supports in R sum to {s}")
    out["complete_strata"] = [s for s, v in out["strata"].items() if v["complete"]]
    if man17 is not None:
        for x in replaced:
            F = tuple(x["freed"]); r = new[F][1]
            row = dict(freed=list(F), s=s_of(F), folder=x["phase17"], phase16_reason=x["phase16_reason"], status=r["status"],
                       patterns=r.get("patterns"), cores=r.get("cores"), time_after_cegar_s=time_after_cegar(r),
                       cpu_h=round((r.get("cpu_s") or 0) / 3600, 2))
            out["phase17"]["closed_table" if decided(r) else "undecided_table"].append(row if decided(r) else dict(row, label=label17(r)))
        out["complete_strata_provisional"] = [s for s, v in out["strata"].items() if v["complete"] and v.get("provisional")]
        T_ok = out["T"]["complete"]; S_ok = all(out["strata"][s]["complete"] for s in range(30, 37))
        rule_entries = [out["T"]] + [out["strata"][s] for s in range(30, 37)]
        nuc = {c: sum(e["closed_without_class_check"].get(c, 0) for e in rule_entries) for c in sorted(unchecked)}
        out["phase17"]["programme_rule"] = dict(v1_passed=vs["v1"][0] == "passed", v2_passed=vs["v2"][0] == "passed",
                                                T_complete=T_ok, strata_30_36_complete=S_ok, no_hit=not (solved or hits),
                                                provisional=provisional, unchecked_classes=sorted(unchecked),
                                                closures_of_unchecked_class_used=nuc,
                                                met=(vs["v1"][0] == "passed" and vs["v2"][0] == "passed" and T_ok and S_ok
                                                     and not (solved or hits or conflicts) and not any(nuc.values()) and not sd17))
    json.dump(out, open(outp, "w"), indent=1)
    print(json.dumps({"T_complete": out["T"]["complete"], "complete_strata": out["complete_strata"], "solved_rows": len(solved),
                      "hit_files": len(hits), "conflicts": len(conflicts), "folders": {k: v["clean"] for k, v in folders.items()},
                      **({"replaced": len(replaced), "v1": vs["v1"][0], "v2": vs["v2"][0], "errors": errors} if man17 is not None else {})}))
    if errors:
        return 5
    return 2 if (solved or hits or conflicts) else 0


def regress(p14d, p16dir, out16, out17):
    """summarize16 strata and this script's strata (without Phase 17's manifest, so with no Phase 17 row) on the same
    folders; the common fields are compared (for statements only whether there is one: the wording names its sources), the
    folders' CPU (live while a question runs) left out."""
    quiet(S16.strata, p14d, os.path.join(p16dir, "q3snap.json.gz"), os.path.join(p16dir, "sets16", "manifest16.json"), out16)
    quiet(strata, p14d, None, p16dir, None, out17, False)
    a, b = json.load(open(out16)), json.load(open(out17))
    diffs = []

    def g(e, src_map):
        src = dict(e["source"])
        if src_map:
            src = {"q3": src["q3"], "new": src["p16"] + src["p17"], "none": src["none"]}
        return dict(representatives=e["representatives"], source=src, status=e["status"], folders=e["folders"], complete=e["complete"],
                    field_class=e["field_class"], has_statement=e["statement"] is not None)
    if g(a["T"], False) != g(b["T"], True):
        diffs.append("T")
    for s in a["strata"]:
        if g(a["strata"][s], False) != g(b["strata"][s], True):
            diffs.append(s)
    nocpu = lambda d: {k: {x: y for x, y in v.items() if x != "cpu_h"} for k, v in d.items()}
    if nocpu(a["folders"]) != nocpu(b["folders"]):
        diffs.append("folders")
    for k in ("solved_rows", "hit_files", "conflicts", "q3_snapshot_sha256", "complete_strata"):
        if a[k] != b[k]:
            diffs.append(k)
    print(json.dumps(dict(equal=not diffs, differences=diffs, strata=len(a["strata"]))))
    return 0 if not diffs else 1


if __name__ == "__main__":
    c = sys.argv[1]
    try:
        if c == "v1":
            if len(sys.argv) not in (5, 6) or (len(sys.argv) == 6 and sys.argv[5] != "--partial"):
                sys.exit("usage: summarize17.py v1 P17D P16DIR MAN17 [--partial]")
            sys.exit(v1(sys.argv[2], sys.argv[3], sys.argv[4], len(sys.argv) == 6))
        if c == "v2":
            sys.exit(v2(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5]))
        if c == "pilot":
            sys.exit(pilot(sys.argv[2], sys.argv[3], sys.argv[4]))
        if c == "project":
            sys.exit(project(sys.argv[2], sys.argv[3], sys.argv[4], float(sys.argv[5]), int(sys.argv[6]), sys.argv[7]))
        if c == "cleanq":
            sys.exit(cleanq(sys.argv[2], sys.argv[3], sys.argv[4]))
        if c == "interrupted":
            sys.exit(interrupted(sys.argv[2], sys.argv[3]))
        if c == "strata":
            sys.exit(strata(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5], sys.argv[6]))
        if c == "regress":
            sys.exit(regress(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5]))
    except SystemExit:
        raise
    except Exception as e:
        print("summarize17 error: %r" % (e,), file=sys.stderr)
        sys.exit(9)
    sys.exit("usage: see the docstring")
