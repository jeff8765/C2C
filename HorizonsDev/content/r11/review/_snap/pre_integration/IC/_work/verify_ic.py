# -*- coding: ascii -*-
"""Checker for Horizons batch IC (round 11): the civic category Doctrine. Read-only.

    python verify_ic.py            (about 20 seconds: it reads the live XML through live_types.py)

Checks the GENERATED files (not the generator's table) against:
  * the plan: rows `batch` = IC of content\\r11\\civics\\CIVICS_PLAN_R11.tsv - Types, display names, era; technology = the
    plan's technology or its fallback (fallback only while TECH_PLAN_R11.tsv does not hold the planned one);
  * the new-category rules (ENGINE_FACTS_R7_CIVIC 6, PRIMER 4.6): one option file with exactly CIVICOPTION_HZ_DOCTRINE; the
    FIRST civic is the only tech-less one and carries no effect tag, no Upkeep, no anarchy, no AI weight; every other civic has
    a technology, an Upkeep and iAnarchyLength 1 (DECISIONS_R11 6.2);
  * the LADDER by technology column on the new grid (content\\r11\\weave\\grid_after.tsv; planned technologies: their x_new in
    TECH_PLAN_R11.tsv): the civics stand in column order in the file, no two share a column, and from rung to rung no ladder
    line falls (great generals, domestic great generals, experience in borders, capture resistance, war weariness (lower is
    better), espionage percent, the sum of unit-combat production, the sum of building production) and at least one rises;
  * tags: only the whitelist of ENGINE_FACTS_R7_CIVIC (a) (iDomesticGreatGeneralRateModifier is NOT on it - a PROBLEM unless
    gen_ic.USE_DGG was switched on by the coordinator, then a NOTE), nothing from its "Do NOT use" list, no yields in every city
    (YieldModifiers / CommerceModifiers other than espionage), values inside the sane ranges; iAIWeight 0..10, and above 3 a
    PROBLEM (the brief: at or near 0);
  * cut-off: every technology at new-grid column 25 or later (DECISIONS_R11 3); live technologies enabled; the era of the
    technology used = the plan's era (live: the tech's Era; planned: the plan's era);
  * alive: every unit combat named is LIVE, has a unit (Combat or SubCombatTypes) whose technology lies at or before the end
    of the civic's era, and one whose technology lies no more than 25 columns before the civic's column (the class is still
    being built then); every building named is LIVE, buildable by the end of the civic's era, on an enabled technology and not
    obsolete;
  * texts: every key, option name and TXT_KEY_CIVICOPTION_ABBR_HZ_DOCTRINE present, ASCII only, no % < > & (raw), pedia
    90-150 words, strategy 1-2 sentences without digits;
  * display names: not an existing display name (content\\r11\\names_existing_r11.tsv, exact, case-insensitive);
  * art: one icon row per civic with the button's id.
Last line: "IC verify: OK" or "IC verify: N problems".
"""
import collections, glob, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
IC = os.path.dirname(HERE)
HZ = os.path.abspath(os.path.join(IC, '..', '..'))
MOD = os.path.dirname(HZ)
R11 = os.path.join(HZ, 'content', 'r11')
sys.path.insert(0, HERE)

