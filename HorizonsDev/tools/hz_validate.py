# -*- coding: utf-8 -*-
"""Static validator for new Caveman2Cosmos module content (the "Horizons" pack).

    python hz_validate.py <staging dir> [<staging dir> ...]

Every *.xml below the given directories is checked according to its file-name suffix:

  *_CIV4BuildingInfos.xml, *_CIV4BonusInfos.xml, *_CIV4EventInfos.xml, *_CIV4EventTriggerInfos.xml,
  *_CIV4UnitInfos.xml, *_CIV4PromotionInfos.xml, *_CIV4OutcomeInfos.xml, *_CIV4MissionInfos.xml,
  *_CIV4BuildInfos.xml, *_CIV4ImprovementInfos.xml, *_CIV4NewConceptInfos.xml, *_CIV4Hints.xml
        - every tag PATH used must already be used by live content of the same kind (>= 2 uses)
        - every identifier-like value must be a known Type / enum value; techs must be ENABLED
        - TXT_KEY_ references must resolve (staged text or existing text)
        - no duplicate tags inside one entry, no Type collisions (files named zDepend_* are patches)
        - kind-specific rules (building cost table, wonder conventions, event trigger gotchas ...)
  *_CIV4ArtDefines_*.xml, *_CIV4NewConceptInfos.xml   - validated against Caveman2Cosmos.xsd (the game does this too)
  *_CIV4GameText*.xml                                 - validated against Civ4GameText.xsd, ASCII only, no key collisions
  *_CIV4LeaderHeadInfos.xml, *_CIV4CivilizationInfos.xml (added for batch LD)
        - a CivilizationInfo whose Type is a live core civilization is a MERGE entry (adds leaders): it may hold only
          Type, InitialCivics (the core list, verbatim) and Leaders - see check_civ_merge for the DLL reasons
        - every new leader is listed by a civilization, has its art define, two positive + one negative trait each
          with its developing-leaders twin, favourite civic, flavours and the four diplomacy music blocks
        - every new civilization has a leader, 30+ city names, colour, art define, palace and the usual civics,
          and is known to the Culturally Linked Starts table (Python) or the installer patch is flagged

  *_CIV4FeatureInfos.xml, *_CIV4ArtDefines_Feature.xml (added for round 6, natural wonders; ENGINE_FACTS_R6 A1-A6)
        - Type FEATURE_PLATY_HZ_NW_<NAME>, text keys TXT_KEY_FEATURE_HZ_NW_<NAME> / _PEDIA, art define
          ART_DEF_FEATURE_HZ_NW_<NAME>; tag paths as live features use them; <iAppearance>-1 REQUIRED (normalizeAddExtras
          plants features with iAppearance > -1 around starts); food + production yield at least 1 (normalizeRemoveBad-
          Features); forbidden tags (iDisappearance, iGrowth, iSpread, bImpassable, bAddsFreshWater) and terrains
          (TERRAIN_SUN / TERRAIN_ORBIT: a feature would open them)
        - terrains must be live TerrainInfos; Earth and space terrains never mixed; one body per space wonder
        - the art define file is XSD-validated; its model, the textures inside the model, and the buttons must exist
          (in the game's art, the batch's own Assets/art folder, any staged batch's Assets/art, or final/Assets/art)
        - when the generated art defines are part of the run (final/), every feature needs its feature art define and
          its discovery picture ART_DEF_MOVIE_HZ_NW_<NAME>

Cross-batch (round 6): Types and text keys defined by OTHER staged batches of the pack (HorizonsDev/staging/<XX>) count
as known, so one batch can be validated while the batches it refers to are validated on their own. A Type or text key
defined both here and in another staged batch is an error. Python hook names (PythonCanDo, PythonCallback, ...) must
be a function of the live CvRandomEventInterface.py or of a staged core-patch script (staging/<XX>/_work/apply_core_patch_*.py).
Civilizations: a coordinate row in a staged core_patch_<XX>.tsv counts as "known to Culturally Linked Starts".

Round 7 "Tapestry" (tools/hz_validate_r7.py, tables in tools/hz_r7.py; what changed: tools/R7_TOOLS.md):
  - every TECH_HZ_* of content/r7/TECH_PLAN_R7.tsv is a valid technology wherever a technology is named; one that is
    only in the draft plan is accepted with a WARN (no cost column yet)
  - building costs are checked at the technology's FROZEN cost column (content/r7/cost_columns.tsv), never at the live
    iGridX: the weave shifts the grid, the mod's cost table keeps the old numbering
  - new kinds *_CIV4CivicInfos.xml, *_CIV4CivicOptionInfos.xml (batches TV, TI), *_CIV4TechInfos.xml (batch TX)
  - the tables of a round-7 batch folder: techs_<B>.tsv, rehome_<B>.tsv, gp_names_<B>.tsv, hints_<B>.json, art_<B>.tsv
  - staging/TX: content/r7/weave/techweave.py verify is run and its result reported (--no-weave skips it); the
    re-home merge entries (zDepend_Horizons_TX_CIV4BuildingInfos.xml / ..._CIV4UnitInfos.xml, written by
    tools/rehome_apply.py) may hold only Type, PrereqTech and the tags a merge entry would otherwise lose
  - story batches ZA, ZB, ZC: the rules of ROUND7_GUIDE "Stories" on top of the event checks
  - batch TR (map resources): the rules of content/r7/ENGINE_FACTS_R7_BONUS.md (tools/hz_validate_r7_bonus.py)
  Proof-only switches: environment HZ_STAGING (another staging folder) and HZ_R7_DIR (another plan folder);
  tools/r7_selftest.py breaks one thing at a time in scratch batches and expects the message of each check.

ERROR lines must all be fixed. WARN lines must each be either fixed or consciously accepted.
Exit code 1 if there is any ERROR.
"""
import json, os, re, sys, collections
from lxml import etree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import hz_r7                    # round 7: plan tables, batch registry, frozen cost columns
import hz_validate_r7 as V7     # round 7: the checks
MOD = r"C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos"
ASSETS = os.path.join(MOD, 'Assets')
SCHEMA_DIR = os.path.join(ASSETS, 'XML', 'Schema')
IDENT = re.compile(r'^[A-Z][A-Z0-9]*(_[A-Z0-9]+)+$')
MINCOUNT = 2
# Round 3: tag paths that no live entry uses (so the "used at least twice" rule would reject them) but that this exact
# DLL reads, applies and writes help text for.  Verified in engine\c2c\Sources (CvBuildingInfo.cpp read(), CvCity.cpp
# processBuilding / getExtraYield100 / specialistYield, CvGameTextMgr.cpp setYieldPerPopChangeHelp) and in the game.
ENGINE_OK = {
    'BuildingInfo': set([
        'YieldPerPopChanges', 'YieldPerPopChanges/iYield',
        'LocalSpecialistYieldChanges', 'LocalSpecialistYieldChanges/LocalSpecialistYieldChange',
        'LocalSpecialistYieldChanges/LocalSpecialistYieldChange/SpecialistType',
        'LocalSpecialistYieldChanges/LocalSpecialistYieldChange/YieldChanges',
        'LocalSpecialistYieldChanges/LocalSpecialistYieldChange/YieldChanges/iYield',
        # one-time "city needs more than N population to BUILD this" (BoolExpr.cpp reads <Greater> with two integer
        # expressions; IntExpr.cpp reads <AttributeType> and <Constant>; CvCity::canConstruct evaluates the condition at
        # construction time only, unlike iPrereqPopulation which switches the finished building off again)
        'ConstructCondition/Greater', 'ConstructCondition/Greater/AttributeType', 'ConstructCondition/Greater/Constant',
        'ConstructCondition/And/Greater', 'ConstructCondition/And/Greater/AttributeType', 'ConstructCondition/And/Greater/Constant',
    ]),
    # Round 6: CvFeatureInfo::read (CvInfos.cpp 13473-13578) reads YieldChanges / RiverYieldChange with SetYields
    # (CvXMLLoadUtilitySet.cpp 1980ff), which takes the children by POSITION whatever their name: the live files write
    # <iYieldChange>, ENGINE_FACTS_R6 A2 and the authors <iYield> - both load. bCoastalOnly / bRequiresRiver are read
    # there too (one live use each).
    'FeatureInfo': set(['YieldChanges/iYield', 'bCoastalOnly', 'bRequiresRiver']),
    # Round 7: CvCivicInfo::read reads iAIWeight (ENGINE_FACTS_R7_CIVIC (a): "adds weight x number of cities to the AI's
    # value", 0 live uses) - the whitelist recommends it for civics whose point is a property the AI cannot see.
    'CivicInfo': set(['iAIWeight']),
    # Round 7 (batch TR): CvBonusInfo::read reads MapCategoryTypes (CvBonusInfo.cpp 459) and CvPlot::canHaveBonus tests
    # it (CvPlot.cpp 2850, isMapCategory in CvGameCoreUtils.h 384-404). No live bonus uses the tag; the new map
    # resources carry MAPCATEGORY_EARTH as their second lock (ENGINE_FACTS_R7_BONUS 1.6).
    'BonusInfo': set(['MapCategoryTypes', 'MapCategoryTypes/MapCategoryType']),
    # Round 7: tech tags of the guide's effect whitelist and of the safe template (ENGINE_FACTS_R7_TECH (c), section 8),
    # read by CvTechInfo::read whether or not two live techs use them
    'TechInfo': set(['iTradeRoutes', 'iHealth', 'iHappiness', 'iWorkerSpeedModifier', 'iFeatureProductionModifier',
                     'iGlobalTradeModifier', 'iGlobalForeignTradeModifier', 'iTradeMissionModifier', 'bGoodyTech', 'iPower',
                     'DomainExtraMoves', 'DomainExtraMoves/DomainExtraMove', 'DomainExtraMoves/DomainExtraMove/DomainType',
                     'DomainExtraMoves/DomainExtraMove/iExtraMoves', 'iAIWeight', 'iAITradeModifier', 'SoundMP', 'Sound',
                     'Quote', 'bTrade', 'iAsset',
                     # CvInfoBase::read (CvInfos.cpp 172-183) reads Strategy and Help for every info class; no live tech
                     # uses them (ENGINE_FACTS_R7_TECH section 8), the round-7 techs carry their _STRATEGY text there
                     'Strategy', 'Help']),
}

# Round 7: type strings the DLL registers itself (cvInternalGlobals::registerPlotTypes, CvGlobals.cpp 1422-1430:
# REGISTER_PLOT_TYPE = setInfoTypeFromString). They are in no XML file, and the live buildings happen to use only
# PLOT_OCEAN and PLOT_PEAK (<PlotYieldChanges>), so the reference cache did not know the hill and flat-land ones.
ENGINE_TYPES = set(['PLOT_PEAK', 'PLOT_HILLS', 'PLOT_LAND', 'PLOT_OCEAN'])

