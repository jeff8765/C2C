# -*- coding: ascii -*-
"""Checker for batch BZ "Reaches" (round 9): the batch's own rules from ROUND9_GUIDE 4, 5, 6.7 and 7.

    python verify_bz.py

Reads the table of gen_bz.py (imported) and the files it wrote; prints every problem and ends with
'verify_bz: ERRORS n, WARNINGS m'.
"""
import collections
import io
import os
import re
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gen_bz as G  # noqa: E402
import hz_r9  # noqa: E402  (put on the path by gen_bz)

ERR, WARN = [], []


def err(m):
    ERR.append(m)


def warn(m):
    WARN.append(m)


# guide 5: caps of ONE ordinary building per era; a National Wonder may reach twice the flat values
CAPS = {'Nanotech': dict(com=40, prod=10, hh=4, spec=2),
        'Transhuman': dict(com=60, prod=15, hh=5, spec=2),
        'Stellar': dict(com=90, prod=25, hh=5, spec=2)}
PCT_CAP = {'REG': 3, 'NW': 8}
MAINT_CAP = {'REG': -5, 'NW': -10}
LINE_QUOTA = {'NEAR': 10, 'SUN': 8, 'BELT': 8, 'DARK': 6}
LINE_TERRAIN = {'SUN': 'TERRAIN_INNER_SOLAR_SYSTEM', 'BELT': 'TERRAIN_OUTER_SOLAR_SYSTEM',
                'DARK': 'TERRAIN_TRANSNEPTUNIAN_SPACE'}
FEATURES_OK = {'FEATURE_ASTEROIDS', 'FEATURE_PLANETARY_RING', 'FEATURE_OORT_CLOUD', 'FEATURE_SEDNOID',
               'FEATURE_SMALL_MOON'}
# the terrains each space feature can stand on (P2K_CIV4FeatureInfos.xml TerrainBooleans, read 2026-11-15)
FEATURE_TERRAINS = {'FEATURE_ASTEROIDS': {'TERRAIN_INNER_SOLAR_SYSTEM', 'TERRAIN_OUTER_SOLAR_SYSTEM',
                                          'TERRAIN_TRANSNEPTUNIAN_SPACE'},
                    'FEATURE_PLANETARY_RING': {'TERRAIN_OUTER_SOLAR_SYSTEM'},
                    'FEATURE_SMALL_MOON': {'TERRAIN_OUTER_SOLAR_SYSTEM'},
                    'FEATURE_SEDNOID': {'TERRAIN_TRANSNEPTUNIAN_SPACE'},
                    'FEATURE_OORT_CLOUD': {'TERRAIN_TRANSNEPTUNIAN_SPACE', 'TERRAIN_TRANSTELLAR_SPACE'}}
BAD_TEXT = re.compile(r'[^\x20-\x7e]|[%<>&]')


def words(s):
    return len(s.split())


