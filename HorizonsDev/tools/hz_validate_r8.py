# -*- coding: utf-8 -*-
"""Round 8 "Crescendo" checks (imported by validate_r8.py; not a program of its own).

Every rule has an id (R8-...), a level and its source; `python validate_r8.py --rules` prints them and
VALIDATOR_R8.md is written from the same table (`--rules-md`). A message reads:
    [Type] R8-XX <Tag>: what is wrong - the rule (source)
"""
import collections
import glob
import io
import json
import os
import re
import sys

from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hz_r8  # noqa: E402

IDENT = re.compile(r'^[A-Z][A-Z0-9]*(_[A-Z0-9]+)+$')
BATCH_FILE = re.compile(r'^(?:zDepend_)?Horizons_([A-Z]{2})_', re.I)
SOL_CATEGORIES = ('MAPCATEGORY_EARTH', 'MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN',
                  'MAPCATEGORY_VENUSIAN', 'MAPCATEGORY_SOLAR_SYSTEM', 'MAPCATEGORY_JOVIAN', 'MAPCATEGORY_TITANIC')
OFF_MAP = ('MAPCATEGORY_GALACTIC', 'MAPCATEGORY_INTERSTELLAR', 'MAPCATEGORY_MILKY_WAY', 'MAPCATEGORY_UNIVERSAL')
ART_KINDS8 = ('icon', 'splash', 'event', 'promo', 'glyph', 'reskin', 'model', 'portrait', 'flag')
GENERATED_ART = ('art/interface/buttons/horizons/', 'art/movies/horizons/', 'art/event_images/horizons/')

# ============================================================================ the rule table
E, W = 'ERROR', 'WARN'
RULES = collections.OrderedDict()


def rule(rid, level, source, text):
    RULES[rid] = (level, source, text)


S_LOAD = 'CvXMLLoadUtilitySet.cpp 593-1051 (LoadGlobalClassInfo paths); CvXMLLoadUtilitySetMod.cpp 288-321'
rule('R8-G1', E, 'ENGINE_FACTS_R8_SOCIETY 1.1; ' + S_LOAD,
     'a module file is loaded only if its name, cut at the LAST "_CIV4", is exactly the loader\'s file root')
rule('R8-G2', E, 'ENGINE_FACTS_R7_TECH (a); ' + S_LOAD,
     'root / list / entry elements must be the loader\'s literal path, or nothing is read (no message)')
rule('R8-G3', E, 'ROUND8_GUIDE 1.4', 'file names Horizons_<B>_... / zDepend_Horizons_<B>_... of the folder\'s own batch')
rule('R8-G4', E, 'ROUND8_GUIDE 1.3', 'Type prefix of the pack for the kind (<KIND>_HZ_<NAME>)')
rule('R8-G5', E, 'ROUND8_GUIDE 1.3 / 5.2', 'a fixed Type is defined only by the batch the guide gives it to')
rule('R8-G6', E, 'ROUND8_GUIDE 5.2', 'a fixed display name (stations, helpers, Preparedness, Purpose) is used exactly')
rule('R8-G7', E, 'ROUND8_GUIDE 1.3',
     'a display name differs from every name of the pack (rounds 1-7), of the round-8 plan and of the other round-8 '
     'batches (the mod\'s own names are checked by the live validator)')
rule('R8-REF', 'INFO', 'ROUND8_GUIDE 1.3, 2',
     'round-8 plan technologies (TECH_PLAN_R8.tsv round 8, else TECH_DRAFT_R8.tsv) and the fixed Types of 1.3 / 5.2 are '
     'valid references in every batch; a technology only in the draft has no cost column (iCost not checked, WARN)')
# victories
S_V = 'ENGINE_FACTS_R8_ENDGAME'
rule('R8-V1', E, 'ROUND8_GUIDE 1.3', 'a victory is one of VICTORY_HZ_VOYAGE / _GARDEN / _CONCORD / _CHRONICLE, in batch DA')
rule('R8-V2', E, S_V + ' 1b, 8a', 'a victory has a condition: an own condition tag or a building VictoryThreshold '
                                  'somewhere in the round (no condition = every team wins at turn 11)')
rule('R8-V3', E, S_V + ' 1b, 8a; ROUND8_GUIDE 5.1', 'iVictoryDelayTurns is 0 (a delay needs a spaceship launch)')
rule('R8-V4', E, S_V + ' 3b, 8a; ROUND8_GUIDE 5.3',
     'no bDiploVote, bTotalVictory, bConquest, bEndScore, bTargetScore on a round-8 victory')
rule('R8-V5', W, S_V + ' 8a', 'VictoryMovie only with a real movie art define')
rule('R8-V6', E, 'ROUND8_GUIDE 5.1', 'no VictoryPrereq on any round-8 building or project (the content must work '
                                     'with the victory switched off)')
rule('R8-V7', E, S_V + ' 1b, 4c', 'a project is never a victory carrier: no VictoryThresholds / VictoryMinThresholds')
rule('R8-V8', W, 'ROUND8_GUIDE 5.1 / 5.2', 'every staged station of a destiny carries the VictoryThreshold of its '
                                           'victory (iThreshold 1); no threshold on a building that is not a station')
rule('R8-V9', W, 'ROUND8_GUIDE 5.2', 'the Chronicle victory also asks three cities of legendary culture '
                                     '(CityCulture CULTURELEVEL_LEGENDARY, iNumCultureCities 3)')
rule('R8-V10', W, S_V + ' 8a', 'VictoryThresholds in a merge entry of a live building (safer on new buildings)')
# buildings
rule('R8-B1', E, 'ROUND8_GUIDE 5.1; ' + S_V + ' 8b', 'a marker (granted station) has iCost -1, no PrereqTech, '
                                                     'bNeverCapture 1, bNukeImmune 1, a Help text')
rule('R8-B2', W, S_V + ' 8b', 'a marker lists every Sol map category (the capital may be anywhere)')
rule('R8-B3', E, 'ROUND8_GUIDE 5.1', 'a finale is a World Wonder with iHurryCostModifier 10000, a MovieDefineTag, '
                                     'PrereqAmountBuildings naming the destiny\'s other stations (count 1) and '
                                     'bForceNoPrereqScaling 1')
rule('R8-B4', W, 'ROUND8_GUIDE 5.1', 'a finale costs about 150,000 (100,000 to 200,000)')
rule('R8-B5', E, 'ROUND8_GUIDE 5.2', 'a built station (and the helpers Foundry, Vigil) is a National Wonder that '
                                     'needs its two named thread capstones')
rule('R8-B6', W, 'ROUND8_GUIDE 5.2', 'station 1 sits on the technology the guide names')
rule('R8-B7', E, 'ROUND8_GUIDE 4.3', 'a capstone is a National Wonder of its thread\'s batch, no ObsoleteTech, '
                                     'bNeverCapture 1, PrereqAmountBuildings of its own thread\'s buildings')
rule('R8-B8', W, 'ROUND8_GUIDE 4.3; ENGINE_FACTS_R8_UNITS 5.3', 'a capstone carries exactly its tradition promotion '
                                                               '(FreePromoTypes PROMOTION_HZ_TRADITION_<THREAD>)')
rule('R8-B9', W, 'ROUND8_GUIDE 3 item 3', 'slots of the new specialists only on buildings of the batches named there')
rule('R8-B10', W, 'ROUND8_GUIDE 3 item 4, 9.1', 'Preparedness sources only from the five threads (and YP / DF), '
                                               'constant amounts 2, 5 or 10')
rule('R8-B11', E, 'ENGINE_FACTS_R8_ENDGAME 3b, 8c', 'DiploVoteType DIPLOVOTE_HZ_SOL_ASSEMBLY only on '
                                                              'BUILDING_HZ_SOL_ASSEMBLY')
rule('R8-B12', E, 'R7_TOOLS "Sparse merge entries"; memory c2c-merge-entry-losses',
     'a building merge entry (zDepend) restates GreatPeopleUnitType, PropertySpawnUnit, bFreshWater, '
     'iDCMAirbombMission where the live building has them')
rule('R8-B13', W, 'ROUND8_GUIDE 1.4; survey\\house_cost_rule.txt', 'iCost of a building outside Earth on a round-8 '
                                                                   'technology: table at cost_col x1 / NW x2 / WW x6')
rule('R8-B15', E, 'CvCity.cpp 5132-5140 (commented out); found by batch WT',
     'no ImprovementYieldChanges on a building: read and shown in the help, but never applied')
rule('R8-B16', W, 'C2C_CIV4BuildingsSchema.xml 1024 (coordinator)', 'a capstone writes <FreePromoTypes> immediately '
                                                                   'before <MapCategoryTypes> (schema order)')
rule('R8-B14', W, 'ROUND8_GUIDE 5.3', 'a destiny batch\'s space building has iHurryCostModifier 10000')
# projects
rule('R8-P1', E, S_V + ' 4b, 8d', 'AnyonePrereqProject is the tag (AnyoneProjectPrereq is the getter name)')
rule('R8-P2', E, S_V + ' 8d', 'no bSpaceship on a round-8 project')
rule('R8-P3', E, S_V + ' 4b', 'a project has a TechPrereq')
rule('R8-P4', E, S_V + ' 4b', 'PrereqProjects: each names a project and iNeeded >= 1')
rule('R8-P5', W, S_V + ' 8d', 'MapCategoryTypes decide which cities may build a project')
rule('R8-P6', W, 'ROUND8_GUIDE 5.3; ' + S_V + ' 4b', 'a project carries at least one effect of the engine\'s list')
rule('R8-P7', W, 'ROUND8_GUIDE 1.4', 'iCost of a project = the cost table at its technology\'s cost_col x8')
rule('R8-P8', W, 'ROUND8_GUIDE 5.3', 'a destiny batch has a chain of 3 projects PROJECT_HZ_<B>_..., team or world '
                                     'unique, each requiring the one before')
# votes
rule('R8-VS1', E, 'ROUND8_GUIDE 1.3', 'the only new vote source is DIPLOVOTE_HZ_SOL_ASSEMBLY (batch DC)')
rule('R8-VS2', E, S_V + ' 3b, 8c', 'a vote source is created by a building with its DiploVoteType')
rule('R8-VS3', E, S_V + ' 3b', 'iVoteInterval > 0')
rule('R8-VS4', W, S_V + ' 8c', 'the creating building has bForceTeamVoteEligible 1')
rule('R8-VO1', E, 'ROUND8_GUIDE 5.3; ' + S_V + ' 3b', 'no bVictory vote (it would win every diplomatic victory)')
rule('R8-VO2', E, S_V + ' 8c', 'every vote names a vote source in DiploVotes with bValid 1')
rule('R8-VO3', E, S_V + ' 3b, 8c', 'a new source has at least one bSecretaryGeneral vote')
rule('R8-VO4', E, S_V + ' 3b', 'iPopulationThreshold 1-100, iMinVoters present')
rule('R8-VO5', W, S_V + ' 3b', 'a resolution uses one of the engine\'s effect flags')
# promotions
S_U = 'ENGINE_FACTS_R8_UNITS'
rule('R8-N1', E, S_U + ' 11.2', 'a promotion has Description and Button (Sound: WARN)')
rule('R8-N2', E, S_U + ' 5.2, 11.2', 'a promotion qualifies for some unit combat (own UnitCombats or its line\'s '
                                     'UnitCombatPrereqTypes) - even a free one')
rule('R8-N3', E, S_U + ' 5.2, 11.2', 'ranks of a line have iLinePriority 1..n without gaps')
rule('R8-N4', W, S_U + ' 11.2', 'rank n > 1 names a rank n-1 as PromotionPrereq / PromotionPrereqOr1')
rule('R8-N5', E, S_U + ' 5.2', 'OnGameOptions of a line are not enforced: every rank repeats them')
rule('R8-N6', W, S_U + ' 5.4', 'an effect the AI values (AI_promotionValue) or AIWeightbyUnitCombatTypes')
rule('R8-N7', W, 'ROUND8_GUIDE 1.3, 7', 'batch NT defines all twenty PROMOTION_HZ_TRADITION_<THREAD>')
rule('R8-NL1', E, S_U + ' 11.2', 'a promotion line has Description and Button')
rule('R8-NL2', W, S_U + ' 5.2', 'a promotion line has UnitCombatPrereqTypes and at least one rank')
rule('R8-NC1', E, S_U + ' 6', 'a unit combat has Description and Button')
# religions, corporations
S_F = 'ENGINE_FACTS_R8_FAITH'
rule('R8-F1', E, S_F + ' 2.1 traps 1-4, 6.3', 'iTGAIndex present, unique over live + staged, contiguous after the live '
                                             'maximum, at most 49')
rule('R8-F2', W, 'ROUND8_GUIDE 8.1', 'the religion has the guide\'s TGA index')
rule('R8-F3', E, S_F + ' 2.3, 2.4, 6.3', 'TechPrereq is a NEW technology (round-8 plan), one religion per technology')
rule('R8-F4', E, S_F + ' 6.1', 'commerce lists hold 3 or 4 entries (gold, research, culture, espionage)')
rule('R8-F5', E, S_F + ' 6.3', 'a missionary: a unit with ReligionSpreads of the religion and UNITAI_MISSIONARY')
rule('R8-F6', E, S_F + ' 6.1, 6.3', 'a shrine (building with ReligionType + GlobalReligionCommerce) listed in a '
                                   'UNIT_PROPHET merge entry <Buildings>')
rule('R8-F7', W, S_F + ' 6.1', 'the Button has its _D.dds twin')
rule('R8-F8', E, S_F + ' 2.1', 'no merge entry for a live religion or corporation')
rule('R8-FC1', E, S_F + ' 4.2, 6.3; ROUND8_GUIDE 8.2', 'a new corporation shares no PrereqBonus with a live one '
                                                       '(competitors cannot share a city)')
