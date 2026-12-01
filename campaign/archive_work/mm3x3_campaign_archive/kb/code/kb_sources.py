"""kb_sources.py - collect every text source of the mm3x3 campaign into chunk + deterministic-record JSONL.
Outputs (kb/build/):  docs.jsonl, chunks_docs.jsonl, chunks_tx.jsonl, rows_tables.jsonl, rec_ledger.jsonl, rec_memory.jsonl,
rec_findings.jsonl, files.jsonl.   Idempotent; ids are content hashes so re-runs keep ids stable.
Usage: python kb_sources.py [--archive DIR] [--tx DIR] [--memfind kb/build/kb_mem_findings.json]
"""
import os, re, json, hashlib, sys, argparse, time
SW = r"C:\Users\saran\Documents\Development\mm3x3-sparse-schemes\campaign"
KB = os.path.join(SW, "kb")
ap = argparse.ArgumentParser()
ap.add_argument("--archive", default=os.path.join(SW, "archive_work", "mm3x3_campaign_archive"))
ap.add_argument("--tx", default=r"C:\Users\saran\<toolhome>\orgs\5330bd66-7c01-4afe-a32a-6ad8c1c60416\tool-results\1f97c38d-016c-4011-ab8c-9964b7266d0a\compaction-history\1f97c38d-016c-4011-ab8c-9964b7266d0a")
ap.add_argument("--memfind", default=os.path.join(KB, "build", "kb_mem_findings.json"))
A = ap.parse_args([] if __name__ != "__main__" else None)
B = os.path.join(KB, "build"); os.makedirs(B, exist_ok=True)
sha = lambda s: hashlib.sha1(s.encode("utf-8", "replace")).hexdigest()
def wjsonl(name, rows):
    with open(os.path.join(B, name), "w", encoding="utf-8") as f:
        for r in rows: f.write(json.dumps(r, ensure_ascii=False) + "\n")
    return len(rows)

def phase_of(path):
    p = path.replace("\\", "/").lower()
    m = re.search(r"phase[_ ]?(\d+)", p)
    if m: return m.group(1)
    if p.startswith(("external/", "inputs/")) or "handover" in p: return "pre"
    for k, v in [("trackg", "3"), ("trackp", "3"), ("components", "3"), ("m4_", "1"), ("m5_138", "1"), ("mapelites", "1"),
                 ("cyclic", "1"), ("nbhd", "1"), ("hks", "1"), ("m45", "1"), ("addpapers", "1")]:
        if k in p: return v
    return "all"

# ---------------- documents ----------------
def md_sections(text):
    """split markdown into (heading_path, body) at #..#### headings"""
    out, path, buf = [], [], []
    for line in text.splitlines():
        m = re.match(r"^(#{1,4})\s+(.*)", line)
        if m:
            if buf and "".join(buf).strip(): out.append((" > ".join(path), "\n".join(buf)))
            lvl = len(m.group(1)); path = path[:lvl - 1] + [m.group(2).strip()[:120]]; buf = [line]
        else: buf.append(line)
    if buf and "".join(buf).strip(): out.append((" > ".join(path), "\n".join(buf)))
    return out
def split_long(body, lim=5000):
    if len(body) <= lim: return [body]
    parts, cur = [], ""
    for para in re.split(r"\n\s*\n", body):
        if len(cur) + len(para) > lim and cur: parts.append(cur); cur = ""
        while len(para) > lim: parts.append(para[:lim]); para = para[lim:]
        cur += ("\n\n" if cur else "") + para
    if cur: parts.append(cur)
    return parts
def parse_tables(text):
    """yield (header list, row list) for every pipe table"""
    lines = text.splitlines(); i = 0
    while i < len(lines) - 1:
        if lines[i].strip().startswith("|") and re.match(r"^\s*\|?\s*:?-{2,}", lines[i + 1]):
            hdr = [c.strip() for c in lines[i].strip().strip("|").split("|")]; j = i + 2; rows = []
            while j < len(lines) and lines[j].strip().startswith("|"):
                cells = [c.strip() for c in lines[j].strip().strip("|").split("|")]; rows.append(cells); j += 1
            yield hdr, rows; i = j
        else: i += 1

SKIP = ("MANIFEST.md",)
docs, seen = [], {}
def add_doc(abs_path, rel, tier):
    t = open(abs_path, encoding="utf-8", errors="replace").read()
    h = sha(t)
    if h in seen: seen[h]["copies"].append(rel); return
    d = dict(doc_id=h[:12], path=rel, tier=tier, phase=phase_of(rel), bytes=len(t), copies=[rel], text=t)
    seen[h] = d; docs.append(d)
