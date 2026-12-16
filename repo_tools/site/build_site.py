#!/usr/bin/env python3
"""Build the documentation website of the mm3x3-sparse-schemes repository from one commit.

Usage: python build_site.py STORE.git COMMIT OUTDIR [SIZES.json]

STORE.git is a git object store (bare or not) that holds COMMIT. Every file of the commit is read from
the store with dulwich, so the site always describes exactly one commit of the repository. The site is
written into OUTDIR as static HTML for GitHub Pages (a .nojekyll file is included). It contains:

  index.html         the question, the scheme R drawn coefficient by coefficient, what is established
  results.html       the results with their conditions, the tables and figures of the paper
  paper.html         the LaTeX paper converted to HTML, with the PDF and its sources
  report/            the campaign report split by section, with the appendices of its long form
  phases.html        the phases in order, each with its report section, folder and documents
  schemes.html       the reference schemes, each re-verified against the 729 Brent equations here
  ledger.html        the hash-chained run ledger, with the chain re-verified here
  docs/              every Markdown document of the repository, rendered
  tables/            every CSV and TSV table of the repository, rendered (long tables truncated)
  code/              every program (up to 256 KB) and every result file in JSON (up to 150 KB), highlighted
  figures.html       every figure (PNG) of the repository
  files/             an index of every file and folder, with links to GitHub
  references.html    the verified reference list
  downloads.html, cite.html, search.html

Large files stored in Git LFS are linked through media.githubusercontent.com. Requires dulwich,
markdown-it-py and mdit-py-plugins; pypdfium2 is used to render the paper's PDF figures to PNG.
"""
import html
import io
import json
import os
import posixpath
import re
import sys
import time
import urllib.parse
from collections import Counter, defaultdict
from fractions import Fraction

from dulwich.object_store import iter_tree_contents
from dulwich.repo import Repo
from markdown_it import MarkdownIt
from mdit_py_plugins.anchors import anchors_plugin
from mdit_py_plugins.dollarmath import dollarmath_plugin
from mdit_py_plugins.footnote import footnote_plugin

REPO = 'sarang-kernel/mm3x3-sparse-schemes'
SITE_TITLE = 'Sparse rank-23 schemes for 3\u00d73 matrix multiplication'
SHORT_TITLE = 'Sparse rank-23 schemes'
REPORT_PATH = 'campaign/phase12_gpu/paper/PAPER.md'
REPORT_LONG = 'campaign/phase12_gpu/paper/PAPER_with_appendices.md'
LATEX_DIR = 'campaign/phase12_gpu/paper/latex/'
LEDGER = 'campaign/phase11_methods/ledger.jsonl'
TABLE_ROWS = 400
E = html.escape


def q(path):
    return urllib.parse.quote(path, safe='/')


class Repo1:
    """One commit of the repository, read from a dulwich object store."""

    def __init__(self, store, commit, sizes_path=None):
        self.repo = Repo(store)
        self.commit = commit
        c = self.repo[commit.encode()]
        self.commit_time = time.strftime('%d %B %Y, %H:%M UTC', time.gmtime(c.commit_time))
        self.ent = {}
        for e in iter_tree_contents(self.repo.object_store, c.tree):
            if e.mode == 0o160000:
                continue
            self.ent[e.path.decode('utf-8')] = e.sha
        self.dirs = defaultdict(lambda: {'dirs': set(), 'files': []})
        for p in self.ent:
            parts = p.split('/')
            for i in range(len(parts)):
                d = '/'.join(parts[:i])
                if i < len(parts) - 1:
                    self.dirs[d]['dirs'].add(parts[i])
                else:
                    self.dirs[d]['files'].append(parts[i])
        self.sizes = {}
        self.sizes_path = sizes_path
        if sizes_path and os.path.exists(sizes_path):
            self.sizes = json.load(open(sizes_path))
        self._lfs = {}

    def data(self, p):
        return self.repo.object_store[self.ent[p]].data

    def text(self, p):
        return self.data(p).decode('utf-8', errors='replace')

    def lfs(self, p):
        if p in self._lfs:
            return self._lfs[p]
        r = None
        if self.size_raw(p) < 400:
            d = self.data(p)
            if d.startswith(b'version https://git-lfs'):
                f = dict(line.split(' ', 1) for line in d.decode().strip().split('\n'))
                r = (f['oid'].split(':', 1)[1], int(f['size']))
        self._lfs[p] = r
        return r

    def size_raw(self, p):
        s = self.ent[p].decode()
        if s not in self.sizes:
            self.sizes[s] = self.repo.object_store[self.ent[p]].raw_length()
        return self.sizes[s]

    def size(self, p):
        lf = self.lfs(p)
        return lf[1] if lf else self.size_raw(p)

    def save_sizes(self):
        if self.sizes_path:
            json.dump(self.sizes, open(self.sizes_path, 'w'))

    def gh_blob(self, p):
        return f'https://github.com/{REPO}/blob/{self.commit}/{q(p)}'

    def gh_tree(self, d):
        return f'https://github.com/{REPO}/tree/{self.commit}/{q(d)}'

    def raw(self, p):
        if self.lfs(p):
            return f'https://media.githubusercontent.com/media/{REPO}/{self.commit}/{q(p)}'
        return f'https://raw.githubusercontent.com/{REPO}/{self.commit}/{q(p)}'


def human(n):
    for u in ('bytes', 'KB', 'MB', 'GB'):
        if n < 1024 or u == 'GB':
            return f'{n:,} bytes' if u == 'bytes' else f'{n:,.1f} {u}'
        n /= 1024.0


def rel(from_page, to_page):
    """Relative URL from one site page to another (both site-root relative)."""
    d = posixpath.dirname(from_page)
    r = posixpath.relpath(to_page, d or '.')
    return r


# ---------------------------------------------------------------------------------------------
# Page template

NAV = [('index.html', 'Overview'), ('results.html', 'Results'), ('paper.html', 'Paper'),
       ('report/index.html', 'Report'), ('phases.html', 'Phases'), ('schemes.html', 'Schemes'),
       ('ledger.html', 'Ledger'), ('docs/index.html', 'Documents'), ('files/index.html', 'Files'),
       ('figures.html', 'Figures'), ('references.html', 'References'), ('downloads.html', 'Downloads'),
       ('search.html', 'Search')]

KATEX = ('<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css">\n'
         '<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js"></script>\n'
         '<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/contrib/auto-render.min.js"></script>\n')


class Site:
    def __init__(self, R, out):
        self.R = R
        self.out = out
        self.pages = []          # (url, title, kind, text snippet) for the search index
        self.written = 0
        self.bytes = 0

    def write(self, url, content, binary=False):
        path = os.path.abspath(os.path.join(self.out, *url.split('/')))
        if os.name == 'nt' and not path.startswith('\\\\?\\'):
            path = '\\\\?\\' + path
        os.makedirs(os.path.dirname(path), exist_ok=True)
        if binary:
            open(path, 'wb').write(content)
            self.bytes += len(content)
        else:
            b = content.encode('utf-8')
            open(path, 'wb').write(b)
            self.bytes += len(b)
        self.written += 1

    def page(self, url, title, body, active=None, math=False, side=None, desc=None, kind='page',
             snippet='', code_css=False):
        root = rel(url, 'index.html')[:-len('index.html')]
        nav = []
        for href, label in NAV:
            cur = ' aria-current="page"' if href == active else ''
            nav.append(f'<a href="{root}{href}"{cur}>{label}</a>')
        side_html = f'<aside class="side" aria-label="Section navigation">{side}</aside>' if side else ''
        layout = 'with-side' if side else 'no-side'
        head_math = KATEX if math else ''
        d = E(desc or 'Record of a computational search for sparse rank-23 schemes for 3x3 matrix '
                       'multiplication: results, certificates, data and failures.')
        doc = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)} | {E(SHORT_TITLE)}</title>
