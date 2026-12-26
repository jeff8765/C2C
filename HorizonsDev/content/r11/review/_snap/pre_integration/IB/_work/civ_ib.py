# -*- coding: ascii -*-
"""Batch IB helper module (read-only): read the generated civics, the LIVE civics (Assets, via live_types.py) with their
new-grid columns, short summaries and the rough AI estimate. Used by verify_ib.py and compare_ib.py."""
import os, sys, collections, pickle
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
IB = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import grid_ib as G

OPTION = 'CIVICOPTION_HZ_CITIES'
CIV_FILE = os.path.join(IB, 'Modules', 'Horizons', 'Horizons_IB_CIV4CivicInfos.xml')
OPT_FILE = os.path.join(IB, 'Modules', 'Horizons', 'Horizons_IB_CIV4CivicOptionInfos.xml')
TXT_FILE = os.path.join(IB, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_IB_CIV4GameText.xml')
ART_FILE = os.path.join(IB, 'art_IB.tsv')
CACHE = os.path.join(HERE, '_live_civics_cache.pkl')

TUPLES = ('YieldModifiers', 'CapitalYieldModifiers', 'TradeYieldModifiers', 'CommerceModifiers',
          'CapitalCommerceModifiers', 'SpecialistExtraCommerces')
ERA_NAME = {'PREHISTORIC': 'Prehistoric', 'ANCIENT': 'Ancient', 'CLASSICAL': 'Classical', 'MEDIEVAL': 'Medieval',
            'RENAISSANCE': 'Renaissance', 'INDUSTRIAL': 'Industrial', 'ATOMIC': 'Atomic', 'INFORMATION': 'Information',
            'NANOTECH': 'Nanotech', 'TRANSHUMAN': 'Transhuman', 'GALACTIC': 'Stellar', 'STELLAR': 'Stellar'}
ERAS = ['Prehistoric', 'Ancient', 'Classical', 'Medieval', 'Renaissance', 'Industrial', 'Atomic', 'Information',
        'Nanotech', 'Transhuman', 'Stellar']


def ns(t):
    return t.split('}', 1)[1] if '}' in t else t


def el_to_value(ch):
    """one civic tag element -> tuple / list of pairs / property list / text"""
    t = ns(ch.tag) if isinstance(ch.tag, str) else None
    kids = [k for k in ch if isinstance(k.tag, str)]
    if t in TUPLES:
        return tuple(int((k.text or '0').strip()) for k in kids)
    if t == 'PropertyManipulators':
        out = []
        for src in kids:
            d = dict((ns(x.tag), (x.text or '').strip()) for x in src if isinstance(x.tag, str))
            out.append((d.get('PropertyType'), int(d.get('iAmountPerTurn', '0') or 0), d))
        return out
    if kids:
        out = []
        for k in kids:
            sub = [x for x in k if isinstance(x.tag, str)]
            if len(sub) >= 2:
                try:
                    out.append(((sub[0].text or '').strip(), int((sub[1].text or '0').strip())))
                except ValueError:
                    out.append(((sub[0].text or '').strip(), (sub[1].text or '').strip()))
            else:
                out.append(((k.text or '').strip(), 1))
        return out
    return (ch.text or '').strip()


def read_civics(path=CIV_FILE):
    root = ET.parse(path).getroot()
    out = []
    for ci in root.iter():
        if ns(ci.tag) != 'CivicInfo':
            continue
        c = collections.OrderedDict()
        for ch in ci:
            c[ns(ch.tag)] = el_to_value(ch)
        out.append(c)
    return out


def read_text(path=TXT_FILE):
    root = ET.parse(path).getroot()
    d = collections.OrderedDict()
    dups = []
    for t in root.iter():
        if ns(t.tag) == 'TEXT':
            k = v = None
            for ch in t:
                if ns(ch.tag) == 'Tag':
                    k = ch.text
                elif ns(ch.tag) == 'English':
                    v = ch.text or ''
            if k in d:
                dups.append(k)
            d[k] = v
    return d, dups


def num(c, k):
    x = c.get(k)
    if isinstance(x, int):
        return x
    return int(x) if isinstance(x, str) and x.lstrip('-').isdigit() else 0


# ------------------------------------------------------------------------------------------------ the live game
def live():
    """{'civics': [dict ...], 'buildings': {Type: dict}, 'techs': {Type: dict(era, x_old, enabled)}, 'types': {kind: set}}
    cached in _live_civics_cache.pkl (delete it after an install)."""
    if os.path.isfile(CACHE):
        return pickle.load(open(CACHE, 'rb'))
    import live_types as L
    import c2c_model as M
    lv, files = L.load_all()
    text = M.load_gametext()[0]
    techs = L.tech_table(lv['tech'])
    civics = []
    for t, e in lv['civic'].items():
        c = collections.OrderedDict()
        for k, el in e.tags.items():
            c[k] = el_to_value(el)
        c['Type'] = t
        c['_name'] = M.clean_name(text.get(e.get('Description') or '', '') or '') or t
        civics.append(c)
    opts = {}
    for t, e in lv['civicoption'].items():
        opts[t] = M.clean_name(text.get(e.get('Description') or '', '') or '') or t
    blds = {}
    for t, e in lv['building'].items():
        blds[t] = dict(tech=e.get('PrereqTech') or '', obs=e.get('ObsoleteTech') or '',
                       maps=e.list('MapCategoryTypes'), name=M.clean_name(text.get(e.get('Description') or '', '') or ''))
    types = dict((k, set(v.keys())) for k, v in lv.items())
    out = {'civics': civics, 'options': opts, 'buildings': blds, 'techs': techs, 'types': types}
    pickle.dump(out, open(CACHE, 'wb'))
    return out


_cols = []


def col(tech):
    if not _cols:
        _cols.append(G.columns())
    return _cols[0].get(tech)


def era_of(tech, techs):
    plan = G.plan_rows()
    if tech in plan and plan[tech].get('era'):
        return ERA_NAME.get(plan[tech]['era'].upper(), plan[tech]['era'])
    if tech in techs:
        return ERA_NAME.get(techs[tech]['era'], techs[tech]['era'])
    d = G.draft_rows()
    if tech in d:
        return ERA_NAME.get(d[tech]['era'].upper(), d[tech]['era'])
    return '?'


# ------------------------------------------------------------------------------------------------ short summary
SHORT = {'iCivicHappiness': 'happy %+d', 'iLargestCityHappiness': 'largest cities happy %+d',
         'iDistanceMaintenanceModifier': 'DM %+d', 'iNumCitiesMaintenanceModifier': 'CM %+d',
         'iHomeAreaMaintenanceModifier': 'home-area M %+d', 'iOtherAreaMaintenanceModifier': 'OAM %+d',
         'iCorporationMaintenanceModifier': 'corp M %+d', 'iExtraHealth': 'health %+d', 'iCivicPercentAnger': 'anger %+d%%',
         'iWarWearinessModifier': 'WW %+d', 'iGreatPeopleRateModifier': 'GP %+d', 'iTradeRoutes': 'routes %+d',
         'iWorkerSpeedModifier': 'workers %+d', 'iMilitaryProductionModifier': 'military %+d', 'iInflation': 'inflation %+d',
         'iPopulationgrowthratepercentage': 'growth %+d', 'iFreeSpecialist': 'free specialists %+d',
         'iGreatGeneralRateModifier': 'GG %+d', 'iFreeExperience': 'XP %+d'}
TUPLE_NAME = {'YieldModifiers': 'Y', 'CapitalYieldModifiers': 'capY', 'TradeYieldModifiers': 'tradeY',
              'CommerceModifiers': 'C', 'CapitalCommerceModifiers': 'capC', 'SpecialistExtraCommerces': 'per spec'}
LIST_NAME = {'BuildingHappinessChanges': 'happy on', 'BuildingHealthChanges': 'health on',
             'BuildingProductionModifiers': 'production on', 'PropertyManipulators': 'property'}


def summarize(c, width=None):
    parts = []
    for k, v in c.items():
        if k in TUPLES and any(v):
            parts.append('%s %s' % (TUPLE_NAME[k], '/'.join(str(x) for x in v)))
        elif k in SHORT and num(c, k):
            parts.append((SHORT[k] % num(c, k)).replace('%%', '%'))
        elif k in LIST_NAME and v:
            if k == 'PropertyManipulators':
                parts.append(', '.join('%s %+d' % (p.replace('PROPERTY_', '').lower(), n) for p, n, d in v))
            else:
                parts.append('%s %d bldg' % (LIST_NAME[k], len(v)) if len(v) > 2 else
                             '%s %s' % (LIST_NAME[k], ', '.join('%s %+d' % (t.replace('BUILDING_', '').lower(), n) for t, n in v)))
    s = '; '.join(parts)
    if width and len(s) > width:
        s = s[:width - 3] + '...'
    return s


# ------------------------------------------------------------------------------------------------ AI estimate
# Made-up empires by era (cities, average size): round 7's compare_ti.py / round 8's verify_vp.py model.
MODEL = {'Ancient': (6, 8), 'Classical': (8, 11), 'Medieval': (10, 14), 'Renaissance': (12, 18), 'Industrial': (15, 22),
         'Atomic': (18, 28), 'Information': (20, 34), 'Nanotech': (22, 40), 'Transhuman': (24, 50), 'Stellar': (26, 60)}
UPKEEP = {'UPKEEP_LOW': (6, 20), 'UPKEEP_MEDIUM': (12, 40), 'UPKEEP_HIGH': (24, 60), 'UPKEEP_EXTREME': (48, 80)}


def ai_estimate(c, C, P):
    """(estimate, value at happy / health cap) in AI_civicValue units - MY arithmetic on the terms of
    CvPlayerAI::AI_civicValue (CvPlayerAI.cpp 13084-15248), not a game run. Terms: 6 + iAIWeight per city (13150); upkeep
    -0.8 x gold (13159; CvPlayer.cpp 14375-14414 with CIV4UpkeepInfo); yields Y x C / 2 x 3 / 2 / 4/3 (14247-14280);
    commerce C x C / 3, capital / 2, per specialist x total population / 15 (14301-14310), weights gold 1, research 1,
    culture 0.5, espionage 0.2 (guessed AI_commerceWeight / 100); distance and city maintenance - x (C - 3) / 8
    (13179-13186); building happiness counted only at the cap. Happiness / health / anger / largest-city lines are
    valued through the per-city model only where cities lack them (14340-14436, 14502-14796): 'cap' adds my guess for
    every city at its cap (one happy face ~8 per city, one health ~4, anger percent x P / 100 faces)."""
    v = 6 * C + num(c, 'iAIWeight') * C
    up = c.get('Upkeep')
    if up in UPKEEP:
        p, q = UPKEEP[up]
        v -= int(0.8 * (max(0, (P * C - 8) * p // 100) + max(0, (C - 1) * q // 100)))
    for k in ('iDistanceMaintenanceModifier', 'iNumCitiesMaintenanceModifier'):
        v -= num(c, k) * max(0, C - 3) // 8
    w = {0: 3.0, 1: 2.0, 2: 4.0 / 3}
    for i, y in enumerate(c.get('YieldModifiers', (0, 0, 0))):
        v += int(y * C / 2.0 * w[i])
    cw = (1.0, 1.0, 0.5, 0.2)
    for i, y in enumerate(c.get('CommerceModifiers', (0, 0, 0, 0))):
        v += int(y * C / 3.0 * cw[i])
    for i, y in enumerate(c.get('CapitalCommerceModifiers', (0, 0, 0, 0))):
        v += int(y / 2.0 * cw[i])
    for i, y in enumerate(c.get('SpecialistExtraCommerces', (0, 0, 0, 0))):
        v += int(y * P * C / 15.0 * cw[i])
    v += num(c, 'iGreatPeopleRateModifier') * C // 10
    v += num(c, 'iTradeRoutes') * 2 * C
    v -= num(c, 'iWarWearinessModifier') * C // 50
    cap = 8 * C * num(c, 'iCivicHappiness') + 4 * C * num(c, 'iExtraHealth') + 8 * min(C, 8) * num(c, 'iLargestCityHappiness')
    cap += int(8 * C * (-num(c, 'iCivicPercentAnger')) * P / 100.0)
    for t, n in c.get('BuildingHappinessChanges', []):
        cap += 8 * n * C // 2          # guess: half the cities have the building
    return v, v + cap
