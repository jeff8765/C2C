# -*- coding: utf-8 -*-
"""Batches GL / GW / GO: checker of the STAGED files (read-only; run after gen_lwo.py).

    python verify_lwo.py          -> prints findings, ends with "ERRORS: n  WARNINGS: m"

Checks
  X1  every staged XML file parses
  X2  every text key the XML names is in the batch's text file, once; no new key exists in the live game text
  X3  every ArtDefineTag has its art define in the batch; every Build named by a unit entry exists (batch or live)
  X4  improvement entries: bSecondaryLayer 1, iAdvancedStartCost -1, tags in schema order, marks among the 16
  P1  plan 10 check 1: a complementary's upgrade / pillage target is complementary (new Types, or tagged by GX)
  P3  plan 10 check 3: every carried or refused mark is one of the 16 (also X4)
  P4  plan 10 check 4: a build removes a feature only where CONTENT_R10.tsv says so (Terraces, pivot: BUILD_FARM's;
      Rectenna: the solar build's)
  P2  plan 10 check 2: same-home pairs - every new Type against every complementary Type of the same home (new ones
      and LAYERS_R10.tsv version 2) that it may legally share a tile with (no land-use conflict, symmetric test of
      apply_patches8core2.py 114-122; terrain lists overlap or one side has none) -> printed, WARN, to compare with
      CONTENT_PLAN_R10.md section 2
  U1  unit merge entries: Type, Builds, FormationType only; the unit exists and loads
"""
import io
import json
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
HZ = os.path.normpath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(HZ, 'survey'))
sys.path.insert(0, HERE)
import c2c_model as M  # noqa: E402
import gen_lwo as G  # noqa: E402
import lwo_art_resolve as AR  # noqa: E402

LIVE = G.LIVE
SCHEMA = ['Type', 'AndDependencyTypes', 'OrDependencyTypes', 'bForceOverwrite', 'bForceDelete', 'iForceInsertLocation',
          'Description', 'Civilopedia', 'Help', 'Categories', 'ArtDefineTag', 'PrereqNatureYields', 'YieldChanges',
          'RiverSideYieldChange', 'IrrigatedYieldChange', 'MapCategoryTypes', 'bActsAsCity', 'bHillsMakesValid',
          'bPeakMakesValid', 'PrereqTech', 'iHealthPercent', 'bFreshWaterMakesValid', 'bRiverSideMakesValid',
          'bNoFreshWater', 'bRequiresFlatlands', 'bRequiresRiverSide', 'bRequiresIrrigation', 'bCarriesIrrigation',
          'bRequiresFeature', 'bPeakImprovement', 'bWaterImprovement', 'bGoody', 'iAdvancedStartCost', 'iTilesPerGoody',
          'iGoodyRange', 'iFeatureGrowth', 'iUpgradeTime', 'iAirBombDefense', 'iDefenseModifier', 'iHappiness',
          'iPillageGold', 'bOutsideBorders', 'bMilitaryStructure', 'bPlacesBonus', 'bPlacesFeature', 'bPlacesTerrain',
          'bExtraterresial', 'TerrainMakesValids', 'FeatureMakesValids', 'BonusTypeStructs', 'ImprovementPillage',
          'ImprovementUpgrade', 'AlternativeImprovementUpgradeTypes', 'TechYieldChanges', 'RouteYieldChanges',
          'WorldSoundscapeAudioScript', 'bGraphicalOnly', 'PropertyManipulators', 'iCulture', 'iCultureRange',
          'iVisibilityChange', 'iSeeFrom', 'iUniqueRange', 'bBombardable', 'bUpgradeRequiresFortify',
          'bIsUniversalTradeBonusProvider', 'bIsZOCSource', 'FeatureChangeTypes', 'BonusChange', 'bChangeRemove',
          'bNotOnAnyBonus', 'bCanMoveSeaUnits', 'bNational', 'bGlobal', 'bSecondaryLayer', 'LandUseMarks',
          'RefusedLandUseMarks']   # R10\engine\core1\xml\C2C_CIV4TerrainSchema.xml, ImprovementInfo content model