<meta name="description" content="{d}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;0,6..72,600;1,6..72,400&family=Schibsted+Grotesk:wght@400;500;600&display=swap">
<link rel="stylesheet" href="{root}assets/site.css">
{head_math}{f'<link rel="stylesheet" href="{root}assets/code.css">' if code_css else ''}
<script defer src="{root}assets/site.js"></script>
</head>
<body data-root="{root}">
<a class="skip" href="#main">Skip to content</a>
<header class="top">
<div class="top-inner">
<a class="brand" href="{root}index.html">{E(SHORT_TITLE)}<span class="brand-sub"> for 3\u00d73 matrix multiplication</span></a>
<nav class="nav" aria-label="Site">{''.join(nav)}</nav>
</div>
</header>
<div class="frame {layout}">
{side_html}
<main id="main" class="main">
{body}
</main>
</div>
<footer class="foot">
<div class="foot-inner">
<p>Built from commit <a href="https://github.com/{REPO}/tree/{self.R.commit}"><code>{self.R.commit[:12]}</code></a> of <a href="https://github.com/{REPO}">{REPO}</a>, committed {self.R.commit_time}. Code is under the MIT licence; data, text and records are under CC BY 4.0. <a href="{root}cite.html">How to cite</a>.</p>
</div>
</footer>
</body>
</html>
'''
        self.write(url, doc)
        self.pages.append((url, title, kind, snippet[:200]))


# ---------------------------------------------------------------------------------------------
# Markdown rendering with links from cited paths to the site and to GitHub

def make_md():
    md = (MarkdownIt('commonmark', {'html': False, 'typographer': False})
          .enable('table').enable('strikethrough')
          .use(dollarmath_plugin, allow_space=True, allow_digits=False, double_inline=True)
          .use(anchors_plugin, min_level=1, max_level=6, permalink=False)
          .use(footnote_plugin))

    def r_inline(self, tokens, idx, options, env):
        return '<span class="math-i">\\(' + E(tokens[idx].content) + '\\)</span>'

    def r_block(self, tokens, idx, options, env):
        return '<div class="math-d">\\[' + E(tokens[idx].content) + '\\]</div>\n'
    md.add_render_rule('math_inline', r_inline)
    md.add_render_rule('math_inline_double', r_block)
    md.add_render_rule('math_block', r_block)
    md.add_render_rule('math_block_label', r_block)
    return md


class Linker:
    """Turns inline code that names a file or folder of the repository into a link."""

    def __init__(self, R):
        self.R = R
        self.suffix = defaultdict(set)
        for p in R.ent:
            parts = p.split('/')
            for k in range(1, min(4, len(parts)) + 1):
                self.suffix['/'.join(parts[-k:])].add(p)
        self.dirset = set(d for d in R.dirs if d)
        ext = ('.py', '.c', '.cu', '.sh', '.lean', '.sbatch', '.inc', '.h')
        self.code_pages = set(p for p in R.ent if (p.lower().endswith(ext) or ('/results/' in p and p.endswith('.json')))
                              and not R.lfs(p) and R.size(p) <= (150 if p.endswith('.json') else 256) * 1024)

    def resolve(self, t, base_dir):
        t = t.strip().strip('`').replace('\\', '/')
        t = re.sub(r'^\./', '', t).rstrip('.,;:)')
        if not t or ' ' in t or len(t) > 240 or '*' in t:
            return None
        cands = [t, posixpath.normpath(posixpath.join(base_dir, t)) if base_dir else t, 'campaign/' + t]
        for c in cands:
            if c in self.R.ent:
                return ('file', c)
            if c.rstrip('/') in self.dirset:
                return ('dir', c.rstrip('/'))
        if '/' in t or '.' in t:
            s = self.suffix.get(t)
            if s and len(s) == 1:
                return ('file', next(iter(s)))
            if s and base_dir:
                near = [p for p in s if p.startswith(base_dir.split('/')[0] + '/' + (base_dir.split('/')[1] if '/' in base_dir else ''))]
                if len(near) == 1:
                    return ('file', near[0])
        return None

    def href(self, target, from_url):
        kind, p = target
        if kind == 'dir':
            return rel(from_url, f'files/{p}/index.html')
        if p in (REPORT_PATH, REPORT_LONG):
            return rel(from_url, 'report/index.html')
        if p.lower().endswith('.md'):
            return rel(from_url, f'docs/{p}.html')
        if p.lower().endswith(('.csv', '.tsv')):
            return rel(from_url, f'tables/{p}.html')
        if p in self.code_pages:
            return rel(from_url, f'code/{p}.html')
        return self.R.gh_blob(p)

    def fix_links(self, h, base_dir, from_url):
        """Rewrite the relative links and images of a rendered Markdown document to site pages or GitHub."""
        R = self.R

        def target(u):
            path, _, frag = u.partition('#')
            path = urllib.parse.unquote(path)
            if not path:
                return None
            p = posixpath.normpath(posixpath.join(base_dir, path)) if base_dir else posixpath.normpath(path)
            if p in (REPORT_PATH, REPORT_LONG):
                return rel(from_url, 'report/index.html')
            if p in R.ent:
                low = p.lower()
                if low.endswith('.md') and not R.lfs(p):
                    return rel(from_url, f'docs/{p}.html') + ('#' + frag if frag else '')
                if low.endswith(('.png', '.svg', '.jpg', '.jpeg', '.gif')) and not R.lfs(p):
                    return rel(from_url, f'figures/{p}')
                if low.endswith(('.csv', '.tsv')) and not R.lfs(p):
                    return rel(from_url, f'tables/{p}.html')
                if p in self.code_pages:
                    return rel(from_url, f'code/{p}.html')
                return R.gh_blob(p)
            if p.rstrip('/') in self.dirset:
                return rel(from_url, f'files/{p.rstrip("/")}/index.html')
            return None

        def sub(m):
            attr, u = m.group(1), html.unescape(m.group(2))
            if re.match(r'^[a-z][a-z0-9+.-]*:', u, flags=re.I) or u.startswith('#') or u.startswith('//'):
                if u.startswith('{{') or 'artifact:' in u:
                    return f'{attr}="#"'
                return m.group(0)
            t = target(u)
            if t is None:
                return f'{attr}="{E(R.gh_tree(base_dir) if attr == "href" else u)}"'
            return f'{attr}="{E(t)}"'
        def img(m):
            src = html.unescape(m.group(1))
            if re.match(r'^https?:', src) or (not src.startswith('{{') and target(src)):
                return m.group(0)
            alt = re.search(r'alt="([^"]*)"', m.group(0))
            name = alt.group(1) if alt and alt.group(1) else posixpath.basename(src)
            return f'<span class="meta">[image not included in the repository: {name}]</span>'
        h = re.sub(r'<img [^>]*?src="([^"]*)"[^>]*>', img, h)
        return re.sub(r'\b(href|src)="([^"]*)"', sub, h)

    def link_code(self, h, base_dir, from_url):
        def sub(m):
            raw = html.unescape(m.group(1))
            tg = self.resolve(raw, base_dir)
            if not tg:
                return m.group(0)
            return f'<a class="path" href="{self.href(tg, from_url)}"><code>{m.group(1)}</code></a>'
        return re.sub(r'(?<!<pre>)<code>([^<]{1,260})</code>', sub, h)


# ---------------------------------------------------------------------------------------------
# Scheme files: parse, verify against the Brent equations, draw

def parse_scheme(txt):
    lines = [ln.split() for ln in txt.strip().splitlines() if ln.strip()]
    n = int(lines[0][0])
    rows = [[Fraction(x) for x in ln] for ln in lines[1:1 + n]]
    assert len(rows) == n and all(len(r) == 27 for r in rows), 'bad scheme file'
    return rows


def brent_check(rows):
    """Return the convention under which sum_r u_r (x) v_r (x) w_r equals the matrix multiplication
    tensor exactly, or None. u indexes A row-major (a_ij at 3i+j), v indexes B (b_jk at 3j+k); the
    third factor is tried as w_ki at 3k+i (cyclic convention) and as c_ik at 3i+k."""
    for name, widx in (('cyclic: the third factor holds c_ki at position 3k+i', lambda i, k: 3 * k + i),
                       ('direct: the third factor holds c_ik at position 3i+k', lambda i, k: 3 * i + k)):
        ok = True
        for a in range(9):
            for b in range(9):
                for c in range(9):
                    s = sum(r[a] * r[9 + b] * r[18 + c] for r in rows if r[a] and r[9 + b] and r[18 + c])
                    i, j = divmod(a, 3)
                    j2, k = divmod(b, 3)
                    t = 1 if (j == j2 and c == widx(i, k)) else 0
                    if s != t:
                        ok = False
                        break
                if not ok:
                    break
            if not ok:
                break
        if ok:
            return name
    return None


def frac_str(x):
    if x.denominator == 1:
        return str(x.numerator)
    return f'{x.numerator}/{x.denominator}'


def scheme_svg(rows, cell=15, gap=2, block_gap=10, label=True, ident='g', ctrans=True):
    """ctrans: the third factor's position 3p+q names the result entry c_(q+1)(p+1) (cyclic files)."""
    import math

    def lab(blk, pos):
        i, j = divmod(pos, 3)
        if blk == 2 and ctrans:
            i, j = j, i
        return 'abc'[blk], f'{i + 1}{j + 1}'
    n = len(rows)
    left = 34 if label else 4
    topm = 22 if label else 4
    W = left + 27 * (cell + gap) + 2 * block_gap + 4
    H = topm + n * (cell + gap) + 4
    out = [f'<svg class="grid-svg" viewBox="0 0 {W} {H}" role="img" aria-labelledby="{ident}-t" '
           f'xmlns="http://www.w3.org/2000/svg">',
           f'<title id="{ident}-t">Coefficient grid: {n} products by 27 coefficient positions; '
           f'{sum(1 for r in rows for x in r if x)} nonzero coefficients</title>']
    names = ['a', 'b', 'c']
    if label:
        for blk in range(3):
            for pos in range(9):
                lt, ij = lab(blk, pos)
                x = left + (blk * 9 + pos) * (cell + gap) + blk * block_gap + cell / 2
                out.append(f'<text class="gl" x="{x:.1f}" y="{topm - 7}" text-anchor="middle">'
                           f'{lt}<tspan class="sub" dy="2">{ij}</tspan></text>')
    for r, row in enumerate(rows):
        y = topm + r * (cell + gap)
        out.append(f'<g class="prow" data-row="{r + 1}" tabindex="0" aria-label="Product {r + 1}">')
        out.append(f'<rect class="rowhit" x="0" y="{y - 1}" width="{W}" height="{cell + 2}"/>')
        if label:
            out.append(f'<text class="gn" x="{left - 8}" y="{y + cell * 0.72:.1f}" text-anchor="end">{r + 1}</text>')
        for col, v in enumerate(row):
            blk = col // 9
            x = left + col * (cell + gap) + blk * block_gap
            if v == 0:
                out.append(f'<rect class="z" x="{x}" y="{y}" width="{cell}" height="{cell}"/>')
            else:
                k = round(math.log2(abs(v)))
                cls = 'p' if v > 0 else 'm'
                lvl = min(3, abs(k))
                out.append(f'<rect class="{cls} k{lvl}" x="{x}" y="{y}" width="{cell}" height="{cell}">'
                           f'<title>product {r + 1}, {"".join(lab(blk, col % 9))}: {frac_str(v)}</title></rect>')
                if k < 0:
                    out.append(f'<rect class="inv" x="{x + cell * 0.3:.1f}" y="{y + cell * 0.3:.1f}" '
                               f'width="{cell * 0.4:.1f}" height="{cell * 0.4:.1f}"/>')
        out.append('</g>')
    out.append('</svg>')
    return '\n'.join(out)


def product_text(row, convention):
    def lin(vals, letter, idx):
        terms = []
        for pos, v in enumerate(vals):
            if not v:
                continue
            i, j = divmod(pos, 3)
            name = f'{letter}<sub>{i + 1}{j + 1}</sub>'
            if convention and convention.startswith('cyclic') and letter == 'c':
                name = f'c<sub>{j + 1}{i + 1}</sub>'
            mag = abs(v)
            coef = '' if mag == 1 else frac_str(mag) + '\u2009'
            sign = '\u2212' if v < 0 else '+'
            terms.append((sign, coef + name))
        s = ''
        for t, (sign, body) in enumerate(terms):
            if t == 0:
                s += ('\u2212' if sign == '\u2212' else '') + body
            else:
                s += f' {sign} {body}'
        return s
    return lin(row[:9], 'a', 0), lin(row[9:18], 'b', 1), lin(row[18:], 'c', 2)


def c_weights(row, convention):
    """'c13 and c22, with weights 4 and -1/2' for the third factor of a product."""
    names, ws = [], []
    for pos, v in enumerate(row[18:]):
        if not v:
            continue
        i, j = divmod(pos, 3)
        if convention and convention.startswith('cyclic'):
            i, j = j, i
        names.append(f'c<sub>{i + 1}{j + 1}</sub>')
        ws.append(('\u2212' if v < 0 else '') + frac_str(abs(v)))
    if not names:
        return 'no entry'
    if all(w == '1' for w in ws):
        return ', '.join(names[:-1]) + (' and ' if len(names) > 1 else '') + names[-1]
    if len(names) == 1:
        return f'{names[0]}, with weight {ws[0]}'
    return (', '.join(names[:-1]) + ' and ' + names[-1] + ', with weights ' +
            ', '.join(ws[:-1]) + ' and ' + ws[-1])


# ---------------------------------------------------------------------------------------------
# The LaTeX paper as HTML

def brace_arg(s, i):
    while i < len(s) and s[i] in ' \t\r\n':
        i += 1
    if i >= len(s) or s[i] != '{':
        raise ValueError('no brace argument at %d' % i)
    depth = 0
    for k in range(i, len(s)):
        ch = s[k]
        if ch == '{' and (k == 0 or s[k - 1] != '\\'):
            depth += 1
        elif ch == '}' and s[k - 1] != '\\':
            depth -= 1
            if depth == 0:
                return s[i + 1:k], k + 1
    raise ValueError('unbalanced braces')


def opt_arg(s, i):
    if i < len(s) and s[i] == '[':
        k = s.index(']', i)
        return s[i + 1:k], k + 1
    return None, i


def sub_cmd(s, name, fn, nargs=1, opt=False):
    pat = re.compile(r'\\' + name + r'(?![A-Za-z])')
    out, i = [], 0
    while True:
        m = pat.search(s, i)
        if not m:
            out.append(s[i:])
            break
        out.append(s[i:m.start()])
        j = m.end()
        o = None
        if opt:
            o, j = opt_arg(s, j)
        args = []
        for _ in range(nargs):
            a, j = brace_arg(s, j)
            args.append(a)
        out.append(fn(o, *args) if opt else fn(*args))
        i = j
    return ''.join(out)


ACCENTS = {'"a': '\u00e4', '"o': '\u00f6', '"u': '\u00fc', "'e": '\u00e9', '`e': '\u00e8', "'a": '\u00e1',
           '"A': '\u00c4', '"O': '\u00d6', '"U': '\u00dc', "'o": '\u00f3', '^o': '\u00f4', 'c c': '\u00e7'}


class Paper:
    def __init__(self, tex, refs):
        self.refs = {r['key']: r for r in refs}
        self.tex = tex.replace('\r\n', '\n')
        self.labels = {}
        self.cited = []
        self.maths = []
        self.blocks = []

    def number_labels(self, body):
        sec = sub = 0
        cnt = Counter()
        cur = None
        tok = re.compile(r'\\begin\{(table|figure|theorem|proposition|equation)\}|\\(section|subsection)\{|\\label\{([^}]*)\}')
        for m in tok.finditer(body):
            if m.group(1):
                env = m.group(1)
                cnt[env] += 1
                cur = (env, str(cnt[env]))
            elif m.group(2) == 'section':
                sec += 1
                sub = 0
                cur = ('section', str(sec))
            elif m.group(2) == 'subsection':
                sub += 1
                cur = ('section', f'{sec}.{sub}')
            elif m.group(3) and cur:
                self.labels[m.group(3)] = cur[1]

    def cite_names(self, key):
        r = self.refs.get(key)
        if not r:
            return key, ''
        lab = r['label']
        m = re.match(r'(.*)\s(\d{4}[a-z]?)$', lab)
        return (m.group(1), m.group(2)) if m else (lab, '')

    def cite(self, keys, mode):
        parts = []
        for k in [k.strip() for k in keys.split(',')]:
            if k not in self.cited:
                self.cited.append(k)
            n, y = self.cite_names(k)
            a = f'<a href="#ref-{E(k)}">'
            if mode == 't':
                parts.append(f'{a}{E(n)} ({E(y)})</a>')
            else:
                parts.append(f'{a}{E(n)}, {E(y)}</a>')
        if mode == 't':
            return '; '.join(parts)
        if mode == 'alp':
            return '; '.join(parts)
        return '(' + '; '.join(parts) + ')'

    def keep_math(self, content, display, tag=None):
        content = content.strip()
        if tag:
            content += f' \\tag{{{tag}}}'
        self.maths.append((content, display))
        return f'\x00M{len(self.maths) - 1}\x00'

    def block(self, h):
        self.blocks.append(h)
        return f'\n\n\x01B{len(self.blocks) - 1}\x01\n\n'

    def inline(self, s):
        s = E(s, quote=False)
        s = s.replace('\\&amp;', '&amp;')
        s = sub_cmd(s, 'citet', lambda a: self.cite(a, 't'))
        s = sub_cmd(s, 'citep', lambda a: self.cite(a, 'p'))
        s = sub_cmd(s, 'citealp', lambda a: self.cite(a, 'alp'))
        s = sub_cmd(s, 'ref', lambda a: f'<a href="#{E(a)}">{self.labels.get(a, "?")}</a>')
        s = sub_cmd(s, 'emph', lambda a: f'<em>{a}</em>')
        s = sub_cmd(s, 'textit', lambda a: f'<em>{a}</em>')
        s = sub_cmd(s, 'textbf', lambda a: f'<strong>{a}</strong>')
        s = sub_cmd(s, 'texttt', lambda a: f'<code>{a}</code>')
        s = sub_cmd(s, 'url', lambda a: f'<a href="{a}">{a}</a>')
        s = sub_cmd(s, 'label', lambda a: '')
        for k, v in ACCENTS.items():
            s = s.replace('\\' + k, v).replace('{\\' + k + '}', v)
        s = re.sub(r"``(.*?)''", '\u201c\\1\u201d', s, flags=re.S)
        s = s.replace('\\%', '%').replace('\\_', '_').replace('\\#', '#').replace('\\$', '$')
        s = s.replace('\\ldots', '\u2026').replace('\\dots', '\u2026').replace('\\,', '\u2009')
        s = s.replace('\\newline', '<br>').replace('\\\\', '<br>').replace('\\-', '')
        s = s.replace('~', '\u00a0')
        s = re.sub(r'\\(small|centering|raggedright|raggedleft|arraybackslash|noindent)\b\s*', '', s)
        s = s.replace('{', '').replace('}', '')
        return s

    def convert(self):
        tex = self.tex
        pre, body = tex.split('\\begin{document}', 1)
        body = body.split('\\end{document}')[0]
        body = re.sub(r'(?<!\\)%.*', '', body)
        pre = re.sub(r'(?<!\\)%.*', '', pre)
        title = brace_arg(pre, pre.index('\\title') + 6)[0]
        author = brace_arg(pre, pre.index('\\author') + 7)[0]
        date = brace_arg(pre, pre.index('\\date') + 5)[0]
        self.number_labels(body)

        def eqn(m):
            c = m.group(1)
            lab = re.search(r'\\label\{([^}]*)\}', c)
            c = re.sub(r'\\label\{[^}]*\}', '', c)
            tag = self.labels.get(lab.group(1)) if lab else None
            return self.keep_math(c, True, tag or str(len([x for x in self.maths if x[1]]) + 1))
        body = re.sub(r'\\begin\{equation\}(.*?)\\end\{equation\}', eqn, body, flags=re.S)
        body = re.sub(r'\\\[(.*?)\\\]', lambda m: self.keep_math(m.group(1), True), body, flags=re.S)
        body = re.sub(r'(?<!\\)\$(.+?)(?<!\\)\$', lambda m: self.keep_math(m.group(1), False), body, flags=re.S)
        pre_title = title
        title = re.sub(r'(?<!\\)\$(.+?)(?<!\\)\$', lambda m: self.keep_math(m.group(1), False), pre_title, flags=re.S)

        abstract = ''
        m = re.search(r'\\begin\{abstract\}(.*?)\\end\{abstract\}', body, flags=re.S)
        if m:
            abstract = m.group(1)
            body = body[:m.start()] + body[m.end():]
        body = body.replace('\\maketitle', '')

        def table(m):
            t = m.group(1)
            cap, lab = '', None
            i = t.find('\\caption')
            if i >= 0:
                cap, j = brace_arg(t, i + 8)
                lm = re.match(r'\s*\\label\{([^}]*)\}', t[j:])
                lab = lm.group(1) if lm else None
            tm = re.search(r'\\begin\{tabular\}', t)
            spec, j = brace_arg(t, tm.end())
            k = t.index('\\end{tabular}', j)
            inner = t[j:k]
            head_rows, body_rows, seen_mid = [], [], False
            for chunk in re.split(r'\\\\', inner):
                c = chunk
                if '\\midrule' in c:
                    pre_c, post_c = c.split('\\midrule', 1)
                    if pre_c.strip():
                        (body_rows if seen_mid else head_rows).append(pre_c)
                    seen_mid = True
                    c = post_c
                c = re.sub(r'\\(toprule|bottomrule|midrule)', '', c)
                if not c.strip():
                    continue
                (body_rows if seen_mid else head_rows).append(c)
            num = self.labels.get(lab, '')
            h = [f'<figure class="tbl" id="{E(lab or "")}"><figcaption><span class="cap-n">Table {num}.</span> {self.inline(cap)}</figcaption>',
                 '<div class="tbl-scroll"><table class="data">']
            if head_rows:
                h.append('<thead>')
                for r in head_rows:
                    cells = re.split(r'(?<!\\)&', r)
                    h.append('<tr>' + ''.join(f'<th>{self.inline(c.strip())}</th>' for c in cells) + '</tr>')
                h.append('</thead>')
            h.append('<tbody>')
            for r in body_rows:
                cells = re.split(r'(?<!\\)&', r)
                h.append('<tr>' + ''.join(f'<td>{self.inline(c.strip())}</td>' for c in cells) + '</tr>')
            h.append('</tbody></table></div></figure>')
            return self.block('\n'.join(h))
        body = re.sub(r'\\begin\{table\}(?:\[[^\]]*\])?(.*?)\\end\{table\}', table, body, flags=re.S)

        def figure(m):
            t = m.group(1)
            g = re.search(r'\\includegraphics(?:\[[^\]]*\])?\{([^}]*)\}', t)
            src = g.group(1).replace('.pdf', '.png') if g else ''
            i = t.find('\\caption')
            cap, j = brace_arg(t, i + 8)
            lm = re.match(r'\s*\\label\{([^}]*)\}', t[j:])
            lab = lm.group(1) if lm else ''
            num = self.labels.get(lab, '')
            return self.block(f'<figure class="fig" id="{E(lab)}"><img src="paper/{E(src)}" alt="Figure {num}" loading="lazy">'
                              f'<figcaption><span class="cap-n">Figure {num}.</span> {self.inline(cap)}</figcaption></figure>')
        body = re.sub(r'\\begin\{figure\}(?:\[[^\]]*\])?(.*?)\\end\{figure\}', figure, body, flags=re.S)

        def thm(env, name):
            def f(m):
                o = m.group(1)
                t = m.group(2)
                lm = re.match(r'\s*\\label\{([^}]*)\}', t)
                lab = lm.group(1) if lm else ''
                t = t[lm.end():] if lm else t
                num = self.labels.get(lab, '')
                ttl = f' ({self.inline(o)})' if o else ''
                paras = [p for p in re.split(r'\n\s*\n', t.strip()) if p.strip()]
                inner = ''.join(f'<p>{self.inline(p)}</p>' for p in paras)
                inner = inner.replace('<p>', f'<p><span class="thm-n">{name} {num}</span>{ttl}. ', 1)
                return self.block(f'<div class="thm" id="{E(lab)}">{inner}</div>')
            return f
        for env, name in (('theorem', 'Theorem'), ('proposition', 'Proposition'), ('definition', 'Definition')):
            body = re.sub(r'\\begin\{' + env + r'\}(?:\[([^\]]*)\])?(.*?)\\end\{' + env + r'\}', thm(env, name), body, flags=re.S)

        toc = []
        state = {'sec': 0, 'sub': 0}

        def heading(level):
            def f(a):
                return ('\x02' + level + a + '\x02')
            return f
        body = sub_cmd(body, 'section', heading('S'))
        body = sub_cmd(body, 'subsection', heading('U'))
        body = sub_cmd(body, 'paragraph', lambda a: f'\x03{a}\x03')
        out = []

        def emit_heading(m):
            level, text = m.group(1), m.group(2)
            rest = body_after = ''
            return level, text
        parts = re.split(r'\x02([SU])(.*?)\x02\s*(?:\\label\{([^}]*)\})?', body, flags=re.S)
        # parts: text, level, title, label, text, ...
        html_parts = []
        i = 0
        while i < len(parts):
            chunk = parts[i]
            html_parts.append(self.paragraphs(chunk))
            if i + 3 < len(parts) or i + 1 < len(parts):
                if i + 1 < len(parts):
                    level, ttl, lab = parts[i + 1], parts[i + 2], parts[i + 3]
                    if level == 'S':
                        state['sec'] += 1
                        state['sub'] = 0
                        num = str(state['sec'])
                        tag = 'h2'
                    else:
                        state['sub'] += 1
                        num = f"{state['sec']}.{state['sub']}"
                        tag = 'h3'
                    hid = lab or f'sec-{num.replace(".", "-")}'
                    html_parts.append(f'<{tag} id="{E(hid)}"><span class="sec-n">{num}</span> {self.inline(ttl)}</{tag}>')
                    toc.append((tag, hid, num, self.inline(ttl)))
            i += 4
        body_html = '\n'.join(html_parts)
        abstract_html = self.paragraphs(abstract)
        bib = self.bibliography()
        body_html = self.restore(body_html)
        abstract_html = self.restore(abstract_html)
        title_html = self.restore(self.inline(title))
        return dict(title=title_html, author=self.inline(author), date=self.inline(date),
                    abstract=abstract_html, body=body_html, bib=bib, toc=toc)

    def paragraphs(self, chunk):
        out = []
        for p in re.split(r'\n\s*\n', chunk):
            p = p.strip()
            if not p or p.startswith('\\bibliography'):
                continue
            p = re.sub(r'\\bibliographystyle\{[^}]*\}|\\bibliography\{[^}]*\}', '', p).strip()
            if not p:
                continue
            bm = re.fullmatch(r'\x01B(\d+)\x01', p)
            if bm:
                out.append(self.blocks[int(bm.group(1))])
                continue
            pm = re.match(r'\x03(.*?)\x03\s*', p, flags=re.S)
            if pm:
                out.append(f'<p><strong>{self.inline(pm.group(1))}</strong> {self.inline(p[pm.end():])}</p>')
                continue
            out.append(f'<p>{self.inline(p)}</p>')
        return '\n'.join(out)

    def restore(self, h):
        def f(m):
            c, d = self.maths[int(m.group(1))]
            if d:
                return f'<div class="math-d">\\[{E(c)}\\]</div>'
            return f'<span class="math-i">\\({E(c)}\\)</span>'
        h = re.sub(r'\x00M(\d+)\x00', f, h)
        # display maths that ended up inside a paragraph
        h = re.sub(r'<p>\s*(<div class="math-d">.*?</div>)\s*</p>', r'\1', h, flags=re.S)
        return h

    def bibliography(self):
        items = []
        for k in sorted(self.cited, key=lambda k: self.refs.get(k, {}).get('label', k).lower()):
            r = self.refs.get(k)
            if not r:
                items.append(f'<li id="ref-{E(k)}">{E(k)}</li>')
                continue
            items.append(f'<li id="ref-{E(k)}">{ref_html(r)}</li>')
        return '<ol class="bib">' + '\n'.join(items) + '</ol>'


def ref_html(r):
    s = f'{E(r.get("au", ""))}. {E(r.get("year", ""))}. <span class="rt">{E(r.get("title", ""))}</span>.'
    venue = r.get('journal') or r.get('booktitle') or r.get('publisher') or r.get('institution') or ''
    if venue:
        s += f' <em>{E(venue)}</em>'
        if r.get('volume'):
            s += f' {E(r["volume"])}'
            if r.get('number'):
                s += f'({E(r["number"])})'
        if r.get('pages'):
            s += f', {E(r["pages"].replace("--", "-"))}'
        s += '.'
    elif r.get('note'):
        s += f' {E(r["note"])}.'
    if r.get('doi'):
        s += f' <a href="https://doi.org/{E(r["doi"])}">doi:{E(r["doi"])}</a>'
    elif r.get('url'):
        s += f' <a href="{E(r["url"])}">{E(r["url"])}</a>'
    elif r.get('eprint'):
        s += f' arXiv:{E(r["eprint"])}'
    return s


# ---------------------------------------------------------------------------------------------
# Shared rendering helpers

def wrap_tables(h):
    """Put the plain tables of rendered Markdown into horizontally scrolling containers."""
    h = h.replace('<table>', '<div class="tbl-scroll wide"><table class="data md">')
    return h.replace('</table>', '</table></div>')


def number_ids(h):
    """Give numbered headings stable ids: '25.11 Title' -> id sec-25-11."""
    def f(m):
        num = m.group(3).rstrip('.')
        return f'<h{m.group(1)} id="sec-{num.replace(".", "-")}">{m.group(3)}'
    return re.sub(r'<h([1-6]) id="([^"]*)">(\d+(?:\.\d+)*\.?)(?=\s)', f, h)


def appendix_ids(h):
    return re.sub(r'<h([1-6]) id="([^"]*)">Appendix ([A-F])\b', lambda m: f'<h{m.group(1)} id="app-{m.group(3).lower()}">Appendix {m.group(3)}', h)


def link_sections(h, anchor_page, from_url):
    """Link 'Section 25.11', 'Sections 17.8, 18.8 and 19.8' and 'Appendix B' to report pages."""
    num = r'(?:\d+(?:\.\d+)*|[A-F])'
    pat = re.compile(r'\b(Sections?|Appendix|Appendices)(\s+)(' + num + r'(?:(?:,\s*|\s+and\s+|\s+to\s+)' + num + r')*)(?!\s+of\s)(?![\w.]*\.md)')

    def link_one(word, n):
        key = ('app-' + n.lower()) if re.fullmatch('[A-F]', n) else 'sec-' + n.replace('.', '-')
        if word.startswith('Append') != key.startswith('app-'):
            return E(n)
        pg = anchor_page.get(key)
        if not pg:
            return n
        return f'<a class="xref" href="{rel(from_url, pg)}#{key}">{n}</a>'

    def f(m):
        word, sp, nums = m.group(1), m.group(2), m.group(3)
        out = re.sub(num, lambda mm: link_one(word, mm.group(0)), nums)
        return word + sp + out
    parts = re.split(r'(<[^>]+>)', h)
    depth_a = depth_code = 0
    for i, part in enumerate(parts):
        if part.startswith('<'):
            t = part[1:6].lower()
            if t.startswith('a ') or t == 'a>':
                depth_a += 1
            elif t.startswith('/a'):
                depth_a = max(0, depth_a - 1)
            elif t.startswith('code') or t.startswith('pre'):
                depth_code += 1
            elif t.startswith('/code') or t.startswith('/pre'):
                depth_code = max(0, depth_code - 1)
            continue
        if depth_a or depth_code or not part:
            continue
        parts[i] = pat.sub(f, part)
    return ''.join(parts)


def headings_toc(h, levels=('h3',)):
    items = []
    for m in re.finditer(r'<(h[2-4]) id="([^"]+)">(.*?)</\1>', h, flags=re.S):
        if m.group(1) in levels:
            txt = re.sub(r'<[^>]+>', '', m.group(3))
            items.append((m.group(2), txt))
    return items


def first_heading(md_text, fallback):
    m = re.search(r'^#\s+(.+)$', md_text, flags=re.M)
    return re.sub(r'[*_`]', '', m.group(1)).strip() if m else fallback


def plain_excerpt(md_text, words=70):
    for para in re.split(r'\n\s*\n', md_text):
        p = para.strip()
        if not p or p.startswith(('#', '|', '```', '-', '*', '>')) or re.match(r'\d+\.\s', p):
            continue
        p = re.sub(r'`([^`]*)`', r'\1', p)
        p = re.sub(r'\$([^$]*)\$', r'\1', p)
        p = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', p)
        p = re.sub(r'[*_]', '', p)
        w = p.split()
        return ' '.join(w[:words]) + (' \u2026' if len(w) > words else '')
    return ''


def split_h2(text):
    idx = [(m.start(), m.group(1).strip()) for m in re.finditer(r'^## (.+)$', text, flags=re.M)]
    head = text[:idx[0][0]] if idx else text
    secs = []
    for n, (s, h) in enumerate(idx):
        e = idx[n + 1][0] if n + 1 < len(idx) else len(text)
        secs.append((h, text[s:e]))
    return head, secs


def report_slug(h):
    m = re.match(r'(\d+)\.\s', h)
    if m:
        return f's{int(m.group(1)):02d}'
    m = re.match(r'Appendix ([A-F])\.', h)
    if m:
        return 'appendix-' + m.group(1).lower()
    return re.sub(r'[^a-z0-9]+', '-', h.lower()).strip('-')


# ---------------------------------------------------------------------------------------------
# Builders

class Builder:
    def __init__(self, R, out):
        self.R = R
        self.S = Site(R, out)
        self.md = make_md()
        self.L = Linker(R)
        self.anchor_page = {}
        self.stats = {}
        self.paper = None
        self.refs = []

    # -- report ---------------------------------------------------------------------------
    def build_report(self):
        R, S = self.R, self.S
        main = R.text(REPORT_PATH)
        longf = R.text(REPORT_LONG)
        head, secs = split_h2(main)
        _, lsecs = split_h2(longf)
        apps = [(h, t) for h, t in lsecs if h.startswith('Appendix ')]
        pages = []
        for h, t in secs:
            if h == 'Contents':
                continue
            pages.append((report_slug(h), h, t))
        for h, t in apps:
            pages.append((report_slug(h), h, t))
        rendered = {}
        for slug, h, t in pages:
            url = f'report/{slug}.html'
            body = wrap_tables(self.md.render(t))
            body = appendix_ids(number_ids(body))
            for m in re.finditer(r'id="((?:sec|app)-[^"]+)"', body):
                self.anchor_page.setdefault(m.group(1), url)
            rendered[slug] = body
        nav = ['<p class="side-h"><a href="index.html">Campaign report</a></p><ol>']
        for slug, h, t in pages:
            m = re.match(r'(\d+)\.\s+(.*)', h)
            label = (f'<span class="num">{m.group(1)}</span>{E(m.group(2))}' if m else E(h))
            nav.append(f'<li><a href="{slug}.html" data-slug="{slug}">{label}</a></li>')
        nav.append('</ol>')
        nav_html = '\n'.join(nav)
        version = plain_excerpt(head, 200)
        for n, (slug, h, t) in enumerate(pages):
            url = f'report/{slug}.html'
            body = rendered[slug]
            body = self.L.fix_links(body, 'campaign/phase12_gpu/paper', url)
            body = self.L.link_code(body, 'campaign/phase12_gpu/paper', url)
            body = link_sections(body, self.anchor_page, url)
            toc = headings_toc(body)
            toc_html = ''
            if toc:
                toc_html = ('<details class="onpage" open><summary>In this section</summary><ol>' +
                            ''.join(f'<li><a href="#{i}">{E(t_)}</a></li>' for i, t_ in toc) + '</ol></details>')
            prev_ = pages[n - 1] if n > 0 else None
            next_ = pages[n + 1] if n + 1 < len(pages) else None
            pn = '<nav class="pn" aria-label="Previous and next section">'
            pn += f'<a rel="prev" href="{prev_[0]}.html">Previous: {E(prev_[1])}</a>' if prev_ else '<span></span>'
            pn += f'<a rel="next" href="{next_[0]}.html">Next: {E(next_[1])}</a>' if next_ else '<span></span>'
            pn += '</nav>'
            src = REPORT_LONG if slug.startswith('appendix') else REPORT_PATH
            crumbs = (f'<p class="crumbs"><a href="index.html">Campaign report, version 1.4.1</a> / {E(h)}. '
                      f'Source: <a href="{R.gh_blob(src)}">{E(src)}</a></p>')
            side = nav_html.replace(f'data-slug="{slug}"', f'data-slug="{slug}" aria-current="page"')
            S.page(url, h, crumbs + toc_html + body + pn, active='report/index.html', math=True, side=side,
                   kind='report', snippet=plain_excerpt(t, 30))
            for i, t_ in toc:
                S.pages.append((f'{url}#{i}', t_, 'report section', ''))
        # report index
        rows = []
        for slug, h, t in pages:
            sub = headings_toc(rendered[slug])
            words = len(re.findall(r'\w+', t))
            rows.append(f'<li><a href="{slug}.html">{E(h)}</a> <span class="meta">{words:,} words'
                        f'{", " + str(len(sub)) + " subsections" if sub else ""}</span></li>')
        intro = self.md.render(head.split('## Contents')[0])
        intro = re.sub(r'<h1[^>]*>.*?</h1>', '', intro, flags=re.S)
        body = (f'<h1>Campaign report</h1>'
                f'<p class="lede">The full account of the campaign: every experiment with the reason it was tried, '
                f'the way its instrument was checked, its parameters, its result and what the result does and does not show. '
                f'Version 1.4.1, {len(re.findall(chr(92) + "w+", main)):,} words in the main text, with six appendices from the long form.</p>'
                f'{intro}<h2>Sections</h2><ol class="toc-list">{"".join(rows)}</ol>'
                f'<p class="meta">Sources: <a href="{R.gh_blob(REPORT_PATH)}">{REPORT_PATH}</a> and '
                f'<a href="{R.gh_blob(REPORT_LONG)}">{REPORT_LONG}</a>.</p>')
        S.page('report/index.html', 'Campaign report', body, active='report/index.html', math=True,
               side=nav_html, kind='report')
        self.report_pages = pages
        self.stats['report_words'] = len(re.findall(r'\w+', main))

    # -- documents ------------------------------------------------------------------------
    def build_docs(self):
        R, S = self.R, self.S
        skip = {REPORT_PATH, REPORT_LONG}
        docs = sorted(p for p in R.ent if p.lower().endswith('.md') and p not in skip)
        groups = defaultdict(list)
        n = 0
        for p in docs:
            if R.lfs(p):
                continue
            t = R.text(p)
            title = first_heading(t, posixpath.basename(p))
            url = f'docs/{p}.html'
            body = wrap_tables(self.md.render(t))
            body = self.L.fix_links(body, posixpath.dirname(p), url)
            body = self.L.link_code(body, posixpath.dirname(p), url)
            d = posixpath.dirname(p)
            crumb = [f'<a href="{rel(url, "docs/index.html")}">Documents</a>']
            acc = ''
            for part in (d.split('/') if d else []):
                acc = f'{acc}/{part}' if acc else part
                crumb.append(f'<a href="{rel(url, "files/" + acc + "/index.html")}">{E(part)}</a>')
            crumb.append(E(posixpath.basename(p)))
            head = (f'<p class="crumbs">{" / ".join(crumb)}</p>'
                    f'<p class="meta">{human(R.size(p))}. <a href="{R.gh_blob(p)}">View on GitHub</a>, '
                    f'<a href="{R.raw(p)}">raw Markdown</a>.</p>')
            math = ('$' in t)
            S.page(url, title, head + '<article class="doc">' + body + '</article>', active='docs/index.html',
                   math=math, kind='document', snippet=plain_excerpt(t, 30))
            groups[d.split('/')[0] if d else '(top level)'].append((p, title))
            n += 1
        parts = ['<h1>Documents</h1>',
                 f'<p class="lede">Every Markdown document of the repository, {n:,} in all, rendered here: '
                 f'registrations, results, reviews, working notes and the inherited reports of earlier search lanes. '
                 f'The campaign report itself has <a href="../report/index.html">its own section</a>. Paths named in a document '
                 f'link to the file or folder they name.</p>']
        sub = defaultdict(list)
        for top_, items in groups.items():
            for p, t in items:
                d = posixpath.dirname(p)
                sub[d].append((p, t))
        parts.append('<div class="doc-index">')
        for d in sorted(sub):
            parts.append(f'<section><h2 id="d-{E(d.replace("/", "-") or "top")}">{E(d or "(top level)")}</h2><ul class="cols">')
            for p, t in sorted(sub[d]):
                parts.append(f'<li><a href="{q(p)}.html">{E(t)}</a> <span class="meta">{E(posixpath.basename(p))}</span></li>')
            parts.append('</ul></section>')
        parts.append('</div>')
        S.page('docs/index.html', 'Documents', '\n'.join(parts), active='docs/index.html', kind='index')
        self.stats['docs'] = n

    # -- tables ---------------------------------------------------------------------------
    def build_tables(self):
        import csv
        R, S = self.R, self.S
        tabs = sorted(p for p in R.ent if p.lower().endswith(('.csv', '.tsv')))
        listing = []
        for p in tabs:
            if R.lfs(p):
                continue
            url = f'tables/{p}.html'
            t = R.text(p)
            delim = '\t' if p.lower().endswith('.tsv') else ','
            rows = list(csv.reader(io.StringIO(t), delimiter=delim))
            if not rows:
                continue
            hdr, data = rows[0], rows[1:]
            shown = data[:TABLE_ROWS]
            numcol = [all(re.fullmatch(r'-?[\d,.]+(e-?\d+)?', (r[i] if i < len(r) else '') or '0') for r in shown[:50])
                      for i in range(len(hdr))]
            h = ['<div class="tbl-scroll wide"><table class="data"><thead><tr>']
            h += [f'<th class="{"num" if numcol[i] else ""}">{E(c)}</th>' for i, c in enumerate(hdr)]
            h.append('</tr></thead><tbody>')
            for r in shown:
                h.append('<tr>' + ''.join(f'<td class="{"num" if i < len(numcol) and numcol[i] else ""}">{E(c[:400])}</td>'
                                          for i, c in enumerate(r)) + '</tr>')
            h.append('</tbody></table></div>')
            note = (f'Showing the first {len(shown):,} of {len(data):,} rows.' if len(data) > len(shown)
                    else f'{len(data):,} rows.')
            body = (f'<p class="crumbs"><a href="{rel(url, "tables/index.html")}">Tables</a> / '
                    f'<a href="{rel(url, "files/" + posixpath.dirname(p) + "/index.html")}">{E(posixpath.dirname(p))}</a></p>'
                    f'<h1 class="file-h">{E(posixpath.basename(p))}</h1>'
                    f'<p class="meta">{note} {human(R.size(p))}. <a href="{R.gh_blob(p)}">View on GitHub</a>, '
                    f'<a href="{R.raw(p)}">download</a>.</p>' + ''.join(h))
            S.page(url, posixpath.basename(p), body, active='files/index.html', kind='table')
            listing.append((p, len(data), len(hdr)))
        body = ['<h1>Tables</h1>',
                f'<p class="lede">Every CSV and TSV file of the repository, {len(listing)} in all, rendered as a table. '
                f'Tables longer than {TABLE_ROWS} rows show their first {TABLE_ROWS} rows and link to the full file.</p>',
                '<div class="tbl-scroll wide"><table class="data"><thead><tr><th>file</th><th class="num">rows</th>'
                '<th class="num">columns</th></tr></thead><tbody>']
        for p, n, c in listing:
            body.append(f'<tr><td><a href="{q(p)}.html">{E(p)}</a></td><td class="num">{n:,}</td><td class="num">{c}</td></tr>')
        body.append('</tbody></table></div>')
        S.page('tables/index.html', 'Tables', '\n'.join(body), active='files/index.html', kind='index')
        self.stats['tables'] = len(listing)

    # -- figures --------------------------------------------------------------------------
    def build_figures(self):
        R, S = self.R, self.S
        pngs = sorted(p for p in R.ent if p.lower().endswith(('.png', '.svg', '.jpg', '.jpeg', '.gif')))
        groups = defaultdict(list)
        for p in pngs:
            if R.lfs(p):
                continue
            S.write(f'figures/{p}', R.data(p), binary=True)
            groups[posixpath.dirname(p)].append(p)
        body = ['<h1>Figures</h1>',
                f'<p class="lede">Every image of the repository, {sum(len(v) for v in groups.values())} in all, '
                f'grouped by the folder it belongs to. The caption is the file path; the documents of each folder explain the figures.</p>']
        for d in sorted(groups):
            body.append(f'<section class="gal"><h2>{E(d or "(top level)")}</h2>'
                        f'<p class="meta"><a href="files/{q(d)}/index.html">Folder index</a></p><div class="gallery">')
            for p in groups[d]:
                body.append(f'<figure><a href="figures/{q(p)}"><img src="figures/{q(p)}" alt="{E(posixpath.basename(p))}" loading="lazy"></a>'
                            f'<figcaption>{E(posixpath.basename(p))} <a href="{R.gh_blob(p)}">GitHub</a></figcaption></figure>')
            body.append('</div></section>')
        S.page('figures.html', 'Figures', '\n'.join(body), active='figures.html', kind='index')
        self.stats['figures'] = sum(len(v) for v in groups.values())

    # -- programs and result data, highlighted ---------------------------------------------
    CODE_EXT = ('.py', '.c', '.cu', '.sh', '.lean', '.sbatch', '.inc', '.h')

    def build_code(self):
        from pygments import highlight
        from pygments.formatters import HtmlFormatter
        from pygments.lexers import BashLexer, CLexer, JsonLexer, TextLexer, get_lexer_for_filename
        R, S = self.R, self.S
        fmt = HtmlFormatter(cssclass='hl')
        S.write('assets/code.css', fmt.get_style_defs('.hl') + '\n.hl pre { margin: 0; }\n')
        cands = [p for p in R.ent if p.lower().endswith(self.CODE_EXT) and not R.lfs(p) and R.size(p) <= 256 * 1024]
        cands += [p for p in R.ent if '/results/' in p and p.endswith('.json') and not R.lfs(p) and R.size(p) <= 150 * 1024]
        self.code_pages = set()
        for p in sorted(set(cands)):
            t = R.text(p)
            low = p.lower()
            if low.endswith('.json'):
                try:
                    t = json.dumps(json.loads(t), indent=1, ensure_ascii=False)
                except Exception:
                    pass
                lexer = JsonLexer()
            elif low.endswith('.sbatch'):
                lexer = BashLexer()
            elif low.endswith('.inc'):
                lexer = CLexer()
            else:
                try:
                    lexer = get_lexer_for_filename(p)
                except Exception:
                    lexer = TextLexer()
            h = highlight(t, lexer, fmt)
            url = f'code/{p}.html'
            d = posixpath.dirname(p)
            lines = t.count('\n') + 1
            body = (f'<p class="crumbs"><a href="{rel(url, "files/index.html")}">repository</a> / '
                    f'<a href="{rel(url, "files/" + d + "/index.html")}">{E(d)}</a></p>'
                    f'<h1 class="file-h">{E(posixpath.basename(p))}</h1>'
                    f'<p class="meta">{lines:,} lines, {human(R.size(p))}{", shown pretty-printed" if low.endswith(".json") else ""}. '
                    f'<a href="{R.gh_blob(p)}">View on GitHub</a>, <a href="{R.raw(p)}">raw file</a>.</p>'
                    f'<div class="code wide">{h}</div>')
            S.page(url, posixpath.basename(p), body, active='files/index.html', kind='code', code_css=True)
            self.code_pages.add(p)
        self.stats['code_pages'] = len(self.code_pages)

    # -- file browser ---------------------------------------------------------------------
    def build_files(self):
        R, S = self.R, self.S
        tot = defaultdict(lambda: [0, 0])
        for p in R.ent:
            n = R.size(p)
            parts = p.split('/')
            for i in range(len(parts)):
                d = '/'.join(parts[:i])
                tot[d][0] += 1
                tot[d][1] += n
        R.save_sizes()
        rendered_md = {p for p in R.ent if p.lower().endswith('.md')}
        for d, info in R.dirs.items():
            url = f'files/{d}/index.html' if d else 'files/index.html'
            crumb = [f'<a href="{rel(url, "files/index.html")}">repository</a>']
            acc = ''
            for part in (d.split('/') if d else []):
                acc = f'{acc}/{part}' if acc else part
                crumb.append(f'<a href="{rel(url, "files/" + acc + "/index.html")}">{E(part)}</a>')
            rows = []
            for sd in sorted(info['dirs']):
                full = f'{d}/{sd}' if d else sd
                c, n = tot[full]
                rows.append(f'<tr class="dir"><td><a href="{q(sd)}/index.html">{E(sd)}/</a></td><td class="num">{c:,} files</td>'
                            f'<td class="num">{human(n)}</td><td></td><td><a href="{R.gh_tree(full)}">GitHub</a></td></tr>')
            for f in sorted(info['files']):
                p = f'{d}/{f}' if d else f
                lf = R.lfs(p)
                n = R.size(p)
                kind = posixpath.splitext(f)[1].lstrip('.') or 'file'
                links = [f'<a href="{R.gh_blob(p)}">GitHub</a>', f'<a href="{R.raw(p)}">{"download" if lf else "raw"}</a>']
                name = E(f)
                if p in rendered_md and p not in (REPORT_PATH, REPORT_LONG) and not lf:
                    name = f'<a href="{rel(url, "docs/" + p + ".html")}">{E(f)}</a>'
                elif p in (REPORT_PATH, REPORT_LONG):
                    name = f'<a href="{rel(url, "report/index.html")}">{E(f)}</a>'
                elif p.lower().endswith(('.csv', '.tsv')) and not lf:
                    name = f'<a href="{rel(url, "tables/" + p + ".html")}">{E(f)}</a>'
                elif p in getattr(self, 'code_pages', set()):
                    name = f'<a href="{rel(url, "code/" + p + ".html")}">{E(f)}</a>'
                elif p.lower().endswith(('.png', '.svg', '.jpg', '.jpeg', '.gif')) and not lf:
                    name = f'<a href="{rel(url, "figures/" + p)}">{E(f)}</a>'
                else:
                    name = f'<a href="{R.gh_blob(p)}">{E(f)}</a>'
                tag = ' <span class="tag">LFS</span>' if lf else ''
                rows.append(f'<tr><td>{name}{tag}</td><td class="num"></td><td class="num">{human(n)}</td>'
                            f'<td>{E(kind)}</td><td>{" ".join(links)}</td></tr>')
            c, n = tot[d]
            title = d or 'Repository'
            body = (f'<p class="crumbs">{" / ".join(crumb)}</p><h1 class="file-h">{E(title)}</h1>'
                    f'<p class="meta">{c:,} files, {human(n)} in this folder and below. '
                    f'<a href="{R.gh_tree(d)}">Open on GitHub</a>.</p>'
                    '<div class="tbl-scroll wide"><table class="data files"><thead><tr><th>name</th><th class="num">contents</th>'
                    '<th class="num">size</th><th>type</th><th>links</th></tr></thead><tbody>'
                    + '\n'.join(rows) + '</tbody></table></div>')
            if not d:
                body = body.replace('<h1 class="file-h">Repository</h1>',
                                    '<h1>Files</h1><p class="lede">Every file and folder of the repository at this commit. '
                                    'Documents, tables and images open on this site; every other file opens on GitHub, which '
                                    'shows code and data with syntax highlighting. Files marked LFS are stored in Git LFS and '
                                    'download through GitHub\'s media server.</p>')
            S.page(url, title, body, active='files/index.html', kind='folder')
        self.file_list = sorted(R.ent)
        self.stats['files'] = len(R.ent)
        self.stats['repo_bytes'] = tot[''][1]
        self.stats['dirs'] = len(R.dirs)

    # -- schemes --------------------------------------------------------------------------
    SCHEMES = [
        ('r', 'R, support 138', 'campaign/archive_work/mm3x3_campaign_archive/hpc/data/schemes/s138_exact_dyadic.txt',
         'The sparsest scheme known to this work: rank 23, support 138, coefficients plus or minus powers of two from 1/8 to 8. '
         'Its benchmark file is data/schemes/best138_solution.json of the release archive. It was in hand when the work began; '
         'the inherited notes attribute it to a report by C. Sharma and coauthors dated 30 September 2026, a provenance the '
         'report could not resolve, so this work makes no claim to it (report, Sections 1 and 3).'),
        ('a', 'A, support 138', 'artifacts/s138_variantA_exact.txt',
         'Produced by searches of the fifth phase. It has the support pattern of R and the same reduction modulo 3, but is '
         'not equivalent to R over the dyadic rationals (report, Sections 12 and 29).'),
        ('b', 'B, support 138', 'artifacts/s138_variantB_exact.txt',
         'A second file from the fifth phase. A symmetry of the problem carries A onto B, so A and B are one scheme up to '
         'symmetry (report, Sections 12 and 29).'),
        ('smirnov', "Smirnov's scheme, support 139", 'campaign/m45_smirnov/smirnov.txt',
         'The sparsest published rank-23 scheme (Smirnov 2013), with coefficients plus or minus 1.'),
        ('lanea', 'Lane A scheme, support 139', 'campaign/archive_work/mm3x3_campaign_archive/hpc/data/schemes/laneA_139.txt',
         'A support-139 scheme from an earlier search lane; the inherited file smirnov139_solution.json holds this scheme, not Smirnov\'s (ERRATA.md).'),
        ('c235e', 'Class c235e, support 139', 'campaign/archive_work/mm3x3_campaign_archive/hpc/data/schemes/new139b_eq_HKS_i41w163c235e.txt',
         'A support-139 scheme equivalent to a scheme of the collection of Heule, Kauers and Seidl (2021).'),
        ('classd', 'Class D, support 139', 'campaign/archive_work/mm3x3_campaign_archive/hpc/data/schemes/new139_classD_flip_of_hks_10a4b4dj4n.txt',
         'A support-139 scheme reached by a flip from a scheme of that collection; one of the four support-139 classes.'),
        ('laderman', 'Laderman\'s scheme, support 153', 'campaign/archive_work/mm3x3_campaign_archive/hpc/data/schemes/laderman.txt',
         'The rank-23 scheme of Laderman (1976), the baseline of the public benchmark.'),
    ]

    def build_schemes(self):
        R, S = self.R, self.S
        secs = []
        summary = []
        data_for_js = {}
        self.scheme_rows = {}
        for key, name, path, desc in self.SCHEMES:
            if path not in R.ent:
                continue
            rows = parse_scheme(R.text(path))
            conv = brent_check(rows)
            sup = sum(1 for r in rows for x in r if x)
            per = [sum(1 for x in r if x) for r in rows]
            coefs = sorted(set(abs(x) for r in rows for x in r if x))
            self.scheme_rows[key] = (rows, conv)
            ctrans = bool(conv and conv.startswith('cyclic'))
            svg = scheme_svg(rows, ident=f'g-{key}', ctrans=ctrans, cell=12)
            prod = []
            for i, r in enumerate(rows):
                a, b, _ = product_text(r, conv)
                prod.append(f'<tr><td class="num">{i + 1}</td><td>({a})</td><td>({b})</td><td>{c_weights(r, conv)}</td><td class="num">{per[i]}</td></tr>')
            ver = (f'All 729 Brent equations hold exactly over the rationals ({E(conv)}); checked when this site was built.'
                   if conv else 'The Brent equations do NOT hold for this file under either convention.')
            secs.append(f'''<section class="scheme" id="{key}">
