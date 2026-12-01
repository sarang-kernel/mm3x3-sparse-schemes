#!/bin/bash
# pin17.sh -- writes pinned17.sha256 (paths relative to campaign/phase17_closure of the Phase 15 tree; the Phase 13 run
# tree's r14x.py by its absolute path) and env17.txt, and checks the pin (PREREG_phase17.md Section 10).  Run once at the
# pin, after the rehearsals and the tests, before the driver starts.  The rehearsals' raw files (shard, cpu, run.log and
# mem_peak.json files of the RH_ folders) are pinned with their summary rehearsal/rehearsal17.json.
set -eu -o pipefail
cd "$(dirname "$0")"
P13RUN=/data/ruchita-v2/runs/P13_patterns_20261120/campaign/phase13_patterns
[ ! -e pinned17.sha256 ] || { echo "pinned17.sha256 exists"; exit 1; }
bash check_cores17.sh
{
  for f in PREREG_phase17.md p17_driver.sh make_sets17.py summarize17.py check_cores17.sh make_cores17.sh pin17.sh \
           t17_synth.py t17_dry.sh dry/synth17.out dry/dry17.out pilot/E17_P_rows.jsonl \
           rehearsal/rh17.sh rehearsal/rh17_mem.py rehearsal/rh17_collect.py rehearsal/rehearsal17.json \
           ../phase17_cores/r14c.py ../phase17_cores/core_nogoods.py ../phase17_cores/run_q14.sh ../phase17_cores/summarize14.py \
           ../phase17_cores/c_sets.py ../phase17_cores/p14_driver.sh ../phase17_cores/results/k5_counts.json \
           ../phase17_cores/controls.json ../phase16_r6/summarize16.py ../phase16_r6/pinned16.sha256 ../phase16_r6/started16 \
           ../phase13_patterns/summarize13.py ../phase13_patterns/r14x.py ../phase15_lib/summarize15.py \
           ../phase10_search/rebuild/R.txt; do
    sha256sum "$f"
  done
  find ../phase17_cores/library -type f | LC_ALL=C sort | xargs -r sha256sum
  for d in ../phase17_rehearsal ../phase17_rehearsal_r4a ../phase17_rehearsal_r4b; do [ -d "$d" ] || { echo "no $d" >&2; exit 1; }; done
  find ../phase17_rehearsal ../phase17_rehearsal_r4a ../phase17_rehearsal_r4b -path '*/RH_*' -type f \
       \( -name 'shard_*.jsonl' -o -name 'cpu_*.json' -o -name 'mem_peak.json' -o -name 'run.log' \) | LC_ALL=C sort | xargs -r sha256sum
  sha256sum "$P13RUN/r14x.py"
} > pinned17.sha256.tmp
mv pinned17.sha256.tmp pinned17.sha256
sha256sum -c --quiet pinned17.sha256 || { echo "pin check failed"; exit 1; }
echo "PIN17_OK $(wc -l < pinned17.sha256) files, $(sha256sum pinned17.sha256 | cut -c1-64)"
{
  echo "env.sh $(sha256sum /ephemeral/sarang/env.sh | cut -c1-64)"
  echo "python $(command -v python3) $(python3 --version 2>&1)"
  echo "satlib $(find /ephemeral/sarang/envs/satlib -type f | LC_ALL=C sort | xargs sha256sum | sha256sum | cut -c1-64) ($(find /ephemeral/sarang/envs/satlib -type f | wc -l) files)"
  echo "python on PATH after env.sh: $(bash -c 'source /ephemeral/sarang/env.sh > /dev/null 2>&1; command -v python; python --version' 2>&1 | tr '\n' ' ')"
  echo "code_sha of phase17_cores: $(cd ../phase17_cores && bash -c 'source /ephemeral/sarang/env.sh > /dev/null 2>&1; PYTHONPATH=/ephemeral/sarang/envs/satlib python r14c.py code_sha')"
  echo "node memory: $(free -g | awk '/^Mem:/ {print $2 " GiB total"}')"
  echo "pin17.sh $(sha256sum pin17.sh | cut -c1-64)"
} > env17.txt
cat env17.txt
