"""summarize20.py -- reports of Phase 20 (PREREG_phase20.md Sections 4 to 7): the k = 6 rebuild of R, strata 37 and 38.

Usage (P14D = campaign/phase14_cores, P17D = campaign/phase17_cores, P20D = campaign/phase20_cores, P16DIR =
campaign/phase16_r6, P17DIR = campaign/phase17_closure, MAN20 = campaign/phase20_strata/sets20/manifest20.json):
  python summarize20.py cleanq P20D NAME MAN20       as summarize17's cleanq with Phase 20's header expectations (budget from
                                                    manifest20).  Exit 0 clean, 6 clean but HIT files, 3 missing sets,
                                                    2 unclean, 4 header mismatch.
  python summarize20.py tc P20D P16DIR MAN20        TC: every E20_TC set SOLVED with a valid support-138 scheme on R's pattern.
                                                    Exit 0 pass; 4 a scheme of support <= 137 (a hit); 5 a support-138
                                                    scheme off R's pattern (alerted; TC fails); 3 another failure; 2 unclean.
  python summarize20.py g20 P20D P17D P16DIR MAN20  G20 per stratum 37 to 42, the C2_Q3 checks of the known-hard sets, and
                                                    V20's classes.  Exit 0; 3 on a disagreement or an invalid SOLVED
                                                    row of support <= 137; 7 the same with a hit; 4 on a hit; 2 unclean.
  python summarize20.py project P20D P14D P16DIR MAN20 CAP_H W NAME
                                                    the gate of E20_S37 or E20_S38 (Section 4).  Exit 0 fits, 1 does not.
  python summarize20.py undecided P20D MAN20 WHAT   WHAT h37: undecided H37 sets; s38: undecided sets of E20_S37, H37, H38.
  python summarize20.py interrupted P20D NAME       CPU of the INTERRUPTED and ERROR rows of a folder (all attempts).
  python summarize20.py strata P14D P17D P20D P16DIR P17DIR MAN20 OUT
                                                    the report: Phase 17's report (summarize17.strata, unchanged) with the
                                                    entries of the strata 37 to 42 recomputed with Phase 20's rows, and a
                                                    'phase20' section.  Exit 3 on a SOLVED row of support <= 137 failing the
                                                    exact re-check or a second-solver disagreement in an E20_ folder (halt);
                                                    5 if an input differs from manifest20 or the copy's limits differ
                                                    (statements withheld); 2 on SOLVED rows of support <= 137, HIT files of
                                                    budget-137 folders or conflicting rows; else 0.
  python summarize20.py regress P14D P17D P20D P16DIR P17DIR MAN20 OUT
                                                    with no Phase 20 row: summarize17's report equals the Phase 17 report of
                                                    ledger 627, and this script's strata 37 to 42 equal summarize17's in the
                                                    common fields.  Exit 0 if equal, 1 if not.
An error exits 9.
"""
import glob, hashlib, json, math, os, sys
from itertools import combinations

HERE = os.path.dirname(os.path.abspath(__file__))
P17DIR_DEFAULT = os.path.join(HERE, "..", "phase17_closure")
sys.path.insert(0, P17DIR_DEFAULT)
import summarize17 as S17  # noqa: E402

S13, S14, S16 = S17.S13, S17.S14, S17.S16
REFUTED, decided, credited = S16.REFUTED, S16.decided, S16.credited
CODE20 = "d173a4bfecc0c979b0daa14d4ba88688a29287302f386388e70fc6c1c9106ea6"
REPORT17_SHA = "3583ebb50ffce1d78a1acdbdea0b8aea16dad3c47a83b1219cc284254e0bdffd"
STRATA = tuple(range(37, 43))
BLOCKS = ("E20_TC", "E20_CAL", "E20_S37", "E20_S38")
CONTROL_ROLES = ("TC", "TC_IMG", "G20_U", "G20_A_COST", "G20_A_RAND", "G20_IMG")
G20_ROLES = ("G20_U", "G20_A_COST", "G20_A_RAND", "G20_IMG")
RANDOM_ROLES = ("G20_U", "G20_A_RAND")
G20_MIN_DECIDED, G20_MIN_AR, CLASS_MIN, CLASS_MIN_G20 = 12, 4, 5, 2
OLD_XCORE, OLD_CEGAR = 3600, 6000            # the class thresholds (old limits), seconds
SECOND, CEGAR = "second_solver", "cegar"
RHO_DEFAULT = {"UNSAT": 1.40, "ALL_REFUTED": 5.0}
T_MIN_H, RESERVE_H, PILOT_CAP_H = 15.0, 768.0, 600.0
U_S36_FOLDER = "E16_S36"


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def key(F):
    return ",".join(map(str, F))


def unkey(k):
    return tuple(map(int, k.split(",")))


def load20(manf):
    return json.load(open(manf))


def controls20():
    return json.load(open(os.environ.get("P20_CONTROLS") or os.path.join(HERE, "..", "phase20_cores", "controls.json")))["code_sha256"]


