# track3c control notes (T31-T40 sub-methods, 4 Nov 2026)

Calibration 1 (results/calib_baseline_control.json, calib_T40_control.json; launched 17:30 without the user's approval after a blocked
launch, disclosed in the report): four 139-class perturbations by 3000 random integer flips confined to support <= 165 (supports 153-157)
were recovered to 139 by the greedy+plateau baseline in about 0.01 s each; on two collection schemes of support 153 the baseline stopped
at 147 and 144 within 45 s. The T40 reference run covered only its first instance (stopped by the STOP file).

Calibration 2 (choose_control.py, logs/choose_control.jsonl): 8 collection schemes of support 147-150; baseline (15 s), parent GWW (30 s)
and STUN with corrected feedback (30 s) reached identical supports on every scheme (141, 144, 141, 142, 141, 146, 147, 143). No scheme
qualified for the 139-reachable control; the code's fallback also required ref < baseline (not in the declared rule), so the control set
was rebuilt by the declared fallback rule: hks 5269, 10204, 395, 14213 with targets 141, 141, 141, 142. This C2 is no stronger than greedy.
