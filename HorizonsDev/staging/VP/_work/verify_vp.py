# -*- coding: ascii -*-
"""Checker for Horizons batch VP (round 8): the civic category Purpose. Read-only.

    python verify_vp.py            (about 20 seconds: it reads the live XML through live_types.py)

Checks the GENERATED files (not the generator's table) against:
  * the plan: content\\r8\\CIVICS_PLAN_R8.tsv rows of batch VP - Type, display name, technology, order (era by era);
  * the new-category rules of ENGINE_FACTS_R7_CIVIC.md 6 and ROUND7_GUIDE "Civics": one option file with exactly
    CIVICOPTION_HZ_PURPOSE; the FIRST civic of the category is the only tech-less one and carries no effect tag, no
    Upkeep, no anarchy; every other civic has a technology, an Upkeep and an anarchy weight (1 era civics, 2 destinies);
  * tags: only the whitelist of ENGINE_FACTS_R7_CIVIC (a), nothing from its "Do NOT use" list, values inside the
    sane ranges, iInflation absent, iAIWeight 0..10;
  * every Type named in a list is a LIVE Type of the right kind (Assets, read by live_types.py), on an enabled
    technology, not obsolete; no round-8 Type anywhere (the destiny batches are being written at the same time);
  * technologies: live and enabled, or a round-8 technology of the plan (TECH_PLAN_R8 rows of round 8, else the
    coordinator's TECH_DRAFT_R8), with the era of the civics plan;
  * texts: every key present, option name and TXT_KEY_CIVICOPTION_ABBR_HZ_PURPOSE present, ASCII only, no % < > &
    (raw), pedia 90-150 words, strategy 1-3 sentences without digits; Manifest Destiny's pedia names what it cost the
    displaced peoples (the coordinator's condition);
  * display names: not an existing display name (content\\r8\\names_existing_r8.tsv, exact, case-insensitive);
  * art: one icon row per civic with the button's id;
  * AI: every civic but the default has at least one line the AI's rating sees, and an ESTIMATE of that rating
    (my arithmetic on the terms of CvPlayerAI::AI_civicValue, CvPlayerAI.cpp 13084-15248, for made-up empires -
    not a game run) is printed for the notes.
Last line: "VP verify: OK" or "VP verify: N problems".
"""
import os, sys, re, collections
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
VP = os.path.dirname(HERE)
HZ = os.path.abspath(os.path.join(VP, '..', '..'))
R8 = os.path.join(HZ, 'content', 'r8')
sys.path.insert(0, HERE)