def clean20(qdir, man20):
    """(ok, summary, final rows, info) of an E20_ folder: summarize13's summary, Phase 20's header expectations."""
    name = os.path.basename(qdir)
    S = S13.summarize(qdir)
    hdrs, by, _ = S14.final_rows(qdir)
    hp = S["params"] or {}
    code = controls20()
    f = man20["files"].get(name)
    hdr_ok = bool(f) and code == CODE20 and (hp.get("scheme") == "R" and hp.get("K") == 6 and hp.get("budget") == f["budget"]
                                              and hp.get("cap") == 5000 and hp.get("code_sha256") == code
                                              and hp.get("sets_file") == name + ".json" and hp.get("sets_sha256") == f["sets_sha256"])
    no_x = sum(1 for r in by.values() if r["status"] in REFUTED and (r.get("cores") or 0) > 0 and r.get("xcheck_cores") != "UNSAT")
    ok_nohit = (bool(hp) and hdr_ok and S["headers_consistent"] and S["shards_with_header"] == list(range(hp.get("nshards", 0)))
                and not S["conflicting_duplicates"] and no_x == 0)
    ok = ok_nohit and ((bool(f) and f["budget"] == 138) or not S["hit_files"])
    return ok, S, by, dict(header_ok=hdr_ok, code_sha256=code, rows_with_cores_without_xcheck_unsat=no_x,
                           clean_but_hit_files=ok_nohit and not ok)


def rows20(p20d, name):
    qdir = os.path.join(p20d, name)
    if not glob.glob(os.path.join(qdir, "shard_*.jsonl")):
        return {}
    return S14.final_rows(qdir)[1]


def finished(r):
    return r["status"] not in ("INTERRUPTED", "ERROR")


def time_after_cegar(r):
    return (r.get("wall_s") or 0) - (r.get("cegar_s") or 0) if r.get("cegar_s") is not None else None


def classes_of(r):
    """The classes of a deciding row by its recorded times: second solver if its time after the cegar step exceeds the old
    XCORE limit, cegar if its cegar time exceeds the old CEGAR_TIME_LIMIT."""
    out = []
    t = time_after_cegar(r)
    if t is not None and t > OLD_XCORE:
        out.append(SECOND)
    if (r.get("cegar_s") or 0) > OLD_CEGAR:
        out.append(CEGAR)
    return out


def hits_of(r):
    if r["status"] != "SOLVED":
        return []
    return [dict(freed=list(r["freed"]), kind=k, support=s) for k, s, v in S16.solved_kinds(r) if v and s <= 137]


def invalid_of(r):
    """SOLVED patterns of a row that claim a support of at most 137 but fail the exact re-check (a registered halt)."""
    if r["status"] != "SOLVED":
        return []
    return [dict(freed=list(r["freed"]), kind=k, support=s) for k, s, v in S16.solved_kinds(r) if not v and s <= 137]


def usable(f):
    """An E20_ folder clean by Section 5's definition: clean, or clean except for HIT files (a hit is reported, its SOLVED row
    keeps its own stratum incomplete)."""
    return bool(f.get("clean") or f.get("clean_but_hit_files"))


def is_stop_cap(qdir):
    p = os.path.join(qdir, "STOP")
    return os.path.isfile(p) and open(p, errors="replace").read().startswith("CPU cap")


def cpu_h_of(d, names):
    return sum(json.load(open(f))["cpu_s"] for n in names for f in glob.glob(os.path.join(d, n, "cpu_*.json"))) / 3600


def e20_names(p20d):
    return sorted(os.path.basename(d) for d in glob.glob(os.path.join(p20d, "E20_*")) if os.path.isdir(d))


def ctx(p16dir):
    man16, auts, sR, canon = S16.load_man(os.path.join(p16dir, "sets16", "manifest16.json"))
    q3, snapsha = S16.load_snap(os.path.join(p16dir, "q3snap.json.gz"))
    s_of = lambda F: sum(sR[i] for i in F)
    return man16, canon, q3, snapsha, s_of


# ---------------------------------------------------------------------------------------------------- cleanq, interrupted
def cleanq(p20d, name, manf):
    m = load20(manf)
    ok, S, by, info = clean20(os.path.join(p20d, name), m)
    print(json.dumps(dict(qdir=name, clean=ok, **info, missing=S["missing_count"], status=S["all"]["status"])))
    if not info["header_ok"]:
        return 4
    if not (ok or info["clean_but_hit_files"]):
        return 2
    if S["missing_count"]:
        return 3
    return 6 if info["clean_but_hit_files"] else 0


def interrupted(p20d, name):
    return S17.interrupted(p20d, name)


# ---------------------------------------------------------------------------------------------------- TC
def tc(p20d, p16dir, manf):
    m = load20(manf)
    qdir = os.path.join(p20d, "E20_TC")
    ok, S, by, info = clean20(qdir, m)
    sets = [tuple(F) for F in json.load(open(os.path.join(os.path.dirname(manf), "E20_TC.json")))]
    res = dict(qdir="E20_TC", clean=ok, **info, rows=[], hits=[], off_pattern=[], failed=[])
    for F in sets:
        r = by.get(F)
        kinds = S16.solved_kinds(r) if r and r["status"] == "SOLVED" else []
        row = dict(freed=list(F), status=r["status"] if r else None, kinds=[[k, s, v] for k, s, v in kinds])
        res["rows"].append(row)
        if any(v and s <= 137 for k, s, v in kinds):
            res["hits"].append(row)
        if any(v and k == "new" and s <= 138 for k, s, v in kinds):
            res["off_pattern"].append(row)
        if not any(v and k == "R" and s == 138 for k, s, v in kinds):
            res["failed"].append(row)
    print(json.dumps(res))
    if res["hits"]:
        return 4
    if res["off_pattern"]:
        return 5
    if not ok:
        return 2
    return 3 if res["failed"] else 0


