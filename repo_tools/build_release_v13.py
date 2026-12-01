"""build_release_v13.py -- builds the release archive of version 1.3 from the archive of version 1.2 without
unpacking either into the working copy (17 November 2026).

Usage: python repo_tools/build_release_v13.py OUT.tgz [--old artifacts/mm3x3_sparse_schemes_release.tgz]
                                                      [--paper PAPER.md] [--long PAPER_with_appendices.md] [--cap BYTES]
                                                      [--inputs report_inputs.json]

1. Every member of the old archive is carried over, except MANIFEST.tsv (regenerated), README.md and REPRODUCE.md (edited by
   exact match below), ERRATA.md (the blob of HEAD, see item 2) and paper/PAPER.md and paper/PAPER_with_appendices.md (replaced by the blobs of
   campaign/phase12_gpu/paper/PAPER.md and PAPER_with_appendices.md at HEAD, built by build_paper_v9.py and
   build_long_v13.py; --paper and --long, if given, must equal them).
2. The directories phase9_more138, phase10_search, phase11_methods, phase12_gpu, phase13_patterns, phase14_cores and phase15_lib are added from the commit HEAD (git ls-tree
   and git cat-file; the working tree is not read). A file larger than --cap (default 2,000,000 bytes) is left out unless it is
   in INCLUDE; every file left out is listed in OMITTED_v13.tsv (path, bytes, sha256_16, what it is).
   Seven files of Phases 1, 2, 4 and 6 that the paper cites, which version 1.2 did not ship, are added from the same commit
   (EXTRA): five run files under the flattened names that version 1.2 gives run files, and two programs in the code
   folders of version 1.2 (phase4/code/trackB, phase6).
   With --inputs (a JSON list of repository paths, for example the files make_report12.py reads), the build fails if any of
   them is left out. ERRATA.md is the blob of HEAD, which must begin with the errata of the old archive (append only).
3. MANIFEST.tsv lists every file with its size and the first 16 hexadecimal digits of its SHA-256, sorted by path.
4. The long form must be the shipped paper, a newline and the old archive's appendices with one note whose ledger count equals
   the lines of phase11_methods/ledger.jsonl in the archive. Members carried over keep their mode and time.
5. The archive is written to OUT.part, read back and checked against the manifest, checked by check_citations.py as it is
   in the commit HEAD (every file name and path the paper cites must be found or accounted for), and renamed to OUT.
Prints one JSON line with the counts. Exit status 0, or 2 when a check fails."""
import hashlib
import io
import json
import os
import re
import subprocess
import sys
import tarfile
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOP = "mm3x3_sparse_schemes_release"
NEW = ("phase9_more138", "phase10_search", "phase11_methods", "phase12_gpu", "phase13_patterns", "phase14_cores", "phase15_lib")
INCLUDE = {"phase12_gpu/results/m6/results_stratum2_k999_final.jsonl",   # stratum-2 answers; the report counts them
           "phase12_gpu/audit/canon_maps.npy"}                           # table of the census tools (rec_census, ckpt_census)
EXTRA = {                                                                 # archive path <- repository path (at the same commit)
    "phase4/logs/trackA_incidents.jsonl": "campaign/phase4/trackA/logs/incidents.jsonl",        # cited in paper Section 8
    "phase4/logs/trackB_config.json": "campaign/phase4/trackB/runs/main/config.json",           # cited in paper Section 8
    "data/m45_smirnov__control_flip.txt": "campaign/m45_smirnov/control_flip.txt",               # gate C, Section 5.5.2
    "data/nbhd_6to12__control_flip.txt": "campaign/nbhd_6to12/control_flip.txt",                 # gate C, Section 5.5.3
    "phase4/code/trackB/bworker.py": "campaign/phase4/trackB/code/bworker.py",                   # Section 8.3.2
    "phase2/logs/components__smirnov139__in_frame_of__hks139_c235e.txt":                        # Section 7.1.3
        "campaign/phase2/components/smirnov139__in_frame_of__hks139_c235e.txt",
    "phase6/build_phase56.py": "campaign/phase6/build_phase56.py",                               # Section 12
}
GIT = os.environ.get("GIT", "git")


def die(msg):
    print(msg, file=sys.stderr)
    sys.exit(2)


def h16(b):
    return hashlib.sha256(b).hexdigest()[:16]


def git(*a):
    r = subprocess.run([GIT, "-c", "safe.directory=*", *a], cwd=ROOT, capture_output=True)
    if r.returncode:
        die(f"git {' '.join(a)}: {r.stderr.decode(errors='replace')[:300]}")
    return r.stdout.decode("utf-8", errors="replace")