<h2>{E(name)}</h2>
<p>{E(desc)}</p>
<p class="meta">File <a href="{R.gh_blob(path)}">{E(path)}</a>. Rank {len(rows)}, support {sup}. Absolute values of the coefficients: {", ".join(frac_str(x) for x in coefs)}. {ver}</p>
<div class="grid-wrap wide">{svg}</div>
<details><summary>The {len(rows)} products of this scheme</summary>
<p class="meta">Product t multiplies a linear form in the entries of A by a linear form in the entries of B; the last column lists the entries of C = AB to which the product is added, with its coefficient.</p>
<div class="tbl-scroll wide"><table class="data prods"><thead><tr><th class="num">t</th><th>form in A</th><th>form in B</th><th>added to</th><th class="num">nonzeros</th></tr></thead><tbody>{"".join(prod)}</tbody></table></div>
</details>
</section>''')
            summary.append(f'<tr><td><a href="#{key}">{E(name)}</a></td><td class="num">{len(rows)}</td><td class="num">{sup}</td>'
                           f'<td>{", ".join(frac_str(x) for x in coefs)}</td><td>{"exact" if conv else "fails"}</td></tr>')
        body = ('<h1>Schemes</h1><p class="lede">The reference schemes of the campaign, each read from its file in the repository '
                'and checked against all 729 Brent equations with exact rational arithmetic while this site was built. Each grid '
                'has one row per product and one column per coefficient position: nine for the entries of A, nine for B and nine for the '
                'entries of the product C. A filled cell is a nonzero coefficient; teal is positive and red negative, a lighter cell is a '
                'larger power of two, and a hollow centre marks a reciprocal.</p>'
                '<div class="tbl-scroll"><table class="data"><thead><tr><th>scheme</th><th class="num">rank</th><th class="num">support</th>'
                '<th>coefficient magnitudes</th><th>Brent equations</th></tr></thead><tbody>' + ''.join(summary) +
                '</tbody></table></div>' + ''.join(secs) +
                f'<p class="meta">Further scheme files: the 89 written-out classes of the rational family of support-138 schemes are in '
                f'<a href="files/campaign/phase10_search/index.html">phase10_search</a> and '
                f'<a href="files/campaign/phase11_methods/index.html">phase11_methods</a>; the class lists are '
                f'<a href="{R.gh_blob("artifacts/s138_89_classes.json")}">artifacts/s138_89_classes.json</a>.</p>')
        S.page('schemes.html', 'Schemes', body, active='schemes.html', kind='page')

    # -- ledger ---------------------------------------------------------------------------
    def build_ledger(self):
        import hashlib
        R, S = self.R, self.S
        lines = R.text(LEDGER).split('\n')
        lines = [ln for ln in lines if ln.strip()]
        ents = [json.loads(ln) for ln in lines]
        good = sum(1 for i in range(1, len(lines)) if ents[i].get('prev') == hashlib.sha256(lines[i - 1].encode()).hexdigest())
        chain_ok = (good == len(lines) - 1 and ents[0].get('prev') == 'genesis')
        head_hash = hashlib.sha256(lines[-1].encode()).hexdigest()
        rows = []
        for e in ents:
            files = e.get('files') or []
            fl = ' '.join(f'<a href="{R.gh_blob(f)}">{E(posixpath.basename(f))}</a>' if f in R.ent else E(posixpath.basename(f))
                          for f in files[:6])
            if len(files) > 6:
                fl += f' and {len(files) - 6} more'
            alg = e.get('algorithm') or e.get('method_id') or ''
            outcome = str(e.get('outcome', ''))
            full = E(json.dumps(e, indent=1, ensure_ascii=False))
            ell = '\u2026'
            a_more = ell if len(alg) > 300 else ''
            o_more = ell if len(outcome) > 300 else ''
            rows.append(f'<tr data-q="{E((json.dumps(e, ensure_ascii=False)).lower()[:3000])}"><td class="num">{e.get("entry")}</td>'
                        f'<td>{E(str(e.get("added", ""))[:10])}</td><td>{E(str(e.get("track", "")))}</td>'
                        f'<td>{E(str(e.get("method_id", "")))}<details><summary>entry</summary><pre>{full}</pre></details></td>'
                        f'<td>{E(alg[:300])}{a_more}</td><td>{E(outcome[:300])}{o_more}</td>'
                        f'<td>{fl}</td></tr>')
        chain = (f'The chain was verified while this site was built: each of the {len(lines) - 1} links equals the SHA-256 digest '
                 f'of the previous line, and the first entry starts from "genesis". The digest of the last line is <code>{head_hash}</code>.'
                 if chain_ok else f'Chain check: {good} of {len(lines) - 1} links verified.')
        body = (f'<h1>Run ledger</h1><p class="lede">From Phase 9 on, every run, registration, result and correction was appended to '
                f'one ledger, {len(ents)} entries in all, each carrying the SHA-256 digest of the line before it, so that no entry can '
                f'be changed or removed without breaking the chain. {chain}</p>'
                f'<p class="meta">Source: <a href="{R.gh_blob(LEDGER)}">{LEDGER}</a>. The report describes the ledger in Section 15.</p>'
                '<p><label class="filter">Filter entries <input id="ledger-filter" type="search" placeholder="for example P21, cegar, correction" '
                'autocomplete="off"></label> <span id="ledger-count" class="meta"></span></p>'
                '<div class="tbl-scroll wide"><table class="data ledger" id="ledger"><thead><tr><th class="num">entry</th><th>added</th>'
                '<th>track</th><th>method</th><th>algorithm or subject</th><th>outcome</th><th>files</th></tr></thead><tbody>'
                + '\n'.join(rows) + '</tbody></table></div>')
        S.page('ledger.html', 'Run ledger', body, active='ledger.html', kind='page')
        self.stats['ledger'] = len(ents)
        self.stats['ledger_ok'] = chain_ok

    # -- phases ---------------------------------------------------------------------------
    def build_phases(self):
        R, S = self.R, self.S
        main = R.text(REPORT_PATH)
        _, secs = split_h2(main)
        camp_dirs = sorted(R.dirs['campaign']['dirs']) if 'campaign' in R.dirs else []
        items = []
        for h, t in secs:
            m = re.match(r'(\d+)\.\s+(.*)', h)
            if not m:
                continue
            n = int(m.group(1))
            if n < 3 or n > 25:
                continue
            nums = [int(x) for x in re.findall(r'Phases?\s+(\d+)(?:\s+and\s+(\d+))?', m.group(2))[0] if x] if 'Phase' in m.group(2) else []
            folders = []
            for k in nums:
                folders += [d for d in camp_dirs if re.fullmatch(rf'phase{k}(_.*)?', d)]
            if n == 3:
                folders = []
            body_text = t.split('\n', 1)[1] if '\n' in t else t
            exc = plain_excerpt(body_text, 90)
            ndocs = sum(1 for p in R.ent if p.endswith('.md') and any(p.startswith(f'campaign/{f}/') for f in folders))
            fl = ', '.join(f'<a href="files/campaign/{q(f)}/index.html">{E(f)}</a>' for f in folders if f'campaign/{f}' in R.dirs)
            fl = fl or ', '.join(f'<a href="files/{q(f)}/index.html">{E(f)}</a>' for f in folders if f in R.dirs)
            items.append(f'<li class="phase" id="p{n}"><h2><a href="report/{report_slug(h)}.html">{E(h.split(". ", 1)[1])}</a></h2>'
                         f'<p>{E(exc)}</p><p class="meta">Report Section {n}. '
                         + (f'Folders: {fl}. ' if fl else '') + (f'{ndocs} documents. ' if ndocs else '') + '</p></li>')
        body = ('<h1>Phases</h1><p class="lede">The campaign ran from 4 October to 12 December 2026: Phases 1 to 11 on one 8-core '
                'desktop computer and Phases 12 to 21 on a shared node with a GPU. From the thirteenth phase on, every phase was '
                'registered before it ran, with its question, start, budget, controls and the statement it would issue, and reviewed '
                'by three reviewers. Each entry below opens the report section of the phase; the folders hold its programs, logs and results.</p>'
                '<ol class="timeline">' + '\n'.join(items) + '</ol>')
        S.page('phases.html', 'Phases', body, active='phases.html', kind='page')

    # -- references -----------------------------------------------------------------------
    def load_refs(self):
        ns = {}
        exec(compile(self.R.text(LATEX_DIR + 'refs_master.py'), 'refs_master.py', 'exec'), ns)
        self.refs = ns['R']

    def build_references(self):
        S = self.S
        legend = {'C': 'Crossref record of the DOI', 'A': 'arXiv API', 'Z': 'Zenodo API', 'W': 'publisher or journal web page',
                  'G': 'GitHub', 'S': 'standard data, not re-fetched'}
        groups = defaultdict(list)
        order = []
        for r in self.refs:
            if r['sec'] not in groups:
                order.append(r['sec'])
            groups[r['sec']].append(r)
        body = [f'<h1>References</h1><p class="lede">The {len(self.refs)} works cited by the campaign report. Every entry was '
                'checked against the record named by its status letter, and every title is the title of the version of record.</p>',
                '<p class="meta">Status letters: ' + '; '.join(f'{k}, {v}' for k, v in legend.items()) + '.</p>']
        for sec in order:
            body.append(f'<h2>{E(sec)}</h2><ol class="bib">')
            for r in sorted(groups[sec], key=lambda r: r['label'].lower()):
                body.append(f'<li id="{E(r["key"])}"><span class="ref-label">{E(r["label"])}</span> {ref_html(r)} '
                            f'<span class="st" title="{E(legend.get(r.get("st", ""), ""))}">{E(r.get("st", ""))}</span></li>')
            body.append('</ol>')
        body.append(f'<p class="meta">Source: <a href="{self.R.gh_blob(LATEX_DIR + "refs_master.py")}">{LATEX_DIR}refs_master.py</a>, '
                    f'from which both the reference section of the report and the bibliography of the paper are generated.</p>')
        S.page('references.html', 'References', '\n'.join(body), active='references.html', kind='page')

    # -- paper ----------------------------------------------------------------------------
    def build_paper(self):
        R, S = self.R, self.S
        P = Paper(R.text(LATEX_DIR + 'main.tex'), self.refs)
        d = P.convert()
        self.paper = P
        self.paper_d = d
        try:
            import pypdfium2 as pdfium
            for p in R.ent:
                if p.startswith(LATEX_DIR + 'figures/') and p.endswith('.pdf'):
                    doc = pdfium.PdfDocument(io.BytesIO(R.data(p)))
                    img = doc[0].render(scale=3.2).to_pil()
                    buf = io.BytesIO()
                    img.save(buf, format='PNG', optimize=True)
                    S.write('paper/figures/' + posixpath.basename(p).replace('.pdf', '.png'), buf.getvalue(), binary=True)
        except Exception as ex:
            print('figure render failed:', ex)
        S.write('paper/main.pdf', R.data(LATEX_DIR + 'main.pdf'), binary=True)
        toc = ''.join(f'<li class="{t}"><a href="#{E(i)}">{n} {txt}</a></li>' for t, i, n, txt in d['toc'])
        review = LATEX_DIR + 'review/REVIEW_latex.md'
        body = (f'<header class="paper-head"><h1>{d["title"]}</h1><p class="byline">{d["author"]}, {d["date"]}</p>'
                f'<p class="meta"><a href="paper/main.pdf">PDF</a> ({human(R.size(LATEX_DIR + "main.pdf"))}). '
                f'Sources: <a href="{R.gh_blob(LATEX_DIR + "main.tex")}">main.tex</a>, <a href="{R.gh_blob(LATEX_DIR + "refs.bib")}">refs.bib</a>, '
                f'<a href="files/{q(LATEX_DIR.rstrip("/"))}/index.html">the LaTeX folder</a>. '
                + (f'<a href="docs/{q(review)}.html">Review record</a>. ' if review in R.ent else '') +
                'This page is converted from the LaTeX source; the PDF is the reference version.</p></header>'
                f'<section class="abstract"><h2>Abstract</h2>{d["abstract"]}</section>'
                f'<details class="onpage"><summary>Contents</summary><ol class="paper-toc">{toc}</ol></details>'
                f'<article class="paper">{d["body"]}<h2 id="references">References</h2>{d["bib"]}</article>')
        S.page('paper.html', 'Paper', body, active='paper.html', math=True, kind='page', snippet='The short paper')

    def paper_block(self, label):
        h = self.paper_d['body']
        m = re.search(r'<(figure|div) class="(?:tbl|fig|thm)" id="' + re.escape(label) + r'">.*?</\1>', h, flags=re.S)
        return m.group(0) if m else ''

    # -- results --------------------------------------------------------------------------
    def build_results(self):
        R, S = self.R, self.S
        labels = re.findall(r'<figure class="tbl" id="([^"]+)"', self.paper_d['body'])
        tb = {lab: self.paper_block(lab) for lab in labels}
        figs = re.findall(r'<figure class="fig" id="([^"]+)"', self.paper_d['body'])
        fb = {lab: self.paper_block(lab) for lab in figs}
        thm = self.paper_block('thm:flip')

        def T(lab):
            return tb.get(lab, '')
        claims = [
            ('No scheme of support at most 137 differs from R in five or fewer of its 23 products.',
             'Schemes valid modulo 3, or modulo 5: rational schemes whose coefficients are units at that prime.',
             'Every four-product and five-product rebuild of R decided at each prime (8,855 and 33,649 subsets), with the Kruskal '
             'pre-filter settling most instances without a solver call; a sample of 103 UNSAT answers was certified with DRAT proofs, '
             '102 verified and one timed out.'),
            ("No scheme of support at most 138 differs from Smirnov's support-139 scheme in five or fewer products.",
             'Schemes valid modulo 3.', 'Exhaustive rebuilds of all subsets of at most five products.'),
            ('No scheme of rank at most 23 and support at most 137 keeps the supports of any 18 of the 23 products of R.',
             'Every field.', "One SAT solver's UNSAT answers and integer certificates for the refuted support patterns; a second "
             'solver re-solved a sample.'),
            ('None keeps exactly the supports of the other 17 products of R when any six products are freed.',
             'Every field; all 50,601 orbit representatives of freed sextuples.',
             'Stated in tiers of evidence: the 1,233 sets that the last phase closed with cores have LRAT proofs verified by an '
             'independent checker; the UNSAT answers rest on one solver with an audited sample; two classes of earlier closures carry flags.'),
            ('No flip path through 3-primitive rank-23 schemes takes R below support 138.',
             'Paths of flips through 3-primitive schemes over the 3-local integers; a second theorem covers short excursions through rank 24.',
             'Theorems with written proofs, reviewed but not machine-checked, whose instances rest on exact enumerations.'),
            ('R is an isolated minimum of the support under change of basis.',
             'Its image modulo 3: among all 5616\u00b3 frames of PGL\u2083(F\u2083)\u00b3, support 138 occurs only at the 24\u00b3 = 13,824 monomial ones.',
             'Exhaustive scan.'),
            ("The support-138 schemes on R's pattern form a one-parameter rational family with infinitely many inequivalent members.",
             'Over the rationals, up to rescaling and diagonal changes of basis.', 'Exact computation; 89 classes written out and verified.'),
            ('Every rank-23 scheme has support at least 87.', 'Every field.', 'An elementary written argument, not machine-checked.'),
            ('No scheme of rank 22 has integer coefficients.', 'The integers.', 'The 2026 theorem that the rank over F\u2082 is 23 (Tomar 2026).'),
        ]
        rows = ''.join(f'<tr><td>{E(a)}</td><td>{E(b)}</td><td>{E(c)}</td></tr>' for a, b, c in claims)
        body = f'''<h1>Results</h1>
