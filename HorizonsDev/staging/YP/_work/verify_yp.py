# -*- coding: utf-8 -*-
"""Checker for batch YP (Preparedness). Read-only. python verify_yp.py

1. property file: bSourceDrain, object type on every global manipulator, no propagators / interactions, glyph cell
2. levels: inclusive ranges, ordered, no overlap, 0 in the neutral band (old games start at 0), every level a
   building of the batch; buildings: iCost -1, no PrereqTech, no MapCategoryTypes, texts present
3. texts: ASCII, no raw percent sign except the engine's %D1 argument
4. simulation of the solver (CvPropertySource.cpp decay predict / correct, integer C++ division) for an old game:
   value 0, no sources, cities of 10 .. 450 citizens -> turns until Unready / Exposed, resting value
5. cross-batch survey (read-only): every PROPERTY_HZ_PREPAREDNESS source in the other staged batches - amount in
   {2, 5, 10}, no GameObjectType on a building / specialist source
"""
import glob
import os
import re
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
YP = os.path.dirname(HERE)
STAGING = os.path.dirname(YP)
sys.path.insert(0, HERE)
import gen_yp as G  # noqa: E402

errors = []
notes = []


def err(m):
    errors.append(m)


def strip_ns(root):
    for el in root.iter():
        if '}' in el.tag:
            el.tag = el.tag.split('}', 1)[1]
    return root


def load(rel):
    return strip_ns(ET.parse(os.path.join(YP, rel)).getroot())


# 1. property ------------------------------------------------------------------------------------------------
prop = load(r'Modules\Horizons\Horizons_YP_CIV4PropertyInfos.xml')
infos = prop.findall('.//PropertyInfo')
if len(infos) != 1:
    err('expected exactly one PropertyInfo, found %d' % len(infos))
pi = infos[0]
if pi.findtext('Type') != 'PROPERTY_HZ_PREPAREDNESS':
    err('Type must be PROPERTY_HZ_PREPAREDNESS (guide 1.3)')
if pi.findtext('bSourceDrain') != '1':
    err('bSourceDrain must be 1 (ENGINE_FACTS_R8_SOCIETY 2.2)')
fi = int(pi.findtext('FontButtonIndex', '0'))
if not 16 <= fi <= 24:
    err('FontButtonIndex %d not in the empty cells 16-24 of row 12' % fi)
if int(pi.findtext('iAIWeight', '0')) <= 0:
    err('iAIWeight must be > 0 (a good property)')
mani = pi.find('PropertyManipulators')
for tag in ('PropertyPropagator', 'PropertyInteraction'):
    if mani.findall(tag):
        err('no %s allowed (cost, guide 9.1)' % tag)
srcs = mani.findall('PropertySource')
kinds = sorted(s.findtext('PropertySourceType') for s in srcs)
if kinds != ['PROPERTYSOURCE_CONSTANT', 'PROPERTYSOURCE_DECAY']:
    err('expected one decay and one constant (drain) source, found %s' % kinds)
for s in srcs:
    if s.findtext('GameObjectType') != 'GAMEOBJECT_CITY':
        err('global source %s without GameObjectType CITY' % s.findtext('PropertySourceType'))
    if s.findtext('PropertyType') != 'PROPERTY_HZ_PREPAREDNESS':
        err('global source on another property')
    if s.find('RelationType') is not None:
        err('no RelationType on the global sources')
decay = int([s for s in srcs if s.findtext('PropertySourceType') == 'PROPERTYSOURCE_DECAY'][0].findtext('iPercent'))
drain = [s for s in srcs if s.findtext('PropertySourceType') == 'PROPERTYSOURCE_CONSTANT'][0]
div = drain.find('iAmountPerTurn/Div')
if div is None or div.findtext('AttributeType') != 'ATTRIBUTE_POPULATION':
    err('drain must be Div(ATTRIBUTE_POPULATION, Constant)')
divisor = int(div.findtext('Constant'))
if divisor >= 0:
    err('drain divisor must be negative')

# 2. levels and buildings ------------------------------------------------------------------------------------
blds = load(r'Modules\Horizons\Horizons_YP_CIV4BuildingInfos.xml')
bmap = dict((b.findtext('Type'), b) for b in blds.findall('.//BuildingInfo'))
rows = [(pb.findtext('BuildingType'), int(pb.findtext('iMinValue')), int(pb.findtext('iMaxValue')))
        for pb in pi.findall('PropertyBuildings/PropertyBuilding')]
