#!/bin/bash
# pin16.sh -- writes pinned16.sha256 (paths relative to campaign/phase16_r6 of the Phase 15 tree; the Phase 13 copy of
# r14x.py by its absolute path) and checks it.  Run once at the pin, before the driver starts.
set -eu
cd "$(dirname "$0")"
P13RUN=/data/ruchita-v2/runs/P13_patterns_20261120/campaign/phase13_patterns
[ ! -e pinned16.sha256 ] || { echo "pinned16.sha256 exists"; exit 1; }
{
  for f in PREREG_phase16.md p16_driver.sh summarize16.py make_sets16.py snapshot16.py t16_synth.py t16_dry.sh t16_yield.sh \
           results/dev/t16_synth.out results/dev/t16_dry.out results/dev/t16_yield.out \
           ../phase14_cores/r14c.py ../phase13_patterns/r14x.py ../phase14_cores/core_nogoods.py ../phase14_cores/run_q14.sh \
           ../phase13_patterns/summarize13.py ../phase14_cores/summarize14.py ../phase15_lib/summarize15.py \
           ../phase10_search/rebuild/R.txt ../phase14_cores/controls.json; do
    sha256sum "$f"
  done
  find ../phase14_cores/library -type f | LC_ALL=C sort | xargs sha256sum
  sha256sum "$P13RUN/r14x.py"
}  > pinned16.sha256.tmp
mv pinned16.sha256.tmp pinned16.sha256
sha256sum -c --quiet pinned16.sha256 && echo "PIN16_OK $(wc -l < pinned16.sha256) files, $(sha256sum pinned16.sha256 | cut -c1-64)"
# environment record (not checked by the driver; its digest goes into the ledger pin entry)
{
  echo "env.sh $(sha256sum /ephemeral/sarang/env.sh | cut -c1-64)"
  echo "python $(command -v python3) $(python3 --version 2>&1)"
  echo "satlib $(find /ephemeral/sarang/envs/satlib -type f | LC_ALL=C sort | xargs sha256sum | sha256sum | cut -c1-64) ($(find /ephemeral/sarang/envs/satlib -type f | wc -l) files)"
  echo "pysat $(PYTHONPATH=/ephemeral/sarang/envs/satlib python3 -c 'import pysat; print(pysat.__version__)' 2>&1)"
  echo "python on PATH after env.sh: $(bash -c 'source /ephemeral/sarang/env.sh > /dev/null 2>&1; command -v python; python --version' 2>&1 | tr '\n' ' ')"
  echo "qc python $(/ephemeral/sarang/envs/qc/bin/python --version 2>&1); its pysat $(PYTHONPATH=/ephemeral/sarang/envs/satlib /ephemeral/sarang/envs/qc/bin/python -c 'import pysat; print(pysat.__version__, pysat.__file__)' 2>&1)"
  echo "pin16.sh $(sha256sum pin16.sh | cut -c1-64)"
} > env16.txt
cat env16.txt
