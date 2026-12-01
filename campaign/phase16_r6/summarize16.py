"""summarize16.py -- reports of Phase 16 (PREREG_phase16.md, Section 5): R, k = 6, budget 137, by removed support.

Usage:
  python summarize16.py agree P14D Q3SNAP MANIFEST      G0 against Phase 13 Q3: each freed set (or the image of a Q3 set under
                                                        the involution of R's pattern) is compared with the Q3 row of its orbit.
                                                        Exit 3 on a disagreement: a different status (the core no-goods of
                                                        Phase 14 are learned within a set from patterns it has enumerated, so a
                                                        set with an admissible pattern stays ALL_REFUTED and an UNSAT set stays
                                                        UNSAT), or more patterns here than in an uncapped Q3 row;
                                                        4 if a row is SOLVED with a valid scheme of support at most 137 (a hit;
                                                        also a disagreement), 2 if the folder is not clean or fewer than 95 per
                                                        cent of the sets of E16_G0.json outside the 20 costliest Q3 sets
                                                        (manifest g0_costly) are compared (not compared: no row, or no
                                                        deciding row here, e.g. UNDECIDED after a second-solver time-out), 0
                                                        otherwise.
  python summarize16.py control P14D QNAME MANIFEST     TC and PC (budget 138): every final row SOLVED with at least one SOLVED
                                                        pattern that is a valid support-138 scheme on R's pattern (summarize15's
                                                        exact re-check and canonical key), no contradiction (invalid, support
                                                        above 138, or on the support-139 pattern).  Exit 4 if a valid scheme of
                                                        support at most 137 appears (a hit), 3 if the control fails, 0 if it
                                                        passes; new-pattern support-138 schemes are listed.
  python summarize16.py strata P14D Q3SNAP MANIFEST OUT the T statement and each stratum s of removed support: every orbit
                                                        representative's decided status (its deciding row in E16_T, E16_XT,
                                                        E16_S<s> or E16_X, read in that order, a later deciding row replacing a
                                                        non-deciding one; else its credited Q3 row); complete when every
                                                        representative is UNSAT or ALL_REFUTED, no representative has
                                                        conflicting rows, and every folder used is clean.  Exit 2 if any row of
                                                        those folders is SOLVED, a HIT file exists there or rows conflict; 0
                                                        otherwise.
  python summarize16.py project P14D MANIFEST CAP_H S [QCAP]
                                                        exit 0 if stratum S (or T for S = T) fits: used + 1.2 x projection
                                                        <= CAP_H and, with QCAP, 1.2 x projection <= QCAP; 1 if not.
                                                        Projection: the question's undecided sets x Q3's mean CPU per set in
                                                        their stratum (means of T-type sets for T, of the other sets for a
                                                        stratum) x the ratio of measured to Q3 CPU of the question's group
                                                        (T: G0's T-type sets paired with their Q3 rows and T's deciding rows
                                                        against the T-type means; a stratum: G0's other sets and the strata's
                                                        deciding rows against the other means; G0's 20 costliest not used; a
                                                        group without data uses the pooled ratio).
  python summarize16.py leftover P14D MANIFEST OUT NAME...
                                                        writes the undecided sets of the named folders (NOT_EXHAUSTED,
                                                        UNDECIDED, ERROR or INTERRUPTED rows, rows with a cap reason and
                                                        sets with no row) for a closure question (XT after T, X after the
                                                        strata); NAME:unrun takes only sets with no row or an ERROR or
                                                        INTERRUPTED row (X uses E16_XT:unrun).
  python summarize16.py cleanq P14D NAME MANIFEST       exit 0 if the folder is clean (as below), 4 if its header does not
                                                        match, 2 if it is unclean otherwise, 3 if it is clean (or clean
                                                        except for HIT files) but sets are missing, 6 if it is clean except
                                                        for HIT files (budget 137), 0 if clean.
A folder is clean when summarize13 finds consistent headers, every shard and no conflicting duplicate, every
UNSAT or ALL_REFUTED row with cores was re-solved UNSAT by the second solver (r14c.py turns a second-solver time-out into an
UNDECIDED row, which decides nothing), it holds no HIT file (budget-137 folders; at budget 138 HIT files are
expected), and its header matches the registration: scheme, K, budget, pattern
cap, the set file's name and digest (manifest) and the code SHA-256 of controls.json (P16_CONTROLS overrides its path, for
the synthetic test only).  Every command exits 9 on an exception.  project reads q3snap.json.gz next to the sets folder.
"""
import glob, gzip, hashlib, json, os, sys
from itertools import combinations

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "phase13_patterns"))
sys.path.insert(0, os.path.join(HERE, "..", "phase14_cores"))
sys.path.insert(0, os.path.join(HERE, "..", "phase15_lib"))
import summarize13 as S13
import summarize14 as S14

