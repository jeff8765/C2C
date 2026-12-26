# -*- coding: utf-8 -*-
"""Checker for batch WT (rules the general validator does not know).

    python verify_wt.py

1. improvements: valid ONLY on TERRAIN_GREEN_MARS / TERRAIN_GREEN_MOON, one build each (same tech, iTime < 10000), upgrade
   targets inside the batch and valid on the same terrains, growing stages name the next stage, its technology and the
   working city in their pedia, no military / _PLATY_ / graphical-only;
2. builds: every build sits on a unit merge entry whose live unit can stand on the improvement's terrain; merge entries
   carry only Type, Builds, FormationType (= FORMATION_TYPE_DEFAULT);
3. buildings: a green gate (PrereqOrTerrain with green terrains only, or PrereqOrImprovement with WT improvements only,
   whose technology is not later than the building's), map categories MARTIAN / LUNAR matching the gate, cost = the
   cost table at the technology's cost column, iHurryCostModifier 10000, TerrainYieldChanges on green terrains only,
   no ImprovementYieldChanges (read but never applied by this DLL: CvCity.cpp 5130-5138 is commented out);
4. texts: ASCII, no percent sign / brackets / ampersand / long dash, lengths, every key present;
5. the AI's choice (10 F + 8 P + 6 C, CvCityAI::AI_findBestImprovementForPlot) on flat and hill plots of green Mars and
   green Moon in EVERY downward-closed set of the late technologies that change a value: which improvement wins, by how
   much, and that a WT improvement that wins or comes second is at least 12 points from its neighbour;
6. names (names_wt.py).
"""
import os, io, re, sys, itertools
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
WT = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(WT))
sys.path.insert(0, HERE)
import gen_wt as G
import live_green as LG
import names_wt

M = os.path.join(WT, 'Modules', 'Horizons')
PROBLEMS = []


def bad(msg):
    PROBLEMS.append(msg)
    print('PROBLEM: ' + msg)


def ln(e):
    return e.tag.rsplit('}', 1)[-1] if isinstance(e.tag, str) else None


def parse(f):
    return etree.parse(os.path.join(M, f), etree.XMLParser(remove_comments=True)).getroot()


def kids(e):
    return dict((ln(c), c) for c in e if ln(c))


GREEN = (G.GM, G.GL)
CAT_OF = {G.GM: 'MAPCATEGORY_MARTIAN', G.GL: 'MAPCATEGORY_LUNAR'}
TECH_NAME = {G.PT: 'Planetary Terraforming', G.LT: 'Lunar Terraforming', G.CP: 'Cosmic Perspective',
             G.AR: 'Adaptive Radiation', G.ECO: 'Ecosynthesis', G.GS: 'Guided Succession'}

# ------------------------------------------------------------------ 1. improvements
imps = {}
for e in parse('Horizons_WT_CIV4ImprovementInfos.xml'):
    if ln(e) != 'ImprovementInfo':
        continue
    d = kids(e)
    t = d['Type'].text
    terr = [kids(r)['TerrainType'].text for r in d['TerrainMakesValids']]
    imps[t] = dict(d=d, terr=terr, tech=d['PrereqTech'].text)
    if set(terr) - set(GREEN) or not terr:
        bad('%s valid on %s (green terrains only)' % (t, terr))
    for k in ('bMilitaryStructure', 'bGraphicalOnly', 'bOutsideBorders'):
        if k in d:
            bad('%s carries %s' % (t, k))
    if '_PLATY_' in t:
        bad('%s contains _PLATY_' % t)
    if 'iUpgradeTime' in d and 'ImprovementUpgrade' not in d:
        bad('%s has iUpgradeTime but no upgrade' % t)
spec_by_type = dict((G.imp_type(e['key']), e) for e in G.IMP)
for t, v in imps.items():
    d = v['d']
    if 'ImprovementUpgrade' in d:
        u = d['ImprovementUpgrade'].text
        if u not in imps:
            bad('%s upgrades to %s, not in the batch' % (t, u))
        elif set(imps[u]['terr']) != set(v['terr']):
            bad('%s upgrades to %s on other terrains' % (t, u))
        else:
            ped = spec_by_type[t]['pedia']
            nxt = spec_by_type[u]
            if nxt['name'] not in ped or TECH_NAME[nxt['tech']] not in ped or 'city works' not in ped:
                bad('%s pedia must name %s, %s and "a city works"' % (t, nxt['name'], TECH_NAME[nxt['tech']]))
    if 'ImprovementPillage' in d and d['ImprovementPillage'].text not in imps:
        bad('%s pillages to an unknown improvement' % t)

