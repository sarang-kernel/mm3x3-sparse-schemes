"""repo_tools/replay_artifact_history.py

Rebuilds the history of the project's saved files as git commits.  The input is a JSON file with one record per saved
version (artifact id, version number, file name, creation time in milliseconds since 1970 UTC, size, SHA-256, the
session that saved it, and the path of the stored copy).  Versions saved together (same session, within five seconds of
each other) become one commit.  Every commit carries the original save time as its author and committer date, so
`git log` shows when each version of each file was produced.

Files go to artifacts/<file name>; files uploaded by the user go to artifacts/uploads/<file name>.  When two different
saved files share a name, the first eight characters of the artifact id are added to the name.

Usage (from the repository root):  python repo_tools/replay_artifact_history.py versions_with_paths.json
The git identity and configuration are taken from the environment (GIT_AUTHOR_NAME, GIT_CONFIG_COUNT, ...).
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def git(*args, date=None):
    env = dict(os.environ)
    if date is not None:
        env["GIT_AUTHOR_DATE"] = env["GIT_COMMITTER_DATE"] = date
    r = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace",
                       env=env)
    if r.returncode != 0:
        raise RuntimeError("git %s failed: %s" % (args[:2], r.stderr[-1500:]))
    return r.stdout


def target_paths(versions):
    names = defaultdict(set)
    for v in versions:
        names[v["filename"]].add(v["aid"])
    out = {}
    for v in versions:
        stem, ext = os.path.splitext(v["filename"])
        if v["filename"].endswith(".tar.gz"):
            stem, ext = v["filename"][:-7], ".tar.gz"
        name = v["filename"] if len(names[v["filename"]]) == 1 else "%s__%s%s" % (stem, v["aid"][:8], ext)
        out[v["vid"]] = os.path.join("artifacts", "uploads", name) if v["upload"] else os.path.join("artifacts", name)
    return out


def groups(versions):
    cur, out = [], []
    for v in sorted(versions, key=lambda x: (x["t"], x["vid"])):
        if cur and (v["frame"] != cur[0]["frame"] or v["t"] - cur[0]["t"] > 5000):
            out.append(cur); cur = []
        cur.append(v)
    if cur:
        out.append(cur)
    return out


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    data = json.load(open(sys.argv[1]))
    versions, frames = data["versions"], data.get("frames", {})
    paths = target_paths(versions)
    index = []
    for k, grp in enumerate(groups(versions), 1):
        for v in grp:
            dst = os.path.join(ROOT, paths[v["vid"]])
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copyfile(v["path"], dst)
            digest = sha256(dst)
            if digest != v["sha"]:
                raise RuntimeError("checksum mismatch for %s version %s" % (v["filename"], v["ver"]))
            index.append(dict(path=paths[v["vid"]].replace(os.sep, "/"), version=v["ver"], artifact_id=v["aid"],
                              version_id=v["vid"], saved_utc=time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime(v["t"] / 1000)),
                              bytes=v["size"], sha256=digest, uploaded=bool(v["upload"])))
        git("add", "--", *[paths[v["vid"]] for v in grp])
        names = ["%s v%d" % (v["filename"], v["ver"]) for v in grp]
        subject = ("Upload: " if grp[0]["upload"] else "Save: ") + ", ".join(names[:3]) + \
                  (" and %d more" % (len(names) - 3) if len(names) > 3 else "")
        fr = frames.get(grp[0]["frame"] or "", {})
        who = "user upload" if grp[0]["upload"] else ("worker " + fr["delegate"] if fr.get("delegate") else "main session")
        body = ["Saved %s UTC by the %s." % (time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime(grp[0]["t"] / 1000)), who), ""]
        body += ["%s (version %d, %d bytes, artifact %s)" % (paths[v["vid"]].replace(os.sep, "/"), v["ver"], v["size"], v["aid"])
                 for v in grp]
        desc = (grp[0].get("desc") or "").strip().replace("\r", " ").replace("\n", " ")
        if desc:
            body += ["", "Description recorded with the first file: " + desc]
        git("commit", "-q", "-m", subject[:200], "-m", "\n".join(body), date="%d +0000" % (grp[0]["t"] // 1000))
        if k % 25 == 0:
            print(k, "commits", flush=True)
    os.makedirs(os.path.join(ROOT, "artifacts"), exist_ok=True)
    json.dump(index, open(os.path.join(ROOT, "artifacts", "VERSION_INDEX.json"), "w"), indent=1)
    print("replayed", len(versions), "versions")


if __name__ == "__main__":
    main()