# ---------------------------------------------------------------------------------------------------- G20 and V20
def g20_eval(p20d, p17d, p16dir, manf):
    m = load20(manf)
    man16, canon, q3, snapsha, s_of = ctx(p16dir)
    qdir = os.path.join(p20d, "E20_CAL")
    if glob.glob(os.path.join(qdir, "shard_*.jsonl")):
        ok, S, by, info = clean20(qdir, m)
    else:
        ok, by = False, {}
    roles = m["roles"]
    out = dict(clean=ok, strata={}, disagree=[], hits=[], invalid=[], h_checks=[], v20={})
    ev = {SECOND: [], CEGAR: []}
    for s in STRATA:
        out["strata"][s] = dict(sets=0, decided=0, ar_controls=0, ar_decided=0, agree=0, disagree=0, not_decided=[], costliest=[],
                                random_pairs=[], images=[])
    for k, role in sorted(roles.items()):
        if role not in G20_ROLES:
            continue
        F = unkey(k); c = canon(F); s = s_of(c); e = out["strata"][s]
        e["sets"] += 1
        is_ar = role in ("G20_A_COST", "G20_A_RAND")
        e["ar_controls"] += is_ar
        r = by.get(F)
        if r is not None:
            out["hits"] += hits_of(r); out["invalid"] += invalid_of(r)
        q = credited(q3, c)
        if r is None or not decided(r) or q is None:
            e["not_decided"].append(dict(freed=list(F), status=r["status"] if r else None, reason=S17.reason_of(r) if r else "no row"))
            continue
        e["decided"] += 1; e["ar_decided"] += is_ar
        more = q.get("cap_reason") is None and r.get("patterns") is not None and q.get("patterns") is not None and r["patterns"] > q["patterns"]
        if r["status"] != q["status"] or more:
            e["disagree"] += 1
            out["disagree"].append(dict(freed=list(F), role=role, new=r["status"], q3=q["status"], patterns_new=r.get("patterns"),
                                        patterns_q3=q.get("patterns")))
            continue
        e["agree"] += 1
        for cl in classes_of(r):
            ev[cl].append(dict(freed=list(F), source="G20"))
        pair = dict(freed=list(F), role=role, status=r["status"], cpu_s=r.get("cpu_s"), q3_cpu_s=q["cpu_s"])
        (e["costliest"] if role == "G20_A_COST" else e["random_pairs"] if role in RANDOM_ROLES else e["images"]).append(pair)
    for s, e in out["strata"].items():
        need = min(G20_MIN_DECIDED, e["sets"]); need_ar = min(G20_MIN_AR, e["ar_controls"])
        e["result"] = ("disagreement" if e["disagree"] else
                       "pass" if (e["sets"] and e["decided"] >= need and e["ar_decided"] >= need_ar) else "inconclusive")
    for k, h in sorted(m["known_hard"].items()):
        role = roles.get(k)
        if role not in ("H37", "H38"):
            continue
        F = unkey(k); r = by.get(F); c2 = h.get("c2")
        if r is not None:
            out["hits"] += hits_of(r); out["invalid"] += invalid_of(r)
        if r is None or not decided(r) or not c2 or c2["status"] not in REFUTED + ("SOLVED",) or c2.get("reason"):
            continue
        agree = r["status"] == c2["status"]
        out["h_checks"].append(dict(freed=list(F), new=r["status"], c2=c2["status"], agree=agree))
        if not agree:
            out["disagree"].append(dict(freed=list(F), role=role, new=r["status"], c2_q3=c2["status"]))
    v1 = S14.final_rows(os.path.join(p17d, "E17_V1"))[1] if glob.glob(os.path.join(p17d, "E17_V1", "shard_*.jsonl")) else {}
    for F, r in sorted(v1.items()):
        q = credited(q3, canon(F))
        if decided(r) and q is not None and r["status"] == q["status"]:
            for cl in classes_of(r):
                ev[cl].append(dict(freed=list(F), source="V1"))
    for cl, rows in ev.items():
        ng = sum(1 for x in rows if x["source"] == "G20")
        out["v20"][cl] = dict(rows=len(rows), g20_rows=ng, v1_rows=len(rows) - ng,
                              checked=len(rows) >= CLASS_MIN and ng >= CLASS_MIN_G20, evidence=rows)
    return out


def g20(p20d, p17d, p16dir, manf):
    out = g20_eval(p20d, p17d, p16dir, manf)
    print(json.dumps(out))
    if out["disagree"] or out["invalid"]:
        return 7 if out["hits"] else 3          # a disagreement or an invalid SOLVED row halts, a hit among them included
    if out["hits"]:
        return 4
    return 0 if out["clean"] else 2


