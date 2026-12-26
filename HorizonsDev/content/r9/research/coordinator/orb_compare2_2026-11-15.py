# -*- coding: utf-8 -*-
# second pass on orb_rows.tsv + live files: function mix, events, wonders list
import sys, os, io, collections, csv
HERE = os.path.dirname(os.path.abspath(__file__))
HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
sys.path.insert(0, os.path.join(HZ, 'survey'))
sys.path.insert(0, os.path.join(HZ, 'tools'))
import c2c_model as M, build_names_r7 as BN

rows = list(csv.DictReader(io.open(os.path.join(HERE, 'orb_rows.tsv'), encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE))
byt = dict((r['type'], r) for r in rows)
LATE = ['Nanotech', 'Transhuman', 'Stellar']

leaves, disabled = M.module_leaf_dirs('listed')
recs = collections.OrderedDict()
BN.scan(BN.core_files(), lambda p: 'core', recs, True)
for d in leaves:
    BN.scan(BN.module_files(d), lambda p: 'module:' + BN.top_module(p), recs, True)


def T(r, tag, d=''):
    e = r.tags.get(tag)
    return (M.txt(e) or d) if e is not None else d


def leafs(r, tag):
    e = r.tags.get(tag)
    out = []
    if e is None:
        return out
    for c in e.iter():
        if c is e or len(c):
            continue
        v = (c.text or '').strip()
        if v:
            out.append(v)
    return out


B = dict((t, r) for (k, t), r in recs.items() if k == 'building')

# 1. function mix by Advisor, eras Nanotech..Stellar
print('== 1. Nanotech..Stellar player-built buildings by advisor: earth / cislunar / deep_open')
adv = collections.defaultdict(lambda: [0, 0, 0])
for r in rows:
    if r['era'] not in LATE:
        continue
    a = T(B[r['type']], 'Advisor', '-').replace('ADVISOR_', '')
    adv[a][0] += r['earth'] == '1'
    adv[a][1] += r['cislunar'] == '1'
    adv[a][2] += r['deep_open'] == '1'
for a, v in sorted(adv.items(), key=lambda x: -x[1][0]):
    print('%-12s %5d %5d %5d' % (a, v[0], v[1], v[2]))

# 2. what the buildings DO (tag presence), same eras
print('\n== 2. effect kinds present (share of buildings carrying the tag), Nanotech..Stellar: earth / cislunar / deep_open')
TAGS = ['iHappiness', 'iHealth', 'YieldChanges', 'YieldModifiers', 'CommerceChanges', 'CommerceModifiers',
        'YieldPerPopChanges', 'CommercePerPopChanges', 'SpecialistCounts', 'FreeSpecialistCounts', 'iGreatPeopleRateChange',
        'ExtraFreeBonuses', 'PropertyManipulators', 'iDefense', 'UnitCombatFreeExperiences', 'FreePromoTypes',
        'iTradeRoutes', 'FreeBuilding', 'PrereqReligion', 'PrereqCorporation', 'MovieDefineTag', 'iMaintenanceModifier',
        'iPrereqPopulation', 'GlobalBuildingExtraCommerces']
n = [0, 0, 0]
cnt = collections.defaultdict(lambda: [0, 0, 0])
for r in rows:
    if r['era'] not in LATE:
        continue
    b = B[r['type']]
    for k, c in enumerate(('earth', 'cislunar', 'deep_open')):
        if r[c] == '1':
            n[k] += 1
            for tg in TAGS:
                if tg in b.tags and (len(b.tags[tg]) or (M.txt(b.tags[tg]) or '0') not in ('0', 'NONE', '')):
                    cnt[tg][k] += 1
print('%-30s %5d %5d %5d' % ('buildings', n[0], n[1], n[2]))
for tg in TAGS:
    v = cnt[tg]
    print('%-30s %5d %5d %5d' % (tg, v[0], v[1], v[2]))

# 3. event triggers: which need buildings, and where those buildings can stand
print('\n== 3. event triggers with a required building: all required buildings earth-only / some orbital-capable')
techs = dict((t, r) for (k, t), r in recs.items() if k == 'tech')
eras = [t for (k, t) in recs if k == 'era']


def tech_era(t):
    return eras.index(T(techs[t], 'Era')) if t in techs and T(techs[t], 'Era') in eras else -1


trig = [(t, r) for (k, t), r in recs.items() if k == 'eventtrigger']
tot = collections.Counter()
for t, r in trig:
    if T(r, 'iWeight') == '0':
        continue
    bl = [x for x in leafs(r, 'BuildingsRequired') if x.startswith('BUILDING_')]
    ors, ands = leafs(r, 'OrPreReqs'), leafs(r, 'AndPreReqs')
    ei = max([tech_era(x) for x in ands] + [min([tech_era(x) for x in ors] or [-1])])
    late = ei >= eras.index('C2C_ERA_NANOTECH')
    hz = r.origin == 'module:Horizons'
    if not bl:
        key = 'no building needed'
    else:
        known = [byt[x] for x in bl if x in byt]
        if not known:
            key = 'building not player-built / unknown'
        elif any(x['cislunar'] == '1' or x['deep_open'] == '1' for x in known):
            key = 'a required building can stand in an orbital city' if not any(x['earth'] == '1' for x in known) \
                else 'either'
        elif any(x['earth'] == '1' for x in known):
            key = 'earth city only'
        else:
            key = 'other space (surface colonies)'
    tot[('late' if late else 'earlier', 'HZ' if hz else 'core', key)] += 1
for k, v in sorted(tot.items()):
    print(k, v)
print('triggers', len(trig))

# 4. orbital wonders by era, list sizes
print('\n== 4. wonders an orbital city can build (cislunar or deep_open), by era / class / exclusive?')
c4 = collections.Counter()
for r in rows:
    if r['cls'] != 'REG' and (r['cislunar'] == '1' or r['deep_open'] == '1'):
        c4[(r['era'], r['cls'], 'also earth' if r['earth'] == '1' else 'orbital only')] += 1
for k, v in sorted(c4.items()):
    print(k, v)

# 5. round 8 + 7 late buildings an orbital city can build: batches
print('\n== 5. Horizons rounds 7 / 8 buildings an orbital city can build, by batch')
c5 = collections.Counter()
for r in rows:
    if r['src'] in ('HZ r7 Tapestry', 'HZ r8 Crescendo') and (r['cislunar'] == '1' or r['deep_open'] == '1'):
        c5[(r['src'], r['batch'], r['era'])] += 1
for k, v in sorted(c5.items()):
    print(k, v)

# 6. shared (no map category) late buildings
print('\n== 6. late buildings both Earth and orbital cities can build')
for r in rows:
    if r['era'] in LATE and r['earth'] == '1' and (r['cislunar'] == '1' or r['deep_open'] == '1'):
        print('  ', r['era'], r['cls'], r['name'], r['src'], r['cats'])
