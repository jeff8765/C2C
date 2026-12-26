# -*- coding: ascii -*-
"""Checker for Horizons batch IA (round 11): the civic category Family. Read-only.

    python verify_ia.py

Checks the GENERATED files (not the generator's table) against
  * the plan: content\\r11\\civics\\CIVICS_PLAN_R11.tsv rows of batch IA - Type, display name, era, technology (the
    planned one if TECH_PLAN_R11.tsv holds it, else the plan's fallback), upkeep;
  * the new-category rules (ENGINE_FACTS_R7_CIVIC 6, PRIMER 4.6): one option file with exactly CIVICOPTION_HZ_FAMILY
    (Type + Description); the FIRST civic is the only tech-less one and carries no tag but its identity; every other
    civic has a technology at new-grid column >= 25 whose era is the plan's era; anarchy as DECISIONS_R11 6 (0, the two
    Ancient clans 1); the civics stand in the file by technology column;
  * tags: only the whitelist of ENGINE_FACTS_R7_CIVIC (a), nothing of its "Do NOT use" list, values in the sane
    ranges, iAIWeight 2..10 where present (validate_r11's advice);
  * every building named is a live or staged Type, available by the end of the civic's era and not obsolete before
    the era ends (an RD Type on a draft technology: the draft era must not be later than the civic's);
  * THE LADDER (house rule of the category): for every civic, every civic of an EARLIER era is no better in any line
    (growth, health, happiness, great people, each commerce, anger, building happiness in total) and worse in at least
    one - except the listed exceptions; and the AI estimate (arithmetic on CvPlayerAI::AI_civicValue terms for a
    made-up empire of the civic's own era, cities at their happiness cap) rises along the columns across eras;
  * texts: all keys, option name + TXT_KEY_CIVICOPTION_ABBR_HZ_FAMILY, ASCII, no % or raw < > &, pedia 90-150 words,
    strategy 1-2 sentences without digits;
  * art: one icon row per civic, id hz_civic_<name>, matching the Button.
Last line: "IA verify: OK" or "IA verify: N problems".
"""
import collections, csv, os, re, sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
IA = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import live_ia