# ---------------------------------------------------------------------------------------------------- projection
def q3_stats(q3, s_of, s):
    rows = [r for F, r in q3.items() if s_of(F) == s]
    n = len(rows)
    st = {k: [r["cpu_s"] for r in rows if r["status"] == k and r.get("cap_reason") is None] for k in REFUTED}
    mean = {k: (sum(v) / len(v) if v else 0.0) for k, v in st.items()}
    a = len(st["ALL_REFUTED"]) / n
    u = (n - len(st["UNSAT"]) - len(st["ALL_REFUTED"])) / n
    return dict(n=n, mean=mean, a=a, u=u)


def undecided_rows_all(p20d):
    out = []
    for name in e20_names(p20d):
        for r in rows20(p20d, name).values():
            if finished(r) and not decided(r):
                out.append(r)
    return out


def used_h(p20d):
    e20 = cpu_h_of(p20d, e20_names(p20d))
    rh_dir = os.path.join(HERE, "..", "phase20_rehearsal")
    rh = cpu_h_of(rh_dir, e20_names(rh_dir)) if os.path.isdir(rh_dir) else 0.0
    pf = os.path.join(HERE, "cert", "cpu.json")
    pilot = json.load(open(pf))["cpu_s"] / 3600 if os.path.isfile(pf) else 0.0
    ended = os.path.isfile(os.path.join(HERE, "cert", "ENDED"))
    reserve = 0.0 if ended else max(0.0, PILOT_CAP_H - pilot)
    return dict(e20=round(e20, 2), rehearsal=round(rh, 2), pilot=round(pilot, 2), pilot_reserve=round(reserve, 2),
                total=round(e20 + rh + pilot + reserve, 2))


def project_terms(p20d, p14d, p16dir, manf, name):
    m = load20(manf)
    man16, canon, q3, snapsha, s_of = ctx(p16dir)
    s = int(name[-2:])
    qs = q3_stats(q3, s_of, s)
    todo = [tuple(F) for F in json.load(open(os.path.join(os.path.dirname(manf), name + ".json")))]
    done = {F for F, r in rows20(p20d, name).items() if finished(r)}
    todo = [F for F in todo if F not in done]
    terms = dict(question=name, s=s, sets_left=len(todo), q3=qs)
    rho = {}
    prev = {F: r for F, r in rows20(p20d, "E20_S37").items() if finished(r)} if s == 38 else {}
    if s == 37 or not prev:
        # S37's rule; also E20_S38's when E20_S37 has no finished row (skipped by decision or not run at the cap)
        r36 = S14.final_rows(os.path.join(p14d, U_S36_FOLDER))[1]
        fin36 = [r for r in r36.values() if finished(r)]
        u36 = sum(1 for r in fin36 if not decided(r)) / max(1, len(fin36))
        u = max(qs["u"], u36)
        terms["u_terms"] = dict(q3=qs["u"], e16_s36=u36, rule="s37")
        cal = rows20(p20d, "E20_CAL")
        for st in REFUTED:
            pairs = []
            for k, role in m["roles"].items():
                F = unkey(k)
                if role in RANDOM_ROLES and s_of(canon(F)) in (37, 38) and F in cal and decided(cal[F]) and cal[F]["status"] == st:
                    q = credited(q3, canon(F))
                    if q is not None and q["status"] == st:
                        pairs.append((cal[F].get("cpu_s") or 0, q["cpu_s"]))
            den = sum(b for a_, b in pairs)
            rho[st] = sum(a_ for a_, b in pairs) / den if len(pairs) >= 3 and den > 0 else RHO_DEFAULT[st]
            terms.setdefault("rho_pairs", {})[st] = len(pairs)
    else:
        n = len(prev); k = sum(1 for r in prev.values() if not decided(r))
        up = k / n
        se = math.sqrt(up * (1 - up) / n)
        u = max(qs["u"], up + se)
        terms["u_terms"] = dict(q3=qs["u"], previous_block=up, se=se, previous_rows=n, rule="s38")
        qp = q3_stats(q3, s_of, s - 1)
        for st in REFUTED:
            c = [r.get("cpu_s") or 0 for r in prev.values() if decided(r) and r["status"] == st]
            rho[st] = (sum(c) / len(c) / qp["mean"][st]) if len(c) >= 3 and qp["mean"][st] > 0 else RHO_DEFAULT[st]
            terms.setdefault("rho_rows", {})[st] = len(c)
    und = undecided_rows_all(p20d)
    T = max(T_MIN_H, (sum(r.get("cpu_s") or 0 for r in und) / len(und) / 3600) if und else 0.0)
    a = qs["a"]
    per_s = (1 - a - u) * qs["mean"]["UNSAT"] * rho["UNSAT"] + a * qs["mean"]["ALL_REFUTED"] * rho["ALL_REFUTED"] + u * T * 3600
    proj = len(todo) * per_s / 3600
    terms.update(u=u, a=a, rho=rho, T_h=T, undecided_rows_so_far=len(und), per_set_s=round(per_s, 1), projection_h=round(proj, 1),
                 expected_undecided=round(len(todo) * u, 1))
    return terms


