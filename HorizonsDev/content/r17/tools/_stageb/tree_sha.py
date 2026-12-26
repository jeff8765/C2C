"""sha1 of every file under a folder (r16-census, Stage B 2026-12-08). Read only for the folder.

    python -B tree_sha.py take <folder> <out.json>
    python -B tree_sha.py diff <a.json> <b.json> [--list N]      -> changed / added / removed (relative paths, lower case)
"""
import hashlib
import json
import os
import sys


def take(root):
    out = {}
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d != '__pycache__']
        for f in fns:
            p = os.path.join(dp, f)
            h = hashlib.sha1()
            with open(p, 'rb') as fh:
                for blk in iter(lambda: fh.read(1 << 20), b''):
                    h.update(blk)
            out[os.path.relpath(p, root).replace('\\', '/').lower()] = h.hexdigest()
    return out


def diff(a, b, n=40):
    ch = sorted(k for k in a if k in b and a[k] != b[k])
    ad = sorted(k for k in b if k not in a)
    rm = sorted(k for k in a if k not in b)
    for tag, ks in (('CHANGED', ch), ('ADDED', ad), ('REMOVED', rm)):
        for k in ks[:n]:
            print(tag, k)
        if len(ks) > n:
            print('%s ... %d more' % (tag, len(ks) - n))
    print('changed %d, added %d, removed %d (of %d / %d)' % (len(ch), len(ad), len(rm), len(a), len(b)))
    return ch, ad, rm


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['take']:
        d = take(a[1])
        json.dump(d, open(a[2], 'w'), indent=0, sort_keys=True)
        print('%d files -> %s' % (len(d), a[2]))
    elif a[:1] == ['diff']:
        n = int(a[a.index('--list') + 1]) if '--list' in a else 40
        c, ad, r = diff(json.load(open(a[1])), json.load(open(a[2])), n)
        sys.exit(1 if (c or ad or r) else 0)
    else:
        print(__doc__)