rule('R8-FC2', W, S_F + ' 4.2', 'two new corporations share a PrereqBonus (they compete)')
rule('R8-FC3', E, S_F + ' 6.2, 6.3', 'an HQ building with FoundsCorporation, reachable: a unit merge <Buildings>, its '
                                    'own iCost, or the corporation\'s TechPrereq')
rule('R8-FC4', W, S_F + ' 6.2', 'an executive unit with CorporationSpreads of the corporation')
# society
S_S = 'ENGINE_FACTS_R8_SOCIETY'
rule('R8-YS1', E, 'ROUND8_GUIDE 1.3', 'new specialists are exactly SPECIALIST_HZ_ENVOY / _ATHLETE / _WARDEN (batch YS)')
rule('R8-YS2', E, S_S + ' 9.3', 'Description, Civilopedia, Texture, Button; Yields <= 3, Commerces <= 4 entries')
rule('R8-YS3', E, S_S + ' 3.2', 'GreatPeopleUnitType is a live great person unit')
rule('R8-YS4', W, S_S + ' 2.3, 3.2', 'property sources on a specialist run once per specialist (megacities hire '
                                     'hundreds)')
rule('R8-YS5', W, S_S + ' 3.2', 'some building of the round gives the specialist slots')
rule('R8-YP1', E, 'ROUND8_GUIDE 1.3, 9.1', 'the only new property is PROPERTY_HZ_PREPAREDNESS (batch YP)')
rule('R8-YP2', E, S_S + ' 2.2, 9.2', 'bSourceDrain 1 (else the recalculation wipes the value)')
rule('R8-YP3', E, S_S + ' 2.2, 9.2', 'every manipulator of the property itself names its GameObjectType')
rule('R8-YP4', E, 'ROUND8_GUIDE 9.1; ' + S_S + ' 2.3', 'no propagators (plot spread is the expensive kind)')
rule('R8-YP5', E, S_S + ' 2.3, 9.2', 'FontButtonIndex given (the glyph is how every help line shows it)')
rule('R8-YP6', W, S_S + ' 2.3, 9.2', 'iAIWeight, AIScaleType, operational range and the display text keys given')
rule('R8-YP7', W, 'ROUND8_GUIDE 9.1', 'seven level buildings: two below zero, five above')
rule('R8-YP8', E, S_S + ' 9.1', 'a threshold building has no iCost')
rule('R8-YPM', E, S_S + ' 2.4, 9.1', 'a merge entry for a live property holds Type + PropertyBuildings only, restates '
                                     'EVERY live row, and never PropertyManipulators (they would run twice)')
rule('R8-YE1', E, S_S + ' 5.2', 'an espionage mission has at least one effect field')
rule('R8-YE2', W, S_S + ' 9.5', 'every field the live base template writes, iCost in the live range')
# world
S_WD = 'ENGINE_FACTS_R8_WORLD'
rule('R8-W1', W, S_WD + ' Q4', 'a new improvement is named by a build (the AI only considers improvements with one)')
rule('R8-W2', E, S_WD + ' 3.4; ENGINE_FACTS_R7_BONUS T5', 'an improvement merge entry holds Type + TerrainMakesValids / '
                                                          'FeatureMakesValids / BonusTypeStructs only, and restates '
                                                          'the live PropertyManipulators verbatim where they exist')
rule('R8-W3', E, S_WD + ' Q4', 'a build has iTime below 10000 (the fastest-build search starts there)')
rule('R8-W4', W, S_WD + ' Q4, 3.1', 'a build is given to some unit (Builds of a staged unit or a unit merge entry)')
rule('R8-W5', E, S_WD + ' Q4, 3.7', 'a new route is named by a build (RouteType)')
rule('R8-W6', W, S_WD + ' Q4, 3.7', 'a new route\'s iValue differs from the live routes\' values (AI tie problem)')
rule('R8-W7', E, S_WD + ' Q7, 3.3', 'a non-wonder feature: FEATURE_HZ_<NAME> without _PLATY_, iAppearance -1, no '
                                    'bCanGrowAnywhere')
rule('R8-W8', E, S_WD + ' 3.8; ' + S_U + ' 3.2 trap 2', 'a spawn names a unit that has MapCategoryTypes, and a '
                                                         'PlayerType')
rule('R8-W9', W, S_WD + ' 3.5', 'a new terrain is accepted only with its uninstall step (a save holding it is refused)')
# units
rule('R8-U1', E, 'ROUND8_GUIDE 6; ' + S_U + ' 3.2 trap 2', 'every new unit has MapCategoryTypes (empty = anywhere)')
rule('R8-U2', E, S_U + ' 3.2 trap 2', 'no off-map category (GALACTIC ...) on a unit')
rule('R8-U3', E, 'R7_TOOLS "Sparse merge entries"; ' + S_U + ' 3.2 trap 1', 'a unit merge entry restates '
     '<FormationType>FORMATION_TYPE_DEFAULT</FormationType> and CivilizationNames, ExtraHoverText, '
     'iAttackCombatModifier, iDefenseCombatModifier where the live unit has them')
rule('R8-U4', W, S_U + ' 10', 'a unit has UnitAIs; a role the AI never trains (MERCHANT, ENGINEER ...) is human-only')
rule('R8-U5', W, S_U + ' 3.2 trap 9', 'a space unit has SubCombatTypes (else it qualifies for one promotion)')
rule('R8-U6', W, 'ROUND8_GUIDE 1.4; content\\r8\\cost_levels_r8.tsv', 'unit iCost within half to twice the median '
                                                                    'unit cost of its column')
rule('R8-U7', W, S_U + ' 11.1', 'a unit has FormationType')
# civics
rule('R8-C1', E, 'ROUND8_GUIDE 10; ENGINE_FACTS_R7_CIVIC', 'the round-7 civic rules (option, default civic, tags, '
                                                           'live Types only) applied to VP / VA / VB against '
                                                           'CIVICS_PLAN_R8.tsv')
rule('R8-C3', W, 'ENGINE_FACTS_R7_CIVIC trap 5; coordinator 2026-11-15', 'a round-8 civic names a Type of another '
     'round-8 batch: resolved in pass 3, so only if that batch is installed too')
rule('R8-C2', E, 'ROUND8_GUIDE 1.3, 10', 'the only new civic option is CIVICOPTION_HZ_PURPOSE (batch VP)')
rule('R8-T1', E, 'ROUND8_GUIDE 1.4, 2; ROUND7_GUIDE "Files per thread batch"', 'techs_<B>.tsv holds exactly the '
     'batch\'s technologies of TECH_PLAN_R8.tsv (FA / FB: their proposed founding technologies), each once')
rule('R8-T2', E, 'ROUND7_GUIDE "Files per thread batch"', 'four texts per technology (TXT_KEY_<T>, _PEDIA, _QUOTE, '
                                                          '_STRATEGY); the name is the plan\'s')
rule('R8-A1', E, 'ROUND8_GUIDE 14', 'every picture the batch\'s XML points at (ArtDefineTag ART_DEF_BUILDING_HZ_X -> '
                                    'hz_x icon, MovieDefineTag -> splash, Horizons button / event paths -> that id) has '
                                    'its row in art_<B>.tsv; every technology an icon')
rule('R8-A2', W, 'ROUND8_GUIDE 14', 'every icon / splash / event / promo row of art_<B>.tsv is an id the XML points at')
rule('R8-A3', E, 'ROUND8_GUIDE 14', 'art rows: id hz_<lower case>, kind icon / splash / event / promo / glyph / '
                                    'reskin / model / portrait / flag, each (id, kind) once')
rule('R8-R1', W, 'DECISIONS_R8 "Re-homes: the acceptance rule"', 'a re-home row the acceptance rule refuses stays '
                                                                 'where it is (rehome_all_r8.tsv)')
rule('R8-S1', E, 'ROUND8_GUIDE 11; ROUND7_GUIDE "Stories"', 'the round-7 story rules for ZD-ZG: Type '
     'EVENTTRIGGER_HZ_<B>_E<nn>_<NAME>, choices _1.._3, PythonCanDo hzCrescendoStoryTurn, iWeight -1, not recurring, one '
     'technology of a thread the batch tells with era <nn>, ObsoleteTechs the gateway two eras later, a free choice, '
     'no iTechPercent, three per thread (WARN)')
rule('R8-H1', E, S_S + ' 1.1; ' + S_F + ' 5', 'a heritage file is loaded only when named exactly HeritageInfos.xml '
                                             '(one per folder)')
rule('R8-N8', W, S_U + ' 5.2; CvUnit.cpp 19681-19684', 'TechPrereq TECH_DUMMY on a promotion: free grants skip the '
                                                    'technology, so it can be given but never earned (live pattern)')


# ============================================================================ helpers
def ln(el):
    t = el.tag
    return t.rsplit('}', 1)[-1] if isinstance(t, str) else None


def kids(el):
    return [c for c in el if ln(c) is not None]


def txt(el):
    return (el.text or '').strip() if el is not None else None


def ival(el, default=None):
    try:
        return int(txt(el))
    except (TypeError, ValueError):
        return default


def batch_of_file(path):
    m = BATCH_FILE.match(os.path.basename(path))
    return m.group(1).upper() if m else None


def is_r8_file(path):
    return batch_of_file(path) in hz_r8.BATCHES


def cats_of(tags):
    return [txt(c) for c in kids(tags['MapCategoryTypes'])] if 'MapCategoryTypes' in tags else []


def list_values(el, leaf=None):
    """identifier texts of every leaf under el (optionally only leaves named `leaf`)"""
    if el is None:
        return []
    return [txt(c) for c in el.iter() if ln(c) is not None and not len(c) and txt(c) and (leaf is None or ln(c) == leaf)]


class Out(object):
    """Adds the rule id and source to every message."""

    def __init__(self, rep):
        self.rep = rep

    def __call__(self, rid, f, t, msg, level=None):
        lvl, src, _ = RULES[rid]
        level = level or lvl
        line = '%s %s (%s)' % (rid, msg, src)
        if level == E:
            self.rep.err(f, t, line)
        else:
            self.rep.warn(f, t, line)


# ============================================================================ the live game (read-only, cached per run)
_live = {}


def _m():
    if 'M' not in _live:
        sys.path.insert(0, os.path.join(hz_r8.HZ, 'survey'))
        import c2c_model as M
        _live['M'] = M
    return _live['M']


def live_files(root):
    """core + switched-on module files whose name, cut at the last _civ4, is <root>.xml (root lower case: civ4xxx)"""
    M = _m()
    out = []
    leaves, _dis = M.module_leaf_dirs('listed')
    if not root.startswith('civ4'):         # HeritageInfos: only files called exactly <root>.xml
        for d in [M.XML] + leaves:
            out += [p for p in M.files_matching(d, root + '.xml') if os.path.basename(p).lower() == root + '.xml']
        return out
    want = root[len('civ4'):] + '.xml'
    for p in M.files_matching(M.XML, root + '.xml'):
        out.append(p)
    for d in leaves:
        for p in M.files_matching(d, '.xml'):
            fl = os.path.basename(p).lower()
            if '_civ4' in fl and fl.rsplit('_civ4', 1)[1] == want:
                out.append(p)
    return out


def loader_roots():
    """every file root the DLL's LoadGlobalClassInfo calls name (lower case, with .xml)"""
    if 'roots' not in _live:
        src = os.path.join(hz_r8.HZ, 'engine', 'c2c', 'Sources', 'CvXMLLoadUtilitySet.cpp')
        roots = set(v[0] + '.xml' for v in hz_r8.KINDS8.values())
        try:
            s = io.open(src, encoding='latin-1').read()
            roots.update(r.lower() + '.xml' for r in re.findall(r'LoadGlobalClassInfo\([^,]+,\s*"([A-Za-z0-9_]+)"', s))
        except OSError:
            pass
        _live['roots'] = roots
    return _live['roots']


def live_entries(kind):
    """[(Type, element, file)] of a kind in the live game (core first, then modules in load order)"""
    key = ('entries', kind)
    if key not in _live:
        root = hz_r8.KINDS8[kind][0]
        M = _m()
        out = []
        for p in live_files(root):
            r = M.parse_xml(p)
            for el in r.iter():
                if ln(el) == kind:
                    out.append((txt(el.find('{*}Type')) or txt(el.find('Type')), el, p))
        _live[key] = out
    return _live[key]


def live_by_type(kind):
    key = ('bytype', kind)
    if key not in _live:
        d = collections.OrderedDict()
        for t, el, p in live_entries(kind):
            if t and t not in d:
                d[t] = el
        _live[key] = d
    return _live[key]


def corpus(kind):
    """{'paths': Counter, 'values': set} of the live entries of a kind (the live validator's corpus shape)"""
    key = ('corpus', kind)
    if key not in _live:
        paths, values = collections.Counter(), set()
        for t, el, p in live_entries(kind):
            stack = [(el, '')]
            while stack:
                cur, pth = stack.pop()
                for c in cur:
                    n = ln(c)
                    if n is None:
                        continue
                    p2 = pth + '/' + n if pth else n
                    paths[p2] += 1
                    if len(c):
                        stack.append((c, p2))
                    else:
                        v = txt(c)
                        if v and IDENT.match(v):
                            values.add(v)
        _live[key] = {'paths': paths, 'values': values}
    return _live[key]


