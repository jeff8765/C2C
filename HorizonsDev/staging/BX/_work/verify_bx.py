# -*- coding: ascii -*-
"""Batch BX's own checker (round 9, Wonders I): reads the GENERATED files, not the table, and checks the rules of
ROUND9_GUIDE 5 and 6.9 that apply to a Nanotech World Wonder batch.

    python verify_bx.py            last line: "verify_bx: ERRORS n  WARNINGS m"
"""
import collections
import io
import os
import re
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
BX = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(BX))
sys.path.insert(0, os.path.join(HZ, 'content', 'r9', 'tools_wip'))
sys.path.insert(0, HERE)
import hz_r9  # noqa: E402
import gen_bx  # noqa: E402  (only for kind / real flags and the art table)

NS = '{x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml}'
BFILE = os.path.join(BX, 'Modules', 'Horizons', 'Horizons_BX_CIV4BuildingInfos.xml')
TFILE = os.path.join(BX, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_BX_CIV4GameText.xml')
AFILE = os.path.join(BX, 'art_BX.tsv')
ERR, WARN = [], []


def err(t, m):
    ERR.append('%s: %s' % (t, m))


def warn(t, m):
    WARN.append('%s: %s' % (t, m))


def kids(e, tag):
    x = e.find(NS + tag)
    return [] if x is None else list(x)


def ival(e, tag, default=0):
    x = e.find(NS + tag)
    return default if x is None else int(x.text)


def vec(e, tag):
    return [int(c.text) for c in kids(e, tag)]


def main():
    depth = hz_r9.load_depth()
    costs = hz_r9.load_cost_levels()
    meta = dict(('BUILDING_' + b['key'], b) for b in gen_bx.B)
    root = ET.parse(BFILE).getroot()
    infos = root.find(NS + 'BuildingInfos').findall(NS + 'BuildingInfo')
    techs = collections.Counter()
    cpp_wonders = 0
    kinds = collections.Counter()
    for e in infos:
        t = e.find(NS + 'Type').text
        m = meta.get(t)
        if m is None:
            err(t, 'not in the generator table')
            continue
        kinds[m['kind']] += 1
        # --- class and shape (guide 5)
        if ival(e, 'iMaxGlobalInstances') != 1 or ival(e, 'iConquestProb') != 100 or ival(e, 'iAsset') != 20:
            err(t, 'World Wonder shape (iMaxGlobalInstances 1, iConquestProb 100, iAsset 20)')
        if ival(e, 'iHurryCostModifier') != 10000:
            err(t, 'iHurryCostModifier must be 10000')
        if e.find(NS + 'MovieDefineTag') is None or e.find(NS + 'Strategy') is None or not kids(e, 'Flavors'):
            err(t, 'MovieDefineTag, Strategy and Flavors are required')
        # --- technology and era (guide 6.9)
        tech = e.find(NS + 'PrereqTech').text
        techs[tech] += 1
        d = depth.get(tech)
        if d is None or d['era'] != 'Nanotech':
            err(t, '%s is not a Nanotech technology of TECH_DEPTH_R9' % tech)
            continue
        if d['orb_wonders'] not in ('0', ''):
            warn(t, '%s already has %s orbital wonder(s) (guide 6.9 prefers 0)' % (tech, d['orb_wonders']))
        # --- cost (guide 5)
        ww = costs[int(d['cost_col'])]['WW']
        c = ival(e, 'iCost')
        if c != ww:
            if not m.get('mega'):
                err(t, 'iCost %d is not rule_WW %d at cost_col %s' % (c, ww, d['cost_col']))
            elif not (c <= ww * 1.5 and c % 100 == 55):
                err(t, 'megastructure cost %d must end in 55 and be at most 1.5 x %d' % (c, ww))
        # --- map categories and gates (guide 2, 6.9)
        cats = sorted(x.text for x in kids(e, 'MapCategoryTypes'))
        terr = [p.find(NS + 'TerrainType').text for p in kids(e, 'PrereqOrTerrain')]
        if cats == ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']:
            if terr:
                warn(t, 'terrain gate on a wonder for both categories')
        elif cats == ['MAPCATEGORY_CISLUNAR']:
            if terr != ['TERRAIN_CISLUNAR_SPACE']:
                err(t, 'a near-Earth-only wonder needs the TERRAIN_CISLUNAR_SPACE vicinity gate')
        else:
            err(t, 'map categories %s' % cats)
        # --- one-time population gate, never iPrereqPopulation (guide 5)
        if e.find(NS + 'iPrereqPopulation') is not None:
            err(t, 'iPrereqPopulation is forbidden (continuous); use the one-time ConstructCondition')
        cc = e.find(NS + 'ConstructCondition')
        if cc is not None:
            n = int(cc.find(NS + 'Greater').find(NS + 'Constant').text)
            if n > 45:
                err(t, 'population gate %d is above what a Nanotech habitat reaches (about 52)' % n)
        # --- flat caps: four times an ordinary Nanotech building (guide 5)
        com = vec(e, 'CommerceChanges')
        yl = vec(e, 'YieldChanges') + [0, 0, 0]
        if sum(com) > 160:
            err(t, 'flat commerce %d above 160' % sum(com))
        if yl[0]:
            err(t, 'food is forbidden for round-9 wonders')
        if yl[1] > 40:
            err(t, 'flat production %d above 40' % yl[1])
        hh = ival(e, 'iHappiness') + ival(e, 'iHealth')
        if hh > 16:
            err(t, 'happiness + health %d above 16' % hh)
        specs = sum(int(s.find(NS + 'iSpecialistCount').text) for s in kids(e, 'SpecialistCounts'))
        if specs > 8:
            err(t, 'specialist slots %d above 8' % specs)
        # --- percent modifiers: at most 15 in the city (guide 5)
        pct = []
        for tag in ('CommerceModifiers', 'YieldModifiers'):
            pct += [v for v in vec(e, tag) if v]
        for tag in ('iTradeRouteModifier', 'iMilitaryProductionModifier', 'iGreatPeopleRateModifier'):
            if ival(e, tag):
                pct.append(ival(e, tag))
        for u in kids(e, 'UnitProductionModifiers'):
            pct.append(int(u.find(NS + 'iProductionModifier').text))
        for p in pct:
            if p > 15 or p < 0:
                err(t, 'percent modifier %d outside 0..15' % p)
        if ival(e, 'iMaintenanceModifier') < -15:
            err(t, 'iMaintenanceModifier below -15')
        for tag in ('iGlobalHappiness', 'iGlobalHealth'):
            if ival(e, tag) > 1:
                err(t, '%s above 1 (strong but local)' % tag)
        # --- per-citizen effects (guide 5, 6.9)
        for tag in ('YieldPerPopChanges', 'iHappinessPercentPerPopulation', 'iHealthPercentPerPopulation'):
            if e.find(NS + tag) is not None:
                err(t, '%s is forbidden' % tag)
        cp = [v for v in vec(e, 'CommercePerPopChanges') if v]
        if cp:
            cpp_wonders += 1
            if len(cp) > 1 or cp[0] > 50:
                err(t, 'per-citizen commerce must be ONE commerce of at most 50 hundredths')
        # --- forbidden gifts (guide 5)
        for tag in ('FreeTechs', 'iFreeTechs', 'FreeUnits', 'FreeUnitClass', 'iGoldenAge', 'iGlobalPopulationChange',
                    'iWorkableRadius', 'iGlobalTradeRoutes', 'iCoastalTradeRoutes', 'VictoryThresholds'):
            if e.find(NS + tag) is not None:
                err(t, '%s is forbidden' % tag)
        if ival(e, 'iTradeRoutes') > 1:
            err(t, 'more than +1 trade route')
        # --- great people and properties
        if ival(e, 'iGreatPeopleRateChange') > 3:
            err(t, 'great-people points above 3')
        for ps in kids(e, 'PropertyManipulators'):
            n = int(ps.find(NS + 'iAmountPerTurn').text)
            if abs(n) > 35:
                err(t, 'property source %d outside -35..35' % n)
    for tech, n in techs.items():
        if n > 1:
            err(tech, 'carries %d wonders of this batch (guide 6.9: one per technology)' % n)
    if not 16 <= len(infos) <= 18:
        err('BX', '%d wonders (target 16, one or two over is fine)' % len(infos))
    if cpp_wonders > 2:
        err('BX', '%d wonders with per-citizen commerce (at most 2)' % cpp_wonders)
    if kinds['structure'] * 3 < len(infos) * 2 - 1:
        warn('BX', 'structures %d of %d: guide 6.9 asks about two thirds' % (kinds['structure'], len(infos)))

    # --- texts (guide 5; AGENT_RULES 11)
    troot = ET.parse(TFILE).getroot()
    text = dict((x.find('{http://www.firaxis.com}Tag').text, x.find('{http://www.firaxis.com}English').text)
                for x in troot)
    for t, m in meta.items():
        for suf in ('', '_PEDIA', '_STRATEGY'):
            k = 'TXT_KEY_' + t + suf
            if k not in text:
                err(t, 'text %s missing' % k)
                continue
            s = text[k]
            if any(ord(ch) > 127 for ch in s) or re.search(r'[%<>&]', s):
                err(t, '%s: non-ASCII or one of %% < > &' % k)
        pw = len(text.get('TXT_KEY_' + t + '_PEDIA', '').split())
        lo, hi = (90, 160) if m['real'] else (60, 110)
        if not lo <= pw <= hi:
            err(t, 'pedia %d words, not in %d-%d (%s)' % (pw, lo, hi, 'real proposal' if m['real'] else 'extrapolated'))
        st = text.get('TXT_KEY_' + t + '_STRATEGY', '')
        if len(re.findall(r'[.!?](\s|$)', st)) > 2:
            err(t, 'Strategy longer than two sentences')

    # --- art (guide 7)
    rows = [ln.split('\t') for ln in io.open(AFILE, encoding='ascii').read().splitlines()]
    if rows[0] != ['id', 'kind', 'subject', 'brief']:
        err('art_BX.tsv', 'header must be: id kind subject brief')
    have = set((r[0], r[1]) for r in rows[1:] if len(r) == 4)
    for t in meta:
        i = t[len('BUILDING_'):].lower()
        for kind in ('icon', 'splash'):
            if (i, kind) not in have:
                err(t, 'art row %s %s missing' % (i, kind))

    for x in ERR:
        print('ERROR ' + x)
    for x in WARN:
        print('WARN  ' + x)
    print('wonders %d: structures %d, institutions %d; per-citizen commerce on %d' % (
        len(infos), kinds['structure'], kinds['institution'], cpp_wonders))
    print('verify_bx: ERRORS %d  WARNINGS %d' % (len(ERR), len(WARN)))
    return 1 if ERR else 0


if __name__ == '__main__':
    sys.exit(main())
