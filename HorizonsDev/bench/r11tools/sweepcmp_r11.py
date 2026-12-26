# -*- coding: utf-8 -*-
"""sweepcmp_r11.py <stage run dir> <base run dir>      (r11-bench, 2026-11-28)

Compares the column sweeps (r11_sweep.tsv of scenarios\\grandeur_data.py) of the game WITH the round-11 stage and the
game without it (a dry run of the same scenario).  The two grids have different columns (164 vs 181), so only what does
not depend on column numbers is compared, unit by unit:
  - hidden in its birth column (visible in the build list only behind its upgrades: never trainable) - with the stage
    but not without it;
  - never visible with the stage, visible without it;
  - buildings: never visible with the stage, visible without it.
Each such unit / building is a candidate fault of round 11 (a merge edge, a re-home, the new grid).  Last line
"RESULT: n NEW PROBLEMS".
"""
import io, os, sys


def read(d):
    out = {}
    for l in io.open(os.path.join(d, 'r11_sweep.tsv'), encoding='latin-1').read().splitlines()[1:]:
        f = l.split('\t')
        if len(f) < 6:
            continue
        v = lambda s: None if s == 'None' else int(s)
        out[(f[0], f[1])] = (v(f[2]), v(f[3]), v(f[4]), v(f[5]))
    return out


def main():
    s, b = read(sys.argv[1]), read(sys.argv[2])
    probs = []
    hb = lambda r: r[0] is not None and r[1] is not None and r[1] <= r[0]
    for k in sorted(s):
        if k not in b:
            continue
        rs, rb = s[k], b[k]
        if k[0] == 'U':
            if hb(rs) and not hb(rb):
                probs.append('%s hidden in its birth column with the stage (born %s, hidden %s); without: born %s hidden %s' % (k[1], rs[0], rs[1], rb[0], rb[1]))
            if rs[0] is None and rb[0] is not None:
                probs.append('%s never visible with the stage; without: born %s' % (k[1], rb[0]))
        elif k[0] == 'B':
            if rs[0] is None and rb[0] is not None:
                probs.append('building %s never visible with the stage; without: born %s' % (k[1], rb[0]))
    nu = len([k for k in s if k[0] == 'U' and k in b])
    print('compared: %d units, %d buildings present in both sweeps; stage: %d units hidden at birth, base: %d' % (
        nu, len([k for k in s if k[0] == 'B' and k in b]), len([k for k in s if k[0] == 'U' and hb(s[k])]), len([k for k in b if k[0] == 'U' and hb(b[k])])))
    for p in probs:
        print('NEW ' + p)
    print('RESULT: %d NEW PROBLEMS' % len(probs))
    sys.exit(1 if probs else 0)


if __name__ == '__main__':
    main()
