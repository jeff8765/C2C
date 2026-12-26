# -*- coding: utf-8 -*-
"""Round 8 validator: the live validator (tools\\hz_validate.py with its round-7 module) plus the round-8 rules.

    python content\\r8\\tools_wip\\validate_r8.py staging\\<B> [staging\\<B2> ...] [--no-weave]
    python content\\r8\\tools_wip\\validate_r8.py --rules          the rule table (id, level, rule, source)
    python content\\r8\\tools_wip\\validate_r8.py --rules-md       rewrite VALIDATOR_R8.md from the table

How: the live validator is imported read-only and run in this process with these additions (nothing under
HZ\\tools is changed; every patch lives in this file):
  * new file kinds (VictoryInfo, VoteSourceInfos, PromotionLineInfos, UnitCombatInfos, ReligionInfo, CorporationInfo,
    SpecialistInfos, PropertyInfos, EspionageMissionInfo, RouteInfos, SpawnInfos, GameOptionInfos, TerrainInfos) with
    tag corpora read from the live files, and the tags the DLL reads although live entries use them once or never;
  * round-8 references: the technologies of TECH_PLAN_R8.tsv (round 8), or of TECH_DRAFT_R8.tsv while the plan has
    none, and the fixed Types of ROUND8_GUIDE 1.3 / 5.2 are known, so cross-batch references are no errors;
  * the round-7 civic rules for VP / VA / VB against CIVICS_PLAN_R8.tsv;
  * the round-8 rules of hz_validate_r8.py (every message carries its rule id R8-..).
Exit code 1 if there is any ERROR. Proof-only switches as the live validator: HZ_STAGING, HZ_R8_DIR.
"""
import collections
import copy
import csv
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
# The game to judge against is the game WITHOUT the pack's installed module folder (README's HZ_EXCLUDE=Horizons
# convention, as round 7 after its install): the pack's own content of every round comes from HZ\staging, never
# from Assets\Modules\Horizons - else an installed batch reads its staged entries as merges of "live" ones.
# survey\c2c_model.module_leaf_dirs skips the named module folders; tools\hz_refs.json was built the same way.
# Set HZ_EXCLUDE to an empty string to judge against the installed game instead.
os.environ.setdefault('HZ_EXCLUDE', 'Horizons')
import hz_r8  # noqa: E402

TOOLS = os.path.join(hz_r8.HZ, 'tools')
if TOOLS not in sys.path:
    sys.path.insert(1, TOOLS)
import hz_validate as HV           # noqa: E402  (the live validator, read-only)
import hz_validate_r7 as V7        # noqa: E402
import hz_r7                       # noqa: E402
import hz_validate_r8 as R8        # noqa: E402
import rehome_model as RM          # noqa: E402

# Under HZ_EXCLUDE=Horizons the game model has no entry of the Horizons module, so rehome_model's horizons_rank (the
# module's place in the MLF load order, used by the round-7 merge checks: "module X loads after Horizons") would be
# None. It is put back here: just after the module that loads right before Horizons in the MLF order.
_orig_rm_load = RM.load


def _horizons_rank(m):
    M = R8._m()
    saved = os.environ.get('HZ_EXCLUDE')
    os.environ['HZ_EXCLUDE'] = ''
    try:
        leaves, _d = M.module_leaf_dirs('listed')
    finally:
        if saved is None:
            os.environ.pop('HZ_EXCLUDE', None)
        else:
            os.environ['HZ_EXCLUDE'] = saved
    order = []
    for d in leaves:
        top = os.path.relpath(d, M.MODULES).split(os.sep)[0]
        if top not in order:
            order.append(top)
    if 'Horizons' not in order:
        return None
    ranks = {}
    for e in m.entries.values():
        ranks.setdefault(e.get('module'), e.get('rank'))
    before = [x for x in order[:order.index('Horizons')] if ranks.get(x) is not None]
    return (ranks[before[-1]] + 0.5) if before else 0.5


def _rm_load(*a, **k):
    m = _orig_rm_load(*a, **k)
    if getattr(m, 'horizons_rank', None) is None and os.environ.get('HZ_EXCLUDE'):
        m.horizons_rank = _horizons_rank(m)
    return m


RM.load = _rm_load

RUN = {'files': [], 'r8': None, 'notes': [], 'own_types': set()}


def is_r8(rel_or_path):
    return R8.batch_of_file(rel_or_path or '') in hz_r8.BATCHES


# ============================================================================ 1. kinds, corpora, engine-read tags
for _k, (_root, _re, _li, _pref) in hz_r8.KINDS8.items():
    _suf = _root + '.xml'
    if _suf not in HV.KIND_BY_SUFFIX:
        HV.KIND_BY_SUFFIX[_suf] = _k