KIND_BY_SUFFIX = collections.OrderedDict([
    ('civ4buildinginfos.xml', 'BuildingInfo'),
    ('civ4bonusinfos.xml', 'BonusInfo'),
    ('civ4eventtriggerinfos.xml', 'EventTriggerInfo'),
    ('civ4eventinfos.xml', 'EventInfo'),
    ('civ4unitinfos.xml', 'UnitInfo'),
    ('civ4promotioninfos.xml', 'PromotionInfo'),
    ('civ4outcomeinfos.xml', 'OutcomeInfo'),
    ('civ4missioninfos.xml', 'MissionInfo'),
    ('civ4buildinfos.xml', 'BuildInfo'),
    ('civ4improvementinfos.xml', 'ImprovementInfo'),
    ('civ4newconceptinfos.xml', 'NewConceptInfo'),
    ('civ4hints.xml', 'HintInfo'),
    ('civ4artdefines_building.xml', 'BuildingArtInfo'),
    ('civ4artdefines_bonus.xml', 'BonusArtInfo'),
    ('civ4artdefines_movie.xml', 'MovieArtInfo'),
    ('civ4artdefines_unit.xml', 'UnitArtInfo'),
    ('civ4artdefines_improvement.xml', 'ImprovementArtInfo'),
    # second round
    ('civ4leaderheadinfos.xml', 'LeaderHeadInfo'),
    ('civ4civilizationinfos.xml', 'CivilizationInfo'),
    ('civ4traitinfos.xml', 'TraitInfo'),
    ('civ4projectinfo.xml', 'ProjectInfo'),
    ('civ4voteinfo.xml', 'VoteInfo'),
    ('civ4goodyinfo.xml', 'GoodyInfo'),
    ('civ4playercolorinfos.xml', 'PlayerColorInfo'),
    ('civ4colorvals.xml', 'ColorVal'),
    ('civ4unitartstyletypeinfos.xml', 'UnitArtStyleTypeInfo'),
    ('civ4artdefines_leaderhead.xml', 'LeaderheadArtInfo'),
    ('civ4artdefines_civilization.xml', 'CivilizationArtInfo'),
    ('civ4artdefines_interface.xml', 'InterfaceArtInfo'),
    # 2026-11-12: "Automate Tour" of the troupes (batch QP); modules\*_CIV4AutomateInfos.xml is loaded by
    # LoadGlobalClassInfo like every other info file; no live module uses it, so there is no tag corpus to compare with
    ('civ4automateinfos.xml', 'AutomateInfo'),
    # round 6 "Atlas": natural wonders are map features; both files load from a module by suffix (ENGINE_FACTS_R6 A1)
    ('civ4featureinfos.xml', 'FeatureInfo'),
    ('civ4artdefines_feature.xml', 'FeatureArtInfo'),
    # round 7 "Tapestry": civics and civic options (batches TV, TI; ENGINE_FACTS_R7_CIVIC section 1: module civic files
    # load, a module option file is the same loader), the generated tech file of the weave (batch TX; ENGINE_FACTS_R7_TECH
    # section 1)
    ('civ4civicinfos.xml', 'CivicInfo'),
    ('civ4civicoptioninfos.xml', 'CivicOptionInfo'),
    ('civ4techinfos.xml', 'TechInfo'),
])
XSD_KINDS = ('BuildingArtInfo', 'BonusArtInfo', 'MovieArtInfo', 'UnitArtInfo', 'ImprovementArtInfo', 'NewConceptInfo',
             'LeaderheadArtInfo', 'CivilizationArtInfo', 'InterfaceArtInfo', 'FeatureArtInfo')
TYPE_PREFIX = {
    'BuildingInfo': 'BUILDING_HZ_', 'BonusInfo': 'BONUS_HZ_', 'EventInfo': 'EVENT_HZ_', 'EventTriggerInfo': 'EVENTTRIGGER_HZ_',
    'UnitInfo': 'UNIT_HZ_', 'PromotionInfo': 'PROMOTION_HZ_', 'OutcomeInfo': 'OUTCOME_HZ_', 'MissionInfo': 'MISSION_HZ_',
    'BuildInfo': 'BUILD_HZ_', 'ImprovementInfo': 'IMPROVEMENT_HZ_', 'NewConceptInfo': 'CONCEPT_HZ_',
    'BuildingArtInfo': 'ART_DEF_BUILDING_HZ_', 'BonusArtInfo': 'ART_DEF_BONUS_HZ_', 'MovieArtInfo': 'ART_DEF_MOVIE_HZ_',
    'UnitArtInfo': 'ART_DEF_UNIT_HZ_', 'ImprovementArtInfo': 'ART_DEF_IMPROVEMENT_HZ_',
    'LeaderHeadInfo': 'LEADER_HZ_', 'CivilizationInfo': 'CIVILIZATION_HZ_', 'TraitInfo': 'TRAIT_HZ_', 'ProjectInfo': 'PROJECT_HZ_',
    'VoteInfo': 'VOTE_HZ_', 'GoodyInfo': 'GOODY_HZ_', 'PlayerColorInfo': 'PLAYERCOLOR_HZ_', 'ColorVal': 'COLOR_HZ_',
    'UnitArtStyleTypeInfo': 'UNIT_ARTSTYLE_HZ_', 'LeaderheadArtInfo': 'ART_DEF_LEADER_HZ_',
    'CivilizationArtInfo': 'ART_DEF_CIVILIZATION_HZ_', 'InterfaceArtInfo': 'INTERFACE_HZ_',
    'FeatureInfo': 'FEATURE_PLATY_HZ_', 'FeatureArtInfo': 'ART_DEF_FEATURE_HZ_',
    'CivicInfo': 'CIVIC_HZ_', 'CivicOptionInfo': 'CIVICOPTION_HZ_', 'TechInfo': 'TECH_HZ_',
}
# art defines that the build step generates from the icon / splash manifests; referencing them is always fine
GENERATED_PREFIXES = ('ART_DEF_BUILDING_HZ_', 'ART_DEF_MOVIE_HZ_', 'ART_DEF_BONUS_HZ_', 'ART_DEF_LEADER_HZ_', 'ART_DEF_CIVILIZATION_HZ_')
TEXT_MARKUP = re.compile(r'\[(ICON_[A-Z_0-9]+|COLOR_[A-Z_0-9]+|NEWLINE|PARAGRAPH:\d+|BOLD|\\BOLD|H1|\\H1|H2|\\H2|TAB|SPACE|LINK=[A-Za-z0-9_]+|\\LINK|NUM\d+:[^\]]*|ITALIC|\\ITALIC)\]')


def ln(el):
    t = el.tag
    if not isinstance(t, str):
        return None
    return t.rsplit('}', 1)[-1]


def kids(el):
    return [c for c in el if ln(c) is not None]


def txt(el):
    return (el.text or '').strip() if el is not None else None


class Report(object):
    def __init__(self):
        self.items = []          # (level, file, entry, message)

    def err(self, f, entry, msg):
        self.items.append(('ERROR', f, entry or '', msg))

    def warn(self, f, entry, msg):
        self.items.append(('WARN', f, entry or '', msg))

    def count(self, level):
        return sum(1 for i in self.items if i[0] == level)


ART_TAGS = ('NIF', 'KFM', 'SHADERNIF', 'Button', 'Path', 'EventArt', 'ModelFile', 'VarietyButton')
# art that the build step paints and writes itself (icons, splashes, event pictures)
GENERATED_ART_DIRS = ('art/interface/buttons/horizons/', 'art/movies/horizons/', 'art/event_images/horizons/',
                      'art/leaderheads/horizons/', 'art/interface/teamcolor/horizons/')
# Round 6: folders that hold an "Assets" tree with art files that are not in the game's art catalogue yet - the
# validated roots' own Assets folders (staging/<B>/Assets, final/Assets), every staged batch's Assets folder (the 3D
# models pack_models.py writes) and the mod's own Assets folder (loose files). Filled by main().
ART_BASES = []


def art_file(rel):
    """Absolute path of an art file found under one of ART_BASES (case-insensitive on Windows), else None."""
    rel = rel.replace('\\', '/').lstrip('/')
    for b in ART_BASES:
        p = os.path.join(b, *rel.split('/'))
        if os.path.isfile(p):
            return p
    return None


def art_exists(R, value):
    """True if an art path (possibly in ',fallback,atlas,col,row' form) resolves to a known file."""
    v = value.strip()
    if not v:
        return True
    parts = [v]
    if v.startswith(','):
        # atlas syntax: only the atlas file has to exist
        bits = v.split(',')
        parts = [bits[2]] if len(bits) >= 3 else []
    for p in parts:
        key = p.replace('\\', '/').lower()
        if key.startswith(GENERATED_ART_DIRS):
            continue
        if key not in R['art'] and art_file(p) is None:
            return False
    return True


def load_refs():
    p = os.path.join(HERE, 'hz_refs.json')
    R = json.load(open(p, encoding='utf-8'))
    ap = os.path.join(HERE, 'art_catalog.json')
    R['art'] = set(json.load(open(ap, encoding='utf-8')).keys()) if os.path.exists(ap) else set()
    R['types'] = set(R['types'])
    R['text_keys'] = set(R['text_keys'])
    R['names'] = set(R['names'])
    R['cost_base'] = dict((int(k), v) for k, v in R['cost_base'].items())
    for k in R['kinds']:
        R['kinds'][k]['values'] = set(R['kinds'][k]['values'])
    # round 7: frozen cost columns ('cc') and tree positions ('pos') for every technology, and the plan's TECH_HZ_*
    V7.prepare(R)
    return R


def fx(pos):
    """A tree position for messages: 25, or 25.5 for a column the weave inserts after old column 25."""
    return hz_r7.fmt_pos(pos)


_live_corpus = {}


