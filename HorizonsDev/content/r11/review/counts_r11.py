"""Round 11 integration: what the round holds as staged now (read-only counts over the registry batches' NEW entries;
zDepend merge entries are counted apart).  python content\\r11\\review\\counts_r11.py"""
import csv
import glob
import io
import os
import re

HZ = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
R11 = os.path.join(HZ, 'content', 'r11')
codes = [l.split('\t')[0] for l in io.open(os.path.join(R11, 'BATCHES_R11.tsv'), encoding='utf-8').read().splitlines()[1:]
         if l.strip()]


def blocks(kind, files):
    out = []
    for p in files:
        s = re.sub(r'<!--.*?-->', '', io.open(p, encoding='utf-8', errors='replace').read(), flags=re.S)
        out += re.findall(r'<%s>(.*?)</%s>' % (kind, kind), s, re.S)
    return out


def files(suffix, merge=False):
    out = []
    for b in codes:
        pat = ('zDepend_Horizons_%s_CIV4%s.xml' if merge else 'Horizons_%s_CIV4%s.xml') % (b, suffix)
        out += glob.glob(os.path.join(HZ, 'staging', b, 'Modules', 'Horizons', pat))
    return out


def tag(b, t):
    m = re.search(r'<%s>(.*?)</%s>' % (t, t), b, re.S)
    return m.group(1).strip() if m else ''


plan = [r for r in csv.DictReader(io.open(os.path.join(R11, 'TECH_PLAN_R11.tsv'), encoding='utf-8'), delimiter='\t')
        if (r.get('round') or '').strip() == '11']
print('technologies (round 11, TECH_PLAN_R11.tsv): %d' % len(plan))
eras = {}
for r in plan:
    eras[r['era']] = eras.get(r['era'], 0) + 1
print('  by era: ' + ', '.join('%s %d' % kv for kv in sorted(eras.items(), key=lambda kv: -kv[1])))

B = blocks('BuildingInfo', files('BuildingInfos'))
cls = {}
for b in B:
    cats = re.findall(r'<MapCategoryType>(\w+)</MapCategoryType>', b)
    space = bool(cats) and 'MAPCATEGORY_EARTH' not in cats and 'MAPCATEGORY_AQUATIC' not in cats and 'MAPCATEGORY_SUBTERRANEAN' not in cats
    if tag(b, 'FoundsCorporation') not in ('', 'NONE'):
        k = 'corporation headquarters'
    elif tag(b, 'iMaxGlobalInstances') == '1':
        k = 'World Wonders'
    elif 'CAPSTONE' in tag(b, 'Type'):
        k = 'capstones (National Wonders)'
    elif tag(b, 'iMaxPlayerInstances') == '1':
        k = 'other National Wonders'
    elif tag(b, 'iCost') == '-1':
        k = 'iCost -1 (event / great-person) buildings'
    else:
        k = 'ordinary buildings'
    cls[(k, space)] = cls.get((k, space), 0) + 1
print('buildings: %d' % len(B))
for (k, sp), n in sorted(cls.items()):
    print('  %-42s %s %d' % (k, 'space' if sp else 'Earth', n))
U = blocks('UnitInfo', files('UnitInfos'))
print('units: %d' % len(U))
P = blocks('PromotionInfo', files('PromotionInfos'))
print('promotions: %d (traditions %d)' % (len(P), len([p for p in P if 'TRADITION' in tag(p, 'Type')])))
C = blocks('CivicInfo', files('CivicInfos'))
cat = {}
for c in C:
    cat[tag(c, 'CivicOptionType')] = cat.get(tag(c, 'CivicOptionType'), 0) + 1
print('civics: %d, new categories %d' % (len(C), len(blocks('CivicOptionInfo', files('CivicOptionInfos')))))
print('  by category: ' + ', '.join('%s %d' % (k.replace('CIVICOPTION_', ''), n) for k, n in sorted(cat.items())))
ev = blocks('EventTriggerInfo', files('EventTriggerInfos'))
st = [e for e in ev if 'hzGrandeurStoryTurn' in e]
print('event triggers: %d (stories paced by LG: %d)' % (len(ev), len(st)))
print('projects: %d' % len(blocks('ProjectInfo', files('ProjectInfo'))))
print('corporations: %d' % len(blocks('CorporationInfo', files('CorporationInfo'))))
print('map resources: %d' % len(blocks('BonusInfo', files('BonusInfos'))))
print('improvements: %d, builds %d' % (len(blocks('ImprovementInfo', files('ImprovementInfos'))), len(blocks('BuildInfo', files('BuildInfos')))))
mb = blocks('BuildingInfo', files('BuildingInfos', True))
mu = blocks('UnitInfo', files('UnitInfos', True))
print('merge entries: buildings %d, units %d' % (len(mb), len(mu)))
