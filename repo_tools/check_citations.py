"""check_citations.py -- checks the file names and paths the paper cites against a release archive (18 November 2026).

Usage: python repo_tools/check_citations.py ARCHIVE.tgz [--tsv OUT.tsv]

Reads the member names of the archive, the member names inside its bundles (its .zip, .tgz and .tar.gz files, opened one
level of nesting deep; those in inputs/ and external/ are the inherited bundles), the labels of the HKS collection
(data/hks_3x3_rank23_collection.tgz), paper/PAPER.md and the appendices of paper/PAPER_with_appendices.md (the text after
the paper, which the long form must begin with). It extracts
  paths       a token with a slash: its first part is a top-level directory of the archive or the repository, or a directory
              name that occurs in the archive, or it ends in a file extension (EXT), or it is a directory name with a slash
              (a single part such as verification/ only when that part is a top-level directory of the archive or repository);
  file names  a token without a slash that ends in a file extension (EXT),
and classifies each. A file named without a folder is looked for in this order (paper Section 19.1): the directory of the
phase or package that the passage describes (6: phase2; 7: phase3; 8: phase4; 9 and 10: phase5; 11: phase6; 12: phase7,
phase8, and hpc in Section 12.4, which describes the cluster package; 13 to 16: phase9_more138, phase10_search,
phase11_methods, phase12_gpu), then data/schemes, then the shared top-level directories (code, data, results, logs,
prereg, records, reports, figures, blog, paper), then the rest of the archive; a bundle member counts at the place of its
bundle, after the plain files there. Sections 4 and 5 (Phase 1) have only the shared directories. In Sections 4 to 16 a
file found only in the rest of the archive is 'elsewhere'; the other sections (among them Section 3, on the inherited
material, whose bundles are in inputs and external) have no phase, and the rest of the archive is simply last in the
order. The first place in the order that has the name decides; when the files of that name there differ in content, the
citation is ambiguous. Contents are compared by SHA-256 with line ends normalised and without the documentation header
that version 1.2 put in front of its programs (see content()). Members of bundles inside bundles are shown with the whole
chain (outer!inner!member).
  root               a path found from the archive root (globs match each part, so * does not cross a slash)
  phase              Sections 13 to 16: a path found inside the directory of that section's phase
  annotated          a path not found as root or phase and followed (within 40 characters) by a parenthesis ending
                     'in the archive)' (not 'not in the archive)'), which gives the archive name; or a file name followed
                     (within 40 characters) by a parenthesis that gives a file of that name in the archive or one of
                     its bundles, which decides
  declared-absent    the clause (split at '. ', ';' and line ends) says 'not in the archive' or 'absent from the archive'
                     after the citation (not 'of ...' another archive, and not after 'was' or 'were', which is about an
                     earlier archive),
                     and neither a file of the archive nor a bundle member has that path or name (as root, phase,
                     context, file name or bundle tail), or the clause names the archive's own file
  conflict           declared absent, but the archive has that path or name (a failure)
  inherited          a path in Section 3, or in a sentence about the inherited bundles or handover, found inside an
                     inherited bundle (its first part may abbreviate the bundle's top folder up to a '-' or '_')
  external-reference in the References: a path in another project's repository
  context            the tail of exactly one path in the archive, under a top-level directory that the same section cites
  basename           a file name decided by a file of the archive with that name
  flattened          a file name f decided by data/<run>__f or phase2/logs/<run>__f (run files of Phases 1 and 2)
  in-bundle          a file name decided by a bundle member, or a path found inside a bundle in the section's directories
  elsewhere          Sections 4 to 16: a file name found only in the rest of the archive (reported for review; not a failure)
  ambiguous          the plain files of that name at the deciding place differ in content (reported for review, not a
                     failure: where the text means one of them it must give the path). At the same place a plain file of the archive comes before a bundle member; when
                     only bundle members decide and they differ (the bundles of runs and lanes hold successive versions
                     of their programs), the row says how many versions there are and does not fail.
  omitted            a file name listed in OMITTED_v13.tsv
  label              a scheme label (12a3b2djm4n/i49w199c23ci-000, classic/smirnov) of the HKS collection; a token that
                     begins like an HKS label or with classic/ but is not a label of the collection is missing
  argument           a placeholder inside a parenthesis that starts '(arguments '
  missing            none of the above (a failure)
The appendices are carried over from version 1.2 and name files as its working notes named them (paper Section 19.1); a
citation there that would be missing is counted as appendix-unresolved and does not fail the check.
Basename, flattened, in-bundle and elsewhere show that a file of that name exists, not that it is the file the sentence
means; the resolved column of the TSV names the file found (bundle!member inside a bundle).
Prints one JSON line with the counts, the missing and conflicting citations, and for review the rows of the paper found
elsewhere, ambiguous, decided by bundle members of several versions (bundle_versions), or, in Section 3 and sentences on
the inherited material, decided by a plain file that equals none of its inherited copies, or whose inherited copies
come in several versions, with the bundles it equals (inherited_differs); exit status 1 when any citation of the paper is missing or in conflict, 2 on bad usage or an unreadable
label file."""
import fnmatch
import hashlib
import io
import json
import re
import sys
import tarfile
import zipfile