REFUTED = ("UNSAT", "ALL_REFUTED")
EXPECT = {"E16_G0": ("R", 137, 1000), "E16_TC": ("R", 138, 1000), "E16_T": ("R", 137, 1000), "E16_XT": ("R", 137, 5000),
          "E16_X": ("R", 137, 5000)}
LATE = ("E16_XT", "E16_X")                 # closure folders: their set files are written at run time (leftover)


def load_snap(f):
    raw = open(f, "rb").read(); snap = json.loads(gzip.decompress(raw))
    rows = {}
    for F, st, cpu, pats, cap, det in snap["rows"]:
        rows[tuple(sorted(F))] = {"freed": list(F), "status": st, "cpu_s": cpu, "patterns": pats, "cap_reason": cap,
                                  "detail": [{"verdict": v, "excepted_primes": ep} for v, ep in (det or [])]}
    return rows, hashlib.sha256(raw).hexdigest()


def load_man(f):
    m = json.load(open(f))
    auts = [tuple(a) for a in m["automorphisms"]]
    canon = lambda F: min(tuple(sorted(a[i] for i in F)) for a in auts)
    return m, auts, m["R_supports"], canon


def decided(r):
    """A row that decides its set: UNSAT, ALL_REFUTED or SOLVED, with no cap reason."""
    return r["status"] in REFUTED + ("SOLVED",) and r.get("cap_reason") is None


def credited(q3, F):
    r = q3.get(F)
    return r if r and r["status"] in REFUTED and r.get("cap_reason") is None else None


def expect(name):
    if name in EXPECT:
        return EXPECT[name]
    if name.startswith("E16_S"):
        return ("R", 137, 1000)
    if name.startswith("E16_PC_"):
        return (name[len("E16_PC_"):], 138, 1000)
    raise KeyError(name)


def clean(qdir, man):
    name = os.path.basename(qdir)
    S = S13.summarize(qdir)
    hdrs, by, _ = S14.final_rows(qdir)
    hp = S["params"] or {}
    code = json.load(open(os.environ.get("P16_CONTROLS") or os.path.join(HERE, "..", "phase14_cores", "controls.json")))["code_sha256"]
    scheme, budget, cap = expect(name)
    fset = man["files"].get(name, {})
    hdr_ok = (hp.get("scheme") == scheme and hp.get("K") == 6 and hp.get("budget") == budget and hp.get("cap") == cap
              and hp.get("code_sha256") == code and hp.get("sets_file") == name + ".json"
              and (name in LATE or hp.get("sets_sha256") == fset.get("sets_sha256")))
    no_x = sum(1 for r in by.values() if r["status"] in REFUTED and (r.get("cores") or 0) > 0 and r.get("xcheck_cores") != "UNSAT")
    ok_nohit = (bool(hp) and hdr_ok and S["headers_consistent"] and S["shards_with_header"] == list(range(hp["nshards"]))
                and not S["conflicting_duplicates"] and no_x == 0)
    ok = ok_nohit and (budget == 138 or not S["hit_files"])
    return ok, S, by, dict(header_ok=hdr_ok, rows_with_cores_without_xcheck_unsat=no_x, clean_but_hit_files=ok_nohit and not ok)


def solved_kinds(r):
    """[(kind, support, valid)] for the SOLVED patterns of a row, by summarize15's re-check and key."""
    import summarize15 as M15
    K = M15.known_keys(); out = []
    for p in r.get("detail", []):
        if p.get("verdict") != "SOLVED":
            continue
        x = M15.from_hill(p["scheme"]); v, sup = M15.valid_exact(x) is True, M15.support(x)
        k = M15.X.SR.canon_key(M15.X.pattern(x))
        out.append(("R" if k == K["R"] else ("S139" if k == K["S139"] else "new"), sup, v))
    return out


