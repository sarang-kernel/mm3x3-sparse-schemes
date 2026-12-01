"""Method 62: core-guided MaxSAT (RC2) for minimum support given a fixed core (the 23-m kept products)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m03_maxsat
def solve(fixed, m, budget_freed, timeout_s, rng):
    return m03_maxsat.solve_rc2(fixed, m, budget_freed, timeout_s, rng)
