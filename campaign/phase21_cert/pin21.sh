#!/bin/bash
# pin21.sh -- writes pinned21.sha256 (paths relative to campaign/phase21_cert) and env21.txt, and checks the pin
# (PREREG_phase21.md Section 10).  Run once at the pin, after the tests, the measurements, the rehearsal (rh/) and the
# controls of the copy, before the driver starts.  Pinned: this phase's files and test outputs, the copy's controls
# (check_cores21.sh), the rehearsal's set files, rows, records, CPU and memory files and its summaries (rh/rehearsal21.json
# of rh21.sh and rh/rehearsal21b.json of rh21b.sh, which must be ok; rh/w21), the pool's self-test (cert/selftest.json), the measurements (results/measurements21.json), the tools (binaries
# and the commits they were built from), the inputs read by summarize21.py and summarize20.py, the rehearsal pools' CPU files
# (counted in "used") and the pilot's plan.json and build.json files (read by summarize21's CTL and Section 7 checks).
set -eu -o pipefail
cd "$(dirname "$0")"
TOOLS=/ephemeral/sarang/p20tools
[ ! -e pinned21.sha256 ] || { echo "pinned21.sha256 exists"; exit 1; }
bash check_cores21.sh ../phase21_cores; bash check_cores21.sh ../phase21_rehearsal
[ -f ../phase21_cores/controls.json ] || { echo "no controls in ../phase21_cores"; exit 1; }
[ -f rh/rehearsal21.json ] && [ -f rh/rehearsal21b.json ] && [ -f rh/w21 ] || { echo "no rehearsal summary (rh21.sh and rh21b.sh)"; exit 1; }
python3 -c 'import json, sys; sys.exit(0 if json.load(open("rh/rehearsal21b.json"))["ok"] else 1)' || { echo "the rehearsal's second run did not pass"; exit 1; }
! pgrep -u "$(id -u)" -f "cert21\.py pool" > /dev/null || { echo "a pool runs"; exit 1; }
[ -f cert/selftest.json ] && python3 -c 'import json, sys; sys.exit(0 if json.load(open("cert/selftest.json"))["ok"] else 1)' \
  || { echo "no passing tool self-test in cert/"; exit 1; }
[ -f results/measurements21.json ] || { echo "no results/measurements21.json"; exit 1; }
! pgrep -u "$(id -u)" -f "p21pre\.sh" > /dev/null || { echo "the measurements still run"; exit 1; }
[ ! -e started21 ] && [ ! -d sets21 ] && ! ls -d ../phase21_cores/E21_* > /dev/null 2>&1 || { echo "the phase has started"; exit 1; }
[ ! -e cert/xcert.jsonl ] || { echo "cert/ holds pool records"; exit 1; }
# the test outputs: each ends in its OK line, and every file a test names in a DIGEST line is the file pinned now
for x in "synth21 T21_SYNTH_OK" "real21 T21_REAL_OK" "dry21 DRY21_OK" "cert21 CERT21_OK"; do
  set -- $x
  [ "$(tail -n 1 "tests/$1.out")" = "$2" ] || { echo "tests/$1.out does not end in $2"; exit 1; }
  ! grep -q '^FAIL' "tests/$1.out" || { echo "tests/$1.out has a FAIL line"; exit 1; }
  grep '^DIGEST ' "tests/$1.out" | while read -r _ f h; do
    [ "$(sha256sum "$f" | cut -c1-64)" = "$h" ] || { echo "tests/$1.out was made with another $f"; exit 1; }
  done
  [ "$(grep -c '^DIGEST ' "tests/$1.out")" -ge 2 ] || { echo "tests/$1.out has no DIGEST lines"; exit 1; }