if len(rows) != 7:
    err('seven levels expected (guide 9.1: two below zero, five above), found %d' % len(rows))
rows_sorted = sorted(rows, key=lambda r: r[1])
for i, (b, lo, hi) in enumerate(rows_sorted):
    if lo > hi:
        err('%s: min > max' % b)
    if i and lo <= rows_sorted[i - 1][2]:
        err('%s overlaps %s' % (b, rows_sorted[i - 1][0]))
    if lo <= 0 <= hi:
        err('%s contains 0: an old game would get it on the first turn' % b)
    if b not in bmap:
        err('%s is not a building of the batch' % b)
neg = [r for r in rows if r[2] < 0]
pos = [r for r in rows if r[1] > 0]
if len(neg) != 2 or len(pos) != 5:
    err('levels: %d below zero, %d above (want 2 / 5)' % (len(neg), len(pos)))
unready_max = max(r[2] for r in neg)
exposed_max = min(r[2] for r in neg)
level_types = [r[0] for r in rows]
neg_types = [r[0] for r in neg]
for t in level_types:
    b = bmap.get(t)
    if b is None:
        continue
    if b.findtext('iCost') != '-1':
        err('%s: iCost must be -1 (granted, never built)' % t)
    if b.find('PrereqTech') is not None:
        err('%s: no PrereqTech (canConstruct is asked every turn)' % t)
    cats = [c.text for c in b.findall('MapCategoryTypes/MapCategoryType')]
    if t in neg_types:
        if cats != ['MAPCATEGORY_EARTH']:
            err('%s: a penalty level must be MAPCATEGORY_EARTH only (coordinator), has %s' % (t, cats))
    elif cats:
        err('%s: a good level must have no MapCategoryTypes (space cities too)' % t)
    if b.find('PropertyManipulators') is not None:
        err('%s: a level building must not feed any property (feedback loop)' % t)

# space sources
space_types = [t for t in bmap if t not in level_types]
if len(space_types) != 3:
    err('expected 3 space source buildings, found %d' % len(space_types))
SPACE_CATS = {'MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM', 'MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN',
              'MAPCATEGORY_VENUSIAN', 'MAPCATEGORY_TITANIC'}
seen_cats = set()
tech_tree = {}
tt = os.path.join(STAGING, '..', 'content', 'r8', 'tech_tree_r8.tsv')
for line in open(tt, encoding='utf-8').read().splitlines()[1:]:
    c = line.split('\t')
    tech_tree[c[0]] = (c[2], int(c[3]), c[8])
cost_rule = {}
for line in open(os.path.join(STAGING, '..', 'content', 'r8', 'cost_levels_r8.tsv'), encoding='utf-8'
                 ).read().splitlines()[1:]:
    c = line.split('\t')
    if len(c) > 3 and c[0].strip().isdigit() and c[3].strip().isdigit():
        cost_rule[int(c[0])] = int(c[3])      # rule_REG at the column's cost_col
for t in space_types:
    b = bmap[t]
    cats = set(c.text for c in b.findall('MapCategoryTypes/MapCategoryType'))
    if not cats or not cats <= SPACE_CATS:
        err('%s: map categories %s not all space (and never JOVIAN / EARTH)' % (t, sorted(cats)))
    if cats & seen_cats:
        err('%s: shares a map category with another space source (one building per kind of city)' % t)
    seen_cats |= cats
    tech = b.findtext('PrereqTech')
    if tech not in tech_tree or tech_tree[tech][2] != 'yes':
        err('%s: technology %s not a live enabled technology' % (t, tech))
    else:
        era, gx, _ = tech_tree[tech]
        if era != 'Transhuman':
            err('%s: technology %s is %s, coordinator asked for Transhuman' % (t, tech, era))
        if int(b.findtext('iCost')) != cost_rule[gx]:
            err('%s: iCost %s != cost rule %d at column %d' % (t, b.findtext('iCost'), cost_rule[gx], gx))
    if b.findtext('iHurryCostModifier') != '10000':
        err('%s: space buildings take iHurryCostModifier 10000' % t)
    srcs_b = [s for s in b.findall('PropertyManipulators/PropertySource')
              if s.findtext('PropertyType') == 'PROPERTY_HZ_PREPAREDNESS']
    if len(srcs_b) != 1 or srcs_b[0].find('GameObjectType') is not None:
        err('%s: needs exactly one Preparedness source without GameObjectType' % t)
    for tag in ('Description', 'Civilopedia', 'Strategy'):
        if not b.findtext(tag):
            err('%s: no %s' % (t, tag))
