# -*- coding: utf-8 -*-
"""Batch WM generator (round 11 "Grandeur"): writes every staged file of the batch from the one table in wm_table.py.

    python gen_wm.py

Writes (under HorizonsDev\\staging\\WM):
    Modules\\Horizons\\Horizons_WM_CIV4BonusInfos.xml            14 map resources
    Modules\\Horizons\\Horizons_WM_CIV4ArtDefines_Bonus.xml      their own art defines (live donor models, row-14 glyphs)
    Modules\\Horizons\\zDepend_Horizons_WM_CIV4ImprovementInfos.xml   merge entries (live PropertyManipulators verbatim)
    Modules\\Horizons\\Horizons_WM_CIV4BuildingInfos.xml         14 ordinary buildings
    XML\\GameText\\Modules\\Horizons\\Horizons_WM_CIV4GameText.xml
    art_WM.tsv, glyphs_WM.tsv, prospect_WM.tsv, _work\\sim\\cand_WM.json, _work\\resolved_WM.json
Reads read-only: Assets\\XML\\Terrain\\CIV4ImprovementInfos.xml, Assets\\XML\\Art\\CIV4ArtDefines_Bonus.xml and the
module art-define files (donor defines), tools\\hz_refs_r11_installed.json + content\\r11\\TECH_PLAN_R11.tsv (through
tools\\validate_r11.load_refs: technology columns and cost columns; prices are read at EVERY run - guide 4.2).
"""
import contextlib
import glob
import io
import json
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wm_table as T  # noqa: E402

WM = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(WM))
MOD = os.path.dirname(HZ)
ASSETS = os.path.join(MOD, 'Assets')
LIVE_IMP = os.path.join(ASSETS, 'XML', 'Terrain', 'CIV4ImprovementInfos.xml')
NL = '\n'
CUTOFF = 24

sys.path.insert(0, os.path.join(HZ, 'tools'))
with contextlib.redirect_stdout(io.StringIO()):
    import validate_r11 as V  # noqa: E402  (read-only: its reference loader)
    REFS = V.load_refs()
TECHS = REFS['techs']
COST_BASE = dict((int(k), v) for k, v in json.load(open(os.path.join(HZ, 'tools', 'hz_refs_r11_installed.json'),
                                                         encoding='utf-8'))['cost_base'].items())


# ------------------------------------------------------------------------------------------------ technologies
def tech_info(t):
    """(column, cost column, era, state) of a technology as the round-11 validator sees it, or None."""
    r = TECHS.get(t)
    if r is None or not r.get('enabled', True):
        return None
    col = r.get('gx', r.get('x'))
    cc = r.get('cc', r.get('x'))
    return col, cc, r.get('era'), r.get('r11') or 'live'


def resolve(pref, fallback):
    """The building's technology: the preferred (thread) technology if the plan / game holds it, else the fallback."""
    for t in (pref, fallback):
        i = tech_info(t)
        if i is not None and i[0] is not None and i[1] is not None:
            assert i[0] > CUTOFF, (t, i)
            return t, i, (t != pref)
    raise SystemExit('no usable technology for %s / %s' % (pref, fallback))


# ------------------------------------------------------------------------------------------------ helpers
def esc(s):
    assert all(ord(ch) < 128 for ch in s), s
    assert '&' not in s and '<' not in s and '>' not in s and '%' not in s, s
    return s


def trim(vals):
    vals = list(vals)
    while len(vals) > 1 and vals[-1] == 0:
        vals.pop()
    return vals


def block(tag, child, vals, ind):
    out = ['%s<%s>' % (ind, tag)]
    for v in vals:
        out.append('%s\t<%s>%d</%s>' % (ind, child, v, child))
    out.append('%s</%s>' % (ind, tag))
    return out


def blank_comments(s):
    return re.sub(r'<!--.*?-->', lambda m: re.sub(r'[^\n]', ' ', m.group(0)), s, flags=re.S)


def glyph_of(i):
    return T.FIRST_GLYPH + i