def live_model():
    """rehome_model's view of the game (loss-prone tags per live building / unit); read-only: the cache of HZ\\tools is
    used only if it is current, otherwise the model is built in memory and cached in tools_wip"""
    if 'model' in _live:
        return _live['model']
    tools = os.path.join(hz_r8.HZ, 'tools')
    sys.path.insert(0, tools)
    import rehome_model as RM
    data = None
    fp = None
    for cache in (RM.CACHE, os.path.join(hz_r8.R8, 'tools_wip', 'live_model_r8.cache.json')):
        if not os.path.exists(cache):
            continue
        try:
            d = json.load(io.open(cache, encoding='utf-8'))
            if fp is None:
                fp = RM._fingerprint(RM._live_files() + RM._staged_files() + RM._python_files())
            if d.get('version') == RM.VERSION and d.get('fingerprint') == fp:
                data = d
                break
        except Exception:
            continue
    if data is None:
        data = RM.build()
        try:
            tmp = os.path.join(hz_r8.R8, 'tools_wip', 'live_model_r8.cache.json.%d.tmp' % os.getpid())
            json.dump(data, io.open(tmp, 'w', encoding='utf-8'))
            os.replace(tmp, os.path.join(hz_r8.R8, 'tools_wip', 'live_model_r8.cache.json'))
        except OSError:
            pass
    ent = {}
    for k, e in data['entries'].items():
        kind, t = k.split('|', 1)
        ent[(kind, t)] = e
    _live['model'] = ent
    return ent


# ============================================================================ the round's staged content
def staged_r8(extra_files=()):
    """kind -> {Type: [info]} over every round-8 staging folder plus the files of this run.
    info = {'type', 'file' (abs), 'batch', 'tags', 'el', 'merge'}"""
    out = collections.defaultdict(lambda: collections.defaultdict(list))
    seen = set()
    files = []
    for b in hz_r8.R8_BATCHES:
        d = os.path.join(hz_r8.STAGING, b, 'Modules')
        if os.path.isdir(d):
            files += glob.glob(os.path.join(d, '**', '*.xml'), recursive=True)
    files += list(extra_files)
    parser = etree.XMLParser(remove_comments=True, recover=True, huge_tree=True)
    for p in files:
        key = os.path.normcase(os.path.abspath(p))
        if key in seen:
            continue
        seen.add(key)
        fl = os.path.basename(p).lower()
        kind = None
        for k, (root, _r, _l, _pref) in hz_r8.KINDS8.items():
            if fl.endswith(root + '.xml'):
                kind = k
                break
        if kind is None:
            continue
        try:
            r = etree.parse(p, parser).getroot()
        except Exception:
            continue
        if r is None:
            continue
        for el in r.iter():
            if ln(el) != kind:
                continue
            tags = collections.OrderedDict()
            for c in kids(el):
                tags.setdefault(ln(c), c)
            t = txt(tags.get('Type'))
            if not t:
                continue
            out[kind][t].append({'type': t, 'file': p, 'batch': batch_of_file(p), 'tags': tags, 'el': el,
                                 'merge': fl.startswith('zdepend_')})
    return out


def live_movie_defines():
    """ART_DEF_MOVIE_* Types of the game (core art + every switched-on module's *_CIV4ArtDefines_Movie.xml)"""
    if 'movies' not in _live:
        out = set()
        M = _m()
        leaves, _dis = M.module_leaf_dirs('listed')
        # the installed pack's own art defines count here even under HZ_EXCLUDE: the question is only "is the
        # define name already taken" (FutureBuildings' retrofit ART_DEF_MOVIE_HZ_SOL_ASSEMBLY lives in that folder)
        hz_mod = os.path.join(M.MODULES, 'Horizons')
        for d in [M.XML] + leaves + ([hz_mod] if hz_mod not in leaves and os.path.isdir(hz_mod) else []):
            for p in M.files_matching(d, 'artdefines_movie.xml'):
                try:
                    out.update(re.findall(r'<Type>(ART_DEF_MOVIE_\w+)</Type>', io.open(p, encoding='utf-8',
                                                                                    errors='replace').read()))
                except OSError:
                    pass
        _live['movies'] = out
    return _live['movies']


def movie_suffix_ok(v, b):
    """art\\build_art.py movie_define() (r8-tools-int): when ART_DEF_MOVIE_HZ_<NAME> is already a define of the game,
    a round-8 item's define is ART_DEF_MOVIE_HZ_<NAME>_<BATCH> - its art id stays hz_<name>. Returns the base define."""
    if b and v.endswith('_' + b) and v[:-len(b) - 1] in live_movie_defines():
        return v[:-len(b) - 1]
    return None


def art_needs(b, files, techs):
    """(id, kind) -> what, for every picture a batch's XML points at: ArtDefineTag ART_DEF_BUILDING_HZ_X -> hz_x icon
    (the art build generates those defines), MovieDefineTag ART_DEF_MOVIE_HZ_X -> hz_x splash, a path under
    Art/Interface/Buttons/Horizons/ -> that id (icon), under Art/Event_Images/Horizons/ -> that id (event); plus an
    icon hz_tech_<name> for each technology of a thread or destiny batch (the weave's tech file points at it)"""
    need = collections.OrderedDict()
    for t in techs:
        if b in hz_r8.THREADS or b in hz_r8.DESTINIES:
            need[('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon')] = 'technology %s' % t
    parser = etree.XMLParser(remove_comments=True, recover=True)
    for fp in files:
        if 'gametext' in os.path.basename(fp).lower():
            continue
        try:
            r = etree.parse(fp, parser).getroot()
        except Exception:
            continue
        if r is None:
            continue
        for el in r.iter():
            n = ln(el)
            v = txt(el) if n is not None and not len(el) else None
            if not v:
                continue
            owner = el.getparent()
            ot = txt(owner.find('{*}Type')) if owner is not None else None
            if v.startswith('ART_DEF_BUILDING_HZ_') and n == 'ArtDefineTag':
                need[('hz_' + v[len('ART_DEF_BUILDING_HZ_'):].lower(), 'icon')] = '%s (ArtDefineTag)' % ot
            elif v.startswith('ART_DEF_MOVIE_HZ_') and n == 'MovieDefineTag':
                # a project's splash row is hz_proj_<name> and its define ART_DEF_MOVIE_HZ_<NAME> (art\build_art.py 248-249)
                pre = 'hz_proj_' if (ot or '').startswith('PROJECT_HZ_') else 'hz_'
                v = movie_suffix_ok(v, b) or v          # ..._<NAME>_<BATCH>: the art id is still hz_<name>
                need[(pre + v[len('ART_DEF_MOVIE_HZ_'):].lower(), 'splash')] = '%s (MovieDefineTag)' % ot
            else:
                lv = v.replace('\\', '/').lower()
                for d, kind in (('art/interface/buttons/horizons/', 'icon'), ('art/event_images/horizons/', 'event')):
                    if lv.startswith(d) and lv.endswith('.dds'):
                        need[(lv[len(d):-4], kind)] = '%s (<%s>)' % (ot or '?', n)
    return need


