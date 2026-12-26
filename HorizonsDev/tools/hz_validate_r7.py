# -*- coding: utf-8 -*-
"""Round 7 "Tapestry" checks of hz_validate.py (imported by it; not a program of its own).

What it adds (rules: content\\ROUND7_GUIDE.md, content\\r7\\ENGINE_FACTS_R7_TECH.md, ENGINE_FACTS_R7_CIVIC.md):
  prepare()            frozen cost columns (content\\r7\\cost_columns.tsv) and the TECH_HZ_* of the plan as technologies
  techs_<B>.tsv        the thread author's table of technologies and the four texts of each technology
  civics               *_CIV4CivicInfos.xml / *_CIV4CivicOptionInfos.xml against the civics plan and the tag whitelist
  rehome_<B>.tsv       proposals to move existing buildings / units onto the thread's technologies
  gp_names_<B>.tsv, hints_<B>.json
  art_<B>.tsv          one picture per technology, building, unit, civic, map resource; wonders icon + splash
  staging\\TX           the weave: runs content\\r7\\weave\\techweave.py verify and reports its result; re-home merge entries
  staging\\TR           map resources: hook (rules in content\\r7\\ENGINE_FACTS_R7_BONUS.md once it exists)
Only files of round-7 batches (tools\\hz_r7.py BATCHES) are touched: the batches of rounds 1-6 validate as before.
"""
import collections
import io
import json
import os
import re
import subprocess
import sys

from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hz_r7  # noqa: E402

HZ = os.path.dirname(HERE)
MOD = os.path.dirname(HZ)
ASSETS = os.path.join(MOD, 'Assets')
STAGING = os.environ.get('HZ_STAGING') or os.path.join(HZ, 'staging')      # the override is for proofs only
IDENT = re.compile(r'^[A-Z][A-Z0-9]*(_[A-Z0-9]+)+$')
BATCH_FILE = re.compile(r'^(?:zDepend_)?Horizons_([A-Z]{2})_', re.I)
EARTH = 'MAPCATEGORY_EARTH'


def ln(el):
    t = el.tag
    if not isinstance(t, str):
        return None
    return t.rsplit('}', 1)[-1]


def kids(el):
    return [c for c in el if ln(c) is not None]


def txt(el):
    return (el.text or '').strip() if el is not None else None


def words(s):
    s = re.sub(r'\[[^\]]*\]', ' ', s or '')
    return len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'\-]*", s))


def norm_name(s):
    s = re.sub(r'\[[^\]]*\]', '', s or '').strip().lower()
    s = re.sub(r'^(the|le|la) ', '', s)
    return re.sub(r'[^a-z0-9]+', ' ', s).strip()


def same_file(a, b):
    """True if two paths name one file - whatever way each was written (relative to the current folder, absolute,
    other case, other slashes)."""
    return os.path.normcase(os.path.abspath(a)) == os.path.normcase(os.path.abspath(b))


def batch_of_file(path):
    m = BATCH_FILE.match(os.path.basename(path))
    return m.group(1).upper() if m else None


def batch_of_root(root):
    b = os.path.basename(os.path.abspath(root))         # also for "." inside a batch folder
    return b if b in hz_r7.BATCHES else None


# ====================================================================================== references
def prepare(R):
    """Adds to the reference tables: 'cc' (frozen cost column) and 'pos' (place in the woven tree, old-column units)
    for every technology, and the TECH_HZ_* of the round-7 plan as technologies (era, cost column, thread)."""
    view, notes = hz_r7.cost_columns_view()
    R['frozen'] = view is not None
    for t, rec in R['techs'].items():
        if view is None:
            rec['cc'], rec['pos'] = rec['x'], float(rec['x'])
        elif t in view:
            rec['cc'], rec['pos'] = view[t]['cc'], view[t]['pos']
        else:
            rec['cc'], rec['pos'] = None, float(rec['x'])       # never the live grid for a cost: reported where used
    techs, problems = hz_r7.load_plan()
    R['plan_techs'] = techs
    for t, p in techs.items():
        if t in R['techs']:
            R['techs'][t]['plan'], R['techs'][t]['thread'] = p['state'], p['thread']
            continue
        cc = pos = None
        if p['state'] == 'final':
            if view is not None and t in view:
                cc, pos = view[t]['cc'], view[t]['pos']
            else:
                cc, pos = p['cost_col'], hz_r7.plan_position(p)[0]
        R['techs'][t] = {'era': p['era'], 'x': cc if cc is not None else 0, 'y': p.get('y', 0), 'enabled': True,
                         'desc': p['name'], 'cc': cc, 'pos': pos, 'plan': p['state'], 'thread': p['thread']}
    R['r7_notes'] = list(notes)
    R['r7_problems'] = list(problems)
    R['r7_rehomed'] = applied_rehomes()         # Type -> (old tech, new tech, mode) of tools\rehome_apply.py's ledger
    R['r7_rehomed_bonus'] = applied_bonus_rehomes()     # (Type, TechReveal | TechCityTrade) -> the same, bonus rows
    R['plan_names'] = {}
    for t, p in techs.items():
        R['plan_names'].setdefault(norm_name(p['name']), []).append(t)
    for t, c in hz_r7.load_civics_plan().items():
        R['plan_names'].setdefault(norm_name(c['name']), []).append(t)
    return R


def cost_column(R, tech_names):
    """(cost column, tech, problem) of the most advanced technology of a list (PrereqTech + TechTypes)."""
    best = None
    for t in tech_names:
        rec = R['techs'].get(t) if t else None
        if rec is None:
            continue
        if rec.get('pos') is None:
            return None, t, 'draft'
        if best is None or rec['pos'] > R['techs'][best]['pos']:
            best = t
    if best is None:
        return None, None, None
    rec = R['techs'][best]
    if rec.get('cc') is None:
        return None, best, 'unfrozen'
    return rec['cc'], best, None


# ====================================================================================== tables
def read_table(path, header, rep, rn, ascii_level='ERROR'):
    """Rows of a tab-separated table whose first line must be exactly `header`; None when it cannot be used."""
    raw = open(path, 'rb').read()
    try:
        raw.decode('ascii')
    except UnicodeDecodeError as e:
        line = raw.count(b'\n', 0, e.start) + 1
        msg = 'non-ASCII byte at line %d (plain ASCII only: no accented letters, curly quotes or long dashes)' % line
        (rep.err if ascii_level == 'ERROR' else rep.warn)(rn, '', msg)
    try:
        head, rows = hz_r7.read_tsv(path)
    except Exception as e:
        rep.err(rn, '', 'cannot be read as a tab-separated table: %s' % e)
        return None
    if head != list(header):
        rep.err(rn, '', 'header must be exactly: %s   (found: %s)' % ('  '.join(header), '  '.join(head) or 'nothing'))
        if not set(header) <= set(head):
            return None
    for r in rows:
        if r['_extra']:
            rep.warn(rn, 'line %d' % r['_n'], 'more columns than the header has (a stray tab?)')
    return rows


# ====================================================================================== techs_<B>.tsv
TECHS_HEADER = ('type', 'advisor', 'flavors', 'effects', 'quote_source')
EARLY_ERAS = ('C2C_ERA_PREHISTORIC', 'C2C_ERA_ANCIENT', 'C2C_ERA_CLASSICAL')
# the guide's whitelist of direct effects: tag -> allowed values (set, or (lo, hi))
EFFECTS = collections.OrderedDict([
    ('iTradeRoutes', set([1])), ('iHealth', set([1])), ('iHappiness', set([1])),
    ('iWorkerSpeedModifier', set([5, 10])), ('iFeatureProductionModifier', (10, 25)),
    ('iGlobalTradeModifier', set([5])), ('iGlobalForeignTradeModifier', set([5, 10])),
    ('iTradeMissionModifier', (10, 25)), ('bGoodyTech', set([1])), ('iPower', (1, 24)),
])


def _effect_problem(spec, tech, batch, mil_techs):
    """(level, message) list for one effects cell holding exactly one 'tag:value'."""
    out = []
    if ':' not in spec:
        return [('ERROR', 'effect %r is not written tag:value' % spec)]
    tag, val = [x.strip() for x in spec.split(':', 1)]
    if tag == 'DomainExtraMoves':
        if val.replace(' ', '') != 'DOMAIN_SEA=1':
            out.append(('ERROR', 'DomainExtraMoves may only be DOMAIN_SEA=1 (found %s)' % val))
        if batch != 'TQ':
            out.append(('WARN', 'DomainExtraMoves is for ship technologies only (thread TQ) - is %s one?' % tech['type']))
        return out
    if tag not in EFFECTS:
        return [('ERROR', 'effect <%s> is not in the guide\'s whitelist (%s, DomainExtraMoves:DOMAIN_SEA=1)'
                 % (tag, ', '.join(EFFECTS)))]
    try:
        v = int(val)
    except ValueError:
        return [('ERROR', 'effect %s: value %r is not a whole number' % (tag, val))]
    ok = EFFECTS[tag]
    if isinstance(ok, tuple):
        if not ok[0] <= v <= ok[1]:
            out.append(('ERROR', 'effect %s:%d is outside the guide\'s %d to %d' % (tag, v, ok[0], ok[1])))
    elif v not in ok:
        out.append(('ERROR', 'effect %s:%d - the guide allows only %s' % (tag, v, ' or '.join(str(x) for x in sorted(ok)))))
    if tag == 'bGoodyTech' and tech['era'] not in EARLY_ERAS:
        out.append(('ERROR', 'bGoodyTech is for Prehistoric, Ancient and Classical technologies only (%s is %s)'
                    % (tech['type'], tech['era'][len('C2C_ERA_'):].title())))
    if tag == 'iPower' and tech['type'] not in mil_techs:
        out.append(('WARN', 'iPower only where the technology unlocks a military unit: no staged unit with combat '
                            'strength has %s as its PrereqTech' % tech['type']))
    return out