# tags the DLL reads (sources named) that live entries use fewer than twice
_ENGINE_OK8 = {
    # CvVictoryInfo::read, CvInfos.cpp 11164-11194 (ENGINE_FACTS_R8_ENDGAME 1a)
    'VictoryInfo': ['Type', 'Description', 'Civilopedia', 'Help', 'Button', 'bTargetScore', 'bEndScore', 'bConquest',
                    'bDiploVote', 'bPermanent', 'bTotalVictory', 'iPopulationPercentLead', 'iLandPercent',
                    'iMinLandPercent', 'iReligionPercent', 'iNumCultureCities', 'iTotalCultureRatio',
                    'iVictoryDelayTurns', 'CityCulture', 'VictoryMovie'],
    # CvVoteSourceInfo::read 25265-25305 (ENDGAME 3b), CvInfoBase texts
    'VoteSourceInfo': ['Help', 'Civilopedia', 'Button', 'ReligionYields', 'ReligionYields/iYield', 'ReligionCommerces',
                       'ReligionCommerces/iCommerce'],
    # CvProjectInfo::read 17027-17124 (ENDGAME 4b)
    'ProjectInfo': ['VictoryPrereq', 'TechPrereq', 'iMaxGlobalInstances', 'iMaxTeamInstances', 'iCost',
                    'iNukeInterception', 'iTechShare', 'iGlobalMaintenanceModifier', 'iDistanceMaintenanceModifier',
                    'iNumCitiesMaintenanceModifier', 'iConnectedCityMaintenanceModifier', 'EveryoneSpecialUnit',
                    'EveryoneSpecialBuilding', 'bSpaceship', 'bAllowsNukes', 'MovieDefineTag',
                    'BonusProductionModifiers', 'iVictoryDelayPercent', 'iSuccessRate', 'CreateSound',
                    'iWorldHappiness', 'iGlobalHappiness', 'iWorldHealth', 'iGlobalHealth', 'iWorldTradeRoutes',
                    'bTechShareWithHalfCivs', 'iInflationModifier', 'CommerceModifiers', 'CommerceModifiers/iCommerce',
                    'PrereqProjects', 'PrereqProjects/PrereqProject', 'PrereqProjects/PrereqProject/ProjectType',
                    'PrereqProjects/PrereqProject/iNeeded', 'Categories', 'Categories/Category', 'MapCategoryTypes',
                    'MapCategoryTypes/MapCategoryType', 'AnyonePrereqProject', 'Civilopedia', 'Help', 'Strategy',
                    'Button'],
    # CvVoteInfo::read 16650-16680 (ENDGAME 3b)
    'VoteInfo': ['iTradeRoutes', 'bFreeTrade', 'bNoNukes', 'ForceCivics', 'ForceCivics/ForceCivic',
                 'ForceCivics/ForceCivic/CivicType', 'ForceCivics/ForceCivic/bForceCivic', 'bOpenBorders',
                 'bDefensivePact', 'bForcePeace', 'bForceNoTrade', 'bForceWar', 'bAssignCity', 'bSecretaryGeneral',
                 'bVictory', 'Help', 'Civilopedia'],
    # the minimal unit-combat entry of ENGINE_FACTS_R8_UNITS 6 (Cultures entries carry these and CultureType)
    'UnitCombatInfo': ['Type', 'Description', 'Button', 'Civilopedia', 'Help'],
    'PromotionLineInfo': ['Help', 'Civilopedia', 'PrereqTech'],
    # template ENGINE_FACTS_R8_SOCIETY 9.2: a property's own tags (CvPropertyInfo::read; seven live entries)
    'PropertyInfo': ['iTargetLevel', 'iTrainReluctance', 'Help', 'Civilopedia', 'Button'],
    'SpecialistInfo': ['Help', 'Strategy', 'PropertyManipulators', 'PropertyManipulators/PropertySource',
                       'PropertyManipulators/PropertySource/PropertySourceType',
                       'PropertyManipulators/PropertySource/PropertyType',
                       'PropertyManipulators/PropertySource/iAmountPerTurn'],
    'ReligionInfo': ['Help', 'Strategy'],
    'CorporationInfo': ['Help', 'Strategy', 'iHappiness', 'iHealth', 'ObsoleteTech', 'PrereqGameOption'],
    # CvPromotionInfo::read, CvInfos.cpp 4773
    'PromotionInfo': ['iWorkRateModifier'],
    # CvEventInfo::read, CvInfos.cpp 23711-23712 -> CvProperties::read, CvProperties.cpp 385-404 (SOCIETY 2.2)
    'EventInfo': ['Properties', 'Properties/Property', 'Properties/Property/PropertyType',
                  'Properties/Property/iPropertyValue', 'PropertiesAllCities', 'PropertiesAllCities/Property',
                  'PropertiesAllCities/Property/PropertyType', 'PropertiesAllCities/Property/iPropertyValue'],
    # CvSpawnInfo::read, CvInfos.cpp 7336 ff.
    'SpawnInfo': ['UnitType', 'PrereqTech', 'ObsoleteTech', 'PlayerType', 'iTurns', 'iGlobalTurns', 'iMaxLocalDensity',
                  'iMinAreaPlotsPerPlayerUnit', 'iMinAreaPlotsPerUnitType', 'iStartDate', 'iEndDate',
                  'bTreatAsBarbarian', 'bNeutralOnly', 'bNoSpeedNormalization', 'bNotInView', 'bHills', 'bFlatlands',
                  'bPeaks', 'bFreshWaterOnly', 'bLatitudeAbs', 'iMinLatitude', 'iMaxLatitude', 'iMinLongitude',
                  'iMaxLongitude', 'rateOverrideDefineName', 'BonusTypes', 'BonusTypes/BonusType'],
}
for _k, _tags in _ENGINE_OK8.items():
    HV.ENGINE_OK.setdefault(_k, set()).update(_tags)

_orig_live_corpus = HV.live_corpus


def live_corpus(kind):
    if kind in hz_r8.NEW_KINDS:
        return R8.corpus(kind)
    return _orig_live_corpus(kind)


HV.live_corpus = live_corpus


# ============================================================================ 2. references of round 8
_orig_load_refs = HV.load_refs


