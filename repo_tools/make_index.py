#!/usr/bin/env python3
"""Build INDEX.html and FOLDERS.md, a searchable map of every tracked file in this repository.

Run from anywhere:  python repo_tools/make_index.py
It reads the committed tree of HEAD with git (git ls-tree / git cat-file), so it is fast and
lists exactly what is in version control. Files that exist only on this machine are not listed.
"""
import subprocess, json, re, os, sys, collections, datetime, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GIT = ['git', '-c', 'safe.directory=*', '-C', ROOT]

LOCAL_ONLY = {'.git', '.claude', 'Microsoft', 'scratch', 'CLAUDE.md', 'claude-science-k999-instructions.md'}
SMALL_DIRS = ['process', 'repo_tools', 'paper', 'schemes']   # also scanned for files not yet committed

# ---------------------------------------------------------------- folder notes (hand written)
NOTES = {
 '.': 'Repository root: README, CHANGELOG, ERRATA, licences, citation, this index.',
 'paper': 'THE PAPER: submission version (16 Dec 2026, Vehale and Goel) - main.pdf, main.tex, refs.bib, figures, review notes.',
 'paper/figures': 'The two figures of the paper.',
 'schemes': 'Reference schemes gathered in one place (copies; originals stay where the record cites them) and verify_schemes.py.',
 'artifacts': 'Every version of every file the analysis sessions saved, replayed in save order (489 versions). VERSION_INDEX.json maps each to its save time and SHA-256. Also holds the release archive mm3x3_sparse_schemes_release.tgz.',
 'artifacts/uploads': 'Files uploaded by you during the sessions.',
 'campaign': 'The campaign working directory (formerly Documents\\mm3x3-sweeps): every run folder, phase folder, the paper, the ledger and the Lean project.',
 'campaign/addpapers': 'Extra papers and notes added to the knowledge base.',
 'campaign/archive_work': 'Where the campaign archive was assembled. Large; mostly copies of earlier run records.',
 'campaign/archive_work/backup_post_b7': 'Backup copy of the campaign archive taken after batch 7.',
 'campaign/archive_work/mm3x3_campaign_archive': 'The assembled campaign archive (code/, records, external docs, HPC job kits J1 to J9).',
 'campaign/cyclic': 'Phase 1: exact descent inside the cyclically symmetric subspace (PREREG, RESULT_cyclic).',
 'campaign/hks': 'Census of the Heule-Kauers-Seidl collection of 17,376 rank-23 schemes.',
 'campaign/kb': 'Knowledge base of the campaign (read KB_ENTRY.md first) and its search index.',
 'campaign/lean': 'Lean 4 re-verification of the first eleven phases.',
 'campaign/lean/mm3x3_lean_verification': 'The Lean 4 project. VERIFICATION_REPORT.md states what was machine-checked.',
 'campaign/lean/_dl': 'Downloaded release archives used for the Lean toolchain.',
 'campaign/m45_smirnov': 'Phase 1: rebuild sweeps around Smirnov\'s support-139 scheme, mod 3 (positive control).',
 'campaign/m4_C01': 'Phase 1: exhaustive 4-product rebuild of C01 (support 144), mod 3.',
 'campaign/m4_h142c01': 'Phase 1: all 4-product rebuilds of a published non-Smirnov support-142 scheme.',
 'campaign/m4_h142np': 'Phase 1: all 4-product rebuilds of a second published support-142 scheme.',
 'campaign/m4_p5': 'Phase 1: exhaustive 4-product rebuild of the 138 at support 137, mod 5 (certificate: none exists).',
 'campaign/m5_138': 'Phase 1: exhaustive 5-product rebuild of the 138, mod 3, budget 137.',
 'campaign/mapelites': 'Phase 1: MAP-Elites over core classes and the population run.',
 'campaign/nbhd_6to12': 'Phase 1: structured 6- to 12-product neighbourhood rebuilds of the 138.',
 'campaign/phase2': 'Phase 2 (12-13 Oct): "pursue everything" - route 139 to 138, deformation, mod 5 rebuilds, symmetry census.',
 'campaign/phase3': 'Phase 3 (18 Oct): global support-bounded SAT (track G), DRAT-checked proofs (track P), support lower bound (track T).',
 'campaign/phase3/trackG': 'Phase 3 track G: global, unplanted, support-bounded SAT ("search from below").',
 'campaign/phase3/trackP': 'Phase 3 track P: checkable DRAT proofs and cube-and-conquer on the open cases.',
 'campaign/phase4': 'Phase 4 (19 Oct): rank 22 - symmetric SAT (A), flip-graph rank reduction (B), structure (D), rank rigidity (R).',
 'campaign/phase4/trackA': 'Phase 4 track A: exact symmetric SAT search for rank-22 schemes over F3 and F5.',
 'campaign/phase4/trackB': 'Phase 4 track B: flip-graph rank-reduction search over F3, F5, F7 from every known rank-23 scheme.',
 'campaign/phase4/trackR': 'Phase 4 track R: rank-rigidity certificates (no rank-22 scheme near any known rank-23 scheme). Largest folder.',
 'campaign/phase5': 'Phase 5 (20 Oct): scored sweep of 131 untried method-lines in five slices S1-S5.',
 'campaign/phase5/S1_exact': 'Phase 5 slice S1: exact search and logic (SAT, SMT, CP, PB, algebraic).',
 'campaign/phase5/S2_metaheuristics_physics': 'Phase 5 slice S2: metaheuristics and physics-inspired methods.',
 'campaign/phase5/S3_continuous_bounds': 'Phase 5 slice S3: continuous optimisation, numerical algebraic geometry, lower bounds.',
 'campaign/phase5/S4_algebra_combinatorics': 'Phase 5 slice S4: algebra, representation theory, number theory, designs.',
 'campaign/phase5/S5_ml_reformulations_process': 'Phase 5 slice S5: machine learning, reformulations, process.',
 'campaign/phase5/M7_hks_portfolio': 'Phase 5 lead method M7: portfolio runs over the HKS collection.',
 'campaign/phase6': 'Phase 6 (21 Oct): cross-field clues - border-rank obstruction, barrier height, basin census.',
 'campaign/phase6/census': 'Phase 6: exhaustive flip + reduction basin census.',
 'campaign/phase7': 'Phase 7 (23 Oct): answers from public data; citation and novelty audits; outreach drafts.',
 'campaign/phase8': 'Phase 8 (28 Oct): how many 138s there are and how isolated the 138 is (flip BFS runs).',
 'campaign/phase8/runs': 'Phase 8: raw BFS run folders (most of Phase 8\'s files).',
 'campaign/phase9_more138': 'Phase 9 (3 Nov): more schemes of support 138.',
 'campaign/phase10_search': 'Phase 10 (3-4 Nov): more support-138 schemes and searches not bounded at 138.',
 'campaign/phase11_methods': 'Phase 11 (4 Nov): fifty algorithms and R-based ways. Also holds the hash-chained LEDGER (ledger.jsonl) used by every later phase.',
 'campaign/phase11_methods/fragments': 'Ledger fragments, one per registered entry; merged_hashes.txt is the chain.',
 'campaign/phase11_methods/schemes': 'Scheme files produced in Phase 11 (19 new support-138 classes on R\'s pattern).',
 'campaign/phase12_gpu': 'Phase 12 (14-17 Nov): GPU flip-graph walks and lifting. Also home of the PAPER and its LaTeX version.',
 'campaign/phase12_gpu/paper': 'The campaign report PAPER.md (v1.4.1), its long form with appendices, drafts and build scripts.',
 'campaign/phase12_gpu/paper/latex': 'The 14-page LaTeX paper: main.tex, refs.bib, figures/, main.pdf, review record.',
 'campaign/phase12_gpu/results': 'Phase 12 raw walk results.',
 'campaign/phase13_patterns': 'Phase 13 (20 Nov): pattern-level rebuilds with every admissible pattern decided.',
 'campaign/phase14_cores': 'Phase 14 (21 Nov): certificate-core no-goods, Phase 13\'s open sets, library rebuilds.',
 'campaign/phase15_lib': 'Phase 15: support-138 schemes off R\'s pattern near the library; five-product rebuilds.',
 'campaign/phase16_plan': 'Phase 16 options brief (settled after three review rounds, not registered).',
 'campaign/phase16_r6': 'Phase 16: the k = 6 rebuild of R in ascending removed support (strata 27-36).',
 'campaign/phase17_closure': 'Phase 17 (27-28 Nov): closure of Phase 16\'s time-outs at raised limits.',
 'campaign/phase18_reduction': 'Phase 18 (27-28 Nov): reduction mod p of flip components.',
 'campaign/phase19_excursion': 'Phase 19 (28 Nov): excursion closure mod p (paths through rank 24).',
 'campaign/phase20_strata': 'Phase 20 (2-8 Dec): k = 6 rebuild of R, strata 37 and 38, and the certificate pilot.',
 'campaign/phase21_cert': 'Phase 21 (3-12 Dec): checked LRAT proofs for strata 39-42 and Phase 20\'s undecided sets. Final phase.',
 'campaign/phase21_cert/amend1_withdrawn': 'Amendment 1 (raise process limits), withdrawn after the hyperthreading benchmark.',
 'campaign/phase21_cert/amend2': 'Amendment 2 to Phase 21 (installed 8 Dec): pool and process changes.',
 'process': 'Process records: review log and the review record of each phase (13-21), drift report, history rewrite note.',
 'repo_tools': 'Scripts that maintain the repository: artifact history, release build, documentation website, this index.',
 'repo_tools/release_v14': 'Release 1.4 / 1.4.1 build: archive READMEs and the citation check.',
 'repo_tools/site': 'Generator of the documentation website (build_site.py) and its publishing script.',
 'reverification': 'Re-verification of 2 Nov 2026: items outside the Lean pass, with corrections. Start at README.md.',
}

