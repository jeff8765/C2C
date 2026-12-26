# -*- coding: ascii -*-
"""Batch GS (round 10 "Strata") generator: the solar ladder and wind.

    python -I gen_gs.py

Numbers: HZ\\content\\r10\\CONTENT_R10.tsv (rows of batch GS; the one source, the Solar Fuel Array's row too:
decisions 24 item 4 and 38). Marks of the LIVE Types:
HZ\\content\\r10\\LAYERS_R10.tsv version 2 (rows with entry = GS). The live game is READ for every restated tag.

Writes (under HorizonsDev\\staging\\GS):
  Modules\\Horizons\\Horizons_GS_CIV4ImprovementInfos.xml           Photovoltaic Park, Tandem-Cell Solar Park, Airborne
                                                                  Wind Station (new, complementary)
  Modules\\Horizons\\zDepend_Horizons_GS_CIV4ImprovementInfos.xml   IMPROVEMENT_SOLAR_PANELS (full bForceOverwrite entry),
                                                                  IMPROVEMENT_HZ_SOLAR_FUEL_ARRAY (full bForceOverwrite
                                                                  entry), IMPROVEMENT_COLONY_SOLAR_ARRAY (sparse merge)
  Modules\\Horizons\\Horizons_GS_CIV4BuildInfos.xml                 the three new builds
  Modules\\Horizons\\zDepend_Horizons_GS_CIV4BuildInfos.xml         BUILD_SOLAR_PANELS (full bForceOverwrite entry)
  Modules\\Horizons\\zDepend_Horizons_GS_CIV4UnitInfos.xml          the three builds for the four units that carry
                                                                  BUILD_VERTICAL_FARM
  Modules\\Horizons\\Horizons_GS_CIV4ArtDefines_Improvement.xml     five art defines (new models of plan section 7 or
                                                                  the live fallback model)
  XML\\GameText\\Modules\\Horizons\\Horizons_GS_CIV4GameText.xml      names, first pedia lines, build names (9 keys)
  Assets\\art\\Terrain\\Horizons\\hz_impr_<name>\\                  the finished models from HZ\\art3d\\out\\r10 (combined NIF
                                                                  + _sw / _s / _se pieces + texture), copies verified
  _work\\gs_report.txt                                             checks, stand-ins, the arithmetic per column
"""
import io, os, re, sys
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
GS = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(GS))
R10 = os.path.join(HZ, 'content', 'r10')
sys.path.insert(0, os.path.join(R10, 'engine', 'core2'))
import make_layer_merge as M  # noqa: E402

CONTENT = os.path.join(R10, 'CONTENT_R10.tsv')
LAYERS = os.path.join(R10, 'LAYERS_R10.tsv')
TECHCOLS = os.path.join(R10, 'research', 'design', 'techcols_all.txt')
I3 = '\t\t\t'

# ---- decision 24 item 4: the Solar Fuel Array (round 8, batch WI) carries SOLAR, so raise its numbers -------------
# LIVE (Horizons_WI_CIV4ImprovementInfos.xml 429): 0/11/2, Weather Control (146) 0/1/1; air pollution -3 kept.
# Target: SFA + Wind Turbine within about 10 percent of (no primary + ladder rung of the column + Wind Turbine), in
# energy = production + commerce; a little BELOW, because the SFA tile keeps a second complementary place free.
SFA_RETUNE = None   # {'yields': (f, p, c), 'tech': [(TECH, (f, p, c))]}: read from its CONTENT_R10.tsv row in main()
# ---- models of plan section 7 (ids A1-A4 = r10-art-a, E8 = r10-art-e): folder / file name = hz_impr_<name> -----------
MODEL = {'IMPROVEMENT_SOLAR_PANELS': ('A1', 'hz_impr_solar_panels'),
         'IMPROVEMENT_HZ_PHOTOVOLTAIC_PARK': ('A2', 'hz_impr_photovoltaic_park'),
         'IMPROVEMENT_HZ_TANDEM_SOLAR_PARK': ('A3', 'hz_impr_tandem_solar_park'),
         'IMPROVEMENT_COLONY_SOLAR_ARRAY': ('A4', 'hz_impr_colony_solar_array'),
         'IMPROVEMENT_HZ_AIRBORNE_WIND': ('E8', 'hz_impr_airborne_wind')}
FALLBACK_SOLAR = ('Art/Structures/Improvements/Solar/soltown.nif', None, '1.0', 'Art/electricity/Art/solarvoltplant.dds')
FALLBACK_WIND = ('Art/Structures/Improvements/WindMill/windmill_mod.nif', 'Art/Structures/Improvements/WindMill/windmill_mod.kfm',
                 '1.3', 'Art/Interface/Buttons/Builds/BuildWindgenerator.dds')
# painted buttons are a later job (art\\build_art.py); until then the live buttons above
PAINTED_BUTTONS = False
# the finished models (HZ\\art3d\\out\\r10\\<name>\\, r10-art-a's hand-back): per Type the combined NIF (the art define's
# model) + the three band pieces _sw / _s / _se (named by the plot-art file) + the textures they reference. Copied, as
# round 9's art3d\\scenes\\_r9_pack.py copy did for BR, into staging\\GS\\Assets\\art\\Terrain\\Horizons\\<name>\\ (gather
# takes them to final\\Assets\\art) and the COPIES verified (nifkit.verify, texkit.verify_dds, byte comparison).
A3D = os.path.join(HZ, 'art3d')
MODEL_SRC = os.path.join(A3D, 'out', 'r10')
PIECES = ('', '_sw', '_s', '_se')
PIECES_OF = {'E8': ('',)}      # the Airborne Wind Station is one model (NW home), no band pieces (r10-art-e's hand-back)
MODEL_DEST = os.path.join(GS, 'Assets', 'art', 'Terrain', 'Horizons')


