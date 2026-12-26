# -*- coding: utf-8 -*-
"""pedia.py TYPE:keyword ... : print 300 characters of the unit pedia around the keyword (or its start)"""
import os, sys
HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
sys.path.insert(0, os.path.join(HZ, 'tools'))
import build_names_r7 as BN  # noqa
from common import U
text = BN.M.load_gametext()[0]
for a in sys.argv[1:]:
    t, _, k = a.partition(':')
    p = text.get(U[t].get('Civilopedia') or '', '') or ''
    i = p.lower().find(k.lower()) if k else 0
    i = max(0, i - 120)
    print('== %s (%s): %s' % (t, U[t]['_name'], p[i:i + 330].replace('\n', ' ')))
