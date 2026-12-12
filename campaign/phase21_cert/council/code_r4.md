# Phase 21 code review, round 4

Code reviewer, static review. Z1 to Z3 verified in the driver and dry test; Z4 accepted on the node evidence reported. Verdict CHANGES, no blocker: one should-level and one nit-level finding, neither on the proof soundness path.

Declared limits: static only; the node facts of Z4 were taken as reported.

| id | severity | finding | response |
|---|---|---|---|
| W1 | should | watch_once scheduled its rounds by call count times WSLEEP; the main loops call once per POLL (300 s), so there the hourly round ran every 5 h and the 10-minute round every 50 min; sec7.json (valid 2 h) would be stale about 3 h in 5, and Z2's halt would come after about 10 h. | The rounds are timed: watch_once keeps the epoch of its last cap round (T_CAP) and memory round (T_MEM) and runs each when CAPEVERY or MEMEVERY seconds have passed, whatever the caller's sleep. WSLEEP can be set by P21_WSLEEP (tests only). Dry D14k: POLL 6 s, watcher sleep 1 s, MEMEVERY 2 s; in the final wait the memory rounds are at most 10 s apart (by call count they would be 12 s apart). |
| W2 | nit | A refused fifth start was reported as 'a pool halt or its cap files'. | The log line and the STOP now read 'a pool halt, its cap files or the restart limit'. |
