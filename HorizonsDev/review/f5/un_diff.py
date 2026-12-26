# -*- coding: utf-8 -*-
import os, glob, re, collections
from lxml import etree
S = r"C:\Users\jeffr\AppData\Local\Temp\claude\7acef40f1dccca9d\99ec33f0-f481-442c-8b4b-f065fe5a7d13\scratchpad"
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
A = os.path.join(MOD, 'Assets')


def ln(e):
    return e.tag.rsplit('}', 1)[-1] if isinstance(e.tag, str) else None


def parse(p):
    return etree.parse(p, etree.XMLParser(remove_comments=True, recover=True, huge_tree=True)).getroot()


def flat(el, pre=''):
    """multiset of path=value strings"""
    out = []
    for c in el:
        n = ln(c)
        if not n:
            continue
        p = pre + '/' + n
        ks = [k for k in c if ln(k)]
        if ks:
            out += flat(c, p)
        else:
            out.append(p + '=' + (c.text or '').strip())
    return out


def load(kind, files):
    d = {}
    for f in files:
        try:
            r = parse(f)
        except Exception as e:
            continue
        for e in r.iter():
            if ln(e) == kind:
                t = [c.text for c in e if ln(c) == 'Type']
                if t:
                    d[t[0].strip()] = (e, f)
    return d

def ok(f):
    return 'P2K_Multimaps_Test' not in f and 'zWIP' not in f

unitfiles = glob.glob(os.path.join(A, 'XML', 'Units', '*UnitInfos*.xml')) + glob.glob(os.path.join(A, 'Modules', '**', '*UnitInfos*.xml'), recursive=True)
unitfiles=[f for f in unitfiles if ok(f)]
units = load('UnitInfo', unitfiles)
artfiles = glob.glob(os.path.join(A, 'XML', 'Art', '*ArtDefines_Unit*.xml')) + glob.glob(os.path.join(A, 'Modules', '**', '*ArtDefines_Unit*.xml'), recursive=True)
artfiles=[f for f in artfiles if ok(f)]
arts = load('UnitArtInfo', artfiles)
new_units = load('UnitInfo', [os.path.join(S, 'staging', 'UN', 'Modules', 'Horizons', 'Horizons_UN_CIV4UnitInfos.xml')])
new_arts = load('UnitArtInfo', [os.path.join(S, 'staging', 'UN', 'Modules', 'Horizons', 'Horizons_UN_CIV4ArtDefines_Unit.xml')])

PAIRS = [('UNIT_HZ_CARGO_TUG', 'UNIT_FREIGHT'), ('UNIT_HZ_CARGO_TUG', 'UNIT_CONSTRUCTION_SHIP'),
         ('UNIT_HZ_BULK_FREIGHTER', 'UNIT_FREIGHT'), ('UNIT_HZ_BULK_FREIGHTER', 'UNIT_ONEILLSETTLER'),
         ('UNIT_HZ_TORCH_FREIGHTER', 'UNIT_HZ_BULK_FREIGHTER'),
         ('UNIT_HZ_VOLATILES_TANKER', 'UNIT_FOOD_FREIGHT'), ('UNIT_HZ_VOLATILES_TANKER', 'UNIT_HZ_BULK_FREIGHTER'),
         ('UNIT_HZ_TITAN_INFANTRY', 'UNIT_MARTIAN_INFANTRY'), ('UNIT_HZ_SWARM_GUARDIAN', 'UNIT_DEEPSPACE_INFANTRY'),
         ('UNIT_HZ_ASSAULT_LANDER', 'UNIT_ATTACKSHIP'), ('UNIT_HZ_PATROL_CORVETTE', 'UNIT_ATTACKSHIP'),
         ('UNIT_HZ_ASSAULT_LANDER', 'UNIT_CISLUNAR_INVADER')]
