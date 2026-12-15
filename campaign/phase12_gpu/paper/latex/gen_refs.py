"""gen_refs.py - writes the reference section of the campaign report and refs.bib of the LaTeX paper from the verified
master list refs_master.py (12 December 2026).

Usage: python gen_refs.py refs_master.py REFS_SECTION.md REFS.bib

Each entry of refs_master.py gives the exact title of the version of record (with a LaTeX form where the title holds
mathematics), the publication data, the DOI or arXiv identifier and a status letter saying which record it was checked
against: C Crossref DOI record, A arXiv API, Z Zenodo API, W publisher or journal web page, G GitHub, S standard data not
re-fetched. The Markdown section writes page ranges with 'to' (the house style of the report); refs.bib uses '--'. Titles in
refs.bib are protected with double braces so that the bibliography style keeps their capitalisation."""
import re
import sys

INTRO = ("The list below gives every work cited or consulted during the study, grouped by topic as in the working bibliography "
         "(results/REFERENCES.md). Each entry begins with the label used for it in the text. Titles are those of the version of "
         "record and are copied exactly, with mathematical symbols written in plain text. Each entry ends with a status letter: "
         "C means the record was checked against the Crossref record of its DOI, A against the arXiv API, Z against Zenodo, G "
         "against GitHub, W against the publisher or journal web page, and S means standard bibliographic data not re-fetched. "
         "The list was last checked on 12 December 2026.")
HDR = ("% refs.bib for the mm3x3 paper. Generated from the verified master reference list of 12 December 2026.\n"
       "% Titles are those of the version of record.\n\n")


def rng(p):
    return p.replace('-', ' to ') if p and re.match(r'^[\w:]+-[\w:]+$', p) else p


def md_entry(r):
    parts = [f"[{r['label']}] {r['au']}, {r['title']}"]
    t = r['typ']
    v = ''
    if t == 'article':
        v = (f"{r['journal']} {r.get('volume', '')}" + (f"({r['number'].replace('-', ' and ')})" if r.get('number') else '')
             + f" ({r['year']})" + (f" {rng(r['pages'])}" if r.get('pages') else ''))
    elif t == 'inproceedings':
        if r['key'] == 'biere2020':
            v = f"{r['booktitle']}, {r['series']} {r['volume']}, {r['publisher']} ({r['year']})"
        else:
            v = (r['booktitle'] + (f", {r['series']} {r.get('volume', '')}" if r.get('series') else '')
                 + (f", {r['publisher']}" if r.get('publisher') else '') + f" ({r['year']})"
                 + (f" {rng(r['pages'])}" if r.get('pages') else ''))
    elif t == 'techreport':
        v = f"Tech. Rep. {r['reportno']}, {r['institution']} ({r['year']})"
    elif t == 'book':
        v = f"{r['series']} {r['volume']}, {r['publisher']} ({r['year']})"
    elif t == 'misc':
        if r.get('eprint'):
            v = f"arXiv {r['eprint']} ({r.get('date', r['year'])})"
        elif r.get('doi', '').startswith('10.5281'):
            v = f"{r.get('publisher', 'Zenodo')} ({r.get('date', r['year'])})"
    if v:
        parts.append(v)
    if r.get('doi'):
        parts.append('doi:' + r['doi'])
    if r.get('eprint') and t != 'misc':
        parts.append('arXiv ' + r['eprint'])
    if r.get('extra_md'):
        parts.append(r['extra_md'])
    elif r.get('url') and not r.get('eprint'):
        parts.append(r['url'])
    return ', '.join(parts).rstrip('.') + f". Status {r['st']}."


def bibesc(s):
    rep = {'&': r'\&', '%': r'\%', '_': r'\_', '#': r'\#'}
    return ''.join(rep.get(ch, ch) for ch in s).replace('*', r'{*}')


def bib_entry(r):
    t = r['typ']
    f = {'author': r['bau'], 'title': r.get('tt') or bibesc(r['title'])}
    if t == 'article':
        f['journal'] = r['journal']
    if t == 'inproceedings':
        f['booktitle'] = r['booktitle']
    if t == 'techreport':
        f['institution'] = r['institution']; f['number'] = r['reportno']; f['type'] = 'Technical Report'
    for k in ('series', 'volume', 'publisher'):
        if r.get(k) and t != 'techreport':
            f[k] = r[k]
    if r.get('number') and t != 'techreport':
        f['number'] = r['number'].replace('-', '--')
    if r.get('pages'):
        f['pages'] = r['pages'].replace('-', '--')
    f['year'] = r['year']
    if r.get('doi'):
        f['doi'] = r['doi']
    if r.get('eprint'):
        f['eprint'] = r['eprint']; f['archiveprefix'] = 'arXiv'
        if t == 'misc':
            f['howpublished'] = 'arXiv:' + r['eprint']
    if r.get('url'):
        f['url'] = r['url']
    if t == 'misc' and r.get('doi', '').startswith('10.5281'):
        f['howpublished'] = 'Zenodo'
    if r.get('note'):
        f['note'] = r['note']
    lines = [f"@{t}{{{r['key']},"] + [(f"  title = {{{{{v}}}}}," if k == 'title' else f"  {k} = {{{v}}},")
                                       for k, v in f.items()]
    lines[-1] = lines[-1].rstrip(',')
    return '\n'.join(lines) + '\n}'


def main():
    master, md_out, bib_out = sys.argv[1:4]
    ns = {}
    exec(open(master, encoding='utf-8').read(), ns)
    R = ns['R']
    keys = [r['key'] for r in R]
    if len(set(keys)) != len(keys) or len({r['label'] for r in R}) != len(R):
        raise SystemExit('duplicate key or label')
    out = ['## References', '', INTRO, '']
    cur = None
    for r in R:
        if r['sec'] != cur:
            out += ['### ' + r['sec'], '']
            cur = r['sec']
        out += [md_entry(r), '']
    with open(md_out, 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n'.join(out))
    bib = HDR + '\n\n'.join(bib_entry(r) for r in R) + '\n'
    if any(ord(ch) > 127 for ch in bib):
        raise SystemExit('refs.bib must be ASCII')
    with open(bib_out, 'w', encoding='utf-8', newline='\n') as f:
        f.write(bib)
    print(f'{len(R)} entries')


if __name__ == '__main__':
    main()
