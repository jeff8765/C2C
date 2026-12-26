# -*- coding: utf-8 -*-
"""Core patch of the ground covers that carry roads (2026-12-24): two lists of the WorldBuilder.

    python tools/apply_core_patch_vr.py check  [--root <mod root>]   state (read only); exit 1 when a place is not as expected
    python tools/apply_core_patch_vr.py apply  [--root <mod root>]   apply (idempotent; backup <file>.pre-horizons.bak once)
    python tools/apply_core_patch_vr.py revert [--root <mod root>]   take it out again (a backup equal to the reverted file goes)

The ground covers of Mars, the Moon and Venus have 215 varieties or more each: plain looks and one for every shape of road
(art3d/scenes_v2/hz_ft_venus_roads.py, hz_ft_soft_roads.py); HzWorldwright.py picks the one that a plot needs. The WorldBuilder lists every
variety of every feature: that would be 1,514 rows nobody can use. It shows only the first three of a feature that has 100 or more.
Rules as in the pack's other tools: line ends stay as they are, all files or none, refuses on the mod while the game runs."""
import os, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.dirname(os.path.dirname(HERE))
BAK = '.pre-horizons.bak'
WB = 'Assets/Python/Screens/Worldbuilder/'
NEW = 'xrange([ItemInfo.getNumVarieties(), 3][ItemInfo.getNumVarieties() > 99]):\t# horizons-venusroads: covers of Venus have 215'
EDITS = ((WB + 'WBPlotScreen.py', '\t\t\tfor j in ', 'xrange(ItemInfo.getNumVarieties()):'),
         (WB + 'WorldBuilder.py', '\t\t\t\tfor i in ', 'xrange(ItemInfo.getNumVarieties()):'))


def plan(root):
    """[(relative path, path, bytes now, state, bytes with the patch, bytes without it)]"""
    out = []
    for rel, head, old in EDITS:
        p = os.path.join(root, rel.replace('/', os.sep))
        if not os.path.isfile(p):
            out.append((rel, p, None, 'FILE NOT FOUND', None, None))
            continue
        with open(p, 'rb') as f:
            s = f.read()
        a, b = (head + old).encode('latin-1'), (head + NEW).encode('latin-1')
        if s.count(b) == 1 and s.count(a) == 0:
            st = 'applied'
        elif s.count(a) == 1 and s.count(b) == 0:
            st = 'pending'
        else:
            st = 'NOT AS EXPECTED (the line %r: %d times plain, %d times patched)' % (head.strip() + ' ' + old, s.count(a), s.count(b))
        out.append((rel, p, s, st, s.replace(a, b), s.replace(b, a)))
    return out


def running(root):
    r, m = [os.path.normcase(os.path.abspath(x)) for x in (root, MOD)]
    if not (r == m or r.startswith(m + os.sep)):
        return False
    t = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq Civ4BeyondSword.exe', '/NH'], capture_output=True, text=True, timeout=60).stdout
    return 'civ4beyondsword.exe' in t.lower()


def write(path, data):
    t = path + '.hz-tmp'
    with open(t, 'wb') as f:
        f.write(data)
    if open(t, 'rb').read() != data:
        os.remove(t)
        raise IOError('could not write %s completely' % path)
    os.replace(t, path)


def main(argv):
    a, root = list(argv), MOD
    if '--root' in a:
        i = a.index('--root')
        root = a[i + 1]
        del a[i:i + 2]
    mode = a[0] if a else 'check'
    if mode not in ('check', 'apply', 'revert'):
        print(__doc__)
        return 2
    P = plan(root)
    bad = [(rel, st) for rel, p, s, st, x, y in P if st not in ('applied', 'pending')]
    if mode == 'check' or bad:
        for rel, p, s, st, x, y in P:
            print('    %-60s %s' % (rel, st))
        if bad and mode != 'check':
            print('nothing was changed')
        return 1 if bad else 0
    if running(root):
        print('REFUSED: Civ4BeyondSword.exe is running')
        return 2
    for rel, p, s, st, patched, plain in P:
        new = patched if mode == 'apply' else plain
        if new == s:
            print('%s: nothing to do' % rel)
        else:
            if mode == 'apply' and not os.path.exists(p + BAK):
                shutil.copy2(p, p + BAK)
            write(p, new)
            print('%s: %s' % (rel, 'patched' if mode == 'apply' else 'back to the original line'))
        if mode == 'revert' and os.path.exists(p + BAK) and open(p + BAK, 'rb').read() == plain:
            os.remove(p + BAK)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