def project(p20d, p14d, p16dir, manf, cap_h, w, name):
    t = project_terms(p20d, p14d, p16dir, manf, name)
    u = used_h(p20d)
    fits = u["total"] + 1.2 * t["projection_h"] + RESERVE_H <= cap_h
    t.update(used=u, reserve_h=RESERVE_H, cap_h=cap_h, w=w, fits=fits)
    print(json.dumps(t))
    return 0 if fits else 1


def undecided(p20d, manf, what):
    """Sets without a deciding row (no row, an INTERRUPTED or ERROR row, or a finished row that does not decide): of H37
    (WHAT h37), or of H37, H38 and E20_S37's set file (WHAT s38).  Prints the total; the parts go to stderr."""
    m = load20(manf)
    cal = rows20(p20d, "E20_CAL")
    roles = ("H37",) if what == "h37" else ("H37", "H38")
    parts = {}
    for k, role in m["roles"].items():
        if role in roles:
            r = cal.get(unkey(k))
            w = "no row" if r is None else ("unfinished" if not finished(r) else "finished, not deciding" if not decided(r) else None)
            if w:
                parts[role + ": " + w] = parts.get(role + ": " + w, 0) + 1
    if what == "s38":
        rows = rows20(p20d, "E20_S37")
        for F in json.load(open(os.path.join(os.path.dirname(manf), "E20_S37.json"))):
            r = rows.get(tuple(F))
            w = "no row" if r is None else ("unfinished" if not finished(r) else "finished, not deciding" if not decided(r) else None)
            if w:
                parts["E20_S37: " + w] = parts.get("E20_S37: " + w, 0) + 1
    print(sum(parts.values()))
    print(json.dumps(dict(what=what, parts=parts)), file=sys.stderr)
    return 0


# ---------------------------------------------------------------------------------------------------- report
def stmt(s, fc, src, closed20, nc17, nc20):
    scope = "over every field" if fc == "every field" else f"(field class: {fc})"
    t = (f"no scheme of rank at most 23 (freed products may vanish) and support at most 137 {scope} keeps exactly the supports of "
         f"the 17 products of R outside any freed sextuple whose supports in R sum to {s} (uncertified UNSAT answers of one solver "
         f"with the second-solver checks of PREREG_phase16.md Section 3; {src['q3']} of the representatives rest on Phase 13 Q3's "
         f"rows and instrument, {src['p16']} on Phase 16's rows, {src['p17']} on Phase 17's rows and {src['p20']} on Phase 20's rows")
    if src["p17"] or src["p20"]:
        lim = ", ".join(f"{k} {v}" for k, v in S17.LIMITS.items())
        t += (f", the rows of Phases 17 and 20 obtained with the limits of PREREG_phase17.md Section 2 ({lim} s; code SHA-256 "
              f"{CODE20[:16]}...)")
    x = [f"{v} sets closed in Phase 17 of the {c.replace('_', '-')} class by recorded times, without an agreement check of that class in V20"
         for c, v in nc17.items() if v]
    x += [f"{v} {c.replace('_', '-')}-class sets of Phase 20 without an agreement check of their class in V20" for c, v in nc20.items() if v]
    if x:
        t += "; closed: " + ", ".join(x)
    if closed20:
        t += "; list digest of Phase 20's closures " + hashlib.sha256(json.dumps([list(F) for F, r in closed20]).encode()).hexdigest()[:16] + "..."
    return t + ")"


