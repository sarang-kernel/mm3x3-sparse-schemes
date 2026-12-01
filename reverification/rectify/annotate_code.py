"""annotate_code.py -- dated corrections of comments and docstrings in campaign programs (2 November 2026).

The reviews of the analysis sessions found comments and docstrings that misdescribe their code (ERRATA.md, Section 5).
This script corrects them in place.  It changes no behaviour of any program that produced a logged result: every edit
is a comment or docstring, except one, the gauge() function of drv_47.py, whose branch was never reached in the logged
run (0 of 1,079 attempts converged), so no log depends on it.

Edited: the working copy of each file in campaign/, the copy in the living campaign archive
(campaign/archive_work/mm3x3_campaign_archive, shipped as the campaign-archive artifact) and every copy in the release
staging tree.  Not edited: the older snapshots (other folders of campaign/archive_work and the nested */archive/* folders
of the phase directories), which stay byte-identical to what was shipped at the time.  Idempotent: an edit is skipped when its replacement text is already present.
Writes code_corrections_log.json with the SHA-256 of every file before and after.
"""
import hashlib, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
CAMP = os.path.join(PROJ, "campaign")
REL = os.path.join(PROJ, "scratch", "release_build", "mm3x3_sparse_schemes_release")

D = "2 November 2026"
EDITS = [
    ("857cd927", "gcommon.py",
     '    fixed: dict {t: 27-tuple} of products forced to given values (calibration only; disables lex/gauge for those)."""',
     '    fixed: dict {t: 27-tuple} of products forced to given values (calibration only).  Note (' + D + '): when fixed\n'
     '    is given, the gauge and lex clauses below are disabled for all products, not only for the fixed ones; the\n'
     '    docstring said "for those".  The code was run as it stands."""'),
    ("59e22351", "mm3group.py",
     'Independent of symcensus.py (which uses matrices); agreement with it is checked in the tests below."""',
     'Independent of symcensus.py (which uses matrices).  Note (' + D + '): the self-test below checks the group order,\n'
     'the invariance of the target and the classes of involutions; it does not compare with symcensus.py, as this\n'
     'docstring said."""'),
    ("6d73f79c", "verify.py",
     'or HKS .jsonl expressions.  Usage: python verify.py scheme [--maxrank 23] [--maxsupport 138]',
     'or HKS .jsonl expressions (note of ' + D + ': HKS expressions are not parsed by this file, whose reader raises\n'
     'NotImplementedError; convert them with hks.py first).  Usage: python verify.py scheme [--maxrank 23] [--maxsupport 138]'),
    ("ac048db5", "drv_119.py",
     'Budget: 20 min wall total (declared).  Allowed starts only (school, laderman, smirnov are all allowed)."""',
     'Budget: 20 min wall total (declared).  Allowed starts only (school, laderman, smirnov are all allowed).\n'
     'Note (' + D + '): the code below (version 2) does not start from the schoolbook scheme or from Laderman-plus.\n'
     'Stage 1 splits one product of Smirnov\'s scheme, Laderman\'s scheme and the Lane A 139 (seeds 1 to 3) into two and\n'
     'anneals support at rank 24; stage 2 descends to rank 23 from the sparsest waypoints.  No control runs are made."""'),
    ("3aa68317", "drv_47.py",
     '    Wn = np.linalg.lstsq(K.T, np.transpose(T, (2, 0, 1)).reshape(9, 81).T, rcond=None)[0].T',
     '    # Corrected ' + D + ': lstsq already returns W with one row per product (23 x 9); a trailing .T made it\n'
     '    # 9 x 23, so try_round would have failed.  In the logged run no attempt converged (0 of 1,079), so this branch\n'
     '    # was never reached and no recorded result changes.\n'
     '    Wn = np.linalg.lstsq(K.T, np.transpose(T, (2, 0, 1)).reshape(9, 81).T, rcond=None)[0]'),
    ("3aa78370", "beam_driver.py",
     '            # keep only images that are valid rank-one tensor terms (all are); store normalised',
     '            # every role image of a rank-one term is a rank-one term, so no check is made here (comment\n'
     '            # corrected ' + D + '; it read as if a check were made); store normalised'),
    ("4ff809ea", "m01_z3.py",
     '    for t in range(m - 1):   # lex order by first nonzero u position (weak form): first-nonzero index nondecreasing',
     '    # Note (' + D + '): the loop below creates variables but adds no constraint, so no lex ordering is imposed;\n'
     '    # the search is larger than intended and remains sound.\n'
     '    for t in range(m - 1):   # lex order by first nonzero u position (weak form): first-nonzero index nondecreasing'),
    ("6225bdd2", "analysis_87_117.py",
     '                top_pattern_eigs=[float(e) for e in evS[:3]])',
     '                top_pattern_eigs=[float(e) for e in evS[:3]])   # the three SMALLEST eigenvalues (eigh sorts\n'
     '                # ascending); the key name is kept because the logged output uses it (note of ' + D + ')'),
    ("d77e0db0", "m66_groebner.py",
     '        common.log_jsonl(log, {"m": 1, "removed": r_, "pattern_support": len(I) + len(J) + len(Kk), "status": st, "t": round(time.time() - t0, 1)})',
     '        # Note (' + D + '): the candidate in rows is not saved.  The residual is exactly the removed product, a\n'
     '        # rank-one tensor, so a solution on the forced pattern can only be that product again; nothing is lost.\n'
     '        common.log_jsonl(log, {"m": 1, "removed": r_, "pattern_support": len(I) + len(J) + len(Kk), "status": st, "t": round(time.time() - t0, 1)})'),
    ("62fc672e", "methods.py",
     '            if R < len(sch):   # drop the product with smallest norm to attempt rank 22',
     '            if R < len(sch):   # keeps the R products of smallest norm, so it drops the product of LARGEST norm to attempt\n'
     '                               # rank 22 (comment corrected ' + D + '; it said smallest)'),
]


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def targets(name):
    out = []
    for root in (CAMP, REL):
        for r, ds, fs in os.walk(root):
            rel = os.path.relpath(r, PROJ).replace("\\", "/")
            living = rel.startswith("campaign/archive_work/mm3x3_campaign_archive")
            nested = "/archive/" in rel[len("campaign/archive_work/mm3x3_campaign_archive"):] + "/" if living else "/archive/" in rel + "/"
            if (("archive_work" in rel and not living) or nested or ".lake" in rel or "toolchain" in rel):
                continue
            if name in fs:
                out.append(os.path.join(r, name))
    return out


def main():
    dry = "--dry-run" in sys.argv
    log = []
    for review, name, old, new in EDITS:
        hit = 0
        for p in targets(name):
            t = open(p, encoding="utf-8", newline="").read()
            eol = "\r\n" if "\r\n" in t else "\n"
            o2, n2 = old.replace("\n", eol), new.replace("\n", eol)
            if n2 in t:
                log.append(dict(review=review, file=os.path.relpath(p, PROJ), status="already applied", sha256=sha(p)))
                hit += 1
                continue
            if t.count(o2) != 1:
                continue
            before = sha(p)
            if not dry:
                open(p, "w", encoding="utf-8", newline="").write(t.replace(o2, n2))
            log.append(dict(review=review, file=os.path.relpath(p, PROJ), status="edited", sha256_before=before,
                            sha256_after=None if dry else sha(p)))
            hit += 1
        if not hit:
            raise SystemExit(f"{review} {name}: anchor not found")
    json.dump(log, open(os.path.join(HERE, "code_corrections_log" + ("_dry" if dry else "") + ".json"), "w"), indent=1)
    for r in log:
        print(r["review"], r["status"], r["file"])


if __name__ == "__main__":
    main()
