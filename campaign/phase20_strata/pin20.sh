#!/bin/bash
# pin20.sh -- writes pinned20.sha256 (paths relative to campaign/phase20_strata) and env20.txt, and checks the pin
# (PREREG_phase20.md Section 11).  Run once at the pin, after the tests, the rehearsal (rh/) and the controls of the copies,
# before the driver and the pilot start.  Pinned: this phase's files and test outputs, the copy's file list and controls
# (check_cores20.sh), the rehearsal's set files, rows, CPU and memory files and its summary (rh/rehearsal20.json, rh/w20),
# the pilot's plan, its tools (binaries and the commits they were built from), and the inputs read by summarize20.py.
set -eu -o pipefail
cd "$(dirname "$0")"
TOOLS=/ephemeral/sarang/p20tools
[ ! -e pinned20.sha256 ] || { echo "pinned20.sha256 exists"; exit 1; }
for d in ../phase20_cores ../phase20_rehearsal ../phase20_cert; do bash check_cores20.sh "$d"; [ -f "$d/controls.json" ] || [ "$d" = ../phase20_cert ] || { echo "no controls in $d"; exit 1; }; done
python3 - <<'EOF' || { echo "the two copies' controls share a control folder (run them one at a time)"; exit 1; }
import json, os, sys
SHARED = "ctl_20261201T170019Z"          # the control folder the two copies' first, simultaneous controls runs shared
d = []
for p in ("../phase20_cores", "../phase20_rehearsal"):
    c = json.load(open(p + "/controls.json.r14x.json")).get("control_dir")
    d.append(os.path.realpath(os.path.join("../phase13_patterns", c)) if c else None)   # r14x writes it under its own folder
sys.exit(0 if d[0] and d[1] and d[0] != d[1] and SHARED not in (os.path.basename(d[0]), os.path.basename(d[1])) else 1)
EOF
[ -f rh/rehearsal20.json ] && [ -f rh/w20 ] || { echo "no rehearsal summary"; exit 1; }
python3 -c 'import json, sys; sys.exit(0 if json.load(open("rh/rehearsal20.json"))["ok"] else 1)' || { echo "the rehearsal did not pass"; exit 1; }
[ -f cert/plan.json ] && [ -f cert/selftest.json ] || { echo "no pilot plan or tool self-test"; exit 1; }
[ ! -e started20 ] && [ ! -d sets20 ] && ! ls -d ../phase20_cores/E20_* > /dev/null 2>&1 || { echo "the phase has started"; exit 1; }
# the test outputs: each ends in its OK line, and every file a test names in a DIGEST line is the file pinned now
for x in "synth20 T20_SYNTH_OK" "real20 T20_REAL_OK" "dry20 DRY20_OK" "cert20 CERT20_OK"; do
  set -- $x
  [ "$(tail -n 1 "tests/$1.out")" = "$2" ] || { echo "tests/$1.out does not end in $2"; exit 1; }
  ! grep -q '^FAIL' "tests/$1.out" || { echo "tests/$1.out has a FAIL line"; exit 1; }
  grep '^DIGEST ' "tests/$1.out" | while read -r _ f h; do
    [ "$(sha256sum "$f" | cut -c1-64)" = "$h" ] || { echo "tests/$1.out was made with another $f"; exit 1; }
  done
  [ "$(grep -c '^DIGEST ' "tests/$1.out")" -ge 2 ] || { echo "tests/$1.out has no DIGEST lines"; exit 1; }
done
{
  for f in PREREG_phase20.md p20_driver.sh make_sets20.py summarize20.py check_cores20.sh make_cores20.sh pin20.sh \
           t20_synth.py t20_dry.sh t20_cert.py tests/synth20.out tests/real20.out tests/dry20.out tests/cert20.out rh20.sh cert20.py \
           cert_tools.sh \
           rh/rehearsal20.json rh/w20 rh/mem.tsv rh/sets.sha256 rh/rh20.log cert/plan.json cert/selftest.json \
           ../phase20_cores/controls.json ../phase20_rehearsal/controls.json \
           ../phase17_closure/pinned17.sha256 ../phase17_closure/summarize17.py ../phase17_closure/sets17/manifest17.json \
           ../phase17_closure/results/strata17_20261128T065654Z.json ../phase16_r6/summarize16.py ../phase16_r6/q3snap.json.gz \
           ../phase16_r6/sets16/manifest16.json ../phase13_patterns/summarize13.py ../phase13_patterns/r14x.py; do
    sha256sum "$f"
  done
  find rh/sets -type f | LC_ALL=C sort | xargs -r sha256sum
  find ../phase20_rehearsal -path '*/E20_RH*' -type f \( -name 'shard_*.jsonl' -o -name 'cpu_*.json' -o -name 'run.log' \) | LC_ALL=C sort | xargs -r sha256sum
  sha256sum "$TOOLS/bin/cadical" "$TOOLS/bin/lrat-check" "$TOOLS/commits.txt"
} > pinned20.sha256.tmp
mv pinned20.sha256.tmp pinned20.sha256
sha256sum -c --quiet pinned20.sha256 || { echo "pin check failed"; exit 1; }
echo "PIN20_OK $(wc -l < pinned20.sha256) files, $(sha256sum pinned20.sha256 | cut -c1-64)"
{
  echo "env.sh $(sha256sum /ephemeral/sarang/env.sh | cut -c1-64)"
  echo "python on PATH after env.sh: $(bash -c 'source /ephemeral/sarang/env.sh > /dev/null 2>&1; command -v python; python --version' 2>&1 | tr '\n' ' ')"
  echo "satlib $(find /ephemeral/sarang/envs/satlib -type f | LC_ALL=C sort | xargs sha256sum | sha256sum | cut -c1-64) ($(find /ephemeral/sarang/envs/satlib -type f | wc -l) files)"
  for d in ../phase20_cores ../phase20_rehearsal ../phase20_cert; do
    echo "code_sha of $d: $(cd "$d" && bash -c 'source /ephemeral/sarang/env.sh > /dev/null 2>&1; PYTHONPATH=/ephemeral/sarang/envs/satlib python r14c.py code_sha')"
  done
  echo "tools: $(tr '\n' ' ' < "$TOOLS/commits.txt")"
  echo "cadical $("$TOOLS/bin/cadical" --version 2>&1 | head -1)"
  echo "W of the rehearsal: $(cat rh/w20)"
  echo "node memory: $(free -g | awk '/^Mem:/ {print $2 " GiB total"}')"
  echo "pin20.sh $(sha256sum pin20.sh | cut -c1-64)"
} > env20.txt
cat env20.txt
