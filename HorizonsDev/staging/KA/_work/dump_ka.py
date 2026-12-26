# -*- coding: utf-8 -*-
"""Read-only lookup for batch KA: print every live (and staged) entry of a Type, comments blanked.

    python dump_ka.py TYPE [TYPE ...] [--short]      --short: drop FeatureStructs / long lists
    python dump_ka.py --grep REGEX [--kind UnitInfo]  list Types whose entry text matches
"""
import glob, io, os, re, sys

HZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
MOD = os.path.dirname(HZ)


def blank(s):
    return re.sub(r'<!--.*?-->', lambda m: ' ' * len(m.group(0)), s, flags=re.S)


def files(kinds=None):
    out = []
    for root in (os.path.join(MOD, 'Assets', 'XML'), os.path.join(MOD, 'Assets', 'Modules')):
        for base, dirs, fs in os.walk(root):
            for f in fs:
                if f.lower().endswith('.xml') and 'gametext' not in f.lower():
                    out.append(os.path.join(base, f))
    return out


def entries(path):
    s = blank(io.open(path, encoding='latin-1').read())
    for m in re.finditer(r'<(\w+Info)>\s*<Type>\s*(\w+)\s*</Type>.*?</\1>', s, re.S):
        yield m.group(1), m.group(2), m.group(0)


def main(a):
    short = '--short' in a
    a = [x for x in a if x != '--short']
    if a and a[0] == '--grep':
        rx = re.compile(a[1])
        kind = a[a.index('--kind') + 1] if '--kind' in a else None
        for p in files():
            for k, t, e in entries(p):
                if (kind is None or k == kind) and rx.search(e):
                    print('%s\t%s\t%s' % (k, t, os.path.relpath(p, MOD)))
        return
    want = set(a)
    for p in files():
        s = io.open(p, encoding='latin-1').read()
        if not any(w in s for w in want):
            continue
        for k, t, e in entries(p):
            if t in want:
                if short:
                    e = re.sub(r'<FeatureStructs>.*?</FeatureStructs>', '<FeatureStructs>...</FeatureStructs>', e, flags=re.S)
                    e = re.sub(r'\n\s*\n', '\n', e)
                print('=== %s %s  [%s]' % (k, t, os.path.relpath(p, MOD)))
                print(e)


if __name__ == '__main__':
    main(sys.argv[1:])
