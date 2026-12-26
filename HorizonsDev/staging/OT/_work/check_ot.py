# -*- coding: utf-8 -*-
"""Cross checks for batch OT that hz_validate.py does not make, and the yield tables for the notes.

    python check_ot.py            checks + tables (markdown) on stdout

Checks: every improvement has a build and an art define; every build has a unit; chain integrity (upgrade target
exists, same terrains, later-or-equal tech, an upgrade time); no tech twice in one ladder; rung techs enabled and not
earlier than the improvement; build tech == improvement tech; iTime < 10000 (AI limit); merge entries touch only
Type / Builds / FormationType and their targets do not use a tag CvUnitInfo::copyNonDefaults forgets; building
references; pedia word counts; no shown text says "archipelago" or "Assembly Hall" (review renames); a stage that grows
names its next stage, the tech that growth needs and that the tile must be worked.
"""
import os, io, json, re, sys
from lxml import etree

MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
HZ = os.path.join(MOD, 'HorizonsDev')
OT = os.path.join(HZ, 'staging', 'OT')
M = os.path.join(OT, 'Modules', 'Horizons')
R = json.load(io.open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
TECH = R['techs']
P2K = os.path.join(MOD, 'Assets', 'Modules', 'Pepper2000')
problems = []


def bad(msg):
    problems.append(msg)


def ln(e):
    return e.tag.rsplit('}', 1)[-1] if isinstance(e.tag, str) else None


def parse(path):
    return etree.parse(path, etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()


def entries(path, tag):
    out = []
    for e in parse(path).iter():
        if ln(e) == tag:
            out.append(dict((ln(c), c) for c in e if ln(c)))
    return out


def t(d, k, default=None):
    return (d[k].text or '').strip() if k in d else default


def x_of(tech):
    return TECH[tech]['x']


def improvement(d):
    base = [int(c.text) for c in d['YieldChanges']] if 'YieldChanges' in d else []
    base += [0] * (3 - len(base))
    rungs = []
    if 'TechYieldChanges' in d:
        for r in d['TechYieldChanges']:
            if ln(r) != 'TechYieldChange':
                continue
            rd = dict((ln(c), c) for c in r if ln(c))
            ys = [int(c.text) for c in rd['TechYields']]
            ys += [0] * (3 - len(ys))
            rungs.append((rd['PrereqTech'].text.strip(), ys))
    terr = []
    if 'TerrainMakesValids' in d:
        for tv in d['TerrainMakesValids']:
            if ln(tv) == 'TerrainMakesValid':
                td = dict((ln(c), c) for c in tv if ln(c))
                if td['bMakesValid'].text.strip() == '1':
                    terr.append(td['TerrainType'].text.strip())
    return dict(type=t(d, 'Type'), tech=t(d, 'PrereqTech'), base=base, rungs=rungs, terr=sorted(terr),
                up=t(d, 'ImprovementUpgrade'), pill=t(d, 'ImprovementPillage'), uptime=int(t(d, 'iUpgradeTime', '0')),
                art=t(d, 'ArtDefineTag'), outside=t(d, 'bOutsideBorders', '0'), desc=t(d, 'Description'), pedia=t(d, 'Civilopedia'))


def at(imp, x):
    """Improvement yield with every tech of grid column <= x; None before the improvement's own tech."""
    if x_of(imp['tech']) > x:
        return None
    y = list(imp['base'])
    for tech, ys in imp['rungs']:
        if x_of(tech) <= x:
            y = [a + b for a, b in zip(y, ys)]
    return y


def fmt(y):
    return '-' if y is None else '%d/%d/%d' % tuple(y)


def aiv(y):
    """CvValueService::CalculateCityPlotValue via OutputRatios::CalculateOutputValue: 10 food + 8 production + 6 commerce
    (terrain 0/0/1 adds the same 6 to every candidate, so it is left out)."""
    return None if y is None else 10 * y[0] + 8 * y[1] + 6 * y[2]


# ------------------------------------------------------------------ load
mine = dict((i['type'], i) for i in map(improvement, entries(os.path.join(M, 'Horizons_OT_CIV4ImprovementInfos.xml'), 'ImprovementInfo')))
live = dict((i['type'], i) for i in map(improvement, entries(os.path.join(P2K, 'P2K_CIV4ImprovementInfos.xml'), 'ImprovementInfo')))
builds = entries(os.path.join(M, 'Horizons_OT_CIV4BuildInfos.xml'), 'BuildInfo')
arts = dict((t(a, 'Type'), a) for a in entries(os.path.join(M, 'Horizons_OT_CIV4ArtDefines_Improvement.xml'), 'ImprovementArtInfo'))
units = entries(os.path.join(M, 'zDepend_Horizons_OT_CIV4UnitInfos.xml'), 'UnitInfo')
bldgs = entries(os.path.join(M, 'Horizons_OT_CIV4BuildingInfos.xml'), 'BuildingInfo')
text = {}
for e in parse(os.path.join(OT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_OT_CIV4GameText.xml')).iter():
    if ln(e) == 'TEXT':
        d = dict((ln(c), c) for c in e if ln(c))
        text[d['Tag'].text.strip()] = d['English'].text.strip()
art_catalog = set(json.load(io.open(os.path.join(HZ, 'tools', 'art_catalog.json'), encoding='utf-8')).keys())

# ------------------------------------------------------------------ improvements
for k, i in sorted(mine.items()):
    if not TECH[i['tech']]['enabled']:
        bad('%s: PrereqTech %s disabled' % (k, i['tech']))
    seen = set()
    for tech, ys in i['rungs']:
        if tech in seen:
            bad('%s: tech %s twice in the ladder (the loader keeps only the last)' % (k, tech))
        seen.add(tech)
        if tech not in TECH or not TECH[tech]['enabled']:
            bad('%s: rung tech %s unknown or disabled' % (k, tech))
        elif x_of(tech) < x_of(i['tech']):
            bad('%s: rung %s (x%d) is earlier than the improvement (x%d)' % (k, tech, x_of(tech), x_of(i['tech'])))
        if min(ys) < 0:
            bad('%s: negative rung at %s' % (k, tech))
    if i['art'] not in arts:
        bad('%s: art define %s missing' % (k, i['art']))
    for key in (i['desc'], i['pedia']):
        if key not in text:
            bad('%s: text key %s missing' % (k, key))
    if i['up']:
        u = mine.get(i['up'])
        if u is None:
            bad('%s: upgrade target %s is not in this batch' % (k, i['up']))
        else:
            if i['uptime'] <= 0:
                bad('%s: has an upgrade but no iUpgradeTime (CvGame::getImprovementUpgradeTime returns 0 -> never upgradable)' % k)
            if u['terr'] != i['terr']:
                bad('%s: upgrade %s is valid on other terrains %s vs %s' % (k, i['up'], u['terr'], i['terr']))
            if x_of(u['tech']) < x_of(i['tech']):
                bad('%s: upgrade %s unlocks earlier' % (k, i['up']))
            if u['pill'] != k:
                bad('%s: upgrade %s does not pillage back to it' % (k, i['up']))
            # the upgrade must never lose yield, whatever the techs
            for x in range(x_of(u['tech']), 138):
                a, b = at(i, x), at(u, x)
                if any(bb < aa for aa, bb in zip(a, b)):
                    bad('%s -> %s loses yield at x%d: %s -> %s' % (k, i['up'], x, fmt(a), fmt(b)))
    elif i['uptime']:
        bad('%s: iUpgradeTime without ImprovementUpgrade' % k)

# ------------------------------------------------------------------ builds
by_imp = {}
for b in builds:
    bt, it = t(b, 'Type'), t(b, 'ImprovementType')
    by_imp.setdefault(it, []).append(bt)
    if it not in mine:
        bad('%s: improvement %s is not in this batch' % (bt, it))
        continue
    if t(b, 'PrereqTech') != mine[it]['tech']:
        bad('%s: PrereqTech %s differs from the improvement tech %s' % (bt, t(b, 'PrereqTech'), mine[it]['tech']))
    if not (0 < int(t(b, 'iTime')) < 10000):
        bad('%s: iTime %s (must be 1..9999: GetFastestBuildForImprovementType ignores builds of 10000 or more)' % (bt, t(b, 'iTime')))
    if t(b, 'Description') not in text:
        bad('%s: text key missing' % bt)
    want_btn = 'Art/Interface/Buttons/Horizons/%s.dds' % it[len('IMPROVEMENT_'):].lower()
    if t(b, 'Button') != want_btn:
        bad('%s: Button %s, expected %s' % (bt, t(b, 'Button'), want_btn))
for k in mine:
    if k not in by_imp:
        bad('%s: no build creates it (invisible to CvCityAI::AI_findBestImprovementForPlot; only reachable by growth)' % k)
all_builds = set(t(b, 'Type') for b in builds)

# ------------------------------------------------------------------ art defines
for k, a in arts.items():
    imp = 'IMPROVEMENT_' + k[len('ART_DEF_IMPROVEMENT_'):]
    if imp not in mine:
        bad('%s: no improvement uses it' % k)
    want_btn = 'Art/Interface/Buttons/Horizons/%s.dds' % k[len('ART_DEF_IMPROVEMENT_'):].lower()
    if t(a, 'Button') != want_btn:
        bad('%s: Button %s, expected %s' % (k, t(a, 'Button'), want_btn))
    for tag in ('NIF', 'KFM'):
        v = t(a, tag)
        if v and v.replace('\\', '/').lower() not in art_catalog:
            bad('%s: %s %s not in the art catalogue' % (k, tag, v))

# ------------------------------------------------------------------ units (merge entries)
FORGOTTEN = ('ExtraHoverText', 'iAttackCombatModifier', 'iDefenseCombatModifier', 'CivilizationNames')
p2k_units = dict((t(u, 'Type'), u) for u in entries(os.path.join(P2K, 'P2K_CIV4UnitInfos.xml'), 'UnitInfo'))
carried = set()
for u in units:
    ut = t(u, 'Type')
    extra = sorted(set(u) - set(['Type', 'Builds', 'FormationType']))
    if extra:
        bad('%s: merge entry restates %s' % (ut, extra))
    liveu = p2k_units.get(ut)
    if liveu is None:
        bad('%s: not a P2K unit' % ut)
        continue
    if 'bForceOverwrite' in liveu:
        bad('%s: live entry has bForceOverwrite' % ut)
    for f in FORGOTTEN:
        if f in liveu:
            bad('%s: live entry uses <%s>, which copyNonDefaults does not restore' % (ut, f))
    if t(liveu, 'FormationType') != t(u, 'FormationType'):
        bad('%s: FormationType %s differs from the live %s' % (ut, t(u, 'FormationType'), t(liveu, 'FormationType')))
    if t(liveu, 'DefaultUnitAI') != 'UNITAI_WORKER':
        bad('%s: not a worker' % ut)
    if not TECH[t(liveu, 'PrereqTech')]['enabled']:
        bad('%s: its tech is disabled' % ut)
    mineb = [c.text.strip() for c in u['Builds']]
    for b in mineb:
        if b not in all_builds:
            bad('%s: build %s is not in this batch' % (ut, b))
        carried.add(b)
    liveb = [c.text.strip() for c in liveu['Builds']]
    print('unit %-22s x%-3d live builds %2d + OT %d  cats: %s' % (ut, x_of(t(liveu, 'PrereqTech')), len(liveb), len(mineb),
          ' '.join(c.text.strip()[12:] for c in liveu['MapCategoryTypes'])))
for b in sorted(all_builds - carried):
    bad('%s: no unit carries this build' % b)

# ------------------------------------------------------------------ buildings
for b in bldgs:
    bt = t(b, 'Type')
    for blk in ('PrereqOrImprovement', 'ImprovementFreeSpecialists'):
        if blk in b:
            for c in b[blk].iter():
                if ln(c) == 'ImprovementType' and c.text.strip() not in mine:
                    bad('%s: %s names %s, not in this batch' % (bt, blk, c.text.strip()))
    if 'PrereqOrImprovement' in b:
        for c in b['PrereqOrImprovement']:
            imp = mine[c.text.strip()]
            if x_of(imp['tech']) > x_of(t(b, 'PrereqTech')):
                bad('%s: needs %s which unlocks later' % (bt, imp['type']))
    for key in ('Description', 'Civilopedia', 'Strategy'):
        if t(b, key) not in text:
            bad('%s: text key %s missing' % (bt, t(b, key)))
    cost = int(t(b, 'iCost'))
    x = x_of(t(b, 'PrereqTech'))
    house = 6055 + 100 * (x - 111) if x <= 122 else 10855 + 400 * (x - 124)
    print('building %-34s x%d %s cost %d (FutureBuildings12 column value %d)' % (bt, x, t(b, 'PrereqTech'), cost, house))
    if cost != house:
        bad('%s: iCost %d is not the FutureBuildings12 column value %d' % (bt, cost, house))

# ------------------------------------------------------------------ text
print()
for k, v in sorted(text.items()):
    if k.endswith('_PEDIA') or k.endswith('_STRATEGY'):
        n = len(v.split())
        lo, hi = (50, 110) if '_IMPROVEMENT_' in k else ((60, 160) if k.endswith('_PEDIA') else (10, 80))
        flag = '' if lo <= n <= hi else '   <-- outside %d..%d' % (lo, hi)
        print('words %3d  %s%s' % (n, k, flag))
        if flag:
            bad('%s: %d words' % (k, n))
    if re.search(r'[^\x20-\x7e]', v):
        bad('%s: non-ASCII or control character' % k)
    if '%' in v:
        bad('%s: percent sign' % k)
    # review of 2026-11-12: the top habitat stage is DISPLAYED as "Habitat Flotilla" (its Types keep ARCHIPELAGO), because
    # "Habitat Archipelago" was too close to OH's building "Cylinder Archipelago"; and OH's "Habitat Assembly Hall" is now
    # "Habitat Council Hall" - no OT text may name either old form
    shown = re.sub(r'\[LINK=[A-Z0-9_]+\]', '', v)                  # the link target is a Type, not shown
    if re.search(r'(?i)archipelago', shown):
        bad('%s: shows the word "archipelago" (the display name is Habitat Flotilla)' % k)
    if re.search(r'(?i)assembly hall', shown):
        bad('%s: names the Habitat Assembly Hall (renamed Habitat Council Hall)' % k)

# growth: a text that describes a stage must say what the engine requires - the tile worked AND the next stage's own tech
for imp in mine.values():
    if not imp['up']:
        continue
    nxt = mine[imp['up']]
    ped = text.get(imp['pedia'], '')
    for need, what in ((text[nxt['desc']], 'the stage it grows into'), (TECH[nxt['tech']]['desc'], 'the tech that growth needs'),
                       ('city works', 'that the tile must be worked')):
        if need not in ped:
            bad('%s: does not name %s (%s)' % (imp['pedia'], what, need))

# ------------------------------------------------------------------ tables
COLS = [108, 111, 115, 117, 121, 122, 124, 126, 129, 132, 133, 134, 135, 137]
ERA = {108: 'Nanotech', 111: 'Transhuman', 115: 'Transhuman', 117: 'Transhuman', 121: 'Transhuman', 122: 'end Transhuman', 124: 'Stellar',
       126: 'Stellar', 129: 'Stellar', 132: 'Stellar', 133: 'Stellar', 134: 'Stellar', 135: 'Stellar', 137: 'capstone'}


def table(title, rows, value=False):
    print('\n' + title + '\n')
    print('| column | ' + ' | '.join(n for n, _ in rows) + ' |')
    print('|---|' + '---|' * len(rows))
    for x in COLS:
        cells = []
        for _, imp in rows:
            y = at(imp, x)
            cells.append(('-' if y is None else str(aiv(y))) if value else fmt(y))
        print('| x%d %s | %s |' % (x, ERA[x], ' | '.join(cells)))


# column labels are the display names from the game text (IMPROVEMENT_HZ_HABITAT_ARCHIPELAGO is shown as "Habitat Flotilla")
H = [(text[mine[k]['desc']], mine[k]) for k in ('IMPROVEMENT_HZ_HABITAT_OUTPOST', 'IMPROVEMENT_HZ_HABITAT_CLUSTER',
                                                'IMPROVEMENT_HZ_HABITAT_ARCHIPELAGO', 'IMPROVEMENT_HZ_MIRROR_SWARM')]
L = [('Space Solar Array', live['IMPROVEMENT_SPACE_SOLAR_ARRAY']), ('Cislunar Expansion Module', live['IMPROVEMENT_CISLUNAR_EXPANSION_MODULE']),
     ('Solar Concentrator', live['IMPROVEMENT_SOLAR_CONCENTRATOR']), ('Solar Trading Post', live['IMPROVEMENT_SOLAR_TRADING_POST']),
     ('Satellite Station', live['IMPROVEMENT_SATELLITE_STATION']), ('Arcology Moon', live['IMPROVEMENT_ARCOLOGY_MOON'])]
table('### OT improvements, food / production / commerce with every tech up to the column (terrain adds 0/0/1)', H)
table('### Live open-space improvements, same reading', L)
table('### What the AI and automated workers see: 10 x food + 8 x production + 6 x commerce', H + L, value=True)

print('\n### Ladders')
for n, imp in H:
    print('- %s: base %s at %s (x%d)%s; %s' % (n, fmt(imp['base']), imp['tech'][5:], x_of(imp['tech']),
          ', grows in %d turns' % imp['uptime'] if imp['uptime'] else '',
          '; '.join('+%s %s (x%d)' % (fmt(ys), tech[5:], x_of(tech)) for tech, ys in sorted(imp['rungs'], key=lambda r: x_of(r[0])))))

print('\nPROBLEMS: %d' % len(problems))
for p in problems:
    print('  ! ' + p)
sys.exit(1 if problems else 0)