<p class="lede">No rank-23 scheme with support 137 or less was found, and no scheme of rank 22. The best scheme in hand, R, has
support 138. What the campaign established are certificates: statements that exclude a sparser scheme from a stated region,
each under stated conditions. This page collects them; the <a href="paper.html">paper</a> states them in full and the
<a href="report/index.html">report</a> gives every experiment behind them.</p>
<h2 id="established">What holds, and under which conditions</h2>
<div class="tbl-scroll wide"><table class="data claims"><thead><tr><th>statement</th><th>holds for</th><th>evidence</th></tr></thead>
<tbody>{rows}</tbody></table></div>
<h2 id="open">What remains open</h2>
<p>Whether a rank-23 scheme with support 137 exists. A scheme of support 137, if one exists, differs from R in more than five
products whenever its coefficients are units at 3 or at 5, and, in the tiered form of the six-product result and with its flags, changes in R's coordinates
the supports of at least seven of R's products. Rank 22 remains
open over F<sub>3</sub>, over the rationals and over the complex numbers. The computations that remain open are listed with their
cost in <a href="report/s27.html">report Section 27</a>.</p>
<h2 id="local">Certificates modulo a prime</h2>
{fb.get('fig:filter', '')}
{''.join(T(lab) for lab in labels if lab not in ('tab:bounds', 'tab:pattern', 'tab:sixtiers'))}
<h2 id="field">Statements over every field</h2>
{T('tab:pattern')}
<h2 id="six">The six-product rebuild of R</h2>
<p>All 50,601 orbit representatives of freed sextuples of R were decided with no solution of support at most 137, 47,268 as
UNSAT (no admissible support pattern) and 3,333 as ALL_REFUTED (every admissible pattern refuted). The evidence differs between
strata and is stated in three tiers; the table gives it by group of strata and <a href="report/s25.html">report Section 25</a>
gives every count.</p>
{fb.get('fig:strata', '')}
{T('tab:sixtiers')}
<h2 id="flips">Flip paths modulo a prime</h2>
{thm}
<p>Proof and scope: <a href="paper.html#thm:flip">paper, Section 4</a>, and <a href="report/s22.html">report Sections 22 and 23</a>.</p>
<h2 id="bounds">Lower bounds on the rank</h2>
{T('tab:bounds')}
'''
        S.page('results.html', 'Results', body, active='results.html', math=True, kind='page',
               snippet='Certificates and their conditions')

    # -- index ----------------------------------------------------------------------------
    def build_index(self):
        R, S = self.R, self.S
        rows, conv = self.scheme_rows['r']
        svg = scheme_svg(rows, ident='hero', ctrans=bool(conv and conv.startswith('cyclic')), cell=16)
        readout = {}
        for i, r in enumerate(rows):
            a, b, _ = product_text(r, conv)
            nz = sum(1 for x in r if x)
            readout[str(i + 1)] = (f'<span class="ro-n">Product {i + 1}</span> ({a})\u2009\u00d7\u2009({b}), '
                                   f'added to {c_weights(r, conv)}. {nz} nonzero coefficients.')
        st = self.stats
        glance = [
            ('Phases', '21, from 4 October to 12 December 2026'),
            ('Report', f'{st.get("report_words", 0):,} words in 29 sections, with six appendices'),
            ('Run ledger', f'{st.get("ledger", 0)} hash-chained entries, chain verified when this site was built'
                           if st.get('ledger_ok') else f'{st.get("ledger", 0)} entries'),
            ('Repository', f'{st.get("files", 0):,} files in {st.get("dirs", 0):,} folders, {human(st.get("repo_bytes", 0))}'),
            ('Documents', f'{st.get("docs", 0):,} Markdown documents, {st.get("tables", 0)} tables and {st.get("figures", 0)} figures'),
            ('References', f'{len(self.refs)} works, each checked against its record'),
        ]
        g = ''.join(f'<tr><th scope="row">{E(a)}</th><td>{E(b)}</td></tr>' for a, b in glance)
        body = f'''<section class="hero">