# ------------------------------------------------------------------ 2. builds and units
builds = {}
for e in parse('Horizons_WT_CIV4BuildInfos.xml'):
    if ln(e) != 'BuildInfo':
        continue
    d = kids(e)
    builds[d['Type'].text] = d
    imp = d['ImprovementType'].text
    if imp not in imps:
        bad('%s builds unknown %s' % (d['Type'].text, imp))
        continue
    if d['PrereqTech'].text != imps[imp]['tech']:
        bad('%s tech differs from its improvement' % d['Type'].text)
    if int(d['iTime'].text) >= 10000:
        bad('%s iTime >= 10000 (the AI never picks it)' % d['Type'].text)
if sorted(b['ImprovementType'].text for b in builds.values()) != sorted(imps):
    bad('not exactly one build per improvement')

LIVE_UNIT_CATS = {'UNIT_MARTIAN_WORKER': ['MAPCATEGORY_MARTIAN'], 'UNIT_LUNAR_WORKER': ['MAPCATEGORY_LUNAR'],
                  'UNIT_CONSTRUCTION_SHIP': ['MAPCATEGORY_EARTH', 'MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_LUNAR',
                                             'MAPCATEGORY_SOLAR_SYSTEM', 'MAPCATEGORY_MARTIAN', 'MAPCATEGORY_VENUSIAN']}
carried = {}
for e in parse('zDepend_Horizons_WT_CIV4UnitInfos.xml'):
    if ln(e) != 'UnitInfo':
        continue
    d = kids(e)
    u = d['Type'].text
    if set(d) != set(['Type', 'Builds', 'FormationType']) or d['FormationType'].text != 'FORMATION_TYPE_DEFAULT':
        bad('%s merge entry carries %s' % (u, sorted(d)))
    for b in d['Builds']:
        bt = b.text
        if bt not in builds:
            bad('%s gets unknown build %s' % (u, bt))
            continue
        imp = builds[bt]['ImprovementType'].text
        if not any(CAT_OF[tr] in LIVE_UNIT_CATS[u] for tr in imps[imp]['terr']):
            bad('%s cannot stand where %s is built' % (u, bt))
        carried.setdefault(bt, []).append(u)
for bt, d in builds.items():
    imp = d['ImprovementType'].text
    for tr in imps[imp]['terr']:
        if not any(CAT_OF[tr] in LIVE_UNIT_CATS[u] for u in carried.get(bt, [])):
            bad('%s: no worker carries it on %s' % (bt, tr))

# ------------------------------------------------------------------ 3. buildings
for e in parse('Horizons_WT_CIV4BuildingInfos.xml'):
    if ln(e) != 'BuildingInfo':
        continue
    d = kids(e)
    t = d['Type'].text
    spec = [s for s in G.SPEC if 'BUILDING_' + s['key'] == t][0]
    cats = [c.text for c in d['MapCategoryTypes']]
    if set(cats) - set(CAT_OF.values()):
        bad('%s map categories %s' % (t, cats))
    gate_terr = []
    if 'PrereqOrTerrain' in d:
        for p in d['PrereqOrTerrain']:
            tt = kids(p)['TerrainType'].text
            gate_terr.append(tt)
            if tt not in GREEN:
                bad('%s gates on non-green %s' % (t, tt))
    if 'PrereqOrImprovement' in d:
        for p in d['PrereqOrImprovement']:
            it = p.text
            if it not in imps:
                bad('%s gates on non-WT improvement %s' % (t, it))
                continue
            gate_terr += imps[it]['terr']
            if G.COST_COL[imps[it]['tech']] > G.COST_COL[d['PrereqTech'].text]:
                bad('%s needs %s, whose technology comes later' % (t, it))
    if not gate_terr:
        bad('%s has no green gate' % t)
    for c in cats:
        if not any(CAT_OF[tr] == c for tr in gate_terr):
            bad('%s: category %s but no gate terrain of that body' % (t, c))
    if int(d['iCost'].text) != G.cost(d['PrereqTech'].text, spec['kind']):
        bad('%s cost %s != table %d' % (t, d['iCost'].text, G.cost(d['PrereqTech'].text, spec['kind'])))
    if d['iHurryCostModifier'].text != '10000':
        bad('%s iHurryCostModifier' % t)
    if 'ImprovementYieldChanges' in d:
        bad('%s uses ImprovementYieldChanges (dead in this DLL)' % t)
    if 'TerrainYieldChanges' in d:
        for p in d['TerrainYieldChanges']:
            if kids(p)['TerrainType'].text not in GREEN:
                bad('%s TerrainYieldChanges off green terrain' % t)
    if spec['kind'] == 'WW':
        for k in ('MovieDefineTag', 'bNukeImmune', 'iMaxGlobalInstances'):
            if k not in d:
                bad('%s WW lacks %s' % (t, k))
    for k in ('Strategy', 'Flavors', 'ArtDefineTag'):
        if k not in d:
            bad('%s lacks %s' % (t, k))