# ------------------------------------------------------------------------------------------------ bonuses
def bonus_xml():
    L = ['<?xml version="1.0"?>',
         '<!-- Horizons module, batch WM (round 11 "Grandeur"): 14 new map resources placed on Earth by the map generator',
         '     (a running map receives them through batch LG\'s Python, prospect_WM.tsv). Class / order / placement after',
         '     content\\r7\\ENGINE_FACTS_R7_BONUS.md recipe (a); iTilesPer tuned with _work\\sim. Written by _work\\gen_wm.py. -->',
         '<Civ4BonusInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4TerrainSchema.xml">',
         '\t<BonusInfos>']
    i3 = '\t\t\t'
    for i, r in enumerate(T.R):
        k = r['key']
        sea = r['chain'] == 'sea'
        L.append('\t\t<!-- %s: %s; reveal %s, trade %s; glyph %d -->' % (r['name'], r['kind'], r['reveal'][5:], r['trade'][5:],
                                                                         glyph_of(i)))
        L.append('\t\t<BonusInfo>')
        L.append(i3 + '<Type>BONUS_HZ_%s</Type>' % k)
        L.append(i3 + '<Description>TXT_KEY_BONUS_HZ_%s</Description>' % k)
        L.append(i3 + '<Civilopedia>TXT_KEY_BONUS_HZ_%s_PEDIA</Civilopedia>' % k)
        L.append(i3 + '<BonusClassType>%s</BonusClassType>' % ('BONUSCLASS_SEAFOOD' if sea else 'BONUSCLASS_MISC'))
        L.append(i3 + '<ArtDefineTag>ART_DEF_BONUS_HZ_%s</ArtDefineTag>' % k)
        L.append(i3 + '<TechReveal>%s</TechReveal>' % r['reveal'])
        L.append(i3 + '<TechCityTrade>%s</TechCityTrade>' % r['trade'])
        L += block('YieldChanges', 'iYieldChange', r['yields'], i3)
        L += [i3 + '<MapCategoryTypes>', i3 + '\t<MapCategoryType>MAPCATEGORY_EARTH</MapCategoryType>', i3 + '</MapCategoryTypes>']
        if r.get('health'):
            L.append(i3 + '<iHealth>%d</iHealth>' % r['health'])
        if r.get('happy'):
            L.append(i3 + '<iHappiness>%d</iHappiness>' % r['happy'])
        L.append(i3 + '<iPlacementOrder>9</iPlacementOrder>')
        L.append(i3 + '<iConstAppearance>100</iConstAppearance>')
        L.append(i3 + '<iMinAreaSize>%d</iMinAreaSize>' % r.get('minarea', 3))
        L += [i3 + '<Rands>'] + [i3 + '\t<iRandApp%d>25</iRandApp%d>' % (n, n) for n in (1, 2, 3, 4)] + [i3 + '</Rands>']
        L.append(i3 + '<iTilesPer>%d</iTilesPer>' % r['tiles'])
        L.append(i3 + '<iUniqueRange>%d</iUniqueRange>' % r['uniq'])
        if not sea:
            if r.get('hills'):
                L.append(i3 + '<bHills>1</bHills>')
            if r.get('flat'):
                L.append(i3 + '<bFlatlands>1</bFlatlands>')
            if r.get('coastal'):
                L.append(i3 + '<bBonusCoastalOnly>1</bBonusCoastalOnly>')
        if 'minlat' in r:
            L.append(i3 + '<iMinLatitude>%d</iMinLatitude>' % r['minlat'])
        if 'maxlat' in r:
            L.append(i3 + '<iMaxLatitude>%d</iMaxLatitude>' % r['maxlat'])
        if r['terrains']:
            L.append(i3 + '<TerrainBooleans>')
            for t in r['terrains']:
                L.append(i3 + '\t<TerrainBoolean><TerrainType>%s</TerrainType><bTerrain>1</bTerrain></TerrainBoolean>' % t)
            L.append(i3 + '</TerrainBooleans>')
        if r['features']:
            L.append(i3 + '<FeatureBooleans>')
            for t in r['features']:
                L.append(i3 + '\t<FeatureBoolean><FeatureType>%s</FeatureType><bFeature>1</bFeature></FeatureBoolean>' % t)
            L.append(i3 + '</FeatureBooleans>')
            L.append(i3 + '<FeatureTerrainBooleans>')
            for t in r['featterrains']:
                L.append(i3 + '\t<FeatureTerrainBoolean><TerrainType>%s</TerrainType><bFeatureTerrain>1</bFeatureTerrain></FeatureTerrainBoolean>' % t)
            L.append(i3 + '</FeatureTerrainBooleans>')
        L.append('\t\t</BonusInfo>')
    L += ['\t</BonusInfos>', '</Civ4BonusInfos>']
    return NL.join(L) + NL


