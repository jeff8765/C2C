# -*- coding: utf-8 -*-
# Checker for batch TB (round 7, thread "the Naturalist"): the rules of this batch that tools\hz_validate.py cannot
# know. Reads the GENERATED files (not the generator's table), so it also catches a writer bug.
#   python verify_tb.py        -> prints every finding and "verify_tb: N problems"
import os, re, csv, json
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
TB = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(TB))
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
PLAN_ALL = dict((r['type'], r) for r in csv.DictReader(open(os.path.join(HZ, 'content', 'r7', 'TECH_PLAN_R7.tsv'),
                                                             encoding='utf-8'), delimiter='\t'))
PLAN = dict((t, r) for t, r in PLAN_ALL.items() if r['thread'] == 'TB')
QUOTA = {'REG': 10, 'WW': 5, 'NW': 1}
MULT = {'WW': 6, 'NW': 2, 'REG': 1}
EFFECT_WHITELIST = ('iTradeRoutes', 'iHealth', 'iHappiness', 'iWorkerSpeedModifier', 'iFeatureProductionModifier',
                    'iGlobalTradeModifier', 'iGlobalForeignTradeModifier', 'iTradeMissionModifier',
                    'DomainExtraMoves', 'bGoodyTech', 'iPower')

problems = []


def bad(msg):
    problems.append(msg)


def ln(e):
    return e.tag.split('}')[-1]


def kids(e, tag):
    return [c for c in e if ln(c) == tag]


def txt(e, tag):
    for c in e:
        if ln(c) == tag:
            return (c.text or '').strip()
    return None


def all_values(e, tag):
    return [(c.text or '').strip() for c in e.iter() if ln(c) == tag]


def col_of(tech):
    """cost column for a plan tech, old grid column for a live tech, None if unknown"""
    if tech in PLAN_ALL:
        return int(PLAN_ALL[tech]['cost_col'])
    t = R['techs'].get(tech)
    return t['x'] if t else None


# ------------------------------------------------------------------ buildings
bx = os.path.join(TB, 'Modules', 'Horizons', 'Horizons_TB_CIV4BuildingInfos.xml')
raw = open(bx, 'rb').read()
if any(b > 126 for b in raw):
    bad('building XML holds non-ASCII bytes')
root = ET.fromstring(raw)
infos = [e for e in root.iter() if ln(e) == 'BuildingInfo']
own = {}
for e in infos:
    t = txt(e, 'Type')
    cls = 'WW' if txt(e, 'iMaxGlobalInstances') == '1' else ('NW' if txt(e, 'iMaxPlayerInstances') == '1' else 'REG')
    own[t] = dict(e=e, cls=cls, tech=txt(e, 'PrereqTech'), obs=txt(e, 'ObsoleteTech'))

count = dict((c, sum(1 for o in own.values() if o['cls'] == c)) for c in QUOTA)
for c, n in QUOTA.items():
    if count[c] != n:
        bad('quota: %d %s, the thread row asks for %d' % (count[c], c, n))