arch = []
for dp, dn, fn in os.walk(A.archive):
    if os.sep + "runs" + os.sep in dp + os.sep: continue
    for f in fn:
        if f.endswith(".md") and f not in SKIP:
            arch.append(os.path.relpath(os.path.join(dp, f), A.archive).replace("\\", "/"))
pri = lambda r: (0 if r.startswith(("reports/", "results/")) else 1 if r.startswith(("phase", "blog")) else 2, r)
for rel in sorted(arch, key=pri): add_doc(os.path.join(A.archive, rel), rel, "archive")
for dp, dn, fn in os.walk(SW):
    rp = os.path.relpath(dp, SW).replace("\\", "/")
    if rp.startswith(("archive_work", "kb")) or "/archive" in "/" + rp: continue
    for f in fn:
        if f.endswith(".md") and f not in SKIP:
            add_doc(os.path.join(dp, f), "sweeps/" + (rp + "/" if rp != "." else "") + f, "working_copy")

chunks, trows = [], []
for d in docs:
    merged, acc_h, acc = [], None, ""
    for hp, body in md_sections(d["text"]):  # merge tiny sections into their predecessor
        if acc and len(acc) + len(body) < 1800: acc += "\n" + body
        else:
            if acc: merged.append((acc_h, acc))
            acc_h, acc = hp, body
    if acc: merged.append((acc_h, acc))
    for k, (hp, body) in enumerate(merged):
        for m, part in enumerate(split_long(body)):
            chunks.append(dict(id="D" + sha(d["doc_id"] + str(hp) + str(k) + str(m) + part)[:11], kind="doc", doc_id=d["doc_id"],
                               path=d["path"], copies=d["copies"], tier=d["tier"], phase=d["phase"], section=hp, text=part))
    for ti, (hdr, rows) in enumerate(parse_tables(d["text"])):
        for ri, cells in enumerate(rows):
            rec = {(hdr[c] if c < len(hdr) and hdr[c] else f"col{c}"): cells[c] for c in range(len(cells))}
            txt = " | ".join(f"{k}: {v}" for k, v in rec.items())
            trows.append(dict(id="T" + sha(d["doc_id"] + str(ti) + str(ri) + txt)[:11], kind="table_row", doc_id=d["doc_id"],
                              path=d["path"], phase=d["phase"], table=ti, row=ri, header=hdr, cells=rec, text=txt))
wjsonl("docs.jsonl", [{k: v for k, v in d.items() if k != "text"} for d in docs])
wjsonl("chunks_docs.jsonl", chunks); wjsonl("rows_tables.jsonl", trows)

# ---------------- run ledger (REPORT Appendix A) -> experiment records ----------------
rep = open(os.path.join(A.archive, "reports", "REPORT.md"), encoding="utf-8").read()
led = rep[rep.index("## Appendix A. Run ledger"):]
nx = led.find("\n## ", 5); led = led if nx < 0 else led[:nx]
L = []
for hdr, rows in parse_tables(led):
    for cells in rows:
        if not cells or not re.match(r"^S\d+", cells[0]): continue
        rec = dict(zip(hdr, cells)); rid = cells[0]
        L.append(dict(id="LEDGER_" + rid, type="experiment", source="REPORT Appendix A", ledger_id=rid,
                      title=cells[1][:160] if len(cells) > 1 else "", cells=rec, text=" | ".join(f"{k}: {v}" for k, v in rec.items()),
                      verified=True, extracted_by="parser"))
wjsonl("rec_ledger.jsonl", L)

# ---------------- memory rows and reviewer findings ----------------
M, F = [], []
if os.path.exists(A.memfind):
    mf = json.load(open(A.memfind, encoding="utf-8"))
    for m in mf["memories"]:
        if m.get("subject_project_id") not in (None, "proj_5f43adf6d0e9"): continue
        M.append(dict(id="MEM_" + m["id"][:12], type="memory", evidence_tag=m["evidence"],
                      date=time.strftime("%Y-%m-%d", time.gmtime(m["created_at"] / 1000)), text=m["body"], verified=True, extracted_by="memory"))
    for f in mf["findings"]:
        if f.get("verdict") not in ("warn", "fail"): continue
        F.append(dict(id="RVW_" + f["id"][:12], type="mistake", source="background reviewer", verdict=f["verdict"], severity=f.get("severity"),
                      status=f.get("status"), date=str(f.get("created_at", ""))[:10], title=f["claim"][:200],
                      text=f"CLAIM: {f['claim']}\nEVIDENCE: {f.get('evidence','')}\nRESOLUTION: {f.get('resolution') or f.get('status')}",
                      verified=True, extracted_by="reviewer"))