def agree(p14d, snapf, manf):
    q3, _ = load_snap(snapf); man, auts, sR, canon = load_man(manf)
    qdir = os.path.join(p14d, "E16_G0")
    ok, S, by, info = clean(qdir, man)
    res = dict(qdir="E16_G0", clean=ok, **info, rows=len(by), agree=0, disagree=[], hits=[], not_compared=[], mirror_images=0)
    costly = {tuple(F) for F in man.get("g0_costly", [])}
    g0sets = [tuple(F) for F in json.load(open(os.path.join(os.path.dirname(manf), "E16_G0.json")))]
    missing = [list(F) for F in g0sets if F not in by]
    res["missing"] = len(missing); res["not_compared"] += [dict(freed=F, new=None, q3=None) for F in missing]
    n_main = sum(1 for F in g0sets if F not in costly); agree_main = 0
    for F, r in sorted(by.items()):
        c = canon(F)
        res["mirror_images"] += c != tuple(sorted(F))
        q = credited(q3, c)
        if r["status"] == "SOLVED":
            for kind, sup, v in solved_kinds(r):
                if v and sup <= 137:
                    res["hits"].append(dict(freed=list(F), kind=kind, support=sup))
        if q is None or not decided(r):
            res["not_compared"].append(dict(freed=list(F), new=r["status"], q3=q3.get(c, {}).get("status")))
            continue
        fewer = (q.get("cap_reason") is None and r.get("patterns") is not None and q.get("patterns") is not None
                 and r["patterns"] > q["patterns"])
        if r["status"] != q["status"] or fewer:
            res["disagree"].append(dict(freed=list(F), new=r["status"], q3=q["status"], patterns_new=r.get("patterns"),
                                        patterns_q3=q.get("patterns")))
        else:
            res["agree"] += 1; agree_main += F not in costly
    frac = agree_main / n_main if n_main else 0.0
    res["compared_fraction_without_costliest"] = round(frac, 4)
    res["compared_fraction"] = round(res["agree"] / len(by), 4) if by else 0.0
    print(json.dumps(res))
    if res["hits"]:
        return 4
    if res["disagree"]:
        return 3
    return 0 if ok and frac >= 0.95 else 2


def control(p14d, qname, manf):
    man = json.load(open(manf))
    qdir = os.path.join(p14d, qname)
    ok, S, by, info = clean(qdir, man)
    res = dict(qdir=qname, clean=ok, **info, rows=[], contradictions=[], new_pattern_hits=[], hits=[])
    good = ok and len(by) == man["files"][qname]["sets"]
    for F, r in sorted(by.items()):
        kinds = solved_kinds(r) if r["status"] == "SOLVED" else []
        for kind, sup, v in kinds:
            h = dict(freed=list(F), kind=kind, support=sup, valid=v)
            if v and sup <= 137:
                res["hits"].append(h)
            elif not v or sup > 138 or kind == "S139":
                res["contradictions"].append(h)
            elif kind == "new":
                res["new_pattern_hits"].append(h)
        row_ok = r["status"] == "SOLVED" and any(k == "R" and v and sup == 138 for k, sup, v in kinds)
        res["rows"].append(dict(freed=list(F), status=r["status"], kinds=[k for k, _, _ in kinds], ok=row_ok))
        good = good and row_ok
    good = good and not res["contradictions"]
    res["passed"] = good
    print(json.dumps(res))
    return 4 if res["hits"] else (0 if good else 3)