# ------------------------------------------------------------------------------------------------ art defines
ART_TAGS = ('fScale', 'fInterfaceScale', 'NIF', 'KFM', 'SHADERNIF')


def live_bonus_art():
    """Type -> {tag: text} of every live bonus art define (core first, then module files; a later Type replaces)."""
    files = [os.path.join(ASSETS, 'XML', 'Art', 'CIV4ArtDefines_Bonus.xml')]
    files += sorted(glob.glob(os.path.join(ASSETS, 'Modules', '**', '*_CIV4ArtDefines_Bonus.xml'), recursive=True))
    out = {}
    for f in files:
        s = blank_comments(open(f, encoding='utf-8', errors='replace').read())
        for m in re.finditer(r'<BonusArtInfo>(.*?)</BonusArtInfo>', s, flags=re.S):
            body = m.group(1)
            t = re.search(r'<Type>\s*(\w+)\s*</Type>', body)
            if not t:
                continue
            d = {}
            for tag in ART_TAGS:
                mm = re.search(r'<%s>(.*?)</%s>' % (tag, tag), body, flags=re.S)
                if mm:
                    d[tag] = mm.group(1).strip()
                elif re.search(r'<%s\s*/>' % tag, body):
                    d[tag] = ''
            d['_file'] = os.path.relpath(f, ASSETS)
            out[t.group(1)] = d
    return out


def art_xml(live):
    L = ['<?xml version="1.0"?>',
         '<!-- Horizons module, batch WM: art defines of the 14 new map resources (validated by the game against Caveman2Cosmos.xsd:',
         '     Type, fScale, fInterfaceScale, NIF, KFM, [SHADERNIF], Button, FontButtonIndex - nothing else). Models: the named',
         '     LIVE donor define\'s model, copied tag for tag (no new 3D model in this batch); button = own painted icon; glyph =',
         '     own cell in font symbol row 14 (FontButtonIndex -68 .. -55, the empty cells; R11-FONT). Written by _work\\gen_wm.py. -->',
         '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">',
         '\t<BonusArtInfos>']
    for i, r in enumerate(T.R):
        d = live[r['donor']]
        n = r['key'].lower()
        L.append('\t\t<!-- %s: model of %s (%s) -->' % (r['name'], r['donor'], r['donor_why'].replace('--', '-')))
        L += ['\t\t<BonusArtInfo>',
              '\t\t\t<Type>ART_DEF_BONUS_HZ_%s</Type>' % r['key'],
              '\t\t\t<fScale>%s</fScale>' % d['fScale'],
              '\t\t\t<fInterfaceScale>%s</fInterfaceScale>' % d['fInterfaceScale'],
              '\t\t\t<NIF>%s</NIF>' % d['NIF']]
        L.append('\t\t\t<KFM>%s</KFM>' % d['KFM'] if d.get('KFM') else '\t\t\t<KFM/>')
        if d.get('SHADERNIF'):
            L.append('\t\t\t<SHADERNIF>%s</SHADERNIF>' % d['SHADERNIF'])
        L += ['\t\t\t<Button>Art/Interface/Buttons/Horizons/hz_bonus_%s.dds</Button>' % n,
              '\t\t\t<FontButtonIndex>%d</FontButtonIndex>' % glyph_of(i),
              '\t\t</BonusArtInfo>']
    L += ['\t</BonusArtInfos>', '</Civ4ArtDefines>']
    return NL.join(L) + NL