def phase20_entries(p14d, p17d, p20d, p16dir, p17dir, manf, with20=True):
    m = load20(manf)
    man17 = S17.load17(os.path.join(p17dir, "sets17", "manifest17.json"))
    man16, canon, q3, snapsha, s_of = ctx(p16dir)
    new, folders17, hits17, solved17, conflicts17, replaced = S17.combine(p14d, p17d, man16, man17, canon, True)
    reps = sorted({canon(F) for F in combinations(range(23), 6)})
    roles = m["roles"]
    folders, hits, solved, conflicts, new20, invalid, sd = {}, [], [], [], {}, [], []
    for x in conflicts17:                       # Phase 17's conflicts (none at ledger 627) stay undecided, as in summarize17
        conflicts.append(dict(freed=sorted(x["freed"]), rows=x.get("rows"), note="Phase 17 conflict"))
    for name in (BLOCKS if with20 else ()):
        qdir = os.path.join(p20d, name)
        if not glob.glob(os.path.join(qdir, "shard_*.jsonl")):
            continue
        ok, S, by, info = clean20(qdir, m)
        folders[name] = dict(clean=ok, **info, rows=len(by), status=S["all"]["status"], cpu_h=S["cpu_h_shards"], hit_files=S["hit_files"],
                             stopped_at_cap=is_stop_cap(qdir))
        if m["files"][name]["budget"] == 137:
            hits += [name + "/" + h for h in S["hit_files"]]
        if S17.second_disagrees(qdir):
            sd.append(name)
        for F, r in by.items():
            role = roles.get(key(F))
            if r["status"] == "SOLVED":
                for h in hits_of(r):
                    solved.append(dict(qdir=name, freed=list(F), role=role, support=h["support"], kind=h["kind"]))
                invalid += [dict(x, qdir=name, role=role) for x in invalid_of(r)]
            if role in CONTROL_ROLES:
                continue
            c = canon(F)
            if c != tuple(sorted(F)):
                conflicts.append(dict(freed=list(F), rows=[name], note="non-representative set outside the controls"))
                continue
            if credited(q3, c) or (c in new and decided(new[c][1])):
                conflicts.append(dict(freed=list(F), rows=[new[c][0] if c in new else "Q3", name], note="Phase 20 row for a decided set"))
                continue
            new20[c] = (name, r)
    g = g20_eval(p20d, p17d, p16dir, manf) if with20 else None
    cset = {tuple(sorted(x["freed"])) for x in conflicts}
    v20 = (g or {}).get("v20", {})
    unchecked20 = {c for c in (SECOND, CEGAR) if not v20.get(c, {}).get("checked")}
    capcut = {n for n, f in folders.items() if f.get("stopped_at_cap")}
    capcut |= {n for n in BLOCKS if os.path.isfile(os.path.join(HERE, "results", "NOT_RUN_CAP_" + n))}
    tcres = None
    if with20 and glob.glob(os.path.join(p20d, "E20_TC", "shard_*.jsonl")):
        rc, txt = S17.quiet(tc, p20d, p16dir, manf)
        tcres = dict(json.loads(txt), exit=rc) if txt else dict(exit=rc)
    # Section 5: no Phase 20 row is used after a G20 or H disagreement, a second-solver disagreement, a failed TC, an unclean
    # E20_ folder or a SOLVED row of support <= 137 that fails the exact re-check; statements with Phase 20 rows are withheld
    veto = []
    if g and g.get("disagree"):
        veto.append("G20 or H disagreements: %d" % len(g["disagree"]))
    if sd:
        veto.append("second-solver disagreement in " + ", ".join(sd))
    if tcres is not None and tcres.get("exit") != 0:
        veto.append("TC not passed (exit %s)" % tcres.get("exit"))
    # Section 5's unclean (headers, shards, duplicates, cores without the second solver's UNSAT); HIT files are reported
    uncl = sorted(n for n, f in folders.items() if not usable(f))
    if uncl:
        veto.append("unclean E20_ folders: " + ", ".join(uncl))
    for name, f in sorted(folders.items()):
        if m["files"][name]["budget"] == 137 and f["hit_files"] and not any(x["qdir"] == name for x in solved):
            veto.append("HIT files without a SOLVED row of support <= 137 in " + name)
    inv = invalid + ((g or {}).get("invalid") or [])
    if inv:
        veto.append("SOLVED rows of support <= 137 failing the exact re-check: %d" % len(inv))
    decision = set()
    for n, fn in (("E20_S37", "s37_decision"), ("E20_S38", "s38_decision")):
        p = os.path.join(HERE, fn)
        if os.path.isfile(p) and open(p).read().startswith("skip"):
            decision.add(n)
    block_of = {}
    for name in ("E20_S37", "E20_S38"):
        for F in json.load(open(os.path.join(os.path.dirname(manf), name + ".json"))):
            block_of[tuple(F)] = name
    for k, role in roles.items():
        if role in ("H37", "H38"):
            block_of[unkey(k)] = "E20_CAL"
    entries = {}
    for s in STRATA:
        group = [F for F in reps if s_of(F) == s]
        src = {"q3": 0, "p16": 0, "p17": 0, "p20": 0, "none": 0}; st = {}; refuted = []; used = set(); closed17 = []; closed20 = []
        why = {}
        for F in group:
            if F in cset:
                src["none"] += 1; st["conflict"] = st.get("conflict", 0) + 1; continue
            if F in new and decided(new[F][1]):
                name, r = new[F]; used.add(name)
                if name.startswith("E17_"):
                    src["p17"] += 1; closed17.append((F, r))
                else:
                    src["p16"] += 1
            elif credited(q3, F):
                r = q3[F]; src["q3"] += 1
            elif F in new20 and decided(new20[F][1]):
                name, r = new20[F]; used.add(name); src["p20"] += 1; closed20.append((F, r))
            else:
                src["none"] += 1; st["undecided"] = st.get("undecided", 0) + 1
                if F in new20:
                    r20 = new20[F][1]
                    w = ("interrupted or errored in Phase 20 (%s)" % r20["status"]) if not finished(r20) else S17.reason_of(r20) + " (Phase 20 row)"
                elif s >= 39:
                    w = "not run in Phase 20 (strata 39 to 42)"
                elif block_of.get(F) in decision:
                    w = "not run (decision)"
                elif block_of.get(F) in capcut:
                    w = "not run (cap)"
                else:
                    w = "no row yet"
                why.setdefault("undecided: " + w, []).append(list(F))
                continue
            st[r["status"]] = st.get(r["status"], 0) + 1
            if r["status"] == "ALL_REFUTED":
                refuted.append(r)
        complete = (src["none"] == 0 and set(st) <= set(REFUTED)
                    and all((folders17.get(u) or {}).get("clean") if u in folders17 else usable(folders.get(u) or {}) for u in used))
        g20s = ((g or {}).get("strata") or {}).get(s, {}).get("result")
        stmt_ok = complete and (src["p20"] == 0 or (g20s == "pass" and not veto))
        fc, covers = S13.field_class(refuted)
        # every row of code d173a4bf... that a statement uses, Phase 17's closures included, is classified by Section 5's time rule
        nc17 = {c: sum(1 for F, r in closed17 if c in classes_of(r)) for c in sorted(unchecked20)}
        nc20 = {c: sum(1 for F, r in closed20 if c in classes_of(r)) for c in sorted(unchecked20)}
        entries[s] = dict(representatives=len(group), source=src, status=st, folders=sorted(used), complete=complete,
                          g20=g20s, field_class=fc if complete else None,
                          statement=stmt(s, fc, src, closed20, nc17, nc20) if stmt_ok else None,
                          closed_by_phase17=len(closed17), closed_by_phase20=len(closed20),
                          closed_without_class_check_phase17=nc17, closed_without_class_check_phase20=nc20,
                          undecided_by_reason={k: dict(sets=len(v), list=v) for k, v in sorted(why.items())})
    p17cls = {}
    for F, (name, r) in new.items():
        if name.startswith("E17_") and decided(r):
            c = "+".join(classes_of(r)) or "neither"
            p17cls[c] = p17cls.get(c, 0) + 1
    return dict(entries=entries, folders=folders, hits=hits, solved=solved, conflicts=conflicts, g20=g, unchecked20=sorted(unchecked20),
                phase17_closures_by_time_class=p17cls, veto=veto, invalid=inv, second_solver_disagreements=sd, tc=tcres)