wjsonl("rec_memory.jsonl", M); wjsonl("rec_findings.jsonl", F)

# ---------------- transcript -> condensed chunks ----------------
def trunc(s, n):
    s = s if isinstance(s, str) else json.dumps(s, ensure_ascii=False)
    return s if len(s) <= n else s[:n] + f" …[+{len(s)-n} chars]"
def parse_msg(m, fi, ln, date, units):
    c = m.get("content"); blocks = [{"type": "text", "text": c}] if isinstance(c, str) else (c or [])
    for b in blocks:
        t = b.get("type"); s = None
        if t == "text":
            tx = b["text"]
            if m["role"] == "user" and tx.startswith(("[System] <skill_discovery", "[Memory]", "[System] compute snapshot", "[System] Report contract")): continue
            s = ("USER: " if m["role"] == "user" else "ASSISTANT: ") + trunc(tx, 6000)
        elif t == "tool_use":
            inp = b.get("input", {}) or {}; hd = inp.get("human_description", "")
            body = inp.get("code") or inp.get("command") or inp.get("new_string") or inp.get("query") or inp.get("task") or ""
            extra = (" file=" + str(inp["file_path"])) if "file_path" in inp else ""
            s = f"TOOL_CALL {b.get('name')} [{hd}]{extra}: " + trunc(body, 900)
        elif t == "tool_result":
            cc = b.get("content"); err = bool(b.get("is_error"))
            cc = cc if isinstance(cc, str) else json.dumps(cc, ensure_ascii=False)
            s = ("TOOL_ERROR: " if err else "TOOL_RESULT: ") + trunc(cc, 2500 if err else 1200)
        if s: units.append(dict(file=fi, line=ln, date=date, role=m["role"], s=s))
units = []
if os.path.isdir(A.tx):
    for fn in sorted(os.listdir(A.tx)):
        if not fn.startswith("compaction_"): continue
        fi = int(re.findall(r"\d+", fn)[0])
        for ln, line in enumerate(open(os.path.join(A.tx, fn), encoding="utf-8", errors="replace")):
            line = line.strip()
            if not line: continue
            try: m = json.loads(line)
            except Exception: continue
            ts = m.get("_ts"); date = time.strftime("%Y-%m-%d %H:%M", time.gmtime(ts / 1000)) if ts else ""
            parse_msg(m, fi, ln, date, units)
SUBD = os.path.join(KB, "transcript", "workers")   # worker transcripts exported with host.frames(frame_id=...)
if os.path.isdir(SUBD):
    for fn in sorted(os.listdir(SUBD)):
        d = json.load(open(os.path.join(SUBD, fn), encoding="utf-8")); fi = "sub_" + d["frame_id"][:8]
        date = str((d.get("meta") or {}).get("created_at", ""))[:16].replace("T", " ")
        for ln, m in enumerate(d["messages"]): parse_msg(m, fi, ln, date, units)
txc, cur = [], []
def flush():
    if not cur: return
    text = "\n".join(u["s"] for u in cur)
    txc.append(dict(id="X" + sha(text)[:11], kind="transcript", file=cur[0]["file"], line_from=cur[0]["line"], line_to=cur[-1]["line"],
                    date_from=cur[0]["date"], date_to=cur[-1]["date"], phase="tx", text=text,
                    has_error="TOOL_ERROR:" in text, has_user="USER:" in text))
for u in units:
    if cur and ((cur[0]["file"] != u["file"] and (str(cur[0]["file"]).startswith("sub_") or str(u["file"]).startswith("sub_"))) or sum(len(x["s"]) for x in cur) + len(u["s"]) > 6000 or (u["s"].startswith("USER:") and len(cur) > 2)):
        flush(); cur = []
    cur.append(u)
flush()
wjsonl("chunks_tx.jsonl", txc)

# ---------------- files table from MANIFEST ----------------
FL = []
for line in open(os.path.join(A.archive, "MANIFEST.md"), encoding="utf-8"):
    m = re.match(r"^\| `([^`]+)` \| ([\d,]+) \| `([0-9a-f]+)` \|", line)
    if m: FL.append(dict(path=m.group(1), bytes=int(m.group(2).replace(",", "")), sha16=m.group(3)))
wjsonl("files.jsonl", FL)
print(json.dumps(dict(docs=len(docs), doc_chunks=len(chunks), table_rows=len(trows), ledger=len(L), memory=len(M), findings=len(F),
                      tx_units=len(units), tx_chunks=len(txc), files=len(FL))))