def load_refs():
    R = _orig_load_refs()
    plan, src = hz_r8.load_tech_plan()
    proposed = hz_r8.load_proposed_techs(plan)
    RUN['proposed'] = proposed
    n = 0
    for t, p in list(plan.items()) + list(proposed.items()):
        if t in R['techs']:
            continue
        cc = p['cost_col'] if p['state'] == 'final' else None
        # 'pos' (tree position in old-column units, only for "earlier / later"): a new technology follows the old column
        # of its cost_col (ROUND8 plan columns as round 7's), unknown while it is only drafted / proposed
        R['techs'][t] = {'era': hz_r8.era_type(p['era']), 'x': cc or 0, 'y': p['y'] or 0, 'enabled': True,
                         'desc': p['name'], 'cc': cc, 'pos': (cc + 0.5) if cc is not None else None,
                         'thread': p['thread'], 'r8': p['state']}
        n += 1
    RUN['r8'] = (n, src)
    # round 11 (tools-B, 2026-11-28): an earlier batch line re-homed onto a ROUND-11 technology (rehome_apply_r11.py,
    # "hz-rehome r11") names a technology of content/r11's plan / draft - known here too (a draft one without a cost
    # column, as round 8's drafts were). Off with HZ_NO_R11=1 and under tools/validate_r11.py (TEACH_R11 = False: that
    # validator adds the round-11 technologies itself, with their round-11 marks)
    if TEACH_R11:
        import hz_r11
        if not hz_r11.no_r11():
            for t, p in hz_r11.load_tech_plan()[0].items():
                if t in R['techs']:
                    continue
                cc = p['cost_col'] if p['state'] == 'final' else None
                R['techs'][t] = {'era': hz_r11.era_type(p['era']), 'x': cc or 0, 'y': p['y'] or 0, 'enabled': True,
                                 'desc': p['name'], 'cc': cc, 'pos': (cc + 0.5) if cc is not None else None,
                                 'thread': p['thread'], 'r8': p['state']}
    RUN['types_live'] = R['types']          # the installed game's Types (main() replaces the set, never changes it)
    return R


TEACH_R11 = True


HV.load_refs = load_refs

# enum strings the DLL defines for property and expression XML (CvEnums.h 1528-1532 AISCALE_, 3252-3257 GAMEOBJECT_,
# 3292-3296 RELATION_, 3305-3309 ATTRIBUTE_, 3344-3369 PROPERTYSOURCE_ / PROPERTYINTERACTION_ / PROPERTYPROPAGATOR_);
# live entries use only some of them, so the corpus does not know e.g. PROPERTYSOURCE_CONSTANT in a PropertyInfo
HV.ENGINE_TYPES.update([
    'AISCALE_NONE', 'AISCALE_CITY', 'AISCALE_AREA', 'AISCALE_PLAYER', 'AISCALE_TEAM',
    'GAMEOBJECT_GAME', 'GAMEOBJECT_TEAM', 'GAMEOBJECT_PLAYER', 'GAMEOBJECT_CITY', 'GAMEOBJECT_UNIT', 'GAMEOBJECT_PLOT',
    'RELATION_ASSOCIATED', 'RELATION_TRADE', 'RELATION_NEAR', 'RELATION_SAME_PLOT', 'RELATION_WORKING',
    'ATTRIBUTE_POPULATION', 'ATTRIBUTE_HEALTH', 'ATTRIBUTE_HAPPINESS', 'ATTRIBUTE_PLAYERS', 'ATTRIBUTE_TEAMS',
    'PROPERTYSOURCE_CONSTANT', 'PROPERTYSOURCE_CONSTANT_LIMITED', 'PROPERTYSOURCE_DECAY',
    'PROPERTYSOURCE_ATTRIBUTE_CONSTANT', 'PROPERTYINTERACTION_CONVERT_CONSTANT', 'PROPERTYINTERACTION_INHIBITED_GROWTH',
    'PROPERTYINTERACTION_CONVERT_PERCENT', 'PROPERTYPROPAGATOR_SPREAD', 'PROPERTYPROPAGATOR_GATHER',
    'PROPERTYPROPAGATOR_DIFFUSE'])
# an integer expression may stand where a property source reads iAmountPerTurn (CvPropertySource.cpp 193 ->
# IntExpr::read, IntExpr.cpp 40-308): these element names below .../iAmountPerTurn are engine-read
INTEXPR = set(['Random', 'Adapt', 'Plus', 'Mult', 'Minus', 'Div', 'If', 'IntegrateSum', 'IntegrateAvg', 'IntegrateCount',
               'PropertyType', 'AttributeType', 'Constant', 'RelationType', 'iDistance', 'GameObjectType', 'Python'])

_orig_external_defs = HV.external_defs


def _types_of(files):
    from lxml import etree
    out = set()
    parser = etree.XMLParser(remove_comments=True, recover=True)
    for p in files:
        if 'gametext' in os.path.basename(p).lower():
            continue
        try:
            r = etree.parse(p, parser).getroot()
        except Exception:
            continue
        if r is None:
            continue
        for el in r.iter():
            if R8.ln(el) == 'Type' and el.getparent() is not None and R8.txt(el):
                out.add(R8.txt(el))
    return out


