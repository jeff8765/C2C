import os, re, csv, glob, collections, sys
from lxml import etree
S = r"C:\Users\jeffr\AppData\Local\Temp\claude\7acef40f1dccca9d\99ec33f0-f481-442c-8b4b-f065fe5a7d13\scratchpad"
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
A = os.path.join(MOD, 'Assets')
def ln(e): return e.tag.rsplit('}', 1)[-1] if isinstance(e.tag, str) else None
def kids(e): return [c for c in e if ln(c)]
P = etree.XMLParser(remove_comments=True, recover=True, huge_tree=True)
def infos(f, tag):
    try: r = etree.parse(f, P).getroot()
    except Exception: return []
    return [e for e in r.iter() if ln(e) == tag]
def g(e, t):
    for c in kids(e):
        if ln(c) == t: return (c.text or '').strip()
    return None
def gl(e, t):
    for c in kids(e):
        if ln(c) == t: return c
    return None
def allidents(e):
    return [ (c.text or '').strip() for c in e.iter() if ln(c) and not kids(c) and re.match(r'^[A-Z][A-Z0-9_]+$', (c.text or '').strip() or 'x')]
def flat(e):
    ks = kids(e)
    if not ks: return (e.text or '').strip()
    return '{' + ', '.join(ln(c) + ':' + flat(c) for c in ks) + '}'

# techs
T = {}
for f in glob.glob(os.path.join(A, '**', '*TechInfos*.xml'), recursive=True):
    for t in infos(f, 'TechInfo'):
        ty = g(t, 'Type')
        if ty: T[ty] = (g(t, 'Era'), int(g(t, 'iGridX') or 0), g(t, 'bDisable') == '1')
def tk(t):
    if not t: return '-'
    e = T.get(t)
    return '%s(x%s%s)' % (t[5:], e[1] if e else '?', ' DISABLED' if e and e[2] else '') if e else t + '(??)'

# live buildings
rows = list(csv.DictReader(open(os.path.join(S, 'survey', 'buildings_all.tsv'), encoding='utf-8'), delimiter='\t'))
live = {r['Type']: r for r in rows if r['Buildable'] == '1'}
B = {}
for f in sorted(set(r['SourceFile'] for r in rows)):
    for b in infos(os.path.join(MOD, f), 'BuildingInfo'):
        ty = g(b, 'Type')
        if ty in live and ty not in B: B[ty] = b
replacers = collections.defaultdict(list)
freegivers = collections.defaultdict(list)
for ty, b in B.items():
    rb = gl(b, 'ReplacementBuildings')
    if rb is not None:
        for c in rb.iter():
            if ln(c) == 'BuildingType': replacers[ty].append((c.text or '').strip())
    fb = g(b, 'FreeBuilding')
    if fb: freegivers[fb].append(ty)
def bk(ty):
    r = live.get(ty)
    if not r: return ty + ' NOT LIVE'
    b = B.get(ty)
    o = g(b, 'ObsoleteTech') if b is not None else None
    otb = g(b, 'ObsoletesToBuilding') if b is not None else None
    return '%s [%s %s obs=%s otb=%s replacedBy=%s maps=%s auto=%s]' % (ty, r['Class'], tk(r['EffTech'] or g(b, 'PrereqTech')), tk(o), otb, replacers.get(ty, []), r['MapCategories'], r['bAutoBuild'])

new = {}
for bt in ('HT', 'HN'):
    for b in infos(os.path.join(S, 'staging', bt, 'Modules', 'Horizons', 'Horizons_%s_CIV4BuildingInfos.xml' % bt), 'BuildingInfo'):
        new[g(b, 'Type')] = b

print('#### REQUIRED / REFERENCED BUILDINGS')
for ty, b in new.items():
    print('==', ty, 'tech', tk(g(b, 'PrereqTech')), 'obs', tk(g(b, 'ObsoleteTech')))
    refs = set()
    for tag in ('PrereqInCityBuildings', 'PrereqOrBuildings', 'PrereqAmountBuildings', 'GlobalBuildingExtraCommerces', 'GlobalBuildingProductionModifiers', 'BuildingHappinessChanges', 'ReplacementBuildings', 'PrereqNotInCityBuildings'):
        e = gl(b, tag)
        if e is None: continue
        for c in e.iter():
            if ln(c) == 'BuildingType':
                v = (c.text or '').strip()
                print('   ', tag, ':', bk(v) if not v.startswith('BUILDING_HZ') else v)
    for tag in ('FreeBuilding',):
        v = g(b, tag)
        if v: print('    FreeBuilding:', bk(v), 'givers:', freegivers.get(v))
    for tag in ('TechCommerceChanges',):
        e = gl(b, tag)
        if e is not None:
            for c in e.iter():
                if ln(c) == 'TechType': print('    TechCommerce tech', tk((c.text or '').strip()))

print('#### LIVE TAG USAGE')
for tag in ('iDCMAirbombMission', 'iAirUnitCapacity', 'GlobalYieldModifiers', 'iGlobalTradeRoutes', 'HealUnitCombatTypes', 'iAirModifier', 'iSpaceProductionModifier', 'FreePromoTypes', 'ExtraFreeBonuses'):
    us = []
    for ty, b in B.items():
        e = gl(b, tag)
        if e is not None:
            us.append('%s[%s,%s]=%s' % (ty[9:], live[ty]['Class'], (live[ty]['EffEra'] or '')[:3], flat(e)[:80]))
    print('--', tag, len(us))
    for u in us[:40] if tag not in ('ExtraFreeBonuses',) else []: print('   ', u)