def stage_models(rep):
    """Copy every finished model of MODEL into staging; a Type whose source is incomplete stays on its stand-in."""
    import filecmp
    import shutil
    sys.path.insert(0, A3D)
    import nifkit  # noqa: E402  (HZ\\art3d: PyFFI vendored)
    import texkit  # noqa: E402
    for typ, (mid, name) in sorted(MODEL.items()):
        src = os.path.join(MODEL_SRC, name)
        nifs = [os.path.join(src, name + p + '.nif') for p in PIECES_OF.get(mid, PIECES)]
        if not all(os.path.isfile(n) for n in nifs):
            rep.append('MODEL %s %s: not finished in %s - stand-in' % (mid, name, os.path.relpath(src, HZ)))
            continue
        tex = set()
        for n in nifs:
            for s in nifkit.load(n)['shapes']:
                tex.add(s['props']['textures']['base'][0])
        files = nifs + [os.path.join(src, t) for t in sorted(tex)]
        dest = os.path.join(MODEL_DEST, name)
        if not os.path.isdir(dest):
            os.makedirs(dest)
        copied = 0
        for f in files:
            d = os.path.join(dest, os.path.basename(f))
            if not (os.path.isfile(d) and filecmp.cmp(f, d, shallow=False)):
                shutil.copyfile(f, d)
                copied += 1
            assert filecmp.cmp(f, d, shallow=False), 'copy differs: ' + d
        extra = sorted(set(os.listdir(dest)) - set(os.path.basename(f) for f in files))
        tris = []
        for f in files:
            d = os.path.join(dest, os.path.basename(f))
            if d.endswith('.nif'):
                tris.append(nifkit.verify(d)['tris'])
            else:
                v = texkit.verify_dds(d)
                tris.append('%s %dx%d' % (os.path.basename(d), v.get('w', 0), v.get('h', 0)))
        rep.append('MODEL %s %s: %d files staged (%d copied now), copies verified: tris %s %s, texture %s%s'
                   % (mid, name, len(files), copied, '/'.join(n or 'combined' for n in PIECES_OF.get(mid, PIECES)),
                      '/'.join(str(t) for t in tris[:len(nifs)]), ', '.join(str(t) for t in tris[len(nifs):]),
                      '; EXTRA files in the staged folder: ' + ', '.join(extra) if extra else ''))

IMP_ORDER = ('Type AndDependencyTypes OrDependencyTypes bForceOverwrite bForceDelete iForceInsertLocation Description '
             'Civilopedia Help Categories ArtDefineTag PrereqNatureYields YieldChanges RiverSideYieldChange '
             'IrrigatedYieldChange MapCategoryTypes bActsAsCity bHillsMakesValid bPeakMakesValid PrereqTech iHealthPercent '
             'bFreshWaterMakesValid bRiverSideMakesValid bNoFreshWater bRequiresFlatlands bRequiresRiverSide '
             'bRequiresIrrigation bCarriesIrrigation bRequiresFeature bPeakImprovement bWaterImprovement bGoody '
             'iAdvancedStartCost iTilesPerGoody iGoodyRange iFeatureGrowth iUpgradeTime iAirBombDefense iDefenseModifier '
             'iHappiness iPillageGold bOutsideBorders bMilitaryStructure bPlacesBonus bPlacesFeature bPlacesTerrain '
             'bExtraterresial TerrainMakesValids FeatureMakesValids BonusTypeStructs ImprovementPillage ImprovementUpgrade '
             'AlternativeImprovementUpgradeTypes TechYieldChanges RouteYieldChanges WorldSoundscapeAudioScript '
             'bGraphicalOnly PropertyManipulators iCulture iCultureRange iVisibilityChange iSeeFrom iUniqueRange '
             'bBombardable bUpgradeRequiresFortify bIsUniversalTradeBonusProvider bIsZOCSource FeatureChangeTypes '
             'BonusChange bChangeRemove bNotOnAnyBonus bCanMoveSeaUnits bNational bGlobal '
             'bSecondaryLayer LandUseMarks RefusedLandUseMarks').split()
BUILD_ORDER = ('Type bForceOverwrite AndDependencyTypes OrDependencyTypes Description Help Categories PrereqTech iTime '
               'iCost bKill ObsoleteTech PrereqBonusTypes ImprovementType RouteType TerrainChange FeatureChange '
               'PlaceBonusTypes EntityEvent FeatureStructs TerrainStructs HotKey bAltDown bShiftDown bCtrlDown '
               'iHotKeyPriority Button iOrderPriority bRestoreLand bGraphicalOnly').split()


# ------------------------------------------------------------------------------------------------ live readers
def module_files(suffix, core):
    out = [core]
    for leaf in M.module_leaves():
        found = []
        for base, dirs, files in os.walk(leaf):
            for f in files:
                if f.lower().endswith(suffix.lower()):
                    found.append(os.path.join(base, f))
        out += sorted(found, key=lambda s: s.upper())
    return out


