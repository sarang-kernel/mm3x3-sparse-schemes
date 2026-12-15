"""build_release_v14.py -- builds the release archive of version 1.4 from the archive of version 1.2 and one commit of the
project repository, read with dulwich from a bare copy of the hosted repository (15 December 2026).

Usage: python build_release_v14.py OUT.tgz OLD_v12.tgz REPO.git COMMIT README_v14.md REPRODUCE_ADD.md [--cap BYTES]

1. Every member of the archive of version 1.2 is carried over, except MANIFEST.tsv (regenerated), README.md (replaced by
   README_v14.md), REPRODUCE.md (the text of version 1.2 followed by REPRODUCE_ADD.md), ERRATA.md (the blob of the commit,
   which must begin with the errata of version 1.2) and paper/PAPER.md and paper/PAPER_with_appendices.md (the blobs of
   campaign/phase12_gpu/paper/ at the commit, report version 1.4.1; the long form must begin with the report and a newline).
2. The folders of Phases 9 to 21 (NEW) are added from the commit, with the prefix campaign/ dropped as in version 1.3.
   A file larger than --cap (default 2,000,000 bytes) is left out unless it is in INCLUDE, and so is every file that the
   repository stores in Git LFS (its blob is a pointer; the size and digest of the real file are taken from the pointer).
   Every file left out is listed in OMITTED_v14.tsv (path, bytes, sha256_16, what it is).
3. The seven files of Phases 1, 2, 4 and 6 that version 1.3 added (EXTRA) are added from the commit, the LaTeX paper is
   copied to paper/latex, the folder process (review records of Phases 13 to 21 and the review log) is added from the
   commit, and CHANGELOG.md, LICENSE, LICENSE-DATA.md and CITATION.cff are added at the top level.
4. MANIFEST.tsv lists every file with its size and the first 16 hexadecimal digits of its SHA-256, sorted by path.
5. The archive is written to OUT.part, read back and checked against the manifest, and renamed to OUT. Prints one JSON line.
Exit status 0, or 2 when a check fails."""
import hashlib
import io
import json
import os
import sys
import tarfile
import time

from dulwich.object_store import iter_tree_contents
from dulwich.repo import Repo

TOP = "mm3x3_sparse_schemes_release"
NEW = ("phase9_more138", "phase10_search", "phase11_methods", "phase12_gpu", "phase13_patterns", "phase14_cores",
       "phase15_lib", "phase16_plan", "phase16_r6", "phase17_closure", "phase18_reduction", "phase19_excursion",
       "phase20_strata", "phase21_cert")
INCLUDE = {"phase12_gpu/results/m6/results_stratum2_k999_final.jsonl",
           "phase12_gpu/audit/canon_maps.npy"}
EXTRA = {
    "phase4/logs/trackA_incidents.jsonl": "campaign/phase4/trackA/logs/incidents.jsonl",
    "phase4/logs/trackB_config.json": "campaign/phase4/trackB/runs/main/config.json",
    "data/m45_smirnov__control_flip.txt": "campaign/m45_smirnov/control_flip.txt",
    "data/nbhd_6to12__control_flip.txt": "campaign/nbhd_6to12/control_flip.txt",
    "phase4/code/trackB/bworker.py": "campaign/phase4/trackB/code/bworker.py",
    "phase2/logs/components__smirnov139__in_frame_of__hks139_c235e.txt":
        "campaign/phase2/components/smirnov139__in_frame_of__hks139_c235e.txt",
    "phase6/build_phase56.py": "campaign/phase6/build_phase56.py",
}
TOPFILES = {"CHANGELOG.md": "CHANGELOG.md", "LICENSE": "LICENSE", "LICENSE-DATA.md": "LICENSE-DATA.md",
            "CITATION.cff": "CITATION.cff"}
LATEX = "campaign/phase12_gpu/paper/latex/"
PROCESS = "process/"
REPLACED = ("MANIFEST.tsv", "README.md", "REPRODUCE.md", "ERRATA.md", "paper/PAPER.md", "paper/PAPER_with_appendices.md")


def die(msg):
    print(msg, file=sys.stderr)
    sys.exit(2)


def h16(b):
    return hashlib.sha256(b).hexdigest()[:16]


def what(rel, lfs):
    if lfs:
        return "file stored in Git LFS in the project repository"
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
        return "long form of the report; the same file is paper/PAPER_with_appendices.md"
    return "large data file"


def lfs_pointer(b):
    if not b.startswith(b"version https://git-lfs.github.com/spec/v1\n") or len(b) > 400:
        return None
    f = dict(line.split(" ", 1) for line in b.decode("ascii").strip().split("\n"))
    return int(f["size"]), f["oid"].split(":", 1)[1][:16]