# ------------------------------------------------------------------------------------------------ improvements
def live_imp_blocks():
    """Type -> (verbatim PropertyManipulators text or None, upgrade) from the core improvement file."""
    raw = open(LIVE_IMP, encoding='utf-8', errors='strict').read().replace('\r\n', '\n')
    bl = blank_comments(raw)
    out = {}
    for m in re.finditer(r'<ImprovementInfo>(.*?)</ImprovementInfo>', bl, flags=re.S):
        body = m.group(1)
        tm = re.search(r'<Type>(\w+)</Type>', body)
        if not tm:
            continue
        s0 = m.start(1)
        pm = re.search(r'\n([ \t]*)<PropertyManipulators>.*?</PropertyManipulators>', body, flags=re.S)
        pmt = None
        if pm:
            pmt = raw[s0 + pm.start() + 1:s0 + pm.end()]
            assert bl[s0 + pm.start() + 1:s0 + pm.end()] == pmt, 'comment inside PropertyManipulators of ' + tm.group(1)
        up = re.search(r'<ImprovementUpgrade>(\w+)</ImprovementUpgrade>', body)
        out[tm.group(1)] = (pmt, up.group(1) if up else None)
    return out


def improvement_order():
    seen = []
    for c in T.CHAIN_ORDER:
        for imp in T.CHAINS[c]:
            if imp not in seen:
                seen.append(imp)
    return seen


def improvement_structs():
    d = {}
    for r in T.R:
        chain = T.CHAINS[r['chain']]
        assert len(chain) == len(r['chain_y']), r['key']
        for imp, y in zip(chain, r['chain_y']):
            d.setdefault(imp, []).append((r['key'], y))
    return d


def improvement_xml():
    live = live_imp_blocks()
    st = improvement_structs()
    L = ['<?xml version="1.0"?>',
         '<!-- Horizons module, batch WM: MERGE entries that hook the 14 new map resources into live improvement chains',
         '     (ENGINE_FACTS_R7_BONUS 4.2 / 4.3; batch TR\'s precedent, seen working in the game). Each entry holds only Type,',
         '     BonusTypeStructs for the NEW resources and - where the live improvement has one - its PropertyManipulators',
         '     block copied verbatim from Assets\\XML\\Terrain\\CIV4ImprovementInfos.xml (CvImprovementInfo::copyNonDefaults does',
         '     not merge that block, trap T5; every module that merges these improvements restates the same core block).',
         '     Every other tag, including round 10\'s layer tags, is kept from the earlier entries by the merge.',
         '     Written by _work\\gen_wm.py. -->',
         '<Civ4ImprovementInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4TerrainSchema.xml">',
         '\t<ImprovementInfos>']
    for imp in improvement_order():
        pmt, up = live[imp]
        L.append('\t\t<!-- %s%s: %s -->' % (imp, (' (grows into %s)' % up) if up else '', ', '.join(k for k, _ in st[imp])))
        L.append('\t\t<ImprovementInfo>')
        L.append('\t\t\t<Type>%s</Type>' % imp)
        L.append('\t\t\t<BonusTypeStructs>')
        for k, y in st[imp]:
            L += ['\t\t\t\t<BonusTypeStruct>',
                  '\t\t\t\t\t<BonusType>BONUS_HZ_%s</BonusType>' % k,
                  '\t\t\t\t\t<bBonusMakesValid>1</bBonusMakesValid>',
                  '\t\t\t\t\t<bBonusTrade>1</bBonusTrade>']
            if any(y):
                L += block('YieldChanges', 'iYieldChange', trim(y), '\t\t\t\t\t')
            L.append('\t\t\t\t</BonusTypeStruct>')
        L.append('\t\t\t</BonusTypeStructs>')
        if pmt is not None:
            assert pmt.startswith('\t\t\t<PropertyManipulators>'), imp
            L.append(pmt)
        L.append('\t\t</ImprovementInfo>')
    L += ['\t</ImprovementInfos>', '</Civ4ImprovementInfos>']
    return NL.join(L) + NL


