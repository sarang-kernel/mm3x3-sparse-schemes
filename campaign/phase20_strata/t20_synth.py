"""t20_synth.py -- checks of summarize20.py (Phase 20, PREREG_phase20.md Section 8; not scored).
Prints one line per check and T20_REAL_OK or T20_SYNTH_OK if all pass; exit 1 otherwise.

  python t20_synth.py real P14D P17D P16DIR P17DIR SETS20 P20D
      on the real rows, no stubs: manifest20's counts and roles (make_sets20.py's asserted table); the regression against
      the Phase 17 report (summarize20.py regress, P20D without E20_ folders); the class rule on real E17 rows (E17_T's
      closures: 83 in the second-solver class, 1 of them also in the cegar class, 3 in neither; V1's 4 decided rows: 4
      second-solver, 2 also cegar; neither class checked without G20 rows).
  python t20_synth.py synth MANIFEST16
      stubbed instrument rows: summarize13, summarize14 and summarize15 are replaced by stubs, summarize16.py and
      summarize17.py are the pinned files; summarize20.py is copied into a scratch tree (its sha256 printed and compared)
      so that decision files, the rehearsal folder and the pilot's files are the scratch tree's.  TC, G20, V20's class
      rule, the H checks, hits, conflicts, statements, the programme rule, the projection and the gate, the undecided
      counts and the "not run (cap)" and "not run (decision)" listings.
"""
import contextlib, gzip, hashlib, io, json, math, os, shutil, sys, tempfile, types
from itertools import combinations

HERE = os.path.dirname(os.path.abspath(__file__))
fails = []


def ok(name, cond):
    print(("PASS " if cond else "FAIL ") + name)
    if not cond:
        fails.append(name)


def quiet(f, *a):
    with contextlib.redirect_stdout(io.StringIO()) as b:
        try:
            rc = f(*a)
        except SystemExit as e:
            rc = e.code
    return rc, b.getvalue()


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def finish(tag):
    print(tag if not fails else "FAILED %d: %s" % (len(fails), "; ".join(fails)))
    sys.exit(0 if not fails else 1)


# ---------------------------------------------------------------------------------------------------- real rows
def real(p14d, p17d, p16dir, p17dir, sets20, p20d):
    sys.path.insert(0, HERE)
    import summarize20 as S
    print("summarize20.py sha256 " + sha(S.__file__))
    for f in ["summarize20.py", "make_sets20.py", "t20_synth.py"] + [os.path.relpath(M.__file__, HERE) for M in (S.S17, S.S16, S.S13, S.S14)]:
        print("DIGEST %s %s" % (f, sha(os.path.join(HERE, f))))           # the modules the test imported
    manf = os.path.join(sets20, "manifest20.json")
    m = json.load(open(manf))
    files = {n: f["sets"] for n, f in m["files"].items()}
    ok("manifest20: block sizes", files == {"E20_TC": 9, "E20_CAL": 125, "E20_S37": 5255, "E20_S38": 4612, "E20_RH": 5, "E20_RH_TC": 1})
    roles = {}
    for v in m["roles"].values():
        roles[v] = roles.get(v, 0) + 1
    ok("manifest20: roles", {k: roles.get(k, 0) for k in ("G20_U", "G20_A_COST", "G20_A_RAND", "G20_IMG", "H37", "H38")}
       == {"G20_U": 60, "G20_A_COST": 24, "G20_A_RAND": 17, "G20_IMG": 3, "H37": 10, "H38": 11})
    man16, canon, q3, snapsha, s_of = S.ctx(p16dir)
    kh = {}
    for k in m["known_hard"]:
        s = s_of(S.unkey(k)); kh[s] = kh.get(s, 0) + 1
    ok("manifest20: known-hard sets per stratum 37 to 42 are 10, 11, 22, 28, 30, 5", [kh.get(s, 0) for s in S.STRATA] == [10, 11, 22, 28, 30, 5])
    budgets = {n: f["budget"] for n, f in m["files"].items()}
    ok("manifest20: budgets (TC 138, CAL 137, S37 137, S38 137)", (budgets["E20_TC"], budgets["E20_CAL"], budgets["E20_S37"], budgets["E20_S38"]) == (138, 137, 137, 137))
    cal = {tuple(F) for F in json.load(open(os.path.join(sets20, "E20_CAL.json")))}
    b37 = {tuple(F) for F in json.load(open(os.path.join(sets20, "E20_S37.json")))}
    b38 = {tuple(F) for F in json.load(open(os.path.join(sets20, "E20_S38.json")))}
    h = {S.unkey(k) for k, r in m["roles"].items() if r in ("H37", "H38")}
    ok("blocks: H sets in E20_CAL only; S37 and S38 disjoint and of their stratum", h <= cal and not (h & (b37 | b38)) and not (b37 & b38)
       and all(s_of(F) == 37 for F in b37) and all(s_of(F) == 38 for F in b38))
    ok("blocks: S37 and S38 hold representatives without a credited Q3 row", all(canon(F) == F and S.credited(q3, F) is None for F in b37 | b38))
    assert not S.e20_names(p20d), "P20D holds E20_ folders"
    rc, out = quiet(S.regress, p14d, p17d, p20d, p16dir, p17dir, manf, os.path.join(tempfile.mkdtemp(), "regress.json"))
    ok("regress: equal to the Phase 17 report of ledger 627 with no Phase 20 row", rc == 0 and json.loads(out)["equal"])
    t = S.S14.final_rows(os.path.join(p17d, "E17_T"))[1]
    dec = [r for r in t.values() if S.decided(r)]
    cl = [tuple(S.classes_of(r)) for r in dec]
    below = sorted(round(S.time_after_cegar(r)) for r in dec if S.SECOND not in S.classes_of(r))
    ok("class rule on E17_T's 86 closures: 83 second-solver (1 of them also cegar), 3 in neither (2,353, 3,461, 3,595 s after cegar)",
       len(dec) == 86 and cl.count(("second_solver",)) == 82 and cl.count(("second_solver", "cegar")) == 1 and cl.count(()) == 3
       and below == [2353, 3461, 3595])
    g = S.g20_eval(p20d, p17d, p16dir, manf)
    v = g["v20"]
    ok("class rule on V1's 4 decided rows: 4 second-solver, 2 also cegar (cegar_s 9,878 and 6,647 s); neither class checked without G20",
       (v["second_solver"]["v1_rows"], v["cegar"]["v1_rows"], v["second_solver"]["checked"], v["cegar"]["checked"]) == (4, 2, False, False))
    p = S.phase20_entries(p14d, p17d, p20d, p16dir, p17dir, manf, False)
    ok("class rule on Phase 17's 120 closures (recounted from raw shard fields): 115 second-solver, 1 both, 4 neither",
       p["phase17_closures_by_time_class"] == {"second_solver": 115, "second_solver+cegar": 1, "neither": 4})
    finish("T20_REAL_OK")