OPTION = 'CIVICOPTION_HZ_PURPOSE'
CIV_FILE = os.path.join(VP, 'Modules', 'Horizons', 'Horizons_VP_CIV4CivicInfos.xml')
OPT_FILE = os.path.join(VP, 'Modules', 'Horizons', 'Horizons_VP_CIV4CivicOptionInfos.xml')
TXT_FILE = os.path.join(VP, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_VP_CIV4GameText.xml')
ART_FILE = os.path.join(VP, 'art_VP.tsv')
DESTINIES = {'CIVIC_HZ_HARVEST_OF_THE_SUN', 'CIVIC_HZ_BEYOND_THE_CRADLE', 'CIVIC_HZ_BIOPHILIA', 'CIVIC_HZ_LEAGUE_OF_PEACE',
             'CIVIC_HZ_KEEPERS_OF_MEMORY'}

problems = []
notes = []


def bad(msg):
    problems.append(msg)


def ns(t):
    return t.split('}', 1)[1] if '}' in t else t


# ------------------------------------------------------------------------------------------------ whitelist and ranges
IDENTITY = {'CivicOptionType', 'Type', 'Description', 'Civilopedia', 'Strategy', 'Button', 'TechPrereq'}
# tag -> (min, max) for each number of the tag (lists: each value); from ENGINE_FACTS_R7_CIVIC (a) "sane range", widest column
RANGES = {
    'iAnarchyLength': (1, 3), 'iAIWeight': (0, 10),
    'YieldModifiers': (-5, 20), 'CapitalYieldModifiers': (-5, 15), 'TradeYieldModifiers': (-5, 10),
    'CommerceModifiers': (-20, 25), 'CapitalCommerceModifiers': (-5, 10),
    'iDistanceMaintenanceModifier': (-15, 20), 'iNumCitiesMaintenanceModifier': (-15, 20),
    'iHomeAreaMaintenanceModifier': (-20, 20), 'iOtherAreaMaintenanceModifier': (-20, 20),
    'iCorporationMaintenanceModifier': (-50, 30), 'iCivicHappiness': (-2, 8), 'iExtraHealth': (-2, 3),
    'iWarWearinessModifier': (-50, 100), 'BuildingHappinessChanges': (-3, 5), 'BuildingHealthChanges': (-3, 10),
    'BuildingProductionModifiers': (5, 20), 'UnitProductionModifiers': (10, 20), 'UnitCombatProductionModifiers': (10, 20),
    'iMilitaryProductionModifier': (-30, 20), 'iFreeExperience': (1, 10), 'iGreatPeopleRateModifier': (-25, 25),
    'iGreatGeneralRateModifier': (5, 35), 'iWorkerSpeedModifier': (-20, 40), 'iImprovementUpgradeRateModifier': (3, 20),
    'iTradeRoutes': (1, 2), 'iForeignTradeRouteModifier': (5, 35), 'iPopulationgrowthratepercentage': (-25, 50),
    'iFreeUnitUpkeepMilitaryPopPercent': (10, 45), 'iFreeUnitUpkeepCivilianPopPercent': (10, 45),
    'iStateReligionHappiness': (1, 3), 'iNonStateReligionHappiness': (-3, 3),
    'iStateReligionGreatPeopleRateModifier': (-20, 30), 'iStateReligionUnitProductionModifier': (5, 20),
    'iStateReligionBuildingProductionModifier': (5, 20), 'iLargestCityHappiness': (-2, 2), 'iHappyPerMilitaryUnit': (-1, 1),
    'iCivicPercentAnger': (-25, 20), 'iAttitudeShareMod': (-1, 1), 'CivicAttitudeChanges': (-3, 5), 'Flavors': (0, 10),
    'iNationalCaptureProbabilityModifier': (-100, 100), 'iNationalCaptureResistanceModifier': (-100, 100),
    'iFreeSpecialist': (1, 2), 'FreeSpecialistCounts': (1, 4), 'SpecialistExtraCommerces': (0, 5),
    'ImprovementYieldChanges': (-1, 3), 'SpecialistValids': (1, 1), 'Hurrys': (1, 1),
    'PropertyManipulators': (-50, 25),
}
DO_NOT_USE = {'iLandmarkHappiness', 'iCorporationSpreadRate', 'iEnslavementChance', 'iFreedomFighterChange', 'bFreedomFighter',
              'Categories', 'fRevIdxDistanceMod', 'iCityLimit', 'iCityOverLimitUnhappy', 'bMilitaryFoodProduction', 'bPolicy',
              'BonusMintedPercents', 'BonusCommerceModifiers', 'BuildingCommerceChanges', 'TerrainYieldChanges',
              'ImprovementHappinessChanges', 'ImprovementHealthPercentChanges', 'SpecialistYieldPercentChanges',
              'iReligionSpreadRate', 'iDistantUnitSupportCostModifier', 'bNoUnhealthyPopulation', 'bBuildingOnlyHealthy',
              'bAllReligionsActive', 'bBansNonStateReligions', 'iInflation'}
WHITELIST = set(RANGES) | {'Upkeep', 'bNoForeignTrade', 'bNoCorporations', 'bNoForeignCorporations', 'iMaxConscript',
                           'bUpgradeAnywhere', 'iExpInBorderModifier', 'bStateReligion', 'bNoNonStateReligionSpread',
                           'iStateReligionFreeExperience', 'WeLoveTheKing', 'SpecialistCommercePercentChanges',
                           'iRevIdxLocal', 'iRevIdxNational', 'iRevIdxSwitchTo', 'iRevDemocracyLevel', 'iRevLaborFreedom',
                           'iRevReligiousFreedom', 'iRevEnvironmentalProtection', 'bCanDoElection', 'bCommunism'}
# list tags -> (kind of the named Type, value element)
LISTS = {'BuildingProductionModifiers': 'building', 'BuildingHappinessChanges': 'building', 'BuildingHealthChanges': 'building',
         'UnitProductionModifiers': 'unit', 'UnitCombatProductionModifiers': 'unitcombat', 'FreeSpecialistCounts': 'specialist',
         'SpecialistValids': 'specialist', 'Flavors': 'flavor', 'Hurrys': 'hurry', 'CivicAttitudeChanges': 'civic'}


# ------------------------------------------------------------------------------------------------ read the generated files
def read_civics():
    root = ET.parse(CIV_FILE).getroot()
    out = []
    for ci in root.iter():
        if ns(ci.tag) != 'CivicInfo':
            continue
        c = collections.OrderedDict()
        for ch in ci:
            t = ns(ch.tag)
            kids = list(ch)
            if t in ('YieldModifiers', 'CapitalYieldModifiers', 'TradeYieldModifiers', 'CommerceModifiers',
                     'CapitalCommerceModifiers', 'SpecialistExtraCommerces'):
                c[t] = tuple(int(k.text) for k in kids)
            elif t == 'PropertyManipulators':
                lst = []
                for src in kids:
                    d = dict((ns(x.tag), (x.text or '').strip()) for x in src)
                    lst.append((d.get('PropertyType'), int(d.get('iAmountPerTurn', '0')), d))
                c[t] = lst
            elif kids:
                c[t] = [((k[0].text or '').strip(), int((k[1].text or '0').strip())) for k in kids]
            else:
                c[t] = (ch.text or '').strip()
        out.append(c)
    return out


def read_text():
    root = ET.parse(TXT_FILE).getroot()
    d = collections.OrderedDict()
    for t in root.iter():
        if ns(t.tag) == 'TEXT':
            k = v = None
            for ch in t:
                if ns(ch.tag) == 'Tag':
                    k = ch.text
                elif ns(ch.tag) == 'English':
                    v = ch.text or ''
            if k in d:
                bad('text key twice: %s' % k)
            d[k] = v
    return d


def raw_text_ok(path):
    s = open(path, 'rb').read()
    try:
        s = s.decode('ascii')
    except UnicodeDecodeError:
        bad('%s: not ASCII' % os.path.basename(path))
        return
    if '%' in s:
        bad('%s: a percent sign' % os.path.basename(path))
    body = re.sub(r'<[^>]*>', '', s)            # what is left outside tags must have no raw < > &
    if '<' in body or '>' in body:
        bad('%s: a raw < or >' % os.path.basename(path))
    if re.search(r'&(?!(amp|lt|gt|quot|apos|#\d+);)', s):
        bad('%s: a raw &' % os.path.basename(path))


def tsv(path):
    rows = open(path, encoding='utf-8').read().splitlines()
    head = rows[0].split('\t')
    return [dict(zip(head, r.split('\t'))) for r in rows[1:] if r.strip()]


# ------------------------------------------------------------------------------------------------ AI estimate
# made-up empires by era: (cities, average size) - round 7's compare_ti.py model
MODEL = {'ANCIENT': (6, 8), 'CLASSICAL': (8, 11), 'MEDIEVAL': (10, 14), 'RENAISSANCE': (12, 18), 'INDUSTRIAL': (15, 22),
         'ATOMIC': (18, 28), 'INFORMATION': (20, 34), 'NANOTECH': (22, 40), 'TRANSHUMAN': (24, 50), 'STELLAR': (26, 60)}
UPKEEP = {'UPKEEP_LOW': (6, 20), 'UPKEEP_MEDIUM': (12, 40), 'UPKEEP_HIGH': (24, 60), 'UPKEEP_EXTREME': (48, 80)}


def ai_estimate(c, C, P):
    """(total, flat part, visible lines) - my arithmetic, happiness / health / growth lines only roughly (see notes)."""
    v = 6 * C + int(c.get('iAIWeight', 0) or 0) * C
    flat = 0
    seen = []
    up = c.get('Upkeep')
    if up:
        p, q = UPKEEP[up]
        v -= int(0.8 * (max(0, (P * C - 8) * p // 100) + max(0, (C - 1) * q // 100)))
    def num(k):
        x = c.get(k)
        return int(x) if isinstance(x, str) and x.lstrip('-').isdigit() else 0
    gp = num('iGreatPeopleRateModifier')
    if gp:
        v += gp * C // 10; seen.append(k_('gp'))
    for k in ('iDistanceMaintenanceModifier', 'iNumCitiesMaintenanceModifier'):
        if num(k):
            v -= num(k) * max(0, C - 3) // 8; seen.append(k)
    if num('iMilitaryProductionModifier'):
        v += num('iMilitaryProductionModifier') * C * 100 // 500; seen.append('mil')
    if num('iWarWearinessModifier'):
        v -= num('iWarWearinessModifier') * C // 50; seen.append('ww')
    if num('iTradeRoutes'):
        v += num('iTradeRoutes') * 2 * C; seen.append('routes')
    if num('iAttitudeShareMod'):
        a = num('iAttitudeShareMod'); x = a * 4 if a < 0 else a * 3; v += x; flat += x; seen.append('share')
    if num('iWorkerSpeedModifier'):
        x = num('iWorkerSpeedModifier') * (3 * C // 2) // 15; v += x; seen.append('workers')
    w = {0: 3.0, 1: 2.0, 2: 4.0 / 3}
    for i, y in enumerate(c.get('YieldModifiers', (0, 0, 0))):
        if y:
            v += int(y * C / 2 * w[i]); seen.append('yield')
    cap_plot = (P, 2 * P, 3 * P)      # capital plot yields, guessed
    for i, y in enumerate(c.get('CapitalYieldModifiers', (0, 0, 0))):
        if y:
            x = int(y * cap_plot[i] / 80 * w[i]); v += x; flat += x; seen.append('capital yield')
    cw = (1.0, 1.0, 0.5, 0.2)          # commerce weights guessed: gold, research, culture, espionage (x weight / 500)
    for i, y in enumerate(c.get('CommerceModifiers', (0, 0, 0, 0))):
        if y:
            v += int(y * C / 3 * cw[i]); seen.append('commerce')
    for i, y in enumerate(c.get('CapitalCommerceModifiers', (0, 0, 0, 0))):
        if y:
            x = int(y / 2 * cw[i]); v += x; flat += x; seen.append('capital commerce')
    for k, f in (('BuildingProductionModifiers', 0.4), ('UnitProductionModifiers', 0.4), ('UnitCombatProductionModifiers', 2.0 / 3)):
        for t, n in c.get(k, []):
            x = int(n * f); v += x; flat += x
        if c.get(k):
            seen.append(k)
    # happiness / health: worth something only where cities are at their cap (CvPlayerAI.cpp 13069-13081, 14400-14440,
    # 14660-14700): one happy face there is about 3 x 90 / 25 = 11 per city at net 0, 6 at net +2, 0 from net +5; one
    # health about half that. Returned separately: 'bind' = every city at its cap, the total above = cities in surplus.
    bind = 0
    for k, per in (('iCivicHappiness', 8), ('iExtraHealth', 4), ('iStateReligionHappiness', 4)):
        if num(k):
            bind += num(k) * per * C; seen.append(k)
    ai_estimate.bind = bind
    if num('iPopulationgrowthratepercentage'):
        seen.append('growth')       # flat term (turns to grow x era), not modelled
    if num('iStateReligionGreatPeopleRateModifier'):
        seen.append('state-religion GP')   # counted only with a state religion; not modelled
    return v, flat, seen


def k_(s):
    return s


_dv = []


def dv_types():
    """Types staged by batch DV (the Voyage): its seedships and dock may be named by Beyond the Cradle (round 8 is
    installed as one; coordinator 2026-11-15, INSTALL_CHECKLIST_R8 item 9)"""
    if not _dv:
        import glob
        import re as _re
        d = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'DV', 'Modules')
        ts = set()
        for p in glob.glob(os.path.join(d, '**', '*.xml'), recursive=True):
            ts.update(_re.findall(r'<Type>(UNIT_HZ_SEEDSHIP_\w+|BUILDING_HZ_SEEDSHIP_\w+)</Type>',
                                  open(p, encoding='utf-8', errors='replace').read()))
        _dv.append(ts)
    return _dv[0]


# ------------------------------------------------------------------------------------------------ main
def main():
    import live_types as L
    live, files = L.load_all()
    techs = L.tech_table(live['tech'])

    # live building / unit extras: tech, obsolete tech
    bmeta = {}
    for t, e in live['building'].items():
        bmeta[t] = (e.get('PrereqTech') or '', e.get('ObsoleteTech') or '')
    umeta = dict((t, e.get('PrereqTech') or '') for t, e in live['unit'].items())

    civics = read_civics()
    text = read_text()
    for p in (CIV_FILE, OPT_FILE, TXT_FILE):
        raw_text_ok(p)

    # option file
    oroot = ET.parse(OPT_FILE).getroot()
    opts = [o for o in oroot.iter() if ns(o.tag) == 'CivicOptionInfo']
    if len(opts) != 1:
        bad('option file: %d options, expected 1' % len(opts))
    else:
        d = dict((ns(x.tag), (x.text or '').strip()) for x in opts[0])
        if d != {'Type': OPTION, 'Description': 'TXT_KEY_' + OPTION}:
            bad('option entry: %r' % d)
    if OPTION in live['civicoption']:
        bad('%s is already a live option' % OPTION)
    for k in ('TXT_KEY_' + OPTION, 'TXT_KEY_CIVICOPTION_ABBR_HZ_PURPOSE'):
        if not text.get(k):
            bad('missing text ' + k)

    # plan
    plan = [r for r in tsv(os.path.join(R8, 'CIVICS_PLAN_R8.tsv')) if r['batch'] == 'VP']
    if [r['type'] for r in plan] != [c.get('Type') for c in civics]:
        bad('Types / order differ from the plan:\n   plan %s\n   file %s' % ([r['type'] for r in plan], [c.get('Type') for c in civics]))
    pl = dict((r['type'], r) for r in plan)

    # round-8 technologies of the plan (rows of round 8, else the draft)
    r8tech = {}
    for r in tsv(os.path.join(R8, 'TECH_PLAN_R8.tsv')):
        if r.get('round') == '8' and r.get('type', '').startswith('TECH_HZ_'):
            r8tech[r['type']] = (r.get('era', ''), 'plan')
    for r in tsv(os.path.join(R8, 'TECH_DRAFT_R8.tsv')):
        t = r.get('type', '')
        if t.startswith('TECH_HZ_') and t not in r8tech:
            r8tech[t] = (r.get('era', ''), 'draft')

    names = collections.defaultdict(list)
    for r in tsv(os.path.join(R8, 'names_existing_r8.tsv')):
        if r.get('name'):
            names[r['name'].strip().lower()].append('%s %s' % (r.get('kind'), r.get('type')))

    art = dict((r['id'], r) for r in tsv(ART_FILE))
    ERA_OF = {'PREHISTORIC': 'Prehistoric', 'ANCIENT': 'Ancient', 'CLASSICAL': 'Classical', 'MEDIEVAL': 'Medieval',
              'RENAISSANCE': 'Renaissance', 'INDUSTRIAL': 'Industrial', 'ATOMIC': 'Atomic', 'INFORMATION': 'Information',
              'NANOTECH': 'Nanotech', 'TRANSHUMAN': 'Transhuman', 'GALACTIC': 'Stellar', 'STELLAR': 'Stellar'}

    est_rows = []
    techless = [c['Type'] for c in civics if c.get('TechPrereq', 'NONE') in ('', 'NONE')]
    if techless != [civics[0].get('Type')]:
        bad('tech-less civics %s: exactly one, and it must be the first' % techless)

    for i, c in enumerate(civics):
        T = c.get('Type', '?')
        if c.get('CivicOptionType') != OPTION:
            bad('%s: CivicOptionType %s' % (T, c.get('CivicOptionType')))
        if T in live['civic']:
            bad('%s: a live civic Type (never write an entry for a live civic)' % T)
        key = T[len('CIVIC_HZ_'):].lower()
        for k, want in (('Description', 'TXT_KEY_' + T), ('Civilopedia', 'TXT_KEY_%s_PEDIA' % T),
                        ('Strategy', 'TXT_KEY_%s_STRATEGY' % T),
                        ('Button', 'Art/Interface/Buttons/Horizons/hz_civic_%s.dds' % key)):
            if c.get(k) != want:
                bad('%s: %s is %r, expected %r' % (T, k, c.get(k), want))
        if ('hz_civic_' + key) not in art or art['hz_civic_' + key].get('kind') != 'icon':
            bad('%s: no icon row hz_civic_%s in art_VP.tsv' % (T, key))
        name = text.get('TXT_KEY_' + T, '')
        pedia = text.get('TXT_KEY_%s_PEDIA' % T, '')
        strat = text.get('TXT_KEY_%s_STRATEGY' % T, '')
        if T in pl and name != pl[T]['name']:
            bad('%s: name %r, plan %r' % (T, name, pl[T]['name']))
        if name.lower() in names:
            bad('%s: display name %r exists: %s' % (T, name, names[name.lower()][:3]))
        nw = len(pedia.split())
        if not 90 <= nw <= 150:
            bad('%s: pedia %d words' % (T, nw))
        ns_ = len(re.findall(r'[.!?](\s|$)', strat))
        if not 1 <= ns_ <= 3 or re.search(r'\d', strat):
            bad('%s: strategy needs 1-3 sentences and no digit' % T)
        tech = c.get('TechPrereq', 'NONE')
        if T in pl and tech != (pl[T]['tech'] if pl[T]['tech'] != 'NONE' else 'NONE'):
            bad('%s: tech %s, plan %s' % (T, tech, pl[T]['tech']))
        tags = [k for k in c if k not in IDENTITY]
        if i == 0:
            if tags:
                bad('%s (default): tags %s - the default carries none' % (T, tags))
            continue
        # technology
        if tech in techs:
            if not techs[tech]['enabled']:
                bad('%s: technology %s is disabled' % (T, tech))
            era = ERA_OF.get(techs[tech]['era'], techs[tech]['era'])
        elif tech in r8tech:
            era = ERA_OF.get(r8tech[tech][0].upper(), r8tech[tech][0])
            notes.append('%s: technology %s is a round-8 technology of the %s (not live yet)' % (T, tech, r8tech[tech][1]))
        else:
            bad('%s: technology %s is neither live nor in the round-8 plan' % (T, tech))
            era = '?'
        if T in pl and era != pl[T]['era']:
            bad('%s: era of %s is %s, plan %s' % (T, tech, era, pl[T]['era']))
        # upkeep, anarchy, weight
        if c.get('Upkeep') not in UPKEEP:
            bad('%s: Upkeep %r' % (T, c.get('Upkeep')))
        an = int(c.get('iAnarchyLength', '0'))
        want = 2 if T in DESTINIES else 1
        if an != want:
            bad('%s: iAnarchyLength %d, the batch rule says %d' % (T, an, want))
        # tags
        for k in tags:
            if k in DO_NOT_USE:
                bad('%s: tag %s is on the do-not-use list' % (T, k))
            elif k not in WHITELIST:
                bad('%s: tag %s is not on the whitelist' % (T, k))
            v = c[k]
            lo, hi = RANGES.get(k, (None, None))
            vals = []
            if isinstance(v, tuple):
                vals = [x for x in v if x]
            elif isinstance(v, list):
                vals = [x[1] for x in v]
            elif isinstance(v, str) and v.lstrip('-').isdigit():
                vals = [int(v)]
            if lo is not None:
                for x in vals:
                    if not lo <= x <= hi:
                        bad('%s: %s value %d outside %d..%d' % (T, k, x, lo, hi))
            if k == 'iPopulationgrowthratepercentage' and vals and vals[0] <= -100:
                bad('%s: growth percentage <= -100 breaks growth (trap 12)' % T)
            # named Types
            if k in LISTS:
                kind = LISTS[k]
                for t, n in v:
                    if t not in live[kind] and T == 'CIVIC_HZ_BEYOND_THE_CRADLE' and t in dv_types():
                        continue        # the agreed exception: batch DV's seedships and dock (coordinator 2026-11-15)
                    if t not in live[kind]:
                        bad('%s: %s names %s, not a LIVE %s' % (T, k, t, kind))
                        continue
                    if kind == 'building':
                        pt, ot = bmeta[t]
                        if pt and pt in techs and not techs[pt]['enabled']:
                            bad('%s: %s is on a disabled technology %s' % (T, t, pt))
                        if ot:
                            bad('%s: %s obsoletes with %s' % (T, t, ot))
                    if kind == 'unit':
                        pt = umeta[t]
                        if pt and pt in techs and not techs[pt]['enabled']:
                            bad('%s: %s is on a disabled technology %s' % (T, t, pt))
            if k == 'PropertyManipulators':
                for p, n, d in v:
                    if p not in live['property']:
                        bad('%s: property %s is not live' % (T, p))
                    if (d.get('PropertySourceType'), d.get('GameObjectType'), d.get('RelationType')) != \
                            ('PROPERTYSOURCE_CONSTANT', 'GAMEOBJECT_CITY', 'RELATION_ASSOCIATED'):
                        bad('%s: property source not in the live constant form' % T)
        if int(c.get('iAIWeight', '0') or 0) and not c.get('PropertyManipulators'):
            notes.append('%s: iAIWeight without a property line - give the reason in the notes' % T)
        # AI estimate
        era_key = {'Stellar': 'STELLAR'}.get(era, era.upper())
        C, P = MODEL.get(era_key, (20, 30))
        v, flat, seen = ai_estimate(c, C, P)
        if not seen:
            bad('%s: no line the AI rating sees' % T)
        fl = dict(c.get('Flavors', []))
        bind = ai_estimate.bind
        est_rows.append((name, era, C, 6 * C, v, v - 6 * C, v + bind - 6 * C, flat, max(fl.values()) * 5 if fl else 0,
                         ', '.join(sorted(set(seen)))))

    # Manifest Destiny: the pedia says what it cost the displaced
    md = text.get('TXT_KEY_CIVIC_HZ_MANIFEST_DESTINY_PEDIA', '')
    for w in ('displaced', 'Removal', 'Circassians', 'died'):
        if w not in md:
            bad('Manifest Destiny pedia does not say "%s"' % w)

    # report
    print('AI rating ESTIMATE (arithmetic, not a game run): empire of the civic\'s era; default = Endurance (6 per city);')
    print('flat = the part that does not grow with cities; flavour = a leader with flavour 5 in the civic\'s main flavour')
    print('delta = estimate - default with cities in happy / healthy surplus; at cap = the same with every city at its cap')
    print('  %-22s %-12s %4s %8s %9s %7s %7s %6s %8s  %s' % ('civic', 'era', 'C', 'default', 'estimate', 'delta', 'at cap',
                                                           'flat', 'flavour', 'lines seen'))
    for r in est_rows:
        print('  %-22s %-12s %4d %8d %9d %+7d %+7d %6d %8d  %s' % r)
    for n in notes:
        print('NOTE ' + n)
    for p in problems:
        print('PROBLEM ' + p)
    print('civics %d, options 1, text keys %d, art rows %d' % (len(civics), len(text), len(art)))
    print('VP verify: OK' if not problems else 'VP verify: %d problems' % len(problems))
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
