# -*- coding: utf-8 -*-
import io, os, re, collections
from rv_lib import *
out = io.open(os.path.join(HERE, 'o6.txt'), 'w', encoding='utf-8')
def P(*a): out.write(u' '.join(str(x) for x in a) + u'\n')
proj, plog, pf = load_kind('GameInfo', 'CIV4ProjectInfo.xml', 'ProjectInfo')
P('project files:', [os.path.basename(f) for f in pf])
for t, e in proj.items():
    P('===== %s "%s" tech=%s' % (t, name_of(e), tech_info(e.get('TechPrereq')) if e.get('TechPrereq') else None))
    P(dump(e, skip=('Type','Description')))
for k in ['TXT_KEY_PROJECT_SS_ENGINE_PEDIA','TXT_KEY_VICTORY_SPACE_RACE','TXT_KEY_PROJECT_APOLLO_PROGRAM_PEDIA', 'TXT_KEY_PROJECT_SS_COCKPIT_PEDIA', 'TXT_KEY_PROJECT_SS_STASIS_CHAMBER_PEDIA']:
    P(k, '=>', (T.get(k) or '')[:500])
# civics: hurry with gold availability
P('\ncivics allowing HURRY_GOLD:')
for c, e in civics.items():
    el = e.el('Hurrys')
    if el is not None and 'HURRY_GOLD' in flat(el):
        P('   ', c, name_of(e), e.get('CivicOptionType'), e.get('TechPrereq'))
# hurry modifiers on civics/buildings
P('\nbuildings/civics with hurry modifiers:')
for c, e in civics.items():
    for tg in ('iHurryCostModifier','iHurryInflationModifier','iHurryModifier'):
        if e.get(tg) not in (None,'','0'):
            P('   civic', c, tg, e.get(tg))
n=0
for t, e in buildings.items():
    for tg in ('iHurryModifier','iGlobalHurryModifier'):
        if e.get(tg) not in (None,'','0') and bld_live(e):
            P('   bld', t, tg, e.get(tg), e.list('MapCategoryTypes')[:2])
# all WW counts possible in SOLAR_SYSTEM cities
P('\nlive World Wonders buildable in SOLAR_SYSTEM cities:')
for t, e in buildings.items():
    if bld_live(e) and e.get('iMaxGlobalInstances') == '1' and (not e.list('MapCategoryTypes') or 'MAPCATEGORY_SOLAR_SYSTEM' in e.list('MapCategoryTypes')):
        P('   ', t, name_of(e), tech_info(e.get('PrereqTech')), 'noLimit=%s' % e.get('bNoLimit'), 'culture=%s' % (flat(e.el('CommerceChanges')) if e.el('CommerceChanges') is not None else None))
P('\nculture sources in deep-space cities: live SOLAR_SYSTEM REG buildings with culture (CommerceChanges[2]>0) or ObsoleteSafeCommerce:')
for t, e in buildings.items():
    if bld_live(e) and 'MAPCATEGORY_SOLAR_SYSTEM' in e.list('MapCategoryTypes') and e.get('iMaxGlobalInstances') != '1':
        el = e.el('CommerceChanges')
        if el is not None:
            v = [M.txt(c) for c in M.kids(el)]
            if len(v) > 2 and v[2] not in ('0','',None):
                P('   ', t, v)
out.close(); print('ok')
