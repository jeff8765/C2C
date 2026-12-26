# -*- coding: ascii -*-
"""sha256 of every file under HZ\\staging (r12-tools, 2026-12-01: proof that an assembly leaves staging byte-identical).

    python stagefp.py take <out.json>
    python stagefp.py diff <a.json> <b.json>      -> "staging rounds 1-11: added a, removed r, changed c; round 12: ..."
                                                     exit 0 when nothing differs at all
"""
import hashlib, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.dirname(os.path.dirname(HERE))
STG = os.path.join(S, 'staging')
sys.path.insert(0, os.path.dirname(HERE))
import hz_r12  # noqa: E402
R12 = set(hz_r12.act_batches('I')) | set(hz_r12.act_batches('II')) | set(hz_r12.act_batches('III'))


def take(out):
    m = {}
    for d, _, fs in os.walk(STG):
        for f in fs:
            p = os.path.join(d, f)
            m[os.path.relpath(p, STG).replace('\\', '/')] = hashlib.sha256(open(p, 'rb').read()).hexdigest()
    json.dump(m, open(out, 'w'), indent=0, sort_keys=True)
    print('%d files hashed -> %s' % (len(m), out))


def diff(a, b):
    A, B = json.load(open(a)), json.load(open(b))
    res = {}
    for k in set(A) | set(B):
        grp = 'round 12' if k.split('/')[0] in R12 else 'rounds 1-11'
        r = res.setdefault(grp, {'added': [], 'removed': [], 'changed': []})
        if k not in A:
            r['added'].append(k)
        elif k not in B:
            r['removed'].append(k)
        elif A[k] != B[k]:
            r['changed'].append(k)
    bad = 0
    for grp in ('rounds 1-11', 'round 12'):
        r = res.get(grp, {'added': [], 'removed': [], 'changed': []})
        for kind in ('added', 'removed', 'changed'):
            for k in sorted(r[kind])[:10]:
                print('  %s %s' % (kind, k))
        n = sum(len(v) for v in r.values())
        bad += n
        print('staging %s: added %d, removed %d, changed %d' % (grp, len(r['added']), len(r['removed']), len(r['changed'])))
    return 1 if bad else 0


if __name__ == '__main__':
    if sys.argv[1] == 'take':
        take(sys.argv[2])
    else:
        sys.exit(diff(sys.argv[2], sys.argv[3]))
