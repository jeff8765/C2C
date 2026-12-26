# -*- coding: utf-8 -*-
"""What will the AI (and automated workers) put on an open-space tile, in EVERY research order?

CvCityAI::AI_findBestImprovementForPlot values a candidate improvement at 10 food + 8 production + 6 commerce of
(terrain + improvement with the techs the team has now) and a worker only acts when that beats the tile's present
value (CvUnitAI::AI_bestCityBuild: value > 0).  This script walks every reachable set of the relevant techs (down-closed
under the prerequisites that are certain: AND prereqs, single OR prereqs, common ancestors of all OR branches) and
follows the tile from "empty" through every possible research order.  It reports
  * every improvement sequence a tile can go through, per zone,
  * every "flip-flop" (an improvement replaced and later built again on the same tile),
  * the smallest margin by which a live improvement stays ahead of an OT one where that matters.

    python ai_paths.py
"""
import os, io, json, sys, collections
from lxml import etree

MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
HZ = os.path.join(MOD, 'HorizonsDev')
M = os.path.join(HZ, 'staging', 'OT', 'Modules', 'Horizons')
P2K = os.path.join(MOD, 'Assets', 'Modules', 'Pepper2000')


def ln(e):
    return e.tag.rsplit('}', 1)[-1] if isinstance(e.tag, str) else None


