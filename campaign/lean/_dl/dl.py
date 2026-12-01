
import urllib.request, os, sys, time
url, dst, total = sys.argv[1], sys.argv[2], int(sys.argv[3])
for attempt in range(200):
    have = os.path.getsize(dst) if os.path.exists(dst) else 0
    if have >= total: print("DONE", have, flush=True); break
    try:
        req = urllib.request.Request(url, headers={"Range": f"bytes={have}-"})
        with urllib.request.urlopen(req, timeout=60) as r, open(dst, "ab") as f:
            while True:
                b = r.read(1 << 20)
                if not b: break
                f.write(b)
    except Exception as e:
        print("retry", attempt, have, str(e)[:120], flush=True); time.sleep(3)
print("END", os.path.getsize(dst), flush=True)