TOP = "mm3x3_sparse_schemes_release"
PHASE_OF = {13: "phase9_more138", 14: "phase10_search", 15: "phase11_methods", 16: "phase12_gpu"}
SHARED = ("code", "data", "results", "logs", "prereg", "records", "reports", "figures", "blog", "paper")
DIRS_OF = {4: (), 5: (), 6: ("phase2",), 7: ("phase3",), 8: ("phase4",), 9: ("phase5",), 10: ("phase5",), 11: ("phase6",),
           12: ("phase7", "phase8"), **{k: (v,) for k, v in PHASE_OF.items()}}
SUB_DIRS = {"12.4": ("hpc",)}                           # the subsection that describes the cluster package
EXTS = ("py|c|h|cu|md|json|jsonl|txt|tsv|csv|npz|npy|sh|log|lean|tgz|zip|gz|tar|pkl|out|stdout|cnf|drat|lrat|png|pdf|svg|"
        "exp|toml|yaml|yml|html|tex|bib|ipynb")
EXT = re.compile(rf"\.(?:{EXTS})$")
TOK = re.compile(r"(?<![\w/.\-\[])((?:[A-Za-z0-9_*\-]+\.?[A-Za-z0-9_*\-]*/)+[A-Za-z0-9_.*\-]*/?)")
BARE = re.compile(rf"(?<![\w/.\-\[*])([A-Za-z0-9_\-][A-Za-z0-9_.\-]*\.(?:{EXTS}))(?![\w/\-]|\.\w)")
REPO_TOPS = ("reverification", "campaign", "src", "laneB-sparse", "laneA-sparse", "code")
BUNDLE = re.compile(r"\.(?:zip|tgz|tar\.gz|tar)$")
LABEL = re.compile(r"\d+a[0-9a-z]*n/i\d+w\d+c[0-9a-z]+-\d+|classic/[a-z\-]+")
LABELISH = re.compile(r"\d+a[0-9a-z]*n/i\d+w|classic/")
DECL = re.compile(r"\b(?:not in|absent from) the archive\b(?!\s+of\b)")
PAST = re.compile(r"\b(?:was|were)(?:\s+\w+){0,2}\s+$")
HKS = "data/hks_3x3_rank23_collection.tgz"


def bundle_names(data, name):
    """(member name, SHA-256 or None for a directory) of a bundle, with members of bundles inside it as 'inner!member'
    (one level of nesting)."""
    out = []
    if name.endswith(".zip"):
        z = zipfile.ZipFile(io.BytesIO(data))
        for i in z.infolist():
            b = None if i.is_dir() else z.read(i)
            out.append((i.filename, None if b is None else content(b)))
            if b is not None and BUNDLE.search(i.filename) and "!" not in name:
                out += [(f"{i.filename}!{x}", h) for x, h in bundle_names(b, name + "!")]
    else:
        with tarfile.open(fileobj=io.BytesIO(data), mode="r:*") as t:
            for m in t.getmembers():
                b = t.extractfile(m).read() if m.isfile() else None
                out.append((m.name, None if b is None else content(b)))
                if b is not None and BUNDLE.search(m.name) and "!" not in name:
                    out += [(f"{m.name}!{x}", h) for x, h in bundle_names(b, name + "!")]
    return out


def content(data):
    """SHA-256 of a file with its line ends normalised to LF and without the documentation header that version 1.2 put in
    front of its programs, so that copies which differ only in those compare equal. The header is a leading /* ... */
    block, or a leading run of # lines, whose first two lines say DOCUMENTATION HEADER; version 1.2 ended it with one blank
    line, and exactly that block and that line are removed (the original text, which follows unchanged, is kept whole)."""
    data = data.replace(b"\r\n", b"\n")
    if b"DOCUMENTATION HEADER" not in b"\n".join(data.split(b"\n", 2)[:2]):
        return hashlib.sha256(data).hexdigest()
    if data.startswith(b"/*") and b"*/\n\n" in data:
        data = data[data.index(b"*/\n\n") + 4:]
    elif data.startswith(b"#") and b"\n\n" in data:
        head, rest = data.split(b"\n\n", 1)
        if all(l.startswith(b"#") for l in head.split(b"\n")):
            data = rest
    return hashlib.sha256(data).hexdigest()


