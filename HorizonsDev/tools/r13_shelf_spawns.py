# -*- coding: utf-8 -*-
"""Round 13 (tools, 2026-12-05; DECISIONS_R13 17): the Woolly Rhinoceros and the Irish Elk may spawn on the Shelf Plain.

    python tools\\r13_shelf_spawns.py write     (re)write DT's merge file from WA's staged spawn rules
    python tools\\r13_shelf_spawns.py check     exit 1 when DT's file is missing or no longer WA's rules + the shelf

WHY A DT FILE: WA (round 8) must not name TERRAIN_HZ_SHELF - a game without DT does not know that Type. DT ships
  staging\\DT\\Modules\\Horizons\\zDepend_Horizons_DT_CIV4SpawnInfos.xml instead: the two WA rules restated WHOLE, with
  TERRAIN_HZ_SHELF added to <TerrainTypes>. It goes in and out with DT.
WHY WHOLE: a later entry with the same Type REPLACES the earlier one (CvXMLLoadUtilitySet.cpp 1650-1656: the new
  entry is kept, copyNonDefaults(old) fills what it left at default) and CvSpawnInfo::copyNonDefaults copies only
  the spawn condition ("not yet implemented", CvInfos.cpp 7498-7512) - a sparse entry would lose the rest.
WHY zDepend_: module files of a folder load in FindFirstFile order (CvXMLLoadUtilitySetMod.cpp 243ff, NTFS = by
  name, case-blind): "zDepend_..." loads after "Horizons_WA_...", so DT's copies win; the pack's other zDepend_ merge
  files use the same rule.
Spawn test (CvGame.cpp 6128-6136): a plot without a feature is valid when its terrain is in <TerrainTypes> - the
  shelf has no feature, so the terrain line is enough.
Keep in step: after any change of WA's spawn rules run "write" again (validate_r13.py R13-SPAWN runs "check").
"""
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(HERE)
WA = os.path.join(HZ, 'staging', 'WA', 'Modules', 'Horizons', 'Horizons_WA_CIV4SpawnInfos.xml')
OUT = os.path.join(HZ, 'staging', 'DT', 'Modules', 'Horizons', 'zDepend_Horizons_DT_CIV4SpawnInfos.xml')
RULES = ('SPAWN_HZ_WOOLLY_RHINOCEROS', 'SPAWN_HZ_IRISH_ELK')
SHELF = 'TERRAIN_HZ_SHELF'


def blank(s):
    return re.sub(r'<!--.*?-->', lambda m: ' ' * len(m.group(0)), s, flags=re.S)


def entries(raw):
    b = blank(raw)
    out = {}
    for m in re.finditer(r'<SpawnInfo>.*?</SpawnInfo>', b, re.S):
        t = re.search(r'<Type>(\w+)</Type>', m.group(0))
        if t:
            out[t.group(1)] = raw[m.start():m.end()]
    return out


def with_shelf(e):
    if '<TerrainTypes>' not in e:
        raise SystemExit('r13_shelf_spawns: a rule without <TerrainTypes> - the shelf line has no place')
    m = re.search(r'(\n(\t+)<TerrainType>[^<]*</TerrainType>)(\s*</TerrainTypes>)', e)
    return e[:m.end(1)] + '\n%s<TerrainType>%s</TerrainType>' % (m.group(2), SHELF) + e[m.end(1):]


def expected():
    raw = io.open(WA, encoding='utf-8', newline='').read().replace('\r\n', '\n')
    ents = entries(raw)
    miss = [r for r in RULES if r not in ents]
    if miss:
        raise SystemExit('r13_shelf_spawns: WA has no %s' % ' '.join(miss))
    head = raw[:raw.index('<SpawnInfos>') + len('<SpawnInfos>')]
    head = re.sub(r'<!--.*?-->', '<!-- Horizons module, batch DT (round 13, decision 17): the Woolly Rhinoceros and the '
                  'Irish Elk of batch WA, restated WHOLE with TERRAIN_HZ_SHELF added (a later entry replaces the earlier '
                  'one; written by tools/r13_shelf_spawns.py from WA\'s staged file - do not edit by hand) -->', head,
                  count=1, flags=re.S)
    body = ''.join('\n\t\t' + with_shelf(ents[r]) for r in RULES)
    return (head + body + '\n\t</SpawnInfos>\n</Civ4SpawnInfos>\n').replace('\n', '\r\n')


def main(argv):
    want = expected()
    if argv[:1] == ['write']:
        os.makedirs(os.path.dirname(OUT), exist_ok=True)
        with open(OUT, 'w', encoding='utf-8', newline='') as f:
            f.write(want)
        print('wrote %s (%d rules + %s)' % (os.path.relpath(OUT, HZ), len(RULES), SHELF))
        return 0
    if argv[:1] == ['check']:
        have = io.open(OUT, encoding='utf-8', newline='').read() if os.path.isfile(OUT) else None
        if have != want:
            print('R13-SPAWN %s is %s - run: python tools\\r13_shelf_spawns.py write'
                  % (os.path.relpath(OUT, HZ), 'missing' if have is None else 'not WA\'s two rules + the shelf any more'))
            return 1
        print('R13-SPAWN %s = WA\'s %s + %s' % (os.path.relpath(OUT, HZ), ' '.join(RULES), SHELF))
        return 0
    print(__doc__)
    return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
