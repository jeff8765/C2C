# -*- coding: utf-8 -*-
"""Dump what the validator knows that batch OT needs: enabled techs, live tag paths for improvements,
builds, units (>= 2 uses) and a few value sets.  Output: dump_techs.txt, dump_paths.txt (same folder)."""
import json, os, sys, io

HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
HERE = os.path.join(HZ, 'staging', 'OT', '_work')
R = json.load(io.open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))

out = io.open(os.path.join(HERE, 'dump_techs.txt'), 'w', encoding='utf-8')
rows = sorted(R['techs'].items(), key=lambda kv: (kv[1].get('x', 0), kv[1].get('y', 0), kv[0]))
cur = None
line = []
for name, t in rows:
    x = t.get('x', 0)
    if x < 110 or x > 140:
        continue
    if x != cur:
        if line:
            out.write(u'x%d: %s\n' % (cur, u'; '.join(line)))
        cur, line = x, []
    line.append(u'%s%s' % (name[5:], u'' if t['enabled'] else u'(OFF)'))
if line:
    out.write(u'x%d: %s\n' % (cur, u'; '.join(line)))
out.close()

out = io.open(os.path.join(HERE, 'dump_paths.txt'), 'w', encoding='utf-8')
for kind in ('ImprovementInfo', 'BuildInfo', 'ImprovementArtInfo', 'UnitArtInfo', 'UnitInfo'):
    k = R['kinds'].get(kind)
    if not k:
        out.write(u'== %s: NOT IN REFS\n' % kind)
        continue
    out.write(u'== %s tag paths (count)\n' % kind)
    items = sorted(k['paths'].items())
    if kind == 'UnitInfo':
        items = [(p, c) for p, c in items if c >= 2]
        out.write(u'  ' + u'; '.join(u'%s=%d' % pc for pc in items) + u'\n')
    else:
        for p, c in items:
            out.write(u'  %5d  %s\n' % (c, p))
    out.write(u'-- %s values: %d\n' % (kind, len(k['values'])))
out.close()
print('written')