def check_inputs(p14d, p17d, p16dir, p17dir, manf):
    m = load20(manf)
    err = []
    for rel, h in m["phase16_shards"].items():
        f = os.path.join(p14d, *rel.split("/"))
        if not os.path.isfile(f) or sha(f) != h:
            err.append("Phase 16 shard file differs: " + rel)
    for rel, h in m["phase17_shards"].items():
        f = os.path.join(p17d, *rel.split("/"))
        if not os.path.isfile(f) or sha(f) != h:
            err.append("Phase 17 shard file differs: " + rel)
    now = {os.path.relpath(f, p17d).replace(os.sep, "/") for f in glob.glob(os.path.join(p17d, "E17_*", "shard_*.jsonl"))}
    if now != set(m["phase17_shards"]):
        err.append("Phase 17 shard files differ from manifest20's list")
    if sha(os.path.join(p16dir, "q3snap.json.gz")) != m["q3_snapshot_sha256"]:
        err.append("Q3 snapshot differs")
    if sha(os.path.join(p17dir, "sets17", "manifest17.json")) != m["manifest17_sha256"]:
        err.append("manifest17 differs")
    for name, f in m["files"].items():
        if sha(os.path.join(os.path.dirname(manf), name + ".json")) != f["sha256"]:
            err.append("set file differs: " + name)
    if S17.r14c_limits(os.path.join(HERE, "..", "phase20_cores")) != S17.LIMITS:
        err.append("limits of phase20_cores/r14c.py differ")
    return err


def rule(p, tcres):
    g = p["g20"] or {}
    gs = g.get("strata") or {}
    e37, e38 = p["entries"][37], p["entries"][38]
    unchecked = {}
    for e in (e37, e38):
        for f in ("closed_without_class_check_phase17", "closed_without_class_check_phase20"):
            for k, v in e[f].items():
                if v:
                    unchecked[k] = unchecked.get(k, 0) + v
    tc_ok = tcres is not None and not tcres.get("failed") and not tcres.get("off_pattern") and not tcres.get("hits") and tcres.get("clean")
    return dict(tc_passed=bool(tc_ok), g20_37=gs.get(37, {}).get("result"), g20_38=gs.get(38, {}).get("result"),
                disagreements=len(g.get("disagree") or []), no_hit=not (p["solved"] or p["hits"]),
                s37_complete=e37["complete"], s38_complete=e38["complete"], unchecked_closures_37_38=unchecked,
                veto=p.get("veto", []),
                met=bool(tc_ok and gs.get(37, {}).get("result") == "pass" and gs.get(38, {}).get("result") == "pass"
                         and not g.get("disagree") and not (p["solved"] or p["hits"]) and e37["complete"] and e38["complete"]
                         and not unchecked and not p.get("veto")))


