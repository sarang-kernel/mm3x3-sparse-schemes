#!/bin/bash
# cert_tools.sh -- builds the pilot's tools from source (PREREG_phase20.md Section 10) into /ephemeral/sarang/p20tools:
# CaDiCaL (its latest numbered release tag, rel-X.Y.Z) and lrat-check of the drat-trim repository (its default branch head), at the
# commits recorded in commits.txt.  Refuses to run if the folder exists.  Exit 0 and TOOLS20_OK if both build and
# "cadical --help" lists the LRAT options.
set -eu -o pipefail
T=/ephemeral/sarang/p20tools
[ ! -e "$T" ] || { echo "$T exists"; exit 1; }
mkdir -p "$T/src" "$T/bin"
cd "$T/src"
git clone --quiet https://github.com/arminbiere/cadical.git
git clone --quiet https://github.com/marijnheule/drat-trim.git
cd cadical
tag=$(git tag -l 'rel-[0-9]*.[0-9]*.[0-9]*' | sort -V | tail -1)     # the latest numbered release (not old tags such as rel-06w)
git checkout --quiet "$tag"
./configure > ../cadical_configure.log 2>&1
make -j4 > ../cadical_make.log 2>&1
cp build/cadical "$T/bin/cadical"
echo "cadical $tag $(git rev-parse HEAD)" > "$T/commits.txt"
cd ../drat-trim
gcc -O2 -o lrat-check lrat-check.c > ../lrat_make.log 2>&1
cp lrat-check "$T/bin/lrat-check"
echo "drat-trim $(git rev-parse HEAD)" >> "$T/commits.txt"
"$T/bin/cadical" --help 2>&1 | grep -q -- '--lrat' || { echo "cadical has no --lrat option"; exit 1; }
cat "$T/commits.txt"
echo TOOLS20_OK