def external_defs(files, R):
    out = _orig_external_defs(files, R)
    RUN['files'] = list(files)
    RUN['r8_run'] = any(any(part in hz_r8.BATCHES for part in os.path.normpath(os.path.abspath(p)).split(os.sep)[-6:-1])
                        for p in files)
    own = _types_of(files)
    RUN['own_types'] = own
    # the fixed Types of guide 1.3 / 5.2 count as staged by their owner batch
    for t, (kind, name, owner) in hz_r8.FIXED.items():
        if t in own or t in R['types'] or t in out['types']:
            continue
        out['types'][t] = owner
        kk = {'building': 'BuildingInfo', 'promotion': 'PromotionInfo', 'specialist': 'SpecialistInfo',
              'property': 'PropertyInfo', 'victory': 'VictoryInfo', 'votesource': 'VoteSourceInfo',
              'civicoption': 'CivicOptionInfo'}.get(kind, '')
        out['kind'][t] = kk
    # the round-8 plan technologies are link targets in texts ([LINK=TECH_HZ_...])
    for t, rec in R['techs'].items():
        if rec.get('r8') and t not in out['types']:
            out['types'][t] = rec.get('thread') or 'plan'
            out['kind'][t] = 'TechInfo'
    # buildings that a great person builds (no iCost by design: shrines, corporation headquarters - FAITH 6.1, 6.2)
    world = R8.staged_r8(files)
    gp = set()
    for lst in world.get('UnitInfo', {}).values():
        for i in lst:
            gp.update(R8.list_values(i['tags'].get('Buildings')))
    no_tech = set()
    for lst in world.get('BuildingInfo', {}).values():
        for i in lst:
            tg = i['tags']
            if 'FoundsCorporation' in tg or ('ReligionType' in tg and ('GlobalReligionCommerce' in tg or
                                                                       'GlobalReligionCommerces' in tg)):
                gp.add(i['type'])
            if any(x in tg for x in ('ReligionType', 'PrereqReligion', 'PrereqCorporation', 'FoundsCorporation')) \
                    or R8.txt(tg.get('iCost')) == '-1':     # or granted, never built (iCost -1: markers, lessons, levels)
                no_tech.add(i['type'])
            if 'FoundsCorporation' in tg or R8.txt(tg.get('SpecialBuildingType')) == 'SPECIALBUILDING_C2C_CULTURE':
                RUN.setdefault('no_movie_ok', set()).add(i['type'])
    RUN['gp_built'] = gp
    RUN['no_tech_ok'] = no_tech
    RUN['movie_tag'] = dict((i['type'], R8.txt(i['tags'].get('MovieDefineTag')))
                            for lst in world.get('BuildingInfo', {}).values() for i in lst
                            if 'MovieDefineTag' in i['tags'])
    # round-8 re-home marks written by tools\rehome_apply_r8.py on lines of EARLIER batches:
    #   <PrereqTech>NEW</PrereqTech><!-- hz-rehome r8: was OLD -->   (own mode, and Svalbard's round-7 merge entry)
    # an own-mode building keeps its iCost (checked at OLD, as round 7's ledger does); a round-7 merge entry whose r8
    # "was" equals the round-7 value is what round 8 meant (r8-tools-int, 2026-11-15)
    marks = {}
    rx = re.compile(r'<Type>(\w+)</Type>(?:(?!<Type>).)*?<(PrereqTech|TechReveal|TechCityTrade)>(\w+)</\2>\s*'
                    r'<!--\s*hz-rehome r8: was (\w+)\s*-->', re.S)
    for p in files:
        if 'gametext' in os.path.basename(p).lower():
            continue
        try:
            s = io.open(p, encoding='utf-8', errors='replace').read()
        except OSError:
            continue
        if 'hz-rehome r8' not in s:
            continue
        for m in rx.finditer(s):
            marks[m.group(1)] = (m.group(4), m.group(3), m.group(2), os.path.basename(p).lower().startswith('zdepend'))
    RUN['r8_marks'] = marks
    for t, (old, new, tag, merge) in marks.items():
        if tag == 'PrereqTech' and not merge:
            R.setdefault('r7_rehomed', {})[t] = (old, new, 'own')
    # round 11 (tools-B, sandbox proof 2026-11-29): tools\rehome_apply_r11.py marks own-mode lines of EARLIER batches
    # "<!-- hz-rehome r11: was OLD -->" the same way; such a building keeps its iCost too (checked at OLD - without
    # this, TR's Malachite Lapidary Works and CI's Columbian Exposition "broke the cost table" at their new technology)
    rx11 = re.compile(r'<Type>(\w+)</Type>(?:(?!<Type>).)*?<PrereqTech>(\w+)</PrereqTech>\s*'
                      r'<!--\s*hz-rehome r11: was (\w+)\s*-->', re.S)
    for p in files:
        if 'gametext' in os.path.basename(p).lower() or os.path.basename(p).lower().startswith('zdepend'):
            continue
        try:
            s = io.open(p, encoding='utf-8', errors='replace').read()
        except OSError:
            continue
        if 'hz-rehome r11' in s:
            for m in rx11.finditer(s):
                R.setdefault('r7_rehomed', {})[m.group(1)] = (m.group(3), m.group(2), 'own')
    # the Description key of every entry (two entries that name ONE text are one name: a vote source and its
    # building, ENDGAME 8c; an improvement and its build, WORLD 3.1; a religion and its technology, FAITH 6.1)
    dk = {}
    for kind, d in world.items():
        for t, lst in d.items():
            for i in lst:
                v = R8.txt(i['tags'].get('Description'))
                if v:
                    dk[t] = v
    RUN['desc_key'] = dk
    return out


HV.external_defs = external_defs