# ------------------------------------------------------------------------------------------------ buildings
def fx_xml(fx, i3):
    L = []
    if 'yields' in fx:
        L += block('YieldChanges', 'iYield', trim(fx['yields']), i3)
    if 'commerce' in fx:
        L += block('CommerceChanges', 'iCommerce', trim(fx['commerce']), i3)
    if 'ymod' in fx:
        L += block('YieldModifiers', 'iYield', trim(fx['ymod']), i3)
    if 'cmod' in fx:
        L += block('CommerceModifiers', 'iCommerce', trim(fx['cmod']), i3)
    if 'health' in fx:
        L.append(i3 + '<iHealth>%d</iHealth>' % fx['health'])
    if 'happy' in fx:
        L.append(i3 + '<iHappiness>%d</iHappiness>' % fx['happy'])
    if 'domain_sea' in fx:
        L += [i3 + '<DomainProductionModifiers>', i3 + '\t<DomainProductionModifier>',
              i3 + '\t\t<DomainType>DOMAIN_SEA</DomainType>',
              i3 + '\t\t<iProductionModifier>%d</iProductionModifier>' % fx['domain_sea'],
              i3 + '\t</DomainProductionModifier>', i3 + '</DomainProductionModifiers>']
    if 'mounted' in fx:
        L += [i3 + '<UnitCombatProdModifiers>', i3 + '\t<UnitCombatProdModifier>',
              i3 + '\t\t<UnitCombatProd>UNITCOMBAT_MOUNTED</UnitCombatProd>',
              i3 + '\t\t<iUnitCombatProdModifier>%d</iUnitCombatProdModifier>' % fx['mounted'],
              i3 + '\t</UnitCombatProdModifier>', i3 + '</UnitCombatProdModifiers>']
    if 'free' in fx:
        L.append(i3 + '<ExtraFreeBonuses>')
        for b, n in fx['free']:
            L += [i3 + '\t<ExtraFreeBonus>', i3 + '\t\t<FreeBonus>%s</FreeBonus>' % b,
                  i3 + '\t\t<iNumFreeBonuses>%d</iNumFreeBonuses>' % n, i3 + '\t</ExtraFreeBonus>']
        L.append(i3 + '</ExtraFreeBonuses>')
    return L


def building_xml(resolved):
    L = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<!-- Horizons module, batch WM: one working place per new map resource. Each needs its resource inside the city',
         '     radius (RawVicinityBonus: a continuous gate, switched off when the resource is gone; it does not depend on the',
         '     improvement hookup). Prices: the house cost table at the technology\'s cost column, read at every run.',
         '     Written by _work\\gen_wm.py. -->',
         '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
         '\t<BuildingInfos>']
    i3 = '\t\t\t'
    for b in T.B:
        k = b['key']
        t, info, fell = resolved[k]
        cost = COST_BASE[info[1]]
        L.append('\t\t<!-- %s - %s; %s (live/plan column %s, cost column %s%s) -->' % (
            b['name'], b['one_line'], t[5:], info[0], info[1], ', FALLBACK for ' + b['tech'][5:] if fell else ''))
        L.append('\t\t<BuildingInfo>')
        L.append(i3 + '<Type>BUILDING_HZ_%s</Type>' % k)
        L += [i3 + '<MapCategoryTypes>', i3 + '\t<MapCategoryType>MAPCATEGORY_EARTH</MapCategoryType>', i3 + '</MapCategoryTypes>']
        L.append(i3 + '<Description>TXT_KEY_BUILDING_HZ_%s</Description>' % k)
        L.append(i3 + '<Civilopedia>TXT_KEY_BUILDING_HZ_%s_PEDIA</Civilopedia>' % k)
        L.append(i3 + '<Strategy>TXT_KEY_BUILDING_HZ_%s_STRATEGY</Strategy>' % k)
        L.append(i3 + '<Advisor>%s</Advisor>' % b['advisor'])
        L.append(i3 + '<ArtDefineTag>ART_DEF_BUILDING_HZ_%s</ArtDefineTag>' % k)
        L.append(i3 + '<fVisibilityPriority>1</fVisibilityPriority>')
        L.append(i3 + '<PrereqTech>%s</PrereqTech>' % t)
        if b.get('water'):
            L.append(i3 + '<bWater>1</bWater>')
        L.append(i3 + '<RawVicinityBonus>BONUS_HZ_%s</RawVicinityBonus>' % b['res'])
        L.append(i3 + '<iCost>%d</iCost>' % cost)
        L += [i3 + '<iCostSizeModifier>1</iCostSizeModifier>', i3 + '<iCostCountModifier>1</iCostCountModifier>',
              i3 + '<iCostMaterialsModifier>1</iCostMaterialsModifier>', i3 + '<iCostComplexityModifier>1</iCostComplexityModifier>',
              i3 + '<iHurryCostModifier>100</iHurryCostModifier>']
        L += fx_xml(b['fx'], i3)
        L.append(i3 + '<iAsset>4</iAsset>')
        L.append(i3 + '<Flavors>')
        for f, v in b['flavors']:
            L += [i3 + '\t<Flavor>', i3 + '\t\t<FlavorType>%s</FlavorType>' % f, i3 + '\t\t<iFlavor>%d</iFlavor>' % v, i3 + '\t</Flavor>']
        L.append(i3 + '</Flavors>')
        L.append(i3 + '<iConquestProb>75</iConquestProb>')
        L.append('\t\t</BuildingInfo>')
    L += ['\t</BuildingInfos>', '</Civ4BuildingInfos>']
    return NL.join(L) + NL


