
import urllib.request, os, sys, time, concurrent.futures as cf, json
url, outdir, total, W = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
CH = 4 * 1024 * 1024; n = (total + CH - 1) // CH; os.makedirs(outdir, exist_ok=True)
def part(i):
    p = os.path.join(outdir, f"part{i:05d}"); lo = i * CH; hi = min(total, lo + CH) - 1; need = hi - lo + 1
    for att in range(400):
        have = os.path.getsize(p) if os.path.exists(p) else 0
        if have >= need: return i
        try:
            req = urllib.request.Request(url, headers={"Range": f"bytes={lo+have}-{hi}"})
            with urllib.request.urlopen(req, timeout=90) as r, open(p, "ab") as f:
                while True:
                    b = r.read(65536)
                    if not b: break
                    f.write(b)
        except Exception as e:
            time.sleep(2)
    return -i
t0 = time.time(); done = 0
with cf.ThreadPoolExecutor(W) as ex:
    for r in ex.map(part, range(n)):
        done += 1
        if done % 10 == 0: print(done, n, round(time.time() - t0), flush=True)
out = os.path.join(outdir, "..", "lean.tar.zst")
with open(out, "wb") as f:
    for i in range(n): f.write(open(os.path.join(outdir, f"part{i:05d}"), "rb").read())
print("DONE", os.path.getsize(out), total, round(time.time() - t0), flush=True)