def bounds(text, a, b, seps):
    """Start and end of the clause or sentence around text[a:b]."""
    s = max([text.rfind(x, 0, a) for x in seps] + [-1]) + 1
    e = min([i for i in (text.find(x, b) for x in seps) if i >= 0] + [len(text)])
    return s, e


def main():
    a = sys.argv[1:]
    if not a or a[0].startswith("-"):
        print(__doc__, file=sys.stderr)
        sys.exit(2)
    members, labels, digest = [], set(), {}         # members: (bundle path, member path, SHA-256); digest: archive files
    with tarfile.open(a[0], "r:gz") as t:
        ms = [m for m in t.getmembers() if m.name.startswith(TOP + "/")]
        paper = t.extractfile(f"{TOP}/paper/PAPER.md").read().decode("utf-8")
        long_ = t.extractfile(f"{TOP}/paper/PAPER_with_appendices.md").read().decode("utf-8")
        omitted = t.extractfile(f"{TOP}/OMITTED_v13.tsv").read().decode("utf-8").splitlines()[1:]
        for m in sorted(ms, key=lambda x: x.name):
            n = m.name[len(TOP) + 1:]
            if not m.isfile():
                continue
            data = t.extractfile(m).read()
            digest[n] = content(data)
            if BUNDLE.search(n):
                for chain, h in bundle_names(data, n):
                    x = chain.split("!")[-1]
                    x = (x[2:] if x.startswith("./") else x).rstrip("/")
                    if x:
                        members.append((n, x, h, chain.rstrip("/")))
                if n == HKS:
                    with tarfile.open(fileobj=io.BytesIO(data), mode="r:*") as h_:
                        for hm in h_.getmembers():
                            if hm.isfile() and hm.name.endswith(".jsonl"):
                                for l in h_.extractfile(hm).read().decode("utf-8").splitlines():
                                    if l.strip():
                                        lid = json.loads(l).get("id")
                                        if lid is None:
                                            print(f"a line of {HKS}!{hm.name} has no id", file=sys.stderr)
                                            sys.exit(2)
                                        labels.add(lid)
    if not long_.startswith(paper):
        print("the long form does not begin with the paper", file=sys.stderr)
        sys.exit(2)
    if not labels:
        print(f"no labels read from {HKS}", file=sys.stderr)
        sys.exit(2)
    names = sorted(digest)
    allp = set(names) | {"/".join(n.split("/")[:i]) for n in names for i in range(1, n.count("/") + 1)}
    tops = {n.split("/")[0] for n in allp}
    dirbase = {p.split("/")[-1] for p in allp - set(names)}
    cands = {}                                          # file name -> [(location, kind, SHA-256)] in a fixed order
    for n in names:
        cands.setdefault(n.split("/")[-1], []).append((n, "basename", digest[n]))
        if n.startswith(("data/", "phase2/logs/")) and "__" in n.split("/")[-1]:
            cands.setdefault(n.split("/")[-1].split("__", 1)[1], []).append((n, "flattened", digest[n]))
    for bn, x, h, chain in sorted(members):
        if h is not None:
            cands.setdefault(x.split("/")[-1], []).append((f"{bn}!{chain}", "in-bundle", h))
    mpool = [(bn, x) for bn, x, h, chain in sorted(members)]
    chain_of = {(bn, x): chain for bn, x, h, chain in members}

    def with_dirs(pool):
        return pool | {"/".join(x.split("/")[:i]) for x in pool for i in range(1, x.count("/") + 1)}
    inh_pool = with_dirs({x for bn, x in mpool if bn.startswith(("inputs/", "external/"))})
    obase = {r.split("\t")[0].split("/")[-1] for r in omitted if r}
    text = long_
    heads = [(m.start(), m.group(1)) for m in re.finditer(r"^#{1,2} (.*)$", text, re.M)]
    subs = [(m.start(), m.group(1)) for m in re.finditer(r"^#{3} (\d+\.\d+)\b", text, re.M)]

    def section(pos):
        h = [x for p, x in heads if p <= pos]
        return h[-1] if h else ""

    def match(q, pool):
        """q (a path, maybe with * in a part) is in pool, part by part."""
        if "*" not in q:
            return q in pool
        qs = q.split("/")
        return any(len(x.split("/")) == len(qs) and all(fnmatch.fnmatchcase(s, g) for s, g in zip(x.split("/"), qs))
                   for x in pool)

    def tails(q, pool):
        n = q.count("/") + 1
        return sorted({x for x in pool if x.count("/") >= n and match(q, {"/".join(x.split("/")[-n:])})})

    def inherited(q):
        if match(q, inh_pool) or tails(q, inh_pool):
            return True
        if "/" not in q:
            return False
        s0, rest = q.split("/", 1)
        return any(x == s0 or (x.startswith(s0) and x[len(s0)] in "-_")
                   for x in {y.split("/")[0] for y in inh_pool if match(rest, {y.split("/", 1)[1] if "/" in y else ""})})

    def rank(loc, own):
        top = loc.split("/")[0]
        return 0 if top in own else 1 if loc.startswith("data/schemes/") else 2 if top in SHARED else 3

    found = []
    for m in TOK.finditer(text):
        p = m.group(1).rstrip(".,;:)")
        segs = p.rstrip("/").split("/")
        if LABEL.fullmatch(p) or LABELISH.match(p):
            found.append((m.start(), m.start() + len(p), p, "label"))
            continue
        if p.startswith(("http", "www")) or re.fullmatch(r"[\d/.\-*]+", p):
            continue
        if len(segs) < 2:
            if not (p.endswith("/") and (segs[0] in tops or segs[0] in REPO_TOPS)):
                continue
        elif not (segs[0] in tops or segs[0] in REPO_TOPS or segs[0] in dirbase or EXT.search(p) or p.endswith("/")):
            continue
        found.append((m.start(), m.start() + len(p), p, "path"))
    for m in BARE.finditer(text):
        found.append((m.start(), m.end(), m.group(1), "name"))
    found.sort()
    info = []
    for st, en, p, kind in found:
        sec = section(st)
        num = int(re.match(r"(\d+)", sec).group(1)) if re.match(r"\d+", sec) else 0
        cs, ce = bounds(text, st, en, (". ", ".\n", ";", "\n"))
        ss, se = bounds(text, st, en, (". ", ".\n", "\n\n"))
        info.append((st, en, p, kind, sec, num, text[cs:ce], text[ss:se], cs))
    cited = {}
    for st, en, p, kind, sec, num, clause, sent, cs in info:  # the top-level directories each section cites explicitly
        q = p.rstrip("/")
        if kind == "path" and match(q, allp):
            cited.setdefault(sec, set()).add(q.split("/")[0])
        elif kind == "path" and num in PHASE_OF and match(f"{PHASE_OF[num]}/{q}", allp):
            cited.setdefault(sec, set()).add(PHASE_OF[num])
    rows = []
    for st, en, p, kind, sec, num, clause, sent, cs in info:
        q = p.rstrip("/")
        after = text[en:en + 160]
        inh = num == 3 or "inherited bundles" in sent or "inherited handover" in sent
        h2 = max([p_ for p_, x in heads if p_ <= st] or [0])
        sub = ([x for p_, x in subs if h2 <= p_ <= st] or [""])[-1]
        own = set(DIRS_OF.get(num, ())) | set(SUB_DIRS.get(sub, ()))
        decl = any(d.start() > st - cs and not PAST.search(clause[:d.start()]) for d in DECL.finditer(clause))
        annot = bool(re.match(r"[^()]{0,40}\([^()]*(?<!\bnot )\bin the archive\)", after))
        par = text[text.rfind("(", 0, st):st]
        c, where, hits, note = "missing", "", [], ""
        if kind == "label":
            c, where = ("label", HKS) if q in labels else ("missing", "not a label of the HKS collection")
        elif par.startswith("(arguments ") and ")" not in par:
            c = "argument"
        elif kind == "path":
            t_ = tails(q, allp)
            bt = [f"{bn}!{chain_of[(bn, x)]}" for bn, x in mpool
                  if match(q, {x}) or match(q, {"/".join(x.split("/")[-(q.count("/") + 1):])})]
            if match(q, allp):
                c, where, hits = "root", q, [q]
            elif num in PHASE_OF and match(f"{PHASE_OF[num]}/{q}", allp):
                c, where, hits = "phase", f"{PHASE_OF[num]}/{q}", [f"{PHASE_OF[num]}/{q}"]
            elif annot:
                c = "annotated"
            elif decl:
                c, hits = "declared-absent", t_ + bt
            elif inh and inherited(q):
                c, where = "inherited", "inherited bundle"
            elif sec.startswith("References"):
                c = "external-reference"
            elif len(t_) == 1 and t_[0].split("/")[0] in cited.get(sec, set()):
                c, where = "context", t_[0]
            else:
                bt = [b for b in bt if b.split("/")[0] in own | set(SHARED)] if num in DIRS_OF else bt
                c, where = ("in-bundle", bt[0]) if bt else ("missing", ";".join(t_[:3]))
        else:
            cl = cands.get(q, [])
            gp = re.match(r"[^()]{0,40}\(([^()]*)\)", after)
            given = []
            if gp:
                inpar = re.findall(r"[\w.\-]+(?:/[\w.\-]+)+", gp.group(1))
                named_b = [x for x in inpar if BUNDLE.search(x) and x in digest]
                for x in inpar:
                    if not x.endswith("/" + q):
                        continue
                    if x in digest:
                        given.append(x)
                    else:
                        given += [f"{b_}!{chain_of[(b_, m_)]}" for b_, m_ in mpool
                                  if (m_ == x or m_.endswith("/" + x)) and (not named_b or b_ in named_b)]
            if decl:
                c, hits = "declared-absent", [x[0] for x in cl]
            elif given:
                c, where = "annotated", given[0]
            elif cl:
                key = {x: (rank(x[0], own), x[1] == "in-bundle") for x in cl}
                best = min(key.values())
                top = [x for x in cl if key[x] == best]
                pick = top[0]
                versions = len({x[2] for x in top})
                if inh and not best[1]:                # the plain pick against the inherited bundles' copies
                    ihc = [x for x in cl if x[1] == "in-bundle" and x[0].startswith(("inputs/", "external/"))]
                    ih = {x[2] for x in ihc}
                    if ih and pick[2] not in ih:
                        note = f"no inherited copy equals {pick[0]}"
                    elif len(ih) > 1:
                        eq = sorted({x[0].split("!")[0] for x in ihc if x[2] == pick[2]})
                        note = f"inherited copies in {len(ih)} versions; {pick[0]} equals the copy in {', '.join(eq)}"
                if versions > 1 and not best[1]:
                    c, where = "ambiguous", f"{len(top)} files, {versions} contents: " + ";".join(x[0] for x in top[:4])
                elif best[0] == 3 and num in DIRS_OF:
                    c, where = "elsewhere", pick[0]
                else:
                    c, where = pick[1], pick[0]
                if versions > 1 and best[1]:
                    where += f" ({versions} versions in bundles)"
                    note = "bundle versions"
            elif annot:
                c = "annotated"
            elif q in obase:
                c = "omitted"
        if c == "declared-absent" and hits:
            named = [h for h in hits if re.search(rf"(?<![\w/.\-]){re.escape(h.split('!')[0])}(?![\w/\-])", clause)]
            c, where = ("declared-absent", named[0]) if named else ("conflict", ";".join(hits[:3]))
        elif decl and c in ("root", "phase"):
            c = "conflict"
        if c == "missing" and sec.startswith("Appendix"):
            c = "appendix-unresolved"
        rows.append([sec[:40], p, c, where, note])
    if "--tsv" in a:
        with open(a[a.index("--tsv") + 1], "w", encoding="utf-8", newline="\n") as f:
            f.write("section\tcitation\tclass\tresolved\treview\n" + "".join("\t".join(r) + "\n" for r in rows))
    counts = {}
    for r in rows:
        counts[r[2]] = counts.get(r[2], 0) + 1
    bad = [f"{r[0][:20]}: {r[1]} [{r[2]}] {r[3][:120]}" for r in rows if r[2] in ("missing", "conflict")]
    away = [f"{r[0][:20]}: {r[1]} -> {r[3]}" for r in rows if r[2] == "elsewhere"]
    amb = [f"{r[0][:20]}: {r[1]} -> {r[3][:160]}" for r in rows if r[2] == "ambiguous" and not r[0].startswith("Appendix")]
    ver = [f"{r[0][:20]}: {r[1]} -> {r[3][:160]}" for r in rows if r[4] == "bundle versions" and not r[0].startswith("Appendix")]
    idf = [f"{r[0][:20]}: {r[1]} -> {r[4]}" for r in rows if r[4].startswith(("no inherited copy", "inherited copies in"))
           and not r[0].startswith("Appendix")]
    print(json.dumps(dict(citations=len(rows), paths=sum(1 for f in found if f[3] == "path"), counts=counts, failures=bad,
                          elsewhere=away, ambiguous=amb, bundle_versions=ver, inherited_differs=idf)))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