PHASES = [
 ('1','4-12 Oct','Rebuild sweeps around the 138 and published schemes (mod 3 / mod 5), MAP-Elites, cyclic subspace, HKS census',['campaign/m4_p5','campaign/m5_138','campaign/nbhd_6to12','campaign/m45_smirnov','campaign/m4_C01','campaign/mapelites','campaign/cyclic','campaign/hks']),
 ('2','12-13 Oct','"Pursue everything": route 139 to 138, rigidity/deformation, mod-5 rebuilds, symmetry census',['campaign/phase2']),
 ('3','18 Oct','Global support-bounded SAT, DRAT proofs, lower bound on support',['campaign/phase3']),
 ('4','19 Oct','Rank 22: symmetric SAT, flip-graph rank reduction, structure lemma, rank rigidity',['campaign/phase4']),
 ('5','20 Oct','Scored sweep of 131 untried method-lines',['campaign/phase5']),
 ('6','21 Oct','Cross-field clues, barrier height, basin census',['campaign/phase6']),
 ('7','23 Oct','Answers from public data; citation and novelty audits',['campaign/phase7']),
 ('8','28 Oct','How many 138s exist; isolation of the 138',['campaign/phase8']),
 ('9','3 Nov','More support-138 schemes',['campaign/phase9_more138']),
 ('10','3-4 Nov','More 138s; searches not bounded at 138',['campaign/phase10_search']),
 ('11','4 Nov','Fifty algorithms; ledger introduced',['campaign/phase11_methods']),
 ('12','14-17 Nov','GPU flip-graph walks and lifting',['campaign/phase12_gpu']),
 ('13','20 Nov','Pattern-level rebuilds, every admissible pattern decided',['campaign/phase13_patterns']),
 ('14','21 Nov','Certificate-core no-goods; library rebuilds',['campaign/phase14_cores']),
 ('15','Nov','138s off R\'s pattern; five-product rebuilds',['campaign/phase15_lib']),
 ('16','Nov','k = 6 rebuild of R, strata 27-36',['campaign/phase16_plan','campaign/phase16_r6']),
 ('17','27-28 Nov','Closure of Phase 16 time-outs',['campaign/phase17_closure']),
 ('18','27-28 Nov','Reduction mod p of flip components',['campaign/phase18_reduction']),
 ('19','28 Nov','Excursion closure mod p',['campaign/phase19_excursion']),
 ('20','2-8 Dec','Strata 37-38; certificate pilot',['campaign/phase20_strata']),
 ('21','3-12 Dec','Checked proofs, strata 38-42 - all 50,601 representatives decided',['campaign/phase21_cert']),
]

