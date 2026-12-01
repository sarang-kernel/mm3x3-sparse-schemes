"""test_harvest_q5.py -- tests of harvest_long.py for the Q5 profile and a regression on long-run job 4 (21 November 2026).

Usage: python test_harvest_q5.py JOB4_ARCHIVE.tgz
Writes only into a temporary folder (the fragment folder is redirected there). Prints the SHA-256 of this file and of
harvest_long.py, then one line per case with PASS or FAIL; exit status 0 if every case passes."""
import contextlib
import hashlib
import importlib.util
import io
import json
import os
import sys
import tarfile
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
JOB4 = "383d36ba-42bf-4ca4-b3bb-980358199b9d"
RID4 = "B2L_u21-29_20261120T1609Z"


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def load(frag):
    spec = importlib.util.spec_from_file_location("harvest_long_t", os.path.join(HERE, "harvest_long.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    m.FRAG = frag
    return m


def run(mod, argv):
    old, sys.argv = sys.argv, ["harvest_long.py"] + argv
    try:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            mod.main()
        return 0
    except SystemExit as e:
        return e.code
    finally:
        sys.argv = old


def root_with_job(tmp, name, job):
    r = os.path.join(tmp, name)
    os.makedirs(r)
    with open(os.path.join(r, "jobs.jsonl"), "w") as f:
        f.write(json.dumps({"event": "submitted", "job_id": job, "run_id": None}) + "\n")
    return r


def fake_q5(tmp, rid, mutate=None):
    lines = []
    for k in range(100, 109):
        t = "" if (mutate == "noT" and k == 102) else ("T 0.3-2.0 " if (mutate == "T" and k == 101) else "T 0.5-3.0 ")
        pp = "0.002" if (mutate == "pplus" and k == 103) else "0.0005"
        seed = 5300 + k + (1 if (mutate == "seed" and k == 105) else 0)
        lines.append(f"B2/r3_u{k} try 1 pplus {pp} cap 165 {t}seed {seed} gpu 1: 50 %, 100 MiB, 80000 MiB")
        if mutate == "hit" and k == 104:
            lines += ["B2/r3_u104 try 1 hitcheck: HIT support 137", "!!! B2/r3_u104_try1: HIT support 137"]
        lines.append(f"B2/r3_u{k} rc=0")
    b = {"run_info.txt": "run x\nladder exit 0, 2026-11-21T09:00:00Z\n", "ctl_school.verdict": "CONTROL_OK 139 {}\n",
         "B2_units.log": "\n".join(lines) + "\n"}
    for k in range(100, 109):
        ws = 5000000000000 if (mutate == "short" and k == 107) else 262144 * 30000000
        b[f"B2/r3_u{k}/summary.json"] = json.dumps({"busy_s": 2000.0, "walk_steps": ws, "min_best_support": 139, "min_rank_now": 23})
        b[f"B2/r3_u{k}/stat.json"] = json.dumps({"ranked": True, "events": {"walks_le138": 1, "low_rank": 0, "N139_all": 2},
                                                  "levels": {"D139": 0.1}})
    p = os.path.join(tmp, rid + ".tgz")
    with tarfile.open(p, "w:gz") as t:
        for name, s in b.items():
            data = s.encode()
            ti = tarfile.TarInfo(rid + "/" + name)
            ti.size = len(data)
            t.addfile(ti, io.BytesIO(data))
    return p


def main():
    arc4 = sys.argv[1]
    print(sha(os.path.abspath(__file__)), "test_harvest_q5.py")
    print(sha(os.path.join(HERE, "harvest_long.py")), "harvest_long.py")
    tmp = tempfile.mkdtemp(prefix="thq5_")
    frag = os.path.join(tmp, "frag")
    os.makedirs(frag)
    ok = True

    def case(name, cond, detail=""):
        nonlocal ok
        ok &= bool(cond)
        print(f"CASE {name}: {'PASS' if cond else 'FAIL'} {detail}")
    # regression on job 4
    r = root_with_job(tmp, "r4", JOB4)
    ec = run(load(frag), [arc4, JOB4, "--root", r])
    new = json.load(open(os.path.join(r, RID4, "harvest.json")))
    old = json.load(open(os.path.join(REPO, "campaign", "phase12_gpu", "results", "B2", "long", RID4, "harvest.json")))
    top = sorted(k for k in set(old) | set(new) if old.get(k) != new.get(k))
    uk = sorted({kk for k in old["units"] for kk in set(old["units"][k]) | set(new["units"][k])
                 if old["units"][k].get(kk) != new["units"][k].get(kk)})
    case("job 4 harvest exit", ec == 0, ec)
    case("job 4 harvest.json differs only by new keys", top == ["events_total_full_length", "short_units", "units"]
         and uk == ["full_length", "try_config", "walk_steps"], f"top {top} unit keys {uk}")
    case("job 4 no alarm, all full length", new["alarm_units"] == [] and all(u["full_length"] for u in new["units"].values()))
    fn = json.loads(open(os.path.join(frag, f"phase12_{RID4}.jsonl")).read())
    fo = json.loads(open(os.path.join(REPO, "campaign", "phase11_methods", "fragments", f"phase12_{RID4}.jsonl")).readline())
    fk = sorted(k for k in set(fn) | set(fo) if fn.get(k) != fo.get(k))
    case("job 4 fragment equal except files and the note added by hand", fk == ["files", "notes"] and fo["notes"].startswith(fn["notes"]), fk)
    # synthetic Q5 archives
    want = {None: ([], [], []), "T": ([101], [], []), "noT": ([102], [], []), "pplus": ([103], [], []), "seed": ([105], [], []),
            "short": ([], [107], []), "hit": ([], [], [104])}
    for i, mut in enumerate(want):
        rid = f"P13Q5_u100-108_20261121T03{i:02d}Z"
        r = root_with_job(tmp, f"q{i}", "jq")
        ec = run(load(frag), [fake_q5(tmp, rid, mut), "jq", "--root", r])
        h = json.load(open(os.path.join(r, rid, "harvest.json")))
        got = (h["alarm_units"], h["short_units"], h["hit_units"])
        fr = json.loads(open(os.path.join(frag, f"phase13_{rid}.jsonl")).read())
        good = (ec == 0 and got == want[mut] and h["started"] == list(range(100, 109)) and fr["method_id"] == "P13.Q5"
                and fr["config"]["seeds"] == [5400, 5408] and fr["config"]["tmin"] == 0.5 and fr["config"]["tmax"] == 3.0
                and fr["config"]["pplus"] == 0.0005)
        if mut == "short":
            good &= h["events_total"]["walks_le138"] == 9 and h["events_total_full_length"]["walks_le138"] == 8
        case(f"Q5 synthetic, mutation {mut}", good, f"exit {ec} alarms/short/hits {got}")
    # refused run ids
    for bad in ["P13Q5_u10-18_20261121T0300Z", "B2L_u100-108_20261121T0300Z", "P13Q5_u100-108_20261121T03Z"]:
        p = os.path.join(tmp, bad + ".tgz")
        with tarfile.open(p, "w:gz") as t:
            ti = tarfile.TarInfo(bad + "/run_info.txt")
            ti.size = 1
            t.addfile(ti, io.BytesIO(b"x"))
        case(f"refused run id {bad}", run(load(frag), [p, "jq", "--root", root_with_job(tmp, "x" + bad, "jq")]) == 2)
    print("ALL PASS" if ok else "SOME FAILED")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
