# -*- coding: utf-8 -*-
"""Batch TR generator: writes every staged file of the batch from the one table in tr_table.py.

    python gen_tr.py

Writes (under HorizonsDev\\staging\\TR):
    Modules\\Horizons\\Horizons_TR_CIV4BonusInfos.xml
    Modules\\Horizons\\Horizons_TR_CIV4ArtDefines_Bonus.xml
    Modules\\Horizons\\Horizons_TR_CIV4ImprovementInfos.xml     (merge entries; live PropertyManipulators copied verbatim)
    Modules\\Horizons\\Horizons_TR_CIV4BuildingInfos.xml
    XML\\GameText\\Modules\\Horizons\\Horizons_TR_CIV4GameText.xml
    art_TR.tsv, glyphs_TR.tsv, _work\\sim\\cand_TR.json
Reads the live game read-only: Assets\\XML\\Terrain\\CIV4ImprovementInfos.xml, HorizonsDev\\survey\\house_cost_rule.txt,
content\\r7\\cost_columns.tsv and content\\r7\\TECH_PLAN_R7.tsv.
"""
import csv
import json
import os
import re
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tr_table as T  # noqa: E402

TR = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(TR))
MOD = os.path.dirname(HZ)
ASSETS = os.path.join(MOD, 'Assets')
LIVE_IMP = os.path.join(ASSETS, 'XML', 'Terrain', 'CIV4ImprovementInfos.xml')
NL = '\n'


# ------------------------------------------------------------------------------------------------ costs
def cost_tables():
    base = {}
    for line in open(os.path.join(HZ, 'survey', 'house_cost_rule.txt'), encoding='utf-8'):
        p = line.rstrip('\n').split('\t')
        if len(p) >= 6 and p[0].isdigit():
            base[int(p[0])] = (int(p[2]), int(p[3]), int(p[5]))      # regular, NW, WW
    col = {}
    with open(os.path.join(HZ, 'content', 'r7', 'cost_columns.tsv'), encoding='utf-8') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            col[r['type']] = int(r['cost_col'])
    with open(os.path.join(HZ, 'content', 'r7', 'TECH_PLAN_R7.tsv'), encoding='utf-8') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            col[r['type']] = int(r['cost_col'])          # the plan is authoritative for TECH_HZ_*
    return base, col


def building_cost(b, base, col):
    c = col[b['tech']]
    reg, nw, ww = base[c]
    return {'ord': reg, 'nw': nw, 'ww': ww}[b['kind']], c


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


def prop_source(ind, ptype, amount):
    return ['%s<PropertySource>' % ind,
            '%s\t<PropertySourceType>PROPERTYSOURCE_CONSTANT</PropertySourceType>' % ind,
            '%s\t<PropertyType>%s</PropertyType>' % (ind, ptype),
            '%s\t<iAmountPerTurn>%d</iAmountPerTurn>' % (ind, amount),
            '%s</PropertySource>' % ind]


# ------------------------------------------------------------------------------------------------ bonuses
def bonus_xml():
    L = ['<?xml version="1.0"?>',
         '<!-- Horizons module, batch TR (round 7 "Tapestry"): 17 new map resources placed on Earth by the map generator.',
         '     Class / order / placement after ENGINE_FACTS_R7_BONUS.md recipe (a); iTilesPer tuned with _work\\sim. Written by _work\\gen_tr.py. -->',
         '<Civ4BonusInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4TerrainSchema.xml">',
         '\t<BonusInfos>']
    i3 = '\t\t\t'
    for r in T.R:
        k = r['key']
        sea = r['kind'] == 'sea'
        L.append('\t\t<!-- %s: %s; reveal %s, trade %s; glyph %d -->' % (r['name'], r['kind'], r['reveal'][5:], r['trade'][5:], r['glyph']))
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