def git_blob(head, path):
    r = subprocess.run([GIT, "-c", "safe.directory=*", "show", f"{head}:{path}"], cwd=ROOT, capture_output=True)
    if r.returncode:
        die(f"git show {head}:{path}: {r.stderr.decode(errors='replace')[:200]}")
    return r.stdout


def what(rel):
    b = os.path.basename(rel)
    if b == "best.jsonl":
        return "best states of one walk unit or run; its summary.json and census (ck) are included"
    if b == "records.jsonl":
        return "recorded states of a control walk; the control's summary.json is included"
    if b == "dump.txt":
        return "dump of flip-component states (Phase 10), input of the screens in phase10_search/screen"
    if "/screen/" in rel:
        return "screen results for one state dump (Phase 10); the other screen files are included"
    if rel == "phase12_gpu/paper/PAPER_with_appendices.md":
        return "long form of the paper; the same file is paper/PAPER_with_appendices.md"
    return "large data file"


def readme_v13(t, paper, pending):
    ver = re.search(r"Version 1\.3( \(draft\))?, (\d+ \w+ \d{4})", paper)   # change set 13: the final version has no '(draft)'
    two = "In Phase 12 two flip-graph walks modulo 3" in paper
    q5 = "In Phase 13 one more GPU walk with plus transitions" in paper     # change set 14: the walk of Phase 13 Q5
    if not ver:
        die("no version line in the paper")
    rep = [("ERRATA.md lists the corrections of versions 1.1 and 1.2 and where each was made.",
            "ERRATA.md lists the corrections of versions 1.1, 1.2 and 1.3 and where each was made."),
           ("This archive is the complete record of a computational study carried out between 4 and 28 October 2026 on one "
            "8-core desktop computer.",
            f"This archive is the complete record of a computational study carried out from 4 October to {ver.group(2)}: "
            "Phases 1 to 11 on one 8-core desktop computer, Phase 12 on a shared GPU node and Phases 13 to 15 on the same "
            "node; the large files listed in "
            "OMITTED_v13.tsv are left out."),
           ("Version 1.2, 3 November 2026; it corrects version 1.0 of 30 October 2026 and version 1.1 of 2 November 2026 as "
            "listed in ERRATA.md.",
            f"Version 1.3{ver.group(1) or ''}, {ver.group(2)}; it extends version 1.2 of 3 November 2026 by Phases 9 to 12 and by "
            f"{len(EXTRA)} files of Phases 1 to 6 that the paper cites and version 1.2 did not ship, and the "
            "corrections to versions 1.0, 1.1 and 1.2 are listed in ERRATA.md."
            + (" One registered run of Phase 12 was pending at this date." if pending else "")),
           ("Section 13 of the paper is devoted to failures, errors and corrections.",
            "Section 17 of the paper is devoted to failures, errors and corrections."),
           ("are listed in Section 13 of the paper.", "are listed in Section 17 of the paper."),
           ("the Lean 4 project with its results and the scripts and results of the further checks",
            "the Lean 4 project with its results (packed as verification/mm3x3_lean_verification.tgz, without its cnf folder of "
            "formulas and proofs) and the scripts and results of the further checks"),
           ("The appendices in paper/appendices are generated from the record files and list",
            "The appendices in paper/appendices are generated from the record files of Phases 1 to 8 and list"),
           ("The directory data/schemes holds every scheme file, including",
            "The directory data/schemes holds every scheme file of Phases 1 to 8, including"),
           ("The directories code, hpc and the code subdirectories of phase2 to phase8 hold every program used in the study.",
            "The directories code, hpc and the code subdirectories of phase2 to phase8 hold every program used in Phases 1 to 8."),
           ("The file code/CODE_INDEX.md lists all programs.",
            "The file code/CODE_INDEX.md lists all programs of Phases 1 to 8. The programs, scheme files and result files of "
            "Phases 9 to 12 are in phase9_more138, phase10_search, phase11_methods and phase12_gpu."),
           ("reduced the five-product sweep from an estimated 208 hours to 5.7 hours. Nothing has been submitted",
            "reduced the five-product sweep from an estimated 208 hours to 5.7 hours. Phases 9 to 12 (Sections 13 to 16 of the "
            "paper) found no scheme of support at most 137 and none of rank 22 either; over the rationals the support-138 "
            "schemes on the pattern of R form a one-parameter family with infinitely many classes, of which 89 have been "
            "written out, and in Phase 12 "
            + ("two flip-graph walks modulo 3, in two runs and from starts that do not derive from the 138, reached "
               if two else "one flip-graph walk modulo 3 from a start that does not derive from the 138 reached ")
            + "support 138, on the pattern of R and in known classes (Section 18.8 of the paper). "
            + ("In Phase 13 one more such walk reached support 138, again on the pattern of R and in a known class. " if q5 else "")
            + ("The completed questions of Phases 13 to 15, which were running when this version was written, are reported in "
               "Sections 15.5 and 18.6 of the paper and recorded in phase13_patterns, phase14_cores and phase15_lib. " if "phase15_lib" in NEW else
               "The completed questions of Phases 13 and 14, which were running when this version was written, are reported in "
               "Sections 15.5 and 18.6 of the paper and recorded in phase13_patterns and phase14_cores. " if "phase14_cores" in NEW else
               "The completed questions of Phase 13, which was running when this version was written, are reported in Sections "
               "15.5 and 18.6 of the paper and recorded in phase13_patterns. " if "phase13_patterns" in NEW else "")
            + "Nothing has been submitted"),
           ("The directories are paper, blog, records, code, data, figures, hpc, prereg, results, reports, logs, inputs, "
            "external and phase2 to phase8.",
            "The directories are paper, blog, records, code, data, figures, hpc, prereg, results, reports, logs, inputs, "
            "external, phase2 to phase8, and phase9_more138, phase10_search, phase11_methods and phase12_gpu for Phases 9 to "
            "12, phase13_patterns for Phase 13, phase14_cores for Phase 14 and phase15_lib for Phase 15. The appendices and the records cover Phases 1 to 8; Phases 9 to 12 are recorded in their reports, "
            "Phases 13 to 15 in the summaries and reports of their questions (phase13_patterns/results, phase14_cores/results, phase15_lib/results), and all of them in the hash-chained ledger phase11_methods/ledger.jsonl. OMITTED_v13.tsv lists the files of those seven directories that "
            "were left out for size, each with its size and the first sixteen hexadecimal digits of its SHA-256 digest.")]
    for o, n in rep:
        if t.count(o) != 1:
            die(f"README: expected one match of {o[:60]!r}, found {t.count(o)}")
        t = t.replace(o, n)
    return t


