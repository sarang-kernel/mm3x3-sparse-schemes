#!/bin/bash
# make_cores20.sh -- writes the Phase 20 instrument (PREREG_phase20.md Section 2): a byte copy of the files that
# ../phase17_closure/pinned17.sha256 lists under ../phase17_cores/ (all but controls.json), after that pin verifies.
# Usage (from campaign/phase20_strata): bash make_cores20.sh [TARGET]   TARGET defaults to ../phase20_cores; the rehearsal
# uses ../phase20_rehearsal.  Refuses to overwrite an existing folder.  Then, in TARGET, "python r14c.py control
# controls.json" (the controls of the copy) before the pin; check_cores20.sh verifies the result.
set -eu
HERE=$(cd "$(dirname "$0")" && pwd -P)
SRC=$(cd "$HERE/../phase17_cores" && pwd -P)
DST="${1:-$HERE/../phase20_cores}"
[ ! -e "$DST" ] || { echo "$DST exists"; exit 1; }
( cd "$HERE/../phase17_closure" && sha256sum -c --quiet pinned17.sha256 ) || { echo "Phase 17 pin does not verify"; exit 1; }
mkdir -p "$DST/library" "$DST/results"
grep '  \.\./phase17_cores/' "$HERE/../phase17_closure/pinned17.sha256" | sed 's|^[0-9a-f]*  \.\./phase17_cores/||' \
  | grep -v '^controls\.json$' | while read -r f; do cp -p "$SRC/$f" "$DST/$f"; done
bash "$HERE/check_cores20.sh" "$DST" && echo "CORES20_OK"