OPTION = 'CIVICOPTION_HZ_DOCTRINE'
CIV_FILE = os.path.join(IC, 'Modules', 'Horizons', 'Horizons_IC_CIV4CivicInfos.xml')
OPT_FILE = os.path.join(IC, 'Modules', 'Horizons', 'Horizons_IC_CIV4CivicOptionInfos.xml')
TXT_FILE = os.path.join(IC, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_IC_CIV4GameText.xml')
ART_FILE = os.path.join(IC, 'art_IC.tsv')
CUTOFF = 24

problems = []
notes = []


# review r11-rev-c (DECISIONS_R11 14): RW's staged buildings named by exact Type; pairings_r11.py checks them against RW
RW_PAIRS = ('BUILDING_HZ_DRILL_GROUND', 'BUILDING_HZ_KRIEGSSPIEL_ROOM', 'BUILDING_HZ_ARMY_GROUP_HQ',
            'BUILDING_HZ_JOINT_OPERATIONS_CENTRE', 'BUILDING_HZ_ORBITAL_COMMAND')


def bad(msg):
    problems.append(msg)


def ns(t):
    return t.split('}', 1)[1] if '}' in t else t


IDENTITY = {'CivicOptionType', 'Type', 'Description', 'Civilopedia', 'Strategy', 'Button', 'TechPrereq'}
# ENGINE_FACTS_R7_CIVIC (a) whitelist with sane ranges (widest column); round 7's validator list (hz_validate_r7.CIVIC_WHITELIST)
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
    'iLargestCityHappiness': (-2, 2), 'iHappyPerMilitaryUnit': (-1, 1), 'iCivicPercentAnger': (-25, 20),
    'iAttitudeShareMod': (-1, 1), 'CivicAttitudeChanges': (-3, 5), 'Flavors': (0, 10),
    'iNationalCaptureProbabilityModifier': (-100, 100), 'iNationalCaptureResistanceModifier': (-100, 100),
    'iExpInBorderModifier': (5, 50),
}
DO_NOT_USE = {'iLandmarkHappiness', 'iCorporationSpreadRate', 'iEnslavementChance', 'iFreedomFighterChange', 'bFreedomFighter',
              'Categories', 'fRevIdxDistanceMod', 'iCityLimit', 'iCityOverLimitUnhappy', 'bMilitaryFoodProduction', 'bPolicy',
              'BonusMintedPercents', 'BonusCommerceModifiers', 'BuildingCommerceChanges', 'TerrainYieldChanges',
              'ImprovementHappinessChanges', 'ImprovementHealthPercentChanges', 'SpecialistYieldPercentChanges',
              'iReligionSpreadRate', 'iDistantUnitSupportCostModifier', 'bNoUnhealthyPopulation', 'bBuildingOnlyHealthy',
              'bAllReligionsActive', 'bBansNonStateReligions', 'iInflation'}
WHITELIST = set(RANGES) | {'Upkeep', 'bNoForeignTrade', 'bNoCorporations', 'bNoForeignCorporations', 'iMaxConscript',
                           'bUpgradeAnywhere', 'bStateReligion', 'bNoNonStateReligionSpread', 'iStateReligionHappiness',
                           'iNonStateReligionHappiness', 'iStateReligionGreatPeopleRateModifier',
                           'iStateReligionUnitProductionModifier', 'iStateReligionBuildingProductionModifier',
                           'iStateReligionFreeExperience', 'WeLoveTheKing', 'SpecialistCommercePercentChanges', 'Hurrys',
                           'SpecialistValids', 'FreeSpecialistCounts', 'iFreeSpecialist', 'SpecialistExtraCommerces',
                           'ImprovementYieldChanges', 'PropertyManipulators', 'iRevIdxLocal', 'iRevIdxNational',
                           'iRevIdxSwitchTo', 'iRevDemocracyLevel', 'iRevLaborFreedom', 'iRevReligiousFreedom',
                           'iRevEnvironmentalProtection', 'bCanDoElection', 'bCommunism'}
LISTS = {'BuildingProductionModifiers': 'building', 'UnitCombatProductionModifiers': 'unitcombat', 'Flavors': 'flavor'}
LADDER = [('iGreatGeneralRateModifier', 1), ('iDomesticGreatGeneralRateModifier', 1), ('iExpInBorderModifier', 1),
          ('iNationalCaptureResistanceModifier', 1), ('iWarWearinessModifier', -1)]
ERA_NAME = {'GALACTIC': 'STELLAR'}


def tsv(path):
    rows = open(path, encoding='utf-8').read().splitlines()
    head = rows[0].split('\t')
    return [dict(zip(head, r.split('\t'))) for r in rows[1:] if r.strip()]


def read_civics():
    out = []
    for ci in ET.parse(CIV_FILE).getroot().iter():
        if ns(ci.tag) != 'CivicInfo':
            continue
        c = collections.OrderedDict()
        for ch in ci:
            t = ns(ch.tag)
            kids = list(ch)
            if t in ('YieldModifiers', 'CapitalYieldModifiers', 'TradeYieldModifiers', 'CommerceModifiers',
                     'CapitalCommerceModifiers', 'SpecialistExtraCommerces'):
                c[t] = tuple(int(k.text) for k in kids)
            elif kids:
                c[t] = [((k[0].text or '').strip(), int((k[1].text or '0').strip())) for k in kids]
            else:
                c[t] = (ch.text or '').strip()
        out.append(c)
    return out


