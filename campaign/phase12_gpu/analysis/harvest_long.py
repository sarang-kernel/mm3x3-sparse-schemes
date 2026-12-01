"""harvest_long.py -- takes in the archive of one long-run job of Block 2 (PREREG_phase12.md, 'Futility reading and long
run'; jobs/b2_long_job.sh) and records what it holds (17 November 2026).

Usage: python harvest_long.py ARCHIVE.tgz JOB_ID [--root DIR] [--no-ledger]

Since 21 November 2026 the same steps take in the archive of the Q5 job of Phase 13 (PREREG_phase13.md, 'Q5';
jobs/q5_job.sh): its run id is P13Q5_uFFF-LLL_<UTC time> (units 100 to 108), its results root is
campaign/phase13_patterns/results/Q5 and its fragment phase13_<run id>.jsonl (method id P13.Q5). PROFILES below holds
what differs; unit numbers in B2_units.log are read with any number of digits.

1. Checks before writing anything: the archive's top folder is one run id matching one of PROFILES (B2L_uFF-LL_<UTC time>
   or P13Q5_uFFF-LLL_<UTC time>); no member is a link or
   leaves the run folder (also for backslash and drive names on Windows); the run folder and the ledger fragment do not
   exist yet (results are appended, never replaced); jobs.jsonl has a 'submitted' line for JOB_ID (with this run id or
   none) and no 'submitted' line gives this run id to another job.
2. Extracts into DIR/.<run id>.partial.<time> (DIR = the profile's root, or --root DIR) and renames it to DIR/<run id> (same
   volume) only after harvest.json is written. A failure leaves at most that hidden folder, which the report's globs skip
   and which does not block a re-run.
3. Reads run_info.txt (ladder exit and time), ctl_school.verdict (the control at the start of the job), B2_units.log (tries,
   return codes, hits, alarms, units not started) and each unit's stat.json and summary.json.
   A hit is a 'reported a hit' line, a try-level '!!! B2/r3_uKK_tryN' line, or a '!!!' block with a line starting with HIT.
   VERIFY_FAILED, BAD_SUMMARY, HITCHECK_ERROR, 'failed its exact checks' and 'rc 2 without summary.json' are alarms.
   Each try line's plus probability, cap, temperature range (when the line has one) and seed are compared with the profile
   and with 5300 + unit number; a difference is an alarm ('config mismatch'), and for P13Q5 a try line without a
   temperature range is one too. Each unit records its walk steps and whether they equal 262,144 x 30,000,000.
4. Writes <run id>/harvest.json, then appends an 'ended' line to jobs.jsonl and, unless --no-ledger, writes the ledger
   fragment campaign/phase11_methods/fragments/<profile frag><run id>.jsonl (method id from the profile: B2.long, as
   B2.rung1 and B2.rung2, or P13.Q5) for
   the lead to check and merge with ledger.py.
Prints one JSON line with the outcome.  Exit status 0, or 2 when the archive is refused or cannot be read; any other
error (for example a unit file that does not parse) ends with a traceback and status 1 and leaves at most the hidden
.<run id>.partial.<time> folder in the results root, which the report skips (look at it, then move it aside by hand)."""
import hashlib
import json
import os
import re
import sys
import tarfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
P12 = os.path.dirname(HERE)
FRAG = os.path.join(P12, "..", "phase11_methods", "fragments")
PROFILES = {
    "B2L": dict(rid_re=r"B2L_u(\d\d)-(\d\d)_\d{8}T\d{4}Z", method_id="B2.long", frag="phase12_",
                root=os.path.join(P12, "results", "B2", "long"), pplus=0.002, tmin=0.3, tmax=2.0,
                algorithm="long strict run of Block 2, one job (flip-graph walks on a GPU, plus transitions, modulo 3)",
                principle="PREREG_phase12.md 'Futility reading and long run'; scripts pinned in ledger entry 570"),
    "P13Q5": dict(rid_re=r"P13Q5_u(\d{3})-(\d{3})_\d{8}T\d{4}Z", method_id="P13.Q5", frag="phase13_",
                  root=os.path.join(P12, "..", "phase13_patterns", "results", "Q5"), pplus=0.0005, tmin=0.5, tmax=3.0,
                  algorithm="Phase 13 Q5: flip-graph walks on a GPU with G02's temperature range and plus probability, "
                            "fixed walk length (plus transitions, modulo 3)",
                  principle="PREREG_phase13.md question Q5; scripts pinned in the ledger (method id PREREG13.pin_Q5) before the job"),
}