# ------------------------------------------------------------------------------------------------ text
def text_xml():
    L = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']

    def t(tag, eng):
        L.extend(['\t<TEXT>', '\t\t<Tag>%s</Tag>' % tag, '\t\t<English>%s</English>' % esc(eng), '\t</TEXT>'])
    for r in T.R:
        t('TXT_KEY_BONUS_HZ_%s' % r['key'], r['name'])
        t('TXT_KEY_BONUS_HZ_%s_PEDIA' % r['key'], r['pedia'])
    for b in T.B:
        t('TXT_KEY_BUILDING_HZ_%s' % b['key'], b['name'])
        t('TXT_KEY_BUILDING_HZ_%s_PEDIA' % b['key'], b['pedia'])
        t('TXT_KEY_BUILDING_HZ_%s_STRATEGY' % b['key'], b['strategy'])
    L.append('</Civ4GameText>')
    return NL.join(L) + NL


# ------------------------------------------------------------------------------------------------ tsv / json
def art_tsv():
    rows = ['id\tkind\tsubject\tbrief']
    for i, r in enumerate(T.R):
        n = r['key'].lower()
        g = glyph_of(i)
        rows.append('hz_bonus_%s\ticon\t%s (map resource)\t%s' % (n, r['name'], esc(r['icon_brief'])))
        rows.append('hz_glyph_%s\tglyph\t%s (font glyph, bonus FontButtonIndex %d = symbol row %d column %d; fallback index %d)'
                    '\tA sign that reads at 16 pixels: %s.' % (n, r['name'], g, 17 + g // 25, g % 25, r['fallback_glyph'],
                                                              esc(r['glyph_brief'])))
    for b in T.B:
        rows.append('hz_%s\ticon\t%s\t%s' % (b['key'].lower(), b['name'], esc(b['icon_brief'])))
    return NL.join(rows) + NL