for t, o in own.items():
    e, tech = o['e'], o['tech']
    if not t.startswith('BUILDING_HZ_'):
        bad('%s: Type must start BUILDING_HZ_' % t)
    if tech not in PLAN:
        bad('%s: PrereqTech %s is not a technology of thread TB' % (t, tech))
        continue
    want = COST_BASE[int(PLAN[tech]['cost_col'])] * MULT[o['cls']]
    if txt(e, 'iCost') != str(want):
        bad('%s: iCost %s, the table at cost column %s asks %d' % (t, txt(e, 'iCost'), PLAN[tech]['cost_col'], want))
    if txt(e, 'iPrereqPopulation') is not None:
        bad('%s: iPrereqPopulation switches a finished building off; use the ConstructCondition gate' % t)
    cats = all_values(e, 'MapCategoryType')
    if cats != ['MAPCATEGORY_EARTH']:
        bad('%s: map categories %s (all TB buildings are Earth buildings)' % (t, cats))
    if o['obs'] and (col_of(o['obs']) or 0) <= int(PLAN[tech]['cost_col']):
        bad('%s: obsolete tech %s is not later than its prerequisite' % (t, o['obs']))
    if o['cls'] in ('WW', 'NW') and not txt(e, 'MovieDefineTag'):
        bad('%s: a wonder needs a MovieDefineTag' % t)
    # every named building: own, or live; never another round-7 batch's Type. A required building must exist by the
    # building's own technology; in an OR list (a replacement chain: Shipyard / Drydock / Naval Yard) one member is
    # enough, the later members are there so that the requirement survives the replacement.
    def avail(v):
        if v in own:
            return int(PLAN[own[v]['tech']]['cost_col']) if own[v]['tech'] in PLAN else 999
        lb = R['buildings'].get(v)
        return col_of(lb['tech']) if lb and lb.get('tech') in R['techs'] else 0
    for v in all_values(e, 'BuildingType'):
        lb = R['buildings'].get(v)
        if v not in own and (not lb or not lb.get('live')):
            bad('%s names %s: neither this batch nor a live building (another round-7 batch is not allowed)' % (t, v))
    mycol = int(PLAN[tech]['cost_col'])
    for blk in kids(e, 'PrereqInCityBuildings') + kids(e, 'PrereqAmountBuildings'):
        for v in all_values(blk, 'BuildingType'):
            if (avail(v) or 0) > mycol + 6:
                bad('%s needs %s, available only from column %s' % (t, v, avail(v)))
    for blk in kids(e, 'PrereqOrBuildings'):
        vs = all_values(blk, 'BuildingType')
        if vs and min((avail(v) or 0) for v in vs) > mycol + 6:
            bad('%s: none of %s exists by its own technology' % (t, vs))
    for v in all_values(e, 'TechType') + [o['obs']] if o['obs'] else all_values(e, 'TechType'):
        if v and v not in PLAN_ALL and v not in R['techs']:
            bad('%s names an unknown technology %s' % (t, v))
    for v in all_values(e, 'Bonus') + all_values(e, 'BonusType'):
        if v not in R['types']:
            bad('%s names an unknown bonus %s' % (t, v))

# a replaced or obsolete building must never be the ONLY way to satisfy another TB building's requirement
for t, o in own.items():
    e = o['e']
    for tag in ('PrereqInCityBuildings',):
        for blk in kids(e, tag):
            for v in all_values(blk, 'BuildingType'):
                if v in own and own[v]['obs']:
                    bad('%s needs %s in the city, which goes obsolete with %s' % (t, v, own[v]['obs']))

# the capstone
caps = [t for t, o in own.items() if o['cls'] == 'NW']
for t in caps:
    e = own[t]['e']
    members = []
    for blk in kids(e, 'PrereqAmountBuildings'):
        members = all_values(blk, 'BuildingType')
    if not 2 <= len(members) <= 3:
        bad('%s: the capstone requires %d thread buildings (two or three)' % (t, len(members)))
    if not any(m in own and own[m]['cls'] == 'REG' and not own[m]['obs'] for m in members):
        bad('%s: no member is a never-obsolete ordinary building of the thread (an obsolete prerequisite is waived)' % t)
    for m in members:
        if m not in own or own[m]['cls'] != 'REG':
            bad('%s: member %s is not an ordinary building of this thread' % (t, m))
    boosted = []
    for blk in kids(e, 'GlobalBuildingExtraCommerces'):
        boosted = all_values(blk, 'BuildingType')
    if not boosted or any(b not in members for b in boosted):
        bad('%s: must strengthen the buildings it requires (GlobalBuildingExtraCommerces %s)' % (t, boosted))
    plist = [p for p in PLAN]          # plan order is thread order
    if plist.index(own[t]['tech']) < 2:
        bad('%s: capstone technology %s is too early in the thread' % (t, own[t]['tech']))

for tech in PLAN:
    if not any(o['tech'] == tech and o['cls'] == 'REG' for o in own.values()):
        bad('%s unlocks no ordinary building' % tech)

