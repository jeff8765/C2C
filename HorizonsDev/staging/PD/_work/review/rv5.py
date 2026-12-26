# -*- coding: utf-8 -*-
import io, os, re, collections
from rv_lib import *
out = io.open(os.path.join(HERE, 'o5.txt'), 'w', encoding='utf-8')
def P(*a): out.write(u' '.join(str(x) for x in a) + u'\n')
def show(t):
    e = buildings.get(t)
    if e is None:
        P('MISSING', t); return
    P('===== %s "%s" live=%s src=%s patched=%s tech=%s' % (t, name_of(e), bld_live(e), os.path.basename(e.defined_in), [os.path.basename(p) for p in e.patched_by], tech_info(e.get('PrereqTech')) if e.get('PrereqTech') else None))
    P(dump(e, skip=('Type','Description')))
for t in ['BUILDING_ASCENSION_GATE', 'BUILDING_SPACE_ELEVATOR']:
    show(t)
    e = buildings.get(t)
    if e is not None:
        for x in e.list('PrereqInCityBuildings') + e.list('PrereqOrBuildings'):
            show(x)
        el = e.el('PrereqAmountBuildings')
        if el is not None:
            for c in M.kids(el):
                show(M.kidtxt(c, 'BuildingType'))
# victory texts
for k in ['TXT_KEY_VICTORY_DYSON_SWARM', 'TXT_KEY_VICTORY_SCIENTIFIC', 'TXT_KEY_VICTORY_TOTAL', 'TXT_KEY_BUILDING_ASCENSION_GATE', 'TXT_KEY_BUILDING_ASCENSION_GATE_STRATEGY', 'TXT_KEY_BUILDING_DYSON_SWARM_COORDINATOR_STRATEGY', 'TXT_KEY_BUILDING_DYSON_SWARM_COORDINATOR_PEDIA', 'TXT_KEY_TECH_KARDASHEV_ASCENSION', 'TXT_KEY_UNIT_ONEILLSETTLER', 'TXT_KEY_CIVIC_GALACTIC_FEDERATION']:
    P(k, '=>', (T.get(k) or '')[:700])
# projects with victory thresholds
import glob
proj, plog, pf = load_kind('GameInfo', 'CIV4ProjectInfo.xml', 'ProjectInfo')
for t, e in proj.items():
    if e.el('VictoryThresholds') is not None or e.get('VictoryPrereq') not in (None,'','NONE'):
        P('PROJECT', t, name_of(e), 'prereq=%s' % e.get('VictoryPrereq'), 'thr=%s' % (flat(e.el('VictoryThresholds')) if e.el('VictoryThresholds') is not None else None), 'tech=%s' % (tech_info(e.get('TechPrereq')) if e.get('TechPrereq') else None))
out.close(); print('ok')
