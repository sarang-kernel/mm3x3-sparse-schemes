#!/bin/bash
# pin19.sh -- Phase 19 pin (28 November 2026): SHA-256 of every file the phase depends on (pinned19.sha256), the environment (env19.txt).
# Refuses to overwrite an existing pin.  Rebuilds the three binaries from the pinned source with the recorded commands and requires
# byte-identical results; requires that the test output passed and was produced by exactly the files being pinned (its DIGEST lines).
# Prints PIN19_OK on success.
set -eu
cd "$(dirname "$0")"
PY=/ephemeral/sarang/envs/qc/bin/python
T15=/data/ruchita-v2/runs/P15_lib_20261122
ST=$T15/campaign/phase10_search/states
D18=/data/ruchita-v2/runs/P18_reduction_20261127
[ -e pinned19.sha256 ] && { echo "pin19: pinned19.sha256 exists; refusing to overwrite" >&2; exit 1; }
grep -q '^T19_OK checks ' dev/t19.out
if grep -q '^FAIL' dev/t19.out; then echo "pin19: a check failed" >&2; exit 1; fi
[ "$(grep -c '^PASS' dev/t19.out)" = "$(sed -n 's/^T19_OK checks //p' dev/t19.out)" ] || { echo "pin19: PASS count differs from the recorded number of checks" >&2; exit 1; }
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
gcc -O2 -Wall -Wextra -DP=3 exc19.c -o $TMP/exc19_3
gcc -O2 -Wall -Wextra -DP=3 -DTESTTG exc19.c -o $TMP/exc19_3t
gcc -O2 -Wall -Wextra -DP=5 exc19.c -o $TMP/exc19_5
for b in exc19_3 exc19_3t exc19_5; do cmp -s $TMP/$b bin/$b || { echo "pin19: bin/$b differs from a rebuild of its source" >&2; exit 1; }; done
n=0
while read -r tag f h; do
  [ "$tag" = DIGEST ] || continue
  [ "$(sha256sum "$f" | cut -d' ' -f1)" = "$h" ] || { echo "pin19: dev/t19.out was produced with another $f" >&2; exit 1; }
  n=$((n+1))
done < dev/t19.out
[ $n = 15 ] || { echo "pin19: dev/t19.out has $n digest lines, expected 15" >&2; exit 1; }
{
  echo "python $($PY -c 'import sys; print(sys.version.split()[0])')"
  echo "numpy $($PY -c 'import numpy; print(numpy.__version__)')"
  gcc --version | head -1
  uname -srm
  echo "cpus $(nproc)"
  echo "compile: gcc -O2 -Wall -Wextra -DP=3 exc19.c -o bin/exc19_3; gcc -O2 -Wall -Wextra -DP=3 -DTESTTG exc19.c -o bin/exc19_3t; gcc -O2 -Wall -Wextra -DP=5 exc19.c -o bin/exc19_5"
} > env19.txt
sha256sum PREREG_phase19.md env19.txt exc19.c lib19.py lib18.py q19.py z19.py t19.py run19.sh pin19.sh \
  bin/exc19_3 bin/exc19_3t bin/exc19_5 dev/t19.out \
  inputs/R_p3.txt inputs/R_p5.txt inputs/Smirnov_p3.txt inputs/LaneA_p3.txt inputs/C235e_p3.txt inputs/ClassD_p3.txt \
  $ST/R.txt $ST/Smirnov.txt $ST/LaneA.txt $ST/C235e.txt $ST/ClassD.txt $T15/campaign/phase10_search/s138_62_classes.json \
  $D18/work/q1_R_p3/states.bin $D18/work/q1_Smirnov_p3/states.bin $D18/work/q1_R_p5/states.bin > pinned19.sha256
mkdir -p results work
echo "files $(wc -l < pinned19.sha256)"
echo "pinned19.sha256 $(sha256sum pinned19.sha256 | cut -d' ' -f1)"
echo "env19.txt $(sha256sum env19.txt | cut -d' ' -f1)"
echo PIN19_OK