APAIRS = [('ART_DEF_UNIT_HZ_CARGO_TUG', 'ART_DEF_UNIT_CISLUNAR_WORKER'), ('ART_DEF_UNIT_HZ_BULK_FREIGHTER', 'ART_DEF_UNIT_SEEDSHIP'),
          ('ART_DEF_UNIT_HZ_TORCH_FREIGHTER', 'ART_DEF_UNIT_SEEDSHIP'), ('ART_DEF_UNIT_HZ_VOLATILES_TANKER', 'ART_DEF_UNIT_CISLUNAR_WORKER'),
          ('ART_DEF_UNIT_HZ_TITAN_INFANTRY', 'ART_DEF_UNIT_AUTOM_INFANTRY'), ('ART_DEF_UNIT_HZ_SWARM_GUARDIAN', 'ART_DEF_UNIT_SENTROID_INFANTRY'),
          ('ART_DEF_UNIT_HZ_ASSAULT_LANDER', 'ART_DEF_UNIT_FUSION_TRANSPORT'), ('ART_DEF_UNIT_HZ_PATROL_CORVETTE', 'ART_DEF_UNIT_CISLUNAR_WORKER'),
          ('ART_DEF_UNIT_HZ_PATROL_CORVETTE', 'ART_DEF_UNIT_ATTACKSHIP')]


def diff(a, b):
    fa, fb = collections.Counter(flat(a)), collections.Counter(flat(b))
    return sorted((fa - fb).elements()), sorted((fb - fa).elements())

out = []
for n, o in PAIRS:
    a = new_units.get(n) or units.get(n)
    b = units.get(o) or new_units.get(o)
    if not b:
        out.append('MISSING live %s' % o)
        continue
    plus, minus = diff(a[0], b[0])
    out.append('=== %s vs %s (%s)' % (n, o, os.path.relpath(b[1], A)))
    out += ['  + ' + x for x in plus] + ['  - ' + x for x in minus]
for n, o in APAIRS:
    a = new_arts[n]
    b = arts.get(o)
    if not b:
        out.append('MISSING art %s' % o)
        continue
    plus, minus = diff(a[0], b[0])
    out.append('=== %s vs %s (%s)' % (n, o, os.path.relpath(b[1], A)))
    out += ['  + ' + x for x in plus] + ['  - ' + x for x in minus]
    # element order
    oa = [ln(c) for c in a[0] if ln(c)]
    ob = [ln(c) for c in b[0] if ln(c)]
    out.append('  order new: ' + ','.join(oa))
    out.append('  order src: ' + ','.join(ob))

# Techs
tf0 = [os.path.join(A, 'XML', 'Technologies', 'CIV4TechInfos.xml')] + glob.glob(os.path.join(A, 'Modules', '**', '*TechInfos*.xml'), recursive=True)
tf=[f for f in tf0 if ok(f)]
techs = {}
for f in tf:
    for e in parse(f).iter():
        if ln(e) == 'TechInfo':
            d = {ln(c): (c.text or '').strip() for c in e if ln(c)}
            if d.get('Type'):
                techs.setdefault(d['Type'], {}).update(d)
# buildings
bf = [f for f in glob.glob(os.path.join(A, 'XML', 'Buildings', '*BuildingInfos*.xml')) + glob.glob(os.path.join(A, 'Modules', '**', '*BuildingInfos*.xml'), recursive=True) if ok(f)]
blds = {}
for f in bf:
    for e in parse(f).iter():
        if ln(e) == 'BuildingInfo':
            t = [c.text for c in e if ln(c) == 'Type']
            if t:
                blds.setdefault(t[0].strip(), []).append((e, f))


def tinfo(t):
    d = techs.get(t)
    return '%s(x%s %s dis=%s)' % (t, d.get('iGridX'), d.get('Era'), d.get('bDisable', '0')) if d else t + '(MISSING)'

out.append('\n##### techs')
for n, (e, f) in new_units.items():
    pt = [c.text for c in e if ln(c) == 'PrereqTech'][0]
    out.append('%s %s' % (n, tinfo(pt)))
