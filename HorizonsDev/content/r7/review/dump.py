# -*- coding: utf-8 -*-
# compact dump of every staged building (dump_all.txt) and of every wonder with its strategy text (dump_wonders.txt)
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r7load import *
NEW, TEXTS = load_staged()
DROP = re.compile(r'(; )?(DCM[^;]*|iDCMAirbombMission=\d+|iPower=\d+)')


def line(r):
    eff = DROP.sub('', r['eff'])
    req = r['req'].replace('MapCategoryTypes=', 'maps=')
    return '%s %s %s "%s" %s c%s cost %s\n   E: %s\n   R: %s' % (
        r['batch'], r['cls'], r['type'].replace('BUILDING_HZ_', ''), r['name'], r['tech'].replace('TECH_', ''),
        COSTCOL.get(r['tech']), r['cost'], eff, req)


with open(os.path.join(OUT, 'dump_all.txt'), 'w', encoding='utf-8') as f:
    for r in NEW:
        f.write(line(r) + '\n')
with open(os.path.join(OUT, 'dump_wonders.txt'), 'w', encoding='utf-8') as f:
    for r in NEW:
        if r['cls'] in ('WW', 'NW'):
            f.write(line(r) + '\n   S: ' + (TEXTS.get(r['strategy_key']) or '(no text)') + '\n')