# ---------------------------------------------------------------------------------------------------- stubbed rows
def synth(manf16_real):
    tmp = tempfile.mkdtemp()
    camp = os.path.join(tmp, "campaign")
    here = os.path.join(camp, "phase20_strata")
    os.makedirs(here)
    real_camp = os.path.dirname(HERE)
    for d in ("phase13_patterns", "phase16_r6", "phase17_closure"):
        os.symlink(os.path.join(real_camp, d), os.path.join(camp, d))
    shutil.copy(os.path.join(HERE, "summarize20.py"), here)
    ok("the scratch copy equals summarize20.py", sha(os.path.join(here, "summarize20.py")) == sha(os.path.join(HERE, "summarize20.py")))
    print("summarize20.py sha256 " + sha(os.path.join(HERE, "summarize20.py")))
    for f in ("summarize20.py", "t20_synth.py", "../phase17_closure/summarize17.py", "../phase16_r6/summarize16.py"):
        print("DIGEST %s %s" % (f, sha(os.path.join(HERE, f))))
    man0 = json.load(open(manf16_real)); auts = [tuple(a) for a in man0["automorphisms"]]; sR = man0["R_supports"]
    canon = lambda F: min(tuple(sorted(a[i] for i in F)) for a in auts)
    s_of = lambda F: sum(sR[i] for i in F)
    reps = sorted({canon(F) for F in combinations(range(len(sR)), 6)})
    by_s = {}
    for F in reps:
        by_s.setdefault(s_of(F), []).append(F)
    FOLD = {}

    def fake_summarize(qdir):
        f = FOLD[os.path.basename(qdir)]
        st = {}
        for r in f["rows"].values():
            st[r["status"]] = st.get(r["status"], 0) + 1
        return {"params": f["hdr"], "headers_consistent": True, "shards_with_header": [0], "conflicting_duplicates": [],
                "missing_count": f.get("missing", 0), "all": {"status": st}, "cpu_h_shards": f.get("cpu", 0.0), "hit_files": f.get("hits", [])}

    s13 = types.ModuleType("summarize13"); s13.summarize = fake_summarize
    s13.field_class = lambda rows: ("every field", {3: True, 5: True, 7: True})
    s14 = types.ModuleType("summarize14"); s14.final_rows = lambda qdir: ([], FOLD[os.path.basename(qdir)]["rows"], None)
    s15 = types.ModuleType("summarize15"); s15.known_keys = lambda: {"R": "KR", "S139": "KS"}
    s15.from_hill = lambda x: x; s15.valid_exact = lambda x: x["valid"]; s15.support = lambda x: x["support"]
    s15.X = types.SimpleNamespace(pattern=lambda x: x["key"], SR=types.SimpleNamespace(canon_key=lambda k: k))
    sys.modules.update(summarize13=s13, summarize14=s14, summarize15=s15)
    sys.path.insert(0, here)
    import summarize20 as S
    ok("summarize20 imported from the scratch tree", os.path.dirname(os.path.abspath(S.__file__)) == here)
    CODE = S.CODE20
    open(os.path.join(tmp, "c20.json"), "w").write(json.dumps({"code_sha256": CODE}))
    open(os.path.join(tmp, "c17.json"), "w").write(json.dumps({"code_sha256": CODE}))
    os.environ["P20_CONTROLS"] = os.path.join(tmp, "c20.json"); os.environ["P17_CONTROLS"] = os.path.join(tmp, "c17.json")
    sets_sha = lambda sets: hashlib.sha256(json.dumps([list(F) for F in sets]).encode()).hexdigest()
    key = S.key

    def row(F, st, pats=1, cores=0, cpu=600.0, reason=None, wall=None, cegar=None, det=None, cap=None):
        r = {"freed": list(F), "status": st, "patterns": pats, "cores": cores, "cpu_s": cpu, "cap_reason": cap, "detail": det or [],
             "xcheck_cores": "UNSAT" if cores else None}
        if reason:
            r["reason"] = reason
        if wall is not None:
            r["wall_s"], r["cegar_s"] = wall, cegar
        return r

    def solved(F, k="KR", sup=138, valid=True):
        return row(F, "SOLVED", det=[{"verdict": "SOLVED", "scheme": {"key": k, "support": sup, "valid": valid}}])

    # --- the Q3 snapshot: every representative of strata 37 and 38 credited UNSAT except the blocks' and H sets
    H37 = [by_s[37][0]]; H38 = [by_s[38][0]]
    B37 = by_s[37][1:7]; B38 = by_s[38][1:6]
    NONREP = next(F for F in combinations(range(23), 6) if s_of(F) == 37 and canon(F) != tuple(sorted(F)))
    P17S = by_s[37][-1]                                     # a set of s = 37 closed by Phase 17 (E17_T)
    open_ = set(H37 + H38 + B37 + B38 + [P17S])
    q3rows = []
    for s in (37, 38):
        for F in by_s[s]:
            if F not in open_:
                q3rows.append([list(F), "UNSAT", 1000.0 if s == 37 else 1500.0, 1, None, []])
    q3rows[0][1] = "ALL_REFUTED"; q3rows[0][2] = 2000.0
    # G20 members: strata 37 to 42; 37 and 38 from the credited rows above, 39 to 42 added
    roles, G = {}, {}
    q3map = {tuple(r[0]): r for r in q3rows}
    for s in range(37, 43):
        pool = [F for F in by_s[s] if F not in open_][1:30]
        G[s] = dict(U=pool[:10], AC=pool[10:14], AR=pool[14:17], IMG=pool[17:18])
        for kind, st, cpu in (("U", "UNSAT", 1000.0), ("AC", "ALL_REFUTED", 3000.0), ("AR", "ALL_REFUTED", 2000.0), ("IMG", "UNSAT", 1000.0)):
            for F in G[s][kind]:
                q3map[F] = [list(F), st, cpu, 2, None, []]
    q3rows = list(q3map.values())
    raw = gzip.compress(json.dumps({"header": {}, "clean": True, "rows": q3rows}).encode(), mtime=0)
    p16 = os.path.join(tmp, "p16"); os.makedirs(os.path.join(p16, "sets16"))
    open(os.path.join(p16, "q3snap.json.gz"), "wb").write(raw)
    man16 = dict(man0, q3_snapshot_sha256=hashlib.sha256(raw).hexdigest())
    json.dump(man16, open(os.path.join(p16, "sets16", "manifest16.json"), "w"))
    imgF = {}
    for s in range(37, 43):
        for F in G[s]["U"]:
            roles[key(F)] = "G20_U"
        for F in G[s]["AC"]:
            roles[key(F)] = "G20_A_COST"
        for F in G[s]["AR"]:
            roles[key(F)] = "G20_A_RAND"
        for F in G[s]["IMG"]:
            img = next((x for x in (tuple(sorted(a[i] for i in F)) for a in auts) if x != F), F)
            roles[key(img)] = "G20_IMG"; imgF[s] = img
    for F in H37:
        roles[key(F)] = "H37"
    for F in H38:
        roles[key(F)] = "H38"
    TC = [by_s[42][0], by_s[42][1]]
    for F in TC:
        roles[key(F)] = "TC"
    known_hard = {key(H37[0]): {"c2": {"status": "UNSAT"}}, key(H38[0]): {"c2": None}}
    CAL = [F for s in range(37, 43) for kind in ("U", "AC", "AR") for F in G[s][kind]] + [imgF[s] for s in imgF] + H37 + H38
    sets20 = os.path.join(here, "sets20"); os.makedirs(sets20)
    files = {}
    for name, sets, budget in (("E20_TC", TC, 138), ("E20_CAL", CAL, 137), ("E20_S37", B37, 137), ("E20_S38", B38, 137)):
        p = os.path.join(sets20, name + ".json"); json.dump([list(F) for F in sets], open(p, "w"))
        files[name] = dict(sets=len(sets), sha256=sha(p), sets_sha256=sets_sha(sets), budget=budget, seed=1)
    manf = os.path.join(sets20, "manifest20.json")
    json.dump(dict(files=files, roles=roles, known_hard=known_hard, phase16_shards={}, phase17_shards={},
                   q3_snapshot_sha256=man16["q3_snapshot_sha256"]), open(manf, "w"))
    p14d = os.path.join(camp, "phase14_cores"); p17d = os.path.join(camp, "phase17_cores"); p20d = os.path.join(camp, "phase20_cores")
    p17dir = os.path.join(tmp, "p17dir")
    for d in (p14d, p17d, p20d, os.path.join(p17dir, "sets17")):
        os.makedirs(d, exist_ok=True)
    json.dump(dict(c17_reason={key(P17S): "second_solver_timeout"}, files={"E17_T": {"sets_sha256": sets_sha([P17S])}},
                   q3_snapshot_sha256=man16["q3_snapshot_sha256"], phase16_shards={}),
              open(os.path.join(p17dir, "sets17", "manifest17.json"), "w"))

    def mk(base, name, rows, budget=137, sets=None, hits=None, missing=0, code=CODE, stop=None):
        q = os.path.join(base, name); os.makedirs(q, exist_ok=True)
        sets = sets if sets is not None else [tuple(r["freed"]) for r in rows.values()]
        hdr = {"scheme": "R", "K": 6, "budget": budget, "cap": 5000, "code_sha256": code, "sets_file": name + ".json", "nshards": 1,
               "sets_sha256": sets_sha(sets)}
        FOLD[name] = dict(rows=dict(rows), hdr=hdr, hits=hits or [], missing=missing)
        open(os.path.join(q, "shard_0.jsonl"), "w").write(json.dumps(dict(hdr, header=True)) + "\n")
        for f in os.listdir(q):
            if f == "STOP":
                os.remove(os.path.join(q, f))
        if stop:
            open(os.path.join(q, "STOP"), "w").write(stop)

    def rm(base, name):
        shutil.rmtree(os.path.join(base, name), ignore_errors=True); FOLD.pop(name, None)
    mk(p17d, "E17_T", {P17S: row(P17S, "ALL_REFUTED", pats=2, cores=1)}, sets=[P17S])

    # ------------------------------------------------------------------ TC
    def tcrun(rows, **kw):
        mk(p20d, "E20_TC", rows, budget=138, sets=TC, **kw)
        rc, out = quiet(S.tc, p20d, p16, manf)
        return rc, json.loads(out)
    rc, o = tcrun({F: solved(F) for F in TC})
    ok("TC: every set SOLVED with a valid support-138 scheme on R's pattern passes (exit 0)", rc == 0 and not o["failed"])
    rc, o = tcrun({TC[0]: solved(TC[0]), TC[1]: solved(TC[1], sup=137)})
    ok("TC: a scheme of support 137 is a hit (exit 4)", rc == 4 and len(o["hits"]) == 1)
    rc, o = tcrun({TC[0]: solved(TC[0]), TC[1]: solved(TC[1], k="KNEW")})
    ok("TC: a support-138 scheme off R's pattern (exit 5)", rc == 5 and len(o["off_pattern"]) == 1)
    rc, o = tcrun({TC[0]: solved(TC[0]), TC[1]: row(TC[1], "UNDECIDED", reason="second_solver_timeout")})
    ok("TC: an undecided set fails (exit 3)", rc == 3 and len(o["failed"]) == 1)
    rc, o = tcrun({TC[0]: solved(TC[0]), TC[1]: solved(TC[1], valid=False)})
    ok("TC: an invalid scheme fails (exit 3)", rc == 3)
    rc, o = tcrun({F: solved(F) for F in TC}, code="other")
    ok("TC: a header with another code is unclean (exit 2)", rc == 2 and not o["header_ok"])
    mk(p20d, "E20_TC", {F: solved(F) for F in TC}, budget=138, sets=TC, hits=["HIT_0.json"])
    rc, out = quiet(S.cleanq, p20d, "E20_TC", manf)
    ok("cleanq: HIT files of the budget-138 TC folder do not make it unclean (exit 0)", rc == 0)
    mk(p20d, "E20_TC", {F: solved(F) for F in TC}, budget=137, sets=TC)
    ok("cleanq: a budget other than manifest20's is a header mismatch (exit 4)", quiet(S.cleanq, p20d, "E20_TC", manf)[0] == 4)
    mk(p20d, "E20_TC", {F: solved(F) for F in TC}, budget=138, sets=TC)

    # ------------------------------------------------------------------ G20, H checks, V20
    def agree_rows(s, ar_dec=7, undecided=0, cpu_u=1400.0, cpu_a=10000.0):
        rows = {}
        n_und = undecided
        for kind, st in (("U", "UNSAT"), ("AC", "ALL_REFUTED"), ("AR", "ALL_REFUTED")):
            for F in G[s][kind]:
                if n_und and kind == "U":
                    rows[F] = row(F, "UNDECIDED", reason="second_solver_timeout"); n_und -= 1; continue
                rows[F] = row(F, st, pats=2, cpu=cpu_u if st == "UNSAT" else cpu_a)
        ar = [F for F in G[s]["AC"] + G[s]["AR"]]
        for F in ar[ar_dec:]:
            rows[F] = row(F, "UNDECIDED", reason="cegar_timeout_43200_s")
        img = imgF[s]
        rows[img] = row(img, "UNSAT", pats=2)
        return rows

    def cal(rows):
        mk(p20d, "E20_CAL", rows, sets=CAL)
        rc, out = quiet(S.g20, p20d, p17d, p16, manf)
        o = json.loads(out)
        o["strata"] = {int(k): v for k, v in o["strata"].items()}
        return rc, o
    base = {}
    for s in range(37, 43):
        base.update(agree_rows(s))
    base[H37[0]] = row(H37[0], "UNSAT", wall=20000, cegar=3000)
    base[H38[0]] = row(H38[0], "UNDECIDED", reason="second_solver_timeout", cpu=43000.0)
    rc, o = cal(base)
    ok("G20: all agree; every stratum passes (exit 0)", rc == 0 and all(o["strata"][s]["result"] == "pass" for s in S.STRATA))
    ok("G20: the image and the costliest sets are counted, not pooled as random pairs",
       len(o["strata"][37]["images"]) == 1 and len(o["strata"][37]["costliest"]) == 4 and len(o["strata"][37]["random_pairs"]) == 13)
    ok("H check: H37 agrees with its C2_Q3 row; H38 without a C2_Q3 row is not compared", len(o["h_checks"]) == 1 and o["h_checks"][0]["agree"])
    r2 = dict(base); r2.update(agree_rows(38, undecided=7))
    rc, o = cal(r2)
    ok("G20: 11 decided of 18 in a stratum is inconclusive, the others pass", o["strata"][38]["result"] == "inconclusive" and o["strata"][37]["result"] == "pass" and rc == 0)
    r2 = dict(base); r2.update(agree_rows(40, ar_dec=3))
    rc, o = cal(r2)
    ok("G20: 3 of 7 ALL_REFUTED controls decided is inconclusive (the 4-of-7 rule)", o["strata"][40]["result"] == "inconclusive" and o["strata"][40]["decided"] >= 12)
    r2 = dict(base); r2.update(agree_rows(40, ar_dec=4))
    rc, o = cal(r2)
    ok("G20: 4 of 7 decided passes", o["strata"][40]["result"] == "pass")
    r2 = dict(base); F = G[39]["U"][0]; r2[F] = row(F, "ALL_REFUTED", pats=2)
    rc, o = cal(r2)
    ok("G20: a status disagreement (exit 3)", rc == 3 and o["strata"][39]["result"] == "disagreement")
    r2 = dict(base); F = G[41]["U"][0]; r2[F] = row(F, "UNSAT", pats=5)
    rc, o = cal(r2)
    ok("G20: more patterns than Q3's credited row is a disagreement (exit 3)", rc == 3 and o["strata"][41]["result"] == "disagreement")
    r2 = dict(base); r2[H37[0]] = row(H37[0], "ALL_REFUTED")
    rc, o = cal(r2)
    ok("H check: H37 against its C2_Q3 row disagrees (exit 3)", rc == 3 and any(d.get("c2_q3") for d in o["disagree"]))
    r2 = dict(base); r2[H38[0]] = solved(H38[0], sup=137)
    rc, o = cal(r2)
    ok("G20: a SOLVED row of support 137 in E20_CAL is a hit (exit 4)", rc == 4 and len(o["hits"]) == 1)
    # V20: 2 G20 second-solver rows + 3 V1 rows = checked; 1 G20 + 4 V1 = not checked (2 of 5 from G20)
    v1 = [F for F in G[37]["U"][:1] + G[38]["U"][:4]]

    def v1rows(n):
        mk(p17d, "E17_V1", {F: row(F, "UNSAT", pats=2, wall=9000, cegar=1000) for F in v1[:n]})
    r2 = dict(base)
    for F in G[39]["U"][:2]:
        r2[F] = row(F, "UNSAT", pats=2, wall=9000, cegar=1000)
    v1rows(3); rc, o = cal(r2)
    ok("V20: 5 second-solver rows, 2 of them G20, check the class", o["v20"]["second_solver"]["checked"] and o["v20"]["second_solver"]["rows"] == 5)
    v1rows(2); rc, o = cal(r2)
    ok("V20: 4 rows do not check the class", not o["v20"]["second_solver"]["checked"])
    r2 = dict(base); F = G[39]["U"][0]; r2[F] = row(F, "UNSAT", pats=2, wall=9000, cegar=1000)
    v1rows(4); rc, o = cal(r2)
    ok("V20: 5 rows with 1 from G20 do not check the class (2 of 5 from G20)", not o["v20"]["second_solver"]["checked"] and o["v20"]["second_solver"]["rows"] == 5)
    r2 = dict(base)
    for F in G[40]["AC"][:2]:
        r2[F] = row(F, "ALL_REFUTED", pats=2, wall=30000, cegar=7000)
    mk(p17d, "E17_V1", {F: row(F, "UNSAT", pats=2, wall=8000, cegar=6500) for F in v1[:3]}); rc, o = cal(r2)
    ok("V20: the cegar class (cegar time above 6,000 s) is checked with 2 G20 and 3 V1 rows; a row in both classes counts in both",
       o["v20"]["cegar"]["checked"] and o["v20"]["cegar"]["rows"] == 5 and o["v20"]["second_solver"]["rows"] == 2)
    ok("class rule: thresholds are strict (3,600 s after cegar and 6,000 s of cegar are not in a class)",
       S.classes_of(row(F, "UNSAT", wall=7600, cegar=4000)) == [] and S.classes_of(row(F, "UNSAT", wall=9601, cegar=6000)) == ["second_solver"]
       and S.classes_of(row(F, "UNSAT", wall=12000, cegar=6001)) == ["second_solver", "cegar"])
    mk(p17d, "E17_V1", {F: row(F, "UNSAT", pats=2, wall=9000, cegar=1000) for F in v1[:3]})
    r_cal = dict(base)
    for F in G[39]["U"][:2]:
        r_cal[F] = row(F, "UNSAT", pats=2, wall=9000, cegar=1000)
    cal(r_cal)

    # ------------------------------------------------------------------ undecided counts and the projection
    def und(what):
        return int(quiet(S.undecided, p20d, manf, what)[1])
    ok("undecided: h37 0 (H37 decided), s38 7 (H38 undecided, E20_S37's 6 sets without a row)", und("h37") == 0 and und("s38") == 7)
    mk(p14d, "E16_S36", {F: row(F, "UNSAT") for F in by_s[36][:99]} | {by_s[36][99]: row(by_s[36][99], "UNDECIDED", reason="second_solver_timeout")})
    t = S.project_terms(p20d, p14d, p16, manf, "E20_S37")
    q37 = S.q3_stats(S.ctx(p16)[2], s_of, 37)
    ok("projection S37: u = max(Q3's share, E16_S36's 1 %)", abs(t["u"] - 0.01) < 1e-12 and t["u_terms"]["rule"] == "s37")
    pairs_u = [(1400.0, 1000.0)] * 20; pairs_a = [(10000.0, 2000.0)] * 6
    ok("projection S37: pooled random G20 pairs of 37 and 38 (20 UNSAT, 6 ALL_REFUTED) give rho 1.4 and 5.0",
       t["rho_pairs"] == {"UNSAT": 20, "ALL_REFUTED": 6} and abs(t["rho"]["UNSAT"] - 1.4) < 1e-9 and abs(t["rho"]["ALL_REFUTED"] - 5.0) < 1e-9)
    T_h = max(15.0, 43000.0 / 3600)
    exp = len(B37) * ((1 - q37["a"] - 0.01) * q37["mean"]["UNSAT"] * 1.4 + q37["a"] * q37["mean"]["ALL_REFUTED"] * 5.0 + 0.01 * T_h * 3600) / 3600
    ok("projection S37: the formula of Section 4", abs(t["projection_h"] - round(exp, 1)) < 0.11 and t["T_h"] == 15.0)
    r3 = dict(r_cal)
    for s in (37, 38):
        for F in G[s]["U"]:
            r3[F] = row(F, "UNSAT", pats=2, cpu=2000.0)
    r3[H38[0]] = row(H38[0], "UNDECIDED", reason="second_solver_timeout", cpu=72000.0)
    cal(r3)
    t = S.project_terms(p20d, p14d, p16, manf, "E20_S37")
    ok("projection S37: rho_U follows the pairs (2.0); T the mean of the undecided rows (20 h); H rows never in rho",
       abs(t["rho"]["UNSAT"] - 2.0) < 1e-9 and abs(t["T_h"] - 20.0) < 1e-9)
    r4 = {F: r for F, r in r3.items() if not (F in G[37]["AR"] + G[38]["AR"])}
    for F in G[37]["AR"] + G[38]["AR"]:
        r4[F] = row(F, "UNDECIDED", reason="cegar_timeout_43200_s")
    cal(r4)
    t = S.project_terms(p20d, p14d, p16, manf, "E20_S37")
    ok("projection S37: fewer than 3 decided ALL_REFUTED pairs give the default 5.0 (the costliest sets do not count)",
       t["rho_pairs"]["ALL_REFUTED"] == 0 and t["rho"]["ALL_REFUTED"] == 5.0)
    cal(r_cal)
    t = S.project_terms(p20d, p14d, p16, manf, "E20_S38")
    ok("projection S38 without E20_S37 rows: S37's rule", t["u_terms"]["rule"] == "s37" and abs(t["u"] - 0.01) < 1e-12)
    rows37 = {B37[0]: row(B37[0], "UNDECIDED", reason="second_solver_timeout", cpu=36000.0)}
    for F in B37[1:5]:
        rows37[F] = row(F, "UNSAT", cpu=1500.0)
    rows37[B37[5]] = row(B37[5], "INTERRUPTED")
    mk(p20d, "E20_S37", rows37, sets=B37)
    t = S.project_terms(p20d, p14d, p16, manf, "E20_S38")
    up = 1 / 5; se = math.sqrt(up * (1 - up) / 5)
    ok("projection S38: u = E20_S37's undecided share plus one standard error (finished rows only)",
       t["u_terms"]["rule"] == "s38" and abs(t["u"] - (up + se)) < 1e-12 and t["u_terms"]["previous_rows"] == 5)
    ok("projection S38: rho_U from E20_S37's rows over Q3's mean at 37; rho_A default with fewer than 3 rows",
       abs(t["rho"]["UNSAT"] - 1500.0 / q37["mean"]["UNSAT"]) < 1e-9 and t["rho"]["ALL_REFUTED"] == 5.0)
    ok("undecided: s38 counts H38 and E20_S37's undecided and INTERRUPTED rows", und("s38") == 3)
    # gate: used = E20_ CPU + rehearsal + pilot (with its reserve)
    open(os.path.join(p20d, "E20_S37", "cpu_0.json"), "w").write(json.dumps({"cpu_s": 3600.0 * 100}))
    os.makedirs(os.path.join(camp, "phase20_rehearsal", "E20_RH")); open(os.path.join(camp, "phase20_rehearsal", "E20_RH", "cpu_0.json"), "w").write('{"cpu_s": 360000}')
    os.makedirs(os.path.join(here, "cert")); open(os.path.join(here, "cert", "cpu.json"), "w").write('{"cpu_s": 720000}')
    u = S.used_h(p20d)
    ok("used: E20_ 100 h, rehearsal 100 h, pilot 200 h and its reserve 400 h", (u["e20"], u["rehearsal"], u["pilot"], u["pilot_reserve"], u["total"]) == (100.0, 100.0, 200.0, 400.0, 800.0))
    open(os.path.join(here, "cert", "ENDED"), "w").write("x")
    ok("used: no reserve once the pilot ended", S.used_h(p20d)["total"] == 400.0)
    t = S.project_terms(p20d, p14d, p16, manf, "E20_S38"); P = t["projection_h"]
    cap_fit = 400.0 + 1.2 * P + 768.0
    rc1 = quiet(S.project, p20d, p14d, p16, manf, cap_fit + 0.01, 64, "E20_S38")[0]
    rc2 = quiet(S.project, p20d, p14d, p16, manf, cap_fit - 0.01, 64, "E20_S38")[0]
    ok("gate: used + 1.2 x projection + 768 <= cap fits (exit 0), else exit 1", rc1 == 0 and rc2 == 1)

    # ------------------------------------------------------------------ report entries, conflicts, statements, the rule
    rows37 = {F: row(F, "UNSAT", cpu=1500.0) for F in B37}
    mk(p20d, "E20_S37", rows37, sets=B37)
    mk(p20d, "E20_S38", {B38[0]: row(B38[0], "UNSAT")}, sets=B38, missing=4, stop="CPU cap reached")
    p = S.phase20_entries(p14d, p17d, p20d, p16, p17dir, manf, True)
    e37, e38 = p["entries"][37], p["entries"][38]
    ok("entries: S37 complete with 7 Phase 20 rows (6 from E20_S37, H37 from E20_CAL), G20 pass, a statement naming Phase 20",
       e37["complete"] and e37["source"]["p20"] == 7 and e37["g20"] == "pass" and e37["statement"] and "7 on Phase 20's rows" in e37["statement"])
    ok("entries: S38 incomplete; unrun sets of a block stopped at the cap are 'not run (cap)'; H38's row named",
       not e38["complete"] and e38["undecided_by_reason"].get("undecided: not run (cap)", {}).get("sets") == 4
       and any("Phase 20 row" in k for k in e38["undecided_by_reason"]))
    ok("entries: strata 39 to 42 with open sets list them as not run in Phase 20 or are complete",
       all(p["entries"][s]["complete"] or any("strata 39 to 42" in k for k in p["entries"][s]["undecided_by_reason"]) for s in range(39, 43)))
    open(os.path.join(here, "s38_decision"), "w").write("skip ledger=P20.d1\n")
    rm(p20d, "E20_S38")
    p = S.phase20_entries(p14d, p17d, p20d, p16, p17dir, manf, True)
    ok("entries: a recorded skip lists S38's sets as 'not run (decision)'", p["entries"][38]["undecided_by_reason"].get("undecided: not run (decision)", {}).get("sets") == 5)
    os.remove(os.path.join(here, "s38_decision"))
    os.makedirs(os.path.join(here, "results")); open(os.path.join(here, "results", "NOT_RUN_CAP_E20_S38"), "w").write("x")
    p = S.phase20_entries(p14d, p17d, p20d, p16, p17dir, manf, True)
    ok("entries: a block the gate skipped (results/NOT_RUN_CAP_E20_S38) lists its sets as 'not run (cap)'",
       p["entries"][38]["undecided_by_reason"].get("undecided: not run (cap)", {}).get("sets") == 5)
    os.remove(os.path.join(here, "results", "NOT_RUN_CAP_E20_S38"))
    rows37b = dict(rows37); rows37b[B37[0]] = row(B37[0], "UNSAT", wall=9000, cegar=1000)
    mk(p20d, "E20_S37", rows37b, sets=B37)
    v1rows(2); r5 = dict(base); cal(r5)
    p = S.phase20_entries(p14d, p17d, p20d, p16, p17dir, manf, True)
    e37 = p["entries"][37]
    ok("entries: a second-solver-class closure without a checked class is named in the statement",
       e37["closed_without_class_check_phase20"].get("second_solver") == 2 and "without an agreement check of their class in V20" in e37["statement"])
    tcok = dict(clean=True, failed=[], off_pattern=[], hits=[])
    rl = S.rule(p, tcok)
    ok("programme rule: not met with an unchecked class or S38 incomplete", not rl["met"] and rl["unchecked_closures_37_38"])
    # conflicts: a row for a credited set and a non-representative set in E20_S37
    credF = next(F for F in by_s[37] if F not in open_ and key(F) not in roles)
    mk(p20d, "E20_S37", {**rows37, credF: row(credF, "UNSAT"), NONREP: row(NONREP, "UNSAT")}, sets=B37)
    p = S.phase20_entries(p14d, p17d, p20d, p16, p17dir, manf, True)
    notes = sorted(c["note"] for c in p["conflicts"])
    ok("conflicts: a Phase 20 row for a credited set and a non-representative set outside the controls",
       notes == ["Phase 20 row for a decided set", "non-representative set outside the controls"])
    mk(p20d, "E20_S37", {**rows37, B37[1]: solved(B37[1], sup=137)}, sets=B37)
    p = S.phase20_entries(p14d, p17d, p20d, p16, p17dir, manf, True)
    ok("hits: a SOLVED row of support 137 in a block is listed; the stratum has no statement",
       len(p["solved"]) == 1 and p["entries"][37]["statement"] is None)
    mk(p20d, "E20_S37", rows37, sets=B37, hits=["HIT_3.json"])
    p = S.phase20_entries(p14d, p17d, p20d, p16, p17dir, manf, True)
    ok("hits: HIT files of a budget-137 block without a SOLVED row are listed and withhold the statements (veto)",
       p["hits"] == ["E20_S37/HIT_3.json"] and p["entries"][37]["statement"] is None and any("HIT files without" in v for v in p["veto"]))
    mk(p20d, "E20_S37", rows37, sets=B37)
    mk(p20d, "E20_S38", {F: row(F, "UNSAT") for F in B38}, sets=B38)
    r6 = dict(base); r6[H38[0]] = row(H38[0], "UNSAT"); r6[H37[0]] = row(H37[0], "UNSAT"); cal(r6)
    p = S.phase20_entries(p14d, p17d, p20d, p16, p17dir, manf, True)
    rl = S.rule(p, tcok)
    ok("programme rule: met with TC, G20 at 37 and 38, both strata complete and no unchecked closure",
       rl["met"] and p["entries"][38]["statement"] and p["entries"][37]["statement"])
    ok("programme rule: not met without TC", not S.rule(p, dict(tcok, failed=[1]))["met"] and not S.rule(p, None)["met"])
    ok("entries: S37 uses the Phase 17 closure (1 on Phase 17's rows); no time class, nothing flagged",
       p["entries"][37]["source"]["p17"] == 1 and "1 on Phase 17's rows" in p["entries"][37]["statement"]
       and p["phase17_closures_by_time_class"] == {"neither": 1})
    FOLD["E17_T"]["rows"][P17S] = row(P17S, "ALL_REFUTED", pats=2, cores=1, wall=9000, cegar=1000)
    p = S.phase20_entries(p14d, p17d, p20d, p16, p17dir, manf, True)
    ok("Phase 17 closures by time rule: a second-solver-class Phase 17 closure with the class unchecked in V20 is named and blocks the rule",
       p["entries"][37]["closed_without_class_check_phase17"] == {"cegar": 0, "second_solver": 1}
       and "closed in Phase 17 of the second-solver class by recorded times" in p["entries"][37]["statement"]
       and not S.rule(p, tcok)["met"] and S.rule(p, tcok)["unchecked_closures_37_38"] == {"second_solver": 1}
       and p["phase17_closures_by_time_class"] == {"second_solver": 1})
    r8 = dict(r6)
    for F in G[39]["U"][:2]:
        r8[F] = row(F, "UNSAT", pats=2, wall=9000, cegar=1000)
    v1rows(3); cal(r8)
    p = S.phase20_entries(p14d, p17d, p20d, p16, p17dir, manf, True)
    ok("Phase 17 closures by time rule: with the class checked in V20 the rule is met",
       S.rule(p, tcok)["met"] and p["entries"][37]["closed_without_class_check_phase17"].get("second_solver", 0) == 0)
    FOLD["E17_T"]["rows"][P17S] = row(P17S, "ALL_REFUTED", pats=2, cores=1)
    v1rows(2); cal(r6)
    p = S.phase20_entries(p14d, p17d, p20d, p16, p17dir, manf, True)
    ok("veto: none in the passing state", p["veto"] == [] and p["entries"][37]["statement"] and S.rule(p, tcok)["met"])
    r9 = dict(r6); F40 = G[40]["U"][0]; r9[F40] = row(F40, "ALL_REFUTED", pats=2)
    rc, o = cal(r9)
    p = S.phase20_entries(p14d, p17d, p20d, p16, p17dir, manf, True)
    ok("veto: a G20 disagreement at s = 40 withholds the statements of 37 and 38 (exit 3) and the rule",
       rc == 3 and p["entries"][37]["statement"] is None and p["entries"][38]["statement"] is None and p["veto"] and not S.rule(p, tcok)["met"])
    F41 = G[41]["U"][1]; r9[F41] = solved(F41, sup=137)
    rc, o = cal(r9)
    ok("g20: a hit together with a disagreement exits 7 (alert and halt)", rc == 7)
    r9 = dict(r6); r9[H38[0]] = solved(H38[0], sup=137, valid=False)
    rc, o = cal(r9)
    p = S.phase20_entries(p14d, p17d, p20d, p16, p17dir, manf, True)
    ok("invalid: a SOLVED row of support 137 failing the re-check in E20_CAL exits 3 and vetoes",
       rc == 3 and len(o["invalid"]) == 1 and not o["hits"] and p["entries"][37]["statement"] is None and p["invalid"])
    cal(r6)
    mk(p20d, "E20_S38", {**{F: row(F, "UNSAT") for F in B38}, B38[0]: solved(B38[0], sup=136, valid=False)}, sets=B38)
    p = S.phase20_entries(p14d, p17d, p20d, p16, p17dir, manf, True)
    ok("invalid: in a block it is listed and withholds S37's statement", len(p["invalid"]) == 1 and p["entries"][37]["statement"] is None)
    mk(p20d, "E20_S38", {F: row(F, "UNSAT") for F in B38}, sets=B38)
    with open(os.path.join(p20d, "E20_S38", "shard_0.jsonl"), "a") as f:
        f.write(json.dumps({"freed": list(B38[1]), "status": "ERROR", "error": "second solver disagrees on a set closed with cores"}) + "\n")
    p = S.phase20_entries(p14d, p17d, p20d, p16, p17dir, manf, True)
    ok("veto: a second-solver disagreement noted in E20_S38's shard file withholds S37's statement",
       p["second_solver_disagreements"] == ["E20_S38"] and p["entries"][37]["statement"] is None)
    mk(p20d, "E20_S38", {F: row(F, "UNSAT") for F in B38}, sets=B38, code="other")
    p = S.phase20_entries(p14d, p17d, p20d, p16, p17dir, manf, True)
    ok("veto: an unclean E20_S38 withholds S37's statement", any("unclean" in v for v in p["veto"]) and p["entries"][37]["statement"] is None)
    mk(p20d, "E20_S38", {F: row(F, "UNSAT") for F in B38}, sets=B38)
    mk(p20d, "E20_TC", {TC[0]: solved(TC[0]), TC[1]: row(TC[1], "UNDECIDED", reason="second_solver_timeout")}, budget=138, sets=TC)
    p = S.phase20_entries(p14d, p17d, p20d, p16, p17dir, manf, True)
    ok("veto: a TC that did not pass withholds S37's statement", any("TC not passed" in v for v in p["veto"]) and p["entries"][37]["statement"] is None)
    mk(p20d, "E20_TC", {F: solved(F) for F in TC}, budget=138, sets=TC)
    p = S.phase20_entries(p14d, p17d, p20d, p16, p17dir, manf, True)
    ok("veto: restored state passes again", p["veto"] == [] and S.rule(p, tcok)["met"])
    r11 = dict(r6); r11[H38[0]] = solved(H38[0], sup=137)
    mk(p20d, "E20_CAL", r11, sets=CAL, hits=["HIT_7.json"])
    p = S.phase20_entries(p14d, p17d, p20d, p16, p17dir, manf, True)
    ok("hit: a valid hit on an H38 set (HIT file in E20_CAL) is listed; S37 keeps its statement, S38 has none, the rule is not met",
       p["veto"] == [] and p["entries"][37]["statement"] and p["entries"][38]["statement"] is None and len(p["solved"]) == 1
       and p["hits"] == ["E20_CAL/HIT_7.json"] and not S.rule(p, tcok)["met"])
    cal(r6)
    X17 = by_s[37][-2]                                       # credited in Q3, not in manifest17's C17 list
    FOLD["E17_T"]["rows"][X17] = row(X17, "ALL_REFUTED", pats=2, cores=1)     # a C17 row for it: a Phase 17 conflict
    p = S.phase20_entries(p14d, p17d, p20d, p16, p17dir, manf, True)
    ok("Phase 17 conflict: carried as a conflict (undecided), S37 incomplete",
       any(x["note"] == "Phase 17 conflict" and x["freed"] == list(X17) for x in p["conflicts"])
       and p["entries"][37]["status"].get("conflict") == 1 and not p["entries"][37]["complete"])
    del FOLD["E17_T"]["rows"][X17]
    base_ = {"strata": {str(s): {"statement": "x"} for s in S.STRATA}}
    S.withhold(base_, ["Q3 snapshot differs"])
    ok("withhold: input errors set every statement of 37 to 42 to None, with the reason",
       all(base_["strata"][str(s)]["statement"] is None and "Q3 snapshot" in base_["strata"][str(s)]["withheld"] for s in S.STRATA))
    # undecided counts (W2): every set without a deciding row
    r10 = {F: r for F, r in r6.items() if F != H37[0]}
    cal(r10)
    ok("undecided: an H37 set without a row counts", und("h37") == 1)
    r10[H37[0]] = row(H37[0], "INTERRUPTED"); cal(r10)
    ok("undecided: an H37 set with an INTERRUPTED row counts", und("h37") == 1)
    cal(r6); rm(p20d, "E20_S37")
    ok("undecided: s38 counts E20_S37's sets without a row (6) when E20_S37 did not run", und("s38") == 6)
    mk(p20d, "E20_S37", rows37, sets=B37)
    ok("undecided: 0 in the passing state", und("h37") == 0 and und("s38") == 0)
    # H sets of a CAL that ended at the cap
    mk(p20d, "E20_CAL", {F: r for F, r in r6.items() if F != H38[0]}, sets=CAL, missing=1, stop="CPU cap 900 h reached")
    p = S.phase20_entries(p14d, p17d, p20d, p16, p17dir, manf, True)
    ok("entries: an H set not reached by a CAL stopped at the cap is 'not run (cap)'",
       p["entries"][38]["undecided_by_reason"].get("undecided: not run (cap)", {}).get("list") == [list(H38[0])])
    cal(r6)
    r7 = dict(r6); r7.update(agree_rows(38, undecided=7)); cal(r7)
    p = S.phase20_entries(p14d, p17d, p20d, p16, p17dir, manf, True)
    ok("statements: a complete stratum with Phase 20 rows and an inconclusive G20 has no statement",
       p["entries"][38]["complete"] and p["entries"][38]["g20"] == "inconclusive" and p["entries"][38]["statement"] is None and not S.rule(p, tcok)["met"])
    p = S.phase20_entries(p14d, p17d, p20d, p16, p17dir, manf, False)
    ok("entries without Phase 20 rows: S37 and S38 incomplete, no Phase 20 source",
       not p["entries"][37]["complete"] and p["entries"][37]["source"]["p20"] == 0)
    finish("T20_SYNTH_OK")


if __name__ == "__main__":
    if sys.argv[1] == "real":
        real(*sys.argv[2:8])
    elif sys.argv[1] == "synth":
        synth(sys.argv[2])
    else:
        sys.exit("usage: see the docstring")