def main():
    a = sys.argv[1:]
    if len(a) < 6:
        die(__doc__)
    out, old, repo_path, commit, readme_path, repro_add_path = a[:6]
    cap = int(a[a.index("--cap") + 1]) if "--cap" in a else 2000000
    if os.path.exists(out):
        die(f"{out} exists; not overwritten")
    repo = Repo(repo_path)
    tree = {e.path.decode("utf-8"): e for e in iter_tree_contents(repo.object_store, repo[commit.encode()].tree)}

    def blob(p):
        if p not in tree:
            die(f"{p} is not in commit {commit}")
        return repo.object_store[tree[p].sha].data

    files, meta, dmeta = {}, {}, {}
    with tarfile.open(old, "r:gz") as t:
        for m in t.getmembers():
            if not (m.name == TOP or m.name.startswith(TOP + "/")):
                die(f"unexpected member {m.name}")
            rel = m.name[len(TOP) + 1:]
            if m.isdir():
                dmeta[rel] = (m.mode, m.mtime)
            elif m.isfile():
                files[rel] = t.extractfile(m).read()
                meta[rel] = (m.mode, m.mtime)
            else:
                die(f"unexpected member type {m.name}")
    for k in REPLACED:
        if k not in files:
            die(f"old archive has no {k}")
    if any(k.split("/")[0] in NEW for k in files):
        die("old archive already holds one of the new folders")
    nold = len(files)
    paper = blob("campaign/phase12_gpu/paper/PAPER.md")
    long_ = blob("campaign/phase12_gpu/paper/PAPER_with_appendices.md")
    if not paper.startswith(b"# ") or b"Version 1.4.1" not in paper[:600]:
        die("the report at the commit is not version 1.4.1")
    if not long_.startswith(paper + b"\n## Appendix A."):
        die("the long form does not start with the report")
    errata = blob("ERRATA.md")
    if not errata.replace(b"\r\n", b"\n").startswith(files["ERRATA.md"].replace(b"\r\n", b"\n").rstrip(b"\n") + b"\n"):
        die("ERRATA.md at the commit does not begin with the errata of version 1.2")
    files["ERRATA.md"] = errata
    files["README.md"] = open(readme_path, "rb").read()
    files["REPRODUCE.md"] = files["REPRODUCE.md"].rstrip(b"\n") + b"\n\n" + open(repro_add_path, "rb").read()
    files["paper/PAPER.md"], files["paper/PAPER_with_appendices.md"] = paper, long_
    omitted, added, seen, nlfs = [], 0, set(), 0
    for p in sorted(tree):
        if not any(p.startswith(f"campaign/{d}/") for d in NEW):
            continue
        e = tree[p]
        if e.mode not in (0o100644, 0o100755):
            die(f"unexpected tree entry {p} mode {oct(e.mode)}")
        b = repo.object_store[e.sha].data
        r = p[len("campaign/"):]
        seen.add(r)
        ptr = lfs_pointer(b)
        if ptr:
            nlfs += 1
            omitted.append((r, ptr[0], ptr[1], what(r, True)))
            continue
        if len(b) > cap and r not in INCLUDE:
            omitted.append((r, len(b), h16(b), what(r, False)))
            continue
        files[r] = b
        added += 1
    if INCLUDE - seen:
        die(f"INCLUDE names files that are not in the commit: {sorted(INCLUDE - seen)}")
    for dst, src in EXTRA.items():
        if dst in files:
            die(f"EXTRA target {dst} is already in the archive")
        files[dst] = blob(src)
    nlatex = 0
    for p in sorted(tree):
        if p.startswith(LATEX):
            files["paper/latex/" + p[len(LATEX):]] = blob(p)
            nlatex += 1
    nproc = 0
    for p in sorted(tree):
        if p.startswith(PROCESS):
            files[p] = blob(p)
            nproc += 1
    for dst, src in TOPFILES.items():
        if dst in files:
            die(f"{dst} is already in the archive")
        files[dst] = blob(src)
    ledger = files.get("phase11_methods/ledger.jsonl")
    nled = sum(1 for x in (ledger or b"").splitlines() if x.strip())
    if not ledger or f"({nled:,} entries".encode() not in long_:
        die(f"the note of the long form does not give the ledger count of the archive ({nled:,} entries)")
    files["OMITTED_v14.tsv"] = ("path\tbytes\tsha256_16\twhat\n" + "".join(
        f"{p}\t{n}\t{s}\t{w}\n" for p, n, s, w in sorted(omitted))).encode("utf-8")
    files.pop("MANIFEST.tsv")
    man = "path\tbytes\tsha256_16\n" + "".join(f"{p}\t{len(b)}\t{h16(b)}\n" for p, b in sorted(files.items()))
    files["MANIFEST.tsv"] = man.encode("utf-8")
    now = int(time.time())
    part = out + ".part"
    with tarfile.open(part, "w:gz") as t:
        dirs = sorted({"/".join(p.split("/")[:i]) for p in files for i in range(1, p.count("/") + 1)})
        for d in [""] + dirs:
            mo, mt = dmeta.get(d, (0o777, now))
            ti = tarfile.TarInfo(TOP + ("/" + d if d else ""))
            ti.type = tarfile.DIRTYPE; ti.mode = mo; ti.mtime = mt
            t.addfile(ti)
        for p, b in sorted(files.items()):
            mo, mt = meta.get(p, (0o755 if p.endswith(".sh") else 0o666, now))
            if p in REPLACED:
                mt = now
            ti = tarfile.TarInfo(f"{TOP}/{p}")
            ti.size = len(b); ti.mode = mo; ti.mtime = mt
            t.addfile(ti, io.BytesIO(b))
    with tarfile.open(part, "r:gz") as t:
        got = {m.name[len(TOP) + 1:]: t.extractfile(m).read() for m in t.getmembers() if m.isfile()}
    rows = {}
    for line in got["MANIFEST.tsv"].decode("utf-8").splitlines()[1:]:
        p, n, s = line.split("\t")
        rows[p] = (int(n), s)
    bad = [p for p, b in got.items() if p != "MANIFEST.tsv" and rows.get(p) != (len(b), h16(b))]
    if bad or set(rows) != set(got) - {"MANIFEST.tsv"}:
        die(f"manifest check failed: {bad[:5]}; the failed archive is {part}")
    os.replace(part, out)
    print(json.dumps(dict(out=out, commit=commit, files=len(got), carried_from_v12=nold - len(REPLACED),
                          added_from_new_folders=added, extra=len(EXTRA), latex_files=nlatex, process_files=nproc,
                          omitted=len(omitted), omitted_lfs=nlfs, omitted_bytes=sum(n for _, n, _, _ in omitted),
                          ledger_entries=nled, bytes=os.path.getsize(out))))


if __name__ == "__main__":
    main()
