#!/bin/bash
# keptcheck22.sh (28 Dec 2026): check the 27 retained compressed Phase 22 proofs against cert/xcert.jsonl:
# proof_zst_sha256 of each file, and proof_sha256 of its decompressed stream.  Writes kept22_check.json.
cd "$(dirname "$0")"
python3 - <<'PY'
import json, os, hashlib, subprocess
K = "/ephemeral/sarang/p22proofs/kept"
rows = [json.loads(l) for l in open("cert/xcert.jsonl") if l.strip()]
want = [r for r in rows if r.get("proof_zst")]
out = []
for r in want:
    p = os.path.join(K, os.path.basename(r["proof_zst"]))
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 24), b""): h.update(b)
    zok = h.hexdigest() == r["proof_zst_sha256"]
    d = hashlib.sha256()
    pr = subprocess.Popen(["zstd", "-dc", p], stdout=subprocess.PIPE)
    n = 0
    for b in iter(lambda: pr.stdout.read(1 << 24), b""): d.update(b); n += len(b)
    pr.wait()
    out.append(dict(file=os.path.basename(p), zst_bytes=os.path.getsize(p), raw_bytes=n, zst_sha256_ok=zok,
                    raw_sha256_ok=d.hexdigest() == r["proof_sha256"]))
    print(out[-1], flush=True)
json.dump(dict(n=len(out), all_ok=all(x["zst_sha256_ok"] and x["raw_sha256_ok"] for x in out), files=out), open("kept22_check.json", "w"), indent=1)
PY