def live_corpus(kind):
    """Tag paths and identifier values of the live core file, for kinds the reference cache does not hold."""
    files = {'TechInfo': os.path.join(ASSETS, 'XML', 'Technologies', 'CIV4TechInfos.xml'),
             'CivicOptionInfo': os.path.join(ASSETS, 'XML', 'Civilizations', 'CIV4CivicOptionInfos.xml')}
    if kind not in files:
        return None
    if kind not in _live_corpus:
        paths, values = collections.Counter(), set()
        root = etree.parse(files[kind], etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
        for el in root.iter():
            if ln(el) != kind:
                continue
            for pth, c in paths_of(el):
                paths[pth] += 1
                v = txt(c)
                if v and not len(c) and IDENT.match(v):
                    values.add(v)
        _live_corpus[kind] = {'paths': paths, 'values': values}
    return _live_corpus[kind]


def parse_strict(path, rep, relname):
    raw = open(path, 'rb').read()
    try:
        raw.decode('ascii')
    except UnicodeDecodeError as e:
        pos = e.start
        line = raw.count(b'\n', 0, pos) + 1
        rep.err(relname, '', 'non-ASCII byte at line %d (ASCII only: transliterate names, no accented letters, no curly quotes or long dashes)' % line)
    try:
        return etree.parse(path, etree.XMLParser(remove_comments=True, resolve_entities=False, huge_tree=True)).getroot()
    except etree.XMLSyntaxError as e:
        rep.err(relname, '', 'XML is not well-formed: %s' % e)
        return None


def paths_of(entry):
    """Yield (path, element) for every descendant of an info entry."""
    stack = [(entry, '')]
    while stack:
        cur, pth = stack.pop()
        for c in cur:
            n = ln(c)
            if n is None:
                continue
            p2 = pth + '/' + n if pth else n
            yield p2, c
            if len(c):
                stack.append((c, p2))


def collect_staged(roots):
    files = []
    for r in roots:
        for base, dirs, fs in os.walk(r):
            for f in fs:
                if f.lower().endswith('.xml'):
                    files.append(os.path.join(base, f))
    files.sort(key=lambda s: s.lower())
    return files


def kind_of(path):
    fl = os.path.basename(path).lower()
    if 'civ4gametext' in fl:
        return 'TEXT'
    for suf, k in KIND_BY_SUFFIX.items():
        if fl.endswith(suf):
            return k
    return None


_xsd_cache = {}


def xsd(name):
    if name not in _xsd_cache:
        _xsd_cache[name] = etree.XMLSchema(etree.parse(os.path.join(SCHEMA_DIR, name)))
    return _xsd_cache[name]


def xsd_validate(path, schema_name, rep, relname):
    try:
        doc = etree.parse(path)
    except etree.XMLSyntaxError:
        return
    sch = xsd(schema_name)
    if not sch.validate(doc):
        for e in list(sch.error_log)[:25]:
            rep.err(relname, 'line %d' % e.line, 'schema (%s): %s' % (schema_name, e.message))


def main(argv):
    roots = [a for a in argv if not a.startswith('--')]
    flags = tuple(a for a in argv if a.startswith('--'))
    if not roots:
        print(__doc__)
        return 2
    R = load_refs()
    R['types_live'] = set(R['types'])       # round 7: the game without any staged batch (civics name live types only)
    rep = Report()
    files = collect_staged(roots)
    common = os.path.commonpath(roots) if len(roots) > 1 else roots[0]

    def relname(p):
        return os.path.relpath(p, common)

    # round 6: what the other staged batches define (cross-batch references), and where art files may live
    ext = external_defs(files, R)
    for r in roots:
        if os.path.isdir(r):
            for f in sorted(os.listdir(r)):
                if f.lower().startswith('core_patch_') and f.lower().endswith('.tsv'):
                    _read_core_patch_tsv(os.path.join(r, f), [], ext['coords'])
            # text keys a batch's own Python uses (round 6: staging/AY/Python/Contrib/HzAtlas.py) count as referenced;
            # for final/Assets/... roots the pack's Python is in final/Assets/Python
            pydirs = [os.path.join(r, 'Python')]
            d = os.path.abspath(r)
            while os.path.dirname(d) != d:
                if os.path.basename(d).lower() == 'assets' and os.path.normcase(d) != os.path.normcase(ASSETS):
                    pydirs.append(os.path.join(d, 'Python'))
                    break
                d = os.path.dirname(d)
            for pyd in pydirs:
                for base, dirs, fs in os.walk(pyd):
                    for f in fs:
                        if f.lower().endswith('.py'):
                            ext['text_refs'].update(re.findall(r'TXT_KEY_[A-Z0-9_]+', open(os.path.join(base, f), encoding='latin-1').read()))
    del ART_BASES[:]
    for r in roots:
        d = os.path.abspath(r)
        cands = [os.path.join(d, 'Assets')]
        while True:
            if os.path.basename(d).lower() == 'assets':
                cands.append(d)
            up = os.path.dirname(d)
            if up == d:
                break
            d = up
        for c in cands:
            if os.path.isdir(c) and c not in ART_BASES:
                ART_BASES.append(c)
    for c in ext['art_bases'] + [ASSETS]:
        if c not in ART_BASES:
            ART_BASES.append(c)

    # ---------------- pass 1: parse everything, gather staged text keys and new Types
    parsed = []
    staged_text = {}            # key -> (english, file)
    staged_types = {}           # type -> (kind, file)
    civic_patches = []          # round 7: (file, Type) of entries for LIVE civics (never allowed)
    for p in files:
        k = kind_of(p)
        rn = relname(p)
        if k is None:
            rep.warn(rn, '', 'file name does not match any known kind; the game will not load it')
            continue
        root = parse_strict(p, rep, rn)
        if root is None:
            continue
        parsed.append((p, rn, k, root))
        if k == 'TEXT':
            for t in root.iter():
                if ln(t) != 'TEXT':
                    continue
                tag = eng = None
                for c in kids(t):
                    if ln(c) == 'Tag':
                        tag = txt(c)
                    elif ln(c) == 'English':
                        eng = txt(c)
                if not tag:
                    rep.err(rn, '', 'TEXT entry without <Tag>')
                    continue
                if tag in staged_text:
                    rep.err(rn, tag, 'text key defined twice in staging (also in %s)' % staged_text[tag][1])
                if tag in R['text_keys']:
                    rep.err(rn, tag, 'text key already exists in the mod: choose another key')
                elif tag in ext['texts']:
                    rep.err(rn, tag, 'text key is also defined by staged batch %s' % ext['texts'][tag])
                if not eng:
                    rep.err(rn, tag, 'missing or empty <English>')
                staged_text[tag] = (eng or '', rn)
        else:
            patch = os.path.basename(p).lower().startswith('zdepend')
            V7.check_root(V7.Ctx(rep=rep), k, root, rn)     # round 7 kinds: the loader's literal /Root/List/Entry path
            for el in root.iter():
                if ln(el) != k:
                    continue
                tnode = [c for c in kids(el) if ln(c) == 'Type']
                if k in ('HintInfo', 'AutomateInfo'):   # core AutomateInfos have no <Type> either
                    continue
                if not tnode or not txt(tnode[0]):
                    rep.err(rn, '', '<%s> without <Type>' % k)
                    continue
                t = txt(tnode[0])
                if k == 'CivilizationInfo' and not patch and t in core_civs():
                    continue            # merge entry adding leaders to a live civilization (check_civ_merge)
                if k == 'CivicInfo' and (patch or t in R['types_live']):
                    civic_patches.append((rn, t))       # reported by V7.check_civics (trap 6); no second message here
                    continue
                if k == 'ImprovementInfo' and t in R['types_live'] and V7.batch_of_file(p) in hz_r7.BONUS_BATCHES:
                    continue    # round 7, batch TR: merge entry that hooks new map resources to a live improvement
                                # (ENGINE_FACTS_R7_BONUS 4.2); its rules are checked by hz_validate_r7_bonus
                if patch:
                    if t not in R['types'] and t not in ext['types']:
                        rep.err(rn, t, 'zDepend patch targets a Type that does not exist')
                    continue
                if t in staged_types:
                    rep.err(rn, t, 'Type defined twice in staging (also in %s)' % staged_types[t][1])
                if t in R['types']:
                    rep.err(rn, t, 'Type already exists in the mod (a same-named entry would silently patch it)')
                elif t in ext['types']:
                    rep.err(rn, t, 'Type is also defined by staged batch %s (a same-named entry would silently patch it)' % ext['types'][t])
                pref = TYPE_PREFIX.get(k)
                if pref and not t.startswith(pref):
                    rep.err(rn, t, 'Type must start with %s' % pref)
                staged_types[t] = (k, rn)

    # from here on the other staged batches' definitions are simply "known" (like the live mod's)
    R['types'] = R['types'] | set(ext['types'])
    R['text_keys'] = R['text_keys'] | set(ext['texts'])
    all_types = R['types'] | set(staged_types)
    # round 7: the plan's technologies exist once the weave is installed, but their entries are generated (content/r7/
    # weave/out) and staged in no batch - so they are in neither set above.  They are valid link targets in every text
    # ([LINK=TECH_HZ_...]); as identifiers in XML they are checked through R['techs'] (V7.prepare) as before.
    link_targets = all_types | set(R.get('plan_techs', {}))
    text_used = collections.Counter()
    staged_buildings = {}       # type -> dict (for cross checks and the summary)
    staged_events = {}
    staged_triggers = {}
    staged_leaders = {}
    staged_civs = {}            # new civilizations
    staged_merges = {}          # merge entries for live civilizations
    staged_misc = {}            # kind -> {type: info} for art defines and colours
    draft_techs = collections.Counter()     # round 7: (file, tech) uses of a technology that is only in the draft plan
    tx_patches = []             # round 7: (file, kind, Type, tags) of the weave batch's re-home merge entries
    missing_hooks = collections.OrderedDict()   # round 7: (file, function, message) -> [entries that name it]
    order = [0]

    # ---------------- pass 2: per-kind checks
    for p, rn, k, root in parsed:
        if k == 'TEXT':
            xsd_validate(p, 'Civ4GameText.xsd', rep, rn)
            for tag, (eng, f) in staged_text.items():
                if f != rn:
                    continue
                bad = re.sub(r'%%|%[sdD]\d+(:\d+)?(_[a-z_]+)?', '', eng)
                if '%' in bad:
                    rep.warn(rn, tag, "contains a bare '%' (write 'percent', or %% in pedia text)")
                for m in re.finditer(r'\[[^\]]*\]', eng):
                    if not TEXT_MARKUP.match(m.group(0)):
                        rep.warn(rn, tag, 'unrecognised markup %s' % m.group(0))
                    elif m.group(0).startswith('[LINK='):
                        target = m.group(0)[6:-1]
                        if target not in link_targets:
                            rep.err(rn, tag, 'link target %s does not exist' % target)
                if eng.count('[LINK=') != eng.count('[\\LINK]'):
                    rep.err(rn, tag, 'unbalanced [LINK=...] / [\\LINK]')
                for a, b in (('[BOLD]', '[\\BOLD]'), ('[H1]', '[\\H1]'), ('[H2]', '[\\H2]')):
                    if eng.count(a) != eng.count(b):
                        rep.err(rn, tag, 'unbalanced %s / %s' % (a, b))
                if eng.count('[COLOR_REVERT]') != len(re.findall(r'\[COLOR_(?!REVERT)[A-Z_0-9]+\]', eng)):
                    rep.warn(rn, tag, 'colour openers and [COLOR_REVERT] do not pair up')
                if '<' in eng or '>' in eng or '&' in eng:
                    rep.warn(rn, tag, 'contains <, > or & in text')
            continue
        if k in XSD_KINDS:
            xsd_validate(p, 'Caveman2Cosmos.xsd', rep, rn)
        corpus = R['kinds'].get(k) or live_corpus(k)
        patch = os.path.basename(p).lower().startswith('zdepend')
        for el in root.iter():
            if ln(el) != k:
                continue
            ch = kids(el)
            tnode = [c for c in ch if ln(c) == 'Type']
            t = txt(tnode[0]) if tnode else '(hint)'
            seen = collections.Counter(ln(c) for c in ch)
            for name, n in seen.items():
                if n > 1:
                    rep.err(rn, t, 'tag <%s> appears %d times in one entry' % (name, n))
            order[0] += 1
            info = {'type': t, 'file': rn, 'tags': dict((ln(c), c) for c in reversed(ch)), 'el': el, 'order': order[0]}
            for pth, c in paths_of(el):
                if corpus is not None:
                    cnt = corpus['paths'].get(pth, 0)
                    if cnt < MINCOUNT and pth not in ENGINE_OK.get(k, ()):
                        rep.err(rn, t, 'tag path <%s> is not used by any live %s (uses: %d) - misspelt, misplaced or unsupported' % (pth, k, cnt))
                v = txt(c)
                if not v or len(c):
                    continue
                if ln(c) in ART_TAGS and R['art'] and not art_exists(R, v):
                    if k == 'BonusArtInfo' and ln(c) == 'NIF' and V7.batch_of_file(p) in hz_r7.BONUS_BATCHES and \
                            v.replace('\\', '/').lower().startswith('art/terrain/horizons/'):
                        # round 7: the resource models are built after the XML (art3d kit); a missing one is still a
                        # stopper for the install (artcheck), here it is a reminder
                        rep.warn(rn, t, 'model not staged yet: %s (a bonus whose model is missing shows nothing on the map)' % v)
                    else:
                        rep.err(rn, t, 'art file not found for <%s>: %s' % (pth, v))
                    continue
                if v.startswith('TXT_KEY_'):
                    text_used[v] += 1
                    if v not in staged_text and v not in R['text_keys']:
                        rep.err(rn, t, 'text key %s (in <%s>) is not defined' % (v, pth))
                    continue
                if ln(c) in PYTHON_HOOKS and k in ('EventInfo', 'EventTriggerInfo'):
                    if not python_hook_known(v):
                        failed = _live_rei[1] if len(_live_rei) > 1 else []
                        msg = ('Python function %s (in <%s>) is neither in the mod\'s CvRandomEventInterface.py nor '
                               'added by a staged core-patch script applied to a scratch copy%s' % (
                                   v, pth, (' (FAILED there: %s)' % ', '.join(os.path.relpath(s, os.path.dirname(HERE)) for s in failed)) if failed else ''))
                        if V7.batch_of_file(p) in hz_r7.BATCHES:
                            # round 7: 57 story triggers name one hook of batch TX - one line per file, not 57
                            missing_hooks.setdefault((rn, v, msg), []).append(t)
                        else:
                            rep.err(rn, t, msg)
                    continue
                if not IDENT.match(v):
                    continue
                if v.startswith(GENERATED_PREFIXES):
                    continue
                if v.startswith('TECH_'):
                    tk = R['techs'].get(v)
                    if tk is None:
                        rep.err(rn, t, 'unknown tech %s in <%s>' % (v, pth))
                    elif not tk['enabled']:
                        rep.err(rn, t, 'tech %s in <%s> is DISABLED (dead content)' % (v, pth))
                    elif tk.get('plan') == 'draft':
                        draft_techs[(rn, v)] += 1
                    continue
                if k == 'FeatureArtInfo' or v.startswith('ART_DEF_FEATURE_HZ_'):
                    continue   # fixed enum values checked by the schema; feature art defines by check_features
                if v.startswith('BUILDING_') and v != t:
                    b = R['buildings'].get(v)
                    if b is None and v not in all_types:
                        rep.err(rn, t, 'unknown building %s in <%s>' % (v, pth))
                    elif b is not None and not b['live']:
                        rep.warn(rn, t, 'building %s in <%s> is dead content (its tech is disabled)' % (v, pth))
                    continue
                if k == 'AutomateInfo' and (v.startswith('KB_') or v in ('COMMAND_AUTOMATE', 'AUTOMATE_PERFORM')):
                    continue   # hot keys, the command and the automation type the Horizons DLL registers (apply_patches6.py)
                if v in ENGINE_TYPES:
                    continue   # registered by the DLL itself, in no XML file
                if v not in all_types and (corpus is None or v not in corpus['values']):
                    rep.err(rn, t, 'unknown identifier %s in <%s>' % (v, pth))
            if k == 'BuildingInfo' and not patch:
                staged_buildings[t] = info
            elif k == 'EventInfo':
                staged_events[t] = info
            elif k == 'EventTriggerInfo':
                staged_triggers[t] = info
            elif k == 'BonusInfo' and not patch:
                if V7.batch_of_file(p) in hz_r7.BONUS_BATCHES:
                    pass        # round 7: map resources carry placement tags; their rules are V7.check_bonus_r7's
                else:
                    check_bonus(info, R, rep)
            elif k in ('NewConceptInfo',):
                for need in ('Description', 'Civilopedia'):
                    if need not in info['tags']:
                        rep.err(rn, t, 'missing <%s>' % need)
            elif k == 'CivilizationInfo':
                if not patch and t in core_civs():
                    staged_merges[t] = info
                else:
                    staged_civs[t] = info
            elif k == 'LeaderHeadInfo':
                staged_leaders[t] = info
            elif k in ('LeaderheadArtInfo', 'CivilizationArtInfo', 'ColorVal', 'PlayerColorInfo', 'FeatureInfo',
                       'FeatureArtInfo', 'MovieArtInfo'):
                staged_misc.setdefault(k, {})[t] = info
            # round 7: what the round-7 checks look at (staged_misc holds art defines too, so own keys)
            if k in ('CivicInfo', 'CivicOptionInfo', 'TechInfo', 'BonusArtInfo') or (k in ('UnitInfo', 'BonusInfo') and not patch):
                if not (k == 'CivicInfo' and (patch or t in R['types_live'])):
                    staged_misc.setdefault(k, {})[t] = info
            if k == 'ImprovementInfo' and t in R['types_live'] and V7.batch_of_file(p) in hz_r7.BONUS_BATCHES:
                staged_misc.setdefault('ImprovementMerge', {})[t] = info
            if patch and V7.batch_of_file(p) == hz_r7.WEAVE_BATCH and (
                    (k in ('BuildingInfo', 'UnitInfo') and 'PrereqTech' in info['tags']) or k == 'BonusInfo'):
                # re-home merge entries (tools/rehome_apply.py): a building's or unit's PrereqTech, a bonus's
                # TechReveal / TechCityTrade
                tx_patches.append((rn, k, t, info['tags']))
    for (rn_, v), n in sorted(draft_techs.items()):
        rep.warn(rn_, '', '%s is only in the DRAFT plan (used %d time%s): accepted, but it has no cost column until '
                          'TECH_PLAN_R7.tsv holds it' % (v, n, '' if n == 1 else 's'))
    for (rn_, v, msg), who in missing_hooks.items():
        hint = ''
        if v.startswith('hzTapestry'):
            hint = ' - hzTapestry* functions come from batch TX (staging/TX/_work/apply_core_patch_tx.py): it does not add this one'
        if len(who) == 1:
            rep.err(rn_, who[0], msg + hint)
        else:
            rep.err(rn_, '', '%s%s; named by %d entries (%s%s)' % (msg, hint, len(who), ', '.join(who[:3]), ' ...' if len(who) > 3 else ''))

    for t, info in staged_buildings.items():
        check_building(info, R, rep, staged_buildings, staged_text)
    check_events(staged_triggers, staged_events, R, rep)
    check_leaders_civs(staged_leaders, staged_civs, staged_merges, staged_misc, R, rep, ext)
    check_features(staged_misc, staged_text, ext, R, rep)
    check_core_patch_tsv(roots, staged_civs, staged_leaders, ext, R, rep)
    # round 7: tables of the batch folders, civics, the weave, map resources
    r7_notes = []
    ctx7 = V7.Ctx(R=R, ext=ext, rep=rep, roots=roots, relname=relname, staged_text=staged_text, staged_types=staged_types,
                  buildings=staged_buildings, misc=staged_misc, civic_patches=civic_patches, tx_patches=tx_patches,
                  triggers=staged_triggers, events=staged_events, flags=flags, notes=r7_notes)
    r7_run = V7.check_all(ctx7)

    # names must be unique
    names = collections.defaultdict(list)
    for t, info in staged_buildings.items():
        d = txt(info['tags'].get('Description'))
        if d and d in staged_text:
            names[staged_text[d][0].strip().lower()].append(t)
    for nm, ts in names.items():
        if len(ts) > 1:
            rep.err(staged_buildings[ts[0]]['file'], ts[0], 'English name "%s" used by several new buildings: %s' % (nm, ', '.join(ts)))
        if nm in R['names']:
            rep.err(staged_buildings[ts[0]]['file'], ts[0], 'English name "%s" is already used by an existing building' % nm)
    # text keys named inside embedded code (outcome-mission <Python> blocks of units, e.g. AX's departure news)
    for p, rn, k, root in parsed:
        if k == 'TEXT':
            continue
        for el in root.iter():
            v = el.text if ln(el) is not None else None
            if v and 'TXT_KEY_' in v and not v.strip().startswith('TXT_KEY_'):
                ext['text_refs'].update(re.findall(r'TXT_KEY_[A-Z0-9_]+', v))
    for tag, (eng, f) in staged_text.items():
        if text_used[tag] == 0 and tag not in ext['text_refs']:
            rep.warn(f, tag, 'text key is not referenced by any staged info file')
    # display names must not repeat ANY existing name in the mod (projects, units, techs, resources ...)
    np_ = os.path.join(HERE, 'hz_names.json')
    if os.path.exists(np_):
        allnames = json.load(open(np_, encoding='utf-8'))

        def _norm(s):
            s = re.sub(r'\[[^\]]*\]', '', s or '').strip().lower()
            s = re.sub(r'^(the|le|la) ', '', s)
            return re.sub(r'[^a-z0-9]+', ' ', s).strip()
        seen_names = {}
        for p, rn, k, root in parsed:
            if k in ('TEXT', 'HintInfo', 'EventInfo', 'EventTriggerInfo', 'NewConceptInfo') or k.endswith('ArtInfo'):
                continue
            if os.path.basename(p).lower().startswith('zdepend'):
                continue
            for el in root.iter():
                if ln(el) != k:
                    continue
                tn = [c for c in kids(el) if ln(c) == 'Type']
                dn = [c for c in kids(el) if ln(c) == 'Description']
                if not tn or not dn or txt(dn[0]) not in staged_text:
                    continue
                nm = _norm(staged_text[txt(dn[0])][0])
                if not nm:
                    continue
                others = [x for x in allnames.get(nm, []) if x not in staged_text]
                if V7.batch_of_file(p) not in hz_r7.BATCHES:
                    # hz_names.json was refreshed for round 7 and now also holds the names of the installed pack
                    # (rounds 1-6). They count for round-7 batches; the batches of rounds 1-6 are compared with the
                    # mod's own names, exactly as when they were installed.
                    others = [x for x in others if '_HZ_' not in x]
                if others and k == 'LeaderHeadInfo' and all(x.startswith(('TXT_KEY_GREAT_PERSON_', 'TXT_KEY_UNIT_')) for x in others):
                    # the same historical person as a great person / hero unit: 32 live leaders share names that way
                    rep.warn(rn, txt(tn[0]), 'leader name "%s" is also a great person / hero unit (%s) - same person, live precedent'
                             % (staged_text[txt(dn[0])][0], ', '.join(others[:4])))
                elif others and k == 'CivicOptionInfo':
                    # a category title: the live categories Agriculture, Religion, Military, Education ... share their
                    # names with a technology, an advisor or a great-person list
                    rep.warn(rn, txt(tn[0]), 'category title "%s" is also the name of %s (live categories do that too, e.g. Agriculture)'
                             % (staged_text[txt(dn[0])][0], ', '.join(others[:4])))
                elif others:
                    rep.err(rn, txt(tn[0]), 'English name "%s" is already used in the mod by %s' % (staged_text[txt(dn[0])][0], ', '.join(others[:4])))
                # round 7: the names of the planned technologies and civics are taken too (round-7 batches only)
                if V7.batch_of_file(p) in hz_r7.BATCHES:
                    planned = [x for x in R.get('plan_names', {}).get(nm, []) if x != txt(tn[0])]
                    if planned:
                        rep.err(rn, txt(tn[0]), 'English name "%s" is the name of %s in the round-7 plan' % (staged_text[txt(dn[0])][0], ', '.join(planned[:4])))
                if nm in seen_names and seen_names[nm] != txt(tn[0]):
                    rep.err(rn, txt(tn[0]), 'English name "%s" is also used by %s in staging' % (staged_text[txt(dn[0])][0], seen_names[nm]))
                seen_names[nm] = txt(tn[0])

    # ---------------- output
    by_file = collections.defaultdict(list)
    for lvl, f, entry, msg in rep.items:
        by_file[f].append((lvl, entry, msg))
    for f in sorted(by_file):
        print('\n== %s' % f)
        for lvl, entry, msg in by_file[f]:
            print('  %-5s %s%s' % (lvl, ('[%s] ' % entry) if entry else '', msg))
    kinds_n = collections.Counter(k for (_, _, k, _) in parsed)
    ww = sum(1 for i in staged_buildings.values() if txt(i['tags'].get('iMaxGlobalInstances')) == '1')
    nw = sum(1 for i in staged_buildings.values() if txt(i['tags'].get('iMaxPlayerInstances')) == '1')
    print('\n---- summary ----')
    print('files: %d  (%s)' % (len(parsed), ', '.join('%s x%d' % kv for kv in sorted(kinds_n.items()))))
    print('new buildings: %d (WW %d, NW %d, regular %d); events: %d; triggers: %d; text keys: %d'
          % (len(staged_buildings), ww, nw, len(staged_buildings) - ww - nw, len(staged_events), len(staged_triggers), len(staged_text)))
    if staged_leaders or staged_civs or staged_merges:
        print('new leaders: %d; new civilizations: %d; live civilizations given leaders (merge entries): %d'
              % (len(staged_leaders), len(staged_civs), len(staged_merges)))
    if staged_misc.get('FeatureInfo') or staged_misc.get('FeatureArtInfo'):
        print('natural wonders (features): %d; feature art defines: %d'
              % (len(staged_misc.get('FeatureInfo', {})), len(staged_misc.get('FeatureArtInfo', {}))))
    print('other staged batches read for cross-batch references: %d (%d Types, %d text keys)'
          % (len(ext['batches']), len(ext['types']), len(ext['texts'])))
    if ext.get('unreadable'):
        print('other staged batches read: %d file%s could not be read just now and %s left out (%s%s) - if an identifier of '
              'that batch is reported as unknown above, run the validator again'
              % (len(ext['unreadable']), '' if len(ext['unreadable']) == 1 else 's', 'was' if len(ext['unreadable']) == 1 else 'were',
                 ', '.join(ext['unreadable'][:3]), ' ...' if len(ext['unreadable']) > 3 else ''))
    if r7_run or staged_misc.get('CivicInfo') or staged_misc.get('CivicOptionInfo') or staged_misc.get('TechInfo'):
        plan = R.get('plan_techs', {})
        print('round 7: plan %d technologies (%d final, %d draft only); cost columns: %s; civics: %d (+%d options); '
              'technologies in this run: %d'
              % (len(plan), sum(1 for x in plan.values() if x['state'] == 'final'),
                 sum(1 for x in plan.values() if x['state'] != 'final'),
                 'frozen file' if R.get('frozen') else 'NO cost_columns.tsv (live grid)',
                 len(staged_misc.get('CivicInfo', {})), len(staged_misc.get('CivicOptionInfo', {})), len(staged_misc.get('TechInfo', {}))))
        if ctx7.weave is not None:
            print('round 7: techweave.py verify: %s%s' % (ctx7.weave[0], '' if ctx7.weave[1] is None else ' (exit %s)' % ctx7.weave[1]))
        for n in r7_notes:
            print('round 7 note: ' + n)
    print('ERRORS: %d   WARNINGS: %d' % (rep.count('ERROR'), rep.count('WARN')))
    return 1 if rep.count('ERROR') else 0


# ---------------------------------------------------------------------------------- buildings
EARTH = 'MAPCATEGORY_EARTH'


def check_building(info, R, rep, staged, staged_text):
    t, rn, tags = info['type'], info['file'], info['tags']
    for need in ('Description', 'Civilopedia', 'ArtDefineTag'):
        if need not in tags:
            rep.err(rn, t, 'missing <%s>' % need)
    for key, suffix in (('Description', ''), ('Civilopedia', '_PEDIA'), ('Strategy', '_STRATEGY')):
        v = txt(tags.get(key))
        if v and v != 'TXT_KEY_' + t + suffix:
            rep.warn(rn, t, '<%s> is %s; house convention is TXT_KEY_%s%s' % (key, v, t, suffix))
    art = txt(tags.get('ArtDefineTag'))
    if art and art != 'ART_DEF_' + t and art.startswith('ART_DEF_BUILDING_HZ_'):
        rep.err(rn, t, 'ArtDefineTag must be ART_DEF_%s (the art build step derives it from the Type)' % t)
    mv = txt(tags.get('MovieDefineTag'))
    if mv and mv.startswith('ART_DEF_MOVIE_HZ_') and mv != 'ART_DEF_MOVIE_' + t[len('BUILDING_'):]:
        rep.err(rn, t, 'MovieDefineTag must be ART_DEF_MOVIE_%s' % t[len('BUILDING_'):])
    ww = txt(tags.get('iMaxGlobalInstances')) == '1'
    nw = txt(tags.get('iMaxPlayerInstances')) == '1'
    if ww and nw:
        rep.err(rn, t, 'both iMaxGlobalInstances and iMaxPlayerInstances are 1')
    cats = [txt(c) for c in kids(tags['MapCategoryTypes'])] if 'MapCategoryTypes' in tags else []
    if not cats:
        rep.warn(rn, t, 'no <MapCategoryTypes>: buildable on every map category incl. space (intended?)')
    pt = txt(tags.get('PrereqTech'))
    cost = txt(tags.get('iCost'))
    autobuild = txt(tags.get('bAutoBuild')) == '1'
    if pt is None and not autobuild:
        rep.warn(rn, t, 'no <PrereqTech>')
    if cost is None and not autobuild:
        rep.err(rn, t, 'no <iCost> (the building could never be constructed)')
    # round 7: the cost table is read at the FROZEN cost column of the most advanced technology (content/r7/
    # cost_columns.tsv; for old techs it is the grid column of the unwoven tree), never at the live iGridX
    # A building of the pack that tools/rehome_apply.py moved onto a round-7 technology keeps its iCost: its cost is
    # checked at the technology it was written for (the ledger staging/TX/_work/rehome_applied.tsv names it).
    cost_pt = pt
    moved = R.get('r7_rehomed', {}).get(t)
    if moved and moved[2] == 'own' and moved[1] == pt:
        cost_pt = moved[0]
        rep.warn(rn, t, 're-homed by tools/rehome_apply.py from %s to %s: the building keeps its iCost, which is checked at %s'
                 % (moved[0], pt, moved[0]))
    xs = [tech for tech in [cost_pt] + ([txt(c) for c in kids(tags['TechTypes'])] if 'TechTypes' in tags else [])
          if tech and tech in R['techs']]
    if cost is not None and xs and cats == [EARTH]:
        x, xtech, problem = V7.cost_column(R, xs)
        if problem == 'draft':
            rep.warn(rn, t, 'iCost not checked: %s is not in the final plan yet, so its cost column is unknown' % xtech)
        elif problem == 'unfrozen':
            rep.err(rn, t, 'iCost cannot be checked: %s has no row in content/r7/cost_columns.tsv (the live grid column is '
                           'never used for costs; add the technology with tools/build_cost_columns.py)' % xtech)
        base = R['cost_base'].get(x) if x is not None else None
        if base:
            mult = 6 if ww else (2 if nw else 1)
            exp = base * mult
            if int(cost) != exp:
                rep.err(rn, t, 'iCost %s breaks the mod cost table: %s has cost column %d -> base %d x%d = %d' % (cost, xtech, x, base, mult, exp))
    if ww:
        if txt(tags.get('iConquestProb')) != '100':
            rep.warn(rn, t, 'World Wonder without <iConquestProb>100 (all core wonders have it)')
        if (mv is None) and cats == [EARTH]:
            rep.warn(rn, t, 'World Wonder without <MovieDefineTag> (no splash screen)')
    if nw and txt(tags.get('bNeverCapture')) != '1':
        rep.warn(rn, t, 'National Wonder without <bNeverCapture>1')
    # round 7: "earlier / later" is compared by 'pos' (the place in the woven tree in old-column units; equal to the
    # old grid column for every old tech). A technology that is only in the draft plan has no position yet.
    def pos(tech):
        return R['techs'][tech].get('pos')
    ot = txt(tags.get('ObsoleteTech'))
    if ot and pt and ot in R['techs'] and pt in R['techs'] and pos(ot) is not None and pos(pt) is not None and pos(ot) <= pos(pt):
        rep.err(rn, t, 'ObsoleteTech %s (x%s) is not later than PrereqTech %s (x%s)' % (ot, fx(pos(ot)), pt, fx(pos(pt))))
    # building prerequisites should not be unlocked later than the building itself
    if pt and pt in R['techs'] and pos(pt) is not None:
        myx = pos(pt)
        for blk in ('PrereqInCityBuildings', 'PrereqAmountBuildings'):
            if blk not in tags:
                continue
            for c in tags[blk].iter():
                if ln(c) == 'BuildingType':
                    b = txt(c)
                    bt = None
                    if b in R['buildings']:
                        bt = R['buildings'][b]['tech']
                    elif b in staged:
                        bt = txt(staged[b]['tags'].get('PrereqTech'))
                    if bt and bt in R['techs'] and pos(bt) is not None and pos(bt) > myx + 3:
                        rep.warn(rn, t, 'requires %s, unlocked at %s (x%s), well after this building (x%s)' % (b, bt, fx(pos(bt)), fx(myx)))


def check_bonus(info, R, rep):
    t, rn, tags = info['type'], info['file'], info['tags']
    for need in ('Description', 'Civilopedia', 'BonusClassType', 'ArtDefineTag', 'TechReveal', 'TechCityTrade'):
        if need not in tags:
            rep.err(rn, t, 'missing <%s>' % need)
    if txt(tags.get('TechReveal')) != txt(tags.get('TechCityTrade')):
        rep.warn(rn, t, 'TechReveal and TechCityTrade differ (every manufactured bonus keeps them equal)')
    for bad in ('iConstAppearance', 'Rands', 'iPlacementOrder', 'TerrainBooleans', 'FeatureBooleans', 'FeatureTerrainBooleans', 'iTilesPer', 'bArea'):
        if bad in tags:
            rep.err(rn, t, '<%s> is a map-placement tag; manufactured bonuses must not have any' % bad)


# ---------------------------------------------------------------------------------- events
CITY_EFFECTS = ('iHappy', 'iHealth', 'iHurryAnger', 'iHappyTurns', 'iRevoltTurns', 'iFood', 'iFoodPercent', 'iPopulationChange',
                'Building', 'iBuildingChange', 'FreeSpecialistCounts', 'iCulture', 'iMinPillage', 'iMaxPillage')


def _nonzero(el):
    v = txt(el)
    if v is None:
        return False
    if len(el):
        return True
    return v not in ('', '0', 'NONE')


def check_events(triggers, events, R, rep):
    used = set()
    for t, info in triggers.items():
        rn, tags = info['file'], info['tags']
        if txt(tags.get('iPercentGamesActive')) in (None, '', '0'):
            rep.err(rn, t, 'iPercentGamesActive missing or 0: the trigger would never be active (use 100)')
        w = txt(tags.get('iWeight'))
        if w in (None, '', '0'):
            rep.err(rn, t, 'iWeight missing or 0: the trigger would never fire')
        elif int(w) < 0 and int(w) != -1:
            rep.err(rn, t, 'negative iWeight must be exactly -1 (fires as soon as its conditions hold)')
        elif int(w) == -1 and txt(tags.get('bRecurring')) == '1':
            rep.err(rn, t, 'iWeight -1 together with bRecurring 1 would fire every turn')
        evs = [txt(c) for c in kids(tags['Events'])] if 'Events' in tags else []
        if not evs:
            rep.err(rn, t, 'no <Events>: nothing to choose')
        if 'BuildingsRequired' in tags and txt(tags.get('iNumBuildings')) in (None, '', '0') and txt(tags.get('iNumBuildingsGlobal')) in (None, '', '0'):
            rep.err(rn, t, 'BuildingsRequired is ignored unless iNumBuildings >= 1')
        if 'UnitsRequired' in tags and txt(tags.get('iNumUnits')) in (None, '', '0'):
            rep.err(rn, t, 'UnitsRequired is ignored unless iNumUnits >= 1')
        plotty = any(k in tags for k in ('iNumPlotsRequired', 'FeaturesRequired', 'TerrainsRequired', 'ImprovementsRequired', 'BonusesRequired', 'RoutesRequired'))
        if not plotty and txt(tags.get('bShowPlot')) != '0':
            rep.warn(rn, t, 'no plot requirement but bShowPlot is not 0 (core sets <bShowPlot>0 on such triggers)')
        if 'TriggerTexts' not in tags:
            rep.err(rn, t, 'no <TriggerTexts>: the popup would have no body text')
        # a trigger has a city in its data when it picks one, or when it picks a plot: CvPlayer::initTriggeredData then
        # records the player's nearest city (CvPlayer.cpp 21106-21109), and canDoEvent / applyEvent use that city for
        # city effects (21528-21535, 22032-22035) - the round-5 exploration races grant their trophies that way
        pick = txt(tags.get('bPickCity')) == '1' or txt(tags.get('iNumPlotsRequired')) not in (None, '', '0')
        always = False
        for e in evs:
            used.add(e)
            ei = events.get(e)
            if ei is None:
                if e not in R['types']:
                    rep.err(rn, t, 'event %s is not defined' % e)
                continue
            et = ei['tags']
            if txt(et.get('bPickCity')) == '1' and not pick:
                rep.err(rn, t, 'choice %s has bPickCity 1 but the trigger does not pick a city' % e)
            gold = int(txt(et.get('iGold')) or 0) + min(0, int(txt(et.get('iRandomGold')) or 0))
            if gold >= 0 and 'PrereqTech' not in et and 'iTechPercent' not in et and 'iSpaceProductionMod' not in et:
                always = True
        if evs and not always:
            rep.err(rn, t, 'no always-available choice (every choice costs gold or has a prerequisite): the popup may never appear')
    for e, info in events.items():
        rn, tags = info['file'], info['tags']
        for need in ('Description', 'Button', 'iAIValue'):
            if need not in tags:
                rep.err(rn, e, 'missing <%s>' % need)
        if txt(tags.get('bPickCity')) != '1':
            for ce in CITY_EFFECTS:
                if ce in tags and _nonzero(tags[ce]):
                    rep.err(rn, e, 'city effect <%s> needs <bPickCity>1 on the event (and on its trigger)' % ce)
        g = int(txt(tags.get('iGold')) or 0)
        rg = int(txt(tags.get('iRandomGold')) or 0)
        if (g != 0 or rg != 0) and txt(tags.get('bGameSpeedScale')) != '1':
            rep.warn(rn, e, 'gold amount without <bGameSpeedScale>1')
        for blk in ('AdditionalEvents', 'ClearEvents'):
            if blk in tags:
                for c in tags[blk].iter():
                    if ln(c) == 'Event':
                        used.add(txt(c))
                        if txt(c) not in events and txt(c) not in R['types']:
                            rep.err(rn, e, '%s refers to undefined event %s' % (blk, txt(c)))
    for e, info in events.items():
        if e not in used:
            rep.warn(info['file'], e, 'event is not offered by any trigger nor reached through AdditionalEvents')
    for t, info in triggers.items():
        if 'PrereqEvents' in info['tags']:
            for c in info['tags']['PrereqEvents'].iter():
                if ln(c) == 'Event' and txt(c) not in events and txt(c) not in R['types']:
                    rep.err(info['file'], t, 'PrereqEvents refers to undefined event %s' % txt(c))


# ---------------------------------------------------------------------------------- leaders and civilizations
_core_cache = {}


def _core_infos(fname, tag):
    """Live core entries of one Civilizations file (parsed once; comments dropped)."""
    if fname not in _core_cache:
        path = os.path.join(ASSETS, 'XML', 'Civilizations', fname)
        root = etree.parse(path, etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
        d = {}
        for e in root.iter():
            if ln(e) == tag:
                tn = [c for c in kids(e) if ln(c) == 'Type']
                if tn:
                    d[txt(tn[0])] = e
        _core_cache[fname] = d
    return _core_cache[fname]


def core_civs():
    """Type -> {'civics': [...], 'leaders': [...]} for every civilization of the core CIV4CivilizationInfos.xml."""
    if 'civs' not in _core_cache:
        out = {}
        for t, e in _core_infos('CIV4CivilizationInfos.xml', 'CivilizationInfo').items():
            civics, leaders = [], []
            for c in kids(e):
                if ln(c) == 'InitialCivics':
                    civics = [txt(x) for x in kids(c)]
                elif ln(c) == 'Leaders':
                    leaders = [txt(y) for x in kids(c) for y in kids(x) if ln(y) == 'LeaderName']
            out[t] = {'civics': civics, 'leaders': leaders}
        _core_cache['civs'] = out
    return _core_cache['civs']


def core_negative_traits():
    if 'neg' not in _core_cache:
        neg = set()
        for t, e in _core_infos('CIV4TraitInfos.xml', 'TraitInfo').items():
            b = [c for c in kids(e) if ln(c) == 'bNegativeTrait']
            if b and txt(b[0]) == '1':
                neg.add(t)
        _core_cache['neg'] = neg
    return _core_cache['neg']


MUSIC_BLOCKS = ('DiplomacyIntroMusicPeace', 'DiplomacyMusicPeace', 'DiplomacyIntroMusicWar', 'DiplomacyMusicWar')
CULTURE_LINK_PY = os.path.join(ASSETS, 'Python', 'EntryPoints', 'CvCultureLinkInterface.py')


def _leader_names(info):
    out = []
    if 'Leaders' in info['tags']:
        for x in kids(info['tags']['Leaders']):
            for y in kids(x):
                if ln(y) == 'LeaderName':
                    out.append(txt(y))
    return out


def check_civ_merge(t, info, rep):
    """A same-Type CivilizationInfo in a module is merged into the live entry by CvCivilizationInfo::copyNonDefaults
    (CvXMLLoadUtilitySet.cpp SetGlobalClassInfo, case 5-2): absent fields are copied from the core entry and the Leaders
    flags are OR-ed, so the entry only needs the added Leaders. Two DLL facts make InitialCivics mandatory:
    an entry without it leaves m_piCivilizationInitialCivics NULL, and the copy loop (CvInfos.cpp ~10991) tests
    m_pbCivilizationDisableTechs instead of that array, re-allocating it on every civic option - only the last option
    would survive. Restating the full core list makes every option non-default so the loop never runs."""
    rn, tags = info['file'], info['tags']
    core = core_civs()[t]
    for name in tags:
        if name not in ('Type', 'InitialCivics', 'Leaders'):
            rep.err(rn, t, 'merge entry for a live civilization may only hold Type, InitialCivics and Leaders (found <%s>)' % name)
    if 'InitialCivics' not in tags:
        rep.err(rn, t, 'merge entry without <InitialCivics>: copyNonDefaults would keep only the last civic option (DLL bug) - restate the core list')
    else:
        mine = [txt(x) for x in kids(tags['InitialCivics'])]
        if sorted(mine) != sorted(core['civics']):
            rep.err(rn, t, 'merge entry <InitialCivics> differs from the core list %s (it would replace it)' % ', '.join(core['civics']))
    names = _leader_names(info)
    if not names:
        rep.err(rn, t, 'merge entry adds no <Leaders>')
    for n in names:
        if n in core['leaders']:
            rep.warn(rn, t, '%s is already a leader of this civilization in the core file' % n)


def check_leaders_civs(leaders, civs, merges, misc, R, rep, ext=None):
    if not (leaders or civs or merges):
        return
    tsv_coords = (ext or {}).get('coords', {})
    leader_art = misc.get('LeaderheadArtInfo', {})
    civ_art = misc.get('CivilizationArtInfo', {})
    listed = collections.defaultdict(list)
    for t, info in list(civs.items()) + list(merges.items()):
        for n in _leader_names(info):
            listed[n].append(t)
    for t, info in merges.items():
        check_civ_merge(t, info, rep)
    neg = core_negative_traits()
    used_leader_art, used_civ_art = set(), set()
    for t, info in leaders.items():
        rn, tags = info['file'], info['tags']
        for need in ('Description', 'Civilopedia', 'ArtDefineTag', 'Traits', 'Flavors', 'FavoriteCivic', 'FavoriteReligion') + MUSIC_BLOCKS:
            if need not in tags:
                rep.err(rn, t, 'missing <%s> (every live leader has it)' % need)
        if not listed.get(t):
            rep.err(rn, t, 'leader is not listed in the <Leaders> of any staged civilization: nobody could ever play it')
        art = txt(tags.get('ArtDefineTag'))
        if art:
            used_leader_art.add(art)
            if art not in leader_art and art not in R['types']:
                rep.err(rn, t, 'ArtDefineTag %s is not defined by any staged *_CIV4ArtDefines_Leaderhead.xml' % art)
        fc = txt(tags.get('FavoriteCivic'))
        if fc and fc != 'NONE' and not fc.startswith('CIVIC_'):
            rep.err(rn, t, '<FavoriteCivic> %s is not a civic' % fc)
        fr = txt(tags.get('FavoriteReligion'))
        if fr and fr != 'NONE' and not fr.startswith('RELIGION_'):
            rep.err(rn, t, '<FavoriteReligion> %s is not a religion' % fr)
        if 'Traits' in tags:
            tl = []
            for x in kids(tags['Traits']):
                tt = [txt(y) for y in kids(x) if ln(y) == 'TraitType']
                bt = [txt(y) for y in kids(x) if ln(y) == 'bTrait']
                if tt and (not bt or bt[0] == '1'):
                    tl.append(tt[0])
            base = [x for x in tl if not (x.endswith('1') and x[:-1] in tl)]
            twins = [x for x in tl if x.endswith('1') and x[:-1] in tl]
            for b in base:
                if b + '1' in R['types'] and b + '1' not in tl:
                    rep.err(rn, t, 'trait %s without its twin %s1: the leader would lose it under Developing Leaders (iLinePriority)' % (b, b))
            if len(base) != 3 or len(twins) != 3:
                rep.warn(rn, t, 'live leaders carry 3 traits plus their 3 developing-leaders twins (found %d + %d)' % (len(base), len(twins)))
            nneg = sum(1 for b in base if b in neg)
            if nneg != 1:
                rep.warn(rn, t, 'live leaders have two positive traits and exactly one negative one (found %d negative)' % nneg)
        for blk in MUSIC_BLOCKS:
            if blk in tags and len(kids(tags[blk])) == 0:
                rep.err(rn, t, '<%s> is empty' % blk)
    common = collections.Counter(tuple(sorted(v['civics'])) for v in core_civs().values() if v['civics']).most_common(1)
    common = list(common[0][0]) if common else []
    try:
        culture_link = open(CULTURE_LINK_PY, encoding='latin-1').read()
    except IOError:
        culture_link = None
    for t, info in civs.items():
        rn, tags = info['file'], info['tags']
        for need in ('Description', 'ShortDescription', 'Adjective', 'Civilopedia', 'DefaultPlayerColor', 'ArtDefineTag',
                     'ArtStyleType', 'UnitArtStyleType', 'bPlayable', 'bAIPlayable', 'Cities', 'FreeBuildings', 'InitialCivics', 'Leaders'):
            if need not in tags:
                rep.err(rn, t, 'missing <%s>' % need)
        if not _leader_names(info):
            rep.err(rn, t, 'civilization without a leader')
        for n in _leader_names(info):
            if n not in leaders and n not in R['types']:
                rep.err(rn, t, 'leader %s does not exist' % n)
        cities = [txt(x) for x in kids(tags['Cities'])] if 'Cities' in tags else []
        if len(cities) < 30:
            rep.warn(rn, t, 'only %d city names (live civilizations have 37 to 93)' % len(cities))
        dup = [c for c, n in collections.Counter(cities).items() if n > 1]
        if dup:
            rep.err(rn, t, 'city name key used twice: %s' % ', '.join(dup))
        fb = [txt(x) for x in kids(tags['FreeBuildings'])] if 'FreeBuildings' in tags else []
        if 'BUILDING_PALACE' not in fb:
            rep.warn(rn, t, 'no BUILDING_PALACE in <FreeBuildings> (every playable live civilization has it)')
        if not any(b.startswith('BUILDING_C_N_') for b in fb):
            rep.warn(rn, t, 'no regional culture building BUILDING_C_N_* / C_AC_* in <FreeBuildings>')
        ic = [txt(x) for x in kids(tags['InitialCivics'])] if 'InitialCivics' in tags else []
        if common and sorted(ic) != common:
            rep.warn(rn, t, '<InitialCivics> differs from the list every live civilization uses')
        art = txt(tags.get('ArtDefineTag'))
        if art:
            used_civ_art.add(art)
            if art not in civ_art and art not in R['types']:
                rep.err(rn, t, 'ArtDefineTag %s is not defined by any staged *_CIV4ArtDefines_Civilization.xml' % art)
        pc = txt(tags.get('DefaultPlayerColor'))
        if pc and pc not in misc.get('PlayerColorInfo', {}) and pc not in R['types']:
            rep.err(rn, t, 'DefaultPlayerColor %s is not defined' % pc)
        if culture_link is not None and ('"%s"' % t) not in culture_link:
            if t in tsv_coords:
                pass    # round 6: a staged core_patch_<XX>.tsv row; tools/core_patch.py adds the line at install
            else:
                rep.warn(rn, t, 'not in CvCultureLinkInterface.InitCoordinatesDictionary: with Culturally Linked Starts the '
                                'lookup raises KeyError - add a "coord" row to the batch\'s core_patch_<B>.tsv '
                                '(tools/core_patch.py applies it at install)')
    for t, info in leader_art.items():
        if t not in used_leader_art:
            rep.warn(info['file'], t, 'leader art define not used by any staged leader')
    for t, info in civ_art.items():
        if t not in used_civ_art:
            rep.warn(info['file'], t, 'civilization art define not used by any staged civilization')
    for t, info in misc.get('ColorVal', {}).items():
        for ch_ in ('fRed', 'fGreen', 'fBlue', 'fAlpha'):
            v = txt(info['tags'].get(ch_))
            try:
                ok = v is not None and 0.0 <= float(v) <= 1.0
            except ValueError:
                ok = False
            if not ok:
                rep.err(info['file'], t, '<%s> must be a number from 0 to 1 (found %s)' % (ch_, v))


# ---------------------------------------------------------------------------------- round 6: cross-batch knowledge
# HZ_STAGING (proofs only, e.g. tools/r7_selftest.py): another folder to read the other staged batches from
STAGING = os.environ.get('HZ_STAGING') or os.path.join(os.path.dirname(HERE), 'staging')
BATCH_DIR = re.compile(r'^[A-Z]{2}$')
PYTHON_HOOKS = ('PythonCanDo', 'PythonCanDoCity', 'PythonCanDoUnit', 'PythonCallback', 'PythonHelp', 'PythonExpireCheck')
REI_PY = os.path.join(ASSETS, 'Python', 'EntryPoints', 'CvRandomEventInterface.py')
_hook_scripts = []     # the staged core-patch scripts (staging/<XX>/_work/apply_core_patch_*.py)


def _read_core_patch_tsv(path, out, coords):
    """Rows 'coord <CIVILIZATION> <lat> <lon>' / 'female <LEADER>' (tab- or blank-separated) -> out list, coords dict."""
    for i, line in enumerate(open(path, encoding='utf-8-sig'), 1):
        s = line.strip()
        if not s or s.startswith('#'):
            continue
        parts = s.split()
        out.append((i, parts))
        if parts[0].lower() == 'coord' and len(parts) >= 2:
            coords.setdefault(parts[1], (parts[2:], path))


def external_defs(files, R):
    """Types, text keys and referenced text keys of every staged batch (HorizonsDev/staging/<XX>) whose files are not
    part of this run. A staged file is skipped when it is validated now or a file of the same name is (final/ holds
    copies of the staged files under their own names), so validating final/ adds nothing from staging."""
    mine_abs = set(os.path.normcase(os.path.abspath(p)) for p in files)
    mine_names = set(os.path.basename(p).lower() for p in files)
    out = {'types': {}, 'kind': {}, 'texts': {}, 'text_refs': set(), 'batches': [], 'art_bases': [], 'coords': {},
           'features': set(), 'prereq': {}}     # prereq (round 7): PrereqTech of the other batches' buildings and units
    if not os.path.isdir(STAGING):
        return out
    fin = os.path.normcase(os.path.join(os.path.dirname(HERE), 'final')) + os.sep
    # final/ is the complete assembled pack: a batch that is staged but was not gathered must not count as known there
    # (its core-patch rows and Python hook scripts still do: the installer applies them from staging)
    skip_xml = any(p.startswith(fin) for p in mine_abs)
    for b in sorted(os.listdir(STAGING)):
        bdir = os.path.join(STAGING, b)
        if not BATCH_DIR.match(b) or not os.path.isdir(bdir):
            continue
        if os.path.isdir(os.path.join(bdir, 'Assets')):
            out['art_bases'].append(os.path.join(bdir, 'Assets'))
        for f in sorted(os.listdir(bdir)):
            if f.lower().startswith('core_patch_') and f.lower().endswith('.tsv'):
                _read_core_patch_tsv(os.path.join(bdir, f), [], out['coords'])
        wdir = os.path.join(bdir, '_work')
        if os.path.isdir(wdir):
            for f in sorted(os.listdir(wdir)):
                if f.lower().startswith('apply_core_patch_') and f.lower().endswith('.py'):
                    _hook_scripts.append(os.path.join(wdir, f))
        used = False
        for sub in (os.path.join('Modules', 'Horizons'), os.path.join('XML', 'GameText', 'Modules', 'Horizons')):
            d = os.path.join(bdir, sub)
            if skip_xml or not os.path.isdir(d):
                continue
            for f in sorted(os.listdir(d)):
                p = os.path.join(d, f)
                if not f.lower().endswith('.xml') or os.path.normcase(os.path.abspath(p)) in mine_abs or f.lower() in mine_names:
                    continue
                k = kind_of(p)
                if k is None:
                    continue
                try:
                    root = etree.parse(p, etree.XMLParser(remove_comments=True, resolve_entities=False, huge_tree=True)).getroot()
                except (etree.XMLSyntaxError, OSError):
                    # another batch's file that cannot be read right now (its generator may be rewriting it while
                    # many validators run side by side): its Types are simply not known to this run
                    out.setdefault('unreadable', []).append(os.path.relpath(p, STAGING))
                    continue
                used = True
                if k == 'TEXT':
                    for t in root.iter():
                        if ln(t) == 'TEXT':
                            tg = [txt(c) for c in kids(t) if ln(c) == 'Tag']
                            if tg and tg[0]:
                                out['texts'].setdefault(tg[0], b)
                    continue
                for el in root.iter():
                    v = txt(el) if ln(el) is not None and not len(el) else None
                    if v and v.startswith('TXT_KEY_'):
                        out['text_refs'].add(v)
                if f.lower().startswith('zdepend') or k in ('HintInfo', 'AutomateInfo'):
                    continue
                for el in root.iter():
                    if ln(el) != k:
                        continue
                    tn = [c for c in kids(el) if ln(c) == 'Type']
                    if tn and txt(tn[0]) and txt(tn[0]) not in R['types']:
                        out['types'].setdefault(txt(tn[0]), b)
                        out['kind'].setdefault(txt(tn[0]), k)
                        if k == 'FeatureInfo':
                            out['features'].add(txt(tn[0]))
                        if k in ('BuildingInfo', 'UnitInfo'):
                            pq = [txt(c) for c in kids(el) if ln(c) == 'PrereqTech']
                            out['prereq'].setdefault(txt(tn[0]), pq[0] if pq else None)
        if used:
            out['batches'].append(b)
    if skip_xml:
        out['art_bases'] = []      # final/ must carry its own art (final/Assets is found from the root itself)
    return out


_live_rei = []


def python_hook_known(name):
    """A top-level function of CvRandomEventInterface.py after every staged core-patch script has been applied to a
    scratch copy of the mod's own Python (pre-pack originals; integrate.patched_hooks asks the patches themselves, so
    a function only an older patch version or a failing patch would add does not count)."""
    if not _live_rei:
        sys.path.insert(0, HERE)
        import integrate
        before, after, codes = integrate.patched_hooks(sorted(set(_hook_scripts)))
        _live_rei.append(after)
        _live_rei.append([s for s, rc in codes if rc != 0 and not str(rc).startswith('skipped')])
    if name in _live_rei[0]:
        return True
    return False


def check_core_patch_tsv(roots, civs, leaders, ext, R, rep):
    """The core_patch_<B>.tsv of each validated batch folder: rows tools/core_patch.py will apply at install."""
    for r in roots:
        if not os.path.isdir(r):
            continue
        for f in sorted(os.listdir(r)):
            if not (f.lower().startswith('core_patch_') and f.lower().endswith('.tsv')):
                continue
            rows = []
            _read_core_patch_tsv(os.path.join(r, f), rows, {})
            seen = set()
            for i, parts in rows:
                where = 'line %d' % i
                kind = parts[0].lower()
                if kind == 'coord':
                    if len(parts) != 4:
                        rep.err(f, where, 'coord row needs: coord <CIVILIZATION Type> <latitude> <longitude>')
                        continue
                    t = parts[1]
                    if t in seen:
                        rep.err(f, where, '%s listed twice' % t)
                    seen.add(t)
                    if not t.startswith('CIVILIZATION_') or (t not in civs and t not in R['types']):
                        rep.err(f, where, '%s is not a staged or live civilization' % t)
                    try:
                        lat, lon = float(parts[2]), float(parts[3])
                        if not (-90 <= lat <= 90 and -180 <= lon <= 180):
                            rep.err(f, where, 'coordinates out of range: %s %s' % (parts[2], parts[3]))
                    except ValueError:
                        rep.err(f, where, 'latitude / longitude are not numbers: %s %s' % (parts[2], parts[3]))
                elif kind == 'female':
                    if len(parts) != 2:
                        rep.err(f, where, 'female row needs: female <LEADER Type>')
                        continue
                    t = parts[1]
                    if t in seen:
                        rep.err(f, where, '%s listed twice' % t)
                    seen.add(t)
                    if not t.startswith('LEADER_') or (t not in leaders and t not in R['types']):
                        rep.err(f, where, '%s is not a staged or live leader' % t)
                else:
                    rep.err(f, where, 'unknown row kind %r (coord | female)' % parts[0])
            for t in civs:
                if t not in seen and t not in ext['coords']:
                    pass        # reported by check_leaders_civs when the live table lacks it too


# ---------------------------------------------------------------------------------- round 6: natural wonders
FEATURE_TAGS_GUIDE = set(['Type', 'Description', 'Civilopedia', 'ArtDefineTag', 'YieldChanges', 'iMovement', 'iSeeThrough',
                          'bNoCity', 'bNoImprovement', 'bNoBonus', 'bNukeImmune', 'bIgnoreTerrainCulture', 'TerrainBooleans',
                          'WorldSoundscapeAudioScript', 'bRequiresFlatlands', 'bNoCoast', 'bCoastalOnly', 'bNoRiver',
                          'iAppearance', 'iDefense', 'iHealthPercent', 'bCountsAsPeak', 'iTurnDamage', 'PropertyManipulators'])
FEATURE_FORBIDDEN = {'iDisappearance': 'the wonder would vanish at random', 'iGrowth': 'the wonder would grow onto neighbours',
                     'iSpread': 'the wonder would spread', 'bImpassable': 'the plot would become impassable',
                     'bAddsFreshWater': 'it only misleads in this DLL (coordinator decision 2026-11-13)'}
FEATURE_ONE = ('iSeeThrough', 'bNoCity', 'bNoImprovement', 'bNoBonus', 'bNukeImmune', 'bIgnoreTerrainCulture')
OFF_MAP_CATS = set(['MAPCATEGORY_GALACTIC', 'MAPCATEGORY_INTERSTELLAR', 'MAPCATEGORY_MILKY_WAY', 'MAPCATEGORY_UNIVERSAL',
                    'MAPCATEGORY_DISTANT', 'MAPCATEGORY_HYPERSPACE'])
# background space of the Sol map (not a body); a comet / Kuiper-belt wonder may combine these
SPACE_BACKGROUND = set(['TERRAIN_INNER_SOLAR_SYSTEM', 'TERRAIN_OUTER_SOLAR_SYSTEM', 'TERRAIN_TRANSNEPTUNIAN_SPACE',
                        'TERRAIN_CISLUNAR_SPACE', 'TERRAIN_KUIPER_BELT_OBJECT', 'TERRAIN_ASTEROID_SURFACE'])
_terrains = {}


def live_terrains():
    """TERRAIN_* -> {'cats': [...], 'imp': bool} from the core and the Pepper2000 terrain files."""
    if not _terrains:
        for p in (os.path.join(ASSETS, 'XML', 'Terrain', 'CIV4TerrainInfos.xml'),
                  os.path.join(ASSETS, 'Modules', 'Pepper2000', 'P2K_CIV4TerrainInfos.xml')):
            root = etree.parse(p, etree.XMLParser(remove_comments=True, huge_tree=True)).getroot()
            for e in root.iter():
                if ln(e) != 'TerrainInfo':
                    continue
                tn = [c for c in kids(e) if ln(c) == 'Type']
                if not tn:
                    continue
                cats = [txt(c) for c in e.iter() if ln(c) == 'MapCategoryType']
                imp = [c for c in kids(e) if ln(c) == 'bImpassable' and txt(c) == '1']
                _terrains[txt(tn[0])] = {'cats': cats, 'imp': bool(imp)}
    return _terrains


def terrain_body(t, info):
    """'earth', 'space' (background), 'offmap', or the body's name derived from the terrain."""
    cats = set(info['cats'])
    if 'MAPCATEGORY_EARTH' in cats:
        return 'earth'
    if cats & OFF_MAP_CATS:
        return 'offmap'
    if t in SPACE_BACKGROUND:
        return 'space'
    n = t[len('TERRAIN_'):]
    for pref, body in (('LUNAR_', 'Moon'), ('GREEN_MOON', 'Moon'), ('MARTIAN_', 'Mars'), ('GREEN_MARS', 'Mars'),
                       ('VENUS', 'Venus'), ('METHANE_OCEAN', 'Titan')):
        if n.startswith(pref):
            return body
    return n.title()


def _words(s):
    s = re.sub(r'\[[^\]]*\]', ' ', s or '')
    return len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'\-]*", s))


def nif_textures(path):
    """Texture file names stored in a NIF (NiSourceTexture keeps the external file name as a plain string)."""
    raw = open(path, 'rb').read()
    return sorted(set(m.decode('latin-1') for m in re.findall(rb'[\x21-\x7e][\x20-\x7e]{1,200}?\.(?:dds|tga|bmp)', raw, re.I)))


def check_features(misc, staged_text, ext, R, rep):
    feats = misc.get('FeatureInfo', {})
    arts = misc.get('FeatureArtInfo', {})
    movies = misc.get('MovieArtInfo', {})
    if not feats and not arts:
        return
    ext_art = set(t for t, k in ext['kind'].items() if k == 'FeatureArtInfo')
    terr = live_terrains()
    pending = collections.Counter()
    used_art = set()
    for t, info in sorted(feats.items()):
        rn, tags = info['file'], info['tags']
        m = re.match(r'^FEATURE_PLATY_HZ_NW_([A-Z0-9]+(?:_[A-Z0-9]+)*)$', t)
        if not m:
            rep.err(rn, t, 'Type must be FEATURE_PLATY_HZ_NW_<NAME> (the map script needs _PLATY_; tools derive art names from NW_<NAME>)')
            name = t.split('_PLATY_', 1)[-1]
            if name.startswith('HZ_'):
                name = name[3:]
            if name.startswith('NW_'):
                name = name[3:]
        else:
            name = m.group(1)
        for tag, want in (('Description', 'TXT_KEY_FEATURE_HZ_NW_' + name), ('Civilopedia', 'TXT_KEY_FEATURE_HZ_NW_%s_PEDIA' % name),
                          ('ArtDefineTag', 'ART_DEF_FEATURE_HZ_NW_' + name)):
            v = txt(tags.get(tag))
            if v is None:
                rep.err(rn, t, 'missing <%s> (%s)' % (tag, want))
            elif v != want:
                rep.err(rn, t, '<%s> is %s; the naming rule (ROUND6_GUIDE) needs %s' % (tag, v, want))
        for tag, why in FEATURE_FORBIDDEN.items():
            if tag in tags:
                rep.err(rn, t, '<%s> is forbidden on a natural wonder (%s)' % (tag, why))
        # bench finding (2026-11-13): CvGame::normalizeAddExtras plants around every start the first feature by index
        # with iAppearance > -1 and food + production > 0 (default iAppearance 0) - the Maelstrom appeared 17 times
        if txt(tags.get('iAppearance')) != '-1':
            rep.err(rn, t, '<iAppearance>-1</iAppearance> is required (found %s): otherwise normalizeAddExtras plants '
                           'copies of the wonder around the starting positions' % (txt(tags.get('iAppearance')) or 'none'))
        for tag in tags:
            if tag not in FEATURE_TAGS_GUIDE and tag not in FEATURE_FORBIDDEN:
                rep.warn(rn, t, '<%s> is not in the round-6 tag list (ROUND6_GUIDE, natural wonders rule 2)' % tag)
        for tag in FEATURE_ONE:
            if txt(tags.get(tag)) != '1':
                rep.warn(rn, t, '<%s>1 expected (every live natural wonder has it)' % tag)
        mv = txt(tags.get('iMovement'))
        if mv not in ('1', '2'):
            rep.warn(rn, t, '<iMovement> should be 1 or 2 (found %s)' % mv)
        # terrains
        tl = []
        if 'TerrainBooleans' in tags:
            for tb in kids(tags['TerrainBooleans']):
                tt = [txt(c) for c in kids(tb) if ln(c) == 'TerrainType']
                bt = [txt(c) for c in kids(tb) if ln(c) == 'bTerrain']
                if not tt:
                    continue
                if not bt or bt[0] != '1':
                    rep.warn(rn, t, 'TerrainBoolean %s without <bTerrain>1 has no effect' % tt[0])
                    continue
                tl.append(tt[0])
        if not tl:
            rep.err(rn, t, 'no <TerrainBooleans>: the map script can never place the wonder')
        for d in [x for x, n in collections.Counter(tl).items() if n > 1]:
            rep.warn(rn, t, 'terrain %s listed twice' % d)
        bodies = set()
        water = land = 0
        for x in tl:
            ti = terr.get(x)
            if ti is None:
                rep.err(rn, t, 'unknown terrain %s' % x)
                continue
            if x in ('TERRAIN_SUN', 'TERRAIN_ORBIT') or ti['imp']:
                rep.err(rn, t, '%s is impassable terrain: a feature without bImpassable would open the plot (ENGINE_FACTS_R6 A6)' % x)
                continue
            if x in ('TERRAIN_PEAK', 'TERRAIN_HILL', 'TERRAIN_NONE'):
                rep.err(rn, t, '%s is not a placeable terrain (peaks are never accepted; use bCountsAsPeak on flat land)' % x)
                continue
            b = terrain_body(x, ti)
            if b == 'offmap':
                rep.warn(rn, t, '%s belongs to a map that is no longer in use (faster-than-light content was removed)' % x)
            bodies.add(b)
            if 'MAPCATEGORY_AQUATIC' in ti['cats']:
                water += 1
            else:
                land += 1
        if 'earth' in bodies and len(bodies - set(['earth'])):
            rep.err(rn, t, 'Earth terrains mixed with space terrains (%s)' % ', '.join(sorted(bodies - set(['earth']))))
        real = bodies - set(['earth', 'space', 'offmap'])
        if len(real) > 1 or (real and 'space' in bodies):
            rep.warn(rn, t, 'terrains of more than one body (%s): one wonder, one body (ROUND6_GUIDE rule 5)' % ', '.join(sorted(bodies)))
        if water and land:
            rep.warn(rn, t, 'both water and land terrains listed: the wonder may land on either')
        space = bool(bodies) and 'earth' not in bodies
        # yields
        ys = None
        if 'YieldChanges' in tags:
            vals = [txt(c) for c in kids(tags['YieldChanges'])]
            try:
                ys = [int(v) for v in vals]
            except (TypeError, ValueError):
                rep.err(rn, t, '<YieldChanges> values must be integers (found %s)' % ', '.join(map(str, vals)))
            if ys is not None and len(ys) != 3:
                rep.err(rn, t, '<YieldChanges> needs exactly three values: food, production, commerce (found %d)' % len(ys))
                ys = None
        if ys is not None and ys[0] + ys[1] < 1:
            rep.err(rn, t, 'food + production yield must be at least 1 (found %d + %d): normalizeRemoveBadFeatures '
                           'deletes a feature with neither near the starting positions' % (ys[0], ys[1]))
        elif ys is None and 'YieldChanges' not in tags:
            rep.err(rn, t, 'no <YieldChanges>: food + production must be at least 1 (normalizeRemoveBadFeatures deletes '
                           'a feature with neither near the starting positions)')
        if ys is not None:
            if min(ys) < 0:
                rep.warn(rn, t, 'negative yield %s' % ys)
            tot = sum(ys)
            peak = txt(tags.get('bCountsAsPeak')) == '1'
            lo, hi = (3, 6) if space else (2, 6 if peak else 5)
            if not lo <= tot <= hi:
                rep.warn(rn, t, 'plot yield total %d (food %d, production %d, commerce %d) outside the guide\'s %d-%d for %s wonders'
                         % (tot, ys[0], ys[1], ys[2], lo, hi, 'space' if space else ('peak-like Earth' if peak else 'Earth')))
        # popup text
        ped = txt(tags.get('Civilopedia'))
        if ped in staged_text:
            n = _words(staged_text[ped][0])
            if not 70 <= n <= 120:
                rep.warn(rn, t, 'Civilopedia text has %d words; the discovery popup wants 70 to 120 (ROUND6_GUIDE rule 4)' % n)
        # art define and discovery picture
        art = txt(tags.get('ArtDefineTag'))
        if art:
            used_art.add(art)
            if art not in arts and art not in ext_art:
                if arts:
                    rep.err(rn, t, 'ArtDefineTag %s is not defined by any feature art-define file of this run' % art)
                else:
                    pending[rn] += 1
        if movies and ('ART_DEF_MOVIE_' + t.split('_PLATY_', 1)[-1]) not in movies:
            rep.err(rn, t, 'no movie art define ART_DEF_MOVIE_%s: the discovery popup would not appear (CvWonderMovieScreen)'
                    % t.split('_PLATY_', 1)[-1])
    for rn, n in sorted(pending.items()):
        rep.warn(rn, '', '%d feature art defines are not staged yet (art3d/pack_models.py writes the batch\'s '
                         '*_CIV4ArtDefines_Feature.xml; assemble.py runs it before gather)' % n)
    all_feats = set(feats) | ext['features']
    for t, info in sorted(arts.items()):
        rn, tags = info['file'], info['tags']
        if t not in used_art and ('FEATURE_PLATY_' + t[len('ART_DEF_FEATURE_'):]) not in all_feats:
            rep.warn(rn, t, 'feature art define not used by any staged feature')
        models = [txt(c) for pth, c in paths_of(info['el']) if ln(c) == 'ModelFile' and txt(c)]
        own = any('/horizons/' in m.replace('\\', '/').lower() for m in models)
        for tag, want in (('TileArtType', 'TILE_ART_TYPE_NONE'), ('LightType', 'LIGHT_TYPE_SUN'), ('bAnimated', '0')):
            if tag == 'bAnimated' and not own:
                continue        # a fallback entry on a game model keeps that model's own bAnimated (pack_models.py)
            if txt(tags.get(tag)) != want:
                rep.warn(rn, t, '<%s> is %s; every live natural wonder uses %s' % (tag, txt(tags.get(tag)), want))
        for pth, c in paths_of(info['el']):
            if ln(c) != 'ModelFile' or not txt(c):
                continue
            p = art_file(txt(c))
            if p is None:
                continue        # in the game's packed art (or missing: reported by the generic art-file check)
            folder = os.path.dirname(p)
            have = dict((f.lower(), f) for f in os.listdir(folder))
            for tex in nif_textures(p):
                base = tex.replace('\\', '/').split('/')[-1].lower()
                if base in have:
                    continue
                if art_file(tex) is None and art_file('art/' + tex) is None and tex.replace('\\', '/').lower() not in R['art']:
                    rep.err(rn, t, 'texture %s named in %s is missing (expected beside the model)' % (tex, txt(c)))


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
