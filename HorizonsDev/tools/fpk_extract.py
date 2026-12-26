# -*- coding: utf-8 -*-
"""Extract files from the mod's FPK archives by (case-insensitive) path substring.

    python fpk_extract.py <out dir> <substring> [<substring> ...]      e.g.  art/static/leaders/alexander
    python fpk_extract.py --list <substring>                            list matching archive paths with sizes

Later archives override earlier ones (C2C0..3, then C2CPatch0), like the game does.
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'art'))
import fpk

MOD = os.path.dirname(os.path.dirname(HERE))
ARCHIVES = [os.path.join(MOD, 'Assets', n) for n in ('C2C0.FPK', 'C2C1.FPK', 'C2C2.FPK', 'C2C3.FPK', 'C2CPatch0.FPK')]


def index():
    idx = {}
    for a in ARCHIVES:
        if os.path.isfile(a):
            for name, (size, off) in fpk.read_index(a).items():
                idx[name] = (a, size, off)
    return idx


def main():
    idx = index()
    if sys.argv[1] == '--list':
        subs = [s.lower().replace('\\', '/') for s in sys.argv[2:]]
        n = 0
        for name in sorted(idx):
            if any(s in name for s in subs):
                print('%10d  %s  [%s]' % (idx[name][1], name, os.path.basename(idx[name][0])))
                n += 1
        print(n, 'files')
        return
    out = sys.argv[1]
    subs = [s.lower().replace('\\', '/') for s in sys.argv[2:]]
    os.makedirs(out, exist_ok=True)
    for name in sorted(idx):
        if any(s in name for s in subs):
            a, size, off = idx[name]
            with open(a, 'rb') as f:
                f.seek(off)
                data = f.read(size)
            p = os.path.join(out, name.replace('/', '__'))
            open(p, 'wb').write(data)
            print('%10d  %s' % (size, p))


if __name__ == '__main__':
    main()