def profile(rid):
    """The profile whose run-id pattern matches rid in full, or None."""
    for name, p in PROFILES.items():
        if re.fullmatch(p["rid_re"], rid):
            return name, p
    return None, None


ALARM = ("VERIFY_FAILED", "BAD_SUMMARY", "HITCHECK_ERROR", "failed its exact checks", "rc 2 without summary.json")


def die(msg):
    print(msg, file=sys.stderr)
    sys.exit(2)


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def members(tgz):
    """All members, checked before anything is written; returns (run id, members)."""
    try:
        with tarfile.open(tgz, "r:gz") as t:
            ms = t.getmembers()
    except (tarfile.TarError, OSError, EOFError) as e:
        die(f"cannot read {tgz}: {e!r}")
    tops = {m.name.split("/")[0] for m in ms}
    if len(tops) != 1 or profile(next(iter(tops)))[1] is None:
        die(f"archive top folder is not one run id: {sorted(tops)[:5]}")
    for m in ms:
        parts = m.name.split("/")
        if m.issym() or m.islnk() or not (m.isdir() or m.isfile()) or m.name.startswith("/") or ".." in parts \
                or any("\\" in p or ":" in p for p in parts):
            die(f"refused member {m.name!r}")
    return next(iter(tops)), ms


def extract(tgz, ms, dest):
    real = os.path.realpath(dest)
    with tarfile.open(tgz, "r:gz") as t:
        for m in ms:
            rel = m.name.split("/", 1)[1] if "/" in m.name else ""
            out = os.path.join(dest, *rel.split("/")) if rel else dest
            if os.path.commonpath([real, os.path.realpath(out)]) != real:
                die(f"refused member {m.name!r}")
            if m.isdir():
                os.makedirs(out, exist_ok=True)
            else:
                os.makedirs(os.path.dirname(out), exist_ok=True)
                with t.extractfile(m) as src, open(out, "wb") as f:
                    f.write(src.read())


def units_log(path):
    """Per unit: tries, rc, hit, alarms, notes. Lines without a 'B2/' or '!!!' prefix continue the last '!!!' block."""
    U = {}
    cur = None
    if not os.path.exists(path):
        return U
    for raw in open(path, encoding="utf-8", errors="replace"):
        line = raw.strip()
        if not line:
            continue
        m = re.match(r"!!! B2/r3_u(\d+)(_try\d)?: (.*)", line)
        if m:
            k = int(m.group(1)); u = U.setdefault(k, {}); cur = k
            u.setdefault("bang", []).append(line[:300])
            if m.group(2) or m.group(3).startswith("HIT"):
                u["hit"] = True
            for a in ALARM:
                if a in m.group(3):
                    u.setdefault("alarms", []).append(line[:300])
            continue
        m = re.match(r"B2/r3_u(\d+)(?:_try\d)?\b(.*)", line)
        if not m:
            if cur is not None:                         # continuation of a multi-line hitcheck payload
                u = U[cur]
                u.setdefault("bang", []).append(line[:300])
                if line.startswith("HIT"):
                    u["hit"] = True
                if any(a in line for a in ALARM):
                    u.setdefault("alarms", []).append(line[:300])
            continue
        cur = None
        k, rest = int(m.group(1)), m.group(2)
        u = U.setdefault(k, {})
        if re.match(r" try \d+ pplus", rest):
            u["tries"] = u.get("tries", 0) + 1
            c = re.match(r" try (\d+) pplus (\S+) cap (\d+)(?: T (\S+)-(\S+))? seed (\d+)", rest)
            u.setdefault("try_config", []).append(
                dict(tr=int(c.group(1)), pplus=float(c.group(2)), cap=int(c.group(3)),
                     tmin=float(c.group(4)) if c.group(4) else None, tmax=float(c.group(5)) if c.group(5) else None,
                     seed=int(c.group(6))) if c else dict(unparsed=rest.strip()[:200]))
        elif " not started" in rest:
            u.setdefault("notes", []).append(rest.strip()[:200])
        elif re.match(r" rc=", rest):
            u["rc"] = rest.strip()[3:]
        elif "reported a hit" in rest:
            u["hit"] = True
        elif "three tries without a checkpoint" in rest:
            u["three_tries_no_checkpoint"] = True
        elif any(a in rest for a in ALARM):
            u.setdefault("alarms", []).append(rest.strip()[:300])
        else:
            u.setdefault("notes", []).append(rest.strip()[:200])
    return U


