"""Patch 13.1 step 1 (r14-tools, 2026-12-06): live HZ\\staging against an older copy of it - every file added,
removed or with other bytes. Read only.  python -B staging_diff.py <old staging> [--skip-batches LV,LO,...]"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LIVE = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', '..', 'staging'))
OLD = sys.argv[1]
SKIP = set(sys.argv[sys.argv.index('--skip-batches') + 1].split(',')) if '--skip-batches' in sys.argv else set()


def tree(root):
    out = {}
    for b, ds, fs in os.walk(root):
        rel = os.path.relpath(b, root)
        if rel == '.':
            ds[:] = [d for d in ds if d not in SKIP]
        ds[:] = [d for d in ds if d != '__pycache__']
        for f in fs:
            if f.endswith('.pyc'):
                continue
            p = os.path.join(b, f)
            out[os.path.normcase(os.path.relpath(p, root))] = p
    return out


a, b = tree(OLD), tree(LIVE)
sha = lambda p: hashlib.sha1(open(p, 'rb').read()).hexdigest()
added = sorted(k for k in b if k not in a)
removed = sorted(k for k in a if k not in b)
changed = sorted(k for k in a if k in b and os.path.getsize(a[k]) != os.path.getsize(b[k]) or
                 k in a and k in b and sha(a[k]) != sha(b[k]))
print('old %s: %d files; live staging: %d files (batches skipped: %s)' % (OLD, len(a), len(b), ','.join(sorted(SKIP)) or '-'))
for name, ks in (('CHANGED', changed), ('ADDED', added), ('REMOVED', removed)):
    pay = [k for k in ks if os.sep + '_work' + os.sep not in k and not k.endswith('.md')]
    print('%s %d (payload, outside _work and notes: %d)' % (name, len(ks), len(pay)))
    for k in ks:
        print('  %s %s' % ('*' if k in pay else ' ', k))
