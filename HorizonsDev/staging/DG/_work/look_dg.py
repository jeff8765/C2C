# -*- coding: ascii -*-
"""Read-only look-up of live building entries for batch DG (round 8).

    python look_dg.py REGEX [REGEX ...]        full entries (all files, merges included) of matching Types
    python look_dg.py --replaced TYPE ...       who names TYPE in ReplacementBuildings / ObsoletesToBuilding
Uses the endgame researcher's comment-blanking parser (content/r8/research/r8-res-endgame/inv.py).
"""
import os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, os.path.join(HZ, 'content', 'r8', 'research', 'r8-res-endgame'))
import inv  # noqa: E402


def dump(e, ind=0):
    out = []
    for c in list(e):
        tag = c.tag
        kids = list(c)
        if kids:
            out.append('  ' * ind + '<%s>' % tag)
            out += dump(c, ind + 1)
        else:
            out.append('  ' * ind + '%s = %s' % (tag, (c.text or '').strip()))
    return out


def main():
    args = sys.argv[1:]
    if args and args[0] == '--replaced':
        targets = set(args[1:])
        for ty, e, f in inv.entries('CIV4BuildingInfos.xml', 'BuildingInfo'):
            for path in ('ReplacementBuildings/BuildingType', 'ObsoletesToBuilding'):
                for x in inv.lst(e, path) if '/' in path else [inv.txt(e, path)]:
                    if x in targets:
                        print('%s names %s in %s (%s)' % (ty, x, path, os.path.basename(f)))
        return
    rxs = [re.compile(a) for a in args]
    for ty, e, f in inv.entries('CIV4BuildingInfos.xml', 'BuildingInfo'):
        if any(r.search(ty) for r in rxs):
            print('=' * 20, ty, '|', f.split('Assets')[-1])
            print('\n'.join(dump(e)))


if __name__ == '__main__':
    main()