def art_xml():
    L = ['<?xml version="1.0"?>',
         '<!-- Horizons module, batch TR: art defines of the 17 new map resources (validated by the game against Caveman2Cosmos.xsd:',
         '     Type, fScale, fInterfaceScale, NIF, KFM, Button, FontButtonIndex - nothing else). Glyphs 233-249 = the free font cells. -->',
         '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">',
         '\t<BonusArtInfos>']
    for r in T.R:
        n = r['key'].lower()
        L += ['\t\t<BonusArtInfo>',
              '\t\t\t<Type>ART_DEF_BONUS_HZ_%s</Type>' % r['key'],
              '\t\t\t<fScale>1.0</fScale>',
              '\t\t\t<fInterfaceScale>1.0</fInterfaceScale>',
              '\t\t\t<NIF>Art/Terrain/Horizons/hz_bn_%s/hz_bn_%s.nif</NIF>' % (n, n),
              '\t\t\t<KFM/>',
              '\t\t\t<Button>Art/Interface/Buttons/Horizons/hz_bonus_%s.dds</Button>' % n,
              '\t\t\t<FontButtonIndex>%d</FontButtonIndex>' % r['glyph'],
              '\t\t</BonusArtInfo>']
    L += ['\t</BonusArtInfos>', '</Civ4ArtDefines>']
    return NL.join(L) + NL


# ------------------------------------------------------------------------------------------------ improvements
def blank_comments(s):
    return re.sub(r'<!--.*?-->', lambda m: re.sub(r'[^\n]', ' ', m.group(0)), s, flags=re.S)


def live_imp_blocks():
    """Type -> verbatim PropertyManipulators text (lines, original indentation) or None; and Type -> upgrade."""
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
        if pm:
            text = raw[s0 + pm.start() + 1:s0 + pm.end()]
            assert bl[s0 + pm.start() + 1:s0 + pm.end()] == text, 'comment inside PropertyManipulators of ' + tm.group(1)
            pmt = text
        else:
            pmt = None
        up = re.search(r'<ImprovementUpgrade>(\w+)</ImprovementUpgrade>', body)
        out[tm.group(1)] = (pmt, up.group(1) if up else None)
    return out


def improvement_order():
    seen = []
    for c in ('plant', 'mine', 'quarry', 'salt', 'sea'):
        for imp in T.CHAINS[c]:
            if imp not in seen:
                seen.append(imp)
    return seen


def improvement_structs():
    """improvement -> [(bonus key, (f,p,c))]"""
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
         '<!-- Horizons module, batch TR: MERGE entries that hook the 17 new map resources into live improvement chains',
         '     (ENGINE_FACTS_R7_BONUS 4.2 / 4.3). Each entry holds only Type, BonusTypeStructs for the NEW resources and - where the',
         '     live improvement has one - its PropertyManipulators block copied verbatim from Assets\\XML\\Terrain\\CIV4ImprovementInfos.xml',
         '     (CvImprovementInfo::copyNonDefaults does not merge that block: without the copy the improvement would lose its',
         '     pollution, trap T5). Every other tag is restored from the live entry by the merge. Written by _work\\gen_tr.py. -->',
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
            L += block('YieldChanges', 'iYieldChange', y, '\t\t\t\t\t')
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
    if 'milprod' in fx:
        L.append(i3 + '<iMilitaryProductionModifier>%d</iMilitaryProductionModifier>' % fx['milprod'])
    if 'routes' in fx:
        L.append(i3 + '<iTradeRoutes>%d</iTradeRoutes>' % fx['routes'])
    if 'gp' in fx:
        L.append(i3 + '<GreatPeopleUnitType>%s</GreatPeopleUnitType>' % fx['gp'][0])
        L.append(i3 + '<iGreatPeopleRateChange>%d</iGreatPeopleRateChange>' % fx['gp'][1])
    if 'free' in fx:
        L.append(i3 + '<ExtraFreeBonuses>')
        for b, n in fx['free']:
            L += [i3 + '\t<ExtraFreeBonus>', i3 + '\t\t<FreeBonus>%s</FreeBonus>' % b,
                  i3 + '\t\t<iNumFreeBonuses>%d</iNumFreeBonuses>' % n, i3 + '\t</ExtraFreeBonus>']
        L.append(i3 + '</ExtraFreeBonuses>')
    if 'bonus_happy' in fx:
        L.append(i3 + '<BonusHappinessChanges>')
        for b, n in fx['bonus_happy']:
            L += [i3 + '\t<BonusHappinessChange>', i3 + '\t\t<BonusType>%s</BonusType>' % b,
                  i3 + '\t\t<iHappinessChange>%d</iHappinessChange>' % n, i3 + '\t</BonusHappinessChange>']
        L.append(i3 + '</BonusHappinessChanges>')
    return L


