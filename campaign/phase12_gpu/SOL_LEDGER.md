# Sol loop ledger: flipgpu_kernel.cu and flipgpu.py (Phase 12)

Reviewer: code reviewer, read only, fresh context per round. Scope: campaign/phase12_gpu/flipgpu_kernel.cu and
campaign/phase12_gpu/flipgpu.py. Correctness critical code, so up to 5 rounds are allowed; the default is 3.

## Round 1 (14 November 2026, verdict CHANGES, 0 blockers, 4 should, 4 nits)

Reviewer method: read both files, ported the moves to Python and checked about 24,000 post move states and 733 double
vanish events exactly mod p with no failure. Declared limit: the CUDA binary was not compiled or run by the reviewer.
The lead's GPU test 53b8d1fb (same code, three 3 minute runs on k999) compiled it and verified 4,096 sampled walks per
run, all best states and all 709,361 recorded states exactly mod 3 with no failure, which covers that limit for P = 3.

| id | severity | finding | disposition |
|----|----------|---------|-------------|
| S1 | should | the cap test also rejects support decreasing flips above the cap, so walks starting above the cap are stuck | FIXED: acc = (d <= 0) or (ns <= cap and Metropolis). GPU evidence agrees: in dev_strict 22,024 of 65,536 walks never took a move at rank 23 |
| S2 | should | a drop below the target rank can fall inside the rec_gap throttle and be lost | FIXED: a step that lowers the rank below the target is always recorded |
| S3 | should | target rank rows can crowd rank below target rows out of a full buffer | FIXED: the top LOWRES rows of REC are reserved for rank below target, with their own counter nrec[1] |
| S4 | should | checkpoint omits BEST_F and last_rec and is not atomic | FIXED: both added, written to ckpt.tmp.npz then os.replace |
| S5 | nit | rows written during the scramble are discarded | FIXED: harvest() after the scramble instead of nrec.fill(0) |
| S6 | nit | last_rec drifts down by nsteps per launch and can overflow | FIXED: clamped at -2^30 |
| S7 | nit | reset walks keep their old best and the start label can be wrong | FIXED by removal: --reset-frac is dropped (scored runs restart per job with a new seed) |
| S8 | nit | failed exact checks do not fail the job | FIXED: exit code 2 when any verify count falls short |

Lead observation L1 (not a reviewer finding): in ctl_R, host side deduplication of 2.0 million rows at support 138
used 282 s of wall time for 0.8 s of GPU time. Disposition: scored R track runs record at support <= 137 only; novelty
at 138 is assessed by the census of the test run (rec_census.py) before any change to recording. Census 1919e484:
all 708,849 distinct support 138 states of ctl_R have exactly R's raw support pattern, so the R track records at
support <= 137 only (PREREG_phase12.md).

## Round 2 (14 November 2026, verdict APPROVE, 0 blockers, 0 should, 3 nits)

The reviewer confirmed each of S1 to S8 in the current code and checked about 43,000 post move states and 191
harvested rows exactly mod 2 and mod 3 in a line by line Python port, with forced overflow of both record regions.
Declared limits: no GPU or CUDA compiler, so NVRTC acceptance of device max(int, int) and the whole P = 2 build are
untested; the start files could not be loaded (the lead checked them: all 17,389 signed strict starts are valid mod 2);
the port used schoolbook descendants, RMAX 32 and small buffers instead of the production inputs. The G00 controls
therefore include a P = 2 run.

| id | severity | finding | disposition |
|----|----------|---------|-------------|
| N1 | nit | rank below target rows lost to overflow and the minimum recorded rank are not printed | FIXED: min_recorded_rank and records_dropped_low_rank added to summary.json and to the printed line |
| N2 | nit | scramble launches inflate busy time in the throughput rate | FIXED: scramble_busy_s reported separately and excluded from walk_steps_per_busy_s |
| N3 | nit | unused init_walks parameter; header comment says decreasing where the code accepts non-increasing | FIXED: parameter removed, comment corrected; checkpoint(tag) keeps its label argument |

The loop closes at round 2 with APPROVE. The engine version for Phase 12 is the one that passes the G00 controls.

## Driver change after council round 1 (15 November 2026, before G03)

flipgpu.py only (the kernel is unchanged): checkpoint() appends one line per checkpoint to progress.jsonl (wall and busy
seconds, launches, steps per walk, counters, rank histogram, full best-support histogram, record counts), the summary keeps
the full best-support histogram and the full list of recorded (rank, support) pairs (the 40 and 50 entry truncations are
removed), and the final printed line includes records_dropped_buffer. Reviewed in the code review loop on the job scripts of G03
and G04 (REVIEW_LEDGER_tools.md); the G03 job reruns the 3-minute schoolbook control with this driver before its scored part.
