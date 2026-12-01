#!/bin/bash
# run19.sh -- Phase 19 scored runs: checks every pinned file and the interpreter versions, refuses the dry-run variables, then runs one
# lane of q19.py.  Usage: nohup ./run19.sh q1 A > results/run_A.out 2>&1 &   (and the same with B)
set -u
cd "$(dirname "$0")"
PY=/ephemeral/sarang/envs/qc/bin/python
mkdir -p results
if ! sha256sum -c --quiet pinned19.sha256; then
  echo "run19: a pinned file has changed; nothing run" >&2
  exit 1
fi
if [ "python $($PY -c 'import sys; print(sys.version.split()[0])')" != "$(sed -n 1p env19.txt)" ] || \
   [ "numpy $($PY -c 'import numpy; print(numpy.__version__)')" != "$(sed -n 2p env19.txt)" ]; then
  echo "run19: the Python or numpy version differs from env19.txt; nothing run" >&2
  exit 1
fi
for v in DRY19 RES19 WORK19 CAP19_H W19 LEAD19 Q18ROWS19 RETDUMP X24DISTINCT TG19; do
  if [ -n "${!v:-}" ]; then echo "run19: $v is set; nothing run" >&2; exit 1; fi
done
exec nice -n 19 "$PY" q19.py "$@"
