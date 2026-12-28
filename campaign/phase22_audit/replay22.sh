#!/bin/bash
# replay22.sh KEYDIR PROOF.zst OUT.json -- replay one retained Phase 22 LRAT proof with the pinned lrat-check (28 Dec 2026):
# decompress the formula and the proof, compare both digests with cert/xcert.jsonl, run lrat-check, record its verdict.
set -u
D=$1; P=$2; OUT=$3; T=/ephemeral/sarang/p20tools/bin/lrat-check; W=$(mktemp -d /ephemeral/sarang/replay22.XXXX)
gzip -dc "$D/formula.cnf.gz" > $W/f.cnf
zstd -dqc "$P" > $W/p.lrat
fs=$(sha256sum $W/f.cnf | cut -c1-64); ps=$(sha256sum $W/p.lrat | cut -c1-64); ts=$(sha256sum $T | cut -c1-64)
/usr/bin/time -f "%e %M" -o $W/time $T $W/f.cnf $W/p.lrat > $W/check.log 2>&1; rc=$?
python3 - "$OUT" "$fs" "$ps" "$ts" "$rc" "$W" "$P" <<'PY'
import json, sys
out, fs, ps, ts, rc, w, p = sys.argv[1:]
log = open(w + "/check.log").read()
t = open(w + "/time").read().split()
row = next(json.loads(l) for l in open("cert/xcert.jsonl") if l.strip() and json.loads(l).get("proof_zst") == p)
json.dump(dict(key=row["key"], proof=p.split("/")[-1], formula_sha256=fs, formula_matches_record=fs == row["build"]["dimacs_sha256"],
               proof_sha256=ps, proof_matches_record=ps == row["proof_sha256"], checker_sha256=ts,
               checker_matches_pinned=ts == row["tools"]["lrat-check"], rc=int(rc), verified="c VERIFIED" in log,
               wall_s=float(t[0]), max_rss_kb=int(t[1]), log=log.strip().splitlines()), open(out, "w"), indent=1)
PY
rm -rf $W
cat $OUT