def reproduce_v13(t):
    add = ("\n\nThe walk engine of Phase 12 (phase12_gpu/flipgpu.py with its CUDA kernel flipgpu_kernel.cu) needs an NVIDIA "
           "GPU and the Python package CuPy. Its job scripts in phase12_gpu/jobs were written for the shared node on which "
           "Phase 12 ran and call that node's GPU wrapper; the settings of every run are in its ledger entry, and the "
           "summary.json files under phase12_gpu/results hold those of the runs that wrote one (G02 did not; Section 16.5 of "
           "the paper). The audit programs of Phase 12 (phase12_gpu/audit) and the reports of Phases 9 to 12 need only the "
           "Python packages named above. The pattern-level rebuilds of Phase 13 (phase13_patterns/r14x.py, with run_q.sh and "
           "summarize13.py) need PySAT and SymPy and were run on a Linux node; so do the core no-goods of Phase 14 (phase14_cores/r14c.py with "
           "core_nogoods.py, run_q14.sh and summarize14.py), which run on top of phase13_patterns/r14x.py, and so do the questions of Phase 15 "
           "(phase15_lib/p15_driver.sh runs phase14_cores/run_q14.sh unchanged; phase15_lib/summarize15.py classifies their solutions). "
           "For Phases 9 to 15 the ledger entry takes the place of records/EXPERIMENTS.tsv. Paths "
           "in the ledger and in the reports of those phases that begin with campaign/ refer to the project repository; in "
           "this archive that prefix is dropped.\n")
    return t.rstrip("\n") + add