# ============================================================================ the checks
class R8(object):
    def __init__(self, ctx, run_files):
        self.ctx = ctx
        self.R = ctx.R
        self.rep = ctx.rep
        self.out = Out(ctx.rep)
        self.st = ctx.staged_text
        self.relname = ctx.relname
        self.run_files = [p for p in run_files]
        self.run_abs = set(os.path.normcase(os.path.abspath(p)) for p in run_files)
        self.world = staged_r8(run_files)
        self.plan, self.plan_src = hz_r8.load_tech_plan()
        self.proposed = hz_r8.load_proposed_techs(self.plan)
        self.notes = []

    # ---- helpers
    def mine(self, kind):
        """[(info)] of entries of a kind in THIS run's round-8 files"""
        res = []
        for t, lst in self.world.get(kind, {}).items():
            for i in lst:
                if os.path.normcase(os.path.abspath(i['file'])) in self.run_abs and i['batch'] in hz_r8.BATCHES:
                    res.append(i)
        res.sort(key=lambda i: (i['file'].lower(), i['el'].sourceline or 0))
        return res

    def anywhere(self, kind, t=None):
        if t is None:
            return [i for lst in self.world.get(kind, {}).values() for i in lst]
        return self.world.get(kind, {}).get(t, [])

    def rn(self, info):
        return self.relname(info['file'])

    def name(self, info):
        d = txt(info['tags'].get('Description'))
        if d and d in self.st:
            return self.st[d][0]
        return None

    def known_type(self, v):
        return v in self.R['types'] or v in self.ctx.staged_types or v in self.ctx.ext['types']

    # ---- run everything
    def run(self):
        self.files_and_roots()
        self.fixed_types()
        self.victories()
        self.buildings()
        self.projects()
        self.votes()
        self.promotions()
        self.faith()
        self.corporations()
        self.specialists()
        self.properties()
        self.espionage()
        self.world_kinds()
        self.units()
        self.names()
        self.tables()

    # ------------------------------------------------------------------ the batch folder's tables (T, A, R)
    def tables(self):
        o = self.out
        for root in self.ctx.roots:
            b = os.path.basename(os.path.abspath(root))
            if b not in hz_r8.BATCHES:
                continue
            where = b
            # this root's own files only (several roots in one call: assemble validates all batches at once)
            rabs = os.path.normcase(os.path.abspath(root)) + os.sep
            mine = [p for p in self.run_files if os.path.normcase(os.path.abspath(p)).startswith(rabs) and
                    (batch_of_file(p) == b or os.path.basename(p).lower() == 'heritageinfos.xml')]
            # ---- techs_<B>.tsv
            p = os.path.join(root, 'techs_%s.tsv' % b)
            want = [t for t, pl in self.plan.items() if pl['thread'] == b]
            if os.path.exists(p):
                rows = hz_r8.read_tsv(p) or []
                rn = self.relname(p)
                got = [r.get('type', '') for r in rows]
                for t in got:
                    if t and t not in want and t not in self.proposed:
                        o('R8-T1', rn, t, 'not a technology of thread %s in TECH_PLAN_R8.tsv' % b)
                for t in want:
                    if t not in got:
                        o('R8-T1', rn, t, 'technology of thread %s in the plan has no row' % b)
                for t, n in collections.Counter(got).items():
                    if n > 1:
                        o('R8-T1', rn, t, 'listed %d times' % n)
                for t in [x for x in got if x in want or x in self.proposed]:
                    pl = self.plan.get(t) or self.proposed.get(t)
                    for suf in ('', '_PEDIA', '_QUOTE', '_STRATEGY'):
                        k = 'TXT_KEY_%s%s' % (t, suf)
                        if k not in self.st:
                            o('R8-T2', rn, t, 'text %s is missing in the batch\'s GameText' % k)
                    k = 'TXT_KEY_' + t
                    if k in self.st and pl and pl.get('name') and self.st[k][0] != pl['name']:
                        o('R8-T2', rn, t, 'name text is "%s"; the plan\'s name is "%s" (binding)' % (self.st[k][0],
                                                                                                 pl['name']))
            elif want and (b in hz_r8.THREADS or b in hz_r8.DESTINIES):
                o('R8-T1', where, '', 'techs_%s.tsv is missing: the batch has %d technologies in the plan' % (b, len(want)))
            # ---- art_<B>.tsv against the art the XML points at
            need = art_needs(b, mine, want)
            p = os.path.join(root, 'art_%s.tsv' % b)
            if not os.path.exists(p):
                if need:
                    o('R8-A1', where, '', 'art_%s.tsv is missing (%d pictures are named by the XML)' % (b, len(need)))
                continue
            rn = self.relname(p)
            rows = hz_r8.read_tsv(p) or []
            have = collections.defaultdict(set)
            for r in rows:
                i, k = r.get('id', ''), r.get('kind', '')
                if not re.match(r'^hz_[a-z0-9]+(_[a-z0-9]+)*$', i):
                    o('R8-A3', rn, i or '?', 'id must be lower-case hz_<name>')
                    continue
                if k not in ART_KINDS8:
                    o('R8-A3', rn, i, 'kind %r is not one of %s' % (k, ', '.join(ART_KINDS8)))
                    continue
                if k in have[i]:
                    o('R8-A3', rn, i, '%s requested twice' % k)
                have[i].add(k)
            for (i, k), what in need.items():
                ok = k in have.get(i, ()) or (k == 'icon' and have.get(i, set()) & set(('promo', 'icon', 'glyph')))
                if not ok:
                    o('R8-A1', rn, i, 'no %s row: the XML points at it - %s' % (k, what))
            needed_ids = set(i for i, k in need)
            for i, ks in sorted(have.items()):
                for k in ks:
                    if k in ('icon', 'splash', 'event', 'promo') and i not in needed_ids:
                        o('R8-A2', rn, i, '%s row, but no XML of the batch points at this id (misspelt id, or a '
                                          'picture nothing uses)' % k)
            # ---- rehome_<B>.tsv: the acceptance of each row (rehome_all_r8.tsv)
            p = os.path.join(root, 'rehome_%s.tsv' % b)
            if os.path.exists(p):
                acc = {}
                ap = os.path.join(hz_r8.R8, 'tools_wip', 'rehome_all_r8.tsv')
                for r in hz_r8.read_tsv(ap) or []:
                    if r.get('batch') == b:
                        acc[r.get('type')] = r
                rn = self.relname(p)
                for r in hz_r8.read_tsv(p) or []:
                    t = r.get('type', '')
                    if not t or t.startswith('#'):
                        continue
                    if r.get('kind') not in ('building', 'unit', 'bonus-reveal', 'bonus-trade'):
                        o('R8-R1', rn, t, 'kind %r (building, unit, bonus-reveal, bonus-trade)' % r.get('kind'), level=E)
                    a = acc.get(t)
                    if a is None:
                        o('R8-R1', rn, t, 'not judged yet (run rehome_check_r8.py --all)')
                    elif not (a.get('accepted') or '').startswith('yes'):
                        o('R8-R1', rn, t, 'REFUSED by the acceptance rule (%s): the building stays where it is - no text '
                                          'may say it moves' % a.get('accepted'))

    # ------------------------------------------------------------------ G1-G3
    def files_and_roots(self):
        o = self.out
        for p in self.run_files:
            fl = os.path.basename(p)
            low = fl.lower()
            b = batch_of_file(p)
            if b not in hz_r8.BATCHES:
                continue
            rn = self.relname(p)
            if 'gametext' in low or 'artdefines' in low:
                continue
            if low == 'heritageinfos.xml':
                continue
            if 'heritageinfos' in low:
                o('R8-H1', rn, '', 'file %s is not loaded: a heritage file must be called exactly HeritageInfos.xml - one '
                                   'per folder, so give it its own sub-folder, e.g. Modules\\Horizons\\Heritage_%s\\'
                                   'HeritageInfos.xml (merge entries the same)' % (fl, b))
                continue
            if '_civ4' not in low:
                o('R8-G1', rn, '', 'file %s has no "_CIV4" in its name: the loader matches nothing' % fl)
                continue
            tail = 'civ4' + low.rsplit('_civ4', 1)[1]
            if tail not in loader_roots():
                o('R8-G1', rn, '', 'file %s: the part after the last "_CIV4" is "%s", which is no file root of the loader '
                                   '(e.g. CIV4BuildingInfos, CIV4ProjectInfo, CIV4VictoryInfo)' % (fl, tail))
            # batch of the folder
            d = os.path.abspath(p)
            folder = None
            while os.path.dirname(d) != d:
                if os.path.basename(d) in hz_r8.BATCHES and os.path.basename(os.path.dirname(d)).lower() == 'staging':
                    folder = os.path.basename(d)
                    break
                d = os.path.dirname(d)
            if folder and folder != b:
                o('R8-G3', rn, '', 'file of batch %s in the folder of batch %s' % (b, folder))
        # loader paths of the new kinds (the live validator checks the round-7 kinds)
        parser = etree.XMLParser(remove_comments=True, recover=True)
        for p in self.run_files:
            if not is_r8_file(p):
                continue
            low = os.path.basename(p).lower()
            for kind, (root, re_, li, pref) in hz_r8.KINDS8.items():
                if not low.endswith(root + '.xml') or kind in ('CivicInfo', 'CivicOptionInfo'):
                    continue
                try:
                    r = etree.parse(p, parser).getroot()
                except Exception:
                    break
                if r is None:
                    break
                rn = self.relname(p)
                if ln(r) != re_:
                    o('R8-G2', rn, '', 'root element is <%s>; the loader reads /%s/%s/%s and would read nothing'
                      % (ln(r), re_, li, kind))
                    break
                for c in kids(r):
                    if ln(c) != li:
                        o('R8-G2', rn, '', 'unexpected <%s> under <%s> (only <%s>)' % (ln(c), re_, li))
                        continue
                    for e in kids(c):
                        if ln(e) != kind:
                            o('R8-G2', rn, '', 'unexpected <%s> under <%s> (only <%s> entries)' % (ln(e), li, kind))
                break

    # ------------------------------------------------------------------ G4-G6
    def fixed_types(self):
        o = self.out
        for kind in hz_r8.KINDS8:
            for i in self.mine(kind):
                t = i['type']
                if i['merge']:
                    continue
                fx = hz_r8.FIXED.get(t)
                if fx:
                    fkind, fname, owner = fx
                    if i['batch'] != owner:
                        o('R8-G5', self.rn(i), t, '%s belongs to batch %s, not %s' % (t, owner, i['batch']))
                    nm = self.name(i)
                    if fname and nm is not None and nm != fname:
                        o('R8-G6', self.rn(i), t, '<Description> text is "%s"; the guide fixes "%s"' % (nm, fname))
                pref = hz_r8.KINDS8[kind][3]
                live = t in self.R.get('types_live', ())
                if kind in hz_r8.NEW_KINDS + ('TerrainInfo',) and not live and not t.startswith(pref):
                    o('R8-G4', self.rn(i), t, 'Type must start with %s' % pref)

    # ------------------------------------------------------------------ victories
    def victories(self):
        o = self.out
        mine = self.mine('VictoryInfo')
        thresholds = collections.defaultdict(list)          # victory -> [(building Type, n, info)]
        for kind in ('BuildingInfo',):
            for i in self.anywhere(kind):
                vt = i['tags'].get('VictoryThresholds')
                if vt is None:
                    continue
                for th in kids(vt):
                    v = txt(th.find('{*}VictoryType')) or txt(th.find('VictoryType'))
                    n = ival(th.find('{*}iThreshold'), ival(th.find('iThreshold')))
                    thresholds[v].append((i['type'], n, i))
        for i in mine:
            t, tags, rn = i['type'], i['tags'], self.rn(i)
            if t not in hz_r8.VICTORY_TYPES:
                o('R8-V1', rn, t, 'not one of the four fixed victories %s' % ', '.join(hz_r8.VICTORY_TYPES))
            if i['batch'] != 'DA':
                o('R8-V1', rn, t, 'victories are written by batch DA only (found in %s)' % i['batch'])
            if i['merge'] or t in self.R.get('types_live', ()):
                o('R8-V1', rn, t, 'an entry for a live victory: victories are append-only (save index, ENDGAME 1e)')
            for tag in ('Description', 'Civilopedia'):
                if tag not in tags:
                    o('R8-V2', rn, t, '<%s> missing (ENDGAME 8a template)' % tag, level=E)
            own = [x for x in ('bTargetScore', 'bEndScore', 'bConquest', 'bDiploVote', 'iPopulationPercentLead',
                               'iLandPercent', 'iReligionPercent', 'iNumCultureCities', 'iTotalCultureRatio')
                   if txt(tags.get(x)) not in (None, '', '0')]
            if not own and not thresholds.get(t):
                dest = [b for b, v in hz_r8.DESTINY_VICTORY.items() if v == t]
                staged = [s for s, v in hz_r8.STATIONS.items() if dest and v[0] == dest[0] and
                          self.anywhere('BuildingInfo', s)]
                o('R8-V2', rn, t, 'no condition at all: no own condition tag and no building in the round has a '
                                  'VictoryThreshold for it - every team would win at turn 11%s' % (
                                      ' (none of the stations of batch %s is staged yet)' % dest[0]
                                      if dest and not staged else ''))
            d = txt(tags.get('iVictoryDelayTurns'))
            if d not in (None, '', '0'):
                o('R8-V3', rn, t, '<iVictoryDelayTurns> is %s: a delayed victory never starts its countdown without a '
                                  'spaceship launch' % d)
            for x in ('bDiploVote', 'bTotalVictory', 'bConquest', 'bEndScore', 'bTargetScore'):
                if txt(tags.get(x)) == '1':
                    o('R8-V4', rn, t, '<%s>1 on a round-8 victory' % x)
            mv = txt(tags.get('VictoryMovie'))
            if mv and mv != 'NONE' and not self.known_type(mv) and not mv.startswith('ART_DEF_MOVIE_HZ_'):
                o('R8-V5', rn, t, '<VictoryMovie> %s is no known movie art define' % mv)
            if t == 'VICTORY_HZ_CHRONICLE':
                if txt(tags.get('CityCulture')) != 'CULTURELEVEL_LEGENDARY' or txt(tags.get('iNumCultureCities')) != '3':
                    o('R8-V9', rn, t, 'CityCulture %s / iNumCultureCities %s; the guide asks CULTURELEVEL_LEGENDARY / 3'
                      % (txt(tags.get('CityCulture')), txt(tags.get('iNumCultureCities'))))
        # stations and thresholds (checked where the station is staged in this run)
        for i in self.mine('BuildingInfo'):
            t, rn = i['type'], self.rn(i)
            st = hz_r8.STATIONS.get(t)
            has = {}
            vt = i['tags'].get('VictoryThresholds')
            if vt is not None:
                for th in kids(vt):
                    v = txt(th.find('{*}VictoryType'))
                    has[v] = ival(th.find('{*}iThreshold'))
            if i['merge'] and has:
                o('R8-V10', rn, t, 'VictoryThresholds in a merge entry of a live building')
            if st:
                want = hz_r8.DESTINY_VICTORY.get(st[0])
                if want and has.get(want) != 1:
                    o('R8-V8', rn, t, 'station %d of %s without <VictoryThreshold> %s 1' % (st[1], st[0], want))
            else:
                for v in has:
                    if v in hz_r8.VICTORY_TYPES:
                        o('R8-V8', rn, t, 'VictoryThreshold for %s on a building that is not one of its stations' % v)
        for kind in ('BuildingInfo', 'ProjectInfo'):
            for i in self.mine(kind):
                if 'VictoryPrereq' in i['tags']:
                    o('R8-V6', self.rn(i), i['type'], '<VictoryPrereq>%s</VictoryPrereq>' % txt(i['tags']['VictoryPrereq']))

    # ------------------------------------------------------------------ buildings
    def buildings(self):
        o = self.out
        R = self.R
        cl = hz_r8.load_cost_levels()
        for i in self.mine('BuildingInfo'):
            t, tags, rn, b = i['type'], i['tags'], self.rn(i), i['batch']
            if i['merge']:
                self.building_merge(i)
                continue
            ww = txt(tags.get('iMaxGlobalInstances')) == '1'
            nw = txt(tags.get('iMaxPlayerInstances')) == '1'
            cats = cats_of(tags)
            pab = [txt(x) for x in tags['PrereqAmountBuildings'].iter() if ln(x) == 'BuildingType'] \
                if 'PrereqAmountBuildings' in tags else []
            st = hz_r8.STATIONS.get(t)
            marker = t in hz_r8.MARKERS
            # ---- markers
            if marker:
                if txt(tags.get('iCost')) != '-1':
                    o('R8-B1', rn, t, '<iCost> is %s; a marker must have -1 (canConstruct refuses it, CvPlayer.cpp '
                                      '6810)' % (txt(tags.get('iCost')) or 'missing'))
                if 'PrereqTech' in tags:
                    o('R8-B1', rn, t, '<PrereqTech> on a marker (it is granted by Python, never built)')
                for x in ('bNeverCapture', 'bNukeImmune'):
                    if txt(tags.get(x)) != '1':
                        o('R8-B1', rn, t, '<%s>1 missing' % x)
                h = txt(tags.get('Help'))
                if not h:
                    o('R8-B1', rn, t, 'no <Help>: the help text must state the exact condition (the victory screen '
                                      'shows only the name)')
                miss = [c for c in SOL_CATEGORIES if c not in cats]
                if miss:
                    o('R8-B2', rn, t, 'MapCategoryTypes lack %s' % ', '.join(miss))
            elif txt(tags.get('iCost')) == '-1' and 'VictoryThresholds' in tags:
                o('R8-B1', rn, t, 'an unbuildable building (iCost -1) with a VictoryThreshold that is not one of the '
                                  'guide\'s markers', level=W)
            # ---- finales
            if st and st[3] == 'finale':
                if not ww:
                    o('R8-B3', rn, t, 'a finale must be a World Wonder (<iMaxGlobalInstances>1)')
                if txt(tags.get('iHurryCostModifier')) != '10000':
                    o('R8-B3', rn, t, '<iHurryCostModifier> is %s; 10000 required' % txt(tags.get('iHurryCostModifier')))
                if not txt(tags.get('MovieDefineTag')):
                    o('R8-B3', rn, t, 'no <MovieDefineTag> (the finale needs its splash)')
                if txt(tags.get('bForceNoPrereqScaling')) != '1':
                    o('R8-B3', rn, t, '<bForceNoPrereqScaling>1 missing (counts would scale with the map)')
                others = [x for x, v in hz_r8.STATIONS.items() if v[0] == st[0] and v[3] != 'finale']
                miss = [x for x in others if x not in pab]
                if miss:
                    o('R8-B3', rn, t, 'PrereqAmountBuildings lacks the stations %s' % ', '.join(miss))
                if 'PrereqAmountBuildings' in tags:
                    for blk in kids(tags['PrereqAmountBuildings']):
                        bt = txt(blk.find('{*}BuildingType'))
                        n = txt(blk.find('{*}iNumBuildingNeeded')) or txt(blk.find('{*}iCount'))
                        if bt in others and n not in (None, '1'):
                            o('R8-B3', rn, t, 'station %s needed %s times; the guide says 1' % (bt, n))
                c = ival(tags.get('iCost'))
                if c is not None and not 100000 <= c <= 200000:
                    o('R8-B4', rn, t, 'iCost %d' % c)
            # ---- built stations and helpers
            if t in hz_r8.STATION_CAPSTONES:
                if not nw:
                    o('R8-B5', rn, t, 'must be a National Wonder (<iMaxPlayerInstances>1)')
                need = ['BUILDING_HZ_CAPSTONE_' + w for w in hz_r8.STATION_CAPSTONES[t]]
                got = set(pab) | set(list_values(tags.get('PrereqAndBuildings'), 'BuildingType')) | \
                    set(list_values(tags.get('PrereqOrBuildings'), 'BuildingType'))
                miss = [x for x in need if x not in got]
                if miss:
                    o('R8-B5', rn, t, 'does not require the capstones %s (PrereqAmountBuildings)' % ', '.join(miss))
                tn = hz_r8.STATION_TECH.get(t)
                if tn:
                    want = [x for x, p in self.plan.items() if p['name'].lower() == tn.lower()]
                    pt = txt(tags.get('PrereqTech'))
                    if want and pt not in want:
                        o('R8-B6', rn, t, 'PrereqTech %s; the guide names %s (%s)' % (pt, tn, want[0]))
            if st and st[3] == 'nw':
                if not nw:
                    o('R8-B5', rn, t, 'a built station must be a National Wonder (<iMaxPlayerInstances>1)')
            # ---- capstones
            m = re.match(r'^BUILDING_HZ_CAPSTONE_([A-Z]+)$', t)
            if m:
                w = m.group(1)
                owner = [c for c, (ww_, _n) in hz_r8.THREADS.items() if ww_ == w]
                if not nw:
                    o('R8-B7', rn, t, 'a capstone must be a National Wonder (<iMaxPlayerInstances>1)')
                if 'ObsoleteTech' in tags:
                    o('R8-B7', rn, t, '<ObsoleteTech> on a capstone (it must count until the end)')
                if txt(tags.get('bNeverCapture')) != '1':
                    o('R8-B7', rn, t, '<bNeverCapture>1 missing')
                if not pab:
                    o('R8-B7', rn, t, 'no <PrereqAmountBuildings> (copies of the thread\'s own ordinary buildings)')
                promos = list_values(tags.get('FreePromoTypes'), 'PromotionType')
                want = 'PROMOTION_HZ_TRADITION_' + w
                if want not in promos:
                    o('R8-B8', rn, t, 'FreePromoTypes lacks %s (allowed only while USE_TRADITION is off)' % want)
                for p in promos:
                    if p.startswith('PROMOTION_HZ_TRADITION_') and p != want:
                        o('R8-B8', rn, t, 'carries the tradition of another thread: %s' % p, level=E)
                order = [ln(c) for c in i['el'] if ln(c) is not None]
                if 'FreePromoTypes' in order and 'MapCategoryTypes' in order and \
                        order.index('MapCategoryTypes') != order.index('FreePromoTypes') + 1:
                    o('R8-B16', rn, t, '<FreePromoTypes> is not immediately before <MapCategoryTypes>')
            if 'ImprovementYieldChanges' in tags:
                o('R8-B15', rn, t, '<ImprovementYieldChanges>: the engine never applies it (use '
                                   'ImprovementYieldChanges on a civic / trait, or another effect)')
            # ---- specialists and Preparedness
            for blk in ('SpecialistCounts', 'FreeSpecialistCounts'):
                for s in list_values(tags.get(blk), 'SpecialistType'):
                    if s in hz_r8.SPECIALIST_OWNERS and b not in hz_r8.SPECIALIST_OWNERS[s]:
                        o('R8-B9', rn, t, '%s slot in batch %s (only %s)' % (s, b, ', '.join(hz_r8.SPECIALIST_OWNERS[s])))
            pm = tags.get('PropertyManipulators')
            if pm is not None:
                for src in kids(pm):
                    if txt(src.find('{*}PropertyType')) != hz_r8.PREPAREDNESS:
                        continue
                    if b not in hz_r8.PREPAREDNESS_OWNERS:
                        o('R8-B10', rn, t, 'a Preparedness source in batch %s' % b)
                    amt = src.find('{*}iAmountPerTurn')
                    if amt is not None and not len(amt) and ival(amt) not in hz_r8.PREPAREDNESS_SIZES:
                        o('R8-B10', rn, t, 'Preparedness source of %s per turn (sizes 2, 5, 10)' % txt(amt))
            dv = txt(tags.get('DiploVoteType'))
            if dv == 'DIPLOVOTE_HZ_SOL_ASSEMBLY' and t != 'BUILDING_HZ_SOL_ASSEMBLY':
                o('R8-B11', rn, t, 'DiploVoteType %s on %s' % (dv, t))
            # ---- cost outside Earth on a round-8 technology (the live validator checks Earth-only buildings)
            pt = txt(tags.get('PrereqTech'))
            cost = ival(tags.get('iCost'))
            if pt in self.plan and cost is not None and cost > 0 and cats != ['MAPCATEGORY_EARTH'] and \
                    not (st and st[3] == 'finale'):
                cc = self.plan[pt]['cost_col']
                if cc is None:
                    pass            # draft: reported once in the summary
                else:
                    base = R['cost_base'].get(cc)
                    if base:
                        mult = 6 if ww else (2 if nw else 1)
                        if cost != base * mult:
                            o('R8-B13', rn, t, 'iCost %d; %s has cost_col %d -> %d x%d = %d' % (cost, pt, cc, base, mult,
                                                                                               base * mult))
            if b in hz_r8.DESTINIES and cats and 'MAPCATEGORY_EARTH' not in cats and cost is not None and cost > 0 \
                    and txt(tags.get('iHurryCostModifier')) != '10000':
                o('R8-B14', rn, t, 'space building without <iHurryCostModifier>10000')

    def building_merge(self, i):
        o = self.out
        t, tags = i['type'], i['tags']
        e = live_model().get(('BuildingInfo', t))
        if e is None:
            return          # unknown Type: the live validator reports it
        for tag, lines in (e.get('restate') or {}).items():
            if tag not in tags:
                o('R8-B12', self.rn(i), t, '<%s> is lost by this merge entry unless restated: the live building has %s'
                  % (tag, ' '.join(x.strip() for x in lines)))

    # ------------------------------------------------------------------ projects
    def projects(self):
        o = self.out
        R = self.R
        chains = collections.defaultdict(list)
        for i in self.mine('ProjectInfo'):
            t, tags, rn = i['type'], i['tags'], self.rn(i)
            for x in ('VictoryThresholds', 'VictoryMinThresholds'):
                if x in tags:
                    o('R8-V7', rn, t, '<%s> on a project: the shared starshipLaunched flag breaks every other '
                                      'victory of the team' % x)
            for el in i['el'].iter():
                if ln(el) == 'AnyoneProjectPrereq':
                    o('R8-P1', rn, t, '<AnyoneProjectPrereq> is not read; the tag is <AnyonePrereqProject>')
            if txt(tags.get('bSpaceship')) == '1':
                o('R8-P2', rn, t, '<bSpaceship>1')
            tp = txt(tags.get('TechPrereq'))
            if not tp or tp == 'NONE':
                o('R8-P3', rn, t, 'no <TechPrereq>')
            if 'PrereqProjects' in tags:
                for pp in kids(tags['PrereqProjects']):
                    pt = txt(pp.find('{*}ProjectType'))
                    n = ival(pp.find('{*}iNeeded'))
                    if not pt:
                        o('R8-P4', rn, t, 'a <PrereqProject> without <ProjectType>')
                    elif not self.known_type(pt) and not self.anywhere('ProjectInfo', pt):
                        o('R8-P4', rn, t, 'PrereqProject %s does not exist' % pt)
                    if n is None or n < 1:
                        o('R8-P4', rn, t, 'PrereqProject %s with iNeeded %s' % (pt, txt(pp.find('{*}iNeeded'))))
            if not cats_of(tags):
                o('R8-P5', rn, t, 'no <MapCategoryTypes>')
            eff = [x for x in ('iNukeInterception', 'iTechShare', 'iGlobalMaintenanceModifier',
                               'iDistanceMaintenanceModifier', 'iNumCitiesMaintenanceModifier',
                               'iConnectedCityMaintenanceModifier', 'EveryoneSpecialUnit', 'EveryoneSpecialBuilding',
                               'bAllowsNukes', 'BonusProductionModifiers', 'iWorldHappiness', 'iGlobalHappiness',
                               'iWorldHealth', 'iGlobalHealth', 'iWorldTradeRoutes', 'bTechShareWithHalfCivs',
                               'iInflationModifier', 'CommerceModifiers') if x in tags and
                   any(v not in ('0', 'NONE', '') for v in list_values(tags[x]) + [txt(tags[x])] if v is not None)]
            if not eff:
                o('R8-P6', rn, t, 'no effect tag with a value (the engine\'s list: ENDGAME 4b)')
            cost = ival(tags.get('iCost'))
            if tp and cost is not None and cost > 0:
                cc = self.plan[tp]['cost_col'] if tp in self.plan else (R['techs'].get(tp) or {}).get('cc')
                base = R['cost_base'].get(cc) if cc is not None else None
                if base and cost != base * 8:
                    o('R8-P7', rn, t, 'iCost %d; %s has cost_col %d -> %d x8 = %d' % (cost, tp, cc, base, base * 8))
            if i['batch'] in hz_r8.DESTINIES:
                chains[i['batch']].append(i)
        for b, lst in chains.items():
            pref = 'PROJECT_HZ_%s_' % b
            own = [i for i in lst if i['type'].startswith(pref)]
            rn = self.rn(lst[0])
            if len(own) != 3:
                o('R8-P8', rn, '', 'batch %s has %d projects named %s... (3 expected)' % (b, len(own), pref))
            for i in own:
                tags = i['tags']
                if txt(tags.get('iMaxTeamInstances')) != '1' and txt(tags.get('iMaxGlobalInstances')) != '1':
                    o('R8-P8', self.rn(i), i['type'], 'neither iMaxTeamInstances 1 nor iMaxGlobalInstances 1')
            needs = dict((i['type'], [txt(pp.find('{*}ProjectType')) for pp in kids(i['tags']['PrereqProjects'])]
                          if 'PrereqProjects' in i['tags'] else []) for i in own)
            roots_ = [x for x, n in needs.items() if not [y for y in n if y in needs]]
            if own and len(roots_) != 1:
                o('R8-P8', rn, '', 'the chain of batch %s is not one line: %d projects need no other of the chain (%s)'
                  % (b, len(roots_), ', '.join(roots_)))

    # ------------------------------------------------------------------ votes
    def votes(self):
        o = self.out
        sources = self.mine('VoteSourceInfo')
        creators = collections.defaultdict(list)
        for i in self.anywhere('BuildingInfo'):
            dv = txt(i['tags'].get('DiploVoteType'))
            if dv:
                creators[dv].append(i)
        for i in sources:
            t, tags, rn = i['type'], i['tags'], self.rn(i)
            if t != 'DIPLOVOTE_HZ_SOL_ASSEMBLY' or i['batch'] != 'DC':
                o('R8-VS1', rn, t, 'vote source %s in batch %s' % (t, i['batch']))
            if not creators.get(t):
                o('R8-VS2', rn, t, 'no building of the round has <DiploVoteType>%s' % t)
            for c in creators.get(t, []):
                if txt(c['tags'].get('bForceTeamVoteEligible')) != '1':
                    o('R8-VS4', rn, t, '%s lacks <bForceTeamVoteEligible>1' % c['type'])
            iv = ival(tags.get('iVoteInterval'))
            if not iv or iv <= 0:
                o('R8-VS3', rn, t, '<iVoteInterval> is %s' % txt(tags.get('iVoteInterval')))
        new_sources = set(i['type'] for i in self.anywhere('VoteSourceInfo'))
        live_sources = set(t for t in self.R['types'] if t.startswith('DIPLOVOTE_'))
        secretary = collections.Counter()
        votes = self.mine('VoteInfo')
        for i in votes:
            t, tags, rn = i['type'], i['tags'], self.rn(i)
            if txt(tags.get('bVictory')) == '1':
                o('R8-VO1', rn, t, '<bVictory>1')
            srcs = []
            if 'DiploVotes' in tags:
                for dv in kids(tags['DiploVotes']):
                    s = txt(dv.find('{*}DiploVoteType'))
                    if txt(dv.find('{*}bValid')) == '1':
                        srcs.append(s)
                    if s not in new_sources and s not in live_sources:
                        o('R8-VO2', rn, t, 'DiploVoteType %s is no vote source' % s)
            if not srcs:
                o('R8-VO2', rn, t, 'no <DiploVote> with <bValid>1')
            if txt(tags.get('bSecretaryGeneral')) == '1':
                for s in srcs:
                    secretary[s] += 1
            th = ival(tags.get('iPopulationThreshold'))
            if th is None or not 1 <= th <= 100:
                o('R8-VO4', rn, t, '<iPopulationThreshold> %s' % txt(tags.get('iPopulationThreshold')))
            if 'iMinVoters' not in tags:
                o('R8-VO4', rn, t, 'no <iMinVoters>')
            flags = [x for x in ('iTradeRoutes', 'bFreeTrade', 'bNoNukes', 'ForceCivics', 'bOpenBorders',
                                 'bDefensivePact', 'bForcePeace', 'bForceNoTrade', 'bForceWar', 'bAssignCity',
                                 'bSecretaryGeneral') if x in tags and (len(tags[x]) or txt(tags[x]) not in ('0', ''))]
            if not flags:
                o('R8-VO5', rn, t, 'no effect flag: the resolution would change nothing')
        if votes:
            named = set()
            for i in votes:
                if 'DiploVotes' in i['tags']:
                    named.update(txt(dv.find('{*}DiploVoteType')) for dv in kids(i['tags']['DiploVotes']))
            for s in sorted(x for x in named if x in new_sources):
                if not secretary.get(s):
                    o('R8-VO3', self.rn(votes[0]), s, 'no vote of this run is a bSecretaryGeneral vote of %s (the '
                                                      'building\'s owner would be secretary for ever)' % s)

    # ------------------------------------------------------------------ promotions
    def _ai_valued(self):
        """promotion tags AI_promotionValue reads (CvPlayerAI.cpp; getter names mapped to tags) - cached"""
        if 'aival' in _live:
            return _live['aival']
        src = os.path.join(hz_r8.HZ, 'engine', 'c2c', 'Sources', 'CvPlayerAI.cpp')
        getters = set()
        try:
            s = io.open(src, encoding='latin-1').read()
            a = s.find('CvPlayerAI::AI_promotionValue(')
            bnd = s.find('\nint CvPlayerAI::', a + 10)
            body = s[a:bnd if bnd > 0 else a + 200000]
            for g in re.findall(r'kPromotion\.(?:get|is)([A-Za-z0-9]+)\(', body):
                getters.add(g.lower())
            for g in re.findall(r'\.(?:get|is)([A-Za-z0-9]+)\(', body):
                getters.add(g.lower())
        except OSError:
            pass
        _live['aival'] = getters
        return getters

    @staticmethod
    def _ai_reads(tag, getters):
        """a tag counts as AI-valued when a getter read in AI_promotionValue is its stem, or starts with it, or the stem
        starts with the getter (iCityAttack -> getCityAttackPercent; UnitCombatMods -> getUnitCombatModifierPercent)"""
        stem = re.sub(r'^(i|b|f)(?=[A-Z])', '', tag).lower()
        cands = set([stem, stem.rstrip('s'), stem.replace('changes', 'change'), stem.replace('mods', 'modifier')])
        for g in getters:
            for c in cands:
                if len(c) >= 5 and (g == c or g.startswith(c) or (len(g) >= 6 and c.startswith(g))):
                    return True
        return False

    def promotions(self):
        o = self.out
        lines_new = dict((i['type'], i) for i in self.anywhere('PromotionLineInfo') if not i['merge'])
        live_lines = live_by_type('PromotionLineInfo')
        ai = self._ai_valued()
        by_line = collections.defaultdict(list)
        for i in self.anywhere('PromotionInfo'):
            pl = txt(i['tags'].get('PromotionLine'))
            if pl:
                by_line[pl].append(i)
        mine = self.mine('PromotionInfo')
        for i in mine:
            t, tags, rn = i['type'], i['tags'], self.rn(i)
            if i['merge'] or t in self.R.get('types_live', ()):
                o('R8-N1', rn, t, 'an entry for a live promotion (not planned in round 8)', level=W)
                continue
            for x in ('Description', 'Button'):
                if x not in tags:
                    o('R8-N1', rn, t, '<%s> missing' % x)
            if 'Sound' not in tags:
                o('R8-N1', rn, t, '<Sound> missing (live promotions use AS2D_IF_LEVELUP)', level=W)
            pl = txt(tags.get('PromotionLine'))
            line = lines_new.get(pl)
            line_el = line['el'] if line else live_lines.get(pl)
            qual = list_values(tags.get('UnitCombats'), 'UnitCombatType')
            if line_el is not None:
                for c in line_el:
                    if ln(c) == 'UnitCombatPrereqTypes':
                        qual += list_values(c)
            if not qual:
                o('R8-N2', rn, t, 'no qualifying unit combat (neither <UnitCombats> nor line %s\'s '
                                  '<UnitCombatPrereqTypes>): no unit can ever have it' % (pl or '-'))
            if line_el is not None:
                opts_line = []
                for c in line_el:
                    if ln(c) == 'OnGameOptions':
                        opts_line = list_values(c)
                mine_opts = list_values(tags.get('OnGameOptions'))
                miss = [x for x in opts_line if x not in mine_opts]
                if miss:
                    o('R8-N5', rn, t, 'line %s has OnGameOptions %s which this rank does not repeat' % (pl, ', '.join(miss)))
            effects = [x for x in tags if x not in ('Type', 'Description', 'Help', 'Sound', 'Button', 'PromotionLine',
                                                     'iLinePriority', 'TechPrereq', 'PromotionPrereq',
                                                     'PromotionPrereqOr1', 'PromotionPrereqOr2', 'UnitCombats',
                                                     'NotOnUnitCombatTypes', 'OnGameOptions', 'NotOnGameOptions',
                                                     'MapCategoryTypes', 'MinEraType', 'MaxEraType', 'ObsoleteTech',
                                                     'iLevelPrereq', 'NotOnDomainTypes', 'bStatus', 'Civilopedia',
                                                     'AIWeightbyUnitCombatTypes')]
            known = [x for x in effects if self._ai_reads(x, ai)]
            if ai and not known and 'AIWeightbyUnitCombatTypes' not in tags:
                o('R8-N6', rn, t, 'none of its effects (%s) is read by AI_promotionValue and no '
                                  '<AIWeightbyUnitCombatTypes>: the AI never picks it' % (', '.join(effects) or 'none'))
        # line ranks
        for pl, lst in by_line.items():
            if pl not in lines_new and not any(os.path.normcase(os.path.abspath(i['file'])) in self.run_abs for i in lst):
                continue
            ranks = collections.defaultdict(list)
            for i in lst:
                p = ival(i['tags'].get('iLinePriority'))
                ranks[p].append(i)
            ps = sorted(p for p in ranks if p is not None)
            first = lst[0]
            if ps and ps != list(range(1, len(ps) + 1)):
                o('R8-N3', self.rn(first), pl, 'iLinePriority values %s (1..%d without gaps expected)' % (ps, len(ps)))
            for p in ps:
                if p <= 1:
                    continue
                prev = set(x['type'] for x in ranks.get(p - 1, []))
                for i in ranks[p]:
                    pre = [txt(i['tags'].get(x)) for x in ('PromotionPrereq', 'PromotionPrereqOr1', 'PromotionPrereqOr2')]
                    if prev and not prev.intersection(pre):
                        o('R8-N4', self.rn(i), i['type'], 'rank %d of %s names no rank %d (%s) as prerequisite'
                          % (p, pl, p - 1, ', '.join(sorted(prev))))
        for i in self.mine('PromotionLineInfo'):
            t, tags, rn = i['type'], i['tags'], self.rn(i)
            for x in ('Description', 'Button'):
                if x not in tags:
                    o('R8-NL1', rn, t, '<%s> missing' % x)
            if not list_values(tags.get('UnitCombatPrereqTypes')):
                o('R8-NL2', rn, t, 'no <UnitCombatPrereqTypes>: only the ranks\' own UnitCombats qualify')
            if not by_line.get(t):
                o('R8-NL2', rn, t, 'no promotion of the round belongs to this line')
        for i in self.mine('UnitCombatInfo'):
            for x in ('Description', 'Button'):
                if x not in i['tags']:
                    o('R8-NC1', self.rn(i), i['type'], '<%s> missing' % x)
        # traditions, when NT is validated
        nt = [i for i in mine if i['batch'] == 'NT']
        if nt:
            have = set(i['type'] for i in self.anywhere('PromotionInfo'))
            miss = ['PROMOTION_HZ_TRADITION_' + w for w in hz_r8.THREAD_WORDS if 'PROMOTION_HZ_TRADITION_' + w not in have]
            if miss:
                o('R8-N7', self.rn(nt[0]), '', '%d tradition promotions missing: %s' % (len(miss), ', '.join(miss)))

    # ------------------------------------------------------------------ religions
    def _tga(self, kind, live_max):
        """{Type: tga} over live + staged, and the problems"""
        live = {}
        for t, el in live_by_type(kind).items():
            v = ival(el.find('{*}iTGAIndex'))
            live[t] = v
        staged = {}
        for i in self.anywhere(kind):
            if i['merge'] or i['type'] in live:
                continue
            staged[i['type']] = (ival(i['tags'].get('iTGAIndex')), i)
        return live, staged

    def faith(self):
        o = self.out
        live, staged = self._tga('ReligionInfo', 28)
        self._tga_rules('ReligionInfo', live, staged, 'R8-F1')
        # techs used by religions
        by_tech = collections.defaultdict(list)
        for t, (v, i) in staged.items():
            by_tech[txt(i['tags'].get('TechPrereq'))].append(t)
        live_rel_techs = set(txt(el.find('{*}TechPrereq')) for el in live_by_type('ReligionInfo').values())
        units = self.anywhere('UnitInfo')
        merges_prophet = [i for i in self.anywhere('UnitInfo', 'UNIT_PROPHET') if i['merge']]
        prophet_buildings = set(v for i in merges_prophet for v in list_values(i['tags'].get('Buildings')))
        for i in self.mine('ReligionInfo'):
            t, tags, rn = i['type'], i['tags'], self.rn(i)
            if i['merge'] or t in live:
                o('R8-F8', rn, t, 'an entry for a live religion')
                continue
            nm = (self.name(i) or '').lower()
            for word, tga in hz_r8.RELIGION_TGA:
                if word in nm or word in t.lower():
                    if ival(tags.get('iTGAIndex')) != tga:
                        o('R8-F2', rn, t, 'iTGAIndex %s; the guide gives %d' % (txt(tags.get('iTGAIndex')), tga))
                    break
            tp = txt(tags.get('TechPrereq'))
            if not tp or tp == 'NONE':
                o('R8-F3', rn, t, 'no <TechPrereq> (the founding technology)')
            else:
                rec = self.R['techs'].get(tp) or {}
                if tp in self.R['techs'] and not rec.get('r8') and not rec.get('plan'):
                    o('R8-F3', rn, t, 'TechPrereq %s is a live technology: known in the player\'s game, the religion '
                                      'would never be founded there' % tp)
                elif tp in self.proposed:
                    o('R8-F3', rn, t, 'TechPrereq %s is proposed in %s and not in the plan yet (the architect places '
                                      'it)' % (tp, self.proposed[tp]['source']), level=W)
                elif tp not in self.plan:
                    o('R8-F3', rn, t, 'TechPrereq %s is not a technology of the round-8 plan' % tp, level=W)
                if len(by_tech.get(tp, [])) > 1 or tp in live_rel_techs:
                    o('R8-F3', rn, t, 'TechPrereq %s founds more than one religion' % tp)
            for blk in ('GlobalReligionCommerces', 'HolyCityCommerces', 'StateReligionCommerces'):
                if blk in tags:
                    n = len(kids(tags[blk]))
                    if n and not 3 <= n <= 4:
                        o('R8-F4', rn, t, '<%s> has %d entries' % (blk, n))
            miss = [u for u in units if not u['merge'] and t in list_values(u['tags'].get('ReligionSpreads'), 'ReligionType')
                    and txt(u['tags'].get('DefaultUnitAI')) == 'UNITAI_MISSIONARY']
            if not miss:
                o('R8-F5', rn, t, 'no staged unit spreads it with DefaultUnitAI UNITAI_MISSIONARY')
            shrines = [b for b in self.anywhere('BuildingInfo') if txt(b['tags'].get('ReligionType')) == t and
                       ('GlobalReligionCommerce' in b['tags'] or 'GlobalReligionCommerces' in b['tags'])]
            if not shrines:
                o('R8-F6', rn, t, 'no shrine (a building with ReligionType %s and GlobalReligionCommerce)' % t)
            elif not [b for b in shrines if b['type'] in prophet_buildings]:
                o('R8-F6', rn, t, 'shrine %s is not in a UNIT_PROPHET merge entry\'s <Buildings>: no Great Prophet can '
                                  'build it' % ', '.join(b['type'] for b in shrines))
            btn = txt(tags.get('Button'))
            if btn and not btn.lower().replace('\\', '/').startswith(GENERATED_ART) and btn.lower().endswith('.dds'):
                twin = btn[:-4] + '_D.dds'
                import hz_validate as HV
                if not HV.art_exists(self.R, twin):
                    o('R8-F7', rn, t, 'no %s' % twin)

    def _tga_rules(self, kind, live, staged, rid):
        o = self.out
        lv = [v for v in live.values() if v is not None]
        live_max = max(lv) if lv else -1
        used = collections.defaultdict(list)
        for t, v in live.items():
            used[v].append(t)
        for t, (v, i) in staged.items():
            used[v].append(t)
        mine = set(i['type'] for i in self.mine(kind))
        vals = sorted(v for v, _i in staged.values() if v is not None)
        for t, (v, i) in sorted(staged.items()):
            if t not in mine:
                continue
            rn = self.rn(i)
            if v is None:
                o(rid, rn, t, 'no <iTGAIndex>: the entry sorts to the front and is erased with the fillers on the first '
                              'game reset (RemoveTGAFiller)')
                continue
            if len(used[v]) > 1:
                o(rid, rn, t, 'iTGAIndex %d also used by %s' % (v, ', '.join(x for x in used[v] if x != t)))
            if v > 49:
                o(rid, rn, t, 'iTGAIndex %d > 49 (hard cap 50: crash at start)' % v)
            if v <= live_max:
                o(rid, rn, t, 'iTGAIndex %d is not after the live maximum %d' % (v, live_max))
        if vals:
            want = list(range(live_max + 1, live_max + 1 + len(set(vals))))
            if sorted(set(vals)) != want:
                first = [i for _t, (_v, i) in staged.items() if i['type'] in mine]
                if first:
                    o(rid, self.rn(first[0]), '', 'TGA indices of the round %s are not contiguous from %d (%s expected)'
                      % (sorted(set(vals)), live_max + 1, want))

    # ------------------------------------------------------------------ corporations
    def corporations(self):
        o = self.out
        live, staged = self._tga('CorporationInfo', 22)
        self._tga_rules('CorporationInfo', live, staged, 'R8-F1')
        live_bonus = {}
        for t, el in live_by_type('CorporationInfo').items():
            for c in el:
                if ln(c) == 'PrereqBonuses':
                    live_bonus[t] = set(list_values(c))
        new_bonus = dict((t, set(list_values(i['tags'].get('PrereqBonuses')))) for t, (v, i) in staged.items())
        hq = collections.defaultdict(list)
        for b in self.anywhere('BuildingInfo'):
            fc = txt(b['tags'].get('FoundsCorporation'))
            if fc:
                hq[fc].append(b)
        unit_buildings = set()
        for u in self.anywhere('UnitInfo'):
            unit_buildings.update(list_values(u['tags'].get('Buildings')))
        for i in self.mine('CorporationInfo'):
            t, tags, rn = i['type'], i['tags'], self.rn(i)
            if i['merge'] or t in live:
                o('R8-F8', rn, t, 'an entry for a live corporation')
                continue
            mine = new_bonus.get(t, set())
            for lt, bs in sorted(live_bonus.items()):
                sh = mine & bs
                if sh:
                    o('R8-FC1', rn, t, 'shares %s with the live %s: the two cannot coexist in a city' % (
                        ', '.join(sorted(sh)), lt))
            for nt_, bs in sorted(new_bonus.items()):
                if nt_ != t and mine & bs:
                    o('R8-FC2', rn, t, 'shares %s with %s' % (', '.join(sorted(mine & bs)), nt_))
            for blk in ('HeadquarterCommerces', 'CommercesProduced'):
                if blk in tags and len(kids(tags[blk])) > 4:
                    o('R8-F4', rn, t, '<%s> has %d entries' % (blk, len(kids(tags[blk]))))
            if 'YieldsProduced' in tags and len(kids(tags['YieldsProduced'])) > 3:
                o('R8-F4', rn, t, '<YieldsProduced> has %d entries' % len(kids(tags['YieldsProduced'])))
            hs = hq.get(t, [])
            if not hs:
                o('R8-FC3', rn, t, 'no building with <FoundsCorporation>%s' % t)
            else:
                tp = txt(tags.get('TechPrereq'))
                ok = [h for h in hs if h['type'] in unit_buildings or (ival(h['tags'].get('iCost')) or 0) > 0] or \
                    (tp and tp != 'NONE')
                if not ok:
                    o('R8-FC3', rn, t, 'HQ %s is unreachable: no unit merge <Buildings> lists it, it has no iCost and the '
                                       'corporation no TechPrereq' % hs[0]['type'])
            ex = [u for u in self.anywhere('UnitInfo') if t in list_values(u['tags'].get('CorporationSpreads'),
                                                                           'CorporationType')]
            if not ex:
                o('R8-FC4', rn, t, 'no executive (a unit with CorporationSpreads %s)' % t)

    # ------------------------------------------------------------------ specialists
    def specialists(self):
        o = self.out
        if 'gp' not in _live:
            try:
                import hz_validate_r7 as V7
                _live['gp'] = set(V7.gp_units())
            except Exception:
                _live['gp'] = None
        gp = _live['gp']
        slots = collections.Counter()
        for b in self.anywhere('BuildingInfo'):
            for blk in ('SpecialistCounts', 'FreeSpecialistCounts'):
                for s in list_values(b['tags'].get(blk), 'SpecialistType'):
                    slots[s] += 1
        for i in self.mine('SpecialistInfo'):
            t, tags, rn = i['type'], i['tags'], self.rn(i)
            if i['merge'] or t in self.R.get('types_live', ()):
                o('R8-YS1', rn, t, 'an entry for a live specialist')
                continue
            if t not in hz_r8.SPECIALIST_OWNERS or i['batch'] != 'YS':
                o('R8-YS1', rn, t, 'specialist %s in batch %s' % (t, i['batch']))
            for x in ('Description', 'Civilopedia', 'Texture', 'Button'):
                if x not in tags:
                    o('R8-YS2', rn, t, '<%s> missing' % x)
            if 'Yields' in tags and len(kids(tags['Yields'])) > 3:
                o('R8-YS2', rn, t, '<Yields> has %d entries' % len(kids(tags['Yields'])))
            if 'Commerces' in tags and len(kids(tags['Commerces'])) > 4:
                o('R8-YS2', rn, t, '<Commerces> has %d entries' % len(kids(tags['Commerces'])))
            g = txt(tags.get('GreatPeopleUnitType'))
            if g and gp is not None and g not in gp:
                o('R8-YS3', rn, t, 'GreatPeopleUnitType %s is not a live great person unit' % g)
            if 'PropertyManipulators' in tags:
                o('R8-YS4', rn, t, 'PropertyManipulators on a specialist%s' % (
                    ' (the guide wants the Warden to add Preparedness: keep the amount small)'
                    if t == 'SPECIALIST_HZ_WARDEN' else ''))
            if not slots.get(t):
                o('R8-YS5', rn, t, 'no building of the round gives it SpecialistCounts / FreeSpecialistCounts yet')

    # ------------------------------------------------------------------ properties
    def properties(self):
        o = self.out
        live = live_by_type('PropertyInfo')
        for i in self.mine('PropertyInfo'):
            t, tags, rn = i['type'], i['tags'], self.rn(i)
            if t in live:
                self.property_merge(i, live[t])
                continue
            if t != hz_r8.PREPAREDNESS or i['batch'] != 'YP':
                o('R8-YP1', rn, t, 'new property %s in batch %s' % (t, i['batch']))
            if txt(tags.get('bSourceDrain')) != '1':
                o('R8-YP2', rn, t, '<bSourceDrain> is %s' % (txt(tags.get('bSourceDrain')) or 'missing'))
            pm = tags.get('PropertyManipulators')
            if pm is not None:
                for c in kids(pm):
                    n = ln(c)
                    if 'Propagator' in n:
                        o('R8-YP4', rn, t, '<%s> in PropertyManipulators' % n)
                    if c.find('{*}GameObjectType') is None and c.find('GameObjectType') is None:
                        o('R8-YP3', rn, t, '<%s> without <GameObjectType>: it runs on every game object incl. plots' % n)
            for n in tags:
                if 'Propagator' in n:
                    o('R8-YP4', rn, t, '<%s>' % n)
            fb = ival(tags.get('FontButtonIndex'))
            if fb is None:
                o('R8-YP5', rn, t, 'no <FontButtonIndex>')
            elif fb in (0, 1, 2, 3, 4, 12, 14) or fb > 24:
                o('R8-YP5', rn, t, 'FontButtonIndex %d is a live property\'s cell or beyond row 12 (free: 5-11, 13, 15, '
                                   '16-24)' % fb, level=W)
            for x in ('iAIWeight', 'AIScaleType', 'iOperationalRangeMin', 'iOperationalRangeMax', 'ValueDisplayText',
                      'ChangeDisplayText', 'ChangeAllCitiesDisplayText', 'PrereqMinDisplayText', 'PrereqMaxDisplayText'):
                if x not in tags:
                    o('R8-YP6', rn, t, '<%s> missing' % x)
            rows = kids(tags['PropertyBuildings']) if 'PropertyBuildings' in tags else []
            neg = pos = 0
            for r in rows:
                bt = txt(r.find('{*}BuildingType'))
                mn, mx = ival(r.find('{*}iMinValue')), ival(r.find('{*}iMaxValue'))
                if mx is not None and mx <= 0:
                    neg += 1
                elif mn is not None and mn > 0:
                    pos += 1
                bi = self.anywhere('BuildingInfo', bt)
                if not bi and not self.known_type(bt):
                    o('R8-YP8', rn, t, 'threshold building %s does not exist' % bt)
                for b in bi:
                    if (ival(b['tags'].get('iCost')) or 0) > 0:
                        o('R8-YP8', self.rn(b), bt, 'threshold building of %s with <iCost>%s' % (t, txt(b['tags']['iCost'])))
            if t == hz_r8.PREPAREDNESS and (len(rows) != 7 or neg != 2 or pos != 5):
                o('R8-YP7', rn, t, '%d level buildings (%d below zero, %d above)' % (len(rows), neg, pos))

    def property_merge(self, i, live_el):
        o = self.out
        t, tags, rn = i['type'], i['tags'], self.rn(i)
        for x in tags:
            if x not in ('Type', 'PropertyBuildings'):
                o('R8-YPM', rn, t, '<%s> in a merge entry for a live property%s' % (
                    x, ' - copyNonDefaults APPENDS the live manipulators: they would run twice'
                    if x == 'PropertyManipulators' else ''))
        if 'PropertyBuildings' not in tags:
            return
        mine = set()
        for r in kids(tags['PropertyBuildings']):
            mine.add((txt(r.find('{*}BuildingType')), txt(r.find('{*}iMinValue')), txt(r.find('{*}iMaxValue'))))
        missing = []
        for c in live_el:
            if ln(c) != 'PropertyBuildings':
                continue
            for r in kids(c):
                key = (txt(r.find('{*}BuildingType')), txt(r.find('{*}iMinValue')), txt(r.find('{*}iMaxValue')))
                if key not in mine:
                    missing.append(key)
        if missing:
            o('R8-YPM', rn, t, '%d live PropertyBuildings rows are not restated verbatim (a non-empty list REPLACES the '
                               'live one): %s%s' % (len(missing), ', '.join('%s %s..%s' % k for k in missing[:4]),
                                                    ' ...' if len(missing) > 4 else ''))

    # ------------------------------------------------------------------ espionage
    def espionage(self):
        o = self.out
        base = live_by_type('EspionageMissionInfo').get('ESPIONAGEMISSION_DESTROY_PRODUCTION')
        fields = [ln(c) for c in base] if base is not None else []
        costs = [ival(el.find('{*}iCost')) for el in live_by_type('EspionageMissionInfo').values()]
        costs = [c for c in costs if c is not None and c > 0]
        lo, hi = (min(costs), max(costs)) if costs else (None, None)
        effect = re.compile(r'^(i(Destroy|Buy|Steal|CityInsert|CityPoison|CityUnhappiness|CityRevolt|SwitchCivic|'
                            r'SwitchReligion|PlayerAnarchy|Counterespionage|WarWeariness|SabatogeResearch|Remove)\w*|'
                            r'b(Nuke|Revolt|DisablePower|InvestigateCity|SeeDemographics|NoActiveMissions|SeeResearch|'
                            r'DestroyImprovement)|iVisibilityLevel)$')
        for i in self.mine('EspionageMissionInfo'):
            t, tags, rn = i['type'], i['tags'], self.rn(i)
            eff = [x for x in tags if effect.match(x) and txt(tags[x]) not in ('0', '', None)]
            if not eff:
                o('R8-YE1', rn, t, 'no effect field with a value: the mission would do nothing')
            miss = [f for f in fields if f not in tags]
            if miss:
                o('R8-YE2', rn, t, 'fields of the live template missing: %s' % ', '.join(miss))
            c = ival(tags.get('iCost'))
            if c is not None and lo is not None and not lo <= c <= hi:
                o('R8-YE2', rn, t, 'iCost %d outside the live range %d-%d' % (c, lo, hi))

    # ------------------------------------------------------------------ world
    def world_kinds(self):
        o = self.out
        builds = self.anywhere('BuildInfo')
        imp_built = set(txt(b['tags'].get('ImprovementType')) for b in builds)
        route_built = set(txt(b['tags'].get('RouteType')) for b in builds)
        unit_builds = set()
        for u in self.anywhere('UnitInfo'):
            unit_builds.update(list_values(u['tags'].get('Builds')))
        live_imp = live_by_type('ImprovementInfo') if self.mine('ImprovementInfo') else {}
        for i in self.mine('ImprovementInfo'):
            t, tags, rn = i['type'], i['tags'], self.rn(i)
            if t in live_imp or i['merge']:
                live_el = live_imp.get(t)
                for x in tags:
                    if x not in ('Type', 'TerrainMakesValids', 'FeatureMakesValids', 'BonusTypeStructs',
                                 'PropertyManipulators'):
                        o('R8-W2', rn, t, '<%s> in a merge entry for a live improvement' % x)
                if live_el is not None:
                    lpm = [c for c in live_el if ln(c) == 'PropertyManipulators']
                    if lpm and 'PropertyManipulators' not in tags:
                        o('R8-W2', rn, t, 'the live improvement has PropertyManipulators: an improvement merge DROPS them '
                                          'unless restated verbatim')
                    elif lpm and etree.tostring(lpm[0], method='c14n') != etree.tostring(tags['PropertyManipulators'],
                                                                                        method='c14n'):
                        a = re.sub(r'\s+', '', etree.tostring(lpm[0], encoding='unicode'))
                        bb = re.sub(r'\s+', '', etree.tostring(tags['PropertyManipulators'], encoding='unicode'))
                        a = re.sub(r'xmlns="[^"]*"', '', a)
                        bb = re.sub(r'xmlns="[^"]*"', '', bb)
                        if a != bb:
                            o('R8-W2', rn, t, 'PropertyManipulators differ from the live block (restate it verbatim)')
                    elif not lpm and 'PropertyManipulators' in tags:
                        o('R8-W2', rn, t, 'PropertyManipulators in the merge entry, but the live improvement has none')
                continue
            if t not in imp_built:
                o('R8-W1', rn, t, 'no build has <ImprovementType>%s' % t)
        for i in self.mine('BuildInfo'):
            t, tags, rn = i['type'], i['tags'], self.rn(i)
            if i['merge']:
                continue
            tm = ival(tags.get('iTime'))
            if tm is None or tm >= 10000:
                o('R8-W3', rn, t, '<iTime> is %s' % txt(tags.get('iTime')))
            if t not in unit_builds:
                o('R8-W4', rn, t, 'no unit of the round (staged unit or unit merge entry) lists it in <Builds>')
        live_routes = dict((t, ival(el.find('{*}iValue'))) for t, el in live_by_type('RouteInfo').items()) \
            if self.mine('RouteInfo') else {}
        for i in self.mine('RouteInfo'):
            t, tags, rn = i['type'], i['tags'], self.rn(i)
            if t not in route_built:
                o('R8-W5', rn, t, 'no build has <RouteType>%s' % t)
            v = ival(tags.get('iValue'))
            same = [x for x, lv in live_routes.items() if lv == v]
            if same:
                o('R8-W6', rn, t, 'iValue %s equals %s' % (v, ', '.join(same)))
        for i in self.mine('FeatureInfo'):
            t, tags, rn = i['type'], i['tags'], self.rn(i)
            if '_PLATY_' in t:
                continue            # natural wonders: the live validator's round-6 rules
            if not t.startswith('FEATURE_HZ_'):
                o('R8-W7', rn, t, 'Type must be FEATURE_HZ_<NAME> (FEATURE_PLATY_HZ_NW_ only for natural wonders)')
            if txt(tags.get('iAppearance')) != '-1':
                o('R8-W7', rn, t, '<iAppearance> is %s; -1 required (map generation and start sweetening would plant '
                                  'it)' % (txt(tags.get('iAppearance')) or 'missing'))
            if txt(tags.get('bCanGrowAnywhere')) == '1':
                o('R8-W7', rn, t, '<bCanGrowAnywhere>1 (it would seed itself everywhere)')
        for i in self.mine('SpawnInfo'):
            t, tags, rn = i['type'], i['tags'], self.rn(i)
            u = txt(tags.get('UnitType'))
            us = self.anywhere('UnitInfo', u)
            if not u:
                o('R8-W8', rn, t, 'no <UnitType>')
            elif us and not [x for x in us if cats_of(x['tags'])]:
                o('R8-W8', rn, t, 'unit %s has no MapCategoryTypes (it would spawn on any body)' % u)
            if 'PlayerType' not in tags:
                o('R8-W8', rn, t, 'no <PlayerType>')
        for i in self.mine('TerrainInfo'):
            if i['type'] not in self.R.get('types_live', ()):
                o('R8-W9', self.rn(i), i['type'], 'a new terrain: a save holding it is refused once the files are gone')

    # ------------------------------------------------------------------ units
    def units(self):
        o = self.out
        cl = hz_r8.load_cost_levels()
        human_only = ('UNITAI_MERCHANT', 'UNITAI_ENGINEER', 'UNITAI_GENERAL', 'UNITAI_PROPHET', 'UNITAI_ARTIST',
                      'UNITAI_SCIENTIST', 'UNITAI_SPY', 'UNITAI_GREAT_HUNTER', 'UNITAI_GREAT_ADMIRAL')
        space = ('MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN', 'MAPCATEGORY_VENUSIAN',
                 'MAPCATEGORY_SOLAR_SYSTEM', 'MAPCATEGORY_JOVIAN', 'MAPCATEGORY_TITANIC')
        for i in self.mine('UnitInfo'):
            t, tags, rn = i['type'], i['tags'], self.rn(i)
            if i['merge']:
                if txt(tags.get('FormationType')) != 'FORMATION_TYPE_DEFAULT' and 'FormationType' not in tags:
                    o('R8-U3', rn, t, 'no <FormationType>FORMATION_TYPE_DEFAULT</FormationType>: the merge loses the '
                                      'unit\'s formation')
                e = live_model().get(('UnitInfo', t))
                for tag, lines in ((e or {}).get('restate') or {}).items():
                    if tag == 'FormationType':
                        continue
                    if tag not in tags:
                        o('R8-U3', rn, t, '<%s> is lost by this merge entry unless restated: the live unit has %s'
                          % (tag, ' '.join(x.strip() for x in lines)))
                continue
            cats = cats_of(tags)
            if not cats:
                o('R8-U1', rn, t, 'no <MapCategoryTypes>: trainable on every body (an Earth unit on Mars)')
            off = [c for c in cats if c in OFF_MAP]
            if off:
                o('R8-U2', rn, t, 'MapCategoryTypes %s (not on the Sol map)' % ', '.join(off))
            if 'FormationType' not in tags:
                o('R8-U7', rn, t, 'no <FormationType>')
            ais = list_values(tags.get('UnitAIs'))
            dai = txt(tags.get('DefaultUnitAI'))
            if not ais:
                o('R8-U4', rn, t, 'no <UnitAIs>: the AI never trains it')
            elif all(a in human_only for a in ais + ([dai] if dai else [])):
                o('R8-U4', rn, t, 'only roles the AI never trains (%s): human-only - say so in the notes'
                  % ', '.join(sorted(set(ais))))
            if cats and all(c in space for c in cats) and not list_values(tags.get('SubCombatTypes')) and \
                    txt(tags.get('Combat')) not in (None, 'NONE') and (ival(tags.get('iCombat')) or 0) > 0:
                o('R8-U5', rn, t, 'a space combat unit without <SubCombatTypes>')
            pt = txt(tags.get('PrereqTech'))
            cost = ival(tags.get('iCost'))
            if pt and cost and cost > 0:
                cc = self.plan[pt]['cost_col'] if pt in self.plan else (self.R['techs'].get(pt) or {}).get('cc')
                # the live unit costs of the column and its three neighbours on each side (late columns hold few units)
                rng = [] if cc is None else [cl[c] for c in range(cc - 3, cc + 4) if c in cl]
                lows = [x['min_unit'] for x in rng if x.get('min_unit')]
                highs = [x['max_unit'] for x in rng if x.get('max_unit')]
                if lows and highs:
                    lo, hi = min(lows), max(highs)
                    if not lo / 1.5 <= cost <= hi * 1.5:
                        o('R8-U6', rn, t, 'iCost %d; the live units of cost_col %d-%d cost %d-%d' % (
                            cost, cc - 3, cc + 3, lo, hi))

    # ------------------------------------------------------------------ names (G7, G8)
    def names(self):
        o = self.out
        try:
            sys.path.insert(0, os.path.join(hz_r8.R8, 'research', 'coordinator'))
            import names_r8 as N
        except Exception as e:
            self.notes.append('name index not available: %s' % e)
            return
        if 'names' not in _live:
            ix = N.Index()
            N.load_live(ix)
            N.load_plan(ix)
            _live['names'] = ix
        ix = _live['names']
        mine_batches = set(i['batch'] for k in hz_r8.KINDS8 for i in self.mine(k))
        # other round-8 staged batches (not this run's)
        if ('names_staged', tuple(sorted(mine_batches))) not in _live:
            ix2 = N.Index()
            for b in hz_r8.R8_BATCHES:
                if b in mine_batches or not os.path.isdir(os.path.join(hz_r8.STAGING, b)):
                    continue
                entries, texts, _u = N.staged_batch(b)
                N.add_batch(ix2, b, entries, texts)
            _live[('names_staged', tuple(sorted(mine_batches)))] = ix2
        ix2 = _live[('names_staged', tuple(sorted(mine_batches)))]
        for kind in hz_r8.KINDS8:
            if kind in ('EventInfo', 'EventTriggerInfo'):
                continue
            for i in self.mine(kind):
                if i['merge'] or i['type'] in self.R.get('types_live', ()):
                    continue
                nm = self.name(i)
                if not nm:
                    continue
                k = N.keyof(nm)
                if not k:
                    continue
                t = i['type']
                dkey = txt(i['tags'].get('Description'))
                planned_same = any(ix.recs[j][4] == 'plan' and ix.recs[j][0] == k for j in ix.by_type.get(t, ()))
                hits = []
                for j in ix.by_key.get(k, ()):
                    r = ix.recs[j]
                    if r[3] == t or dkey == 'TXT_KEY_' + (r[3] or ''):
                        continue            # itself, or the very text it names (a religion uses its tech's keys)
                    if r[4] == 'live' and '_HZ_' not in (r[3] or '') and 'Horizons' not in (r[5] or ''):
                        continue        # the mod's own names: the live validator reports them
                    hits.append(r)
                for j in ix2.by_key.get(k, ()):
                    r = ix2.recs[j]
                    if r[3] != t and dkey != 'TXT_KEY_' + (r[3] or ''):
                        hits.append(r)
                for r in hits[:4]:
                    if planned_same:
                        self.notes.append('%s "%s" (fixed by the plan) is also %s %s (%s) - for the coordinator'
                                          % (t, nm, r[2], r[3], r[4]))
                        continue
                    o('R8-G7', self.rn(i), t, 'name "%s" is also %s %s "%s" (%s %s)' % (nm, r[2], r[3], r[1], r[4], r[5]))


