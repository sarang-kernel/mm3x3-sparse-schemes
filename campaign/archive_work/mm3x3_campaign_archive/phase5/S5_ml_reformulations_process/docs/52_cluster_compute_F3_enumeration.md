# #52 Cloud or cluster compute for a Tomar-style F_3 enumeration

Decision: NOT-RUNNABLE here (needs 10^5-10^6 CPU-h; this slice has 1 core for 9 h = 9 CPU-h, i.e. 10^-5 of the estimate).
The lead's cost model (phase5/COST_MODEL_F3_enumeration.md, item #122 run by lead) is the reference; nothing is re-estimated here.
What a cluster run would need, concretely:
1. the F_3 rank-22 symmetric instances (our cyc3sat / symsat encodings) as DIMACS + cube files (see #121),
2. a cube-and-conquer driver (march + CaDiCaL/kissat; kissat crashes under pysat on this Windows host but is fine on Linux),
3. a Lean or DRAT-trimmed proof log per cube for the UNSAT side (Tomar's pipeline) if the result is to be citable.
Points: 0.
