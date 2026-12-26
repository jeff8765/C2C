"""Fingerprints for Stage B proper (r14-tools, 2026-12-06).

    python -B fp_r14.py take <name>          -> _stageb/fp/<name>.json
    python -B fp_r14.py diff <a> <b> [prefix...]   changed / added / removed paths (optionally only below prefixes)

Roots (relative to HZ): staging, final, art/prod, tools, art (top-level files + modules), content/r7..r13 weave output.
sha1 of every file; the live game (<mod>/Assets, PrivateMaps) as size + mtime only (it is large and must not change).
"""
import hashlib, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
MOD = os.path.dirname(HZ)
OUT = os.path.join(HERE, '_stageb', 'fp')
SHA_ROOTS = ['staging', 'final', 'art/prod', 'tools', 'content/r7/weave', 'content/r8/weave', 'content/r11/weave',
             'content/r12/weave', 'content/r13', 'content/balance', 'backups']
SKIP_DIRS = {'__pycache__', '.packcache'}


def sha(p):
    h = hashlib.sha1()
    with open(p, 'rb') as f:
        for blk in iter(lambda: f.read(1 << 20), b''):
            h.update(blk)
    return h.hexdigest()


def walk(root, fn):
    out = {}
    base = os.path.join(HZ, root) if not os.path.isabs(root) else root
    if os.path.isfile(base):
        return {root: fn(base)}
    for dp, dns, fns in os.walk(base):
        dns[:] = [d for d in dns if d not in SKIP_DIRS]
        for f in fns:
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, HZ if not os.path.isabs(root) else MOD).replace('\\', '/')
            try:
                out[rel] = fn(p)
            except OSError as e:
                out[rel] = 'ERR %s' % e
    return out


def take(name):
    fp = {}
    for r in SHA_ROOTS:
        fp.update(walk(r, sha))
    for f in os.listdir(os.path.join(HZ, 'art')):
        p = os.path.join(HZ, 'art', f)
        if os.path.isfile(p):
            fp['art/' + f] = sha(p)
    for r in ('Assets', 'PrivateMaps'):
        for k, v in walk(os.path.join(MOD, r), lambda p: '%d:%d' % (os.path.getsize(p), int(os.path.getmtime(p)))).items():
            fp['LIVE:' + k] = v
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name + '.json'), 'w', encoding='utf-8') as f:
        json.dump(fp, f, indent=0, sort_keys=True)
    print('%s: %d files' % (name, len(fp)))


def diff(a, b, prefixes):
    A = json.load(open(os.path.join(OUT, a + '.json'), encoding='utf-8'))
    B = json.load(open(os.path.join(OUT, b + '.json'), encoding='utf-8'))
    keep = (lambda k: any(k.startswith(p) for p in prefixes)) if prefixes else (lambda k: True)
    ch = sorted(k for k in A if k in B and A[k] != B[k] and keep(k))
    ad = sorted(k for k in B if k not in A and keep(k))
    rm = sorted(k for k in A if k not in B and keep(k))
    for tag, ks in (('CHANGED', ch), ('ADDED', ad), ('REMOVED', rm)):
        for k in ks:
            print('%s %s' % (tag, k))
    print('summary: %d changed, %d added, %d removed (of %d / %d)' % (len(ch), len(ad), len(rm), len(A), len(B)))


if __name__ == '__main__':
    if sys.argv[1] == 'take':
        take(sys.argv[2])
    else:
        diff(sys.argv[2], sys.argv[3], sys.argv[4:])