KEY = [
 ('paper/main.pdf','THE PAPER - submission version of 16 Dec 2026 (Vehale and Goel), 14 pages'),
 ('paper/main.tex','LaTeX source of the submission version'),
 ('paper/SUBMISSION_NOTES.md','Referee-style review of the manuscript and decisions open before submission'),
 ('schemes/README.md','Reference schemes (R, A, B, 89 classes, 139s, Laderman) with an exact verifier'),
 ('process/AUDIT_2026-12-22.md','Audit of the repository (22 Dec 2026)'),
 ('README.md','Overview of the repository, layout and how to clone'),
 ('campaign/phase12_gpu/paper/latex/main.pdf','Paper as in release 1.4.1 (15 Dec, single author)'),
 ('campaign/phase12_gpu/paper/PAPER.md','Full campaign report v1.4.1'),
 ('campaign/phase12_gpu/paper/PAPER_with_appendices.md','Report with Appendices A-F'),
 ('ERRATA.md','Corrections made after each release'),
 ('CHANGELOG.md','Dated history of the work'),
 ('campaign/phase11_methods/ledger.jsonl','Hash-chained run ledger (644 entries)'),
 ('campaign/phase21_cert/RESULT_phase21.md','Final phase result'),
 ('campaign/phase20_strata/RESULT_phase20.md','Phase 20 result'),
 ('campaign/lean/mm3x3_lean_verification/VERIFICATION_REPORT.md','What the Lean pass machine-checked'),
 ('reverification/README.md','Items checked after the Lean pass'),
 ('process/REVIEW_LOG.md','Review log across phases'),
 ('campaign/kb/KB_ENTRY.md','Knowledge base entry point'),
 ('artifacts/VERSION_INDEX.json','Index of every saved artifact version'),
 ('artifacts/mm3x3_sparse_schemes_release.tgz','Release archive 1.4.1 (Git LFS)'),
 ('CITATION.cff','How to cite'),
]