def check_techs_tsv(ctx, root, batch, path):
    rep, R = ctx.rep, ctx.R
    rn = ctx.relname(path)
    thread = [t for t in hz_r7.thread_techs(batch)]
    ttypes = collections.OrderedDict((t['type'], t) for t in thread)
    draft = [t['type'] for t in thread if t['state'] != 'final']
    if draft:
        rep.warn(rn, '', 'the final plan (TECH_PLAN_R7.tsv) does not hold %d of this thread\'s %d technologies yet (%s): '
                         'they are taken from the draft, their cost column is unknown' % (len(draft), len(thread), ', '.join(draft)))
    rows = read_table(path, TECHS_HEADER, rep, rn, 'WARN')
    if rows is None:
        return
    # technologies that unlock a military unit of this run
    mil = set()
    for t, info in ctx.misc.get('UnitInfo', {}).items():
        try:
            if int(txt(info['tags'].get('iCombat')) or 0) > 0 and txt(info['tags'].get('PrereqTech')):
                mil.add(txt(info['tags'].get('PrereqTech')))
        except ValueError:
            pass
    seen = set()
    n_eff = 0
    for r in rows:
        t = r.get('type', '')
        where = t or ('line %d' % r['_n'])
        if t in seen:
            rep.err(rn, where, 'listed twice')
            continue
        seen.add(t)
        tech = ttypes.get(t)
        if tech is None:
            other = R['plan_techs'].get(t)
            if other is not None:
                rep.err(rn, where, 'belongs to thread %s (%s), not to %s' % (other['thread'], hz_r7.THREADS.get(other['thread'], '?'), batch))
            else:
                rep.err(rn, where, 'is not a technology of the round-7 plan (thread %s has: %s)' % (batch, ', '.join(ttypes)))
            continue
        adv = r.get('advisor', '')
        if not adv:
            rep.err(rn, where, 'no advisor (a technology without one crashes the "what to research" popup)')
        elif not adv.startswith('ADVISOR_') or adv not in R['types']:
            rep.err(rn, where, 'advisor %s is not a live advisor type (%s)' % (adv, ', '.join(sorted(x for x in R['types'] if x.startswith('ADVISOR_')))))
        # flavours
        fl = [x.strip() for x in r.get('flavors', '').split(';') if x.strip()]
        names = []
        for f in fl:
            if ':' not in f:
                rep.err(rn, where, 'flavour %r is not written FLAVOR_X:n' % f)
                continue
            fn, fv = [x.strip() for x in f.split(':', 1)]
            if not fn.startswith('FLAVOR_') or fn not in R['types']:
                rep.err(rn, where, 'flavour %s is not a live flavour type (%s)' % (fn, ', '.join(sorted(x for x in R['types'] if x.startswith('FLAVOR_')))))
            if fn in names:
                rep.err(rn, where, 'flavour %s given twice' % fn)
            names.append(fn)
            try:
                iv = int(fv)
            except ValueError:
                rep.err(rn, where, 'flavour %s: value %r is not a whole number' % (fn, fv))
                continue
            if not 1 <= iv <= 10:
                rep.err(rn, where, 'flavour %s:%d - values run from 1 to 10' % (fn, iv))
            elif fn == 'FLAVOR_MILITARY' and iv > 3:
                rep.warn(rn, where, 'FLAVOR_MILITARY %d: above 3 an AI planning a war refuses to trade the technology '
                                    '(keep 3 or below unless it really is military)' % iv)
        if not fl:
            rep.err(rn, where, 'no flavours: the AI would see no reason to research it')
        elif not 2 <= len(fl) <= 4:
            rep.warn(rn, where, '%d flavour%s; the guide asks for two to four' % (len(fl), '' if len(fl) == 1 else 's'))
        # effects
        eff = [x.strip() for x in r.get('effects', '').split(';') if x.strip()]
        if eff:
            n_eff += 1
        if len(eff) > 1:
            rep.err(rn, where, '%d effects; a technology may carry ONE small direct effect at most' % len(eff))
        for e in eff:
            for lvl, msg in _effect_problem(e, tech, batch, mil):
                (rep.err if lvl == 'ERROR' else rep.warn)(rn, where, msg)
        if not r.get('quote_source', ''):
            rep.err(rn, where, 'quote_source is empty: author, work and year of the quotation are needed for the fact check')
    for t in ttypes:
        if t not in seen:
            rep.err(rn, t, 'technology of thread %s has no row' % batch)
    if n_eff * 3 > max(len(ttypes), 1):
        rep.err(rn, '', '%d of %d technologies carry a direct effect; at most a third may (%d)' % (n_eff, len(ttypes), len(ttypes) // 3))
    check_tech_texts(ctx, batch, thread, rn)
    # what each technology unlocks in this batch
    unlocked = collections.Counter()
    for t, info in list(ctx.buildings.items()) + list(ctx.misc.get('UnitInfo', {}).items()):
        if batch_of_file(info['file']) != batch:
            continue
        pt = txt(info['tags'].get('PrereqTech'))
        if pt:
            unlocked[pt] += 1
        if 'TechTypes' in info['tags']:
            for c in kids(info['tags']['TechTypes']):
                unlocked[txt(c)] += 1
    if ctx.buildings or ctx.misc.get('UnitInfo'):
        for t in ttypes:
            if not unlocked[t]:
                rep.warn(rn, t, 'no building or unit of this batch has it as PrereqTech (every technology must unlock something)')


def check_tech_texts(ctx, batch, thread, rn):
    """The four texts of every technology of the thread, in the batch's own GameText file."""
    rep = ctx.rep
    st = ctx.staged_text
    for tech in thread:
        t = tech['type']
        base = 'TXT_KEY_' + t
        for suf in ('', '_PEDIA', '_QUOTE', '_STRATEGY'):
            key = base + suf
            ctx.ext['text_refs'].add(key)            # the weave's tech file (batch TX) refers to them
            if key not in st:
                rep.err(rn, t, 'text %s is missing from the batch\'s GameText' % key)
                continue
            f = os.path.basename(st[key][1])
            if batch_of_file(f) != batch:
                rep.err(rn, t, 'text %s is defined in %s, not in this batch\'s Horizons_%s_CIV4GameText.xml' % (key, f, batch))
        name = st.get(base, ('', ''))[0]
        if base in st and name != tech['name']:
            rep.err(rn, t, 'name text is "%s"; the plan\'s display name is "%s" (binding)' % (name, tech['name']))
        if base + '_PEDIA' in st:
            n = words(st[base + '_PEDIA'][0])
            if not 120 <= n <= 200:
                rep.warn(rn, t, '_PEDIA has %d words; the guide asks for 120 to 200' % n)
        if base + '_QUOTE' in st:
            q = st[base + '_QUOTE'][0]
            if len(q) > 220:
                rep.err(rn, t, '_QUOTE has %d characters; at most 220' % len(q))
            if not q.startswith('"'):
                rep.err(rn, t, '_QUOTE must start with a double quote: "Quotation." - Author')
            if '" - ' not in q:
                rep.err(rn, t, '_QUOTE must have the form "Quotation." - Author (closing quote, blank, hyphen, blank)')
            elif not q.split('" - ', 1)[1].strip():
                rep.err(rn, t, '_QUOTE names no author after the hyphen')
            if '[' in q or ']' in q:
                rep.err(rn, t, '_QUOTE holds square brackets (the game reads them as markup; the weave adds its own)')
            elif '(' in q or ')' in q:
                rep.warn(rn, t, '_QUOTE holds brackets (the guide: no brackets)')
        if base + '_STRATEGY' in st:
            n = words(st[base + '_STRATEGY'][0])
            if n > 60:
                rep.warn(rn, t, '_STRATEGY has %d words; one or two sentences are asked for' % n)


# ====================================================================================== civics
CIVIC_IDENTITY = set(['CivicOptionType', 'Type', 'Description', 'Civilopedia', 'Strategy', 'Help', 'Button', 'TechPrereq',
                      'iAnarchyLength', 'Upkeep'])
# ENGINE_FACTS_R7_CIVIC (a): the whitelist (besides the identity tags)
CIVIC_WHITELIST = set('''YieldModifiers CapitalYieldModifiers TradeYieldModifiers CommerceModifiers CapitalCommerceModifiers
 iDistanceMaintenanceModifier iNumCitiesMaintenanceModifier iHomeAreaMaintenanceModifier iOtherAreaMaintenanceModifier
 iCorporationMaintenanceModifier iCivicHappiness iExtraHealth iWarWearinessModifier BuildingHappinessChanges
 BuildingHealthChanges BuildingProductionModifiers UnitProductionModifiers UnitCombatProductionModifiers
 iMilitaryProductionModifier iFreeExperience iGreatPeopleRateModifier iGreatGeneralRateModifier iWorkerSpeedModifier
 iImprovementUpgradeRateModifier iTradeRoutes iForeignTradeRouteModifier iPopulationgrowthratepercentage
 iFreeUnitUpkeepMilitaryPopPercent iFreeUnitUpkeepCivilianPopPercent iInflation Hurrys SpecialistValids
 FreeSpecialistCounts iFreeSpecialist SpecialistExtraCommerces SpecialistCommercePercentChanges ImprovementYieldChanges
 iStateReligionHappiness iNonStateReligionHappiness iStateReligionGreatPeopleRateModifier
 iStateReligionUnitProductionModifier iStateReligionBuildingProductionModifier iStateReligionFreeExperience
 bStateReligion bNoNonStateReligionSpread iLargestCityHappiness iHappyPerMilitaryUnit iCivicPercentAnger
 iNationalCaptureProbabilityModifier iNationalCaptureResistanceModifier bNoForeignTrade bNoCorporations
 bNoForeignCorporations iMaxConscript bUpgradeAnywhere iExpInBorderModifier PropertyManipulators CivicAttitudeChanges
 iAttitudeShareMod Flavors iAIWeight WeLoveTheKing iRevIdxLocal iRevIdxNational iRevIdxSwitchTo iRevDemocracyLevel
 iRevLaborFreedom iRevReligiousFreedom iRevEnvironmentalProtection bCanDoElection bCommunism'''.split())
CIVIC_FORBIDDEN = {
    'iLandmarkHappiness': 'dead: overwritten by the next line the DLL reads',
    'iCorporationSpreadRate': 'dead, and it wipes iLandmarkHappiness (trap 13)',
    'iEnslavementChance': 'dead: no reader', 'iFreedomFighterChange': 'dead: no reader',
    'bFreedomFighter': 'dead: no reader', 'Categories': 'dead: used nowhere', 'fRevIdxDistanceMod': 'dead: not read',
    'iCityLimit': 'with Overexpansion a civic whose limit is below the owner\'s city count cannot be adopted',
    'iCityOverLimitUnhappy': 'belongs to iCityLimit',
    'bMilitaryFoodProduction': 'swamps the AI\'s rating for large empires (trap 10)',
}
for _t in ('bPolicy', 'BonusMintedPercents', 'BonusCommerceModifiers', 'BuildingCommerceChanges', 'TerrainYieldChanges',
           'ImprovementHappinessChanges', 'ImprovementHealthPercentChanges', 'SpecialistYieldPercentChanges',
           'iReligionSpreadRate', 'iDistantUnitSupportCostModifier', 'bNoUnhealthyPopulation', 'bBuildingOnlyHealthy',
           'bAllReligionsActive', 'bBansNonStateReligions'):
    CIVIC_FORBIDDEN[_t] = 'no live civic uses it: untested in this mod'
# tags whose value the AI's civic rating counts (ENGINE_FACTS_R7_CIVIC (a), column AI = yes)
CIVIC_AI_VISIBLE = set('''YieldModifiers CapitalYieldModifiers TradeYieldModifiers CommerceModifiers
 iDistanceMaintenanceModifier iNumCitiesMaintenanceModifier iCorporationMaintenanceModifier iWarWearinessModifier
 BuildingHappinessChanges BuildingHealthChanges BuildingProductionModifiers UnitProductionModifiers
 UnitCombatProductionModifiers iMilitaryProductionModifier iFreeExperience iGreatPeopleRateModifier
 iGreatGeneralRateModifier iWorkerSpeedModifier iImprovementUpgradeRateModifier iTradeRoutes
 iPopulationgrowthratepercentage iFreeUnitUpkeepMilitaryPopPercent iFreeUnitUpkeepCivilianPopPercent iInflation Hurrys
 FreeSpecialistCounts iFreeSpecialist SpecialistExtraCommerces ImprovementYieldChanges iStateReligionHappiness
 iNonStateReligionHappiness iLargestCityHappiness iHappyPerMilitaryUnit iCivicPercentAnger bNoForeignTrade
 bNoCorporations bNoForeignCorporations iMaxConscript bUpgradeAnywhere iExpInBorderModifier iAttitudeShareMod
 iAIWeight'''.split())
# sane ranges of plain number tags: tag -> (lo, hi) by era group (early = to Classical, middle = to Industrial, late)
CIVIC_RANGES = {
    'iAnarchyLength': ((0, 1), (0, 2), (0, 3)),
    'iDistanceMaintenanceModifier': ((-15, 25), (-15, 20), (-50, 60)),
    'iNumCitiesMaintenanceModifier': ((-15, 25), (-15, 20), (-50, 60)),
    'iHomeAreaMaintenanceModifier': ((-5, 5), (-10, 10), (-20, 20)),
    'iOtherAreaMaintenanceModifier': ((-5, 5), (-10, 10), (-20, 20)),
    'iCorporationMaintenanceModifier': ((-50, 30),) * 3,
    'iCivicHappiness': ((-2, 3), (-2, 3), (-2, 8)),
    'iExtraHealth': ((-2, 3),) * 3,
    'iWarWearinessModifier': ((-20, 20), (-20, 20), (-50, 100)),
    'iMilitaryProductionModifier': ((-20, 20),) * 3,
    'iFreeExperience': ((0, 2), (0, 7), (0, 10)),
    'iGreatPeopleRateModifier': ((-25, 25),) * 3,
    'iGreatGeneralRateModifier': ((-35, 35),) * 3,
    'iWorkerSpeedModifier': ((-20, 20), (-20, 20), (-40, 40)),
    'iImprovementUpgradeRateModifier': ((-20, 20),) * 3,
    'iTradeRoutes': ((-1, 1), (-1, 1), (-1, 2)),
    'iForeignTradeRouteModifier': ((-20, 20), (-20, 20), (-35, 35)),
    'iPopulationgrowthratepercentage': ((-25, 50),) * 3,
    'iFreeUnitUpkeepMilitaryPopPercent': ((0, 45),) * 3,
    'iFreeUnitUpkeepCivilianPopPercent': ((0, 45),) * 3,
    'iFreeSpecialist': ((0, 2), (0, 2), (0, 4)),
    'iStateReligionHappiness': ((-3, 3),) * 3, 'iNonStateReligionHappiness': ((-3, 3),) * 3,
    'iStateReligionGreatPeopleRateModifier': ((0, 20),) * 3, 'iStateReligionUnitProductionModifier': ((0, 20),) * 3,
    'iStateReligionBuildingProductionModifier': ((0, 20),) * 3, 'iStateReligionFreeExperience': ((0, 5),) * 3,
    'iLargestCityHappiness': ((-2, 2),) * 3, 'iHappyPerMilitaryUnit': ((-1, 1),) * 3,
    'iCivicPercentAnger': ((-25, 20),) * 3,
    'iNationalCaptureProbabilityModifier': ((-30, 30), (-30, 30), (-100, 100)),
    'iNationalCaptureResistanceModifier': ((-30, 30), (-30, 30), (-100, 100)),
    'iMaxConscript': ((0, 7),) * 3,
    'iAttitudeShareMod': ((-1, 1),) * 3,
    'iRevIdxLocal': ((-3, 5),) * 3, 'iRevIdxNational': ((-3, 3),) * 3, 'iRevIdxSwitchTo': ((-200, 100),) * 3,
}
# positional lists: tag -> (count, (hi early, hi middle, hi late), lowest trade-off value early / late)
CIVIC_POSITIONAL = {
    'YieldModifiers': (3, (4, 6, 10)), 'CapitalYieldModifiers': (3, (5, 5, 15)), 'TradeYieldModifiers': (3, (4, 5, 10)),
    'CommerceModifiers': (4, (5, 7, 10)), 'CapitalCommerceModifiers': (4, (5, 5, 10)),
    'SpecialistExtraCommerces': (4, (1, 1, 5)),
}
# lists of (type, value): list tag -> (item tag, type tag, type prefix, value tag, (lo, hi), further tags of the item)
# - the shapes of the live core file (reference cache, kind CivicInfo)
CIVIC_LISTS = {
    'BuildingHappinessChanges': ('BuildingHappinessChange', 'BuildingType', 'BUILDING_', 'iHappinessChange', (-5, 5), ()),
    'BuildingHealthChanges': ('BuildingHealthChange', 'BuildingType', 'BUILDING_', 'iHealthChange', (-10, 10), ()),
    'BuildingProductionModifiers': ('BuildingProductionModifier', 'BuildingType', 'BUILDING_', 'iProductionModifier', (5, 20), ()),
    'UnitProductionModifiers': ('UnitProductionModifier', 'UnitType', 'UNIT_', 'iProductionModifier', (10, 20), ()),
    'UnitCombatProductionModifiers': ('UnitCombatProductionModifier', 'UnitCombatType', 'UNITCOMBAT_', 'iProductionModifier', (10, 20), ()),
    'CivicAttitudeChanges': ('CivicAttitudeChange', 'CivicType', 'CIVIC_', 'iAttitudeChange', (-3, 5), ('Description',)),
    'Hurrys': ('Hurry', 'HurryType', 'HURRY_', 'bHurry', (1, 1), ()),
    'SpecialistValids': ('SpecialistValid', 'SpecialistType', 'SPECIALIST_', 'bValid', (1, 1), ()),
    'FreeSpecialistCounts': ('FreeSpecialistCount', 'SpecialistType', 'SPECIALIST_', 'iFreeSpecialistCount', (1, 4), ()),
    'Flavors': ('Flavor', 'FlavorType', 'FLAVOR_', 'iFlavor', (0, 10), ()),
}
# lists of (type, positional numbers): list tag -> (item tag, type tag, numbers tag, count, (lo, hi))
CIVIC_NESTED = {
    'ImprovementYieldChanges': ('ImprovementYieldChange', 'ImprovementType', 'ImprovementYields', 3, (-1, 3)),
    'SpecialistCommercePercentChanges': ('SpecialistCommercePercentChange', 'SpecialistType', 'SpecialistCommercePercents', 4, (-100, 200)),
}
# prefix every type-name tag of a civic must carry (exact resolution against the live XML)
TYPE_TAG_PREFIX = {
    'BuildingType': 'BUILDING_', 'UnitType': 'UNIT_', 'UnitCombatType': 'UNITCOMBAT_', 'CivicType': 'CIVIC_',
    'HurryType': 'HURRY_', 'SpecialistType': 'SPECIALIST_', 'FlavorType': 'FLAVOR_', 'ImprovementType': 'IMPROVEMENT_',
    'PropertyType': 'PROPERTY_', 'TerrainType': 'TERRAIN_', 'FeatureType': 'FEATURE_', 'BonusType': 'BONUS_',
    'TechPrereq': 'TECH_', 'CivicOptionType': 'CIVICOPTION_', 'Upkeep': 'UPKEEP_', 'SpecialBuildingType': 'SPECIALBUILDING_',
}
PROPERTY_RANGES = {'PROPERTY_CRIME': (-25, 10), 'PROPERTY_EDUCATION': (-5, 25), 'PROPERTY_DISEASE': (-4, 4),
                   'PROPERTY_AIR_POLLUTION': (-50, 5), 'PROPERTY_WATER_POLLUTION': (-50, 5),
                   'PROPERTY_TOURISM': (-10, 25), 'PROPERTY_FLAMMABILITY': (-25, 10)}
ERA_GROUP = {'C2C_ERA_PREHISTORIC': 0, 'C2C_ERA_ANCIENT': 0, 'C2C_ERA_CLASSICAL': 0, 'C2C_ERA_MEDIEVAL': 1,
             'C2C_ERA_RENAISSANCE': 1, 'C2C_ERA_INDUSTRIAL': 1}
ROOTS = {'CivicInfo': ('Civ4CivicInfos', 'CivicInfos'), 'CivicOptionInfo': ('Civ4CivicOptionInfos', 'CivicOptionInfos'),
         'TechInfo': ('Civ4TechInfos', 'TechInfos')}
_live_options = []


def live_civic_options():
    """The civic options of the core file, in order - and (round 11, tools-B 2026-11-28) those of the INSTALLED pack
    (Assets/Modules/Horizons/*_CIV4CivicOptionInfos.xml: round 7's Justice and Foreign Policy, round 8's Purpose), which
    are live categories for every later round."""
    if not _live_options:
        files = [os.path.join(ASSETS, 'XML', 'Civilizations', 'CIV4CivicOptionInfos.xml')]
        hd = os.path.join(ASSETS, 'Modules', 'Horizons')
        files += sorted(os.path.join(hd, f) for f in (os.listdir(hd) if os.path.isdir(hd) else [])
                        if f.lower().endswith('_civ4civicoptioninfos.xml'))
        for p in files:
            root = etree.parse(p, etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
            for e in root.iter():
                if ln(e) == 'CivicOptionInfo':
                    tn = [c for c in kids(e) if ln(c) == 'Type']
                    if tn and txt(tn[0]) not in _live_options:
                        _live_options.append(txt(tn[0]))
    return _live_options


def check_root(ctx, kind, root, rn):
    """The loader finds entries by the literal path /Root/List/Entry: a wrong root loads nothing, silently."""
    want = ROOTS.get(kind)
    if not want:
        return
    if ln(root) != want[0]:
        ctx.rep.err(rn, '', 'root element is <%s>; the loader looks for <%s><%s><%s> and would read nothing' % (ln(root), want[0], want[1], kind))
        return
    for c in kids(root):
        if ln(c) != want[1]:
            ctx.rep.err(rn, '', 'unexpected <%s> under <%s> (only <%s>)' % (ln(c), want[0], want[1]))
            continue
        for e in kids(c):
            if ln(e) != kind:
                ctx.rep.err(rn, '', 'unexpected <%s> under <%s> (only <%s> entries)' % (ln(e), want[1], kind))
    for e in root.iter():
        if ln(e) == kind and (e.getparent() is None or ln(e.getparent()) != want[1] or e.getparent().getparent() is not root):
            ctx.rep.err(rn, txt(e.find('{*}Type')) or '', '<%s> is not directly under <%s><%s>: the loader would not read it' % (kind, want[0], want[1]))


def _is_live_type(ctx, v):
    """A Type of the game as it is installed today (the mod, or a batch of rounds 1-6)."""
    if v in ctx.R['types_live']:
        return True
    b = ctx.ext['types'].get(v)
    return b is not None and b not in hz_r7.BATCHES


def _ints(el):
    out = []
    for c in kids(el):
        try:
            out.append(int(txt(c)))
        except (TypeError, ValueError):
            out.append(None)
    return out


def check_civics(ctx):
    rep, R = ctx.rep, ctx.R
    civics = ctx.misc.get('CivicInfo', {})
    options = ctx.misc.get('CivicOptionInfo', {})
    if not civics and not options and not ctx.civic_patches:
        return
    plan = hz_r7.load_civics_plan()
    live_opts = live_civic_options()
    st = ctx.staged_text
    for rn, t in ctx.civic_patches:
        rep.err(rn, t, 'an entry for a LIVE civic (zDepend / same Type): the merge loses its UnitProductionModifiers and '
                       'the texts of its CivicAttitudeChanges and unbalances later switches (ENGINE_FACTS_R7_CIVIC trap 6)')
    # ---- options
    for t, info in sorted(options.items(), key=lambda kv: kv[1]['order']):
        rn, tags = info['file'], info['tags']
        b = batch_of_file(rn)
        want = hz_r7.CIVIC_BATCHES.get(b)
        if want is None:
            rep.err(rn, t, 'a civic option outside the civics batches (%s)' % ', '.join(hz_r7.CIVIC_BATCHES))
        elif t != want:
            rep.err(rn, t, 'batch %s owns exactly one new option, %s' % (b, want))
        m = re.match(r'^CIVICOPTION_HZ_([A-Z0-9]+(?:_[A-Z0-9]+)*)$', t)
        name = m.group(1) if m else t.split('CIVICOPTION_', 1)[-1]
        d = txt(tags.get('Description'))
        if d != 'TXT_KEY_CIVICOPTION_HZ_' + name:
            rep.err(rn, t, '<Description> must be TXT_KEY_CIVICOPTION_HZ_%s (found %s)' % (name, d))
        for tag in tags:
            if tag not in ('Type', 'Description'):
                rep.err(rn, t, '<%s>: a civic option holds Type and Description, nothing else' % tag)
        ab = 'TXT_KEY_CIVICOPTION_ABBR_HZ_' + name
        ctx.ext['text_refs'].add(ab)            # read by the Foreign Advisor patch, not by XML
        if ab not in st:
            rep.err(rn, t, 'text %s (the short column title for the Foreign Advisor) is missing' % ab)
        elif len(st[ab][0]) > 12:
            rep.warn(rn, t, 'column title "%s" is long (live titles have 3 to 9 characters)' % st[ab][0])
        if not any(txt(c['tags'].get('CivicOptionType')) == t for c in civics.values()):
            rep.err(rn, t, 'no civic of this run belongs to the option: every player would hold NO_CIVIC there (crash, trap 2)')
    # ---- civics
    by_option = collections.OrderedDict()
    for t, info in sorted(civics.items(), key=lambda kv: (kv[1]['file'], kv[1]['order'])):
        by_option.setdefault(txt(info['tags'].get('CivicOptionType')), []).append(t)
    seen_batches = set()
    for t, info in sorted(civics.items(), key=lambda kv: (kv[1]['file'], kv[1]['order'])):
        rn, tags, el = info['file'], info['tags'], info['el']
        b = batch_of_file(rn)
        seen_batches.add(b)
        if b not in hz_r7.CIVIC_BATCHES:
            rep.err(rn, t, 'civics belong to batches %s only' % ' and '.join(hz_r7.CIVIC_BATCHES))
        m = re.match(r'^CIVIC_HZ_([A-Z0-9]+(?:_[A-Z0-9]+)*)$', t)
        name = m.group(1) if m else t.split('CIVIC_', 1)[-1]
        p = plan.get(t)
        opt = txt(tags.get('CivicOptionType'))
        # round 11 (tools-B): an installed pack category (live_opts) or one another staged batch defines is no NEW
        # category of this run - only the run's own options, or an unknown CIVICOPTION_HZ_* (reported below), are
        new_opt = opt in options or ((opt or '').startswith('CIVICOPTION_HZ_') and opt not in live_opts and
                                     not (opt in ctx.ext['types'] and ctx.ext['kind'].get(opt) == 'CivicOptionInfo'))
        # the plan
        if p is None:
            rep.err(rn, t, 'not in CIVICS_PLAN_R7.tsv: the list of civics is fixed')
        else:
            if p['batch'] != b:
                rep.err(rn, t, 'the plan gives this civic to batch %s' % p['batch'])
            if opt != p['option']:
                rep.err(rn, t, 'CivicOptionType is %s; the plan says %s' % (opt, p['option']))
            d = txt(tags.get('Description'))
            if d in st and st[d][0] != p['name']:
                rep.err(rn, t, 'name text is "%s"; the plan\'s name is "%s" (binding)' % (st[d][0], p['name']))
        # identity
        if not opt:
            rep.err(rn, t, 'no <CivicOptionType>: the engine would index option -1 (trap 4)')
        elif opt not in live_opts and opt not in options and not (opt in ctx.ext['types'] and ctx.ext['kind'].get(opt) == 'CivicOptionInfo'):
            rep.err(rn, t, 'CivicOptionType %s is neither a live option nor a staged one' % opt)
        for tag, want in (('Description', 'TXT_KEY_CIVIC_HZ_' + name), ('Civilopedia', 'TXT_KEY_CIVIC_HZ_%s_PEDIA' % name),
                          ('Strategy', 'TXT_KEY_CIVIC_HZ_%s_STRATEGY' % name),
                          ('Button', 'Art/Interface/Buttons/Horizons/hz_civic_%s.dds' % name.lower())):
            v = txt(tags.get(tag))
            if v is None:
                rep.err(rn, t, 'missing <%s> (%s)' % (tag, want))
            elif v != want:
                rep.err(rn, t, '<%s> is %s; the naming rule needs %s' % (tag, v, want))
        ped = txt(tags.get('Civilopedia'))
        if ped in st:
            n = words(st[ped][0])
            if not 90 <= n <= 150:
                rep.warn(rn, t, '_PEDIA has %d words; the guide asks for 90 to 150' % n)
        sk = txt(tags.get('Strategy'))
        if sk in st and words(st[sk][0]) > 60:
            rep.warn(rn, t, '_STRATEGY has %d words; one or two sentences are asked for (it is shown on the civics screen)' % words(st[sk][0]))
        # technology
        tech = txt(tags.get('TechPrereq'))
        techless = tech in (None, '', 'NONE')
        first = bool(by_option.get(opt)) and by_option[opt][0] == t
        era = None
        if not techless:
            trec = R['techs'].get(tech)
            era = trec['era'] if trec else None
            if p is not None and p['tech'] and tech != p['tech']:
                rep.warn(rn, t, 'TechPrereq is %s; the plan says %s (allowed with a reason in the notes)' % (tech, p['tech']))
        grp = ERA_GROUP.get(era, 2)
        if new_opt:
            n_techless = [x for x in by_option.get(opt, []) if txt(civics[x]['tags'].get('TechPrereq')) in (None, '', 'NONE')]
            if first and not techless:
                rep.err(rn, t, 'the FIRST civic of the new option %s must be its default without a technology (found TechPrereq %s): '
                               'no tech-less civic first means NO_CIVIC for every player (trap 2)' % (opt, tech))
            if techless and not first:
                rep.err(rn, t, 'a tech-less civic of a new option must be its first entry (the default is the first tech-less civic by index)')
            if first and len(n_techless) != 1:
                rep.err(rn, t, 'option %s has %d tech-less civics (%s); exactly one, the default' % (opt, len(n_techless), ', '.join(n_techless) or 'none'))
        elif techless:
            rep.err(rn, t, 'no TechPrereq in the existing option %s: a tech-less civic there is free from turn 0 and may '
                           'become the default of civilizations (never add one to an old category)' % opt)
        default = new_opt and techless
        # tags
        for tag, c in tags.items():
            if tag in CIVIC_FORBIDDEN:
                rep.err(rn, t, '<%s> must not be used (%s; ENGINE_FACTS_R7_CIVIC (a))' % (tag, CIVIC_FORBIDDEN[tag]))
            elif tag not in CIVIC_IDENTITY and tag not in CIVIC_WHITELIST:
                rep.warn(rn, t, '<%s> is not in the civic tag whitelist (ENGINE_FACTS_R7_CIVIC (a))' % tag)
        if default:
            for tag, c in tags.items():
                if tag in ('CivicOptionType', 'Type', 'Description', 'Civilopedia', 'Strategy', 'Help', 'Button'):
                    continue
                if tag == 'TechPrereq' and txt(c) in ('', 'NONE'):
                    continue
                vals = [txt(x) for x in c.iter() if ln(x) is not None and not len(x)]
                if all(v in ('', '0', 'NONE') for v in vals):
                    continue
                rep.err(rn, t, 'the default of a new option must have no effect, no upkeep and iAnarchyLength 0 (found <%s>): an old '
                               'save receives it without its effects being applied (trap 8)' % tag)
        else:
            if 'Upkeep' not in tags or txt(tags.get('Upkeep')) in ('', 'NONE'):
                rep.warn(rn, t, 'no <Upkeep>: a civic is a choice with a price')
        _check_civic_values(ctx, t, info, grp, default)
        # every type name resolves exactly, against the game as installed
        for c in el.iter():
            tag = ln(c)
            if tag is None or len(c) or tag == 'Type':
                continue
            v = txt(c)
            pref = TYPE_TAG_PREFIX.get(tag)
            if pref is None or not v or v == 'NONE':
                continue
            if not v.startswith(pref):
                rep.err(rn, t, '<%s> holds %s, which is not a %s type' % (tag, v, pref.rstrip('_')))
                continue
            if tag == 'TechPrereq':
                continue        # checked with the technologies (plan techs included)
            if tag == 'CivicType' and v in civics:
                continue        # the batch's own civics may name each other (resolved in pass 3)
            if tag == 'CivicOptionType' and (v in options or v in live_opts):
                continue
            if v in ctx.ext['types'] and ctx.ext['types'][v] in hz_r7.BATCHES and v not in R['types_live']:
                rep.err(rn, t, '<%s> names %s of round-7 batch %s: a civic may only name LIVE types (an unknown name lands on '
                               'another building without any message, trap 5)' % (tag, v, ctx.ext['types'][v]))
            elif v in ctx.staged_types and ctx.staged_types[v][0] != 'CivicInfo':
                rep.err(rn, t, '<%s> names %s, which this very batch stages: a civic may only name LIVE types' % (tag, v))
            elif not _is_live_type(ctx, v):
                rep.err(rn, t, '<%s> names %s, which is not a Type of the installed game (an unknown name is dropped or '
                               'lands on another building without any message, trap 5)' % (tag, v))
            elif pref == 'BUILDING_' and v in R['buildings'] and not R['buildings'][v]['live']:
                rep.err(rn, t, '<%s> names %s, a building whose technology is disabled (dead content)' % (tag, v))
    # ---- the plan, per batch of this run
    for b in sorted(x for x in seen_batches if x in hz_r7.CIVIC_BATCHES):
        files = sorted(set(i['file'] for i in civics.values() if batch_of_file(i['file']) == b))
        for t, p in plan.items():
            if p['batch'] == b and t not in civics:
                rep.err(files[0], t, 'planned civic "%s" (%s) is missing' % (p['name'], p['option']))
        want = hz_r7.CIVIC_BATCHES[b]
        if want not in options and not (want in ctx.ext['types']):
            rep.err(files[0], want, 'batch %s must define the option %s in Horizons_%s_CIV4CivicOptionInfos.xml' % (b, want, b))


def _check_civic_values(ctx, t, info, grp, default):
    rep = ctx.rep
    rn, tags = info['file'], info['tags']
    era_word = ('early', 'middle', 'late')[grp]
    ai_visible = False
    for tag, c in tags.items():
        if tag in CIVIC_AI_VISIBLE:
            vals = [txt(x) for x in c.iter() if ln(x) is not None and not len(x)]
            if any(v not in ('', '0', 'NONE') for v in vals):
                ai_visible = True
        if tag in CIVIC_RANGES and not len(c):
            try:
                v = int(txt(c) or 0)
            except ValueError:
                rep.err(rn, t, '<%s> must be a whole number (found %s)' % (tag, txt(c)))
                continue
            lo, hi = CIVIC_RANGES[tag][grp]
            if not lo <= v <= hi:
                rep.warn(rn, t, '<%s> %d is outside the sane range %d..%d for a%s civic (ENGINE_FACTS_R7_CIVIC (a))'
                         % (tag, v, lo, hi, 'n early' if grp == 0 else (' ' + era_word)))
        if tag in CIVIC_POSITIONAL:
            n, his = CIVIC_POSITIONAL[tag]
            vals = _ints(c)
            if len(vals) != n or None in vals:
                rep.err(rn, t, '<%s> needs exactly %d whole numbers (found %s): the values are read by position'
                        % (tag, n, ', '.join(str(txt(x)) for x in kids(c)) or 'none'))
                continue
            hi = his[grp]
            lo = -5 if grp < 2 else -20
            for i, v in enumerate(vals):
                top = 20 if (tag == 'YieldModifiers' and i == 1 and grp == 2) else hi
                if v > top:
                    rep.warn(rn, t, '<%s> value %d (position %d) is above the sane %d for a%s civic' % (tag, v, i + 1, top, 'n early' if grp == 0 else (' ' + era_word)))
                elif v < lo:
                    rep.warn(rn, t, '<%s> value %d (position %d) is a heavier trade-off than the live %d' % (tag, v, i + 1, lo))
        if tag in CIVIC_LISTS:
            item, ttag, pref, vtag, (lo, hi), extra = CIVIC_LISTS[tag]
            seen = set()
            for it in kids(c):
                if ln(it) != item:
                    rep.err(rn, t, '<%s> holds <%s>; the live form is <%s>' % (tag, ln(it), item))
                    continue
                sub = kids(it)
                names_ = [ln(x) for x in sub]
                if names_[:2] != [ttag, vtag] or any(x not in extra for x in names_[2:]):
                    rep.err(rn, t, '<%s> must be <%s> then <%s>%s (lists are read by position: type first, value second); found %s'
                            % (item, ttag, vtag, ''.join(', then <%s>' % x for x in extra), ', '.join('<%s>' % x for x in names_) or 'nothing'))
                    continue
                for x in extra:
                    if x not in names_:
                        rep.warn(rn, t, '<%s> %s has no <%s> (every live entry has one: the text the player is shown)' % (item, txt(sub[0]), x))
                name = txt(sub[0])
                if name in seen:
                    rep.err(rn, t, '<%s> lists %s twice' % (tag, name))
                seen.add(name)
                try:
                    v = int(txt(sub[1]))
                except (TypeError, ValueError):
                    rep.err(rn, t, '<%s> %s: value %s is not a whole number' % (tag, name, txt(sub[1])))
                    continue
                if not lo <= v <= hi:
                    rep.warn(rn, t, '<%s> %s: %d is outside the sane range %d..%d' % (tag, name, v, lo, hi))
        if tag in CIVIC_NESTED:
            item, ttag, ntag, count, (lo, hi) = CIVIC_NESTED[tag]
            seen = set()
            for it in kids(c):
                sub = kids(it)
                if ln(it) != item or [ln(x) for x in sub] != [ttag, ntag]:
                    rep.err(rn, t, '<%s> must hold <%s> entries of <%s> then <%s> (the live form)' % (tag, item, ttag, ntag))
                    continue
                name = txt(sub[0])
                if name in seen:
                    rep.err(rn, t, '<%s> lists %s twice' % (tag, name))
                seen.add(name)
                vals = _ints(sub[1])
                if len(vals) != count or None in vals:
                    rep.err(rn, t, '<%s> %s: <%s> needs exactly %d whole numbers (read by position)' % (tag, name, ntag, count))
                    continue
                for v in vals:
                    if not lo <= v <= hi:
                        rep.warn(rn, t, '<%s> %s: %d is outside the sane range %d..%d' % (tag, name, v, lo, hi))
        if tag == 'PropertyManipulators':
            for ps in kids(c):
                sub = dict((ln(x), txt(x)) for x in kids(ps))
                if ln(ps) != 'PropertySource' or sub.get('PropertySourceType') != 'PROPERTYSOURCE_CONSTANT' or \
                        sub.get('GameObjectType') != 'GAMEOBJECT_CITY' or sub.get('RelationType') != 'RELATION_ASSOCIATED' or \
                        'iAmountPerTurn' not in sub or set(sub) - set(['PropertySourceType', 'PropertyType', 'GameObjectType', 'RelationType', 'iAmountPerTurn']):
                    rep.err(rn, t, '<PropertyManipulators>: only the live form is allowed - PROPERTYSOURCE_CONSTANT / PropertyType / '
                                   'GAMEOBJECT_CITY / RELATION_ASSOCIATED / iAmountPerTurn')
                    continue
                try:
                    v = int(sub['iAmountPerTurn'])
                except ValueError:
                    rep.err(rn, t, '<iAmountPerTurn> %s is not a whole number' % sub['iAmountPerTurn'])
                    continue
                rng = PROPERTY_RANGES.get(sub.get('PropertyType'))
                if rng and not rng[0] <= v <= rng[1]:
                    rep.warn(rn, t, '%s %+d per turn is outside the sane range %d..%d' % (sub['PropertyType'], v, rng[0], rng[1]))
    try:
        if int(txt(tags.get('iPopulationgrowthratepercentage')) or 0) <= -100:
            rep.err(rn, t, 'iPopulationgrowthratepercentage must stay above -100 (growth breaks, trap 12)')
    except ValueError:
        pass
    try:
        infl = int(txt(tags.get('iInflation')) or 0)
        if infl:
            rep.warn(rn, t, 'iInflation %d: it dominates the AI\'s rating for a large empire; the guide keeps it 0' % infl)
        aiw = int(txt(tags.get('iAIWeight')) or 0)
        if aiw and not 2 <= aiw <= 10:
            rep.warn(rn, t, 'iAIWeight %d: use 2 to 10 (it is multiplied by the number of cities)' % aiw)
    except ValueError:
        pass
    if not default and not ai_visible:
        rep.warn(rn, t, 'no line the AI can see (properties, capital and area lines do not count): add one, or iAIWeight 2-10')


# ====================================================================================== rehome_<B>.tsv
REHOME_HEADER = ('type', 'kind', 'old_tech', 'new_tech', 'why')
VERDICTS = ('SAFE-EARLIER', 'SAFE-SAME', 'SAFE-LATER', 'RISKY', 'FORBIDDEN')
# kind of a row -> (Type prefix, the tag that carries the technology, the word for messages).  A bonus has two
# technologies, so it may have two rows: bonus-reveal (TechReveal) and bonus-trade (TechCityTrade).
REHOME_KINDS = collections.OrderedDict([
    ('building', ('BUILDING_', 'PrereqTech', 'building')),
    ('unit', ('UNIT_', 'PrereqTech', 'unit')),
    ('bonus-reveal', ('BONUS_', 'TechReveal', 'bonus')),
    ('bonus-trade', ('BONUS_', 'TechCityTrade', 'bonus')),
])
_live_units = {}
_live_bonuses = {}


def live_bonus_techs():
    """BONUS_* -> {TechReveal, TechCityTrade} of the installed game (core and every loaded module, merged like the
    loader does), without the round-7 re-home entries (zDepend_Horizons_TX_*): the technology a re-home starts from."""
    if not _live_bonuses:
        sys.path.insert(0, os.path.join(HZ, 'survey'))
        import c2c_model as M
        files = M.files_matching(os.path.join(M.XML, 'Terrain'), 'CIV4BonusInfos.xml', recursive=False)
        leaves, disabled = M.module_leaf_dirs('listed')
        for d in leaves:
            files += M.files_matching(d, '_CIV4BonusInfos.xml')
        files = [f for f in files if not os.path.basename(f).lower().startswith('zdepend_horizons_tx_')]
        merged, log = M.load_infos(files, 'BonusInfo')
        for t, e in merged.items():
            _live_bonuses[t] = {'TechReveal': e.get('TechReveal'), 'TechCityTrade': e.get('TechCityTrade')}
    return _live_bonuses


def live_unit_techs():
    """UNIT_* -> PrereqTech of the game without the Horizons module (merged like the loader does)."""
    if not _live_units:
        sys.path.insert(0, os.path.join(HZ, 'survey'))
        import c2c_model as M
        files = M.files_matching(os.path.join(M.XML, 'Units'), 'CIV4UnitInfos.xml', recursive=False)
        leaves, disabled = M.module_leaf_dirs('listed')
        for d in leaves:
            if os.path.basename(d).lower() == 'horizons':
                continue
            files += M.files_matching(d, '_CIV4UnitInfos.xml')
        merged, log = M.load_infos(files, 'UnitInfo')
        for t, e in merged.items():
            _live_units[t] = e.get('PrereqTech')
    return _live_units


def _ledger_rows():
    p = os.path.join(STAGING, 'TX', '_work', 'rehome_applied.tsv')
    if os.path.exists(p):
        try:
            return hz_r7.read_tsv(p)[1]
        except Exception:
            pass
    return []


def applied_rehomes():
    """type -> (old_tech, new_tech, mode) of tools\\rehome_apply.py's ledger (staging\\TX\\_work\\rehome_applied.tsv):
    the building and unit rows."""
    out = {}
    for r in _ledger_rows():
        if not r.get('kind', '').startswith('bonus-'):
            out[r['type']] = (r.get('old_tech', ''), r.get('new_tech', ''), r.get('mode', ''))
    return out


def applied_bonus_rehomes():
    """(type, tag) -> (old_tech, new_tech, mode): the bonus rows of the ledger."""
    out = {}
    for r in _ledger_rows():
        spec = REHOME_KINDS.get(r.get('kind', ''))
        if spec and spec[2] == 'bonus':
            out[(r['type'], spec[1])] = (r.get('old_tech', ''), r.get('new_tech', ''), r.get('mode', ''))
    return out


def present_tech(ctx, t, kind):
    """(technology today, where it was read) of a live or staged building / unit (PrereqTech) or bonus (the tag of
    the row's kind); (None, None) if unknown."""
    R = ctx.R
    if kind in ('bonus-reveal', 'bonus-trade'):
        tag = REHOME_KINDS[kind][1]
        if t in ctx.misc.get('BonusInfo', {}):
            return txt(ctx.misc['BonusInfo'][t]['tags'].get(tag)), 'staged here'
        lb = live_bonus_techs()
        if t in lb:
            return lb[t][tag], 'live'
        return None, None
    if kind == 'building':
        if t in ctx.buildings:
            return txt(ctx.buildings[t]['tags'].get('PrereqTech')), 'staged here'
        if t in R['buildings']:
            return R['buildings'][t]['tech'], 'live'
    else:
        if t in ctx.misc.get('UnitInfo', {}):
            return txt(ctx.misc['UnitInfo'][t]['tags'].get('PrereqTech')), 'staged here'
        lu = live_unit_techs()
        if t in lu:
            return lu[t], 'live'
    if t in ctx.ext.get('prereq', {}):
        return ctx.ext['prereq'][t], 'staged in %s' % ctx.ext['types'].get(t, '?')
    return None, None


def _rehome_key(t, kind):
    """What a re-home row is about: a building or unit has one technology, a bonus has two (one row each)."""
    return (t, kind if kind.startswith('bonus-') else '')


def other_rehomes(batch):
    """(type, '' | bonus kind) -> batch for the rehome tables of the other staged batches."""
    out = {}
    if not os.path.isdir(STAGING):
        return out
    for b in sorted(os.listdir(STAGING)):
        p = os.path.join(STAGING, b, 'rehome_%s.tsv' % b)
        if b == batch or not os.path.isfile(p):
            continue
        try:
            head, rows = hz_r7.read_tsv(p)
        except Exception:
            continue
        for r in rows:
            if r.get('type'):
                out.setdefault(_rehome_key(r['type'], r.get('kind', '')), b)
    return out


def check_rehome_tsv(ctx, root, batch, path):
    rep, R = ctx.rep, ctx.R
    rn = ctx.relname(path)
    rows = read_table(path, REHOME_HEADER, rep, rn, 'WARN')
    if rows is None:
        return
    mine = set(t['type'] for t in hz_r7.thread_techs(batch))
    others = other_rehomes(batch)
    applied = applied_rehomes()
    applied_bonus = applied_bonus_rehomes()
    seen = set()
    # the second row of a bonus may say "as the reveal row": the verdict of its twin row counts for it
    twin_verdict = set(r.get('type', '') for r in rows if r.get('kind', '').startswith('bonus-') and [x for x in VERDICTS if x in r.get('why', '')])
    for r in rows:
        t = r.get('type', '')
        where = t or ('line %d' % r['_n'])
        kind = r.get('kind', '')
        if _rehome_key(t, kind) in seen:
            rep.err(rn, where, 'listed twice')
            continue
        seen.add(_rehome_key(t, kind))
        if kind not in REHOME_KINDS:
            rep.err(rn, where, 'kind must be building, unit, bonus-reveal or bonus-trade (found %r)' % kind)
            continue
        prefix, tag, word = REHOME_KINDS[kind]
        if word == 'bonus':
            where = '%s %s' % (t, kind)
        if not t.startswith(prefix):
            rep.err(rn, where, 'kind %s does not fit the Type' % kind)
            continue
        if _rehome_key(t, kind) in others:
            rep.err(rn, where, 'batch %s proposes to re-home it too: one technology per thing' % others[_rehome_key(t, kind)])
        cur, src = present_tech(ctx, t, kind)
        if src is None:
            if word == 'bonus' and t in ctx.ext.get('types', {}):
                rep.err(rn, where, 'is a bonus of staged batch %s: its technologies are set in that batch\'s own XML' % ctx.ext['types'][t])
            else:
                rep.err(rn, where, 'is neither a live nor a staged %s' % word)
            continue
        if src == 'staged here':
            rep.err(rn, where, 'is a %s of this very batch: give it the right %s in your own XML' % (word, tag))
        old, new = r.get('old_tech', ''), r.get('new_tech', '')
        ap = applied_bonus.get((t, tag)) if word == 'bonus' else applied.get(t)
        if old != (cur or 'NONE') and not (ap and ap[0] == old and ap[1] == cur):
            rep.err(rn, where, 'old_tech is %s but its present %s is %s (%s)' % (old or 'empty', tag, cur or 'none', src))
        if cur in (None, '', 'NONE') and word == 'bonus':
            rep.err(rn, where, 'has no %s today: the bonus does not wait for a technology there, so there is nothing to re-home' % tag)
        elif cur in (None, '', 'NONE'):
            rep.err(rn, where, 'has no PrereqTech today: it does not arrive with a technology, so it cannot be re-homed')
        elif cur == 'TECH_DUMMY':
            rep.err(rn, where, 'sits on TECH_DUMMY (switched off on purpose): never re-home it')
        if new not in mine:
            o = R['plan_techs'].get(new)
            rep.err(rn, where, 'new_tech %s is %s' % (new or 'empty', ('a technology of thread %s, not of %s' % (o['thread'], batch)) if o else
                                                         ('not a technology of thread %s (%s)' % (batch, ', '.join(sorted(mine))))))
        if new and new == old:
            rep.err(rn, where, 'new_tech equals old_tech')
        why = r.get('why', '')
        if not why:
            rep.err(rn, where, 'why is empty (say why it belongs there and give the verdict of tools\\rehome_check.py)')
        else:
            v = [x for x in VERDICTS if x in why]
            if not v and word == 'bonus' and t in twin_verdict:
                pass        # the twin row of the same bonus carries the verdict (the two rows are judged together)
            elif not v:
                rep.warn(rn, where, 'why carries no verdict of tools\\rehome_check.py (%s)' % ' | '.join(VERDICTS))
            elif 'FORBIDDEN' in v:
                rep.err(rn, where, 'rehome_check.py says FORBIDDEN: take the row out')
            elif 'RISKY' in v:
                rep.warn(rn, where, 'rehome_check.py says RISKY: the coordinator decides')


# ====================================================================================== gp_names / hints
GP_HEADER = ('unit', 'name', 'note')
GP_WRONG = {'UNIT_GREAT_SCIENTIST': 'UNIT_SCIENTIST', 'UNIT_GREAT_MERCHANT': 'UNIT_MERCHANT', 'UNIT_GREAT_ARTIST': 'UNIT_ARTIST',
            'UNIT_GREAT_DOCTOR': 'UNIT_DOCTOR', 'UNIT_GREAT_PROPHET': 'UNIT_PROPHET', 'UNIT_ENGINEER': 'UNIT_GREAT_ENGINEER',
            'UNIT_GENERAL': 'UNIT_GREAT_GENERAL', 'UNIT_STATESMAN': 'UNIT_GREAT_STATESMAN', 'UNIT_GREAT_PERSON': None}
_gp_cache = {}


def gp_units():
    """Live great-person units: units of the installed game (core and every loaded module, the pack's own merge
    entries included) that carry <UniqueNames> and are great people by their Type."""
    if 'units' not in _gp_cache:
        sys.path.insert(0, os.path.join(HZ, 'survey'))
        import c2c_model as M
        files = M.files_matching(os.path.join(M.XML, 'Units'), 'CIV4UnitInfos.xml', recursive=False)
        leaves, disabled = M.module_leaf_dirs('listed')
        for d in leaves:
            files += M.files_matching(d, '_CIV4UnitInfos.xml')
        units = set()
        for f in files:
            try:
                root = etree.parse(f, etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
            except etree.XMLSyntaxError:
                continue
            for e in root.iter():
                if ln(e) != 'UnitInfo':
                    continue
                d = dict((ln(c), c) for c in kids(e))
                t = txt(d.get('Type'))
                great = t and (t.startswith('UNIT_GREAT_') or t in ('UNIT_ARTIST', 'UNIT_DOCTOR', 'UNIT_MERCHANT', 'UNIT_PROPHET', 'UNIT_SCIENTIST'))
                if great and 'UniqueNames' in d and len(kids(d['UniqueNames'])):
                    units.add(t)
        _gp_cache['units'] = units
    return _gp_cache['units']


def existing_names():
    """normalised display name -> [(kind, type)] of content\\r7\\names_existing_r7.tsv (the installed game)."""
    if 'names' not in _gp_cache:
        d = collections.defaultdict(list)
        p = os.path.join(hz_r7.R7, 'names_existing_r7.tsv')
        if os.path.exists(p):
            with io.open(p, encoding='utf-8') as f:
                next(f, None)
                for line in f:
                    parts = line.rstrip('\n').split('\t')
                    if len(parts) >= 3:
                        d[re.sub(r'[^a-z0-9]', '', parts[2].lower())].append((parts[0], parts[1]))
        _gp_cache['names'] = d
    return _gp_cache['names']


def other_gp_names(skip_path):
    out = {}
    if not os.path.isdir(STAGING):
        return out
    for b in sorted(os.listdir(STAGING)):
        for d in (os.path.join(STAGING, b), os.path.join(STAGING, b, '_work')):
            if not os.path.isdir(d):
                continue
            for f in sorted(os.listdir(d)):
                p = os.path.join(d, f)
                if not (f.lower().startswith('gp_names_') and f.lower().endswith('.tsv')) or same_file(p, skip_path):
                    continue
                try:
                    head, rows = hz_r7.read_tsv(p)
                except Exception:
                    continue
                for r in rows:
                    if r.get('name'):
                        out.setdefault(re.sub(r'[^a-z0-9]', '', r['name'].lower()), b)
    return out


def check_gp_names(ctx, root, batch, path):
    rep = ctx.rep
    rn = ctx.relname(path)
    rows = read_table(path, GP_HEADER, rep, rn, 'ERROR')
    if rows is None:
        return
    units = gp_units()
    names = existing_names()
    others = other_gp_names(path)
    if not names:
        rep.warn(rn, '', 'content\\r7\\names_existing_r7.tsv is missing: names are not checked against the game')
    if not 8 <= len(rows) <= 12:
        rep.warn(rn, '', '%d names; the guide asks for 8 to 12' % len(rows))
    seen = set()
    for r in rows:
        nm = r.get('name', '')
        where = nm or ('line %d' % r['_n'])
        u = r.get('unit', '')
        if u not in units:
            fix = GP_WRONG.get(u)
            rep.err(rn, where, 'unit %s is not a live great-person unit%s (live: %s)'
                    % (u or 'empty', (' - the Type is %s' % fix) if fix else '', ', '.join(sorted(units))))
        if not nm:
            rep.err(rn, where, 'no name')
            continue
        key = re.sub(r'[^a-z0-9]', '', nm.lower())
        if key in seen:
            rep.err(rn, where, 'listed twice')
        seen.add(key)
        hit = names.get(key)
        if hit:
            rep.err(rn, where, 'is already a name in the game: %s' % ', '.join('%s %s' % kt for kt in hit[:3]))
        if key in others:
            rep.err(rn, where, 'is also in the great-people names of batch %s' % others[key])
        if '%' in nm or '<' in nm or '>' in nm or '&' in nm:
            rep.err(rn, where, 'name holds a character the game text cannot carry (percent sign, angle bracket, ampersand)')
        if not r.get('note', ''):
            rep.warn(rn, where, 'no note (who the person was - needed for the fact check; nobody living)')


def check_hints(ctx, root, batch, path):
    rep = ctx.rep
    rn = ctx.relname(path)
    try:
        raw = open(path, 'rb').read()
        hints = json.loads(raw.decode('utf-8-sig'))
    except Exception as e:
        rep.err(rn, '', 'is not readable JSON: %s' % e)
        return
    if not isinstance(hints, list) or not all(isinstance(h, str) for h in hints):
        rep.err(rn, '', 'must be a JSON list of strings (as staging\\QG\\_work\\hints_QG.json)')
        return
    if len(hints) != 2:
        rep.warn(rn, '', '%d hints; the guide asks for two' % len(hints))
    others = {}
    if os.path.isdir(STAGING):
        for b in sorted(os.listdir(STAGING)):
            for d in (os.path.join(STAGING, b), os.path.join(STAGING, b, '_work')):
                p = os.path.join(d, 'hints_%s.json' % b)
                if os.path.isfile(p) and not same_file(p, path):
                    try:
                        for h in json.loads(open(p, 'rb').read().decode('utf-8-sig')):
                            others.setdefault(h.strip().lower(), b)
                    except Exception:
                        pass
    seen = set()
    for i, h in enumerate(hints, 1):
        where = 'hint %d' % i
        if not h.strip():
            rep.err(rn, where, 'is empty')
            continue
        if any(ord(ch) > 127 for ch in h):
            rep.err(rn, where, 'holds a non-ASCII character')
        if '%' in h:
            rep.err(rn, where, 'holds a percent sign (write "percent")')
        if '<' in h or '>' in h or '&' in h or '[' in h:
            rep.err(rn, where, 'holds <, >, & or a square bracket')
        if h.strip().lower() in seen:
            rep.err(rn, where, 'is given twice')
        seen.add(h.strip().lower())
        if h.strip().lower() in others:
            rep.err(rn, where, 'is also a hint of batch %s' % others[h.strip().lower()])
        n = words(h)
        if n > 60:
            rep.warn(rn, where, 'has %d words; a hint is one sentence on the loading screen' % n)


# ====================================================================================== art_<B>.tsv
ART_HEADER = ('id', 'kind', 'subject', 'brief')
ART_KINDS = ('icon', 'splash', 'event', 'portrait', 'flag', 'model', 'glyph')     # glyph: a map resource's font symbol (batch TR)


def art_id(type_name):
    """hz_<name> for BUILDING_HZ_<NAME> / UNIT_HZ_<NAME>, hz_tech_<name>, hz_civic_<name>, hz_bonus_<name>."""
    for pref, out in (('TECH_HZ_', 'hz_tech_'), ('CIVIC_HZ_', 'hz_civic_'), ('BONUS_HZ_', 'hz_bonus_'),
                      ('BUILDING_HZ_', 'hz_'), ('UNIT_HZ_', 'hz_'), ('PROJECT_HZ_', 'hz_')):
        if type_name.startswith(pref):
            return out + type_name[len(pref):].lower()
    return None


def check_art_table(ctx, root, batch, path):
    rep = ctx.rep
    rn = ctx.relname(path)
    rows = read_table(path, ART_HEADER, rep, rn, 'WARN')
    if rows is None:
        return
    have = collections.defaultdict(set)
    for r in rows:
        i, k = r.get('id', ''), r.get('kind', '')
        where = i or ('line %d' % r['_n'])
        if not re.match(r'^hz_[a-z0-9]+(_[a-z0-9]+)*$', i):
            rep.err(rn, where, 'id must be lower-case hz_<name> (letters, digits, underscores)')
            continue
        if k not in ART_KINDS:
            rep.err(rn, where, 'kind %r is not one of %s' % (k, ', '.join(ART_KINDS)))
            continue
        if k in have[i]:
            rep.err(rn, where, '%s requested twice' % k)
        have[i].add(k)
        if not r.get('subject', ''):
            rep.err(rn, where, 'no subject')
        brief = r.get('brief', '')
        if not (r.get('subject', '').startswith('=') or brief.startswith('=')) and words(brief) < 12:
            rep.warn(rn, where, 'brief has %d words: a painter who has never seen the thing needs two or three sentences' % words(brief))
    # what the batch must ask for
    need = collections.OrderedDict()        # (id, kind) -> what for
    if batch in hz_r7.THREADS:
        for t in hz_r7.thread_techs(batch):
            need[(art_id(t['type']), 'icon')] = 'technology %s' % t['type']
    for t, info in sorted(ctx.buildings.items()):
        if batch_of_file(info['file']) != batch or not art_id(t):
            continue
        need[(art_id(t), 'icon')] = 'building %s' % t
        tg = info['tags']
        if txt(tg.get('iMaxGlobalInstances')) == '1' or txt(tg.get('iMaxPlayerInstances')) == '1':
            need[(art_id(t), 'splash')] = 'wonder %s (one painting, two formats)' % t
    for kind in ('UnitInfo', 'CivicInfo', 'BonusInfo'):
        for t, info in sorted(ctx.misc.get(kind, {}).items()):
            if batch_of_file(info['file']) == batch and art_id(t):
                need[(art_id(t), 'icon')] = '%s %s' % (kind[:-4].lower(), t)
    if batch in hz_r7.STORY_BATCHES:
        # one event picture per story: the id is the file name of the trigger's <EventArt>
        for t, info in sorted(ctx.triggers.items()):
            if batch_of_file(info['file']) != batch:
                continue
            i = story_art_id(t, info, batch)
            if i:
                need[(i, 'event')] = 'story %s' % t
    for (i, k), what in need.items():
        if k not in have.get(i, ()):
            rep.err(rn, i, 'no %s row for %s' % (k, what))
    known = set(i for i, k in need)
    # a map resource may also ask for its 3D model (hz_bn_<name>, kind model) and its font glyph (hz_glyph_<name>, kind
    # glyph) - ENGINE_FACTS_R7_BONUS (a) 2-3; these rows are welcome, not required
    for t, info in ctx.misc.get('BonusInfo', {}).items():
        if batch_of_file(info['file']) == batch and t.startswith('BONUS_HZ_'):
            known.add('hz_bn_' + t[len('BONUS_HZ_'):].lower())
            known.add('hz_glyph_' + t[len('BONUS_HZ_'):].lower())
    for i in sorted(have):
        if i not in known and (batch in hz_r7.THREADS or batch in hz_r7.CIVIC_BATCHES or batch in hz_r7.STORY_BATCHES
                               or batch in hz_r7.BONUS_BATCHES):
            rep.warn(rn, i, 'nothing in this batch has this art id (no technology, building, unit, civic, map resource or story)')


# ====================================================================================== batch TX (the weave)
def run_weave_verify():
    """(state, exit code, lines): state 'ok' | 'failed' | 'unavailable'.  The contract (coordinator, 2026-11-14):
    `techweave.py emit` writes the weave's out folder (Horizons_TX_CIV4TechInfos.xml, apply_core_patch_techs.py,
    Horizons_TX_placeholder_CIV4GameText.xml); `techweave.py verify` checks the emitted result and exits 0 or 1."""
    tool = hz_r7.TECHWEAVE
    if not os.path.exists(tool):
        return 'unavailable', None, ['content/r7/weave/techweave.py is missing']
    try:
        p = subprocess.run([sys.executable, tool, 'verify'], cwd=os.path.dirname(tool), stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, text=True, encoding='utf-8', errors='replace', timeout=900)
    except subprocess.TimeoutExpired:
        return 'failed', None, ['techweave.py verify did not finish within 15 minutes']
    lines = [l.rstrip() for l in p.stdout.splitlines() if l.strip()]
    out = ' '.join(lines)
    if "No module named 'weave_emit'" in out or 'unknown subcommand' in out:
        return 'unavailable', p.returncode, ['techweave.py has no verify step yet (weave/weave_emit.py is not written)']
    if 'Traceback (most recent call last)' in out:
        return 'failed', p.returncode, lines[-12:]
    # the weave tool itself tells "an input changed after the last emit" from a broken result: every failed check is
    # of the stale kind and its last line says so (weave_emit.py finish(): "verify: N checks, M FAILED - STALE, not broken")
    last = [l for l in lines if l.strip().startswith('verify:')]
    if p.returncode != 0 and last and 'STALE, not broken' in last[-1]:
        return 'stale', p.returncode, lines
    return ('ok' if p.returncode == 0 else 'failed'), p.returncode, lines


def check_weave(ctx):
    """Batch TX: the generated tech file is checked by the weave tool itself; its verdict becomes part of this report."""
    rep = ctx.rep
    techs = ctx.misc.get('TechInfo', {})
    tx_root = [r for r in ctx.roots if batch_of_root(r) == hz_r7.WEAVE_BATCH]
    if not techs and not tx_root:
        return
    where = 'staging\\TX (techweave.py verify)'
    if '--no-weave' in ctx.flags:
        rep.warn(where, '', 'not run (--no-weave)')
    else:
        state, rc, lines = run_weave_verify()
        ctx.weave = (state, rc, lines)
        if state == 'unavailable':
            rep.warn(where, '', '%s: the generated tech file and the core patch are NOT verified' % lines[0])
        elif state == 'stale':
            # not a fault of the batch: a thread author's table or texts (or the plan) changed after the last emit
            fails = [l.strip() for l in lines if l.strip().startswith('FAIL')]
            rep.warn(where, '', 'STALE, not broken: the plan, an author table or staged texts changed after the last emit '
                                '(%d failed check%s, all of the stale kind) - run: python content/r7/weave/techweave.py emit   '
                                'and validate again%s'
                     % (len(fails), '' if len(fails) == 1 else 's', ('; first: ' + fails[0][:160]) if fails else ''))
        elif state == 'failed':
            bad = [l for l in lines if re.search(r'VIOLATION|ERROR|FAIL|Traceback|PROBLEM|MISSING', l)] or lines[-15:]
            for l in bad[:40]:
                rep.err(where, '', l)
            if len(bad) > 40:
                rep.err(where, '', '... %d lines in all' % len(bad))
            rep.err(where, '', 'techweave.py verify failed (exit %s)' % rc)
        else:
            ctx.notes.append('techweave.py verify: %s' % (lines[-1] if lines else 'exit 0'))
    # where the emitted files are: the weave tool writes its out folder; the installer takes them from staging/TX
    out_dir = os.path.join(os.path.dirname(hz_r7.TECHWEAVE), 'out')
    emitted = os.path.join(out_dir, 'Horizons_TX_CIV4TechInfos.xml')
    if tx_root and not techs:
        if os.path.exists(emitted):
            rep.warn(where, '', 'the emitted tech file is in content/r7/weave/out, not in staging/TX: it was NOT part of this run '
                                '(validate it with: python tools/hz_validate.py content/r7/weave/out)')
        else:
            rep.warn(where, '', 'no *_CIV4TechInfos.xml in this run and none emitted yet (python content/r7/weave/techweave.py emit)')
    if tx_root and techs and os.path.exists(emitted):
        staged = os.path.join(STAGING, hz_r7.WEAVE_BATCH, 'Modules', 'Horizons', 'Horizons_TX_CIV4TechInfos.xml')
        if os.path.exists(staged) and open(staged, 'rb').read() != open(emitted, 'rb').read():
            rep.err(sorted(set(i['file'] for i in techs.values()))[0], '', 'differs from the tech file the weave tool emitted last '
                    '(content/r7/weave/out): a stale copy - copy the emitted file again')
    # naming of the generated entries (cheap; everything about the graph is the weave tool's)
    plan = ctx.R['plan_techs']
    for t, info in sorted(techs.items()):
        rn, tags = info['file'], info['tags']
        if t not in plan:
            rep.err(rn, t, 'technology is not in the round-7 plan')
            continue
        for tag, want in (('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_%s_PEDIA' % t), ('Quote', 'TXT_KEY_%s_QUOTE' % t)):
            if txt(tags.get(tag)) != want:
                rep.err(rn, t, '<%s> is %s; the naming rule needs %s' % (tag, txt(tags.get(tag)), want))
        for tag in ('Advisor', 'iCost', 'Era', 'iGridX', 'iGridY', 'Button', 'Sound', 'SoundMP', 'Flavors'):
            if tag not in tags or (not len(tags[tag]) and txt(tags[tag]) in ('', 'NONE')):
                rep.err(rn, t, 'missing <%s> (ENGINE_FACTS_R7_TECH (c): needed in practice)' % tag)
        p = plan[t]
        if p['state'] == 'final':
            for tag, want in (('Era', p['era']), ('iCost', str(p['cost'])), ('iGridX', str(p['x_new'])), ('iGridY', str(p['y']))):
                if tag in tags and txt(tags[tag]) != want:
                    rep.err(rn, t, '<%s> is %s; the plan says %s' % (tag, txt(tags[tag]), want))
    if techs and plan:
        files = sorted(set(i['file'] for i in techs.values()))
        missing = [t for t, p in plan.items() if p['state'] == 'final' and t not in techs]
        if missing:
            rep.err(files[0], '', '%d technologies of the plan have no entry: %s' % (len(missing), ', '.join(missing[:12]) + (' ...' if len(missing) > 12 else '')))
    if tx_root:
        check_accepted_table(ctx)
    check_rehome_merges(ctx)


def check_accepted_table(ctx):
    """content\\r7\\rehome_accepted.tsv against the thread batches' own tables.  The coordinator's rule (2026-11-14):
    every row of every staging\\T?\\rehome_T?.tsv is accepted, and tools\\build_rehome_accepted.py writes the table
    from them - so a difference means a batch's table changed after it was built (or it was edited by hand)."""
    rep = ctx.rep
    where = 'content\\r7\\rehome_accepted.tsv'
    try:
        import build_rehome_accepted as BRA
        rows, problems, tables = BRA.collect()
    except Exception as e:
        rep.warn(where, '', 'could not be compared with the batches\' tables (%s)' % e)
        return
    want = collections.OrderedDict(((r['type'], r['kind']), r['new_tech']) for r in rows)
    for p in problems:
        rep.warn(where, '', 'the batches\' tables cannot be put together: %s' % p)
    if not os.path.exists(hz_r7.REHOME_ACCEPTED):
        if want:
            rep.warn(where, '', 'does not exist, and the thread batches propose %d re-homes: python tools\\build_rehome_accepted.py writes it' % len(want))
        return
    have = collections.OrderedDict(((t, r.get('kind', '')), r.get('new_tech', '')) for (t, tag), r in accepted_rehomes().items())
    only_b = [k for k in want if k not in have]
    only_a = [k for k in have if k not in want]
    diff = [k for k in want if k in have and want[k] != have[k]]
    if only_b or only_a or diff:
        def some(keys):
            return ', '.join('%s%s' % (t, (' ' + k) if k.startswith('bonus-') else '') for t, k in keys[:4]) + (' ...' if len(keys) > 4 else '')
        parts = []
        if only_b:
            parts.append('%d row%s only in the batches\' tables (%s)' % (len(only_b), '' if len(only_b) == 1 else 's', some(only_b)))
        if only_a:
            parts.append('%d only in the accepted table (%s)' % (len(only_a), some(only_a)))
        if diff:
            parts.append('%d with another technology (%s)' % (len(diff), some(diff)))
        rep.warn(where, '', 'is not what the thread batches\' tables say: %s - python tools\\build_rehome_accepted.py rebuilds it '
                            '(every row of every rehome_<B>.tsv is accepted)' % '; '.join(parts))


def accepted_rehomes():
    """(Type, tag) -> row of content\\r7\\rehome_accepted.tsv (tag: PrereqTech, TechReveal or TechCityTrade)."""
    out = collections.OrderedDict()
    if os.path.exists(hz_r7.REHOME_ACCEPTED):
        try:
            head, rows = hz_r7.read_tsv(hz_r7.REHOME_ACCEPTED)
            for r in rows:
                spec = REHOME_KINDS.get(r.get('kind', ''))
                if r.get('type') and spec:
                    out[(r['type'], spec[1])] = r
        except Exception:
            pass
    return out


# A re-home merge entry holds Type, the moved technology tag(s) and - restated with the value the live entry really
# has - the tags a merge entry would otherwise lose (rehome_model.LOST; engine source: tools\R7_TOOLS.md "Sparse merge
# entries").  A bonus entry loses nothing, so it restates nothing.
REHOME_ENTRY_TAGS = {'BuildingInfo': ('PrereqTech',), 'UnitInfo': ('PrereqTech',), 'BonusInfo': ('TechReveal', 'TechCityTrade')}


def check_rehome_merges(ctx):
    """zDepend_Horizons_TX_CIV4BuildingInfos.xml / ..._CIV4UnitInfos.xml / ..._CIV4BonusInfos.xml: sparse merge entries
    written by tools\\rehome_apply.py from content\\r7\\rehome_accepted.tsv."""
    rep, R = ctx.rep, ctx.R
    if not ctx.tx_patches:
        return
    acc = accepted_rehomes()
    import rehome_model
    model = rehome_model.load(quiet=True)
    if not acc:
        for rn in sorted(set(x[0] for x in ctx.tx_patches)):
            rep.warn(rn, '', 'content\\r7\\rehome_accepted.tsv is missing: the entries cannot be compared with the coordinator\'s list')
    # the ledger of tools\rehome_apply.py and the file must say the same
    ledger = dict(((t, 'PrereqTech'), v) for t, v in R.get('r7_rehomed', {}).items())
    ledger.update(R.get('r7_rehomed_bonus', {}))
    in_file = {}
    for rn, kind, t, tags in ctx.tx_patches:
        for tag in REHOME_ENTRY_TAGS[kind]:
            if tag in tags:
                in_file[(t, tag)] = txt(tags[tag])
    for (t, tag), (old, new, mode) in sorted(ledger.items()):
        if mode == 'merge' and in_file.get((t, tag)) != new:
            rep.err(sorted(set(x[0] for x in ctx.tx_patches))[0], t, 'the ledger (staging\\TX\\_work\\rehome_applied.tsv) says %s%s -> %s but the '
                    'merge file %s: run python tools\\rehome_apply.py apply'
                    % ('' if tag == 'PrereqTech' else tag + ' ', old, new, ('has ' + in_file[(t, tag)]) if (t, tag) in in_file else 'has no entry'))
    for rn, kind, t, tags in ctx.tx_patches:
        if ledger and not [tag for tag in REHOME_ENTRY_TAGS[kind] if (t, tag) in ledger]:
            rep.err(rn, t, 'entry without a row in the ledger staging\\TX\\_work\\rehome_applied.tsv: the file was not written by tools\\rehome_apply.py')
    for rn, kind, t, tags in ctx.tx_patches:
        lost = rehome_model.LOST.get(kind, ())
        own = REHOME_ENTRY_TAGS[kind]
        extra = [x for x in tags if x != 'Type' and x not in own and x not in lost]
        if extra and kind == 'BonusInfo':
            rep.err(rn, t, 're-home merge entry for a bonus may hold only Type, TechReveal and TechCityTrade (found %s): a restated '
                           'value replaces the live one, a restated list is united with it, restated PropertyManipulators are '
                           'added a second time' % ', '.join(extra))
        elif extra:
            rep.err(rn, t, 're-home merge entry may hold only Type and PrereqTech (found %s): every other tag would change the live entry' % ', '.join(extra))
        news = [(tag, txt(tags[tag])) for tag in own if tag in tags and txt(tags[tag]) not in ('', 'NONE')]
        if not news:
            rep.err(rn, t, 're-home merge entry without %s' % ' or '.join('<%s>' % x for x in own))
            continue
        for tag, new in news:
            if new not in R['plan_techs']:
                rep.err(rn, t, '%s %s is not a technology of the round-7 plan' % (tag, new))
        if t.startswith(('BUILDING_HZ_', 'UNIT_HZ_', 'BONUS_HZ_')):
            rep.err(rn, t, 'a Horizons Type is re-homed in its own batch\'s XML, never by a merge entry')
            continue
        e = model.entries.get((kind, t))
        if e is None or e['src'] != 'live':
            rep.err(rn, t, 'is not a %s of the installed game: a merge entry for it would create an empty one' % kind[:-4].lower())
            continue
        if e.get('module') == 'Horizons':
            rep.err(rn, t, 'a Horizons Type is re-homed in its own batch\'s XML, never by a merge entry')
        elif e.get('rank', 0) > (model.horizons_rank or 0):
            rep.err(rn, t, 'module %s defines it and loads after Horizons: the merge entry would be read first and create an empty %s'
                    % (e['module'], kind[:-4].lower()))
        for tag, new in news:
            later = [mm for mm in e.get('merges', []) if mm[1] > (model.horizons_rank or 0) and tag in mm[2] and mm[0] != 'Horizons']
            if later:
                rep.err(rn, t, 'module %s loads after Horizons and sets its <%s> again: the entry would have no effect' % (later[0][0], tag))
        # nothing of the live entry may be lost: every loss-prone tag it has must be restated, with the same content
        have = e.get('restate') or {}
        for x in lost:
            mine = rehome_model._ser(tags[x]) if x in tags else None
            if kind == 'UnitInfo' and x == 'FormationType':
                if mine != ['<FormationType>FORMATION_TYPE_DEFAULT</FormationType>']:
                    rep.err(rn, t, 'a unit merge entry must restate <FormationType>FORMATION_TYPE_DEFAULT</FormationType> (it makes the '
                                   'engine keep the live formation; without it the unit loses its formation type)')
                continue
            if x in have and mine is None:
                rep.err(rn, t, 'the merge entry does not restate <%s> (%s): the engine would drop it from the live %s'
                        % (x, ' '.join(l.strip() for l in have[x])[:90], kind[:-4].lower()))
            elif x in have and mine != have[x]:
                rep.err(rn, t, 'restated <%s> differs from the live value (%s): a re-home changes PrereqTech only'
                        % (x, ' '.join(l.strip() for l in have[x])[:90]))
            elif x not in have and mine is not None:
                rep.err(rn, t, '<%s> is restated but the live %s does not have it: the entry would add it' % (x, kind[:-4].lower()))
        if acc:
            for tag, new in news:
                row = acc.get((t, tag))
                if row is None:
                    rep.err(rn, t, 'is not in content\\r7\\rehome_accepted.tsv%s' % ('' if tag == 'PrereqTech' else ' with a row for %s' % tag))
                elif row.get('new_tech') != new:
                    rep.err(rn, t, '%s is %s; rehome_accepted.tsv says %s' % (tag, new, row.get('new_tech')))


# ====================================================================================== batches ZA, ZB, ZC (stories)
STORY_TYPE = re.compile(r'^EVENTTRIGGER_HZ_(Z[A-Z])_E([0-9][0-9])_([A-Z0-9]+(?:_[A-Z0-9]+)*)$')
OWN_PREFIXES = ('BUILDING_', 'UNIT_', 'BONUS_', 'CIVIC_', 'PROMOTION_', 'IMPROVEMENT_', 'PROJECT_', 'FEATURE_')


def story_art_id(t, info, batch):
    """Art id of a story's picture: the file name of its <EventArt>, else the guide's hz_<b>_<name>."""
    ea = txt(info['tags'].get('EventArt'))
    if ea:
        return os.path.splitext(ea.replace(chr(92), '/').split('/')[-1])[0].lower()
    m = STORY_TYPE.match(t)
    return ('hz_%s_%s' % (batch.lower(), m.group(3).lower())) if m else None


def _techs_of(info, block):
    return [txt(c) for c in kids(info['tags'][block])] if block in info['tags'] else []


def check_stories(ctx):
    """ROUND7_GUIDE "Stories": 57 triggers in batches ZA / ZB / ZC, on top of the general event checks."""
    rep, R = ctx.rep, ctx.R
    plan = R['plan_techs']
    per_thread = collections.defaultdict(collections.Counter)
    files = {}
    for t, info in sorted(ctx.triggers.items(), key=lambda kv: kv[1]['order']):
        rn, tags = info['file'], info['tags']
        b = batch_of_file(rn)
        if b not in hz_r7.STORY_BATCHES:
            continue
        files.setdefault(b, rn)
        m = STORY_TYPE.match(t)
        if not m or m.group(1) != b or int(m.group(2)) > 10:
            rep.err(rn, t, 'Type must be EVENTTRIGGER_HZ_%s_E<nn>_<NAME>, <nn> = the two-digit era number of the story\'s '
                           'technology, 00 Prehistoric .. 10 Stellar (the pacer reads it from the Type)' % b)
            continue
        nn, name = int(m.group(2)), m.group(3)
        # the three choices
        evs = [txt(c) for c in kids(tags['Events'])] if 'Events' in tags else []
        want = ['EVENT_HZ_%s_E%02d_%s_%d' % (b, nn, name, i) for i in (1, 2, 3)]
        if evs != want:
            rep.err(rn, t, '<Events> must be exactly %s .. _3 (found %s)' % (want[0], ', '.join(evs) or 'none'))
        # pacing
        if txt(tags.get('PythonCanDo')) != hz_r7.STORY_HOOK:
            rep.err(rn, t, '<PythonCanDo> must be %s (the pacer; found %s)' % (hz_r7.STORY_HOOK, txt(tags.get('PythonCanDo')) or 'none'))
        if txt(tags.get('iWeight')) != '-1':
            rep.err(rn, t, '<iWeight> must be -1 (the story fires on its own turn slot; found %s)' % txt(tags.get('iWeight')))
        if txt(tags.get('bRecurring')) == '1':
            rep.err(rn, t, 'a story fires once per civilization: no <bRecurring>1')
        # the one technology
        techs = _techs_of(info, 'AndPreReqs') + _techs_of(info, 'OrPreReqs')
        if len(techs) != 1:
            rep.err(rn, t, 'a story requires exactly ONE technology (found %s)' % (', '.join(techs) or 'none'))
        else:
            tech = techs[0]
            p = plan.get(tech)
            if p is None:
                rep.err(rn, t, 'the required technology %s is not a TECH_HZ_* of the round-7 plan' % tech)
            else:
                if p['thread'] not in hz_r7.STORY_BATCHES[b]:
                    rep.err(rn, t, '%s belongs to thread %s, which is told by batch %s, not %s' % (
                        tech, p['thread'], [x for x, th in hz_r7.STORY_BATCHES.items() if p['thread'] in th][0], b))
                else:
                    per_thread[b][p['thread']] += 1
                era = hz_r7.ERAS.index(p['era']) if p['era'] in hz_r7.ERAS else -1
                if era != nn:
                    rep.err(rn, t, 'the Type says era E%02d but %s is a technology of era %02d (%s): the pacer would put the story '
                                   'into the wrong cycle' % (nn, tech, era, p['era'][len('C2C_ERA_'):].title()))
        # obsolescence: the gateway two eras later; none for the last two eras
        obs = _techs_of(info, 'ObsoleteTechs')
        want_obs = [hz_r7.GATEWAYS[nn + 2]] if nn + 2 < len(hz_r7.GATEWAYS) else []
        if obs != want_obs:
            rep.err(rn, t, '<ObsoleteTechs> must be %s for a story of era %02d (found %s)' % (
                want_obs[0] if want_obs else 'absent (stories of the last two eras never obsolete)', nn, ', '.join(obs) or 'none'))
        # the city
        if txt(tags.get('bPickCity')) != '1':
            rep.warn(rn, t, 'no <bPickCity>1: a story picks a city (by population) so that its effects stay local')
        # the picture
        ea = txt(tags.get('EventArt'))
        guide_id = 'hz_%s_%s' % (b.lower(), name.lower())
        if not ea:
            rep.err(rn, t, 'no <EventArt> (Art/Event_Images/Horizons/%s.dds)' % guide_id)
        elif ea.replace(chr(92), '/').lower() != ('art/event_images/horizons/%s.dds' % guide_id):
            rep.warn(rn, t, '<EventArt> is %s; the guide\'s art id is %s (Art/Event_Images/Horizons/%s.dds)' % (ea, guide_id, guide_id))
        # a free choice, no research
        free = 0
        for e in evs:
            ei = ctx.events.get(e)
            if ei is None:
                continue
            et = ei['tags']
            if 'iTechPercent' in et and txt(et['iTechPercent']) not in ('', '0'):
                rep.err(ei['file'], e, '<iTechPercent>: no choice of a story may give or take a share of research')
            try:
                gold = int(txt(et.get('iGold')) or 0)
                rgold = int(txt(et.get('iRandomGold')) or 0)
            except ValueError:
                gold = rgold = 0
            if gold >= 0 and rgold >= 0 and 'PrereqTech' not in et:
                free += 1
        if evs == want and all(e in ctx.events for e in evs) and not free:
            rep.err(rn, t, 'no choice that costs nothing (every choice takes gold or needs a technology)')
    # nothing of another round-7 batch (thread buildings are written at the same time)
    for coll in (ctx.triggers, ctx.events):
        for t, info in sorted(coll.items()):
            b = batch_of_file(info['file'])
            if b not in hz_r7.STORY_BATCHES:
                continue
            for c in info['el'].iter():
                v = txt(c) if ln(c) is not None and not len(c) else None
                if v and v.startswith(OWN_PREFIXES) and ctx.ext['types'].get(v) in hz_r7.BATCHES and v not in R['types_live']:
                    rep.err(info['file'], t, '<%s> names %s of round-7 batch %s: a story may name LIVE types only' % (ln(c), v, ctx.ext['types'][v]))
    # three stories for each thread
    for b, rn in sorted(files.items()):
        for th in hz_r7.STORY_BATCHES[b]:
            n = per_thread[b][th]
            if n != hz_r7.STORIES_PER_THREAD:
                rep.warn(rn, '', 'thread %s (%s) has %d stor%s; the guide asks for %d' % (th, hz_r7.THREADS[th], n, 'y' if n == 1 else 'ies', hz_r7.STORIES_PER_THREAD))
    # events of a story batch that belong to no story
    for e, info in sorted(ctx.events.items()):
        b = batch_of_file(info['file'])
        if b in hz_r7.STORY_BATCHES and not re.match(r'^EVENT_HZ_%s_E[0-9][0-9]_[A-Z0-9_]+_[123]$' % b, e):
            rep.err(info['file'], e, 'Type must be EVENT_HZ_%s_E<nn>_<NAME>_1 .. _3' % b)


# ====================================================================================== batch TR (map resources)
def check_bonus_r7(ctx):
    """Hook for batch TR.  The rules are being researched (content\\r7\\ENGINE_FACTS_R7_BONUS.md)."""
    rep = ctx.rep
    bon = dict((t, i) for t, i in ctx.misc.get('BonusInfo', {}).items() if batch_of_file(i['file']) in hz_r7.BONUS_BATCHES)
    tr_root = [r for r in ctx.roots if batch_of_root(r) in hz_r7.BONUS_BATCHES]
    if not bon and not tr_root:
        return
    if not os.path.exists(hz_r7.BONUS_FACTS):
        rep.warn('staging\\TR', '', 'content\\r7\\ENGINE_FACTS_R7_BONUS.md does not exist yet: the placement rules of map '
                                   'resources are NOT checked (only the general checks ran)')
        return
    try:
        import hz_validate_r7_bonus as B7
    except ImportError:
        rep.warn('staging\\TR', '', 'the placement rules of content\\r7\\ENGINE_FACTS_R7_BONUS.md are not built into the validator yet '
                                   '(tools\\hz_validate_r7_bonus.py is missing): only the general checks ran')
        return
    B7.check(ctx, bon)


# ====================================================================================== entry point
class Ctx(object):
    """What hz_validate.main() hands over."""

    def __init__(self, **kw):
        self.weave = None
        self.civic_patches = []
        self.tx_patches = []
        self.triggers = {}
        self.events = {}
        self.notes = []
        self.flags = ()
        for k, v in kw.items():
            setattr(self, k, v)


def r7_files(root):
    """(kind, batch, path) of the round-7 tables directly in a batch folder."""
    out = []
    if not os.path.isdir(root):
        return out
    for f in sorted(os.listdir(root)):
        m = re.match(r'^(techs|rehome|gp_names|art)_([A-Z]{2})\.tsv$', f) or re.match(r'^(hints)_([A-Z]{2})\.json$', f)
        if m and m.group(2) in hz_r7.BATCHES:
            out.append((m.group(1), m.group(2), os.path.join(root, f)))
    return out


def check_all(ctx):
    rep, R = ctx.rep, ctx.R
    for n in R.get('r7_notes', []):
        ctx.notes.append(n)
    r7_run = False
    for root in ctx.roots:
        b = batch_of_root(root)
        found = r7_files(root)
        if b or found:
            r7_run = True
        kinds = collections.defaultdict(list)
        for kind, fb, path in found:
            if b and fb != b:
                rep.err(ctx.relname(path), '', 'file of batch %s in the folder of batch %s' % (fb, b))
                continue
            kinds[kind].append((fb, path))
        for fb, path in kinds.get('techs', []):
            if fb not in hz_r7.THREADS:
                rep.err(ctx.relname(path), '', 'batch %s is not a thread batch: it has no technologies of its own' % fb)
            else:
                check_techs_tsv(ctx, root, fb, path)
        for fb, path in kinds.get('rehome', []):
            if fb not in hz_r7.THREADS:
                rep.err(ctx.relname(path), '', 'only thread batches propose re-homes')
            else:
                check_rehome_tsv(ctx, root, fb, path)
        for fb, path in kinds.get('gp_names', []):
            check_gp_names(ctx, root, fb, path)
        for fb, path in kinds.get('hints', []):
            check_hints(ctx, root, fb, path)
        for fb, path in kinds.get('art', []):
            check_art_table(ctx, root, fb, path)
        if b in hz_r7.THREADS:
            where = os.path.basename(os.path.abspath(root))
            for kind, name in (('techs', 'techs_%s.tsv' % b), ('art', 'art_%s.tsv' % b), ('gp_names', 'gp_names_%s.tsv' % b),
                               ('hints', 'hints_%s.json' % b), ('rehome', 'rehome_%s.tsv' % b)):
                if not kinds.get(kind):
                    if kind == 'techs':
                        rep.err(where, '', '%s is missing: a thread batch needs it (ROUND7_GUIDE "Files per thread batch")' % name)
                    elif kind == 'rehome':
                        pass            # no proposals is a valid answer
                    else:
                        rep.warn(where, '', '%s is not there yet' % name)
        elif b in hz_r7.CIVIC_BATCHES and not kinds.get('art'):
            rep.warn(os.path.basename(os.path.abspath(root)), '', 'art_%s.tsv is not there yet (one icon row per civic)' % b)
        elif b in hz_r7.STORY_BATCHES and not kinds.get('art'):
            rep.warn(os.path.basename(os.path.abspath(root)), '', 'art_%s.tsv is not there yet (one event row per story)' % b)
        elif b in hz_r7.BONUS_BATCHES and not kinds.get('art'):
            rep.warn(os.path.basename(os.path.abspath(root)), '', 'art_%s.tsv is not there yet (one icon row per map resource)' % b)
    # buildings of thread batches: PrereqTech is one of the thread's own technologies (guide rule 1)
    for t, info in sorted(ctx.buildings.items()):
        b = batch_of_file(info['file'])
        if b not in hz_r7.THREADS:
            continue
        pt = txt(info['tags'].get('PrereqTech'))
        if pt and R['techs'].get(pt, {}).get('thread') != b:
            rep.warn(info['file'], t, 'PrereqTech %s is not a technology of thread %s (guide rule 1: one of YOUR technologies)' % (pt, b))
    check_civics(ctx)
    check_stories(ctx)
    check_weave(ctx)
    check_bonus_r7(ctx)
    if r7_run or ctx.misc.get('CivicInfo') or ctx.misc.get('TechInfo'):
        for p in R.get('r7_problems', []):
            rep.warn('content\\r7\\TECH_PLAN_R7.tsv', '', p)
    return r7_run