# ------------------------------------------------------------------ 4. texts
txt = io.open(os.path.join(WT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_WT_CIV4GameText.xml'), 'rb').read()
try:
    txt.decode('ascii')
except UnicodeDecodeError:
    bad('GameText not ASCII')
txt = txt.decode('ascii', 'replace')
keys = dict(re.findall(r'<Tag>([^<]*)</Tag>\s*<English>([^<]*)</English>', txt))
need = set()
for f, kind in (('Horizons_WT_CIV4ImprovementInfos.xml', 'ImprovementInfo'), ('Horizons_WT_CIV4BuildInfos.xml', 'BuildInfo'),
                ('Horizons_WT_CIV4BuildingInfos.xml', 'BuildingInfo')):
    for e in parse(f):
        d = kids(e)
        for k in ('Description', 'Civilopedia', 'Strategy'):
            if k in d:
                need.add(d[k].text)
for k in sorted(need - set(keys)):
    bad('text key missing: ' + k)
for k, v in keys.items():
    if re.search(r'[%<>&]|--', v):
        bad('%s has a forbidden character' % k)
    n = len(v.split())
    if k.endswith('_PEDIA'):
        lo, hi = (90, 170) if any(('BUILDING_' + s['key']) in k and s['kind'] == 'WW' for s in G.SPEC) else (60, 135)
        if not lo <= n <= hi:
            bad('%s: %d words (want %d-%d)' % (k, n, lo, hi))
    if k.endswith('_STRATEGY') and not 12 <= n <= 60:
        bad('%s: %d words' % (k, n))
for s in G.SPEC:
    if s['strategy'].count('. ') > 2:
        bad('%s strategy longer than two sentences' % s['key'])

# ------------------------------------------------------------------ 5. AI choice in every research state
T = LG.tree()
live = LG.all_live()
mine = LG.load_imps(os.path.join(M, 'Horizons_WT_CIV4ImprovementInfos.xml'))
flat_only = set(k for k, v in live.items() if v['flags'].get('bRequiresFlatlands') == '1')
flat_only |= set(G.imp_type(e['key']) for e in G.IMP if e['flat'])
# certain prerequisites (AND + single OR + common ancestors of all ORs), as OT\_work\ai_paths.py
_sure = {}


def sure(t):
    if t in _sure:
        return _sure[t]
    _sure[t] = set([t])
    s = set([t])
    if t == G.GS:
        s |= sure(G.PT)          # draft: Planetary Terraforming (and Astroecology) -> Guided Succession
    elif t in T:
        d = T[t]
        for a in d['and_prereqs'].split():
            s |= sure(a)
        ors = d['or_prereqs'].split()
        if len(ors) == 1:
            s |= sure(ors[0])
        elif ors:
            common = None
            for o in ors:
                common = set(sure(o)) if common is None else common & sure(o)
            s |= common
        if t == G.AR:
            s |= sure(G.GS)      # draft: Guided Succession -> Adaptive Radiation
    _sure[t] = s
    return s


late = [G.GS, G.LT, G.CP, G.AR, G.ECO, 'TECH_DATA_ARCHIVAL', 'TECH_TELEPORTATION', 'TECH_MEGASTRONG_ALLOYS', G.SE, G.KA]
base_known = set()
for t in (G.PT, 'TECH_COLONY_ARCOLOGY', 'TECH_PARATERRAFORMING', 'TECH_LUNAR_MEGASTRUCTURES', 'TECH_SOLAR_ORDNANCE',
          'TECH_EXTRATERRESTRIAL_AGRICULTURE'):
    base_known |= sure(t)
# every live / WT rung tech at or before Planetary Terraforming's column is taken as known (they are prerequisites
# of the greening in practice: PT sits at grid x137, they lie at x113-x136)
for v in list(live.values()) + list(mine.values()):
    for t in list(v['rungs']) + [v['tech']]:
        if t in T and int(T[t]['iGridX']) <= int(T[G.PT]['iGridX']):
            base_known.add(t)
states = set()
for r in range(len(late) + 1):
    for combo in itertools.combinations(late, r):
        k = set(base_known)
        for t in combo:
            k |= sure(t)
        k &= set(late) | base_known
        states.add(frozenset(k))
print('AI check: %d research states after Planetary Terraforming' % len(states))
allimps = dict(live)
allimps.update(mine)
ladder = {}
worst = {}
for terr in GREEN:
    for hills in (False, True):
        for st in states:
            rows = []
            for k, v in allimps.items():
                if terr not in v['terr'] or 'bGraphicalOnly' in v['flags'] or v['flags'].get('bMilitaryStructure') == '1':
                    continue
                if hills and k in flat_only:
                    continue
                if v['tech'] not in st and not (v['tech'] in T and v['tech'] in base_known):
                    continue
                y = LG.yields_at(v, st)
                rows.append((LG.value(y), k))
            rows.sort(reverse=True)
            if len(rows) < 2:
                continue
            (v1, k1), (v2, k2) = rows[0], rows[1]
            key = (terr, hills, tuple(sorted(t.replace('TECH_', '')[:8] for t in st & set(late))))
            ladder[key] = (k1, v1, k2, v2)
            if (k1 in mine or k2 in mine) and v1 - v2 < 12:
                bad('AI near-tie on %s%s with %s: %s %d vs %s %d' % (terr, ' hills' if hills else '', sorted(st & set(late)),
                                                                     k1, v1, k2, v2))
            w = worst.get((terr, hills, k1))
            if w is None or v1 - v2 < w[0]:
                worst[(terr, hills, k1)] = (v1 - v2, k2, sorted(t.replace('TECH_', '') for t in st & set(late)))
print('winners (plot kind, improvement): smallest lead, over whom, in which state')
for (terr, hills, k1), (gap, k2, st) in sorted(worst.items()):
    print('  %-18s %-5s %-36s lead %3d over %-34s %s' % (terr.replace('TERRAIN_', ''), 'hills' if hills else 'flat',
                                                          k1.replace('IMPROVEMENT_', ''), gap, k2.replace('IMPROVEMENT_', ''),
                                                          ' '.join(st)))
# the intended ladder on flat green Mars
want = [(set([G.GS]), 'IMPROVEMENT_HZ_OPEN_SKY_FIELDS'), (set([G.AR]), 'IMPROVEMENT_HZ_STEPPE_FARMSTEAD'),
        (set([G.ECO]), 'IMPROVEMENT_HZ_STEPPE_FARMSTEAD'), (set([G.SE]), 'IMPROVEMENT_HZ_STEPPE_FARMSTEAD'),
        (set([G.KA]), 'IMPROVEMENT_HZ_STEPPE_FARMSTEAD')]
for need_t, imp in want:
    for (terr, hills, st), (k1, v1, k2, v2) in ladder.items():
        names = set('TECH_' + s for s in st)
        full = set()
        for t in late:
            if t.replace('TECH_', '')[:8] in st:
                full.add(t)
        if terr == G.GM and not hills and need_t <= full:
            hi = [t for t in (G.KA, G.SE, G.ECO, G.AR, G.GS) if t in full][0]
            if hi in need_t and k1 != imp:
                bad('flat green Mars with %s: AI picks %s, not %s' % (sorted(full), k1, imp))

# ------------------------------------------------------------------ 6. names
if names_wt.check(G.all_names(), G.all_types()):
    bad('name clashes')

print('verify_wt: %d PROBLEMS' % len(PROBLEMS))