KIND = {}
for k, exts in {
  'Document': 'md txt pdf tex bib cff rst html',
  'Code': 'py c cu h inc sh sbatch lean ps1 bat toml yml yaml lock',
  'Data': 'json jsonl csv tsv npy npz pkl bin verdict sha256',
  'Log': 'log out err stdout stderr pid done',
  'Proof/CNF': 'drat lrat cnf',
  'Archive': 'tgz gz zip zst tar xz',
  'Figure': 'png jpg jpeg svg gif',
  'Binary': 'exe dll so o',
}.items():
    for e in exts.split(): KIND[e] = k

def run(args, inp=None):
    return subprocess.run(GIT + args, input=inp, capture_output=True, check=True).stdout

def clean(s): return re.sub(r'\s+', ' ', s).strip()[:180]

def describe(name, body):
    ext = name.rsplit('.', 1)[-1].lower() if '.' in name else ''
    lines = body.splitlines()
    if ext == 'md':
        for l in lines:
            if l.startswith('#'): return clean(l.lstrip('#'))
        for l in lines:
            if l.strip() and not l.startswith('---'): return clean(l)
    elif ext == 'py':
        m = re.search(r'^(?:#![^\n]*\n)?(?:#[^\n]*coding[^\n]*\n)?\s*[rRuU]?("""|\'\'\')\s*(.+?)(?:\n|\1)', body, re.S)
        if m: return clean(m.group(2))
        for l in lines:
            if l.startswith('#') and not l.startswith('#!') and len(l) > 3: return clean(l.lstrip('# '))
    elif ext in ('c', 'cu', 'h', 'inc', 'lean'):
        m = (re.search(r'/\*+\s*(.+?)(?:\*/|\n)', body) or re.search(r'/-+!?\s*(.+?)(?:-/|\n)', body)
             or re.search(r'^\s*(?://|--)\s*(.+)$', body, re.M))
        if m: return clean(m.group(1))
    elif ext in ('sh', 'sbatch', 'ps1'):
        for l in lines:
            if l.startswith('#') and not l.startswith(('#!', '#SBATCH')) and len(l) > 3: return clean(l.lstrip('# '))
    return ''