def parse(path):
    return etree.parse(path, etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()


# ---------------------------------------------------------------- tech tree
T = {}
for e in parse(os.path.join(MOD, 'Assets', 'XML', 'Technologies', 'CIV4TechInfos.xml')).iter():
    if ln(e) != 'TechInfo':
        continue
    d = dict((ln(c), c) for c in e if ln(c))
    T[d['Type'].text.strip()] = ([c.text.strip() for c in d['OrPreReqs']] if 'OrPreReqs' in d else [],
                                 [c.text.strip() for c in d['AndPreReqs']] if 'AndPreReqs' in d else [],
                                 int(d['iGridX'].text) if 'iGridX' in d else -1)
_sure = {}


def sure(tech):
    """techs certainly known once `tech` is known (itself included)"""
    if tech in _sure:
        return _sure[tech]
    _sure[tech] = set([tech])           # guard against cycles
    s = set([tech])
    ors, ands, _ = T[tech]
    for a in ands:
        s |= sure(a)
    if len(ors) == 1:
        s |= sure(ors[0])
    elif len(ors) > 1:
        common = None
        for o in ors:
            so = sure(o)
            common = set(so) if common is None else (common & so)
        s |= common
    _sure[tech] = s
    return s


# ---------------------------------------------------------------- improvements
def load(path):
    out = {}
    for e in parse(path).iter():
        if ln(e) != 'ImprovementInfo':
            continue
        d = dict((ln(c), c) for c in e if ln(c))
        base = [int(c.text) for c in d['YieldChanges']] if 'YieldChanges' in d else []
        base += [0] * (3 - len(base))
        rungs = {}
        if 'TechYieldChanges' in d:
            for r in d['TechYieldChanges']:
                if ln(r) == 'TechYieldChange':
                    rd = dict((ln(c), c) for c in r if ln(c))
                    ys = [int(c.text) for c in rd['TechYields']]
                    rungs[rd['PrereqTech'].text.strip()] = ys + [0] * (3 - len(ys))
        out[d['Type'].text.strip()] = dict(tech=d['PrereqTech'].text.strip() if 'PrereqTech' in d else None, base=base, rungs=rungs)
    return out


def builds(path):
    """improvement -> list of (build tech, obsolete tech)"""
    out = collections.defaultdict(list)
    for e in parse(path).iter():
        if ln(e) != 'BuildInfo':
            continue
        d = dict((ln(c), c) for c in e if ln(c))
        if 'ImprovementType' in d:
            out[d['ImprovementType'].text.strip()].append((d['PrereqTech'].text.strip(), d['ObsoleteTech'].text.strip() if 'ObsoleteTech' in d else None))
    return out


IMP = load(os.path.join(P2K, 'P2K_CIV4ImprovementInfos.xml'))
IMP.update(load(os.path.join(M, 'Horizons_OT_CIV4ImprovementInfos.xml')))
BLD = builds(os.path.join(P2K, 'P2K_CIV4BuildInfos.xml'))
BLD.update(builds(os.path.join(M, 'Horizons_OT_CIV4BuildInfos.xml')))
# `--first-draft`: the ladders as first staged on 2026-11-12 02:35 (the version the in-game run r3a of 02:47 tested), kept
# here so that the reason for the reshaping can be reproduced: python ai_paths.py --first-draft
FIRST_DRAFT = {
    'IMPROVEMENT_HZ_HABITAT_OUTPOST': ('TECH_ORBITAL_FLIGHT', [1, 0, 3], {
        'TECH_ARTIFICIAL_PHOTOSYNTHESIS': [1, 0, 0], 'TECH_EXTRATERRESTRIAL_AGRICULTURE': [1, 0, 1], 'TECH_ECOSYNTHESIS': [1, 0, 1],
        'TECH_KARDASHEV_ASCENSION': [2, 1, 2]}),
    'IMPROVEMENT_HZ_HABITAT_CLUSTER': ('TECH_ORBITAL_MEGASTRUCTURES', [3, 0, 5], {
        'TECH_EXTRATERRESTRIAL_AGRICULTURE': [1, 0, 1], 'TECH_CLOSED_ECONOMIES': [0, 0, 1], 'TECH_MOLECULAR_ASSEMBLY': [1, 1, 0],
        'TECH_ECOSYNTHESIS': [2, 0, 1], 'TECH_STAR_LIFTING': [1, 0, 1], 'TECH_STELLAR_ENGINE': [2, 0, 2], 'TECH_KARDASHEV_ASCENSION': [4, 1, 3]}),
    'IMPROVEMENT_HZ_HABITAT_ARCHIPELAGO': ('TECH_COLONY_ARCOLOGY', [6, 1, 8], {
        'TECH_CLOSED_ECONOMIES': [1, 0, 2], 'TECH_MOLECULAR_ASSEMBLY': [2, 1, 1], 'TECH_ECOSYNTHESIS': [3, 0, 2], 'TECH_STAR_LIFTING': [2, 0, 2],
        'TECH_ASTROENGINEERING': [2, 1, 2], 'TECH_ARTIFICIAL_STARS': [2, 0, 2], 'TECH_STELLAR_ENGINE': [3, 0, 2], 'TECH_KARDASHEV_ASCENSION': [5, 1, 3]}),
    'IMPROVEMENT_HZ_MIRROR_SWARM': ('TECH_PHOTONIC_SATELLITES', [0, 10, 4], {
        'TECH_SOLAR_ORDNANCE': [0, 3, 2], 'TECH_ATOMIC_SCALE_ENGINEERING': [0, 2, 1], 'TECH_MOLECULAR_ASSEMBLY': [0, 2, 1], 'TECH_STAR_LIFTING': [0, 4, 3],
        'TECH_ASTROENGINEERING': [0, 4, 3], 'TECH_STELLAR_ENGINE': [0, 4, 2], 'TECH_KARDASHEV_ASCENSION': [0, 5, 4]}),
}
if '--first-draft' in sys.argv:
    for k, (tech, base, rungs) in FIRST_DRAFT.items():
        IMP[k] = dict(tech=tech, base=base, rungs=rungs)
    print('*** FIRST DRAFT ladders (not the staged file) ***')
# printed labels follow the display names: IMPROVEMENT_HZ_HABITAT_ARCHIPELAGO is shown in the game as "Habitat Flotilla"
SHORT = {'IMPROVEMENT_HZ_HABITAT_OUTPOST': 'Outpost', 'IMPROVEMENT_HZ_HABITAT_CLUSTER': 'Cluster', 'IMPROVEMENT_HZ_HABITAT_ARCHIPELAGO': 'Flotilla',
         'IMPROVEMENT_HZ_MIRROR_SWARM': 'MirrorSwarm', 'IMPROVEMENT_SPACE_SOLAR_ARRAY': 'SolarArray', 'IMPROVEMENT_CISLUNAR_EXPANSION_MODULE': 'ExpansionModule',
         'IMPROVEMENT_SOLAR_CONCENTRATOR': 'Concentrator', 'IMPROVEMENT_SATELLITE_STATION': 'SatelliteStation', 'IMPROVEMENT_ARCOLOGY_MOON': 'ArcologyMoon'}
# order = info index order (live first), which decides ties in the DLL loop (lower index wins a tie)
ZONES = collections.OrderedDict([
    ('cislunar', ['IMPROVEMENT_SPACE_SOLAR_ARRAY', 'IMPROVEMENT_CISLUNAR_EXPANSION_MODULE', 'IMPROVEMENT_HZ_HABITAT_OUTPOST', 'IMPROVEMENT_HZ_HABITAT_CLUSTER',
                  'IMPROVEMENT_HZ_HABITAT_ARCHIPELAGO']),
    ('inner system', ['IMPROVEMENT_SOLAR_CONCENTRATOR', 'IMPROVEMENT_SATELLITE_STATION', 'IMPROVEMENT_ARCOLOGY_MOON', 'IMPROVEMENT_HZ_HABITAT_OUTPOST',
                      'IMPROVEMENT_HZ_HABITAT_CLUSTER', 'IMPROVEMENT_HZ_HABITAT_ARCHIPELAGO', 'IMPROVEMENT_HZ_MIRROR_SWARM']),
    ('outer / trans-Neptunian', ['IMPROVEMENT_SOLAR_CONCENTRATOR', 'IMPROVEMENT_SATELLITE_STATION', 'IMPROVEMENT_ARCOLOGY_MOON', 'IMPROVEMENT_HZ_HABITAT_OUTPOST',
                                 'IMPROVEMENT_HZ_HABITAT_CLUSTER', 'IMPROVEMENT_HZ_HABITAT_ARCHIPELAGO']),
])
CAP = 'TECH_KARDASHEV_ASCENSION'


def value(imp, S):
    i = IMP[imp]
    y = list(i['base'])
    for tech, ys in i['rungs'].items():
        if tech in S:
            y = [a + b for a, b in zip(y, ys)]
    return 10 * y[0] + 8 * y[1] + 6 * y[2]


def buildable(imp, S):
    if IMP[imp]['tech'] not in S:
        return False
    return any(bt in S and (ob is None or ob not in S) for bt, ob in BLD[imp])


def run(zone, cands):
    rel = set()
    for c in cands:
        rel.add(IMP[c]['tech'])
        rel |= set(IMP[c]['rungs'])
        for bt, ob in BLD[c]:
            rel.add(bt)
            if ob:
                rel.add(ob)
    rel = sorted(rel, key=lambda t: (T[t][2], t))
    need = dict((t, sure(t) & set(rel)) for t in rel)        # certain prerequisites inside the relevant set
    start = (frozenset(), None, ())
    seen = set([start])
    queue = collections.deque([start])
    seqs = collections.Counter()
    flips = {}
    margins = {}
    nstates = set()
    while queue:
        S, X, hist = queue.popleft()
        nstates.add(S)
        ext = False
        for t in rel:
            if t in S or not (need[t] - set([t]) <= S):
                continue
            ext = True
            S2 = S | need[t]
            # the worker replaces X by the best strictly better buildable improvement (first in index order on ties)
            cur = value(X, S2) if X else -1
            best, bestv = None, cur
            for c in cands:
                if c != X and buildable(c, S2) and value(c, S2) > bestv:
                    best, bestv = c, value(c, S2)
            X2, hist2 = X, hist
            if best is not None:
                if best in hist:
                    key = (SHORT[best], SHORT[X])
                    if key not in flips:
                        flips[key] = (t, ' > '.join(SHORT[h] for h in hist + (X,)), cur, bestv)
                X2, hist2 = best, hist + ((X,) if X else ())
            # margins: how far is every other buildable candidate behind the one in place (before the capstone)
            if X2 and CAP not in S2:
                for c in cands:
                    if c != X2 and buildable(c, S2):
                        k = (SHORT[X2], SHORT[c])
                        m = value(X2, S2) - value(c, S2)
                        if k not in margins or m < margins[k][0]:
                            margins[k] = (m, t)
            st = (S2, X2, hist2)
            if st not in seen:
                seen.add(st)
                queue.append(st)
        if not ext:
            seqs[' > '.join(SHORT[h] for h in hist + ((X,) if X else ()))] += 1
    print('\n## %s  (%d relevant techs, %d reachable tech sets, %d tile states)' % (zone, len(rel), len(nstates), len(seen)))
    print('tile histories over all research orders:')
    for s, n in sorted(seqs.items(), key=lambda kv: -kv[1]):
        print('   %s' % s)
    ot_flips = 0
    if flips:
        print('flip-flops (an improvement built again on a tile it had been replaced on):')
        for (b, x), (t, h, cur, bv) in sorted(flips.items()):
            ot = b in OT_NAMES or x in OT_NAMES
            ot_flips += ot
            print('   %s%s rebuilt over %s when %s arrives (%d > %d), history %s' % ('[OT] ' if ot else '[live only] ', b, x, t[5:], bv, cur, h))
    else:
        print('no flip-flop in any research order')
    if margins:
        print('smallest lead of the improvement in place over another buildable one, before the capstone (lead, tech that produced it):')
        for (a, b), (m, t) in sorted(margins.items(), key=lambda kv: kv[1][0])[:8]:
            print('   %-16s over %-16s %4d  (%s)' % (a, b, m, t[5:]))
    return ot_flips


OT_NAMES = set(v for k, v in SHORT.items() if '_HZ_' in k)
print('# with the OT improvements')
n = 0
for z, c in ZONES.items():
    n += run(z, c)
print('\nflip-flops that involve an OT improvement: %d' % n)
print('\n\n# baseline: live improvements only (what the game does today)')
for z, c in ZONES.items():
    run(z, [x for x in c if '_HZ_' not in x])

# ---------------------------------------------------------------- a tile the player improved by hand
print('\n\n# hand-placed OT improvement, then automated workers WITHOUT "Automated Workers Leave Old Improvements"')
print('# (every tech up to the column; "keeps" = no buildable improvement is worth more to the worker)')
COLS = [108, 111, 115, 117, 121, 122, 124, 126, 129, 132, 133, 134, 135, 137]
for z, cands in ZONES.items():
    print('\n## %s' % z)
    mine = [c for c in cands if '_HZ_' in c]
    print('column | ' + ' | '.join(SHORT[m] for m in mine))
    for x in COLS:
        S = set(t for t in T if 0 <= T[t][2] <= x)
        cells = []
        for m in mine:
            if IMP[m]['tech'] not in S:
                cells.append('-')
                continue
            best, bestv = None, value(m, S)
            for c in cands:
                if c != m and buildable(c, S) and value(c, S) > bestv:
                    best, bestv = c, value(c, S)
            cells.append('keeps (%d)' % value(m, S) if best is None else '-> %s (%d > %d)' % (SHORT[best], bestv, value(m, S)))
        print('x%d | %s' % (x, ' | '.join(cells)))
