# Phase 21 code review, round 3

Code reviewer, static review of the round-2 changes. Y1 to Y9 verified resolved; the four test outputs were confirmed to have been made with exactly the reviewed files. Verdict CHANGES, no blocker: 2 should-level and 2 nit-level new findings, none on the proof soundness path.

Declared limits: static only; make_sets21.py, measurements21.json, rehearsal21b.json and the pilot work folder were not inspected.

| id | severity | finding | response |
|---|---|---|---|
| Z1 | should | D14h was inserted between D14g's run and its check, so D14g checked the d14h tree. | D14g's check follows its run and also requires cert/POOL_DONE; D14h follows. dry21.out rerun. |
| Z2 | should | With sec7-held jobs no longer a stall, a Section 7 limit that keeps failing to refresh left the driver waiting without an alert. | watch_once counts consecutive failed refreshes; at the second (sec7.json then about 2 h old) it writes results/ALERT_E21_SEC7_<stamp>, a STOP in a running block, and returns 5; watch_rc halts. Dry D14i (project SEC7 succeeds once, then fails; one queued job keeps the final wait open). |
| Z3 | nit | A pool that exits at every start without POOL_HALT was restarted every POLL without limit. | start_pool keeps cert/starts.log (driver PID, epoch); a fifth start by the same driver within 1 h writes results/ALERT_E21_POOL_RESTARTS_<stamp> with the tail of pool.out and halts (the watcher returns 1, so the block gets the STOP and the driver halts). Dry D14j. |
| Z4 | nit | Scope of the pinned build.json files; whether the folder is frozen. | Checked on the node: phase20_strata/cert/ENDED is dated 2 Dec 17:48 UTC and no file in the folder is newer; plan.json lists 10 controls, 7 V1 sets and 3 sat controls; the 17 build.json files are exactly the 10 controls and 7 V1 sets read by Section 7 and CTL. PREREG Section 10 records this. |