def live_entries(files, elem):
    """Type -> [(file, raw body text incl. the element tags)] in load order."""
    out = {}
    for p in files:
        if not os.path.isfile(p):
            continue
        raw = io.open(p, encoding='utf-8', errors='replace').read()
        bl = M.blank_comments(raw)
        for m in re.finditer(r'<%s>.*?</%s>' % (elem, elem), bl, flags=re.S):
            t = re.search(r'<Type>\s*(\S+?)\s*</Type>', m.group(0))
            if t:
                out.setdefault(t.group(1), []).append((p, raw[m.start():m.end()]))
    return out


def children(raw):
    """[(tag, element)] of a raw entry (comments dropped)."""
    root = ET.fromstring(M.blank_comments(raw))
    return [(c.tag, c) for c in root]


def ser(el, ind):
    if len(el) == 0:
        t = (el.text or '').strip()
        return [ind + ('<%s>%s</%s>' % (el.tag, t, el.tag) if t else '<%s/>' % el.tag)]
    out = [ind + '<%s>' % el.tag]
    for c in el:
        out += ser(c, ind + '\t')
    return out + [ind + '</%s>' % el.tag]


def leaf(tag, val):
    e = ET.Element(tag)
    e.text = str(val)
    return e


def block(tag, child, vals):
    e = ET.Element(tag)
    for v in vals:
        e.append(leaf(child, v))
    return e


def trim(vals):
    vals = list(vals)
    while len(vals) > 1 and vals[-1] == 0:
        vals.pop()
    return vals


def tech_block(lines):
    e = ET.Element('TechYieldChanges')
    for tech, y in lines:
        t = ET.SubElement(e, 'TechYieldChange')
        t.append(leaf('PrereqTech', tech))
        t.append(block('TechYields', 'iYield', trim(y)))
    return e


def marks(tag, ms):
    e = ET.Element(tag)
    for m in ms:
        e.append(leaf('LandUseMark', 'LANDUSE_' + m))
    return e


def terrains_block(ts):
    e = ET.Element('TerrainMakesValids')
    for t in ts:
        x = ET.SubElement(e, 'TerrainMakesValid')
        x.append(leaf('TerrainType', 'TERRAIN_' + t))
        x.append(leaf('bMakesValid', 1))
    return e


def emit(kids, order, elem, comment):
    pos = dict((t, i) for i, t in enumerate(order))
    for t, e in kids:
        if t not in pos:
            raise SystemExit('tag %s not in the schema order of %s' % (t, elem))
    kids = sorted(kids, key=lambda k: pos[k[0]])
    L = ['\t\t<!-- %s -->' % comment, '\t\t<%s>' % elem]
    for t, e in kids:
        L += ser(e, I3)
    return L + ['\t\t</%s>' % elem]


def setk(kids, tag, el):
    out = [(t, e) for t, e in kids if t != tag]
    if el is not None:
        out.append((tag, el))
    return out


def getk(kids, tag):
    for t, e in kids:
        if t == tag:
            return e
    return None


# ------------------------------------------------------------------------------------------------ the tables
def yields(s):
    return tuple(int(x) for x in s.strip().split('/'))


def tech_lines(s):
    out = []
    if s.strip() in ('', '-'):
        return out
    for part in s.split(';'):
        m = re.match(r'\s*([A-Z0-9_]+)\((\d+)\)\s+(-?\d+/-?\d+/-?\d+)\s*$', part)
        if not m:
            raise SystemExit('cannot read tech line %r' % part)
        out.append(('TECH_' + m.group(1), int(m.group(2)), yields(m.group(3))))
    return out


def terrain_list(s):
    s = re.sub(r'\(.*?\)', '', s)
    return [t for t in s.split() if t != '+']


def unit_list(s):
    m = re.findall(r'\(([A-Z0-9_ ]+)\)', s)
    return ['UNIT_' + u for u in m[-1].split()] if m else []


def num_after(s, key):
    m = re.findall(r'%s\s+(?:-?\d+\s*->\s*)?(-?\d+)' % key, s)
    return int(m[-1]) if m else None


def load_content():
    rows = io.open(CONTENT, encoding='utf-8').read().splitlines()
    head = rows[0].split('\t')
    out = {}
    for line in rows[1:]:
        c = dict(zip(head, line.split('\t')))
        if 'GS' in c['batch'].split('+'):
            out[c['type']] = c
    return out


def load_layers():
    out = {}
    for r in M.read_table(LAYERS, None):
        out['IMPROVEMENT_' + r['type']] = r
    return out


def load_cols():
    out = {}
    for line in io.open(TECHCOLS, encoding='utf-8', errors='replace'):
        p = line.split()
        if len(p) >= 3 and p[0].isdigit():
            out['TECH_' + p[2]] = int(p[0])
    return out