out.append('\n##### gate buildings')
gates = set()
for n, (e, f) in new_units.items():
    for c in e:
        if ln(c) in ('PrereqOrBuildings', 'PrereqAndBuildings'):
            for b in c:
                if ln(b):
                    gates.add(b.text.strip())
for g in sorted(gates):
    for e, f in blds.get(g, []):
        d = {ln(c): c for c in e if ln(c)}
        mc = [x.text for x in d['MapCategoryTypes']] if 'MapCategoryTypes' in d else ['(none)']
        pt = d['PrereqTech'].text if 'PrereqTech' in d else '-'
        obs = d['ObsoleteTech'].text if 'ObsoleteTech' in d else '-'
        pin = [x.text for x in d['PrereqInCityBuildings']] if 'PrereqInCityBuildings' in d else []
        por = [x.text for x in d['PrereqOrBuildings']] if 'PrereqOrBuildings' in d else []
        terr = [t.text for t in e.iter() if ln(t) == 'TerrainType']
        repl = [x.text for x in d['ReplacementBuildings']] if 'ReplacementBuildings' in d else []
        fo = d['bForceOverwrite'].text if 'bForceOverwrite' in d else ''
        auto = d['bAutoBuild'].text if 'bAutoBuild' in d else ''
        out.append('%s [%s] cat=%s tech=%s obs=%s in=%s or=%s terr=%s repl=%s fo=%s auto=%s' % (g, os.path.relpath(f, A), mc, tinfo(pt), obs, pin, por, terr, repl, fo, auto))
# chains: one level deeper for in-city prereqs
out.append('\n##### prereq chain (in-city of gates)')
seen = set()
todo = list(gates)
while todo:
    g = todo.pop()
    if g in seen:
        continue
    seen.add(g)
    ents = blds.get(g, [])
    if not ents:
        out.append('  %s NOT FOUND' % g)
        continue
    e, f = ents[-1]
    d = {ln(c): c for c in e if ln(c)}
    pin = [x.text for x in d['PrereqInCityBuildings']] if 'PrereqInCityBuildings' in d else []
    por = [x.text for x in d['PrereqOrBuildings']] if 'PrereqOrBuildings' in d else []
    pt = d['PrereqTech'].text if 'PrereqTech' in d else '-'
    mc = [x.text for x in d['MapCategoryTypes']] if 'MapCategoryTypes' in d else ['(none)']
    out.append('  %s tech=%s cat=%s in=%s or=%s nent=%d' % (g, tinfo(pt), mc, pin, por, len(ents)))
    todo += pin
# space military ladder
out.append('\n##### space military / civil units in categories')
for t, (e, f) in sorted(units.items()):
    d = {ln(c): c for c in e if ln(c)}
    mc = [x.text for x in d['MapCategoryTypes']] if 'MapCategoryTypes' in d else []
    if mc and 'MAPCATEGORY_EARTH' not in mc or ('MAPCATEGORY_EARTH' in mc and len(mc) > 1):
        pt = d['PrereqTech'].text if 'PrereqTech' in d else '-'
        tt = techs.get(pt, {})
        if tt.get('bDisable') == '1':
            continue
        def g(k):
            return d[k].text if k in d else '-'
        out.append('  %s dom=%s combat=%s str=%s moves=%s cost=%s tech=%s x%s cat=%s hurry=%s food=%s hurryMod=%s inst=%s adv=%s gateAnd=%s gateOr=%s' % (
            t, g('Domain'), g('Combat'), g('iCombat'), g('iMoves'), g('iCost'), pt, tt.get('iGridX'), ','.join(m[12:] for m in mc), g('iBaseHurry'), g('iBaseFoodChange'), g('iHurryCostModifier'), g('iInstanceCostModifier'), g('iAdvancedStartCost'),
            [x.text for x in d['PrereqAndBuildings']] if 'PrereqAndBuildings' in d else '', [x.text for x in d['PrereqOrBuildings']] if 'PrereqOrBuildings' in d else ''))
open(os.path.join(S, 'review', 'f5', 'un_diff.txt'), 'w').write('\n'.join(out))
print('done', len(out))
