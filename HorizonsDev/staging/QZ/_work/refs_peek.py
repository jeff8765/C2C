# -*- coding: utf-8 -*-
"""refs_peek.py - show the structure of tools/hz_refs.json (keys, one sample per section)."""
import os, json
HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
print(list(R.keys()))
print('techs sample:', list(R['techs'].items())[:2])
print('buildings sample:', list(R['buildings'].items())[:2])
for t in ('UNIT_SUBDUED_WOLF', 'UNIT_SUBDUED_HORSE', 'UNIT_SUBDUED_EMU', 'PROMOTION_SENTRY', 'PROMOTION_COMBAT1', 'UNITCOMBAT_MOUNTED',
          'UNITCOMBAT_SIEGE', 'FEATURE_FOREST', 'FEATURE_JUNGLE', 'FEATURE_SAVANNA', 'IMPROVEMENT_FARM', 'YIELD_FOOD',
          'ADVISOR_CULTURE', 'MAPCATEGORY_EARTH', 'BUILDING_KNIGHTS_STABLE', 'BUILDING_MILITARY_BASE', 'BUILDING_COMMERCIAL_SPACEPORT'):
    print(t, t in R['types'], R['buildings'].get(t))
print('kinds:', list(R['kinds'].keys()))
print('EventInfo values sample:', sorted(R['kinds']['EventInfo']['values'])[:30])