def strata(p14d, p17d, p20d, p16dir, p17dir, manf, outp):
    tmp = outp + ".p17.json"
    S17.quiet(S17.strata, p14d, p17d, p16dir, os.path.join(p17dir, "sets17", "manifest17.json"), tmp)
    base = json.load(open(tmp)); os.remove(tmp)
    errors = check_inputs(p14d, p17d, p16dir, p17dir, manf)
    p = phase20_entries(p14d, p17d, p20d, p16dir, p17dir, manf, True)
    for s, e in p["entries"].items():
        base["strata"][str(s)] = e
    m = load20(manf)
    base["complete_strata"] = sorted(int(s) for s, v in base["strata"].items() if v.get("complete"))
    withhold(base, errors)
    tcres = p["tc"]
    base["phase20"] = dict(veto=p["veto"], invalid_solved=p["invalid"], second_solver_disagreements=p["second_solver_disagreements"],code_sha256=CODE20, manifest20_sha256=sha(manf), errors=errors, folders=p["folders"], hit_files=p["hits"],
                           solved_rows=p["solved"], conflicts=p["conflicts"], g20=p["g20"], unchecked_classes=p["unchecked20"],
                           phase17_closures_by_time_class=p["phase17_closures_by_time_class"],
                           tc=tcres, used=used_h(p20d),
                           interrupted_cpu_h={n: json.loads(S17.quiet(S17.interrupted, p20d, n)[1])["cpu_h"] for n in e20_names(p20d)},
                           roles={r: sum(1 for v in m["roles"].values() if v == r) for r in sorted(set(m["roles"].values()))},
                           programme_rule=rule(p, tcres))
    json.dump(base, open(outp, "w"), indent=1)
    if p["invalid"] or p["second_solver_disagreements"]:
        return 3
    if errors:
        return 5
    return 2 if (p["solved"] or p["hits"] or p["conflicts"]) else 0


def withhold(base, errors):
    """Statements of strata 37 to 42 are withheld when an input differs from manifest20 (check_inputs)."""
    if errors:
        for s in STRATA:
            e = base["strata"][str(s)]
            if e.get("statement"):
                e["statement"] = None
                e["withheld"] = "input errors: " + "; ".join(errors)


def regress(p14d, p17d, p20d, p16dir, p17dir, manf, outp):
    """With no Phase 20 row: summarize17's report equals the Phase 17 report of ledger 627 (the folders' CPU and the
    interrupted CPU left out), and this script's strata 37 to 42 equal summarize17's in the common fields."""
    tmp = outp + ".p17.json"
    S17.quiet(S17.strata, p14d, p17d, p16dir, os.path.join(p17dir, "sets17", "manifest17.json"), tmp)
    a = json.load(open(tmp)); os.remove(tmp)
    rf = os.path.join(p17dir, "results", "strata17_20261128T065654Z.json")
    b = json.load(open(rf))
    diffs = []
    if sha(rf) != REPORT17_SHA:
        diffs.append("the Phase 17 report differs from ledger 627")
    nocpu = lambda d: {k: {x: y for x, y in v.items() if x != "cpu_h"} for k, v in (d or {}).items()}
    for k in sorted(set(a) | set(b)):
        if k == "phase17":
            pa = {x: y for x, y in a[k].items() if x != "interrupted_cpu_h"}
            pb = {x: y for x, y in b[k].items() if x != "interrupted_cpu_h"}
            if pa != pb:
                diffs.append("phase17: " + ",".join(sorted(x for x in set(pa) | set(pb) if pa.get(x) != pb.get(x))))
        elif k == "folders":
            if nocpu(a.get(k)) != nocpu(b.get(k)):
                diffs.append(k)
        elif a.get(k) != b.get(k):
            diffs.append(k)
    p = phase20_entries(p14d, p17d, p20d, p16dir, p17dir, manf, False)
    for s, e in p["entries"].items():
        x = a["strata"][str(s)]
        mine = (e["representatives"], e["complete"], e["field_class"], e["closed_by_phase17"], e["source"]["q3"], e["source"]["p16"],
                e["source"]["p17"], e["source"]["none"], e["status"].get("undecided", 0))
        theirs = (x["representatives"], x["complete"], x["field_class"], x["closed_by_phase17"], x["source"]["q3"], x["source"]["p16"],
                  x["source"]["p17"], x["source"]["none"], x["status"].get("undecided", 0))
        if mine != theirs:
            diffs.append("stratum %d: %s != %s" % (s, mine, theirs))
    json.dump(dict(equal=not diffs, differences=diffs), open(outp, "w"), indent=1)
    print(json.dumps(dict(equal=not diffs, differences=diffs)))
    return 0 if not diffs else 1


if __name__ == "__main__":
    a = sys.argv
    try:
        if a[1] == "cleanq":
            sys.exit(cleanq(a[2], a[3], a[4]))
        if a[1] == "tc":
            sys.exit(tc(a[2], a[3], a[4]))
        if a[1] == "g20":
            sys.exit(g20(a[2], a[3], a[4], a[5]))
        if a[1] == "project":
            sys.exit(project(a[2], a[3], a[4], a[5], float(a[6]), int(a[7]), a[8]))
        if a[1] == "undecided":
            sys.exit(undecided(a[2], a[3], a[4]))
        if a[1] == "interrupted":
            sys.exit(interrupted(a[2], a[3]))
        if a[1] == "strata":
            sys.exit(strata(a[2], a[3], a[4], a[5], a[6], a[7], a[8]))
        if a[1] == "regress":
            sys.exit(regress(a[2], a[3], a[4], a[5], a[6], a[7], a[8]))
    except SystemExit:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        print("summarize20 error: %r" % (e,), file=sys.stderr)
        sys.exit(9)
    sys.exit("usage: see the docstring")
