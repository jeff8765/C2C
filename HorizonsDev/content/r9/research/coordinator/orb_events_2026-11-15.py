# -*- coding: utf-8 -*-
# event triggers that need a building: where can that building stand?
import sys, os, io, collections, csv
HERE = os.path.dirname(os.path.abspath(__file__))
HZ = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos\HorizonsDev"
sys.path.insert(0, os.path.join(HZ, 'survey'))
sys.path.insert(0, os.path.join(HZ, 'tools'))
import c2c_model as M, build_names_r7 as BN
BN.KIND_OF['EventTriggerInfo'] = 'eventtrigger'
rows = list(csv.DictReader(io.open(os.path.join(HERE, 'orb_rows.tsv'), encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE))
byt = dict((r['type'], r) for r in rows)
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


techs = dict((t, r) for (k, t), r in recs.items() if k == 'tech')
eras = [t for (k, t) in recs if k == 'era']
NANO = eras.index('C2C_ERA_NANOTECH')


def tech_era(t):
    return eras.index(T(techs[t], 'Era')) if t in techs and T(techs[t], 'Era') in eras else -1


trig = [(t, r) for (k, t), r in recs.items() if k == 'eventtrigger']
tot = collections.Counter()
names = collections.defaultdict(list)
for t, r in trig:
    bl = [x for x in leafs(r, 'BuildingsRequired') if x.startswith('BUILDING_')]
    ors, ands = leafs(r, 'OrPreReqs'), leafs(r, 'AndPreReqs')
    ei = max([tech_era(x) for x in ands] + [min([tech_era(x) for x in ors] or [-1])])
    if bl:
        ei = max(ei, min([eras.index('C2C_ERA_' + {'Stellar': 'GALACTIC'}.get(byt[x]['era'], byt[x]['era'].upper()))
                          for x in bl if x in byt and byt[x]['era'] not in ('-', '?')] or [-1]))
    late = ei >= NANO
    hz = r.origin == 'module:Horizons'
    if not bl:
        key = 'no building needed'
    else:
        known = [byt[x] for x in bl if x in byt]
        if not known:
            key = 'building is granted / not player-built'
        else:
            o = any(x['cislunar'] == '1' or x['deep_open'] == '1' for x in known)
            e = any(x['earth'] == '1' for x in known)
            key = 'orbital city' if (o and not e) else ('either' if o else ('earth city only' if e else 'surface colonies only'))
    tot[('Nanotech+' if late else 'earlier', 'pack' if hz else 'core/other', key)] += 1
    if late and hz:
        names[key].append(t.replace('EVENTTRIGGER_HZ_', ''))
for k, v in sorted(tot.items()):
    print(k, v)
print('triggers', len(trig))
for k, v in names.items():
    print(k, len(v), v[:12])
