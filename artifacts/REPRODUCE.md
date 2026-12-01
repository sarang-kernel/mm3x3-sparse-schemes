# Reproducing the results

## Software

The programs are written in Python 3.11 and in C. A Python installation with numpy, scipy and sympy covers the verification programs, the lifting programs and most drivers. The exact rebuild searches need python-sat (the package name on PyPI is python-sat) with its bundled CaDiCaL 1.5.3 and glucose 4 back ends. The constraint-programming and integer-programming searches of Phases 5 and 8 need OR-Tools 9.15 (package ortools). The DRAT proof checks of Phase 3 need drat-trim, whose patched source is included under phase3. The C programs compile with any C99 compiler; on the machine used for the study they were compiled with gcc from the MinGW-w64 distribution shipped with GNU Octave 10.3, usually with the command gcc -O2 -o NAME NAME.c, and some walkers read their parameters from environment variables named in their header. No program needs a network connection. One exception is described in Section 10 of the paper: the generation step of method 112 called a generator service to propose scoring heuristics; the heuristic it produced is stored in phase5/S5_ml_reformulations_process/runs_112/best.py, so the scored run can be repeated without that service.

## Checking a scheme

Run python code/verify.py data/schemes/best138_solution.json from the archive root. The program prints one line of JSON with the rank, the support, the set of coefficients, the number of failed Brent identities and a final ok flag. For the files whose names contain mod3, mod5 or mod7, add the option --mod 3, --mod 5 or --mod 7. The option --random N additionally multiplies N pairs of random integer matrices with the scheme and compares the result with the ordinary product. The table records/SCHEMES.tsv was produced by running this program on every scheme file when the archive was built.

## Re-running an experiment

Find the experiment in the paper or in records/EXPERIMENTS.tsv; the source column names the working note that describes the run, and the note names the program and its run directory. Open the program and read its documentation header, which gives the exact command line, the inputs with their defaults and the outputs. Several drivers contain absolute Windows paths of the form C:\Users\...\mm3x3-sweeps; change them to the location of the archive before running. Long sweeps were run as detached processes that append one JSON line per instance to a log file in their run directory and skip instances already present in the log when restarted; creating an empty file named STOP in the run directory pauses them. The pre-registration document of each sweep (prereg or the phase directory) fixes the instance set, the solver limits, the calibration gates and the stop rules, so a re-run can be compared with the logged run line by line.

Every negative result in the paper rests on an instrument that first passed a calibration gate. Before trusting a re-run of a negative result, repeat the gate: rebuild a known scheme to its own support (gate A), confirm an unsatisfiable answer on an instance known to be unsatisfiable (gate B), and recover a planted improvement from a deliberately worsened scheme (gate C). The working note of each experiment states which gates were run and with what result.

## Regenerating the appendices

The appendices of the paper are tables generated from the record files. Running python code/make_appendices.py from the archive root rewrites paper/appendices from records/*.tsv and code/CODE_INDEX.tsv, so that a corrected record propagates to the paper.

## Known limits

The computations of Phase 8 that explore the flip component of the 138 over the dyadic rationals were stopped at support cap 144 (and at cap 142 on finer grids) because of memory; the directory hpc packages these and other computations that need a cluster, with job descriptions and estimated costs. Solver time-outs are recorded as undecided in every table and never as negative results. Hard-coded paths, Windows-specific process handling in some drivers, and the dependence of a few scripts on the exact PySAT and OR-Tools versions named above are the known obstacles to running the code elsewhere; each is noted in the caveats field of the program's header.