if seen_cats != SPACE_CATS:
    err('space sources do not cover every space city kind: missing %s' % sorted(SPACE_CATS - seen_cats))
space_div = G.SPACE_DIV

# 3. texts ---------------------------------------------------------------------------------------------------
txt_path = os.path.join(YP, r'XML\GameText\Modules\Horizons\Horizons_YP_CIV4GameText.xml')
raw = open(txt_path, 'rb').read()
try:
    raw.decode('ascii')
except UnicodeDecodeError:
    err('GameText is not ASCII')
txt = strip_ns(ET.parse(txt_path).getroot())
keys = {}
for t in txt.findall('TEXT'):
    keys[t.findtext('Tag')] = t.findtext('English')
for k, v in keys.items():
    if re.search(r'%(?!D1)', v or ''):
        err('%s: raw percent sign' % k)
    if '--' in (v or ''):
        err('%s: long dash' % k)
need = set()
for el in pi:
    if el.tag.endswith('Text') or el.tag == 'Description':
        need.add(el.text)
for b in bmap.values():
    for tag in ('Description', 'Civilopedia', 'Strategy'):
        if b.findtext(tag):
            need.add(b.findtext(tag))
for k in sorted(need):
    if k not in keys:
        err('missing text %s' % k)


# 4. simulation ----------------------------------------------------------------------------------------------
def cdiv(a, b):
    q = abs(a) // abs(b)
    return q if (a >= 0) == (b > 0) else -q


def step(v, pop, sources, space_source=False):
    """One CvPropertySolver::doTurn for one city: constant sources + drain + decay, predict then correct."""
    drain = cdiv(pop, divisor)
    const = sources + drain + (cdiv(pop, space_div) if space_source else 0)
    # decay predict (CvPropertySource.cpp 329-335); isActive only when |v| > 0 (iNoDecayAmount 0)
    if v == 0:
        dpred = 0
    elif v > 0:
        dpred = -cdiv(decay * v, 100)
    else:
        dpred = cdiv(decay * -v, 100)
    predicted = v + const + dpred
    # decay correct (337-362)
    if v == 0:
        dcorr = 0
    elif v > 0:
        idiff = v
        ipred = v - cdiv(idiff * decay, 100)
        idiff += cdiv(predicted - ipred, 2)
        dcorr = -max(0, cdiv(idiff * decay, 100))
    else:
        idiff = -v
        ipred = v + cdiv(idiff * decay, 100)
        idiff += cdiv(predicted - ipred, 2)
        dcorr = max(0, cdiv(idiff * decay, 100))
    return v + const + dcorr


def level_of(v, space=False):
    for b, lo, hi in rows:
        if lo <= v <= hi:
            if space and b in neg_types:
                return '- (space)'      # penalty levels are Earth-only
            return b.replace('BUILDING_HZ_PREPAREDNESS_', '')
    return '-'


def run(pop, sources, turns=400, start=0):
    v = start
    first = {}
    trace = []
    for t in range(1, turns + 1):
        v = step(v, pop, sources)
        lv = level_of(v)
        first.setdefault(lv, t)
        if t in (1, 5, 10, 20, 50):
            trace.append((t, v, lv))
    return v, first, trace


print('== simulation: old game, value 0, NO source buildings')
print('   pop  drain  t1     t5    t10    t20    t50   rest(400)  first Unready  first Exposed')
for pop in (10, 40, 100, 150, 200, 280, 340, 450):
    v, first, trace = run(pop, 0)
    print('  %4d  %5d %s  %8d  %13s  %13s' % (
        pop, cdiv(pop, divisor), ' '.join('%6d' % x[1] for x in trace), v,
        first.get('UNREADY', 'never'), first.get('EXPOSED', 'never')))
    if pop <= 100 and ('UNREADY' in first or 'EXPOSED' in first):
        err('a city of %d citizens without sources reaches a bad level' % pop)
    if 'EXPOSED' in first and first['EXPOSED'] < 25:
        err('a city of %d reaches the lowest level after only %d turns' % (pop, first['EXPOSED']))
    if 'UNREADY' in first and first['UNREADY'] < 8:
        err('a city of %d is Unready after only %d turns' % (pop, first['UNREADY']))

