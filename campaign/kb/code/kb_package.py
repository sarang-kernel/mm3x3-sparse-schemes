"""kb_package.py - (1) pack the full knowledge base (with index + transcripts) into mm3x3_kb.tgz in the current directory;
(2) copy the light part of the KB (entry, compiled tables, records, code, query tools) into the campaign archive as kb/,
add a README pointer once, regenerate the archive MANIFEST and mm3x3_campaign_archive.tgz in the current directory.
Usage: python kb_package.py [--no-archive]
"""
import os, sys, shutil, tarfile, hashlib, time, re
KB = r"C:\Users\saran\Documents\Development\mm3x3-sparse-schemes\campaign\kb"
ROOT = r"C:\Users\saran\Documents\Development\mm3x3-sparse-schemes\campaign\archive_work\mm3x3_campaign_archive"
MARK = "<!-- kb-v1 -->"
def pack_kb(out="mm3x3_kb.tgz"):
    with tarfile.open(out, "w:gz") as tf:
        tf.add(KB, arcname="mm3x3_kb", filter=lambda ti: None if "__pycache__" in ti.name or ti.name.endswith(".tmp") else ti)
    return os.path.getsize(out)
LIGHT = ["KB_ENTRY.md", "STATS.json", "FAILURES.jsonl", "FAILURES.tsv", "EXPERIMENTS.tsv", "DO_NOT_REPEAT.tsv", "OPEN_ITEMS.tsv",
         "kbq.py", "kb_add.py", "records", "code"]
def sync_archive(out="mm3x3_campaign_archive.tgz"):
    dst = os.path.join(ROOT, "kb")
    if os.path.isdir(dst): shutil.rmtree(dst)
    os.makedirs(dst)
    for n in LIGHT:
        s = os.path.join(KB, n)
        if os.path.isdir(s): shutil.copytree(s, os.path.join(dst, n), ignore=shutil.ignore_patterns("__pycache__"))
        elif os.path.exists(s): shutil.copy2(s, os.path.join(dst, n))
    open(os.path.join(dst, "INDEX_NOT_INCLUDED.txt"), "w").write(
        "The search index (index/kb.sqlite, vectors) and raw transcripts are in the separate bundle mm3x3_kb.tgz.\n"
        "To rebuild them here: python code/kb_sources.py && (extraction cache) && python code/kb_index.py - see KB_ENTRY.md section 5.\n")
    rp = os.path.join(ROOT, "README.md"); R = open(rp, encoding="utf-8").read()
    if MARK not in R:
        R = R.rstrip() + ("\n\n## Machine-readable knowledge base " + MARK + "\n`kb/KB_ENTRY.md` is the entry point for workers: compiled failure log (`kb/FAILURES.tsv`), "
                          "experiment table, do-not-repeat list, open items and hand-curated state records; the full indexed version "
                          "(SQLite FTS5 + LSA vectors, raw transcripts) ships separately as `mm3x3_kb.tgz`.\n")
        open(rp, "w", encoding="utf-8").write(R)
    rows = []
    for dp, dn, fn in os.walk(ROOT):
        for f in fn:
            rel = os.path.relpath(os.path.join(dp, f), ROOT).replace("\\", "/")
            if rel == "MANIFEST.md": continue
            p = os.path.join(dp, f); rows.append((rel, os.path.getsize(p), hashlib.sha256(open(p, "rb").read()).hexdigest()[:16]))
    rows.sort()
    man = (f"# MANIFEST\n\nGenerated {time.strftime('%Y-%m-%d %H:%M')}. {len(rows)+1} files. Columns: path, bytes, sha256 (first 16 hex).\n\n"
           "| path | bytes | sha256[:16] |\n|---|---|---|\n" + "".join(f"| `{f}` | {n:,} | `{h}` |\n" for f, n, h in rows))
    open(os.path.join(ROOT, "MANIFEST.md"), "w", encoding="utf-8").write(man)
    with tarfile.open(out, "w:gz") as tf: tf.add(ROOT, arcname="mm3x3_campaign_archive")
    return len(rows) + 1, os.path.getsize(out)
if __name__ == "__main__":
    print("kb bytes", pack_kb())
    if "--no-archive" not in sys.argv: print("archive files, bytes", sync_archive())
