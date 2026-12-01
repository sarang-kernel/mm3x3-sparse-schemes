
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cpsat_rebuild import *
R=load_R(); P=automorphisms(R); print(P)
print(len(orbit_reps(3,P)), len(orbit_reps(4,P)))
