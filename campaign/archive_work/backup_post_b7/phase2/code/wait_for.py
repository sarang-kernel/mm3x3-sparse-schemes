import os, time, sys
p=sys.argv[1]
while not os.path.exists(p): time.sleep(60)