def read_text():
    d = collections.OrderedDict()
    for t in ET.parse(TXT_FILE).getroot().iter():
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
    body = re.sub(r'<[^>]*>', '', s)
    if '<' in body or '>' in body:
        bad('%s: a raw < or >' % os.path.basename(path))
    if re.search(r'&(?!(amp|lt|gt|quot|apos|#\d+);)', s):
        bad('%s: a raw &' % os.path.basename(path))


def unit_subcombats(live_units):
    """unit Type -> set of combat classes (Combat + SubCombatTypes), read with comments blanked from the files live_types read"""
    import live_types as L
    out = collections.defaultdict(set)
    files = L._core_files('unit')
    leaves, _ = L.M.module_leaf_dirs('listed')
    for d in leaves:
        files += L.M.files_matching(d, '_CIV4UnitInfos.xml')
    for p in files:
        s = open(p, encoding='utf-8', errors='replace').read()
        s = re.sub(r'<!--.*?-->', lambda m: ' ' * len(m.group(0)), s, flags=re.S)
        for m in re.finditer(r'<UnitInfo>(.*?)</UnitInfo>', s, re.S):
            b = m.group(1)
            t = re.search(r'<Type>(\w+)</Type>', b)
            if not t or t.group(1) not in live_units:
                continue
            cs = set(re.findall(r'<UnitCombatType>(UNITCOMBAT_\w+)</UnitCombatType>', b))
            c = re.search(r'<Combat>(UNITCOMBAT_\w+)</Combat>', b)
            if c:
                cs.add(c.group(1))
            out[t.group(1)] |= cs
    return out