# ------------------------------------------------------------------ texts
tx = os.path.join(TB, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_TB_CIV4GameText.xml')
raw = open(tx, 'rb').read()
if any(b > 126 for b in raw):
    bad('game text holds non-ASCII bytes')
troot = ET.fromstring(raw)
T = {}
for e in troot:
    if ln(e) == 'TEXT':
        k, v = txt(e, 'Tag'), txt(e, 'English')
        if k in T:
            bad('text %s defined twice' % k)
        T[k] = v
        if re.search(r'[%<>&\[\]]', v or ''):
            bad('text %s holds a forbidden character' % k)
        if '--' in (v or ''):
            bad('text %s holds a double hyphen (long dash)' % k)
for tech, p in PLAN.items():
    k = 'TXT_KEY_' + tech
    for s in ('', '_PEDIA', '_QUOTE', '_STRATEGY'):
        if k + s not in T:
            bad('%s: text %s missing' % (tech, k + s))
    if T.get(k) != p['name']:
        bad('%s: name text %r, the plan says %r' % (tech, T.get(k), p['name']))
    n = len((T.get(k + '_PEDIA') or '').split())
    if not 120 <= n <= 200:
        bad('%s: pedia %d words' % (tech, n))
    q = T.get(k + '_QUOTE') or ''
    if len(q) > 220 or not re.match(r'^"[^"]+" - [A-Z]', q):
        bad('%s: quote %r is not "Quotation." - Author within 220 characters' % (tech, q))
for t in own:
    for s in ('', '_PEDIA', '_STRATEGY'):
        if 'TXT_KEY_' + t + s not in T:
            bad('%s: text %s missing' % (t, 'TXT_KEY_' + t + s))
    n = len((T.get('TXT_KEY_' + t + '_PEDIA') or '').split())
    if not 90 <= n <= 160:
        bad('%s: pedia %d words' % (t, n))
    if re.search(r'\d', T.get('TXT_KEY_' + t + '_STRATEGY') or ''):
        bad('%s: strategy quotes a number' % t)

# ------------------------------------------------------------------ techs_TB.tsv
rows = list(csv.DictReader(open(os.path.join(TB, 'techs_TB.tsv'), encoding='ascii'), delimiter='\t'))
if sorted(r['type'] for r in rows) != sorted(PLAN):
    bad('techs_TB.tsv does not hold exactly the thread\'s technologies')
n_eff = 0
for r in rows:
    if r['effects']:
        n_eff += 1
        if ';' in r['effects'] or r['effects'].split(':')[0] not in EFFECT_WHITELIST:
            bad('%s: effect %r' % (r['type'], r['effects']))
    fl = [f for f in r['flavors'].split(';') if f]
    if not 2 <= len(fl) <= 4:
        bad('%s: %d flavours' % (r['type'], len(fl)))
    for f in fl:
        name, v = f.split(':')
        if name == 'FLAVOR_MILITARY' and int(v) > 3:
            bad('%s: FLAVOR_MILITARY above 3' % r['type'])
    if not r['quote_source'].strip():
        bad('%s: no quote source' % r['type'])
if n_eff > len(PLAN) // 3:
    bad('%d technologies carry an effect (at most %d)' % (n_eff, len(PLAN) // 3))

# ------------------------------------------------------------------ art_TB.tsv
art = list(csv.DictReader(open(os.path.join(TB, 'art_TB.tsv'), encoding='ascii'), delimiter='\t'))
have = set((a['id'], a['kind']) for a in art)
want = set()
for tech in PLAN:
    want.add(('hz_tech_' + tech[len('TECH_HZ_'):].lower(), 'icon'))
for t, o in own.items():
    i = t[len('BUILDING_'):].lower()
    want.add((i, 'icon'))
    if o['cls'] in ('WW', 'NW'):
        want.add((i, 'splash'))
for w in sorted(want - have):
    bad('art: missing %s %s' % w)
for h in sorted(have - want):
    bad('art: unexpected row %s %s' % h)
for a in art:
    if len(a['brief'].split()) < 15:
        bad('art %s %s: brief too short for a painter' % (a['id'], a['kind']))

for p in problems:
    print('PROBLEM ' + p)
print('verify_tb: %d buildings (%s), %d technologies, %d text keys, %d art rows - %d problems' % (
    len(own), ', '.join('%s %d' % (c, count[c]) for c in ('REG', 'WW', 'NW')), len(PLAN), len(T), len(art),
    len(problems)))
