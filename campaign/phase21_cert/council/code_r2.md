# Phase 21 code review, round 2

Code reviewer, static review of the round-1 changes. All 26 round-1 findings verified resolved. Verdict CHANGES, no blocker: 3 should-level and 6 nit-level new findings, none on the proof soundness path. The reviewer considered the broad start-up kill rule acceptable (see Y6).

Declared limits: static only; results/measurements21.json, rh/rehearsal21b.json and rh21.sh were not read.

| id | severity | finding | response |
|---|---|---|---|
| Y1 | should | No unit test of the requeue after a halt (Section 8 claimed one). | Synth: a halt at attempt 1 is requeued as attempt 1 (main); limit then halt at attempt 2 is requeued as attempt 2 (tail) with prev the limit record; halt, rejected, halt, checked with the same proof bytes halts the pool and the join gives checker_inconsistent; other proof bytes give an alert. |
| Y2 | should | tests/real21.out was made with an older t21_synth.py; the pin would refuse it. | Every test rerun on the final files. |
| Y3 | should | The audit clause counted cap records of jobs never started as audited. | section7 reports selected, run, not_run_cap, checked, discrepancies, undecided; the clause names them; synth case with a not-started and a cap-killed record. |
| Y4 | nit | A Section 7 job waiting for a missing or stale sec7.json made the pool report a stall. | stall_state counts such jobs as held (not a stall); dry P7 case. |
| Y5 | nit | The registered clause text differed from the emitted one. | PREREG Section 6 quotes both forms. |
| Y6 | nit | The start-up kill recorded nothing. | Each kill is logged in pool.out with its command line; a program other than the steps gives ALERT_*_ORPHANS. |
| Y7 | nit | rh/cert/cpu.json, rh/cert_b/cpu.json and the pilot build.json files were not pinned. | Pinned in pin21.sh (plan.json also, though pinned20 lists it). |
| Y8 | nit | After END a crashed pool was not restarted; the STOP message repeated. | The pool writes cert/POOL_DONE at its normal end; the driver waits for it and restarts a pool that exits without it (not under cert/STOP); start_pool skips when POOL_DONE exists; the STOP message is logged once; dry D14h. |
| Y9 | nit | rh21b.sh re-solve had no limits or parent-death signal and did not check its inputs. | RLIMIT_CPU 24 h, RLIMIT_AS 64 GB, PR_SET_PDEATHSIG; exec so the EXIT trap kills it; SIGTERM/HUP/INT remove the proof; formula.cnf and digest.log checked first. |