OPTION = 'CIVICOPTION_HZ_FAMILY'
CIV_FILE = os.path.join(IA, 'Modules', 'Horizons', 'Horizons_IA_CIV4CivicInfos.xml')
OPT_FILE = os.path.join(IA, 'Modules', 'Horizons', 'Horizons_IA_CIV4CivicOptionInfos.xml')
TXT_FILE = os.path.join(IA, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_IA_CIV4GameText.xml')
ART_FILE = os.path.join(IA, 'art_IA.tsv')
PLAN_FILE = os.path.join(live_ia.R11, 'civics', 'CIVICS_PLAN_R11.tsv')

ANARCHY = {'CIVIC_HZ_MATRILINEAL_CLANS': 1, 'CIVIC_HZ_PATRILINEAL_CLANS': 1}   # DECISIONS_R11 6.2; all others 0
# lines an earlier-era civic may keep above a later one (the Ancient sidegrade's own line; notes_IA.md "Ladder")
EXCEPTIONS = set()        # (civic, line) pairs an earlier-era civic may keep above a later one: none since Patrilineal's GP swap
# deviations from the plan's technology (notes_IA.md "Deviations from the plan"): plan tech -> tech used
TECH_SWAP = {'CIVIC_HZ_FILIAL_DUTY': ('TECH_CONFUCIANISM', 'TECH_PHILOSOPHY')}   # Confucianism is bGlobal (one team only)

problems = []
notes = []


def bad(msg):
    problems.append(msg)


def ns(t):
    return t.split('}', 1)[1] if '}' in t else t


IDENTITY = {'CivicOptionType', 'Type', 'Description', 'Civilopedia', 'Strategy', 'Button', 'TechPrereq'}
RANGES = {
    'iAnarchyLength': (0, 3), 'iAIWeight': (2, 10), 'YieldModifiers': (-5, 20), 'CommerceModifiers': (-20, 25),
    'iCivicHappiness': (-2, 8), 'iExtraHealth': (-2, 3), 'BuildingHappinessChanges': (-3, 5), 'BuildingHealthChanges': (-3, 10),
    'iGreatPeopleRateModifier': (-25, 25), 'iPopulationgrowthratepercentage': (-25, 50), 'iCivicPercentAnger': (-25, 20),
    'Flavors': (0, 10), 'iLargestCityHappiness': (-2, 2), 'iWorkerSpeedModifier': (-20, 40), 'iTradeRoutes': (1, 2),
    'iDistanceMaintenanceModifier': (-15, 20), 'iNumCitiesMaintenanceModifier': (-15, 20), 'iFreeSpecialist': (1, 2),
}
DO_NOT_USE = {'iLandmarkHappiness', 'iCorporationSpreadRate', 'iEnslavementChance', 'iFreedomFighterChange', 'bFreedomFighter',
              'Categories', 'fRevIdxDistanceMod', 'iCityLimit', 'iCityOverLimitUnhappy', 'bMilitaryFoodProduction', 'bPolicy',
              'BonusMintedPercents', 'BonusCommerceModifiers', 'BuildingCommerceChanges', 'TerrainYieldChanges',
              'ImprovementHappinessChanges', 'ImprovementHealthPercentChanges', 'SpecialistYieldPercentChanges',
              'iReligionSpreadRate', 'iDistantUnitSupportCostModifier', 'bNoUnhealthyPopulation', 'bBuildingOnlyHealthy',
              'bAllReligionsActive', 'bBansNonStateReligions', 'iInflation'}
WHITELIST = set(RANGES) | {'Upkeep'}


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
            if t in ('YieldModifiers', 'CommerceModifiers'):
                c[t] = tuple(int(k.text) for k in kids)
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
    body = re.sub(r'<[^>]*>', '', s)
    if '<' in body or '>' in body:
        bad('%s: a raw < or >' % os.path.basename(path))
    if re.search(r'&(?!(amp|lt|gt|quot|apos|#\d+);)', s):
        bad('%s: a raw &' % os.path.basename(path))


# ------------------------------------------------------------------------------------------------ numbers of a civic
def num(c, k):
    v = c.get(k)
    if isinstance(v, str) and re.match(r'^-?\d+$', v):
        return int(v)
    return v if isinstance(v, int) else 0


def lines(c):
    """the category's lines, oriented so that MORE is better"""
    y = c.get('YieldModifiers', (0, 0, 0))
    cm = c.get('CommerceModifiers', (0, 0, 0, 0))
    bh = sum(n for _, n in c.get('BuildingHappinessChanges', []))
    return collections.OrderedDict([
        ('growth', -num(c, 'iPopulationgrowthratepercentage')), ('health', num(c, 'iExtraHealth')),
        ('happiness', num(c, 'iCivicHappiness')), ('great people', num(c, 'iGreatPeopleRateModifier')),
        ('gold', cm[0]), ('research', cm[1]), ('culture', cm[2]), ('espionage', cm[3]),
        ('calm', -num(c, 'iCivicPercentAnger')), ('building happiness', bh),
        ('food', y[0]), ('production', y[1]), ('commerce yield', y[2])])


# made-up empires by era: (cities, average size) - round 7's compare_ti.py model, as VP's verifier
MODEL = {'ANCIENT': (6, 8), 'CLASSICAL': (8, 11), 'MEDIEVAL': (10, 14), 'RENAISSANCE': (12, 18), 'INDUSTRIAL': (15, 22),
         'ATOMIC': (18, 28), 'INFORMATION': (20, 34), 'NANOTECH': (22, 40), 'TRANSHUMAN': (24, 50), 'STELLAR': (26, 60)}
ERA_INDEX = dict((e, i) for i, (e, _) in enumerate(live_ia.ERAS))
SCENARIOS = [('era empire', lambda era: MODEL[era]), ('16 cities', lambda era: (16, MODEL[era][1])),
             ('160 cities', lambda era: (160, max(68, MODEL[era][1])))]   # 161 cities / 11,000 citizens = the last game
UPKEEP = {'UPKEEP_LOW': (6, 20), 'UPKEEP_MEDIUM': (12, 40), 'UPKEEP_HIGH': (24, 60), 'UPKEEP_EXTREME': (48, 80)}


def ai_estimate(c, era, tight=True):
    """rough AI_civicValue for an empire of `era` (CvPlayerAI.cpp 13084-15248; my arithmetic, not a game run).
    tight = every city at its happiness / health cap (then a face is worth ~8 per city, a health ~4); else 0.
    growth: -GR x (sum over cities of min(3, happy + 1) x turns to grow) x (2 x era + 3) / (cities x 100)
    (13582-13629) with 20 turns to grow and happy factor 2 = 0.4 x |GR| x (2 x era + 3), not scaled by cities."""
    C, P = MODEL[era]
    e = ERA_INDEX[era]
    v = 6 * C + num(c, 'iAIWeight') * C
    up = c.get('Upkeep')
    if up:
        p, q = UPKEEP[up]
        v -= 0.8 * (max(0, (P * C - 8) * p / 100.0) + max(0, (C - 1) * q / 100.0))
    v += num(c, 'iGreatPeopleRateModifier') * C / 10.0
    for k in ('iDistanceMaintenanceModifier', 'iNumCitiesMaintenanceModifier'):     # for the live rows of compare_ia
        v -= num(c, k) * max(0, C - 3) / 8.0
    v += num(c, 'iTradeRoutes') * 2 * C + num(c, 'iWorkerSpeedModifier') * (1.5 * C) / 15.0
    w = (3.0, 2.0, 4.0 / 3)
    for i, y in enumerate(c.get('YieldModifiers', (0, 0, 0))):
        v += y * C / 2.0 * w[i]
    cw = (1.0, 1.0, 0.5, 0.2)
    for i, y in enumerate(c.get('CommerceModifiers', (0, 0, 0, 0))):
        v += y * C / 3.0 * cw[i]
    v += -num(c, 'iPopulationgrowthratepercentage') * 0.4 * (2 * e + 3)
    face = 8 if tight else 0
    v += num(c, 'iCivicHappiness') * face * C
    v += num(c, 'iExtraHealth') * face / 2.0 * C
    v += -num(c, 'iCivicPercentAnger') * P / 100.0 * face * C
    v += sum(n for _, n in c.get('BuildingHappinessChanges', [])) * 0.5 * face * C   # half the cities hold the building
    return v


# ------------------------------------------------------------------------------------------------ main
def main():
    raw_text_ok(CIV_FILE)
    raw_text_ok(OPT_FILE)
    raw_text_ok(TXT_FILE)
    plan = [r for r in csv.DictReader(open(PLAN_FILE, encoding='utf-8'), delimiter='\t') if r['batch'] == 'IA']
    pmap = dict((r['type'], r) for r in plan)

    # option file
    oroot = ET.parse(OPT_FILE).getroot()
    opts = [o for o in oroot.iter() if ns(o.tag) == 'CivicOptionInfo']
    if len(opts) != 1:
        bad('option file: %d entries' % len(opts))
    else:
        tags = [ns(x.tag) for x in opts[0]]
        if tags != ['Type', 'Description'] or opts[0][0].text != OPTION or opts[0][1].text != 'TXT_KEY_' + OPTION:
            bad('option entry must be exactly Type %s + Description' % OPTION)
    if ns(oroot.tag) != 'Civ4CivicOptionInfos' or ns(oroot[0].tag) != 'CivicOptionInfos':
        bad('option file root must be Civ4CivicOptionInfos/CivicOptionInfos (as VP)')

    civ = read_civics()
    types = [c.get('Type') for c in civ]
    if sorted(types) != sorted(pmap):
        bad('civics differ from the plan: extra %s, missing %s' % (sorted(set(types) - set(pmap)), sorted(set(pmap) - set(types))))
    techless = [c['Type'] for c in civ if c.get('TechPrereq', 'NONE') in ('', 'NONE')]
    if techless != ['CIVIC_HZ_KIN_BAND'] or civ[0]['Type'] != 'CIVIC_HZ_KIN_BAND':
        bad('exactly one tech-less civic, Kin Band, and it must be first (found %s)' % techless)
    if set(civ[0].keys()) - IDENTITY:
        bad('the default carries tags beyond its identity: %s' % sorted(set(civ[0].keys()) - IDENTITY))

    txt = read_text()
    for k in ('TXT_KEY_' + OPTION, 'TXT_KEY_CIVICOPTION_ABBR_HZ_FAMILY'):
        if not txt.get(k):
            bad('text missing: ' + k)
    art = dict((r['id'], r) for r in csv.DictReader(open(ART_FILE, encoding='utf-8'), delimiter='\t'))
    if len(art) != len(civ):
        bad('art rows %d, civics %d' % (len(art), len(civ)))

    info = []
    prev_col = 0
    for c in civ:
        t = c['Type']
        p = pmap.get(t)
        if c.get('CivicOptionType') != OPTION:
            bad('%s: CivicOptionType %s' % (t, c.get('CivicOptionType')))
        for k in ('Description', 'Civilopedia', 'Strategy'):
            key = c.get(k)
            if key not in txt:
                bad('%s: text key %s missing' % (t, key))
        if p and txt.get(c.get('Description')) != p['name']:
            bad('%s: display name %r, plan %r' % (t, txt.get(c.get('Description')), p['name']))
        ped = txt.get(c.get('Civilopedia'), '')
        if not 90 <= len(ped.split()) <= 150:
            bad('%s: pedia %d words' % (t, len(ped.split())))
        st = txt.get(c.get('Strategy'), '')
        if re.search(r'\d', st) or not 1 <= len(re.findall(r'[.!?](\s|$)', st)) <= 2:
            bad('%s: strategy needs 1-2 sentences without digits' % t)
        aid = os.path.basename(c.get('Button', '')).replace('.dds', '')
        if aid not in art or art[aid]['kind'] != 'icon':
            bad('%s: no icon row %s' % (t, aid))
        for k in c:
            if k in IDENTITY:
                continue
            if k in DO_NOT_USE:
                bad('%s: forbidden tag %s' % (t, k))
            elif k not in WHITELIST:
                bad('%s: tag %s is not on the whitelist' % (t, k))
            if k in RANGES:
                lo, hi = RANGES[k]
                v = c[k]
                vals = [n for _, n in v] if isinstance(v, list) else (list(v) if isinstance(v, tuple) else [num(c, k)])
                if k in ('CommerceModifiers', 'YieldModifiers'):
                    vals = [x for x in vals if x]
                for x in vals:
                    if not lo <= x <= hi:
                        bad('%s: %s value %s outside %s..%s' % (t, k, x, lo, hi))
        if t == 'CIVIC_HZ_KIN_BAND':
            continue
        # technology
        tech = c.get('TechPrereq')
        want = p['tech'] if p else None
        if t in TECH_SWAP and want == TECH_SWAP[t][0]:
            want = TECH_SWAP[t][1]
        if tech in live_ia.global_techs():
            bad('%s: technology %s is bGlobal - only one team could ever adopt the civic' % (t, tech))
        fb = p['fallback'] if p and p['fallback'] not in ('', '-') else None
        if fb:
            fb = fb.split()[0]
        x = live_ia.col(want) if want else None
        if x is None and want and live_ia.plan().get(want, {}).get('x_new'):
            x = int(live_ia.plan()[want]['x_new'])
        expect = want if x is not None else fb
        if tech != expect:
            bad('%s: technology %s, expected %s (plan %s, fallback %s)' % (t, tech, expect, want, fb))
        col = live_ia.col(tech)
        if col is None and live_ia.plan().get(tech, {}).get('x_new'):
            col = int(live_ia.plan()[tech]['x_new'])
        if col is None:
            bad('%s: technology %s has no column on the new grid' % (t, tech))
            continue
        if col < 25:
            bad('%s: technology column %d before the cut-off' % (t, col))
        era = live_ia.era_of_col(col)
        if p and era != p['era'].upper():
            # review r11-rev-c: DECISIONS_R11 12 accepts the architect's era moves - a note, not a problem
            print('NOTE %s: technology %s at column %d is %s, the civics plan said %s (decision 12)' % (t, tech, col, era, p['era']))
        if col < prev_col:
            bad('%s: file order is not by column (%d after %d)' % (t, col, prev_col))
        prev_col = col
        if num(c, 'iAnarchyLength') != ANARCHY.get(t, 0) or 'iAnarchyLength' not in c:
            bad('%s: iAnarchyLength %s, DECISIONS_R11 6 says %d' % (t, c.get('iAnarchyLength'), ANARCHY.get(t, 0)))
        # upkeep re-spaced (DECISIONS_R11 14; notes_IA.md "Ladder"): LOW up to the Classical era, MEDIUM after it
        want_up = 'UPKEEP_LOW'   # review r11-rev-c: LOW all along (decision 14, 161 cities: any upkeep step loses there)
        if c.get('Upkeep') != want_up:
            bad('%s: Upkeep %s, the batch rule says %s' % (t, c.get('Upkeep'), want_up))
        if p and c.get('Upkeep') != 'UPKEEP_' + p['upkeep']:
            notes.append('%s: upkeep %s (plan %s) - re-spaced for the ladder' % (t, c.get('Upkeep')[7:], p['upkeep']))
        # buildings alive in the civic's era
        lo, hi = live_ia.era_range(era)
        for b, n in c.get('BuildingHappinessChanges', []):
            rec = live_ia.building(b)
            if rec is None:
                bad('%s: building %s is neither live nor staged' % (t, b))
                continue
            src, btech, obs, cats = rec
            bx, how = live_ia.tech_col_any(btech)
            if bx is not None:
                if bx > hi:
                    bad('%s: %s needs %s at column %d, after the %s era ends (%d)' % (t, b, btech, bx, era, hi))
            elif how and how.startswith('DRAFT'):
                bera = how.split()[1]
                if ERA_INDEX[bera] > ERA_INDEX[era]:
                    bad('%s: %s needs the draft technology %s of a later era (%s)' % (t, b, btech, bera))
            else:
                bad('%s: %s needs %s, unknown' % (t, b, btech))
            if obs:
                ox = live_ia.col(obs)
                if ox is not None and ox <= hi:
                    bad('%s: %s is obsolete at %s (column %d) before the %s era ends (%d)' % (t, b, obs, ox, era, hi))
        info.append((t, col, era, c))

    # ---------------------------------------------------------------------------------------------- the ladder
    ladder_rows = []
    for i, (t, col, era, c) in enumerate(info):
        L = lines(c)
        for (t0, col0, era0, c0) in info[:i]:
            if ERA_INDEX[era0] >= ERA_INDEX[era]:
                continue           # same era: sidegrades allowed
            L0 = lines(c0)
            worse = [k for k in L if L[k] < L0[k] and (t0, k) not in EXCEPTIONS]
            better = [k for k in L if L[k] > L0[k]]
            if worse:
                bad('LADDER %s is below the earlier %s in %s' % (t, t0, ', '.join(worse)))
            if not better:
                bad('LADDER %s is not better than the earlier %s in any line' % (t, t0))
            # DECISIONS_R11 14: a later rung must win for the player's 16 cities AND a 160-city empire; both with
            # happiness at the cap and with happiness to spare (then only GP, commerce, growth, weight, upkeep count)
            for label, size in SCENARIOS:
                C, P = size(era)
                MODEL['_x'] = (C, P)
                ERA_INDEX['_x'] = ERA_INDEX[era]
                for tight in (True, False):
                    v, v0 = ai_estimate(c, '_x', tight), ai_estimate(c0, '_x', tight)
                    if v <= v0:
                        bad('LADDER (AI estimate, %s, %s, %s era) %s %.0f <= earlier %s %.0f' % (
                            label, 'at cap' if tight else 'spare', era, t, v, t0, v0))
        ladder_rows.append((t, col, era, ai_estimate(c, era, True), ai_estimate(c, era, False)))

    print('plan final marker: %s' % ('YES' if live_ia.plan_is_final() else 'no (provisional plan)'))
    print('ladder (AI estimate for an empire of the civic\'s own era; at cap / with spare happiness):')
    for t, col, era, v1, v2 in ladder_rows:
        print('  %-32s col %3d %-12s %7.0f / %7.0f' % (t, col, era, v1, v2))
    print('civics %d, options 1, text keys %d, art rows %d' % (len(civ), len(txt), len(art)))
    for n_ in notes:
        print('NOTE ' + n_)
    for p_ in problems:
        print('PROBLEM ' + p_)
    print('IA verify: %s' % ('OK' if not problems else '%d problems' % len(problems)))
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