def glyph_tsv():
    rows = ['bonus\tfont_index\tsymbol_row\tcolumn\tfallback_index\tglyph']
    for i, r in enumerate(T.R):
        g = glyph_of(i)
        rows.append('BONUS_HZ_%s\t%d\t%d\t%d\t%d\t%s' % (r['key'], g, 17 + g // 25, g % 25, r['fallback_glyph'], r['glyph_brief']))
    return NL.join(rows) + NL


def rule_text(r):
    """The placement rule in words for prospect_WM.tsv."""
    parts = []
    if r['terrains']:
        parts.append('terrain ' + '/'.join(t[8:] for t in r['terrains']))
    if r['features']:
        parts.append('feature ' + '/'.join(f[8:] for f in r['features']) + ' on ' + '/'.join(t[8:] for t in r['featterrains']))
    if r['chain'] != 'sea':
        rel = [x for x, f in (('hills', r.get('hills')), ('flat', r.get('flat'))) if f]
        parts.append('relief ' + '+'.join(rel))
        if r.get('coastal'):
            parts.append('coastal only')
    lat = []
    if 'minlat' in r:
        lat.append('>= %d' % r['minlat'])
    if 'maxlat' in r:
        lat.append('<= %d' % r['maxlat'])
    if lat:
        parts.append('latitude ' + ' and '.join(lat) + ' (Sol units)')
    parts.append('area >= %d' % r.get('minarea', 3))
    return '; '.join(parts)


GIANT_WS = 6                # WORLDSIZE_GIANT (the player's map, research\SAVE_FRONTIER.md: 164 x 164)
MORE_RES = 25               # GlobalDefines BONUS_COUNT_PERCENTAGE_MODIFIER_ON_MORE_RESOURCES (option ON in the player's game)


def sim_giant():
    """BONUS -> (eligible median, 'min/median/max' copies) from _work\\sim\\sim_giant4_WM.tsv + check file, if present."""
    out = {}
    p = os.path.join(HERE, 'sim', 'sim_giant4_check.txt')
    if os.path.isfile(p):
        for line in io.open(p, encoding='utf-8'):
            m = re.match(r'^\s+(BONUS_HZ_\w+)\s+(\d+) / ([\d.]+) / (\d+)\s+wanted ([\d.]+)\s+eligible ([\d.]+)', line)
            if m:
                out[m.group(1)] = (float(m.group(6)), '%s/%s/%s' % (m.group(2), m.group(3), m.group(4)),
                                   float(m.group(5)))
    return out


def dynamic_term(r, wanted):
    """reviewer r11-rev-m1: the density term (eligible * 1000 // (iTilesPer * 13)) that the simulated engine count
    'wanted' (median, no More Resources) implies, with the random part at its mean (100 + 4 x 12). The engine and
    HzTapestry._target count canHaveBonus plots, and canHaveBonus refuses a plot that already holds ANY resource
    (CvPlot.cpp 2780) - at placement time on a new map, and on the player's finished map alike. The STATIC eligible
    count of the simulation ignores that and overstated the estimate by 30-60 percent (Cedar 9-10 against 6-8)."""
    return max(0, int(round((wanted + 0.5) * 100 - 148)))


def target_range(r, eligible, wanted=None):
    """CvMapGenerator::calculateNumBonusesToAdd as HzTapestry._target computes it, on the player's Giant map with More
    Resources: (const + four rolls of rand(25) + eligible * 1000 / (iTilesPer * (6 + 7))) * 125 / 100 / 100, at least 1.
    With `wanted` (the simulation's engine count) the density term is the one that count implies (dynamic_term)."""
    def f(rnd):
        dens = dynamic_term(r, wanted) if wanted is not None else int(eligible) * 1000 // (r['tiles'] * (GIANT_WS + 7))
        c = 100 + rnd + dens
        c = c * (100 + MORE_RES) // 100 // 100
        return max(1, c)
    return f(0), f(96)


def own_range(r):
    """canPlaceBonusAt's own range on the player's map: iUniqueRange + world size, halved with More Resources."""
    return (r['uniq'] + GIANT_WS) // 2


def prospect_tsv():
    sim = sim_giant()
    head = ['type', 'name', 'wm_order', 'class', 'reveal_tech', 'reveal_col', 'reveal_era', 'plot_rule', 'never_on',
            'own_range_player_map', 'eligible_giant_sim', 'copies_new_giant_sim', 'target_player_map',
            'spread', 'first_copy_guarantee', 'guarantee_ground', 'when']
    rows = ['\t'.join(head)]
    for i, r in enumerate(T.R):
        sea = r['chain'] == 'sea'
        t = 'BONUS_HZ_' + r['key']
        el, cp, wanted = sim.get(t, (None, 'n/a', None))
        tr = target_range(r, el, wanted) if el is not None else None
        ground = ('an unimproved water plot without a resource, owned by the human player, in the work radius of one of '
                  'his coastal cities') if sea else \
                 ('an unimproved plot without a resource, owned by the human player, in the work radius of one of his cities')
        rows.append('\t'.join([
            t, r['name'], str(i + 1), 'SEAFOOD' if sea else 'MISC', r['reveal'], str(tech_info(r['reveal'])[0]),
            str(tech_info(r['reveal'])[2])[8:], rule_text(r),
            'a city plot; a plot with any resource; a plot with any improvement (any owner); a feature with bNoBonus',
            str(own_range(r)), '%g' % el if el is not None else 'n/a', cp,
            ('%d-%d (engine formula at the scan\'s eligible count; estimate at the simulated count)' % tr) if tr else 'n/a',
            'one copy first on each land area (sea: water body) of 100+ plots that has ground, largest ground first, '
            'then uniform' if not sea else 'one copy first on each water body of 100+ plots that has ground, then uniform',
            'yes, where honest: only if such ground exists; one extra copy, once per game',
            ground,
            'copies: first human turn after install (one question, as rounds 7 and 9); guarantee: first human turn on '
            'which his team knows ' + r['reveal']]))
    return NL.join(rows) + NL


def candidates():
    out = []
    for r in T.R:
        sea = r['chain'] == 'sea'
        e = {'Type': 'BONUS_HZ_' + r['key'], 'cls': 'BONUSCLASS_SEAFOOD' if sea else 'BONUSCLASS_MISC', 'order': 9,
             'const': 100, 'rands': [25, 25, 25, 25], 'iMinAreaSize': r.get('minarea', 3), 'iTilesPer': r['tiles'],
             'iUniqueRange': r['uniq'], 'terrains': r['terrains'], 'features': r['features'],
             'featterrains': r['featterrains'], 'mapcats': ['MAPCATEGORY_EARTH'], 'bArea': 0}
        if not sea:
            e['bHills'] = r.get('hills', 0)
            e['bFlatlands'] = r.get('flat', 0)
            e['bBonusCoastalOnly'] = r.get('coastal', 0)
        if 'minlat' in r:
            e['iMinLatitude'] = r['minlat']
        if 'maxlat' in r:
            e['iMaxLatitude'] = r['maxlat']
        out.append(e)
    return out


def write(rel, text):
    p = os.path.join(WM, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)
    print('wrote', rel, len(text))


def main():
    # technologies: reveal / trade must be live or planned at column 25 or later (DECISIONS_R11 3)
    for r in T.R:
        for t in (r['reveal'], r['trade']):
            i = tech_info(t)
            assert i is not None and i[0] is not None and i[0] > CUTOFF, (r['key'], t, i)
    resolved = {}
    for b in T.B:
        resolved[b['key']] = resolve(b['tech'], b['fallback'])
        t, info, fell = resolved[b['key']]
        if fell:
            print('FALLBACK: %s uses %s (%s not in the plan / game)' % (b['key'], t, b['tech']))
    live_art = live_bonus_art()
    for r in T.R:
        assert r['donor'] in live_art, r['donor']
    write(r'Modules\Horizons\Horizons_WM_CIV4BonusInfos.xml', bonus_xml())
    write(r'Modules\Horizons\Horizons_WM_CIV4ArtDefines_Bonus.xml', art_xml(live_art))
    write(r'Modules\Horizons\zDepend_Horizons_WM_CIV4ImprovementInfos.xml', improvement_xml())
    write(r'Modules\Horizons\Horizons_WM_CIV4BuildingInfos.xml', building_xml(resolved))
    write(r'XML\GameText\Modules\Horizons\Horizons_WM_CIV4GameText.xml', text_xml())
    write('art_WM.tsv', art_tsv())
    write('glyphs_WM.tsv', glyph_tsv())
    write('prospect_WM.tsv', prospect_tsv())
    write(r'_work\sim\cand_WM.json', json.dumps(candidates(), indent=1) + NL)
    res_out = {}
    for r in T.R:
        res_out['BONUS_HZ_' + r['key']] = {'reveal': [r['reveal']] + list(tech_info(r['reveal'])),
                                           'trade': [r['trade']] + list(tech_info(r['trade'])),
                                           'rule': rule_text(r), 'donor': r['donor'], 'donor_file': live_art[r['donor']]['_file']}
    for b in T.B:
        t, info, fell = resolved[b['key']]
        res_out['BUILDING_HZ_' + b['key']] = {'tech': t, 'col': info[0], 'cost_col': info[1], 'era': info[2],
                                              'state': info[3], 'fallback_used': fell, 'cost': COST_BASE[info[1]]}
    write(r'_work\resolved_WM.json', json.dumps(res_out, indent=1, sort_keys=True) + NL)


if __name__ == '__main__':
    main()
