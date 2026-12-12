#!/bin/bash
# make_cores21.sh -- writes the Phase 21 instrument (PREREG_phase21.md Section 2): a byte copy of the files that
# ../phase17_closure/pinned17.sha256 lists under ../phase17_cores/ (all but controls.json), after that pin verifies, with
# r14c.py replaced by patch21.py's registered lines applied to the pinned r14c.py.
# Usage (from campaign/phase21_cert): bash make_cores21.sh [TARGET]   TARGET defaults to ../phase21_cores; the rehearsal
# uses ../phase21_rehearsal.  Refuses to overwrite an existing folder.  Then, in TARGET, "python r14c.py control
# controls.json" WITHOUT P21_CERT_PENDING (the copy's controls k1 to k16 on the glucose4 path) before the pin;
# check_cores21.sh verifies the result.
set -eu
HERE=$(cd "$(dirname "$0")" && pwd -P)
SRC=$(cd "$HERE/../phase17_cores" && pwd -P)
DST="${1:-$HERE/../phase21_cores}"
[ ! -e "$DST" ] || { echo "$DST exists"; exit 1; }
( cd "$HERE/../phase17_closure" && sha256sum -c --quiet pinned17.sha256 ) || { echo "Phase 17 pin does not verify"; exit 1; }
mkdir -p "$DST/library" "$DST/results"
grep '  \.\./phase17_cores/' "$HERE/../phase17_closure/pinned17.sha256" | sed 's|^[0-9a-f]*  \.\./phase17_cores/||' \
  | grep -v '^controls\.json$' | while read -r f; do cp -p "$SRC/$f" "$DST/$f"; done
python3 "$HERE/patch21.py" apply "$SRC/r14c.py" "$DST/r14c.py" > /dev/null || { echo "patch21 failed"; exit 1; }
bash "$HERE/check_cores21.sh" "$DST" nocode && echo "CORES21_OK"
