# -*- coding: utf-8 -*-
"""usage: python pd_bonus.py BONUS_A BONUS_B ...  -- bonus definition + live providers"""
import sys, re
from pd_lib import *
bfiles = M.files_matching(os.path.join(M.XML, 'Terrain'), 'CIV4BonusInfos.xml', recursive=False)
for d in m.leaves:
    bfiles += M.files_matching(d, '_CIV4BonusInfos.xml')
bon, blog = M.load_infos(bfiles, 'BonusInfo')
prov = collections.defaultdict(list)
for r in rows:
    e = r['e']
    el = e.el('ExtraFreeBonuses')
    if el is not None:
        for c in M.kids(el):
            prov[M.kidtxt(c, 'FreeBonus')].append(r)
    v = e.get('FreeBonus')
    if v and v != 'NONE':
        prov[v].append(r)
def ts(t):
    d = techs.get(t)
    return '%s[%s x%d %s]' % (t, d['en'], d['x'], 'ok' if d['enabled'] else 'DISABLED') if d else str(t)
for b in sys.argv[1:]:
    e = bon.get(b)
    if e is None:
        print(b, 'NOT FOUND'); continue
    print('%s "%s" class=%s reveal=%s trade=%s obsolete=%s src=%s' % (b, eng(e.get('Description')), e.get('BonusClassType'), ts(e.get('TechReveal')), ts(e.get('TechCityTrade')), e.get('TechObsolete'), os.path.basename(e.defined_in)))
    ps = prov.get(b, [])
    print('   providers: %d live of %d' % (sum(1 for r in ps if r['live']), len(ps)))
    for r in ps:
        if r['live']:
            td = techs.get(r['pt'], {})
            print('     %s (%s; %s x%s; cats %s) REQ: %s' % (r['t'].replace('BUILDING_', ''), r['cls'], td.get('en'), r['x'], cat_s(r), reqs(r['e'])[:300]))
