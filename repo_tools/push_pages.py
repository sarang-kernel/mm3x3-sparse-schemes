"""Publish a built site folder as the gh-pages branch of the hosted repository (no git executable needed).

Usage: python push_pages.py SITE_DIR "commit message" [--dry]
Every file of SITE_DIR becomes a blob of one tree; the commit's parent is the hosted gh-pages head when this
store has it, otherwise the commit is a root commit. Reads the token from GITHUB_TOKEN.
"""
import json
import os
import sys
import time

from dulwich.client import get_transport_and_path
from dulwich.index import commit_tree
from dulwich.objects import Blob, Commit
from dulwich.repo import Repo

BASE = os.path.abspath(os.path.dirname(__file__))
URL = 'https://github.com/sarang-kernel/mm3x3-sparse-schemes.git'
REF = b'refs/heads/gh-pages'
NAME = b'mm3x3 project <mm3x3-project@localhost>'


def main():
    site, msg = sys.argv[1], sys.argv[2]
    dry = '--dry' in sys.argv
    repo = Repo(os.path.join(BASE, 'repo.git'))
    store = repo.object_store
    tok = os.environ.get('GITHUB_TOKEN')
    client, path = get_transport_and_path(URL, username='x-access-token', password=tok)
    remote = client.get_refs(path)
    remote = getattr(remote, 'refs', remote)
    parent = remote.get(REF)
    objs, entries, total = [], [], 0
    seen = set()
    site_abs = os.path.abspath(site)
    if os.name == 'nt':
        site_abs = '\\\\?\\' + site_abs
    for dp, dn, fn in os.walk(site_abs):
        for f in fn:
            full = os.path.join(dp, f)
            rel = full[len(site_abs):].lstrip('\\/').replace(os.sep, '/')
            data = open(full, 'rb').read()
            if len(data) > 95 * 2 ** 20:
                sys.exit('file too large for GitHub: %s' % rel)
            b = Blob.from_string(data)
            total += len(data)
            if b.id not in seen and b.id not in store:
                objs.append((b, None))
                seen.add(b.id)
            entries.append((rel.encode('utf-8'), b.id, 0o100644))
    if objs:
        store.add_objects(objs)
    tree = commit_tree(store, entries)
    c = Commit()
    c.tree = tree
    c.parents = [parent] if (parent and parent in store) else []
    c.author = c.committer = NAME
    c.author_time = c.commit_time = int(time.time())
    c.author_timezone = c.commit_timezone = 0
    c.encoding = b'UTF-8'
    c.message = msg.encode('utf-8')
    store.add_object(c)
    out = dict(commit=c.id.decode(), parent=parent.decode() if parent else None, files=len(entries), bytes=total,
               new_blobs=len(objs))
    if dry:
        print(json.dumps(dict(out, dry=True)))
        return

    def upd(refs):
        new = dict(refs)
        new[REF] = c.id
        return new
    res = client.send_pack(path, upd, generate_pack_data=repo.generate_pack_data)
    status = getattr(res, 'ref_status', None) or {}
    if status.get(REF) is not None:
        sys.exit('ref update refused: %s' % status.get(REF))
    json.dump(out, open(os.path.join(BASE, 'pages_last.json'), 'w'), indent=1)
    print(json.dumps(out))


if __name__ == '__main__':
    main()
