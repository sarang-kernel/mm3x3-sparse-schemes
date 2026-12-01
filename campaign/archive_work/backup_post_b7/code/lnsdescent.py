"""Exact descent by rebuilding: repeatedly free m random products of a mod-3 scheme and ask the (symmetry-broken)
exact solver for total support <= current-1. Every accepted step is a strictly sparser VALID scheme (re-checked
independently). Stops after `patience` consecutive UNSAT sets or after `seconds`.
  python lnsdescent.py start.txt m seed patience seconds out_prefix"""
import sys, time, random, json
import gf3lns_sb as G

def valid(S):
    return G.valid3(S)

def main():
    start, m, seed, patience, seconds, outp = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), float(sys.argv[5]), sys.argv[6]
    S = G.load3(start); assert valid(S), "start not valid mod 3"
    rng = random.Random(seed); cur = G.sup(S); t0 = time.time(); fails = 0; tried = 0; path = [cur]
    while fails < patience and time.time() - t0 < seconds:
        idx = sorted(rng.sample(range(len(S)), m)); fixed = [S[i] for i in range(len(S)) if i not in idx]
        new = G.solve(fixed, m, cur - 1 - G.sup(fixed)); tried += 1
        if new is None:
            fails += 1; continue
        T = list(S)
        for k, i in enumerate(idx): T[i] = new[k]
        assert valid(T) and G.sup(T) < cur, "solver returned a bad improvement"
        S = T; cur = G.sup(S); fails = 0; path.append(cur)
        open(f"{outp}_s{cur}.txt", "w").write(f"{len(S)}\n" + "".join(" ".join(str(v if v < 2 else -1) for v in t) + "\n" for t in S))
        print(json.dumps({"seed": seed, "support": cur, "set": idx, "t": round(time.time() - t0)}), flush=True)
    print(json.dumps({"seed": seed, "final": cur, "path": path, "sets_tried": tried, "t": round(time.time() - t0),
                      "stopped": "patience" if fails >= patience else "time"}), flush=True)

if __name__ == "__main__":
    main()