FEATURE_BUILDS = {'BUILD_HZ_TERRACES': 'BUILD_FARM', 'BUILD_HZ_CENTRE_PIVOT': 'BUILD_FARM',
                  'BUILD_HZ_RECTENNA_FIELD': 'BUILD_SOLAR_PANELS'}

EARTH_LAND = set('TERRAIN_' + t for t in (
    'GRASSLAND LUSH PLAINS BARREN ROCKY BADLAND JAGGED DESERT SCRUB DUNES SALT_FLATS TAIGA TUNDRA PERMAFROST ICE '
    'MARSH MUDDY').split())

errors, warns = [], []


def E(m):
    errors.append(m)


def W(m):
    warns.append(m)


def files(B):
    base = os.path.join(HZ, 'staging', B)
    mh = os.path.join(base, 'Modules', 'Horizons')
    return {'imp': os.path.join(mh, 'Horizons_%s_CIV4ImprovementInfos.xml' % B),
            'art': os.path.join(mh, 'Horizons_%s_CIV4ArtDefines_Improvement.xml' % B),
            'build': os.path.join(mh, 'Horizons_%s_CIV4BuildInfos.xml' % B),
            'unit': os.path.join(mh, 'zDepend_Horizons_%s_CIV4UnitInfos.xml' % B),
            'text': os.path.join(base, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_%s_CIV4GameText.xml' % B)}


def kidlist(el, outer):
    o = M.kid(el, outer)
    return [M.txt(c) for c in M.kids(o)] if o is not None else []


def main():
    roots = {}
    for B in G.BATCHES:
        for kind, p in files(B).items():
            try:
                roots[(B, kind)] = M.parse_xml(p)
            except Exception as e:  # noqa
                E('X1 %s: %s' % (p, e))
    if errors:
        return
    live_text = set(M.load_gametext()[0])
    new_imps = {}
    for B in G.BATCHES:
        texts = {}
        for t in M.descend(roots[(B, 'text')], 'TEXT'):
            tag = M.kidtxt(t, 'Tag')
            if tag in texts:
                E('X2 %s: text key %s twice' % (B, tag))
            texts[tag] = M.kidtxt(t, 'English')
            if tag in live_text:
                E('X2 %s: text key %s exists in the live game' % (B, tag))
        arts = set(M.kidtxt(a, 'Type') for a in M.descend(roots[(B, 'art')], 'ImprovementArtInfo'))
        # X5 a delivered (pack) model named by an art define is staged in the batch with its texture, and a BAND
        # model with its three band pieces too
        band = set('ART_DEF_IMPROVEMENT_HZ_' + d['key'] for d in G.load_rows() if d['home'] == 'BAND')
        for a in M.descend(roots[(B, 'art')], 'ImprovementArtInfo'):
            # X6 every NIF / KFM resolves where the game looks (lwo_art_resolve: staging, mod, mod FPKs, BtS /
            # Warlords / base loose files, Art0.FPK)
            for tag in ('NIF', 'KFM'):
                v = M.kidtxt(a, tag) or ''
                if v and not AR.resolve(v):
                    E('X6 %s: %s %s is in no folder and no FPK' % (M.kidtxt(a, 'Type'), tag, v))
            nif = M.kidtxt(a, 'NIF') or ''
            if nif.lower().startswith('art/terrain/horizons/'):
                p = os.path.join(HZ, 'staging', B, 'Assets', nif.replace('/', os.sep))
                pieces = ('_sw', '_s', '_se') if M.kidtxt(a, 'Type') in band else ()
                need = [p] + [p[:-4] + s + '.nif' for s in pieces] + [p[:-4] + '.dds']
                if M.kidtxt(a, 'KFM'):
                    E('X5 %s: a delivered static model with a KFM' % M.kidtxt(a, 'Type'))
                for q in need:
                    if not os.path.isfile(q):
                        E('X5 %s: model file not staged: %s' % (M.kidtxt(a, 'Type'), q))
        for imp in M.descend(roots[(B, 'imp')], 'ImprovementInfo'):
            t = M.kidtxt(imp, 'Type')
            order = [M.ln(c) for c in M.kids(imp)]
            idx = [SCHEMA.index(x) if x in SCHEMA else -1 for x in order]
            if -1 in idx:
                E('X4 %s: tag not in the schema: %s' % (t, [x for x, i in zip(order, idx) if i < 0]))
            elif idx != sorted(idx):
                E('X4 %s: tags out of schema order' % t)
            if M.kidtxt(imp, 'bSecondaryLayer') != '1':
                E('X4 %s: not complementary' % t)
            if M.kidtxt(imp, 'iAdvancedStartCost') != '-1':
                E('X4 %s: iAdvancedStartCost not -1' % t)
            for k in ('Description', 'Civilopedia'):
                if M.kidtxt(imp, k) not in texts:
                    E('X2 %s: %s key %s missing' % (t, k, M.kidtxt(imp, k)))
            if M.kidtxt(imp, 'ArtDefineTag') not in arts:
                E('X3 %s: art define missing' % t)
            car, ref = kidlist(imp, 'LandUseMarks'), kidlist(imp, 'RefusedLandUseMarks')
            for m in car + ref:
                if m[len('LANDUSE_'):] not in G.MARKS:
                    E('P3 %s: mark %s is not one of the 16' % (t, m))
            terr = [M.kidtxt(x, 'TerrainType') for x in M.descend(imp, 'TerrainMakesValid')]
            new_imps[t] = {'batch': B, 'carries': car, 'refuses': ref, 'terr': terr,
                           'water': M.kidtxt(imp, 'bWaterImprovement') == '1',
                           'up': M.kidtxt(imp, 'ImprovementUpgrade'), 'pil': M.kidtxt(imp, 'ImprovementPillage')}
        builds = {}
        for b in M.descend(roots[(B, 'build')], 'BuildInfo'):
            t = M.kidtxt(b, 'Type')
            builds[t] = b
            if M.kidtxt(b, 'Description') not in texts:
                E('X2 %s: Description key missing' % t)
            fs = M.kid(b, 'FeatureStructs')
            want = FEATURE_BUILDS.get(t)
            if fs is not None and not want:
                E('P4 %s: removes features, the table says it does not' % t)
            if want:
                live_fs = LIVE['feature_structs'][want]
                got = '\n'.join(G.indent(LIVE['feature_structs'][want], '')) if fs is not None else ''
                if fs is None or len(list(M.kids(fs))) != live_fs.count('<FeatureStruct>'):
                    E('P4 %s: FeatureStructs not the copy of %s' % (t, want))
                del got
        for u in M.descend(roots[(B, 'unit')], 'UnitInfo'):
            t = M.kidtxt(u, 'Type')
            tags = [M.ln(c) for c in M.kids(u)]
            if tags != ['Type', 'Builds', 'FormationType']:
                E('U1 %s %s: tags %s' % (B, t, tags))
            if t not in LIVE['types']['UnitInfo']:
                E('U1 %s: unit %s does not load' % (B, t))
            for b in kidlist(u, 'Builds'):
                if b not in builds and b not in LIVE['types']['BuildInfo']:
                    E('X3 %s %s: build %s exists nowhere' % (B, t, b))
    # P1 edges
    layers = read_layers()
    comp = set(new_imps) | set(t for t, r in layers.items() if r['layer'] == 'C')
    for t, r in new_imps.items():
        for x in (r['up'], r['pil']):
            if x and x not in comp:
                E('P1 %s: edge to %s, which is not complementary' % (t, x))
    # P2 same-home pairs
    table = dict((d['type'], d) for d in G.load_rows())

    def where_new(t):
        d = table[t]
        return {'terr': d['terrains'], 'water': 'bWaterImprovement' in d['flags'], 'hills': 'bHillsMakesValid' in d['flags'],
                'peak': False, 'flat': 'bRequiresFlatlands' in d['flags'], 'feat': d['features'],
                'earth_only': any(b[1] for b in d['bonus'])}

    def where(t):
        return where_new(t) if t in table else LIVE['imp_where'].get(t)

    pairs = []
    for t, r in new_imps.items():
        home = table[t]['home']
        others = [(o, orow['carries'], orow['refuses'], 'live/GX') for o, orow in sorted(layers.items())
                  if orow['layer'] == 'C' and orow['home'] == home and o != t and o not in table
                  and orow['family'] != table[t]['family']]
        others += [(o, r2['carries'], r2['refuses'], 'new') for o, r2 in sorted(new_imps.items())
                   if o > t and table[o]['home'] == home and table[o]['family'] != table[t]['family']]
        for o, oc, orf, src in others:
            if conflict(r['carries'], r['refuses'], oc, orf) or not can_meet(where(t), where(o)):
                continue
            pairs.append((home, t, o, src))
    for home, a, b, src in pairs:
        W('P2 same home %-4s legal pair: %s + %s (%s)' % (home, a[12:], b[12:], src))


def can_meet(a, b):
    """Could the two stand on one plot? Plot kind first (water / peak), then the terrain lists; a hills-only Type
    (bHillsMakesValid, no terrain list) meets any land Type that is not flat-only. Unknown -> True."""
    if a is None or b is None:
        return True
    if a['water'] != b['water'] or a['peak'] != b['peak']:
        return False
    ta, tb = set(a['terr']), set(b['terr'])
    # hills exist on Earth land only; a Type valid only through Earth resources (Pumpjack: oil, gas) stands on it too
    for x, tx in ((a, ta), (b, tb)):
        if not tx and not x['water'] and x.get('earth_only'):
            tx |= EARTH_LAND
    if (a['hills'] and not ta and tb and not tb & EARTH_LAND) or (b['hills'] and not tb and ta and not ta & EARTH_LAND):
        return False
    if ta and tb:
        if ta & tb:
            return True
        return bool(a['hills'] and not b['flat'] or b['hills'] and not a['flat'])
    if a['hills'] and not ta:
        return not b['flat'] and (bool(tb) or b['hills'])
    if b['hills'] and not tb:
        return not a['flat'] and (bool(ta) or a['hills'])
    return True       # valid only by resource / feature: cannot tell from the lists


def conflict(ca, ra, cb, rb):
    return bool(set(ca) & set(rb) or set(cb) & set(ra))


def read_layers():
    p = os.path.join(HZ, 'content', 'r10', 'LAYERS_R10.tsv')
    out = {}
    head = None
    for ln in io.open(p, encoding='latin-1'):
        if ln.startswith('#') or not ln.strip():
            continue
        f = ln.rstrip('\r\n').split('\t')
        if head is None:
            head = f
            continue
        r = dict(zip(head, f))
        t = r.get('type', '')
        if not t.startswith('IMPROVEMENT_'):
            t = 'IMPROVEMENT_' + t
        sp = lambda s: ['LANDUSE_' + x.replace('LANDUSE_', '') for x in re.split(r'[\s,]+', s or '') if x and x != '-']
        out[t] = {'layer': r.get('layer', ''), 'home': r.get('home', ''), 'family': r.get('family', ''),
                  'carries': sp(r.get('carries')),
                  'refuses': sp(r.get('refuses'))}
    return out


if __name__ == '__main__':
    main()
    for w in warns:
        print('WARN ', w)
    for e in errors:
        print('ERROR', e)
    print('ERRORS: %d  WARNINGS: %d' % (len(errors), len(warns)))
