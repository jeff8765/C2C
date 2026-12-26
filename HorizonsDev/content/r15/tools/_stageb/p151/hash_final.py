"""sha1 of every file under HZ\\final\\Assets -> <name>.json; with two names, the diff.  python -B hash_final.py take <name> |
diff <a> <b>  (r14-tools, patch 15.1)"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '..'))
FA = os.path.join(HZ, 'final', 'Assets')
if sys.argv[1] == 'take':
    out = {}
    for dp, dns, fns in os.walk(FA):
        for f in fns:
            p = os.path.join(dp, f)
            h = hashlib.sha1()
            with open(p, 'rb') as fh:
                for blk in iter(lambda: fh.read(1 << 20), b''):
                    h.update(blk)
            out[os.path.relpath(p, FA).replace('\\', '/')] = h.hexdigest()
    json.dump(out, open(os.path.join(HERE, sys.argv[2] + '.json'), 'w'), indent=0, sort_keys=True)
    print('%d files' % len(out))
else:
    a = json.load(open(os.path.join(HERE, sys.argv[2] + '.json')))
    b = json.load(open(os.path.join(HERE, sys.argv[3] + '.json')))
    ch = sorted(k for k in a if k in b and a[k] != b[k])
    ad = sorted(k for k in b if k not in a)
    rm = sorted(k for k in a if k not in b)
    for k in ch:
        print('CHANGED', k)
    for k in ad:
        print('ADDED', k)
    for k in rm:
        print('REMOVED', k)
    print('final changed %d, added %d, removed %d (of %d / %d)' % (len(ch), len(ad), len(rm), len(a), len(b)))