def props_xml(fx, i3):
    srcs = []
    for key, ptype in (('disease', 'PROPERTY_DISEASE'), ('airpol', 'PROPERTY_AIR_POLLUTION'),
                       ('waterpol', 'PROPERTY_WATER_POLLUTION'), ('tourism', 'PROPERTY_TOURISM')):
        if key in fx:
            srcs += prop_source(i3 + '\t', ptype, fx[key])
    if not srcs:
        return []
    return [i3 + '<PropertyManipulators>'] + srcs + [i3 + '</PropertyManipulators>']


def building_xml(base, col):
    L = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<!-- Horizons module, batch TR: the working places of the 17 new map resources (each needs its resource inside the',
         '     city radius - RawVicinityBonus - so it works with or without the improvement hookup). Written by _work\\gen_tr.py. -->',
         '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
         '\t<BuildingInfos>']
    i3 = '\t\t\t'
    for b in T.B:
        k = b['key']
        ww = b['kind'] == 'ww'
        cost, c = building_cost(b, base, col)
        L.append('\t\t<!-- %s (%s) - %s; %s, cost column %d -->' % (b['name'], 'World Wonder' if ww else 'ordinary', b['one_line'], b['tech'][5:], c))
        L.append('\t\t<BuildingInfo>')
        L.append(i3 + '<Type>BUILDING_HZ_%s</Type>' % k)
        if ww:
            L.append(i3 + '<iMaxGlobalInstances>1</iMaxGlobalInstances>')
        L += [i3 + '<MapCategoryTypes>', i3 + '\t<MapCategoryType>MAPCATEGORY_EARTH</MapCategoryType>', i3 + '</MapCategoryTypes>']
        L.append(i3 + '<Description>TXT_KEY_BUILDING_HZ_%s</Description>' % k)
        L.append(i3 + '<Civilopedia>TXT_KEY_BUILDING_HZ_%s_PEDIA</Civilopedia>' % k)
        L.append(i3 + '<Strategy>TXT_KEY_BUILDING_HZ_%s_STRATEGY</Strategy>' % k)
        L.append(i3 + '<Advisor>%s</Advisor>' % b['advisor'])
        L.append(i3 + '<ArtDefineTag>ART_DEF_BUILDING_HZ_%s</ArtDefineTag>' % k)
        if ww:
            L.append(i3 + '<MovieDefineTag>ART_DEF_MOVIE_HZ_%s</MovieDefineTag>' % k)
            L.append(i3 + '<fVisibilityPriority>1</fVisibilityPriority>')
        L.append(i3 + '<PrereqTech>%s</PrereqTech>' % b['tech'])
        L.append(i3 + '<RawVicinityBonus>BONUS_HZ_%s</RawVicinityBonus>' % b['res'])
        if b.get('obsolete'):
            L.append(i3 + '<ObsoleteTech>%s</ObsoleteTech>' % b['obsolete'])
        L.append(i3 + '<iCost>%d</iCost>' % cost)
        L.append(i3 + '<iCostSizeModifier>2</iCostSizeModifier>')
        L.append(i3 + '<iCostCountModifier>%d</iCostCountModifier>' % (0 if ww else 1))
        L.append(i3 + '<iCostMaterialsModifier>1</iCostMaterialsModifier>')
        L.append(i3 + '<iCostComplexityModifier>1</iCostComplexityModifier>')
        L += fx_xml(b['fx'], i3)
        if ww:
            L.append(i3 + '<iAsset>%d</iAsset>' % 6)
        L.append(i3 + '<Flavors>')
        for f, v in b['flavors']:
            L += [i3 + '\t<Flavor>', i3 + '\t\t<FlavorType>%s</FlavorType>' % f, i3 + '\t\t<iFlavor>%d</iFlavor>' % v, i3 + '\t</Flavor>']
        L.append(i3 + '</Flavors>')
        if ww:
            L.append(i3 + '<iConquestProb>100</iConquestProb>')
        L.append(i3 + '<iHurryCostModifier>100</iHurryCostModifier>')
        if ww:
            L.append(i3 + '<bNukeImmune>1</bNukeImmune>')
        L += props_xml(b['fx'], i3)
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
    for r in T.R:
        n = r['key'].lower()
        rows.append('hz_bonus_%s\ticon\t%s (map resource)\t%s' % (n, r['name'], esc(r['icon_brief'])))
        rows.append('hz_bn_%s\tmodel\t%s (map resource, 3D model on the plot)\t%s' % (n, r['name'], esc(r['model_brief'])))
        rows.append('hz_glyph_%s\tglyph\t%s (font glyph, cell %d)\tA 2-3 colour symbol that reads at 16 pixels: %s.' % (n, r['name'], r['glyph'], esc(r['glyph_brief'])))
    for b in T.B:
        n = b['key'].lower()
        rows.append('hz_%s\ticon\t%s\t%s' % (n, b['name'], esc(b['icon_brief'])))
        if b['kind'] == 'ww':
            rows.append('hz_%s\tsplash\t%s\t%s' % (n, b['name'], esc(b['splash_brief'])))
    return NL.join(rows) + NL


