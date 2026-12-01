# Submission files for alejandrozu/matrix-multiplication-tensor-3x3

This archive replaces the version of 5 October 2026. Each folder holds one solution.json in the format of the benchmark (keys u, v, w; 23 rows of 9 coefficients; a rational is an integer or [numerator, denominator]; u indexed by 3*row+col of A, v by 3*row+col of B, w by 3*col+row of C). Every file was checked exactly against all 729 Brent identities on 2 November 2026.

mm3x3-submission-138 holds the support-138 scheme R (rank 23, support 138), unchanged.

mm3x3-submission-139-laneA holds the file that the earlier version of this archive placed in a folder named mm3x3-submission-139-smirnov. It is not Smirnov's scheme: it is the Lane A scheme (rank 23, support 139), a different support-139 class, as the Lean re-verification of 1 November 2026 proved (theorem smirnov_json_is_laneA). The file is unchanged; only its folder name is corrected.

mm3x3-submission-139-smirnov now holds Smirnov's published scheme (rank 23, support 139), converted from smirnov.txt, which is identical to the scheme smirnov333-23-139 of the Benson and Ballard fast-matmul repository.

SHA-256 of the three files: 138 061e5ac9b0dafd09ce9b80e8d46e8009196b9364455dfc29f6642a3dbf5187c2; Lane A a73f00e13cf32e144a80b6ff20012dfa76feaced5d1e7f456833d6ae8025dbf2; Smirnov b23c425b02228ba0201f51f819f61044a6c30f7664e67cd1702642e01ae11f78.
