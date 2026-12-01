# Source of these files

Copied unmodified from A. R. Benson and G. Ballard, *fast-matmul* (https://github.com/arbenson/fast-matmul), directory
`codegen/algorithms/`, commit `132358be7a6ab57c83dd5ce70ece460bd1ec5dfa` (2021-07-06), BSD-2-Clause licence (`LICENSE`, retained).
Reference: A. R. Benson, G. Ballard, *A framework for practical parallel fast matrix multiplication*, PPoPP 2015, arXiv 1409.2908.

Format: three blocks (U, V, W), each 9 rows x r columns, separated by `#`; rows index the entries of A, B, C in row-major order;
entries are integers or Laurent monomials in the approximation parameter x (`x2` = x^2, `xi` = x^-1, `x2i` = x^-2).
`converted_hill27/` holds the exact rank-23 files re-indexed to the hill convention (u = 3*row+col of A, v = 3*row+col of B,
w = 3*col+row of C), one product per line, each verified exact over Z.