def strata(p14d, snapf, manf, outp):
    q3, snapsha = load_snap(snapf); man, auts, sR, canon = load_man(manf)
    assert snapsha == man["q3_snapshot_sha256"], "snapshot digest differs from the manifest"
    reps = sorted({canon(F) for F in combinations(range(len(sR)), 6)})
    s_of = lambda F: sum(sR[i] for i in F)
    names = ["E16_T", "E16_XT"] + [f"E16_S{s}" for s in range(27, 38)] + ["E16_X"]
    new, folders, hits, solved, conflicts = {}, {}, [], [], []
    for name in names:
        qdir = os.path.join(p14d, name)
        if not os.path.isdir(qdir):
            continue
        ok, S, by, info = clean(qdir, man)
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
    cset = {tuple(sorted(x["freed"])) for x in conflicts}

    def decide(group):
        src = {"q3": 0, "new": 0, "none": 0}; st = {}; refuted_rows = []; used = set()
        for F in group:
            if F in cset:
                src["none"] += 1; st["conflict"] = st.get("conflict", 0) + 1; continue
            if F in new and decided(new[F][1]):
                r = new[F][1]; src["new"] += 1; used.add(new[F][0])
            elif credited(q3, F):
                r = q3[F]; src["q3"] += 1
            else:
                src["none"] += 1; st["undecided"] = st.get("undecided", 0) + 1
                why = "undecided: " + ((new[F][1].get("reason") or new[F][1]["status"]) if F in new else "no row in this phase")
                st[why] = st.get(why, 0) + 1                         # e.g. 'undecided: second_solver_timeout'
                continue
            st[r["status"]] = st.get(r["status"], 0) + 1
            if r["status"] == "ALL_REFUTED":
                refuted_rows.append(r)
        complete = (src["none"] == 0 and set(st) <= set(REFUTED) and all(folders[u]["clean"] for u in used))
        fc, covers = S13.field_class(refuted_rows)
        return src, st, sorted(used), complete, fc

    def stmt(where, fc, src):
        scope = "over every field" if fc == "every field" else f"(field class: {fc})"
        return (f"no scheme of rank at most 23 (freed products may vanish) and support at most 137 {scope} keeps exactly the supports of "
                f"the 17 products of R outside any freed sextuple {where} (uncertified UNSAT answers of one solver with the second-solver "
                f"checks of Section 3; {src['q3']} of the representatives rest on Phase 13 Q3's rows and instrument)")

    out = {"T": {}, "strata": {}, "folders": folders, "solved_rows": solved, "hit_files": hits, "conflicts": conflicts,
           "q3_snapshot_sha256": snapsha}
    T_all = [tuple(F) for F in json.load(open(os.path.join(os.path.dirname(manf), "E16_T_all.json")))]
    src, st, used, complete, fc = decide(T_all)
    out["T"] = dict(representatives=len(T_all), source=src, status=st, folders=used, complete=complete, field_class=fc if complete else None,
                    statement=stmt("whose orbit contains a sextuple containing one of the seven replaced sets", fc, src) if complete else None)
    for s in range(min(map(s_of, reps)), max(map(s_of, reps)) + 1):
        src, st, used, complete, fc = decide([F for F in reps if s_of(F) == s])
        out["strata"][s] = dict(representatives=src["q3"] + src["new"] + src["none"], source=src, status=st, folders=used,
                                complete=complete, field_class=fc if complete else None,
                                statement=stmt(f"whose supports in R sum to {s}", fc, src) if complete else None)
    out["complete_strata"] = [s for s, v in out["strata"].items() if v["complete"]]
    json.dump(out, open(outp, "w"), indent=1)
    print(json.dumps({"T_complete": out["T"]["complete"], "complete_strata": out["complete_strata"], "solved_rows": len(solved),
                      "hit_files": len(hits), "conflicts": len(conflicts), "folders": {k: v["clean"] for k, v in folders.items()}}))
    return 2 if (solved or hits or conflicts) else 0


def project(p14d, manf, cap_h, s, qcap=None):
    """Projection of the CPU still needed by stratum s (or by T when s is 'T'), with the ratio of measured to Q3 CPU of the
    question's group: for T, G0's T-type sets paired with their own Q3 rows and T's deciding rows against Q3's means of
    T-type sets; for a stratum, G0's other sets paired with their own Q3 rows and the strata's deciding rows against Q3's
    means of the other sets.  G0's 20 costliest sets (selected for cost) are not used.  A group without data uses the
    pooled ratio of both groups, and 1 if there is none."""
    m = json.load(open(manf))
    used = sum(json.load(open(f))["cpu_s"] for f in glob.glob(os.path.join(p14d, "E16_*", "cpu_*.json"))) / 3600
    q3, _ = load_snap(os.path.join(os.path.dirname(os.path.dirname(manf)), "q3snap.json.gz"))
    man, auts, sR, canon = load_man(manf)
    other, tmean = m["q3_mean_cpu_s_other"], m["q3_mean_cpu_s_T"]
    tall = {tuple(F) for F in json.load(open(os.path.join(os.path.dirname(manf), "E16_T_all.json")))}
    acc = {"T": [0.0, 0.0], "O": [0.0, 0.0]}                         # group -> [measured CPU, Q3 reference CPU]
    costly = {tuple(F) for F in m["g0_costly"]}
    g0 = os.path.join(p14d, "E16_G0")
    if os.path.isdir(g0):
        hdrs, by, _ = S14.final_rows(g0)
        for F, r in by.items():
            q = q3.get(canon(F))
            if F not in costly and q and decided(r) and r["status"] in REFUTED and q.get("cpu_s"):
                g = acc["T" if canon(F) in tall else "O"]; g[0] += r.get("cpu_s") or 0; g[1] += q["cpu_s"]
    tdir = os.path.join(p14d, "E16_T")
    if os.path.isdir(tdir):
        hdrs, by, _ = S14.final_rows(tdir)
        for F, r in by.items():
            t = str(sum(sR[i] for i in F))
            if decided(r) and t in tmean:
                acc["T"][0] += r.get("cpu_s") or 0; acc["T"][1] += tmean[t]
    for t in range(27, 38):
        qdir = os.path.join(p14d, f"E16_S{t}")
        if os.path.isdir(qdir):
            hdrs, by, _ = S14.final_rows(qdir)
            for F, r in by.items():
                if decided(r) and str(t) in other:
                    acc["O"][0] += r.get("cpu_s") or 0; acc["O"][1] += other[str(t)]
    grp = "T" if s == "T" else "O"
    pooled = (acc["T"][0] + acc["O"][0]) / (acc["T"][1] + acc["O"][1]) if acc["T"][1] + acc["O"][1] else 1.0
    ratio = acc[grp][0] / acc[grp][1] if acc[grp][1] else pooled
    name = "E16_T" if s == "T" else f"E16_S{s}"
    todo = [tuple(F) for F in json.load(open(os.path.join(os.path.dirname(manf), name + ".json")))]
    qdir = os.path.join(p14d, name)
    if os.path.isdir(qdir):                                          # a part-run question: only its undecided sets
        hdrs, by, _ = S14.final_rows(qdir)
        todo = [F for F in todo if F not in by or not decided(by[F])]
    means = tmean if s == "T" else other
    proj = sum(means.get(str(sum(sR[i] for i in F)), max(means.values())) for F in todo) * ratio / 3600
    fits = used + 1.2 * proj <= cap_h and (qcap is None or 1.2 * proj <= qcap)
    print(json.dumps(dict(question=name, sets=len(todo), used_h=round(used, 1), group=grp, ratio=round(ratio, 3),
                          ratio_reference_h={k: round(v[1] / 3600, 2) for k, v in acc.items()}, projection_h=round(proj, 1),
                          cap_h=cap_h, question_cap_h=qcap, fits=fits)))
    return 0 if fits else 1


