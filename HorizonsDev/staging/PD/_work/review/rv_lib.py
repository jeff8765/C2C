# -*- coding: utf-8 -*-
"""Independent reviewer library (read-only on the mod). Loads merged infos of many kinds."""
import os, sys, re, collections
HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
sys.path.insert(0, os.path.join(S, 'survey'))
import c2c_model as M
from lxml import etree

MOD = M.MOD
XML = M.XML
GUIDE = os.path.join(S, 'staging', 'PD', 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_PD_CIV4GameText.xml')

m = M.build()
leaves = m.leaves


def core_files(sub, exact, suffix):
    d = os.path.join(XML, sub)
    out = []
    for f in sorted(os.listdir(d), key=lambda s: s.upper()):
        fl = f.lower()
        if fl == exact.lower() or fl.endswith(suffix.lower()):
            out.append(os.path.join(d, f))
    # exact first
    out.sort(key=lambda p: (0 if os.path.basename(p).lower() == exact.lower() else 1, p.upper()))
    return out


def load_kind(sub, exact, info_tag):
    suffix = '_' + exact
    files = core_files(sub, exact, suffix)
    for d in leaves:
        files += M.files_matching(d, suffix)
    merged, log = M.load_infos(files, info_tag)
    return merged, log, files


units, units_log, unit_files = load_kind('Units', 'CIV4UnitInfos.xml', 'UnitInfo')
improvements, imp_log, imp_files = load_kind('Terrain', 'CIV4ImprovementInfos.xml', 'ImprovementInfo')
terrains, ter_log, ter_files = load_kind('Terrain', 'CIV4TerrainInfos.xml', 'TerrainInfo')
features, fea_log, fea_files = load_kind('Terrain', 'CIV4FeatureInfos.xml', 'FeatureInfo')
bonuses, bon_log, bon_files = load_kind('Terrain', 'CIV4BonusInfos.xml', 'BonusInfo')
builds, bld_log, bld_files = load_kind('Units', 'CIV4BuildInfos.xml', 'BuildInfo')
civics, civ_log, civ_files = load_kind('Civilizations', 'CIV4CivicInfos.xml', 'CivicInfo')
civicopts, co_log, co_files = load_kind('Civilizations', 'CIV4CivicOptionInfos.xml', 'CivicOptionInfo')
victories, vic_log, vic_files = load_kind('GameInfo', 'CIV4VictoryInfo.xml', 'VictoryInfo')
worlds, w_log, w_files = load_kind('GameInfo', 'CIV4WorldInfo.xml', 'WorldInfo')
missions, mi_log, mi_files = load_kind('Units', 'CIV4MissionInfos.xml', 'MissionInfo')
outcomes, oc_log, oc_files = load_kind('GameInfo', 'CIV4OutcomeInfos.xml', 'OutcomeInfo')
specialists, sp_log, sp_files = load_kind('GameInfo', 'CIV4SpecialistInfos.xml', 'SpecialistInfo')
mapcats, mc_log, mc_files = load_kind('Terrain', 'CIV4MapCategoryInfos.xml', 'MapCategoryInfo')
routes, rt_log, rt_files = load_kind('Misc', 'CIV4RouteInfos.xml', 'RouteInfo')
buildings = m.buildings
techs = m.techs
T = m.text

SKIP_TAGS = set('''Button ArtDefineTag MovieDefineTag ConstructSound Sound Civilopedia Strategy Help Advisor HotKey bAltDown bShiftDown bCtrlDown iHotKeyPriority
 fVisibilityPriority Flavors iAIWeight UnitMeshGroups FormationType EarlyArtDefineTag LateArtDefineTag MiddleArtDefineTag ClassicalArtDefineTag RennArtDefineTag IndustrialArtDefineTag FutureArtDefineTag
 iAsset iPower Quote SoundMP3 Sound2D iOrderPriority WorldSoundscapeAudioScript bGraphicalOnly EffectTypes iMinimapPriority iInterfaceOrder PediaInfos
 ArtRefs LSystem bAnimated fScale fInterfaceScale NIF KFM SHADERNIF SelectionSound  ActionSoundScript FirstSelectionSound'''.split())


def flat(el, depth=0):
    """compact one-line rendering of an element subtree, dropping empty/0/NONE leaves."""
    ch = list(M.kids(el))
    if not ch:
        v = M.txt(el)
        return v
    parts = []
    for c in ch:
        n = M.ln(c)
        if n in SKIP_TAGS:
            continue
        s = flat(c, depth + 1)
        if s in (None, '', '0', 'NONE', '0.0'):
            # keep zeros inside yield/commerce lists so positions are preserved
            if n in ('iYield', 'iCommerce', 'iYieldChange', 'iCommerceChange', 'bCommerceFlexible', 'iCommerceModifier', 'iYieldModifier'):
                parts.append('0')
            continue
        if n in ('iYield', 'iCommerce'):
            parts.append(s)
        else:
            parts.append('%s=%s' % (n, s) if not list(M.kids(c)) else '%s{%s}' % (n, s))
    return ', '.join(parts)


def dump(e, skip=()):
    """multi-line compact dump of an Entry."""
    out = []
    for k, el in e.tags.items():
        if k in SKIP_TAGS or k in skip:
            continue
        s = flat(el)
        if s in (None, '', '0', 'NONE', '0.0'):
            continue
        out.append('    %s: %s' % (k, s))
    return '\n'.join(out)


def eng(key):
    if key is None:
        return None
    v = T.get(key)
    if v is None:
        return '??' + key
    return M.clean_name(v)


def name_of(e):
    return eng(e.get('Description'))


def tech_enabled(t):
    e = techs.get(t)
    if e is None:
        return False
    return e.get('bDisable') != '1'


def tech_name(t):
    e = techs.get(t)
    if e is None:
        return '??' + str(t)
    return name_of(e)


def tech_info(t):
    e = techs.get(t)
    if e is None:
        return '%s(MISSING)' % t
    return '%s[%s x%s cost %s%s]' % (name_of(e), (e.get('Era') or '').replace('C2C_ERA_', ''), e.get('iGridX'), e.get('iCost'), '' if tech_enabled(t) else ' DISABLED')


def bld_live(e):
    pt = e.get('PrereqTech')
    if pt and pt != 'NONE' and not tech_enabled(pt):
        return False
    for x in e.list('TechTypes'):
        if x and x != 'NONE' and not tech_enabled(x):
            return False
    return True


def guide_texts():
    root = M.parse_xml(GUIDE)
    out = collections.OrderedDict()
    for t in M.descend(root, 'TEXT'):
        out[M.kidtxt(t, 'Tag')] = M.kidtxt(t, 'English')
    return out


LINK_RE = re.compile(r'\[LINK=([A-Za-z0-9_]+)\](.*?)\[\\LINK\]')


def kind_table():
    return [('BUILDING_', buildings), ('TECH_', techs), ('UNIT_', units), ('IMPROVEMENT_', improvements), ('CIVIC_', civics), ('TERRAIN_', terrains), ('FEATURE_', features), ('BONUS_', bonuses)]


def lookup(t):
    for pre, d in kind_table():
        if t.startswith(pre):
            return d.get(t)
    return None