def check_table():
    slots = hz_r9.slots_of('BZ')
    used = collections.Counter(e['tech'] for e in G.SPEC)
    if used != slots:
        for t in sorted(set(slots) | set(used)):
            if slots[t] != used[t]:
                err('slots: %s holds %d BZ slot(s), the batch fills %d' % (t, slots[t], used[t]))
    if len(G.SPEC) != sum(slots.values()):
        err('slots: %d buildings for %d slots' % (len(G.SPEC), sum(slots.values())))

    lines = collections.Counter(e['line'] for e in G.SPEC)
    for ln, q in LINE_QUOTA.items():
        if lines[ln] != q:
            err('line %s: %d buildings, the guide says %d' % (ln, lines[ln], q))

    nws = [e for e in G.SPEC if e['kind'] == 'NW']
    if len(nws) != 5:
        err('National Wonders: %d, the guide says 5' % len(nws))
    for era in CAPS:
        if not any(G.era(e) == era for e in nws):
            err('no National Wonder in the %s era' % era)

    nfeat = 0
    keys, names = set(), set()
    for e in G.SPEC:
        k = e['key']
        if k in keys:
            err('%s: Type twice' % k)
        keys.add(k)
        if e['name'].lower() in names:
            err('%s: display name twice in the batch' % k)
        names.add(e['name'].lower())
        if not k.startswith('HZ_') or not re.match(r'^[A-Z0-9_]+$', k):
            err('%s: Type must be BUILDING_HZ_<UPPER_ASCII>' % k)
        era = G.era(e)
        # categories and gates (6.7)
        cats = G.cats(e)
        g = G.gate(e)
        if e['line'] == 'NEAR':
            if cats != ['MAPCATEGORY_CISLUNAR'] or g is not None:
                err('%s: near-Earth must be MAPCATEGORY_CISLUNAR alone without a vicinity gate' % k)
        else:
            if cats != ['MAPCATEGORY_SOLAR_SYSTEM']:
                err('%s: deep line must be MAPCATEGORY_SOLAR_SYSTEM alone' % k)
            if g is None:
                err('%s: deep line without a vicinity gate' % k)
            elif g[0] == 'terrain':
                if g[1] != LINE_TERRAIN[e['line']]:
                    err('%s: terrain gate %s, the line takes %s' % (k, g[1], LINE_TERRAIN[e['line']]))
            else:
                nfeat += 1
                if g[1] not in FEATURES_OK:
                    err('%s: feature %s not one of guide 6.7' % (k, g[1]))
                elif e['line'] in LINE_TERRAIN and LINE_TERRAIN[e['line']] not in FEATURE_TERRAINS[g[1]] and \
                        not (e['line'] == 'BELT' and g[1] == 'FEATURE_ASTEROIDS'):
                    warn('%s: feature %s cannot stand on the line terrain %s' % (k, g[1], LINE_TERRAIN[e['line']]))
            if G.DEEP_CORE not in G.in_city(e):
                err('%s: deep building without %s in the city' % (k, G.DEEP_CORE))
        # needs: own batch, same line, not later than the building
        for n in e['needs']:
            ref = [x for x in G.SPEC if 'BUILDING_' + x['key'] == n]
            if not ref:
                err('%s: needs %s, not in this batch' % (k, n))
                continue
            r = ref[0]
            if r['line'] != e['line']:
                err('%s: needs %s of another line' % (k, n))
            if G.slot_of(r)['x'] > G.slot_of(e)['x']:
                err('%s: needs %s, which unlocks later (x %d > %d)' % (k, n, G.slot_of(r)['x'], G.slot_of(e)['x']))
        if e['kind'] == 'NW' and not e['needs']:
            warn('%s: National Wonder without a building of its line in the city' % k)
        # cost (5)
        want = hz_r9.load_cost_levels()[G.slot_of(e)['cost_col']][e['kind']]
        if G.cost(e) != want:
            err('%s: cost %d, the table says %d' % (k, G.cost(e), want))
        # caps (5)
        mult = 2 if e['kind'] == 'NW' else 1
        cap = CAPS[era]
        if sum(e['com']) > cap['com'] * mult:
            err('%s: commerce %d over the %s cap %d' % (k, sum(e['com']), era, cap['com'] * mult))
        if e['prod'] > cap['prod'] * mult:
            err('%s: production %d over the %s cap %d' % (k, e['prod'], era, cap['prod'] * mult))
        if e['hap'] + e['hea'] > cap['hh'] * mult:
            err('%s: happiness + health %d over the %s cap %d' % (k, e['hap'] + e['hea'], era, cap['hh'] * mult))
        if sum(n for s, n in e['spec']) > cap['spec'] * mult:
            err('%s: specialist slots over the cap' % k)
        if min(e['com']) < 0 or e['prod'] < 0 or e['hap'] < 0 or e['hea'] < 0:
            err('%s: negative flat effect' % k)
        if e['cmod']:
            nz = [x for x in e['cmod'] if x]
            if len(nz) > 1 and e['kind'] == 'REG':
                err('%s: more than one percent modifier' % k)
            if max(nz) > PCT_CAP[e['kind']]:
                err('%s: percent modifier %d over the cap %d' % (k, max(nz), PCT_CAP[e['kind']]))
        if e['maint'] and e['maint'] < MAINT_CAP[e['kind']]:
            err('%s: iMaintenanceModifier %d beyond %d' % (k, e['maint'], MAINT_CAP[e['kind']]))
        if e['kind'] == 'REG' and e['cmod'] and e['maint']:
            err('%s: two percent modifiers (commerce and maintenance)' % k)
        for p, n in e['props']:
            if abs(n) > 35:
                err('%s: property %s %d beyond the era range' % (k, p, n))
        if e['gp'] and e['gp'][1] > 3:
            err('%s: great-people points %d over 3' % (k, e['gp'][1]))
        if not any([any(e['com']), e['prod'], e['hap'], e['hea'], e['spec']]):
            err('%s: no flat effect at all' % k)
        # texts (5, AGENT_RULES 11)
        for fld in ('name', 'pedia', 'strategy', 'icon', 'summary') + (('splash',) if e['kind'] == 'NW' else ()):
            v = e.get(fld)
            if not v:
                err('%s: %s missing' % (k, fld))
            elif BAD_TEXT.search(v):
                err('%s: %s has a character outside plain ASCII or one of percent / < / > / &: %r' % (
                    k, fld, BAD_TEXT.search(v).group(0)))
        lo, hi = (90, 160) if e['real'] else (60, 110)
        n = words(e['pedia'])
        if not lo <= n <= hi:
            err('%s: pedia %d words, wanted %d-%d' % (k, n, lo, hi))
        ns = len([s for s in re.split(r'(?<=[.!?])\s+', e['strategy'].strip()) if s])
        if ns > 2:
            err('%s: Strategy has %d sentences (one or two)' % (k, ns))
        if re.search(r'\d', e['strategy']):
            warn('%s: Strategy quotes a number' % k)
        if '--' in e['pedia'] or ' - ' not in e['pedia'] and False:
            pass
        if e['kind'] == 'NW' and 'National Wonder' not in e['summary']:
            warn('%s: summary does not say National Wonder' % k)
    if nfeat > 8:
        err('feature gates on %d buildings (at most 8)' % nfeat)
    return nfeat