# ------------------------------------------------------------------------------------------------ main
def main():
    C = load_content()
    global SFA_RETUNE
    sfa = C['IMPROVEMENT_HZ_SOLAR_FUEL_ARRAY']
    SFA_RETUNE = {'yields': yields(sfa['yields_built']), 'tech': [(t, y) for t, col, y in tech_lines(sfa['tech_yields'])]}
    if tuple(sum(v) for v in zip(SFA_RETUNE['yields'], *[y for t, y in SFA_RETUNE['tech']])) != yields(sfa['yields_all_tech']):
        raise SystemExit('Solar Fuel Array: built + lines differ from the table column yields_all_tech')
    LY = load_layers()
    COLS = load_cols()
    rep = []
    stage_models(rep)
    assets = M.ASSETS
    imps = live_entries(module_files('_CIV4ImprovementInfos.xml', os.path.join(assets, 'XML', 'Terrain', 'CIV4ImprovementInfos.xml')), 'ImprovementInfo')
    blds = live_entries(module_files('_CIV4BuildInfos.xml', os.path.join(assets, 'XML', 'Units', 'CIV4BuildInfos.xml')), 'BuildInfo')
    unit_files = [os.path.join(base, f) for base, d, fs in os.walk(os.path.join(assets, 'XML', 'Units')) for f in fs
                  if f.lower().endswith('_civ4unitinfos.xml') or f.lower() == 'civ4unitinfos.xml']
    units = live_entries(sorted(unit_files) + module_files('_CIV4UnitInfos.xml', '')[1:], 'UnitInfo')

    def unit_builds(u):
        s = set()
        for p, raw in units.get(u, []):
            s |= set(re.findall(r'<BuildType>\s*(\S+?)\s*</BuildType>', raw))
        return s

    def carriers(build):
        return sorted(u for u in units if build in unit_builds(u))

    # columns named in the table against the live tree
    for t, c in C.items():
        for tech, col, y in tech_lines(c['tech_yields']):
            if COLS.get(tech) != col:
                rep.append('WARN column of %s in the table %d, tree %s' % (tech, col, COLS.get(tech)))
        tt = 'TECH_' + c['tech']
        if c['tech'] not in ('', '-') and COLS.get(tt) != int(c['tech_col']):
            rep.append('WARN column of %s in the table %s, tree %s' % (tt, c['tech_col'], COLS.get(tt)))

    def art_of(typ):
        mid, name = MODEL[typ]
        nif_rel = os.path.join(GS, 'Assets', 'art', 'Terrain', 'Horizons', name, name + '.nif')
        fb = FALLBACK_WIND if typ == 'IMPROVEMENT_HZ_AIRBORNE_WIND' else FALLBACK_SOLAR
        button = 'Art/Interface/Buttons/Horizons/hz_impr_%s.dds' % name[8:] if PAINTED_BUTTONS else fb[3]
        if os.path.isfile(nif_rel):
            return ('Art/Terrain/Horizons/%s/%s.nif' % (name, name), None, '1.0', button, False, mid, name)
        return (fb[0], fb[1], fb[2], button, True, mid, name)

    # ---------------------------------------------------------------- new improvements
    new_imp, merge_imp, new_bld, merge_bld, texts = [], [], [], [], []
    v4 = carriers('BUILD_VERTICAL_FARM')
    t7 = carriers('BUILD_SOLAR_PANELS')
    sp_feat = getk(children(blds['BUILD_SOLAR_PANELS'][-1][1]), 'FeatureStructs')
    for typ in ('IMPROVEMENT_HZ_PHOTOVOLTAIC_PARK', 'IMPROVEMENT_HZ_TANDEM_SOLAR_PARK', 'IMPROVEMENT_HZ_AIRBORNE_WIND'):
        c = C[typ]
        key = typ[len('IMPROVEMENT_'):]
        k = [('Type', leaf('Type', typ)), ('Description', leaf('Description', 'TXT_KEY_' + typ)),
             ('Civilopedia', leaf('Civilopedia', 'TXT_KEY_%s_PEDIA' % typ)),
             ('ArtDefineTag', leaf('ArtDefineTag', 'ART_DEF_' + typ)),
             ('YieldChanges', block('YieldChanges', 'iYieldChange', yields(c['yields_built']))),
             ('PrereqTech', leaf('PrereqTech', 'TECH_' + c['tech'])),
             ('iAdvancedStartCost', leaf('iAdvancedStartCost', -1))]
        if c['upgrade_time'] not in ('', '-'):
            k.append(('iUpgradeTime', leaf('iUpgradeTime', int(c['upgrade_time']))))
        for tg in ('iAirBombDefense', 'iPillageGold'):
            v = num_after(c['effects'], tg)
            if v is not None:
                k.append((tg, leaf(tg, v)))
        k.append(('TerrainMakesValids', terrains_block(terrain_list(c['terrains']))))
        if c['pillage_to'] not in ('', '-'):
            k.append(('ImprovementPillage', leaf('ImprovementPillage', c['pillage_to'])))
        if c['upgrade_to'] not in ('', '-'):
            k.append(('ImprovementUpgrade', leaf('ImprovementUpgrade', c['upgrade_to'])))
        tl = tech_lines(c['tech_yields'])
        k.append(('TechYieldChanges', tech_block([(t, y) for t, col, y in tl])))
        k.append(('bSecondaryLayer', leaf('bSecondaryLayer', 1)))
        if c['carries'] not in ('', '-'):
            k.append(('LandUseMarks', marks('LandUseMarks', c['carries'].split())))
        if c['refuses'] not in ('', '-'):
            k.append(('RefusedLandUseMarks', marks('RefusedLandUseMarks', c['refuses'].split())))
        tot = [sum(v) for v in zip(yields(c['yields_built']), *[y for t, col, y in tl])]
        if tuple(tot) != yields(c['yields_all_tech']):
            raise SystemExit('%s: built + lines = %s, table says %s' % (typ, tot, c['yields_all_tech']))
        new_imp += emit(k, IMP_ORDER, 'ImprovementInfo', '%s: %s, %s (column %s), home %s, family %s; %s when built, %s with '
                        'every technology' % (c['name'], c['tech'], c['era'], c['tech_col'], c['home'], c['family'],
                                              c['yields_built'], c['yields_all_tech']))
        # build
        b = [('Type', leaf('Type', 'BUILD_' + key)), ('Description', leaf('Description', 'TXT_KEY_BUILD_' + key)),
             ('PrereqTech', leaf('PrereqTech', 'TECH_' + c['tech'])), ('iTime', leaf('iTime', int(c['build_time']))),
             ('iCost', leaf('iCost', int(c['build_cost']))), ('bKill', leaf('bKill', 0)),
             ('ImprovementType', leaf('ImprovementType', typ)), ('EntityEvent', leaf('EntityEvent', 'ENTITY_EVENT_BUILD')),
             ('Button', leaf('Button', art_of(typ)[3]))]
        if 'removes the 32 features' in c['build_extra']:
            b.append(('FeatureStructs', sp_feat))
            fs_note = 'FeatureStructs = the live BUILD_SOLAR_PANELS block'
        elif 'removes NO feature' in c['build_extra'] or 'removes no feature' in c['build_extra']:
            fs_note = 'removes no feature'
        else:
            raise SystemExit('%s: build_extra not understood: %r' % (typ, c['build_extra']))
        new_bld += emit(b, BUILD_ORDER, 'BuildInfo', '%s: %s / %s, %s' % (c['name'], c['build_time'], c['build_cost'], fs_note))
        if sorted(unit_list(c['builders'])) != v4:
            rep.append('WARN %s builders in the table %s, units carrying BUILD_VERTICAL_FARM %s' % (typ, unit_list(c['builders']), v4))
        art = 'an' if c['name'][0] in 'AEIOU' else 'a'
        texts += [('TXT_KEY_' + typ, c['name']), ('TXT_KEY_%s_PEDIA' % typ, c['pedia']),
                  ('TXT_KEY_BUILD_' + key, 'Build %s [LINK=%s]%s[\\LINK]' % (art, typ, c['name']))]

    # ---------------------------------------------------------------- Solar Panels: full overwrite
    typ = 'IMPROVEMENT_SOLAR_PANELS'
    c, ly = C[typ], LY[typ]
    live = imps[typ]
    if len(live) != 1:
        rep.append('WARN %s has %d live entries; restated from the last (%s)' % (typ, len(live), live[-1][0]))
    k = children(live[-1][1])
    lt = getk(k, 'TechYieldChanges')
    live_lines = [(x.find('PrereqTech').text, tuple(int(v.text) for v in x.find('TechYields'))) for x in lt]
    tab_lines = [(t, y) for t, col, y in tech_lines(c['tech_yields'])]
    if sorted((t, tuple(trim(y))) for t, y in live_lines) != sorted((t, tuple(trim(y))) for t, y in tab_lines):
        raise SystemExit('Solar Panels: the table\'s tech lines are not the six live ones')
    k = setk(k, 'bForceOverwrite', leaf('bForceOverwrite', 1))
    k = setk(k, 'ArtDefineTag', leaf('ArtDefineTag', 'ART_DEF_IMPROVEMENT_HZ_SOLAR_PANELS'))
    # its own pedia key (text in batch GU: the live text + the ladder and what solar refuses); the live
    # TXT_KEY_IMPROVEMENT_SOLAR_PANEL_PEDIA stays for the Colony Solar Array, which shares it
    k = setk(k, 'Civilopedia', leaf('Civilopedia', 'TXT_KEY_IMPROVEMENT_HZ_SOLAR_PANELS_PEDIA'))
    k = setk(k, 'YieldChanges', block('YieldChanges', 'iYieldChange', yields(c['yields_built'])))
    k = setk(k, 'bRequiresFlatlands', None)
    k = setk(k, 'iUpgradeTime', leaf('iUpgradeTime', int(c['upgrade_time'])))
    k = setk(k, 'iPillageGold', leaf('iPillageGold', num_after(c['effects'], 'iPillageGold')))
    k = setk(k, 'TerrainMakesValids', terrains_block(terrain_list(c['terrains'])))
    k = setk(k, 'ImprovementUpgrade', leaf('ImprovementUpgrade', c['upgrade_to']))
    k = setk(k, 'bSecondaryLayer', leaf('bSecondaryLayer', 1))
    if c['carries'].split() != ly['carries'].split() or c['refuses'].split() != ly['refuses'].split():
        raise SystemExit('Solar Panels: marks differ between CONTENT_R10.tsv and LAYERS_R10.tsv')
    k = setk(k, 'LandUseMarks', marks('LandUseMarks', c['carries'].split()))
    k = setk(k, 'RefusedLandUseMarks', marks('RefusedLandUseMarks', c['refuses'].split()))
    merge_imp += emit(k, IMP_ORDER, 'ImprovementInfo', 'Solar Panels, rung 1 (LIVE Type, %s): FULL entry, bForceOverwrite - every '
                      'live tag restated; changed: yields %s (live 0/3/3), %d terrains, bRequiresFlatlands dropped (hills; '
                      'peaks never), iPillageGold, upgrade edge, own art define (the live one is shared with the Colony '
                      'Solar Array), the three layer tags' % (os.path.relpath(live[-1][0], assets), c['yields_built'],
                                                               len(terrain_list(c['terrains']))))
    # ---------------------------------------------------------------- Solar Fuel Array: full overwrite
    typ = 'IMPROVEMENT_HZ_SOLAR_FUEL_ARRAY'
    ly = LY[typ]
    live = imps[typ]
    k = children(live[-1][1])
    k = setk(k, 'bForceOverwrite', leaf('bForceOverwrite', 1))
    k = setk(k, 'YieldChanges', block('YieldChanges', 'iYieldChange', SFA_RETUNE['yields']))
    k = setk(k, 'TechYieldChanges', tech_block(SFA_RETUNE['tech']))
    k = setk(k, 'LandUseMarks', marks('LandUseMarks', ly['carries'].split()))
    k = setk(k, 'RefusedLandUseMarks', marks('RefusedLandUseMarks', ly['refuses'].split()))
    if getk(k, 'PropertyManipulators') is None:
        raise SystemExit('Solar Fuel Array: the live air-pollution sink is missing')
    merge_imp += emit(k, IMP_ORDER, 'ImprovementInfo', 'Solar Fuel Array (round 8, %s): FULL entry, bForceOverwrite; decision 24 '
                      'item 4: carries SOLAR (+ INDUSTRY) and refuses SOLAR, so no ladder rung shares its tile; yields '
                      '0/11/2 -> %s, Weather Control 0/1/1 -> %s; air pollution -3, terrains, build unchanged'
                      % (os.path.relpath(live[-1][0], assets), '/'.join(map(str, SFA_RETUNE['yields'])),
                         '/'.join(map(str, SFA_RETUNE['tech'][0][1]))))
    # ---------------------------------------------------------------- Colony Solar Array: sparse merge
    typ = 'IMPROVEMENT_COLONY_SOLAR_ARRAY'
    c, ly = C[typ], LY[typ]
    live = imps[typ]
    if re.search(r'<PropertyManipulators>', live[-1][1]):
        raise SystemExit('Colony Solar Array has PropertyManipulators: restate them')
    if c['carries'].split() != ly['carries'].split() or c['refuses'].split() != ly['refuses'].split():
        raise SystemExit('Colony Solar Array: marks differ between CONTENT_R10.tsv and LAYERS_R10.tsv')
    k = [('Type', leaf('Type', typ)), ('ArtDefineTag', leaf('ArtDefineTag', 'ART_DEF_IMPROVEMENT_HZ_COLONY_SOLAR_ARRAY')),
         ('bSecondaryLayer', leaf('bSecondaryLayer', 1)), ('LandUseMarks', marks('LandUseMarks', c['carries'].split())),
         ('RefusedLandUseMarks', marks('RefusedLandUseMarks', c['refuses'].split()))]
    merge_imp += emit(k, IMP_ORDER, 'ImprovementInfo', 'Colony Solar Array (LIVE, %s): SPARSE merge - yields, build and builders '
                      'stay live; own art define (A4), complementary, marks. It has no PropertyManipulators.'
                      % os.path.relpath(live[-1][0], assets))
    # ---------------------------------------------------------------- BUILD_SOLAR_PANELS: full overwrite
    c = C['IMPROVEMENT_SOLAR_PANELS']
    k = children(blds['BUILD_SOLAR_PANELS'][-1][1])
    k = setk(k, 'bForceOverwrite', leaf('bForceOverwrite', 1))
    k = setk(k, 'iTime', leaf('iTime', int(c['build_time'].split()[0])))
    k = setk(k, 'iCost', leaf('iCost', int(c['build_cost'].split()[0])))
    merge_bld += emit(k, BUILD_ORDER, 'BuildInfo', 'BUILD_SOLAR_PANELS (LIVE, %s): FULL entry, bForceOverwrite; iTime 800 -> %s, '
                      'iCost 30 -> %s; FeatureStructs, button, hotkey restated' % (
                          os.path.relpath(blds['BUILD_SOLAR_PANELS'][-1][0], assets), c['build_time'].split()[0],
                          c['build_cost'].split()[0]))
    if sorted(unit_list(c['builders'])) != t7:
        rep.append('WARN Solar Panels builders in the table %s, live carriers of BUILD_SOLAR_PANELS %s' % (unit_list(c['builders']), t7))
    # ---------------------------------------------------------------- write
    head_imp = '<Civ4ImprovementInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4TerrainSchema.xml">\n\t<ImprovementInfos>\n'
    tail_imp = '\t</ImprovementInfos>\n</Civ4ImprovementInfos>\n'
    head_bld = '<Civ4BuildInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">\n\t<BuildInfos>\n'
    tail_bld = '\t</BuildInfos>\n</Civ4BuildInfos>\n'
    gen = 'Written by HorizonsDev\\staging\\GS\\_work\\gen_gs.py from content\\r10\\CONTENT_R10.tsv.'
    W(os.path.join('Modules', 'Horizons', 'Horizons_GS_CIV4ImprovementInfos.xml'),
      '<?xml version="1.0"?>\n<!-- Horizons module, batch GS (round 10 "Strata", DLL rebuilt8): rungs 2 and 3 of the solar ladder\n'
      '     and the Airborne Wind Station, all complementary (bSecondaryLayer). %s\n'
      '     Hills count through their terrain (no bRequiresFlatlands); peaks never. -->\n' % gen
      + head_imp + '\n'.join(new_imp) + '\n' + tail_imp)
    W(os.path.join('Modules', 'Horizons', 'zDepend_Horizons_GS_CIV4ImprovementInfos.xml'),
      '<?xml version="1.0"?>\n<!-- Horizons module, batch GS (round 10 "Strata", DLL rebuilt8): live solar Types. Solar Panels and\n'
      '     the Solar Fuel Array as FULL bForceOverwrite entries (a sparse merge cannot set bRequiresFlatlands back to 0 and\n'
      '     drops PropertyManipulators: CvImprovementInfo::copyNonDefaults; the loader skips the merge on bForceOverwrite,\n'
      '     CvXMLLoadUtilitySet.cpp 1583, 1638); the Colony Solar Array as a sparse merge. %s -->\n' % gen
      + head_imp + '\n'.join(merge_imp) + '\n' + tail_imp)
    W(os.path.join('Modules', 'Horizons', 'Horizons_GS_CIV4BuildInfos.xml'),
      '<?xml version="1.0"?>\n<!-- Horizons module, batch GS: the three new builds (iTime below 10000; iCost is gold; no ObsoleteTech:\n'
      '     a pillaged complementary must stay rebuildable). The units: zDepend_Horizons_GS_CIV4UnitInfos.xml. %s -->\n' % gen
      + head_bld + '\n'.join(new_bld) + '\n' + tail_bld)
    W(os.path.join('Modules', 'Horizons', 'zDepend_Horizons_GS_CIV4BuildInfos.xml'),
      '<?xml version="1.0"?>\n<!-- Horizons module, batch GS: the live solar build retimed, as a FULL bForceOverwrite entry. %s -->\n' % gen
      + head_bld + '\n'.join(merge_bld) + '\n' + tail_bld)
    U = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<!-- Horizons module, batch GS: the three new builds for the units that carry BUILD_VERTICAL_FARM (live: %s).' % ', '.join(v4),
         '     Each entry re-declares the unit with nothing but Builds (CvUnitInfo::copyNonDefaults unites the lists, as batch',
         '     WI does for the same units); FormationType restated on purpose (memory c2c-merge-entry-losses). None of the four',
         '     has CivilizationNames, ExtraHoverText or combat modifiers to lose. -->',
         '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">', '\t<UnitInfos>']
    for u in v4:
        raw = ''.join(r for p, r in units[u])
        for lost in ('CivilizationNames', 'ExtraHoverText', 'iAttackCombatModifier', 'iDefenseCombatModifier'):
            if '<%s>' % lost in raw:
                raise SystemExit('%s has %s: restate it' % (u, lost))
        U += ['\t\t<UnitInfo>', I3 + '<Type>%s</Type>' % u, I3 + '<Builds>']
        U += [I3 + '\t<BuildType>BUILD_%s</BuildType>' % t for t in ('HZ_PHOTOVOLTAIC_PARK', 'HZ_TANDEM_SOLAR_PARK', 'HZ_AIRBORNE_WIND')]
        U += [I3 + '</Builds>', I3 + '<FormationType>FORMATION_TYPE_DEFAULT</FormationType>', '\t\t</UnitInfo>']
    U += ['\t</UnitInfos>', '</Civ4UnitInfos>']
    W(os.path.join('Modules', 'Horizons', 'zDepend_Horizons_GS_CIV4UnitInfos.xml'), '\n'.join(U) + '\n')
    A = ['<?xml version="1.0" encoding="iso-8859-1"?>',
         '<!-- Horizons module, batch GS: improvement art defines. Models of plan section 7 (A1-A4 by r10-art-a, E8 by r10-art-e)',
         '     at Art/Terrain/Horizons/hz_impr_<name>/hz_impr_<name>.nif once delivered in staging\\GS\\Assets\\art (re-run gen_gs.py);',
         '     until then the live model (solar: soltown.nif, the live Solar Panels model; wind: the Wind Turbine). Buttons: live',
         '     ones until the painted buttons exist (PAINTED_BUTTONS in gen_gs.py). -->',
         '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">',
         '\t<ImprovementArtInfos>']
    standins = []
    for typ in ('IMPROVEMENT_SOLAR_PANELS', 'IMPROVEMENT_HZ_PHOTOVOLTAIC_PARK', 'IMPROVEMENT_HZ_TANDEM_SOLAR_PARK',
                'IMPROVEMENT_COLONY_SOLAR_ARRAY', 'IMPROVEMENT_HZ_AIRBORNE_WIND'):
        nif, kfm, scale, button, standin, mid, name = art_of(typ)
        ad = 'ART_DEF_IMPROVEMENT_HZ_' + typ[len('IMPROVEMENT_'):].replace('HZ_', '', 1)
        if standin:
            standins.append('%s\t%s\t%s\tstand-in %s' % (ad, mid, name, nif))
        A += ['\t\t<ImprovementArtInfo>', '\t\t\t<Type>%s</Type>' % ad, '\t\t\t<bExtraAnimations>0</bExtraAnimations>',
              '\t\t\t<fScale>%s</fScale>' % scale, '\t\t\t<fInterfaceScale>1.0</fInterfaceScale>', '\t\t\t<NIF>%s</NIF>' % nif,
              ('\t\t\t<KFM>%s</KFM>' % kfm) if kfm else '\t\t\t<KFM/>', '\t\t\t<Button>%s</Button>' % button,
              '\t\t</ImprovementArtInfo>']
    A += ['\t</ImprovementArtInfos>', '</Civ4ArtDefines>']
    W(os.path.join('Modules', 'Horizons', 'Horizons_GS_CIV4ArtDefines_Improvement.xml'), '\n'.join(A) + '\n')
    T = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
         'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for tag, eng in texts:
        for bad in ('&', '<', '>', '%'):
            assert bad not in eng, (tag, eng)
        assert all(ord(ch) < 128 for ch in eng), eng
        T += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % tag, '\t\t<English>%s</English>' % eng, '\t</TEXT>']
    T.append('</Civ4GameText>')
    W(os.path.join('XML', 'GameText', 'Modules', 'Horizons', 'Horizons_GS_CIV4GameText.xml'), '\n'.join(T) + '\n')
    # ---------------------------------------------------------------- arithmetic per column (energy = P + C)
    rep.append('')
    rep.append('ARITHMETIC (improvement alone, no resource, no route; energy = production + commerce)')
    wt_live = children(imps['IMPROVEMENT_MODERN_WINDMILL'][-1][1])
    wt_base = tuple(int(v.text) for v in getk(wt_live, 'YieldChanges'))
    wt_lines = [(COLS[x.find('PrereqTech').text], tuple(int(v.text) for v in x.find('TechYields'))) for x in getk(wt_live, 'TechYieldChanges')]
    rungs = []
    for typ in ('IMPROVEMENT_SOLAR_PANELS', 'IMPROVEMENT_HZ_PHOTOVOLTAIC_PARK', 'IMPROVEMENT_HZ_TANDEM_SOLAR_PARK'):
        c = C[typ]
        rungs.append((c['name'], int(c['tech_col']), yields(c['yields_built']), [(col, y) for t, col, y in tech_lines(c['tech_yields'])]))
    sfa_col = COLS['TECH_ARTIFICIAL_PHOTOSYNTHESIS']
    sfa_lines = [(COLS[t], y) for t, y in SFA_RETUNE['tech']]

    def at(base, lines, col):
        y = list(base)
        for cc, yy in lines:
            if cc <= col:
                y = [a + b for a, b in zip(y, list(yy) + [0] * (3 - len(yy)))]
        return y

    def en(y):
        return y[1] + y[2]
    cols = sorted(set([95, 108, 114, 127, 129, 132, sfa_col, 146]))
    rep.append('col | best rung (P/C, energy) | Wind Turbine | ratio | SFA (P/C, energy) | SFA+WT | rung+WT | (SFA+WT)/(rung+WT)')
    for col in cols:
        best = None
        for name, rc, base, lines in rungs:
            if rc <= col:
                y = at(base, lines, col)
                if best is None or en(y) > en(best[1]):
                    best = (name, y)
        wt = at(wt_base, wt_lines, col)
        s = '%3d | %s %d/%d = %d | %d/%d = %d | %.2f' % (col, best[0], best[1][1], best[1][2], en(best[1]), wt[1], wt[2], en(wt),
                                                    en(best[1]) / float(en(wt)))
        if col >= sfa_col:
            sf = at(SFA_RETUNE['yields'], sfa_lines, col)
            s += ' | %d/%d = %d | %d | %d | %.3f' % (sf[1], sf[2], en(sf), en(sf) + en(wt), en(best[1]) + en(wt),
                                                    (en(sf) + en(wt)) / float(en(best[1]) + en(wt)))
            if abs((en(sf) + en(wt)) / float(en(best[1]) + en(wt)) - 1) > 0.10:
                rep.append('ERROR Solar Fuel Array outside 10 percent at column %d' % col)
        rep.append(s)
    live_sfa = (0, 11, 2)
    rep.append('LIVE Solar Fuel Array for comparison: 0/11/2 + Weather Control 0/1/1 = energy %d / %d; worker value (10F+8P+6C) '
               'retuned at %d: %d (Tandem park at %d: %d)' % (
                   en(live_sfa), en(live_sfa) + 2, sfa_col, 8 * SFA_RETUNE['yields'][1] + 6 * SFA_RETUNE['yields'][2], sfa_col,
                   8 * at(rungs[2][2], rungs[2][3], sfa_col)[1] + 6 * at(rungs[2][2], rungs[2][3], sfa_col)[2]))
    rep.append('')
    rep += ['STAND-IN MODEL ' + s for s in standins] or ['STAND-IN MODEL none']
    rep.append('BUTTONS %s' % ('painted' if PAINTED_BUTTONS else 'live buttons (solarvoltplant.dds, BuildWindgenerator.dds); painted '
                                'buttons owed: hz_impr_solar_panels, hz_impr_photovoltaic_park, hz_impr_tandem_solar_park, '
                                'hz_impr_colony_solar_array, hz_impr_airborne_wind'))
    W(os.path.join('_work', 'gs_report.txt'), '\n'.join(rep) + '\n')
    print('GS: 3 new improvements + 3 live entries, 3 new builds + 1 live build, %d units, 5 art defines (%d stand-ins), %d texts; '
          'report %d lines (%d WARN, %d ERROR)' % (len(v4), len(standins), len(texts), len(rep),
                                                  sum(1 for l in rep if l.startswith('WARN')), sum(1 for l in rep if 'ERROR' in l)))


def W(rel, text):
    p = os.path.join(GS, rel)
    if not os.path.isdir(os.path.dirname(p)):
        os.makedirs(os.path.dirname(p))
    old = io.open(p, encoding='utf-8').read() if os.path.isfile(p) else None
    if old != text:
        io.open(p, 'w', encoding='utf-8', newline='\n').write(text)
    print('%s %s' % ('wrote' if old != text else 'unchanged', rel))


if __name__ == '__main__':
    main()