# ============================================================================ 3. what the live validator must not say
_r8_feature_skip = set()
_orig_check_features = HV.check_features


def check_features(misc, staged_text, ext, R, rep):
    feats = misc.get('FeatureInfo', {})
    keep = {}
    for t, info in feats.items():
        if is_r8(info['file']) and '_PLATY_' not in t:
            _r8_feature_skip.add(t)         # a round-8 feature that is no natural wonder: rules R8-W7
            continue
        keep[t] = info
    m2 = dict(misc)
    m2['FeatureInfo'] = keep
    return _orig_check_features(m2, staged_text, ext, R, rep)


HV.check_features = check_features

CIVIC_PLAN_MISSING = [False]
_da = {}


def da_wrappers():
    """function names defined in staging\DA\Python\wrappers_DA.py"""
    p = os.path.join(hz_r8.STAGING, 'DA', 'Python', 'wrappers_DA.py')
    try:
        st = os.stat(p)
    except OSError:
        return set()
    if _da.get('key') != (p, st.st_mtime_ns):
        s = io.open(p, encoding='latin-1').read()
        _da['key'] = (p, st.st_mtime_ns)
        _da['names'] = set(re.findall(r'^def\s+(\w+)\s*\(', s, re.M))
    return _da['names']


_REPLACE = {}


def replace_row(t):
    """(target, obsolete_tech) of content/balance/replace/mapping.tsv for building t (the replacement chains of
    2026-11-18), or None."""
    if not _REPLACE:
        p = os.path.join(os.path.dirname(HERE), 'content', 'balance', 'replace', 'mapping.tsv')
        _REPLACE[None] = True
        if os.path.isfile(p):
            for row in csv.DictReader(io.open(p, encoding='utf-8'), delimiter='\t'):
                if row.get('type'):
                    _REPLACE[row['type']] = (row.get('target') or '', row.get('obsolete_tech') or '')
    return _REPLACE.get(t)