NOTES_MD = r'''
## Commands

    python HZ\tools\validate_r8.py HZ\staging\<B> [--no-weave]     one batch (about 20 s; the old command
                                                     content\r8\tools_wip\validate_r8.py forwards here)
    python HZ\tools\validate_all_r8.py                                    every staged round-8 batch ->
                                                     content\r8\tools_wip\VALIDATE_ALL_R8.md
    python HZ\tools\validate_r8.py --rules | --rules-md            this table
    python HZ\content\r8\research\coordinator\names_r8.py "Name" | TYPE | TYPE="Name" | --batch <B> [--mine <B>]
    python HZ\tools\r8_selftest.py [--good | --case <text>]        the proof (fixtures\)
    python HZ\tools\hz_r8.py status                               plan, civics plan, staged batches
    python HZ\tools\rehome_check_r8.py TYPE TECH_HZ_X | --table <tsv> | --all
                                                     re-home verdicts with the round-8 plan (--all -> rehome_all_r8.tsv)

Also accepted for round-8 files (coordinator's decisions of 2026-11-15): hooks defined in
`staging\DA\Python\wrappers_DA.py`; the prefix `UNIT_SUBDUED_HZ_` (batch WA: live Python finds subdued animals by it);
`TechPrereq TECH_DUMMY` on `PROMOTION_HZ_TRADITION_*` only (R8-N8); round 7's installed categories (Justice, Foreign
Affairs) are LIVE categories for round-8 civics; no splash WARN for culture wonders and headquarters (none live).

## How it runs

`validate_r8.py` imports the live validator (`HZ\tools\hz_validate.py`, `hz_validate_r7.py`, `hz_r7.py`) read-only and
runs its `main()` in the same process. Nothing under `HZ\tools` is changed; every addition is a patch in
`validate_r8.py`:

* **kinds**: the file roots of `hz_r8.KINDS8` (from the DLL's `LoadGlobalClassInfo` calls) are added to the live
  validator's suffix table; new kinds get a tag corpus from the live files (core + switched-on modules, file name cut at
  the last `_civ4`), so a misspelt tag is still an error; tags the DLL reads but live entries use fewer than twice are
  accepted per kind with their source (`_ENGINE_OK8`: CvVictoryInfo::read, CvVoteSourceInfo::read, CvProjectInfo::read,
  CvVoteInfo::read, the facts files' templates);
* **references**: round-8 technologies (plan rows of round 8, else the draft; plus technologies a batch proposes in its
  own `techs_<B>.tsv` - FA / FB founding technologies - with a WARN until the plan holds them) are known technologies
  with era and cost column; the fixed Types of guide 1.3 / 5.2 count as staged by their owner batch, so references to
  them are no errors (but a civic naming one is - civic trap 5); enum strings the DLL defines for property XML
  (`CvEnums.h` AISCALE_, GAMEOBJECT_, RELATION_, ATTRIBUTE_, PROPERTYSOURCE_ / _INTERACTION_ / _PROPAGATOR_) are known;
* **civics** of VP / VA / VB: the round-7 civic rules run against `CIVICS_PLAN_R8.tsv` with VP's option
  `CIVICOPTION_HZ_PURPOSE`; their messages carry R8-C1;
* **false alarms of the live validator on round-8 files** are dropped, each for a stated reason (the rule that checks
  the case properly in brackets): "Type already exists / must start with" for merge entries of live PROPERTY_ /
  IMPROVEMENT_ Types (R8-YPM, R8-W2); the round-6 natural-wonder rules for FEATURE_HZ_ features (R8-W7); "no
  PrereqTech" on markers and on buildings of a religion or corporation (gated by them, FAITH 1.3 / 4.3); "no iCost" on
  buildings a great person builds - shrines, headquarters (R8-F6, R8-FC3 check that some unit lists them); tag paths
  of integer expressions below `iAmountPerTurn` (IntExpr.cpp 40-308); unreferenced texts of plan technologies (the
  weave's tech file reads them); "English name also used by X in staging" when both entries name ONE text key (a vote
  source and its building, an improvement and its build, a religion and its technology); the cost table for iCost -1
  (unbuildable: R8-B1, R8-YP8).

## Costs (brief item c)

* Earth-only buildings: the live check at the technology's cost column (ERROR) - for round-8 technologies the plan's
  `cost_col`; while only the draft exists there is no cost column and the live validator says "iCost not checked"
  (WARN). Today the plan has no round-8 row: costs on round-8 technologies are unchecked until it has.
* Other buildings on round-8 technologies: R8-B13 (WARN) with the same table; finales are exempt (R8-B4).
* Projects: R8-P7, table x8 (WARN). Units: R8-U6, the live unit cost range of the column from `cost_levels_r8.tsv`.

## Not covered yet (open)

* The round-7 TABLE checks (`techs_<B>.tsv`, `art_<B>.tsv`, `rehome_<B>.tsv`, `gp_names_<B>.tsv`, `hints_<B>.json`) are
  bound to the round-7 batch codes in `hz_r7.BATCHES` and do not run for round-8 batches.
* Stories ZD ZE ZF ZG get the generic event checks only (not the round-7 story rules with `hzCrescendoStoryTurn`).
* Glyph cells painted in both font files (FAITH 6.3, SOCIETY 9.2): the font files are core art, not checked.
* A religion's founding technology being a `bGlobal` leaf: the technology XML is the weave's; checked only as "a
  technology of the round-8 plan / proposed by the batch" (R8-F3).
'''


def rules_text(md=False):
    out = []
    if md:
        out.append('# Round 8 validator - the rules\n')
        out.append('Written by `python content\\r8\\tools_wip\\validate_r8.py --rules-md` from the rule table in '
                   '`hz_validate_r8.py` (do not edit by hand). Levels: ERROR = must be fixed; WARN = fix or accept '
                   'consciously; INFO = how the tool behaves. Every message carries its rule id.\n')
        out.append('The live validator (`tools\\hz_validate.py` with its round-7 module) runs first and unchanged; '
                   'round 8 adds to it: new file kinds and their tag corpora, the round-8 plan technologies and fixed '
                   'Types as known references, the civic rules against CIVICS_PLAN_R8.tsv, and the rules below.\n')
        out.append('| id | level | rule | source |')
        out.append('|---|---|---|---|')
        for rid, (lvl, src, text) in RULES.items():
            out.append('| %s | %s | %s | %s |' % (rid, lvl, text.replace('|', '/'), src.replace('|', '/')))
        out.append(NOTES_MD)
    else:
        for rid, (lvl, src, text) in RULES.items():
            out.append('%-7s %-5s %s  [%s]' % (rid, lvl, text, src))
    return '\n'.join(out) + '\n'