def leftover(p14d, manf, outp, names):
    """The sets of the named folders that are not decided: NOT_EXHAUSTED, UNDECIDED, ERROR or INTERRUPTED final rows, rows
    with a cap reason, and the sets of their set files with no final row.  NAME:unrun takes only the sets with no final row
    or an ERROR or INTERRUPTED one (for XT inside X: a rerun with the same limits would not change the other rows)."""
    sets = []
    for arg in names:
        name, _, mode = arg.partition(":")
        assert mode in ("", "unrun"), arg
        qdir = os.path.join(p14d, name)
        todo = [tuple(F) for F in json.load(open(os.path.join(os.path.dirname(manf), name + ".json")))]
        by = S14.final_rows(qdir)[1] if os.path.isdir(qdir) else {}
        if mode == "unrun":
            sets += [list(F) for F in todo if F not in by or by[F]["status"] in ("ERROR", "INTERRUPTED")]
        else:
            sets += [list(F) for F in todo if F not in by or not decided(by[F])]
    data = json.dumps(sets); open(outp, "w").write(data)
    print(json.dumps(dict(folders=names, sets=len(sets), sha256=hashlib.sha256(data.encode()).hexdigest())))
    return 0


def cleanq(p14d, name, manf):
    man = json.load(open(manf))
    ok, S, by, info = clean(os.path.join(p14d, name), man)
    print(json.dumps(dict(qdir=name, clean=ok, **info, missing=S["missing_count"], status=S["all"]["status"])))
    if not info["header_ok"]:
        return 4
    if not (ok or info["clean_but_hit_files"]):
        return 2
    if S["missing_count"]:
        return 3
    return 6 if info["clean_but_hit_files"] else 0


if __name__ == "__main__":
    c = sys.argv[1]
    try:
        if c == "agree":
            sys.exit(agree(sys.argv[2], sys.argv[3], sys.argv[4]))
        if c == "control":
            sys.exit(control(sys.argv[2], sys.argv[3], sys.argv[4]))
        if c == "strata":
            sys.exit(strata(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5]))
        if c == "project":
            sys.exit(project(sys.argv[2], sys.argv[3], float(sys.argv[4]), sys.argv[5] if sys.argv[5] == "T" else int(sys.argv[5]),
                             float(sys.argv[6]) if len(sys.argv) > 6 else None))
        if c == "leftover":
            sys.exit(leftover(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5:]))
        if c == "cleanq":
            sys.exit(cleanq(sys.argv[2], sys.argv[3], sys.argv[4]))
    except SystemExit:
        raise
    except Exception as e:
        print("summarize16 error: %r" % (e,), file=sys.stderr)
        sys.exit(9)
    sys.exit("usage: see the docstring")