class Report8(HV.Report):
    """The live report with a filter for the false alarms of round-8 files (each case explained)."""

    def __init__(self):
        super(Report8, self).__init__()
        self._hooks = set()
        RUN['rep'] = self           # the self-test reads the items

    def _keep(self, level, f, entry, msg):
        # round 8 re-homes a Type round 7 had re-homed (Svalbard): the round-7 checks of TX's merge file see the
        # round-8 technology; accepted when the line's r8 mark says it was the round-7 value
        # a round-7 re-home proposal that a round-8 batch also makes: the round-8 row REPLACES round 7's
        # (DECISIONS_R8 "Re-homes: the acceptance rule"; Svalbard: TB in round 7, CG in round 8)
        m7 = re.match(r'^batch ([A-Z]{2}) proposes to re-home it too: one technology per thing', msg)
        if m7 and m7.group(1) in hz_r8.BATCHES and not is_r8(f):
            return None
        mk = RUN.get('r8_marks', {}).get(entry or '')
        if mk:
            old, new, tag, merge = mk
            if (msg.startswith('the ledger (staging\\TX\\_work\\rehome_applied.tsv) says') and
                    msg.endswith('-> %s but the merge file has %s: run python tools\\rehome_apply.py apply' % (old, new))) \
                    or msg == '%s %s is not a technology of the round-7 plan' % (tag, new) \
                    or msg == '%s is %s; rehome_accepted.tsv says %s' % (tag, new, old):
                return None
            if msg.startswith('re-homed by tools/rehome_apply.py from') and not merge:
                msg = msg.replace('re-homed by tools/rehome_apply.py', 're-homed by tools/rehome_apply_r8.py')
        # round 11 (tools-B, sandbox proof 2026-11-29): the replacement chains of 2026-11-18 (content/balance/replace/
        # mapping.tsv, INSTALLED) gave 7 of our buildings the ObsoleteTech of a replacement building that the Sol
        # endgame disabled (FTL content): the building simply never obsoletes. That is the installed state, not a
        # round-11 fault - reported as a WARNING naming the row, so the assembly is not stopped by it
        m = re.match(r'^tech (\w+) in <ObsoleteTech> is DISABLED \(dead content\)$', msg)
        if m and level == 'ERROR' and replace_row(entry or '') and replace_row(entry or '')[1] == m.group(1):
            return 'WARN', ('ObsoleteTech %s is DISABLED: the building never obsoletes (its replacement %s, content/balance/'
                            'replace/mapping.tsv of 2026-11-18, is disabled FTL content)' % (m.group(1), replace_row(entry)[0]))
        # a heritage file has no batch prefix (it must be called exactly HeritageInfos.xml); in a round-8 run it counts
        if not is_r8(f) and not (os.path.basename(f or '').lower() == 'heritageinfos.xml' and RUN.get('r8_run')):
            return level, msg
        t = entry or ''
        # merge entries for live properties / improvements in ordinary module files: rules R8-YPM, R8-W2
        if (msg.startswith('Type already exists in the mod') or msg.startswith('Type must start with')) and (
                t.startswith('PROPERTY_') or t.startswith('IMPROVEMENT_') or
                # heritage merges must live in the one file called HeritageInfos.xml (no zDepend_ name is loaded);
                # PrereqOrHeritage lists are appended by CvHeritageInfo::copyNonDefaults (review r8-rev-world)
                (t.startswith('HERITAGE_') and os.path.basename(f).lower() == 'heritageinfos.xml')) \
                and t in RUN.get('types_live', ()):
            return None
        # explicit exception (DECISIONS_R8 "Small decisions of 09:10"): VP's default civic "Endurance" against the
        # live stat label TXT_KEY_UNITHELP_ENDURANCE_TOTAL_SHORT - a unit-help label, not an item
        if t == 'CIVIC_HZ_ENDURANCE' and msg.startswith('English name "Endurance" is already used in the mod by') \
                and msg.rstrip().endswith('TXT_KEY_UNITHELP_ENDURANCE_TOTAL_SHORT'):
            return None
        # the four finales have iConquestProb 0 by decision (DA_STAGE2_NOTES item 10: a captured finale is destroyed)
        if msg.startswith('World Wonder without <iConquestProb>100') and \
                hz_r8.STATIONS.get(t, ('', 0, '', ''))[3] == 'finale':
            return None
        # art\build_art.py movie_define(): when ART_DEF_MOVIE_HZ_<NAME> is already a define of the game, a round-8
        # item's define is ART_DEF_MOVIE_HZ_<NAME>_<BATCH> (r8-tools-int, 2026-11-15; today DC's Sol Assembly)
        m = re.match(r'^MovieDefineTag must be (ART_DEF_MOVIE_\w+)$', msg)
        if m and RUN.get('movie_tag', {}).get(t) == m.group(1) + '_' + (R8.batch_of_file(f) or '?') and \
                R8.movie_suffix_ok(RUN['movie_tag'][t], R8.batch_of_file(f)):
            return None
        # route models (art) have no Type in the live file either (CIV4RouteModelInfos.xml)
        if msg == '<RouteModelInfo> without <Type>':
            return None
        # subdued animals keep the live prefix UNIT_SUBDUED_ (live Python finds them by it; coordinator's exception)
        if msg == 'Type must start with UNIT_HZ_' and t.startswith('UNIT_SUBDUED_HZ_'):
            return None
        # culture wonders and corporation headquarters have no splash in the live game either
        if msg.startswith('World Wonder without <MovieDefineTag>') and t in RUN.get('no_movie_ok', ()):
            return None
        # one text named by two entries is one name (see desc_key)
        m = re.match(r'^English name "(.*)" is also used by (\S+) in staging$', msg)
        if m:
            dk = RUN.get('desc_key', {})
            if dk.get(t) and dk.get(t) == dk.get(m.group(2)):
                return None
        # an unbuildable building (iCost -1: markers, threshold levels) has no price to check (rules R8-B1, R8-YP8)
        if msg.startswith('iCost -1 breaks the mod cost table'):
            return None
        # non-wonder features of round 8 are FEATURE_HZ_<NAME> (guide 1.3); rules R8-W7
        if msg.startswith('Type must start with FEATURE_PLATY_HZ_') and t.startswith('FEATURE_HZ_'):
            return None
        # markers have no technology by design (guide 5.1)
        if msg == 'no <PrereqTech>' and t in hz_r8.MARKERS:
            return None
        # a religion's or corporation's buildings are gated by the religion / corporation, not by a technology - the
        # live convention (ENGINE_FACTS_R8_FAITH 1.3, Shinto's footprint; 4.3, Moonbean's)
        if msg == 'no <PrereqTech>' and t in RUN.get('no_tech_ok', ()):
            return None
        # shrines and headquarters are built by a great person and have no iCost (ENGINE_FACTS_R8_FAITH 6.1 step 4,
        # 6.2 step 2); that the great person really lists them is rule R8-F6 / R8-FC3
        if msg.startswith('no <iCost>') and t in RUN.get('gp_built', ()):
            return None
        # integer expressions under iAmountPerTurn (IntExpr.cpp 40-308)
        m = re.match(r'^tag path <([^>]*)> is not used by any live', msg)
        if m and '/iAmountPerTurn/' in m.group(1):
            tail = m.group(1).split('/iAmountPerTurn/', 1)[1].split('/')
            if all(x in INTEXPR for x in tail):
                return None
        # the four texts of a plan technology are read by the generated tech file (the weave), not by staged XML
        if msg.startswith('text key is not referenced') and re.match(r'^TXT_KEY_TECH_HZ_', t or ''):
            base = re.sub(r'_(PEDIA|QUOTE|STRATEGY|ADJECTIVE)$', '', t[len('TXT_KEY_'):])
            if base in (RUN.get('plan') or {}) or base in (RUN.get('proposed') or {}):
                return None
        # a promotion behind TECH_DUMMY can only be granted free (CvUnit.cpp 19681-19684): the live pattern of free-only
        # promotions, not dead content (rule R8-N8)
        if msg.startswith('tech TECH_DUMMY in <TechPrereq> is DISABLED') and t.startswith('PROMOTION_HZ_TRADITION_'):
            return 'WARN', ('R8-N8 TechPrereq TECH_DUMMY: the promotion can be granted free but never earned '
                            '(CvUnit.cpp 19681-19684 skips the technology for free grants; ENGINE_FACTS_R8_UNITS 5.2)')
        # a Python hook a round-8 batch still waits for: one line per file and function, with the batch that adds it
        m = re.match(r'^Python function (\w+) \(in <\w+>\) is neither', msg)
        if m:
            key = (f, m.group(1))
            if key in self._hooks:
                return None
            self._hooks.add(key)
            # batch DA stages its hooks in staging\DA\Python\wrappers_DA.py (appended to CvRandomEventInterface.py
            # at install - coordinator 2026-11-15): a function defined THERE is known
            if m.group(1) in da_wrappers():
                return None
            if m.group(1).startswith('hzCrescendo'):
                msg += (' - hzCrescendo* functions come from batch DA (a core-patch script staging\\DA\\_work\\'
                        'apply_core_patch_*.py that adds them); later entries of this file naming it are not listed')
        # round-7 civic messages applied to round 8: the plan file's name, batches without a new option
        if 'option None' in msg or "owns exactly one new option, None" in msg:
            if 'owns exactly one new option, None' in msg:
                return 'ERROR', 'R8-C2 a civic option outside batch VP: the only new option is CIVICOPTION_HZ_PURPOSE ' \
                                '(ROUND8_GUIDE 1.3, 10)'
            return None
        if 'CIVICS_PLAN_R7.tsv' in msg:
            if CIVIC_PLAN_MISSING[0]:
                return None
            msg = msg.replace('CIVICS_PLAN_R7.tsv', 'CIVICS_PLAN_R8.tsv')
        if 'owns exactly one new option, CIVICOPTION_HZ_PURPOSE' in msg:
            return 'ERROR', 'R8-C2 a second civic option: batch VP owns exactly one, CIVICOPTION_HZ_PURPOSE (ROUND8_GUIDE 1.3, 10)'
        if 'civics belong to batches' in msg:
            msg = 'civics belong to batches VP, VA, VB only'
        if 'a civic option outside the civics batches' in msg:
            msg = 'R8-C2 a civic option outside batch VP (the only new option is CIVICOPTION_HZ_PURPOSE)'
        if 'of round-7 batch' in msg and 'a civic may only name LIVE types' in msg:
            msg = msg.replace('of round-7 batch', 'of batch')
        return level, msg

    def err(self, f, entry, msg):
        k = self._keep('ERROR', f, entry, msg)
        if k:
            self.items.append((k[0], f, entry or '', k[1]))

    def warn(self, f, entry, msg):
        k = self._keep('WARN', f, entry, msg)
        if k:
            self.items.append((k[0], f, entry or '', k[1]))


