#!/bin/bash
# run18.sh -- Phase 18 scored runs: checks every pinned file and the interpreter versions, then runs one q18.py command (q1, dumps, q2,
# q2check) with W workers.  Usage: ./run18.sh <command> <W>   (in the background: nohup ./run18.sh q1 8 > results/run_q1.out 2>&1 &)
set -u
cd "$(dirname "$0")"
PY=/ephemeral/sarang/envs/qc/bin/python
mkdir -p results
if ! sha256sum -c --quiet pinned18.sha256; then
  echo "run18: a pinned file has changed; nothing run" >&2
  exit 1
fi
if [ "python $($PY -c 'import sys; print(sys.version.split()[0])')" != "$(sed -n 1p env18.txt)" ] || \
   [ "numpy $($PY -c 'import numpy; print(numpy.__version__)')" != "$(sed -n 2p env18.txt)" ]; then
  echo "run18: the Python or numpy version differs from env18.txt; nothing run" >&2
  exit 1
fi
if [ -n "${DRY18:-}" ] || [ -n "${RES18:-}" ] || [ -n "${WORK18:-}" ] || [ -n "${CAP18_H:-}" ] || [ -n "${LEAD18:-}" ] || [ -n "${BREAK18:-}" ] || [ -n "${RESERVE18:-}" ]; then
  echo "run18: dry-run variables are set; nothing run" >&2
  exit 1
fi
exec nice -n 19 "$PY" q18.py "$@"