for tag, keyw in (('UnitCombatFreeExperiences', ('SUBMARINE', 'STEALTH', 'DREADNOUGHT')), ('UnitCombatProdModifiers', ('STEALTH',)), ('ExtraFreeBonuses', ('COMPUTERS', 'HYDROGEN', 'AIRCRAFT', 'PUNCH_CARDS', 'TIRES', 'MICROCHIPS', 'ALUMINUM_WARES', 'ENZYMES', 'FIBER_OPTIC', 'COPPER_WIRES', 'STEEL_WARES', 'CEMENT'))):
    for ty, b in B.items():
        e = gl(b, tag)
        if e is None: continue
        f = flat(e)
        for k in keyw:
            if k in f:
                print('   %s %s: %s %s' % (tag, k, bk(ty)[:200], f[:160] if tag != 'ExtraFreeBonuses' else ''))
for ty, b in B.items():
    fb = g(b, 'FreeBonus')
    if fb and any(k in fb for k in ('COMPUTERS', 'HYDROGEN', 'AIRCRAFT', 'PUNCH_CARDS', 'TIRES', 'MICROCHIPS', 'ALUMINUM_WARES', 'ENZYMES')):
        print('   FreeBonus', fb, bk(ty)[:200])

print('#### RESEARCH ON ATOMIC/INFO WW')
for era in ('ATOMIC', 'INFORMATION'):
    vals = []
    for ty, b in B.items():
        if live[ty]['Class'] == 'WW' and live[ty]['EffEra'] == era:
            cc = gl(b, 'CommerceChanges')
            r = 0
            if cc is not None:
                ks = kids(cc)
                if len(ks) > 1: r = int(ks[1].text or 0)
            tc = gl(b, 'TechCommerceChanges')
            tcs = 0
            if tc is not None:
                tcs = sum(1 for c in tc.iter() if ln(c) == 'TechType')
            if r or tcs: vals.append((r, tcs, ty[9:]))
    print(era, sorted(vals, reverse=True)[:25])

# bonuses
print('#### BONUSES')
for f in glob.glob(os.path.join(A, '**', '*BonusInfos*.xml'), recursive=True):
    for bo in infos(f, 'BonusInfo'):
        ty = g(bo, 'Type')
        if ty in ('BONUS_HYDROGEN', 'BONUS_AIRCRAFT', 'BONUS_STEEL_WARES', 'BONUS_CEMENT', 'BONUS_COPPER_WIRES', 'BONUS_FIBER_OPTIC_CABLES', 'BONUS_PUNCH_CARDS', 'BONUS_ALUMINUM_WARES', 'BONUS_MICROCHIPS', 'BONUS_TIRES', 'BONUS_COMPUTERS', 'BONUS_ENZYMES', 'BONUS_SHEEP', 'BONUS_COW', 'BONUS_PIG'):
            print(ty, 'reveal', tk(g(bo, 'TechReveal')), 'trade', tk(g(bo, 'TechCityTrade')), 'obs', tk(g(bo, 'TechObsolete')), os.path.basename(f))

# units
print('#### UNITS')
U = {}
for f in glob.glob(os.path.join(A, '**', '*UnitInfos*.xml'), recursive=True):
    for u in infos(f, 'UnitInfo'):
        ty = g(u, 'Type')
        if ty and ty not in U: U[ty] = u
want = {'UNIT_SEAPLANE', 'UNIT_EARLY_CARRIER', 'UNIT_CARRIER', 'UNIT_NUCLEAR_CARRIER', 'UNIT_AIRSHIP', 'UNIT_SUBMARINE', 'UNIT_UBOAT', 'UNIT_ATTACK_SUBMARINE', 'UNIT_NUCLEAR_SUBMARINE', 'UNIT_STEALTH_SUBMARINE', 'UNIT_UNMANNED_SUBMARINE', 'UNIT_SATELLITE', 'UNIT_LUNAR_ROVER', 'UNIT_SPACE_SHUTTLE', 'UNIT_PLANET_PROBE', 'UNIT_SOLARSAIL_WORKER', 'UNIT_PLASMA_ARMOR'}
for ty, u in U.items():
    combats = [g(u, 'Combat')] + [(c.text or '').strip() for c in (gl(u, 'SubCombatTypes') if gl(u, 'SubCombatTypes') is not None else []) if ln(c)]
    hit = [c for c in combats if c and any(k in c for k in ('SUBMARINE', 'STEALTH', 'DREADNOUGHT', 'HEALS_AS_NAVAL'))]
    if ty in want or hit:
        print(ty, 'tech', tk(g(u, 'PrereqTech')), 'obs', tk(g(u, 'ObsoleteTech')), 'dom', g(u, 'Domain'), 'combat', combats[:8], 'maps', flat(gl(u, 'MapCategoryTypes')) if gl(u, 'MapCategoryTypes') is not None else '', 'reqB', flat(gl(u, 'PrereqAndBuildings')) if gl(u, 'PrereqAndBuildings') is not None else '', flat(gl(u, 'PrereqOrBuildings')) if gl(u, 'PrereqOrBuildings') is not None else '')
print('#### PROMOTION SONAR')
for f in glob.glob(os.path.join(A, '**', '*PromotionInfos*.xml'), recursive=True):
    for p in infos(f, 'PromotionInfo'):
        if g(p, 'Type') in ('PROMOTION_SONAR',):
            print(etree.tostring(p).decode()[:3000])