HV.Report = Report8


# ============================================================================ 4. round-7 civic rules for VP / VA / VB, then round 8
_orig_check_all = V7.check_all


def load_civics_plan_r8():
    out = collections.OrderedDict()
    for t, c in hz_r8.load_civics_plan().items():
        out[t] = {'batch': c['batch'], 'option': c['option'], 'name': c['name'], 'era': c['era'], 'tech': c['tech']}
    return out


def check_all(ctx):
    misc = ctx.misc
    r8_civ = dict((t, i) for t, i in misc.get('CivicInfo', {}).items() if is_r8(i['file']))
    r8_opt = dict((t, i) for t, i in misc.get('CivicOptionInfo', {}).items() if is_r8(i['file']))
    r8_patch = [x for x in ctx.civic_patches if is_r8(x[0])]
    if r8_civ or r8_opt or r8_patch:
        misc['CivicInfo'] = dict((t, i) for t, i in misc.get('CivicInfo', {}).items() if t not in r8_civ)
        misc['CivicOptionInfo'] = dict((t, i) for t, i in misc.get('CivicOptionInfo', {}).items() if t not in r8_opt)
        ctx.civic_patches = [x for x in ctx.civic_patches if x not in r8_patch]
    res = _orig_check_all(ctx)
    if r8_civ or r8_opt or r8_patch:
        saved = (hz_r7.CIVIC_BATCHES, hz_r7.load_civics_plan, hz_r7.BATCHES)
        try:
            hz_r7.CIVIC_BATCHES = collections.OrderedDict([('VP', 'CIVICOPTION_HZ_PURPOSE'), ('VA', None), ('VB', None)])
            CIVIC_PLAN_MISSING[0] = not os.path.exists(hz_r8.CIVICS)
            hz_r7.load_civics_plan = load_civics_plan_r8
            # round-8 Types count as staged, not live (civic trap 5); round 7 is installed: its Types are live
            hz_r7.BATCHES = collections.OrderedDict((b, ('round8', b)) for b in hz_r8.R8_BATCHES)
            ctx2 = copy.copy(ctx)
            ctx2.misc = dict(misc)
            ctx2.misc['CivicInfo'] = r8_civ
            ctx2.misc['CivicOptionInfo'] = r8_opt
            ctx2.civic_patches = r8_patch
            n0 = len(ctx.rep.items)
            V7.check_civics(ctx2)
            # the round-7 civic rules applied to round 8 carry the rule id R8-C1. Their "new option" rules know only
            # "a CIVICOPTION_HZ_ option is new"; round 7's options are installed, i.e. OLD categories for round 8:
            # those messages are replaced by the old-category rule (a civic there needs a technology, trap 2)
            keep = ctx.rep.items[:n0]
            for k in range(n0, len(ctx.rep.items)):
                lvl, f, e, m = ctx.rep.items[k]
                mo = re.search(r'option (CIVICOPTION_HZ_[A-Z0-9_]+)', m)
                if mo and mo.group(1) != 'CIVICOPTION_HZ_PURPOSE' and mo.group(1) not in r8_opt and \
                        ('new option' in m or 'tech-less civics' in m):
                    continue
                if 'a tech-less civic of a new option' in m and e in r8_civ and \
                        R8.txt(r8_civ[e]['tags'].get('CivicOptionType')) != 'CIVICOPTION_HZ_PURPOSE':
                    continue
                # a Type another round-8 batch stages: round 8 is installed as one and civics resolve their lists in
                # pass 3 (after every class is loaded), so the name resolves - unless that batch is left out of the
                # install. WARN R8-C3 (coordinator 2026-11-15: VP's Beyond the Cradle names DV's seedships)
                mc = re.match(r'^<(\w+)> names (\w+) of batch ([A-Z]{2}): a civic may only name LIVE types', m)
                ms = re.match(r'^<(\w+)> names (\w+), which this very batch stages: a civic may only name LIVE types', m)
                if ms:          # several batches in one call (assemble): the Type is staged in this run
                    sb = R8.batch_of_file((ctx.staged_types.get(ms.group(2)) or ('', ''))[1])
                    if sb in hz_r8.BATCHES and sb != R8.batch_of_file(f):
                        keep.append(('WARN', f, e, 'R8-C3 <%s> names %s of round-8 batch %s: it resolves only if batch '
                                                   '%s is installed with this one' % (ms.group(1), ms.group(2), sb, sb)))
                        continue
                if mc and mc.group(3) in hz_r8.BATCHES:
                    keep.append(('WARN', f, e, 'R8-C3 <%s> names %s of round-8 batch %s: it resolves only if batch %s '
                                               'is installed with this one' % (mc.group(1), mc.group(2), mc.group(3),
                                                                             mc.group(3))))
                    continue
                keep.append((lvl, f, e, m if m.startswith('R8-') else 'R8-C1 ' + m))
            ctx.rep.items[:] = keep
            for t, i in r8_civ.items():
                opt = R8.txt(i['tags'].get('CivicOptionType'))
                tp = R8.txt(i['tags'].get('TechPrereq'))
                if opt and opt.startswith('CIVICOPTION_HZ_') and opt != 'CIVICOPTION_HZ_PURPOSE' and \
                        opt not in r8_opt and tp in (None, '', 'NONE'):
                    ctx.rep.err(i['file'], t, 'R8-C1 no TechPrereq in the existing option %s: a tech-less civic there '
                                              'is free from turn 0 and may become the default (never add one to an old '
                                              'category; ENGINE_FACTS_R7_CIVIC trap 2)' % opt)
        finally:
            hz_r7.CIVIC_BATCHES, hz_r7.load_civics_plan, hz_r7.BATCHES = saved
        if CIVIC_PLAN_MISSING[0]:
            RUN['notes'].append('CIVICS_PLAN_R8.tsv does not exist yet: the civics were checked without the plan '
                                '(names, batches, categories unchecked)')
    # round-8 stories (ZD-ZG): the round-7 story rules with the round-8 batches, hook and plan (rule R8-S1)
    if any(R8.batch_of_file(i['file']) in hz_r8.STORY_BATCHES for i in ctx.triggers.values()):
        saved = (hz_r7.STORY_BATCHES, hz_r7.STORY_HOOK, hz_r7.THREADS, hz_r7.BATCHES)
        try:
            hz_r7.STORY_BATCHES = hz_r8.STORY_BATCHES
            hz_r7.STORY_HOOK = 'hzCrescendoStoryTurn'
            hz_r7.THREADS = collections.OrderedDict((b, n) for b, (w, n) in hz_r8.THREADS.items())
            hz_r7.BATCHES = collections.OrderedDict()   # round 8 installs as one: stories may name round-8 Types
            ctx2 = copy.copy(ctx)
            R2 = dict(ctx.R)
            R2['plan_techs'] = dict((t, {'thread': p['thread'], 'era': hz_r8.era_type(p['era']), 'name': p['name']})
                                    for t, p in hz_r8.load_tech_plan()[0].items())
            ctx2.R = R2
            n0 = len(ctx.rep.items)
            V7.check_stories(ctx2)
            for k in range(n0, len(ctx.rep.items)):
                lvl, f, e, m = ctx.rep.items[k]
                ctx.rep.items[k] = (lvl, f, e, 'R8-S1 ' + m.replace('round-7 plan', 'round-8 plan'))
        finally:
            hz_r7.STORY_BATCHES, hz_r7.STORY_HOOK, hz_r7.THREADS, hz_r7.BATCHES = saved
    files = HV.collect_staged(ctx.roots)
    chk = R8.R8(ctx, files)
    chk.run()
    RUN['notes'].extend(chk.notes)
    RUN['chk'] = chk
    return res


V7.check_all = check_all


# ============================================================================ main
def main(argv):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    if '--rules' in argv:
        print(R8.rules_text())
        return 0
    if '--rules-md' in argv:
        p = os.path.join(HERE, 'VALIDATOR_R8.md')
        with io.open(p, 'w', encoding='utf-8', newline='\n') as f:
            f.write(R8.rules_text(md=True))
            extra = os.path.join(HERE, 'VALIDATOR_R8_notes.md')
            if os.path.exists(extra):
                f.write('\n' + io.open(extra, encoding='utf-8').read())
        print('wrote %s (%d rules)' % (p, len(R8.RULES)))
        return 0
    RUN['plan'] = hz_r8.load_tech_plan()[0]
    roots = [a for a in argv if not a.startswith('--')]
    if not roots:
        print(__doc__)
        return 2
    rc = HV.main(argv)
    n, src = RUN.get('r8') or (0, '?')
    print('round 8: %d plan technologies known (from the %s%s); %d rules (validate_r8.py --rules)'
          % (len(RUN['plan']), src, '' if src == 'plan' else ': no cost columns yet, building costs on them unchecked',
             len(R8.RULES)))
    for nn in RUN['notes']:
        print('round 8 note: ' + nn)
    return rc


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