print('== simulation: what sources buy (resting value after 400 turns, level)')
for pop, src, label in ((40, 2, 'Earth 40, one small'), (40, 9, 'Earth 40, 2 small + 1 medium'),
                        (40, 24, 'Earth 40, 2 small + 2 medium + 1 large'),
                        (40, 70, 'Earth 40, all twenty sources of five threads (about 70)'),
                        (340, 34, 'space 340, 34 (break-even)'), (340, 50, 'space 340, 2 large + 4 medium + 5 small'),
                        (340, 110, 'space 340, 110'), (450, 60, 'space 450, 60')):
    v, first, trace = run(pop, src)
    print('  %-58s rest %6d  %-10s  (reached after %s turns)' % (label, v, level_of(v),
                                                                first.get(level_of(v), '-')))

print('== simulation: space city with its space source building (alone, no other sources)')
for pop in (40, 100, 200, 280, 340, 450):
    v, first, trace = None, {}, []
    v = 0
    for t in range(1, 401):
        v = step(v, pop, 0, True)
        first.setdefault(level_of(v), t)
    print('  pop %4d: source %3d, drain %3d -> rests at %5d  %-9s (reached after %s turns)'
          % (pop, cdiv(pop, space_div), -cdiv(pop, divisor), v, level_of(v), first.get(level_of(v), '-')))
    if pop >= 280 and v < 100:
        err('space source does not lift a %d city out of the red' % pop)

print('== the player\'s size-340 space city, first 50 turns after the install (no penalty buildings in space)')
print('   turn   no source   source built on turn 1   source built on turn 20')
va = vb = vc = 0
for t in range(1, 51):
    va = step(va, 340, 0)
    vb = step(vb, 340, 0, True)
    vc = step(vc, 340, 0, t > 20)
    if t in (1, 5, 10, 15, 20, 25, 30, 40, 50):
        print('   %4d   %9d   %9d %-12s   %9d %-12s' % (t, va, vb, level_of(vb, True), vc, level_of(vc, True)))

# 5. cross-batch survey --------------------------------------------------------------------------------------
print('== other staged batches: sources of PROPERTY_HZ_PREPAREDNESS')
found = 0
for path in glob.glob(os.path.join(STAGING, '*', 'Modules', '**', '*.xml'), recursive=True):
    if os.sep + 'YP' + os.sep in path:
        continue
    try:
        root = strip_ns(ET.parse(path).getroot())
    except ET.ParseError:
        continue
    for owner in root.iter():
        if owner.tag not in ('BuildingInfo', 'SpecialistInfo', 'CivicInfo', 'UnitInfo', 'PromotionInfo'):
            continue
        for s in owner.findall('PropertyManipulators/PropertySource'):
            if s.findtext('PropertyType') != 'PROPERTY_HZ_PREPAREDNESS':
                continue
            found += 1
            amt = (s.findtext('iAmountPerTurn') or '').strip()
            where = '%s %s' % (os.path.relpath(path, STAGING).split(os.sep)[0], owner.findtext('Type'))
            print('  %-60s %s' % (where, amt))
            if owner.tag == 'SpecialistInfo' and s.findtext('GameObjectType') != 'GAMEOBJECT_CITY':
                notes.append('%s: a specialist source needs GameObjectType CITY (CvCityAI.cpp 749)' % where)
            if owner.tag == 'BuildingInfo':
                if amt not in ('2', '5', '10'):
                    notes.append('%s: amount %s is not 2 / 5 / 10' % (where, amt))
                if s.find('GameObjectType') is not None or s.find('RelationType') is not None:
                    notes.append('%s: GameObjectType / RelationType on a building source' % where)
            if s.find('PropertySourceType') is None or \
                    s.findtext('PropertySourceType') != 'PROPERTYSOURCE_CONSTANT':
                notes.append('%s: not a PROPERTYSOURCE_CONSTANT' % where)
print('  %d found' % found)
for n in notes:
    print('  NOTE (other batch): ' + n)

print('---- verify_yp: %d errors' % len(errors))
for e in errors:
    print('  ERROR ' + e)
sys.exit(1 if errors else 0)