<h1>Can 3\u00d73 matrices be multiplied with 23 products and only 137 nonzero coefficients?</h1>
<p class="lede">A rank-23 scheme multiplies two 3\u00d73 matrices with 23 products of linear forms. Its support is the number
of nonzero coefficients it uses. The sparsest scheme found in this work, R, has support 138: each filled cell below is one of its
coefficients. A twenty-one-phase search for a scheme with 137 found none, and proved where such a scheme cannot be.</p>
<figure class="grid-wrap wide hero-grid">
{svg}
<figcaption>Scheme R, one row per product. Columns: the nine entries of A, of B, and of C = AB. Teal is a positive coefficient,
red a negative one; lighter cells are larger powers of two (2, 4, 8), and a hollow centre marks a reciprocal (1/2, 1/4, 1/8).
Select a row to read its product.</figcaption>
<p class="readout" id="readout" aria-live="polite">Select a row of the grid to read the product it encodes.</p>
</figure>
<script type="application/json" id="hero-data">{json.dumps(readout)}</script>
</section>
<section class="intro-cols">
<div>
<h2>What was found</h2>
<p>No rank-23 scheme with support 137 or less, and no scheme of rank 22. Rank 22 is impossible for schemes with integer
coefficients, because the rank over the two-element field is 23 (Tomar 2026). The campaign's positive results are certificates:
no scheme of support 137 that is valid modulo 3 or modulo 5 differs from R in five or fewer products; over every field, on one
SAT solver's answers and integer certificates, none keeps the supports of 18 of R's products; and no flip path through
3-primitive schemes over the 3-local integers takes R below 138.
<a href="results.html">All results with their conditions</a>.</p>
</div>
<div>
<h2>Where to read</h2>
<p>The <a href="paper.html">paper</a> states the results in 14 pages. The <a href="report/index.html">campaign report</a> describes
every experiment, its controls and its failures. The <a href="phases.html">phases</a> page follows the work in order, the
<a href="ledger.html">ledger</a> records every registered run, and the <a href="files/index.html">file index</a> reaches every
program, log and data file.</p>
</div>
</section>
<h2>At a glance</h2>
<div class="tbl-scroll"><table class="data glance"><tbody>{g}</tbody></table></div>
<h2>Using the data</h2>
<p>Every scheme file is exact over the rationals and can be checked against the 729 Brent equations with any computer algebra
system; the <a href="schemes.html">schemes</a> page shows the reference schemes, verified when this site was built. The
<a href="downloads.html">downloads</a> page links the release archive, the paper and its sources. Code is under the MIT licence;
data, text and records are under CC BY 4.0 (<a href="cite.html">how to cite</a>).</p>
'''
        S.page('index.html', SITE_TITLE, body, active='index.html', kind='page',
               desc='Sparse rank-23 schemes for 3x3 matrix multiplication: the scheme of support 138, certificates that '
                    'exclude support 137 in stated regions, and the full record of a 21-phase search.')

    # -- downloads, citation, search ------------------------------------------------------
    def build_downloads(self):
        R, S = self.R, self.S
        arc = 'artifacts/mm3x3_sparse_schemes_release.tgz'
        items = []

        def item(p, what):
            if p not in R.ent:
                return
            items.append(f'<tr><td><a href="{R.raw(p)}">{E(posixpath.basename(p))}</a></td><td>{E(what)}</td>'
                         f'<td class="num">{human(R.size(p))}</td><td><a href="{R.gh_blob(p)}">{E(p)}</a></td></tr>')
        item(arc, 'Release archive 1.4.1: the record of all 21 phases in the layout described by its README (Git LFS)')
        item(LATEX_DIR + 'main.pdf', 'The paper (PDF)')
        item(LATEX_DIR + 'main.tex', 'The paper (LaTeX source)')
        item(LATEX_DIR + 'refs.bib', 'Bibliography of the paper')
        item(REPORT_PATH, 'Campaign report, version 1.4.1 (Markdown)')
        item(REPORT_LONG, 'Campaign report with Appendices A to F (Markdown)')
        item('ERRATA.md', 'Corrections made after each release')
        item('CHANGELOG.md', 'Dated history of the work')
        item(LEDGER, 'The hash-chained run ledger (JSON lines)')
        for key, name, path, _ in self.SCHEMES:
            item(path, f'Scheme file: {name}')
        item('artifacts/s138_89_classes.json', 'The 89 written-out classes of the support-138 family')
        item('CITATION.cff', 'Citation metadata')
        item('LICENSE', 'MIT licence (code)')
        item('LICENSE-DATA.md', 'CC BY 4.0 licence (data, text and records)')
        body = ('<h1>Downloads</h1><p class="lede">The main files of the record. Every link points to the commit this site was built '
                'from, so the files match what the site describes.</p>'
                '<div class="tbl-scroll wide"><table class="data"><thead><tr><th>file</th><th>contents</th><th class="num">size</th>'
                '<th>path in the repository</th></tr></thead><tbody>' + ''.join(items) + '</tbody></table></div>'
                '<h2>The whole repository</h2><p>The repository stores its large files (proofs, archives and arrays, about '
                '3.2 GB in all) in Git LFS. To clone it with them:</p>'
                f'<pre><code>git lfs install\ngit clone https://github.com/{REPO}.git</code></pre>'
                '<p>To clone without the large files and fetch them later, set <code>GIT_LFS_SKIP_SMUDGE=1</code> for the clone and '
                'run <code>git lfs pull</code> when needed.</p>')
        S.page('downloads.html', 'Downloads', body, active='downloads.html', kind='page')

    def build_cite(self):
        R, S = self.R, self.S
        cff = R.text('CITATION.cff') if 'CITATION.cff' in R.ent else ''
        ver = re.search(r'^version:\s*"?([^"\n]+)"?', cff, flags=re.M)
        ver = ver.group(1) if ver else ''
        bib = ('@misc{vehale2026mm3x3,\n  author = {Vehale, Sarang},\n'
               '  title = {Searching for sparser rank-23 schemes for 3x3 matrix multiplication: a record of methods, certificates and failures},\n'
               f'  year = {{2026}},\n  version = {{{ver}}},\n  howpublished = {{\\url{{https://github.com/{REPO}}}}}\n}}\n\n'
               '@misc{vehale2026sparse,\n  author = {Vehale, Sarang},\n'
               '  title = {Sparse rank-23 schemes for $3\\times 3$ matrix multiplication: certificates around a scheme of support 138},\n'
               f'  year = {{2026}},\n  note = {{Paper in the repository, campaign/phase12_gpu/paper/latex/main.pdf}},\n'
               f'  howpublished = {{\\url{{https://github.com/{REPO}}}}}\n}}')
        body = ('<h1>How to cite</h1><p class="lede">Cite the record, and the paper where its results are used. The citation file '
                'of the repository is reproduced below; BibTeX entries follow.</p>'
                f'<h2>CITATION.cff</h2><pre><code>{E(cff)}</code></pre><h2>BibTeX</h2><pre><code>{E(bib)}</code></pre>'
                '<h2>Licences</h2><p>Code is released under the MIT licence (<a href="' + R.gh_blob('LICENSE') + '">LICENSE</a>). '
                'Data, text and records are released under the Creative Commons Attribution 4.0 licence (<a href="'
                + R.gh_blob('LICENSE-DATA.md') + '">LICENSE-DATA.md</a>), which also names the third-party material that keeps '
                'its own terms. The attribution of scheme R is unresolved, and the record makes no claim to it.</p>')
        S.page('cite.html', 'How to cite', body, active=None, kind='page')

    def build_search(self):
        S = self.S
        pages = [[t, u, k] for (u, t, k, _) in S.pages if k != 'none']
        files = getattr(self, 'file_list', [])
        idx = {'blob': f'https://github.com/{REPO}/blob/{self.R.commit}/', 'pages': pages, 'files': files}
        S.write('assets/search.json', json.dumps(idx, ensure_ascii=False, separators=(',', ':')))
        n_idx = len(pages) + len(files)
        body = ('<h1>Search</h1><p class="lede">Search the titles of every page and section of this site and the path of every '
                f'file of the repository, {n_idx:,} entries in all. Words are matched in any order.</p>'
                '<p><label class="filter">Search <input id="site-search" type="search" autocomplete="off" '
                'placeholder="for example strata, Kruskal, ledger.jsonl, Phase 17"></label></p>'
                '<p id="search-count" class="meta" aria-live="polite"></p><ol id="search-results" class="search-results"></ol>')
        S.page('search.html', 'Search', body, active='search.html', kind='page')

    def build_404(self):
        body = ('<h1>Page not found</h1><p>This address is not part of the site. The <a href="search.html">search</a> page finds '
                'pages and files by name, and the <a href="files/index.html">file index</a> lists every file of the repository.</p>')
        self.S.page('404.html', 'Page not found', body, kind='none')


def write_assets(S, assets_dir):
    for name in ('site.css', 'site.js'):
        S.write('assets/' + name, open(os.path.join(assets_dir, name), encoding='utf-8').read())
    S.write('.nojekyll', '')


def main(argv):
    store, commit, out = argv[1], argv[2], argv[3]
    sizes = argv[4] if len(argv) > 4 else None
    t0 = time.time()
    R = Repo1(store, commit, sizes)
    B = Builder(R, out)
    write_assets(B.S, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets'))
    B.load_refs()
    steps = [B.build_report, B.build_docs, B.build_tables, B.build_figures, B.build_code, B.build_files, B.build_schemes,
             B.build_ledger, B.build_phases, B.build_references, B.build_paper, B.build_results, B.build_downloads,
             B.build_cite, B.build_index, B.build_404, B.build_search]
    for st in steps:
        t1 = time.time()
        st()
        print(f'{st.__name__}: {time.time() - t1:.1f} s, {B.S.written} files, {B.S.bytes / 1e6:.1f} MB', flush=True)
    R.save_sizes()
    summary = dict(commit=commit, files_written=B.S.written, bytes=B.S.bytes, seconds=round(time.time() - t0, 1), **B.stats)
    json.dump(summary, open(os.path.join(out, 'assets', 'build.json'), 'w'), indent=1)
    print(json.dumps(summary))


if __name__ == '__main__':
    main(sys.argv)
