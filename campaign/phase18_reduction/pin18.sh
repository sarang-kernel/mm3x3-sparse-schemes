#!/bin/bash
# pin18.sh -- Phase 18 pin (27 November 2026): SHA-256 of every file the phase depends on (pinned18.sha256), the environment (env18.txt).
# Refuses to overwrite an existing pin.  Rebuilds the four binaries from the pinned sources with the recorded commands and requires
# byte-identical results; requires that both test outputs passed and were produced by exactly the files being pinned (their DIGEST lines).
# Prints PIN18_OK on success.
set -eu
cd "$(dirname "$0")"
PY=/ephemeral/sarang/envs/qc/bin/python
T15=/data/ruchita-v2/runs/P15_lib_20261122
ST=$T15/campaign/phase10_search/states
[ -e pinned18.sha256 ] && { echo "pin18: pinned18.sha256 exists; refusing to overwrite" >&2; exit 1; }
grep -q '^SYNTH18_OK' dev/synth18.out
grep -q '^DRY18_OK' dev/dry18.out
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
for p in 3 5 7; do gcc -O2 -Wall -DP=$p -o $TMP/fbp$p fbp.c; done
gcc -O2 -o $TMP/bfsdy12 bfsdy12.c -lm 2>/dev/null
for b in fbp3 fbp5 fbp7 bfsdy12; do cmp -s $TMP/$b bin/$b || { echo "pin18: bin/$b differs from a rebuild of its source" >&2; exit 1; }; done
for out in dev/synth18.out dev/dry18.out; do
  n=0
  while read -r tag f h; do
    [ "$tag" = DIGEST ] || continue
    [ "$(sha256sum "$f" | cut -d' ' -f1)" = "$h" ] || { echo "pin18: $out was produced with another $f" >&2; exit 1; }
    n=$((n+1))
  done < "$out"
  [ $n = 10 ] || { echo "pin18: $out has $n digest lines, expected 10" >&2; exit 1; }
done
{
  echo "python $($PY -c 'import sys; print(sys.version.split()[0])')"
  echo "numpy $($PY -c 'import numpy; print(numpy.__version__)')"
  gcc --version | head -1
  uname -srm
  echo "cpus $(nproc)"
  echo "compile: gcc -O2 -Wall -DP=<p> -o bin/fbp<p> fbp.c (p = 3, 5, 7); gcc -O2 -o bin/bfsdy12 bfsdy12.c -lm"
} > env18.txt
sha256sum PREREG_phase18.md env18.txt fbp.c lib18.py q18.py t18_synth.py t18_dry.sh run18.sh pin18.sh bfsdy12.c \
  inputs/s138_exact.txt inputs/s138_variantA_exact.txt inputs/s138_variantB_exact.txt inputs/hks_exp.jsonl \
  bin/fbp3 bin/fbp5 bin/fbp7 bin/bfsdy12 dev/synth18.out dev/dry18.out \
  $ST/R.txt $ST/Smirnov.txt $ST/LaneA.txt $ST/C235e.txt $ST/ClassD.txt $ST/R_den8_cap142/dump.txt \
  $T15/campaign/phase10_search/s138_62_classes.json > pinned18.sha256
mkdir -p results
echo "files $(wc -l < pinned18.sha256)"
echo "pinned18.sha256 $(sha256sum pinned18.sha256 | cut -d' ' -f1)"
echo "env18.txt $(sha256sum env18.txt | cut -d' ' -f1)"
echo PIN18_OK