def glyph_tsv():
    rows = ['bonus\tfont_index\tchar\tglyph']
    for r in T.R:
        rows.append('BONUS_HZ_%s\t%d\t%d\t%s' % (r['key'], r['glyph'], 8900 + r['glyph'], r['glyph_brief']))
    return NL.join(rows) + NL


def candidates():
    out = []
    for r in T.R:
        sea = r['kind'] == 'sea'
        e = {'Type': 'BONUS_HZ_' + r['key'], 'cls': 'BONUSCLASS_SEAFOOD' if sea else 'BONUSCLASS_MISC', 'order': 9,
             'const': 100, 'rands': [25, 25, 25, 25], 'iMinAreaSize': r.get('minarea', 3), 'iTilesPer': r['tiles'],
             'iUniqueRange': r['uniq'], 'terrains': r['terrains'], 'features': r['features'], 'featterrains': r['featterrains'],
             'mapcats': ['MAPCATEGORY_EARTH'], 'bArea': 0}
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
    p = os.path.join(TR, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)
    print('wrote', rel, len(text))


def main():
    base, col = cost_tables()
    write(r'Modules\Horizons\Horizons_TR_CIV4BonusInfos.xml', bonus_xml())
    write(r'Modules\Horizons\Horizons_TR_CIV4ArtDefines_Bonus.xml', art_xml())
    write(r'Modules\Horizons\Horizons_TR_CIV4ImprovementInfos.xml', improvement_xml())
    write(r'Modules\Horizons\Horizons_TR_CIV4BuildingInfos.xml', building_xml(base, col))
    write(r'XML\GameText\Modules\Horizons\Horizons_TR_CIV4GameText.xml', text_xml())
    write('art_TR.tsv', art_tsv())
    write('glyphs_TR.tsv', glyph_tsv())
    write(r'_work\sim\cand_TR.json', json.dumps(candidates(), indent=1) + NL)


if __name__ == '__main__':
    main()
