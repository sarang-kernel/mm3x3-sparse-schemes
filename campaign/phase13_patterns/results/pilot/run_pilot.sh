#!/bin/bash
source /ephemeral/sarang/env.sh
export PYTHONPATH=/ephemeral/sarang/envs/satlib
tar xzf r14src.tgz
timeout 5400 nice -n 19 python r14_pilot.py 8 > r14_pilot.log 2>&1
echo "rc=$?" >> r14_pilot.log
