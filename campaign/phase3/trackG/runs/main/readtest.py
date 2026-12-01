
import sys, json
log = sys.argv[1]
try:
    lines = open(log).read().split("\n"); print("ok", len(lines))
except Exception as e: print("ERR", repr(e))