def main():
    a = sys.argv[1:]
    if not a or a[0].startswith("--"):
        die(__doc__)
    out = a[0]
    opt = lambda k, d: a[a.index(k) + 1] if k in a else d
    old = opt("--old", os.path.join(ROOT, "artifacts", "mm3x3_sparse_schemes_release.tgz"))
    pp = opt("--paper", os.path.join(ROOT, "campaign", "phase12_gpu", "paper", "PAPER.md"))
    lp = opt("--long", os.path.join(ROOT, "campaign", "phase12_gpu", "paper", "PAPER_with_appendices.md"))
    cap = int(opt("--cap", "2000000"))
    if os.path.exists(out):
        die(f"{out} exists; not overwritten")
    # the shipped paper and long form are the blobs of HEAD (the same files go into phase12_gpu/paper); a file named with
    # --paper or --long must equal them
    head = git("rev-parse", "HEAD").strip()              # resolved once; every read below uses this commit
    paper = git_blob(head, "campaign/phase12_gpu/paper/PAPER.md")
    long_ = git_blob(head, "campaign/phase12_gpu/paper/PAPER_with_appendices.md")
    if "--paper" in a and open(pp, "rb").read() != paper:
        die(f"{pp} differs from campaign/phase12_gpu/paper/PAPER.md at HEAD; commit the paper first")
    if "--long" in a and open(lp, "rb").read() != long_:
        die(f"{lp} differs from campaign/phase12_gpu/paper/PAPER_with_appendices.md at HEAD; commit it first")
    if not long_.startswith(paper + b"\n## Appendix A."):
        die("the long form does not start with the paper")
    pending = "One registered run of Phase 12 was pending" in paper.decode("utf-8")[:1000]   # as the shipped paper says
    files, meta = {}, {}                              # release-relative path -> bytes; carried-over path -> (mode, mtime)
    dmeta = {}
    with tarfile.open(old, "r:gz") as t:
        for m in t.getmembers():
            if not (m.name == TOP or m.name.startswith(TOP + "/")):
                die(f"unexpected member {m.name}")
            rel = m.name[len(TOP) + 1:]
            if m.isdir():
                dmeta[rel] = (m.mode, m.mtime)
            elif m.isfile():
                files[rel] = t.extractfile(m).read(); meta[rel] = (m.mode, m.mtime)
            else:
                die(f"unexpected member type {m.name}")
    for k in ("MANIFEST.tsv", "README.md", "REPRODUCE.md", "ERRATA.md", "paper/PAPER.md", "paper/PAPER_with_appendices.md"):
        if k not in files:
            die(f"old archive has no {k}")
    if any(k.split("/")[0] in NEW for k in files):
        die("old archive already holds one of the new directories")
    # the long form is the shipped paper, a newline and the old archive's appendices with one note after the first heading
    old_apx = files["paper/PAPER_with_appendices.md"][len(files["paper/PAPER.md"]) + 1:]
    hd = b"## Appendix A. Run ledger\n\n"
    if not files["paper/PAPER_with_appendices.md"].startswith(files["paper/PAPER.md"] + b"\n" + hd):
        die("the old archive's long form is not its paper followed by the appendices")
    rest = long_[len(paper) + 1:]
    if not rest.startswith(hd) or b"\n\n" not in rest[len(hd):]:
        die("the long form has no note at the head of Appendix A")
    note = rest[len(hd):rest.index(b"\n\n", len(hd))]
    if hd + rest[len(hd) + len(note) + 2:] != old_apx:
        die("the appendices of the long form differ from those of the old archive")
    errata = git_blob(head, "ERRATA.md")                # the errata of the commit HEAD, which only add to those of version 1.2
    if not errata.replace(b"\r\n", b"\n").startswith(files["ERRATA.md"].replace(b"\r\n", b"\n").rstrip(b"\n") + b"\n"):
        die("ERRATA.md at HEAD does not begin with the errata of the old archive")
    files["ERRATA.md"] = errata
    files["README.md"] = readme_v13(files["README.md"].decode("utf-8"), paper.decode("utf-8"), pending).encode("utf-8")
    files["REPRODUCE.md"] = reproduce_v13(files["REPRODUCE.md"].decode("utf-8")).encode("utf-8")
    files["paper/PAPER.md"], files["paper/PAPER_with_appendices.md"] = paper, long_
    # the new directories are read from the commit HEAD (git ls-tree and git cat-file), not from the working tree
    tree = [e for e in git("ls-tree", "-r", "-z", head, "--", *[f"campaign/{d}" for d in NEW]).split("\0") if e]
    cat = subprocess.Popen([GIT, "-c", "safe.directory=*", "cat-file", "--batch"], cwd=ROOT, stdin=subprocess.PIPE,
                           stdout=subprocess.PIPE)
    omitted, added, seen = [], 0, set()
    for e in tree:
        info, rel = e.split("\t", 1)
        mode, typ, obj = info.split()
        if typ != "blob" or mode not in ("100644", "100755"):
            die(f"unexpected tree entry {e[:120]}")
        cat.stdin.write(obj.encode() + b"\n"); cat.stdin.flush()
        hdr = cat.stdout.readline().split()
        n = int(hdr[2]); b = cat.stdout.read(n); cat.stdout.read(1)
        r = rel[len("campaign/"):]; seen.add(r)
        if len(b) > cap and r not in INCLUDE:
            omitted.append((r, len(b), h16(b), what(r)))
            continue
        files[r] = b; added += 1
    cat.stdin.close(); cat.wait()
    for dst, src in EXTRA.items():
        if dst in files:
            die(f"EXTRA target {dst} is already in the archive")
        files[dst] = git_blob(head, src)
    if INCLUDE - seen:
        die(f"INCLUDE names files that are not in HEAD: {sorted(INCLUDE - seen)}")
    ledger = files.get("phase11_methods/ledger.jsonl")
    nled = sum(1 for x in (ledger or b"").splitlines() if x.strip())
    if not ledger or f"({nled:,} entries".encode() not in note:
        die(f"the note of the long form does not give the ledger count of the archive ({nled:,} entries)")
    nin = 0
    if "--inputs" in a:
        for p in json.load(open(opt("--inputs", None), encoding="utf-8")):
            q = os.path.relpath(p if os.path.isabs(p) else os.path.join(ROOT, p), ROOT).replace("\\", "/")
            if q.startswith("..") or not q.startswith("campaign/"):
                die(f"report input outside campaign/: {p}")
            if q[len("campaign/"):] not in files:
                die(f"report input left out: {q}")
            nin += 1
    files["OMITTED_v13.tsv"] = ("path\tbytes\tsha256_16\twhat\n" + "".join(f"{p}\t{n}\t{s}\t{w}\n" for p, n, s, w in
                                                                         sorted(omitted))).encode("utf-8")
    files.pop("MANIFEST.tsv")                         # the manifest does not list itself (as in version 1.2)
    man = "path\tbytes\tsha256_16\n" + "".join(f"{p}\t{len(b)}\t{h16(b)}\n" for p, b in sorted(files.items()))
    files["MANIFEST.tsv"] = man.encode("utf-8")
    now = int(time.time())
    part = out + ".part"
    with tarfile.open(part, "w:gz") as t:
        dirs = sorted({"/".join(p.split("/")[:i]) for p in files for i in range(1, p.count("/") + 1)})
        for d in [""] + dirs:                          # carried-over directories and files keep their mode and time
            mo, mt = dmeta.get(d, (0o777, now))
            ti = tarfile.TarInfo(TOP + ("/" + d if d else "")); ti.type = tarfile.DIRTYPE; ti.mode = mo; ti.mtime = mt
            t.addfile(ti)
        for p, b in sorted(files.items()):
            mo, mt = meta.get(p, (0o666, now))
            if p in ("MANIFEST.tsv", "README.md", "REPRODUCE.md", "ERRATA.md", "paper/PAPER.md", "paper/PAPER_with_appendices.md"):
                mt = now
            ti = tarfile.TarInfo(f"{TOP}/{p}"); ti.size = len(b); ti.mode = mo; ti.mtime = mt
            t.addfile(ti, io.BytesIO(b))
    rows = {}
    with tarfile.open(part, "r:gz") as t:                # read back and check against the manifest
        got = {m.name[len(TOP) + 1:]: t.extractfile(m).read() for m in t.getmembers() if m.isfile()}
    for line in got["MANIFEST.tsv"].decode("utf-8").splitlines()[1:]:
        p, n, s = line.split("\t"); rows[p] = (int(n), s)
    bad = [p for p, b in got.items() if p != "MANIFEST.tsv" and rows.get(p) != (len(b), h16(b))]
    if bad or set(rows) != set(got) - {"MANIFEST.tsv"}:
        die(f"manifest check failed: {bad[:5]}; the failed archive is {part}")
    with tempfile.TemporaryDirectory() as td:          # the checker of the commit HEAD, not of the working tree
        cc = os.path.join(td, "check_citations.py")
        with open(cc, "wb") as f:
            f.write(git_blob(head, "repo_tools/check_citations.py"))
        chk = subprocess.run([sys.executable, cc, part], capture_output=True, encoding="utf-8", errors="replace")
    if chk.returncode != 0:
        die(f"citation check failed: {chk.stdout.strip()[:2000]} {chk.stderr.strip()[-500:]}; the failed archive is {part}")
    cites = json.loads(chk.stdout)
    os.replace(part, out)
    print(json.dumps(dict(out=out, head=head, files=len(got), added_from_new_dirs=added, extra=len(EXTRA), omitted=len(omitted), inputs_checked=nin,
                          ledger_entries=nled, citations=cites["citations"], citation_classes=cites["counts"],
                          omitted_bytes=sum(n for _, n, _, _ in omitted), bytes=os.path.getsize(out), pending=pending)))


if __name__ == "__main__":
    main()
