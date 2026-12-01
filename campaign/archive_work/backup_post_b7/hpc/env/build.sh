#!/bin/bash
# Build the C tools (Linux/gcc). Run from hpc/env.  All tools are single-threaded; -O3 is enough.
set -e; cd "$(dirname "$0")/../common"; mkdir -p ../bin
for t in flipbfs flipbfs_exc flipbfs_plus flipbfs_dy flipx3 flipxd flipgfp2 flipgf3; do gcc -O3 -march=native -o ../bin/$t $t.c -lm && echo built $t; done
gcc -O2 -o ../bin/drat-trim drat-trim_patched.c && echo built drat-trim
echo "pysat check:"; python -c "from pysat.solvers import Solver; s=Solver(name='cadical153',bootstrap_with=[[1,2],[-1]]); print('cadical153 ok', s.solve()); s.delete()"