def role(name):
    u = name.upper()
    for tag in ('PREREG', 'RESULT', 'REVIEW', 'README', 'LAUNCHES', 'ERRATA', 'PAPER', 'LEDGER', 'BRIEF', 'CONCEPT', 'AMEND'):
        if tag in u: return tag.title()
    return ''

def main():
    head = run(['rev-parse', 'HEAD']).decode().strip()
    cdate = run(['log', '-1', '--format=%cI']).decode().strip()
    rows = []
    for l in run(['ls-tree', '-r', '-l', '-z', 'HEAD']).split(b'\0'):
        if not l: continue
        meta, p = l.split(b'\t', 1)
        _, typ, sha, size = meta.split()
        if typ != b'blob': continue
        rows.append([p.decode('utf-8', 'replace'), sha.decode(), int(size)])
    # files not yet committed: new top-level entries, and new files in a few small folders
    tracked = {p for p, _, _ in rows}
    tops = {p.split('/')[0] for p in tracked}
    extra = []
    for e in sorted(os.listdir(ROOT)):
        if e in LOCAL_ONLY or e.startswith('.') or e in tops: continue
        full = os.path.join(ROOT, e)
        if os.path.isfile(full): extra.append(e)
        else:
            for dp, dn, fn in os.walk(full):
                dn[:] = [d for d in dn if not d.startswith('.')]
                for f in fn: extra.append(os.path.relpath(os.path.join(dp, f), ROOT).replace(os.sep, '/'))
    try:
        out_o = run(['ls-files', '-z', '--others', '--exclude-standard', '--'] + [d for d in SMALL_DIRS if d in tops])
        extra += [x.decode('utf-8', 'replace') for x in out_o.split(b'\0') if x]
    except subprocess.CalledProcessError:
        pass
    newset = set()
    for p in sorted(set(extra) - tracked):
        if any(p.endswith(x) for x in ('.aux', '.bbl', '.blg', '.log', '.out', '.synctex.gz')) and p.startswith('paper/'): continue
        full = os.path.join(ROOT, p)
        try:
            data = open(full, 'rb').read()
        except OSError:
            continue
        key = 'new:' + p
        rows.append([p, key, len(data)]); newset.add(p)
    want = []; seen = set()
    for p, sha, size in rows:
        ext = p.rsplit('.', 1)[-1].lower()
        if (size < 300 or (ext in ('md','py','c','cu','h','inc','lean','sh','sbatch','ps1') and size < 4_000_000)) and sha not in seen:
            seen.add(sha); want.append(sha)
    heads = {}
    out = run(['cat-file', '--batch'], ('\n'.join(w for w in want if not w.startswith('new:')) + '\n').encode())
    i = 0
    while i < len(out):
        nl = out.index(b'\n', i); h = out[i:nl].split(); sz = int(h[2])
        heads[h[0].decode()] = out[nl+1:nl+1+min(sz, 4000)].decode('utf-8', 'replace'); i = nl + 2 + sz
    for p in newset:
        heads['new:' + p] = open(os.path.join(ROOT, p), 'rb').read(4000).decode('utf-8', 'replace')

    dirs = {'.': 0}; dlist = ['.']
    files = []
    dstat = collections.defaultdict(lambda: [0, 0, collections.Counter()])  # files, bytes, kinds (recursive)
    readme_title = {}
    for p, sha, size in rows:
        b = heads.get(sha, '')
        lfs = b.startswith('version https://git-lfs')
        if lfs:
            m = re.search(r'size (\d+)', b); size = int(m.group(1)) if m else size
        d, name = (p.rsplit('/', 1) if '/' in p else ('.', p))
        if d not in dirs:
            parts = d.split('/')
            for k in range(1, len(parts) + 1):
                dd = '/'.join(parts[:k])
                if dd not in dirs: dirs[dd] = len(dlist); dlist.append(dd)
        ext = name.rsplit('.', 1)[-1].lower() if '.' in name else ''
        kind = KIND.get(ext, 'Other')
        desc = '' if lfs else describe(name, b)
        if name.upper().startswith('README') and desc and d not in readme_title: readme_title[d] = desc
        files.append([dirs[d], name, size, kind, desc, role(name), 1 if lfs else 0, 1 if p in newset else 0])
        anc = ['.'] + ['/'.join(d.split('/')[:k]) for k in range(1, len(d.split('/')) + 1)] if d != '.' else ['.']
        for a in anc:
            s = dstat[a]; s[0] += 1; s[1] += size; s[2][kind] += 1

    def dnote(d):
        if d in NOTES: return NOTES[d]
        if d in readme_title: return readme_title[d]
        return ''
    dinfo = []
    for d in dlist:
        s = dstat[d]
        dinfo.append([d, s[0], s[1], dnote(d), ', '.join(f'{k} {v}' for k, v in s[2].most_common(3))])

    data = {'head': head, 'date': cdate, 'built': datetime.datetime.now().strftime('%Y-%m-%d %H:%M'),
            'dirs': dinfo, 'files': files, 'phases': PHASES, 'key': KEY}
    tpl = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'index_template.html'), encoding='utf-8').read()
    payload = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    with open(os.path.join(ROOT, 'INDEX.html'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(tpl.replace('/*DATA*/null', payload))

    # ------------------------------------------------------------- FOLDERS.md (plain text, greppable)
    def hs(n):
        for u in ('B', 'KB', 'MB', 'GB'):
            if n < 1024 or u == 'GB': return f'{n:.0f} {u}' if u == 'B' else f'{n:.1f} {u}'
            n /= 1024
    L = ['# Folder map of mm3x3-sparse-schemes', '',
         f'Generated by `repo_tools/make_index.py` from commit `{head[:12]}` ({cdate[:10]}). '
         f'{len(files):,} files in {len(dlist):,} folders ({len(newset)} of them not yet committed). For full-text search over every file name and description, open `INDEX.html` in a browser.', '',
         '## Start here', '']
    for p, t in KEY: L.append(f'- `{p}`: {t}')
    L += ['', '## Phases', '', '| Phase | Dates | What | Folders |', '|---|---|---|---|']
    for n, dt, w, fs in PHASES: L.append(f'| {n} | {dt} | {w} | ' + ', '.join(f'`{x}`' for x in fs) + ' |')
    L += ['', '## Folders (to depth 3; deeper folders are in INDEX.html)', '']
    for d, n, b, note, kinds in sorted(dinfo, key=lambda r: r[0]):
        if d == '.' or d.count('/') > 2: continue
        if d.count('/') == 2 and n < 15 and d not in NOTES: continue
        ind = '  ' * d.count('/')
        L.append(f'{ind}- **{d}/** ({n:,} files, {hs(b)}; {kinds})' + (f': {note}' if note else ''))
    L += ['', '## Local-only files (not in git, not listed above)', '',
          '`CLAUDE.md`, `claude-science-k999-instructions.md`, `.claude/`, `Microsoft/`, `scratch/` and the untracked Lean toolchain and build folders (see `campaign/UNTRACKED_MANIFEST.tsv`).', '']
    open(os.path.join(ROOT, 'FOLDERS.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(L))
    print(f'INDEX.html and FOLDERS.md written: {len(files)} files ({len(newset)} not yet committed), {len(dlist)} folders, commit {head[:12]}')

if __name__ == '__main__':
    main()