def check_files():
    bx = os.path.join(G.BZ, 'Modules', 'Horizons', 'Horizons_BZ_CIV4BuildingInfos.xml')
    tx = os.path.join(G.BZ, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_BZ_CIV4GameText.xml')
    raw = io.open(bx, 'rb').read() + io.open(tx, 'rb').read()
    if any(b > 126 for b in raw):
        err('files: non-ASCII byte in the generated XML')
    ns = '{x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml}'
    broot = ET.parse(bx).getroot()
    troot = ET.parse(tx).getroot()
    tns = '{http://www.firaxis.com}'
    texts = dict((t.find(tns + 'Tag').text, t.find(tns + 'English').text) for t in troot.iter(tns + 'TEXT'))
    infos = list(broot.iter(ns + 'BuildingInfo'))
    if len(infos) != len(G.SPEC):
        err('files: %d BuildingInfo in the XML, %d in the table' % (len(infos), len(G.SPEC)))
    for bi in infos:
        t = bi.find(ns + 'Type').text
        for tag in ('Description', 'Civilopedia', 'Strategy'):
            key = bi.find(ns + tag).text
            if key not in texts:
                err('files: %s %s key %s has no text' % (t, tag, key))
        if bi.find(ns + 'iHurryCostModifier').text != '10000':
            err('files: %s iHurryCostModifier' % t)
        y = bi.find(ns + 'YieldChanges')
        if y is not None and int(y.findall(ns + 'iYield')[0].text) != 0:
            err('files: %s gives food' % t)
        for bad in ('YieldPerPopChanges', 'CommercePerPopChanges', 'iHappinessPercentPerPopulation',
                    'iHealthPercentPerPopulation', 'iPrereqPopulation', 'iTradeRoutes', 'FreeTechs',
                    'iGlobalPopulationChange', 'iFoodKept', 'iGoldenAge', 'FreeUnits'):
            if bi.find(ns + bad) is not None:
                err('files: %s carries the forbidden tag %s' % (t, bad))
        nw = bi.find(ns + 'iMaxPlayerInstances') is not None
        if nw:
            for tag, want in (('bNeverCapture', '1'), ('iCostCountModifier', '0'), ('iCostMaterialsModifier', '0')):
                if (bi.find(ns + tag) is None) or bi.find(ns + tag).text != want:
                    err('files: NW %s %s' % (t, tag))
            if bi.find(ns + 'MovieDefineTag') is None:
                err('files: NW %s without MovieDefineTag' % t)
        else:
            if bi.find(ns + 'iConquestProb') is None or bi.find(ns + 'iConquestProb').text != '66':
                err('files: %s iConquestProb' % t)
            for tag in ('iCostSizeModifier', 'iCostCountModifier', 'iCostMaterialsModifier', 'iCostComplexityModifier'):
                if bi.find(ns + tag).text != '1':
                    err('files: %s %s' % (t, tag))
    art = [l.split('\t') for l in io.open(os.path.join(G.BZ, 'art_BZ.tsv'), encoding='ascii').read().splitlines()]
    if art[0] != ['id', 'kind', 'subject', 'brief']:
        err('art: header')
    rows = collections.Counter((r[0], r[1]) for r in art[1:])
    for e in G.SPEC:
        if rows[(G.art_id(e), 'icon')] != 1:
            err('art: %s icon' % e['key'])
        if e['kind'] == 'NW' and rows[(G.art_id(e), 'splash')] != 1:
            err('art: %s splash' % e['key'])
    return len(infos), len(texts), len(art) - 1


def main():
    nfeat = check_table()
    nb, nt, na = check_files()
    for m in ERR:
        print('ERROR ' + m)
    for m in WARN:
        print('WARN  ' + m)
    by = collections.Counter((G.era(e), e['kind']) for e in G.SPEC)
    print('counts: ' + ', '.join('%s %s %d' % (er, k, by[(er, k)]) for er in CAPS for k in ('REG', 'NW')))
    print('lines: ' + ', '.join('%s %d' % (l, sum(1 for e in G.SPEC if e['line'] == l)) for l in G.LINE_ORDER) +
          '; feature gates %d; %d BuildingInfo, %d texts, %d art rows' % (nfeat, nb, nt, na))
    print('verify_bz: ERRORS %d, WARNINGS %d' % (len(ERR), len(WARN)))
    return 1 if ERR else 0


if __name__ == '__main__':
    sys.exit(main())