def main():
    import live_types as L
    live, files = L.load_all()
    techs = L.tech_table(live['tech'])
    grid = dict((r['type'], int(r['x_new'])) for r in tsv(os.path.join(R11, 'weave', 'grid_after.tsv')) if r['x_new'].isdigit())
    plan_rows = dict((r['type'], r) for r in tsv(os.path.join(R11, 'TECH_PLAN_R11.tsv'))
                     if r.get('round') == '11' and r.get('x_new', '').isdigit())

    def col(t):
        if t in plan_rows:
            return int(plan_rows[t]['x_new'])
        return grid.get(t)

    # era ranges on the new grid from the live technologies (enabled ones)
    erng = collections.defaultdict(list)
    for t, d in techs.items():
        if d['enabled'] and t in grid:
            erng[ERA_NAME.get(d['era'], d['era'])].append(grid[t])
    era_end = dict((e, max(xs)) for e, xs in erng.items())

    civics = read_civics()
    text = read_text()
    for p in (CIV_FILE, OPT_FILE, TXT_FILE):
        raw_text_ok(p)

    # option
    opts = [o for o in ET.parse(OPT_FILE).getroot().iter() if ns(o.tag) == 'CivicOptionInfo']
    if len(opts) != 1:
        bad('option file: %d options, expected 1' % len(opts))
    else:
        d = dict((ns(x.tag), (x.text or '').strip()) for x in opts[0])
        if d != {'Type': OPTION, 'Description': 'TXT_KEY_' + OPTION}:
            bad('option entry: %r' % d)
    if OPTION in live['civicoption']:
        bad('%s is already a live option' % OPTION)
    for k in ('TXT_KEY_' + OPTION, 'TXT_KEY_CIVICOPTION_ABBR_HZ_DOCTRINE'):
        if not text.get(k):
            bad('missing text ' + k)

    # plan
    plan = [r for r in tsv(os.path.join(R11, 'civics', 'CIVICS_PLAN_R11.tsv')) if r['batch'] == 'IC']
    if sorted(r['type'] for r in plan) != sorted(c.get('Type') for c in civics):
        bad('Types differ from the plan: plan %s, file %s' % (sorted(r['type'] for r in plan), sorted(c.get('Type') for c in civics)))
    pl = dict((r['type'], r) for r in plan)

    names = collections.defaultdict(list)
    for r in tsv(os.path.join(R11, 'names_existing_r11.tsv')):
        if r.get('name'):
            names[r['name'].strip().lower()].append('%s %s' % (r.get('kind'), r.get('type')))

    art = dict((r['id'], r) for r in tsv(ART_FILE))
    usub = unit_subcombats(live['unit'])
    ucol = {}
    for u, e in live['unit'].items():
        pt = (e.get('PrereqTech') or '') if e is not None else ''
        if pt and pt in techs and techs[pt]['enabled'] and pt in grid:
            ucol[u] = grid[pt]

    techless = [c['Type'] for c in civics if c.get('TechPrereq', 'NONE') in ('', 'NONE')]
    if techless != [civics[0].get('Type')]:
        bad('tech-less civics %s: exactly one, and it must be the first' % techless)

    prev = None
    rows = []
    for i, c in enumerate(civics):
        T = c.get('Type', '?')
        if c.get('CivicOptionType') != OPTION:
            bad('%s: CivicOptionType %s' % (T, c.get('CivicOptionType')))
        if T in live['civic']:
            bad('%s: a live civic Type' % T)
        key = T[len('CIVIC_HZ_'):].lower()
        for k, want in (('Description', 'TXT_KEY_' + T), ('Civilopedia', 'TXT_KEY_%s_PEDIA' % T),
                        ('Strategy', 'TXT_KEY_%s_STRATEGY' % T),
                        ('Button', 'Art/Interface/Buttons/Horizons/hz_civic_%s.dds' % key)):
            if c.get(k) != want:
                bad('%s: %s is %r, expected %r' % (T, k, c.get(k), want))
        if art.get('hz_civic_' + key, {}).get('kind') != 'icon':
            bad('%s: no icon row hz_civic_%s in art_IC.tsv' % (T, key))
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
        nsent = len(re.findall(r'[.!?](\s|$)', strat))
        if not 1 <= nsent <= 2 or re.search(r'\d', strat):
            bad('%s: strategy needs 1-2 sentences and no digit' % T)
        tech = c.get('TechPrereq', 'NONE')
        tags = [k for k in c if k not in IDENTITY]
        if i == 0:
            if tags:
                bad('%s (default): tags %s - the default carries none' % (T, tags))
            if tech not in ('', 'NONE'):
                bad('%s (default): has a technology' % T)
            continue
        # technology: the plan's, or its fallback while the plan lacks it
        p = pl.get(T, {})
        fb = (p.get('fallback') or '-').split(' ')[0]
        if tech == p.get('tech'):
            how = 'plan' if tech in plan_rows else 'live'
        elif tech == fb and p.get('tech') not in plan_rows and p.get('tech') not in grid:
            how = 'fallback for %s' % p.get('tech')
        elif tech == fb and T == 'CIVIC_HZ_SPACE_CONTROL':   # review r11-rev-c: kept on its fallback (gen_ic use_fallback)
            how = 'fallback by review (%s out of ladder order)' % p.get('tech')
        else:
            bad('%s: technology %s is neither the plan\'s %s nor its fallback %s (or the plan now holds the planned one)'
                % (T, tech, p.get('tech'), fb))
            how = '?'
        x = col(tech)
        if x is None:
            bad('%s: technology %s has no column on the new grid' % (T, tech))
            continue
        if x <= CUTOFF:
            bad('%s: technology %s at column %d, at or before the cut-off %d' % (T, tech, x, CUTOFF))
        if tech in techs:
            if not techs[tech]['enabled']:
                bad('%s: technology %s is disabled' % (T, tech))
            era = ERA_NAME.get(techs[tech]['era'], techs[tech]['era'])
        else:
            era = (plan_rows.get(tech, {}).get('era') or '?').upper()
        if era != p.get('era', '').upper():
            bad('%s: era of %s is %s, plan %s' % (T, tech, era, p.get('era')))
        # upkeep, anarchy, weight
        if c.get('Upkeep') not in ('UPKEEP_LOW', 'UPKEEP_MEDIUM', 'UPKEEP_HIGH', 'UPKEEP_EXTREME'):
            bad('%s: Upkeep %r' % (T, c.get('Upkeep')))
        if c.get('iAnarchyLength') != '1':
            bad('%s: iAnarchyLength %r, DECISIONS_R11 6.2 says 1' % (T, c.get('iAnarchyLength')))
        aiw = int(c.get('iAIWeight', '0') or 0)
        if aiw > 3:
            bad('%s: iAIWeight %d - the brief wants it at or near 0' % (T, aiw))
        # tags
        for k in tags:
            if k == 'iDomesticGreatGeneralRateModifier':
                import gen_ic
                if gen_ic.USE_DGG:
                    notes.append('%s: iDomesticGreatGeneralRateModifier (off the whitelist; USE_DGG switched on)' % T)
                else:
                    bad('%s: iDomesticGreatGeneralRateModifier is not on the whitelist' % T)
                continue
            if k in ('iAnarchyLength', 'Upkeep', 'iAIWeight'):
                continue
            if k in DO_NOT_USE:
                bad('%s: tag %s is on the do-not-use list' % (T, k))
            elif k not in WHITELIST:
                bad('%s: tag %s is not on the whitelist' % (T, k))
            if k in ('YieldModifiers', 'CapitalYieldModifiers', 'TradeYieldModifiers', 'CapitalCommerceModifiers'):
                bad('%s: %s - nothing in this category gives yields in every city' % (T, k))
            if k == 'CommerceModifiers' and any(c[k][:3]):
                bad('%s: CommerceModifiers other than espionage' % T)
            v = c[k]
            lo, hi = RANGES.get(k, (None, None))
            vals = []
            if isinstance(v, tuple):
                vals = [x_ for x_ in v if x_]
            elif isinstance(v, list):
                vals = [x_[1] for x_ in v]
            elif isinstance(v, str) and v.lstrip('-').isdigit():
                vals = [int(v)]
            if lo is not None:
                for x_ in vals:
                    if not lo <= x_ <= hi:
                        bad('%s: %s value %d outside %d..%d' % (T, k, x_, lo, hi))
            if k in LISTS:
                kind = LISTS[k]
                for t, n in v:
                    if t not in live[kind] and t not in RW_PAIRS:   # review: decision 14 RW pairings
                        bad('%s: %s names %s, not a LIVE %s' % (T, k, t, kind))
                        continue
                    if kind == 'unitcombat':
                        cols = sorted(ucol[u] for u, cs in usub.items() if t in cs and u in ucol)
                        if not cols or cols[0] > era_end.get(era, 999):
                            bad('%s: %s has no unit by the end of the %s era' % (T, t, era))
                        elif cols[-1] < x - 25:
                            bad('%s: %s - its newest unit (column %d) is more than 25 columns before the civic (%d)'
                                % (T, t, cols[-1], x))
                    if kind == 'building' and t not in RW_PAIRS:   # RW Types: checked by pairings_r11.py
                        e = live['building'][t]
                        pt, ot = (e.get('PrereqTech') or ''), (e.get('ObsoleteTech') or '')
                        if pt and pt in techs and not techs[pt]['enabled']:
                            bad('%s: %s is on a disabled technology %s' % (T, t, pt))
                        if pt and grid.get(pt, 0) > era_end.get(era, 999):
                            bad('%s: %s (technology %s, column %s) comes after the %s era' % (T, t, pt, grid.get(pt), era))
                        if ot:
                            bad('%s: %s obsoletes with %s' % (T, t, ot))
        # ladder by column
        d = dict(c)
        lk = [s * int(d.get(k, '0') or 0) for k, s in LADDER]
        lk.append((d.get('CommerceModifiers') or (0, 0, 0, 0))[3])
        lk.append(sum(n for _, n in d.get('UnitCombatProductionModifiers', [])))
        lk.append(sum(n for _, n in d.get('BuildingProductionModifiers', [])))
        if prev is not None:
            pT, px, pk = prev
            if x <= px:
                bad('%s: column %d is not after %s (column %d): the file must follow the column order' % (T, x, pT, px))
            if any(b_ < a_ for a_, b_ in zip(pk, lk)) or lk == pk:
                bad('ladder: %s %s is not above %s %s' % (T, lk, pT, pk))
        prev = (T, x, lk)
        rows.append((name, era.title(), tech, x, how, c.get('Upkeep', '').replace('UPKEEP_', ''), aiw, lk))

    print('Doctrine ladder by column (GG, dGG, XP in borders, capture resistance, -war weariness, espionage, unit-combat sum, '
          'building sum):')
    for r in rows:
        print('  %-21s %-11s %-34s %3d %-44s %-7s aiw %d  %s' % r)
    for n in notes:
        print('NOTE ' + n)
    for p_ in problems:
        print('PROBLEM ' + p_)
    print('civics %d, options 1, text keys %d, art rows %d' % (len(civics), len(text), len(art)))
    print('IC verify: OK' if not problems else 'IC verify: %d problems' % len(problems))
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