def main():
    a = sys.argv[1:]
    if len(a) < 2 or a[0].startswith("--") or a[1].startswith("--"):
        print(__doc__, file=sys.stderr)
        sys.exit(2)
    tgz, job = a[0], a[1]
    rid, ms = members(tgz)
    pname, prof = profile(rid)
    root = a[a.index("--root") + 1] if "--root" in a else prof["root"]
    run = os.path.join(root, rid)
    fp = os.path.join(FRAG, f"{prof['frag']}{rid}.jsonl")
    if os.path.exists(run):
        die(f"{run} exists; results are not overwritten")
    if "--no-ledger" not in a and os.path.exists(fp):
        die(f"{fp} exists")
    jl = os.path.join(root, "jobs.jsonl")
    JL = [json.loads(x) for x in open(jl, encoding="utf-8-sig") if x.strip()] if os.path.exists(jl) else []
    sub = [j for j in JL if j.get("event") == "submitted"]
    if any(j.get("run_id") == rid and j.get("job_id") != job for j in sub):
        die(f"jobs.jsonl gives run {rid} to another job")
    if not any(j.get("job_id") == job and j.get("run_id") in (None, rid) for j in sub):
        die(f"jobs.jsonl has no 'submitted' line for job {job} (with run id {rid} or none); log the submission first")
    os.makedirs(root, exist_ok=True)
    part = os.path.join(root, f".{rid}.partial.{int(time.time())}")
    try:
        files = [os.path.relpath(os.path.join(run, "harvest.json"), os.path.join(P12, "..", "..")).replace("\\", "/")]
    except ValueError:                                   # --root on another drive than the repository (tests)
        files = [os.path.join(run, "harvest.json")]
    extract(tgz, ms, part)
    rd = lambda *p: open(os.path.join(part, *p), encoding="utf-8", errors="replace").read() \
        if os.path.exists(os.path.join(part, *p)) else ""
    m = re.search(r"ladder exit (\d+), (\S+)", rd("run_info.txt"))
    ladder_exit, end_utc = (int(m.group(1)), m.group(2)) if m else (None, None)
    ctl = rd("ctl_school.verdict").strip()
    U = units_log(os.path.join(part, "B2_units.log"))
    first, last = (int(x) for x in re.fullmatch(prof["rid_re"], rid).groups())
    units, busy, steps, bsup, brank, nsum = {}, 0.0, 0, [], [], 0
    for k in range(first, last + 1):
        d = os.path.join(part, "B2", f"r3_u{k:02d}")
        st = json.load(open(os.path.join(d, "stat.json"))) if os.path.exists(os.path.join(d, "stat.json")) else None
        sm = json.load(open(os.path.join(d, "summary.json"))) if os.path.exists(os.path.join(d, "summary.json")) else None
        if sm:
            nsum += 1; busy += sm.get("busy_s") or 0; steps += sm.get("walk_steps") or 0
            if sm.get("min_best_support") is not None:
                bsup.append(sm["min_best_support"])
            brank += [sm[x] for x in ("min_rank_now", "min_recorded_rank") if sm.get(x) is not None]
        lg = U.get(k, {})
        mism = []
        for c in lg.get("try_config", []):
            bad = ("unparsed" in c or c["pplus"] != prof["pplus"] or c["cap"] != 165 or c["seed"] != 5300 + k
                   or (c["tmin"] is None and pname != "B2L")
                   or (c["tmin"] is not None and (c["tmin"] != prof["tmin"] or c["tmax"] != prof["tmax"])))
            if bad:
                mism.append("config mismatch: " + json.dumps(c))
        ws = (sm or {}).get("walk_steps")
        status = ("not started" if not lg.get("tries") else "ranked" if st and st.get("ranked") else
                  "not ranked" if st else "no statistic")
        units[k] = dict(status=status, tries=lg.get("tries", 0), rc=lg.get("rc"), events=(st or {}).get("events"),
                        D139=((st or {}).get("levels") or {}).get("D139"), hit=bool(lg.get("hit")),
                        alarms=lg.get("alarms", []) + mism, three_tries_no_checkpoint=bool(lg.get("three_tries_no_checkpoint")),
                        walk_steps=ws, full_length=(ws == 262144 * 30000000) if ws is not None else None,
                        try_config=lg.get("try_config", []),
                        summary=bool(sm), notes=lg.get("notes", []) + lg.get("bang", []))
    ev = [u["events"] for u in units.values() if u["events"]]
    tot = {x: sum(e.get(x, 0) for e in ev) for x in ("walks_le138", "low_rank", "N139_all")}
    evf = [u["events"] for u in units.values() if u["events"] and u["full_length"]]
    tot_full = {x: sum(e.get(x, 0) for e in evf) for x in ("walks_le138", "low_rank", "N139_all")}
    short = sorted(k for k, u in units.items() if u["full_length"] is False)
    hits = sorted(k for k, u in units.items() if u["hit"])
    alarms = sorted(k for k, u in units.items() if u["alarms"])
    started = [k for k, u in units.items() if u["tries"]]
    res = dict(run_id=rid, job_id=job, archive=os.path.basename(tgz), archive_sha256=sha256(tgz), ladder_exit=ladder_exit,
               end_utc=end_utc, control=ctl[:300], units=units, events_total=tot, hit_units=hits, alarm_units=alarms,
               events_total_full_length=tot_full, short_units=short,
               busy_gpu_h=round(busy / 3600, 3), walk_steps=steps, units_with_summary=nsum, started=started,
               not_started=[k for k in units if k not in started])
    with open(os.path.join(part, "harvest.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, indent=1)
    os.replace(part, run)
    with open(jl, "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(dict(event="ended", job_id=job, run_id=rid, ladder_exit=ladder_exit, end_utc=end_utc,
                                units_started=started, units_not_started=res["not_started"], hit_units=hits,
                                alarm_units=alarms, events_total=tot, archive_sha256=res["archive_sha256"])) + "\n")
    if "--no-ledger" not in a:
        bs, br = (min(bsup) if bsup else None), (min(brank) if brank else None)
        cfg = dict(job_id=job, run_id=rid, units=[first, last], pplus=prof["pplus"], cap=165,
                   seeds=[5300 + first, 5300 + last], archive_sha256=res["archive_sha256"], ladder_exit=ladder_exit)
        if pname != "B2L":                               # the long-run entries keep their fields as before
            cfg.update(tmin=prof["tmin"], tmax=prof["tmax"])
        ent = dict(track="strict", method_id=prof["method_id"], algorithm=prof["algorithm"], principle=prof["principle"],
                   config=cfg,
                   budget=dict(units=len(started), gpu_busy_s=round(busy, 1), walk_steps=steps),
                   start="starts_strict_v2.npz", independent=True, best_support=bs, best_rank=br,
                   positive_control=dict(passed=ctl.startswith("CONTROL_OK"),
                                         what=f"schoolbook F3 control 3 min at the start of the job ({ctl.splitlines()[0][:120] if ctl else 'no verdict file'})"),
                   outcome=f"best_support_{bs}" if bs is not None else "no_summary", verified=None,
                   files=files,
                   notes=(f"units {first} to {last}: {len(started)} started, {nsum} with a summary; events {tot}; hit units {hits}; "
                          f"alarm units {alarms}; " + ", ".join(f"{k}: {u['status']}" for k, u in units.items())) if pname == "B2L" else
                         (f"units {first} to {last}: {len(started)} started, {nsum} with a summary; events {tot}; events of full-length "
                          f"units {tot_full}; units short of 262,144 x 30,000,000 steps {short}; hit units {hits}; alarm units {alarms}; "
                          + ", ".join(f"{k}: {u['status']}, full length {u['full_length']}" for k, u in units.items())))
        os.makedirs(FRAG, exist_ok=True)
        with open(fp, "w", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(ent) + "\n")
    print(json.dumps(dict(run_id=rid, ladder_exit=ladder_exit, control=ctl.splitlines()[0][:60] if ctl else None,
                          started=started, not_started=res["not_started"], hit_units=hits, alarm_units=alarms,
                          events_total=tot, busy_gpu_h=res["busy_gpu_h"])))


if __name__ == "__main__":
    main()
