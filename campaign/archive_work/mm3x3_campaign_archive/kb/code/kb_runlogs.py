"""kb_runlogs.py - mechanical summary of every JSON-lines run log in the archive -> kb/build/rec_runlogs.jsonl
One record per log file: row count, keys seen, value histograms of status-like fields, min/max of support-like fields,
total solver seconds, first/last row.  No generator involved; the record text is what search indexes.
"""
import os, json, re, collections
ROOT = r"C:\Users\saran\Documents\Development\mm3x3-sparse-schemes\campaign\archive_work\mm3x3_campaign_archive"
KB = r"C:\Users\saran\Documents\Development\mm3x3-sparse-schemes\campaign\kb"; OUT = os.path.join(KB, "build", "rec_runlogs.jsonl")
STATUS_KEYS = ("status", "result", "verdict", "event", "outcome", "state")
SUP_KEYS = ("support", "min_support", "best", "best_support", "sup", "final_support", "min_sup", "support0", "start_support")
TIME_KEYS = ("sec", "wall", "time", "secs", "elapsed", "t")
def summarize(path):
    rows = 0; keys = collections.Counter(); st = collections.defaultdict(collections.Counter); sup = {}; tsum = collections.Counter(); first = last = None; bad = 0
    with open(path, encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.strip()
            if not line: continue
            try: r = json.loads(line)
            except Exception: bad += 1; continue
            if not isinstance(r, dict): bad += 1; continue
            rows += 1; first = first or r; last = r
            for k, v in r.items():
                keys[k] += 1
                if k in STATUS_KEYS and isinstance(v, (str, int, bool)): st[k][str(v)[:40]] += 1
                if k in SUP_KEYS and isinstance(v, (int, float)) and not isinstance(v, bool):
                    lo, hi = sup.get(k, (v, v)); sup[k] = (min(lo, v), max(hi, v))
                if k in TIME_KEYS and isinstance(v, (int, float)) and not isinstance(v, bool): tsum[k] += v
    return rows, keys, st, sup, tsum, first, last, bad
def main():
    recs = []
    for dp, dn, fn in os.walk(ROOT):
        for f in fn:
            if not f.endswith(".jsonl"): continue
            p = os.path.join(dp, f); rel = os.path.relpath(p, ROOT).replace("\\", "/")
            rows, keys, st, sup, tsum, first, last, bad = summarize(p)
            m = re.search(r"phase(\d)", rel); phase = m.group(1) if m else ("1" if rel.startswith("logs/") else "all")
            parts = [f"RUN LOG {rel}: {rows} rows" + (f", {bad} unparsable lines" if bad else "") + f", {os.path.getsize(p):,} bytes."]
            if keys: parts.append("fields: " + ", ".join(k for k, _ in keys.most_common(14)) + ".")
            for k, c in st.items(): parts.append(f"{k} histogram: " + ", ".join(f"{a}={b}" for a, b in c.most_common(8)) + ".")
            for k, (lo, hi) in sup.items(): parts.append(f"{k} range {lo} to {hi}.")
            for k, v in tsum.items(): parts.append(f"sum of {k}: {round(v, 1)}.")
            if first: parts.append("first row: " + json.dumps(first, ensure_ascii=False)[:300])
            if last and rows > 1: parts.append("last row: " + json.dumps(last, ensure_ascii=False)[:300])
            recs.append(dict(id="L" + __import__("hashlib").sha1(rel.encode()).hexdigest()[:11], type="runlog", path=rel, phase=phase, rows=rows, bytes=os.path.getsize(p),
                             status_hist={k: dict(c) for k, c in st.items()}, support_ranges={k: list(v) for k, v in sup.items()},
                             time_sums=dict(tsum), text=" ".join(parts), verified=True, extracted_by="parser"))
    with open(OUT, "w", encoding="utf-8") as f:
        for r in recs: f.write(json.dumps(r, ensure_ascii=False) + "\n")
    return len(recs)
if __name__ == "__main__": print(main())
