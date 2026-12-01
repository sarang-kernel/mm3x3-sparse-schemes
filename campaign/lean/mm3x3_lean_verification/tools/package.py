"""tools/package.py

Writes mm3x3_lean_verification.tgz in the parent directory of the project.  The archive contains the Lean sources, the
data, the drivers, the documents and the result files.  It leaves out the build directory .lake (rebuilt by `lake build`),
the CNF and proof files (rebuilt by tools/make_cnf.py and tools/run_lrat.py) and scratch files.  A list of SHA-256
digests of every packed file is written to MANIFEST.sha256 inside the archive.

Usage (from the project root):  python tools/package.py
"""
import hashlib
import io
import os
import tarfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NAME = "mm3x3_lean_verification"
SKIP_DIRS = {".lake", "scratch", "cnf", "__pycache__", "second_kernel"}
SKIP_EXT = {".cnf", ".lrat", ".ndjson", ".olean", ".ilean", ".pyc"}


def files():
    for root, dirs, fs in os.walk(ROOT):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for f in sorted(fs):
            if os.path.splitext(f)[1] in SKIP_EXT or f.endswith(".log"):
                continue
            yield os.path.join(root, f)


def main():
    out = os.path.join(os.path.dirname(ROOT), NAME + ".tgz")
    paths = list(files())
    lines = []
    with tarfile.open(out, "w:gz") as tar:
        for p in paths:
            rel = os.path.relpath(p, ROOT).replace(os.sep, "/")
            lines.append(hashlib.sha256(open(p, "rb").read()).hexdigest() + "  " + rel)
            tar.add(p, arcname=NAME + "/" + rel)
        data = ("\n".join(lines) + "\n").encode()
        info = tarfile.TarInfo(NAME + "/MANIFEST.sha256"); info.size = len(data)
        tar.addfile(info, io.BytesIO(data))
    print(out, len(paths), "files", os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
