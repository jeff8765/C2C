# -*- coding: utf-8 -*-
"""F9: RS batch - dump each building with gates, resolve prerequisites, bonus web, terrain categories."""
import os, re, csv, glob, collections
from lxml import etree

S = r"C:\Users\jeffr\AppData\Local\Temp\claude\7acef40f1dccca9d\99ec33f0-f481-442c-8b4b-f065fe5a7d13\scratchpad"
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
A = os.path.join(MOD, 'Assets')
RS = os.path.join(S, 'staging', 'RS')


def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


def kids(el):
    return [c for c in el if ln(c)]


def parse(p):
    return etree.parse(p, etree.XMLParser(remove_comments=True, recover=True, huge_tree=True)).getroot()


def t(el):
    return (el.text or '').strip()


def find(info, name):
    for c in kids(info):
        if ln(c) == name:
            return c
    return None


def idents(el):
    return [t(x) for x in el.iter() if ln(x) and not kids(x) and re.match(r'^[A-Z][A-Z0-9_]+$', t(x) or '')]


# techs
TECH = {}
for f in [os.path.join(A, 'XML', 'Technologies', 'CIV4TechInfos.xml')]:
    for ti in parse(f).iter():
        if ln(ti) == 'TechInfo':
            d = {ln(c): t(c) for c in kids(ti)}
            TECH[d.get('Type')] = (int(d.get('iGridX') or 0), d.get('Era', ''), d.get('bDisable', '0'))

# terrains
TERR = {}
for f in [os.path.join(A, 'XML', 'Terrain', 'CIV4TerrainInfos.xml'), os.path.join(A, 'Modules', 'Pepper2000', 'P2K_CIV4TerrainInfos.xml')]:
    for ti in parse(f).iter():
        if ln(ti) == 'TerrainInfo':
            ty = t(find(ti, 'Type'))
            mc = find(ti, 'MapCategoryTypes')
            cats = idents(mc) if mc is not None else []
            fo = [ln(c) for c in kids(ti) if ln(c) in ('bFound', 'bFoundCoast', 'bFoundFreshWater') and t(c) == '1']
            TERR[ty] = (cats, fo)

# all buildings: live files from survey + staged
rows = list(csv.DictReader(open(os.path.join(S, 'survey', 'buildings_all.tsv'), encoding='utf-8'), delimiter='\t'))
srcs = sorted(set(r['SourceFile'] for r in rows))
B = {}
for f in srcs:
    for info in parse(os.path.join(MOD, f)).iter():
        if ln(info) != 'BuildingInfo':
            continue
        ty = t(find(info, 'Type')) if find(info, 'Type') is not None else None
        if ty and ty not in B:
            B[ty] = (info, f)
for f in glob.glob(os.path.join(S, 'staging', '*', 'Modules', 'Horizons', '*_CIV4BuildingInfos.xml')):
    for info in parse(f).iter():
        if ln(info) == 'BuildingInfo':
            B[t(find(info, 'Type'))] = (info, f)
LIVE = {r['Type']: r for r in rows}


def summary(ty):
    if ty not in B:
        return '%s: MISSING' % ty
    info, f = B[ty]
    g = lambda n: t(find(info, n)) if find(info, n) is not None else ''
    mc = find(info, 'MapCategoryTypes')
    cats = [c[12:] for c in idents(mc)] if mc is not None else ['(none)']
    terr = find(info, 'PrereqOrTerrain')
    terrs = [x for x in idents(terr) if x.startswith('TERRAIN_')] if terr is not None else []
    rb = find(info, 'ReplacementBuildings')
    rep = idents(rb) if rb is not None else []
    pt = g('PrereqTech')
    inc = find(info, 'PrereqInCityBuildings')
    orb = find(info, 'PrereqOrBuildings')
    return '%s [%s] tech=%s x%s obs=%s auto=%s disable=%s cats=%s terr=%s repl=%s inCity=%s or=%s live=%s' % (
        ty, os.path.basename(f)[:22], pt, TECH.get(pt, ('?',))[0], g('ObsoleteTech'), g('bAutoBuild'), g('bDisable'), ','.join(cats),
        ','.join(x[8:] for x in terrs), ','.join(rep), ','.join(idents(inc)) if inc is not None else '', ','.join(idents(orb)) if orb is not None else '',
        LIVE.get(ty, {}).get('Buildable', 'staged'))


# text
TX = {}
for tf in glob.glob(os.path.join(RS, 'XML', 'GameText', 'Modules', 'Horizons', '*.xml')):
    for te in parse(tf).iter():
        if ln(te) == 'TEXT':
            TX[t(find(te, 'Tag'))] = t(find(te, 'English'))

out = []
info_rs = [i for i in parse(os.path.join(RS, 'Modules', 'Horizons', 'Horizons_RS_CIV4BuildingInfos.xml')).iter() if ln(i) == 'BuildingInfo']
prod = collections.defaultdict(list)
use = collections.defaultdict(list)
SKIPTAGS = {'Description', 'Civilopedia', 'Strategy', 'Advisor', 'ArtDefineTag', 'Flavors', 'Type'}
refs = set()
for info in info_rs:
    ty = t(find(info, 'Type'))
    out.append('=' * 100)
    out.append(summary(ty))
    for c in kids(info):
        n = ln(c)
        if n in SKIPTAGS:
            continue
        if kids(c):
            flat = ' '.join('%s=%s' % (ln(x), t(x)) for x in c.iter() if ln(x) and not kids(x))
            out.append('   %s: %s' % (n, flat))
        else:
            out.append('   %s = %s' % (n, t(c)))
        if n == 'ExtraFreeBonuses':
            for b in idents(c):
                prod[b].append(ty)
        elif n in ('Bonus',):
            use[t(c)].append((ty, 'AND-req'))
        elif n == 'PrereqBonuses':
            for b in idents(c):
                use[b].append((ty, 'OR-req'))
        elif n.startswith('Bonus'):
            for b in idents(c):
                if b.startswith('BONUS_'):
                    use[b].append((ty, n))
        if n in ('PrereqInCityBuildings', 'PrereqOrBuildings', 'PrereqAmountBuildings', 'PrereqNotInCityBuildings', 'FreeBuilding', 'GlobalBuildingExtraCommerces', 'BuildingProductionModifiers', 'GlobalBuildingProductionModifiers'):
            for b in idents(c):
                if b.startswith('BUILDING_'):
                    refs.add(b)
    out.append('   STRATEGY: ' + TX.get('TXT_KEY_%s_STRATEGY' % ty, '??'))

out.append('\n\n######## referenced buildings')
for b in sorted(refs):
    out.append(summary(b))
out.append('\n######## bonus web')
for b in sorted(set(prod) | set(use)):
    out.append('%s producers=%s' % (b, prod.get(b)))
    for u in use.get(b, []):
        out.append('      used by %s (%s)' % u)
out.append('\n######## terrains')
for k, v in sorted(TERR.items()):
    out.append('%s %s %s' % (k, v[0], v[1]))
open(os.path.join(S, 'review', 'f9', 'rs_dump.txt'), 'w').write('\n'.join(out))
print('ok', len(info_rs))
