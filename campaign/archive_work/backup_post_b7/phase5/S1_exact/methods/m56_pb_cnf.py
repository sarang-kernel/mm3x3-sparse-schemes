"""Method 56 (PB with exact rational sums): PB-to-CNF adder translation of the scaled dyadic identities, CaDiCaL."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dyadic_cnf
def solve(fixed, m, budget_freed, timeout_s, rng):
    return dyadic_cnf.solve(fixed, m, budget_freed, timeout_s, rng)