done
{
  for f in PREREG_phase21.md concept21.md concepts_brief_phase21.md planning21.md p21_driver.sh make_sets21.py summarize21.py \
           cert21.py patch21.py check_cores21.sh make_cores21.sh pin21.sh rh21.sh rh21b.sh t21_synth.py t21_dry.sh t21_cert.py \
           tests/synth21.out tests/real21.out tests/dry21.out tests/cert21.out \
           rh/rehearsal21.json rh/w21 rh/mem.tsv rh/sets.sha256 rh/rh21.log rh/pilot_cpu.json rh/cert/selftest.json rh/cert/xcert.jsonl \
           rh/rehearsal21b.json rh/mem_b.tsv rh/rh21b.log rh/pilot_cpu_b.json rh/cert_b/selftest.json rh/cert_b/xcert.jsonl \
           rh/cert/cpu.json rh/cert_b/cpu.json ../phase20_strata/cert/plan.json \
           cert/selftest.json results/measurements21.json \
           ../phase21_cores/controls.json ../phase21_cores/controls.json.r14x.json ../phase21_cores/controls.json.cores.json \
           ../phase21_rehearsal/controls.json \
           ../phase20_strata/pinned20.sha256 ../phase20_strata/summarize20.py ../phase20_strata/sets20/manifest20.json \
           ../phase17_closure/pinned17.sha256 ../phase17_closure/summarize17.py ../phase17_closure/sets17/manifest17.json \
           ../phase17_closure/results/strata17_20261128T065654Z.json ../phase16_r6/summarize16.py ../phase16_r6/q3snap.json.gz \
           ../phase16_r6/sets16/manifest16.json ../phase13_patterns/summarize13.py ../phase13_patterns/r14x.py; do
    sha256sum "$f"
  done
  find rh/sets -type f | LC_ALL=C sort | xargs -r sha256sum
  find ../phase20_strata/cert/work -name build.json | LC_ALL=C sort | xargs -r sha256sum     # the pilot's digests (Section 7, CTL)
  find ../phase21_rehearsal -path '*/E21_RH*' -type f \( -name 'shard_*.jsonl' -o -name 'cpu_*.json' -o -name 'run.log' \) | LC_ALL=C sort | xargs -r sha256sum
  sha256sum "$TOOLS/bin/cadical" "$TOOLS/bin/lrat-check" "$TOOLS/commits.txt"
} > pinned21.sha256.tmp
mv pinned21.sha256.tmp pinned21.sha256
sha256sum -c --quiet pinned21.sha256 || { echo "pin check failed"; exit 1; }
echo "PIN21_OK $(wc -l < pinned21.sha256) files, $(sha256sum pinned21.sha256 | cut -c1-64)"
{
  echo "env.sh $(sha256sum /ephemeral/sarang/env.sh | cut -c1-64)"
  echo "python on PATH after env.sh: $(bash -c 'source /ephemeral/sarang/env.sh > /dev/null 2>&1; command -v python; python --version' 2>&1 | tr '\n' ' ')"
  echo "satlib $(find /ephemeral/sarang/envs/satlib -type f | LC_ALL=C sort | xargs sha256sum | sha256sum | cut -c1-64) ($(find /ephemeral/sarang/envs/satlib -type f | wc -l) files)"
  for d in ../phase21_cores ../phase21_rehearsal; do
    echo "code_sha of $d: $(cd "$d" && bash -c 'source /ephemeral/sarang/env.sh > /dev/null 2>&1; PYTHONPATH=/ephemeral/sarang/envs/satlib python r14c.py code_sha')"
  done
  echo "tools: $(tr '\n' ' ' < "$TOOLS/commits.txt")"
  echo "cadical $("$TOOLS/bin/cadical" --version 2>&1 | head -1)"
  echo "W of the rehearsal: $(cat rh/w21)"
  echo "node memory: $(free -g | awk '/^Mem:/ {print $2 " GiB total"}')"
  echo "/ephemeral: $(df -BG --output=size,avail /ephemeral | tail -1)"
  echo "pin21.sh $(sha256sum pin21.sh | cut -c1-64)"
} > env21.txt
cat env21.txt
