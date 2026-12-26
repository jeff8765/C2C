# -*- coding: utf-8 -*-
"""Batch BR "Lodes" (round 9) generator: writes every staged file of the batch from the one table in br_table.py.

    python gen_br.py

Writes (under HorizonsDev\\staging\\BR):
    Modules\\Horizons\\Horizons_BR_CIV4BonusInfos.xml              14 map resources of open space
    Modules\\Horizons\\Horizons_BR_CIV4ArtDefines_Bonus.xml        their art defines (schema-checked by the game)
    Modules\\Horizons\\Horizons_BR_CIV4ImprovementInfos.xml        11 improvements, valid ONLY on their resources
    Modules\\Horizons\\Horizons_BR_CIV4ArtDefines_Improvement.xml  their art defines (live models, as batch OT)
    Modules\\Horizons\\Horizons_BR_CIV4BuildInfos.xml              one build per improvement
    Modules\\Horizons\\zDepend_Horizons_BR_CIV4UnitInfos.xml       merge entries: the builds for the three space workers
    Modules\\Horizons\\Horizons_BR_CIV4BuildingInfos.xml           14 buildings, one per resource (RawVicinityBonus)
    XML\\GameText\\Modules\\Horizons\\Horizons_BR_CIV4GameText.xml
    art_BR.tsv, glyphs_BR.tsv, _work\\sim\\cand_BR.json
Reads (read-only): content\\r9\\SLOTS_R9.tsv (cost columns), content\\r8\\cost_levels_r8.tsv (cost table).
"""
import json
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import br_table as T  # noqa: E402

BR = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(BR))
sys.path.insert(0, os.path.join(HZ, 'content', 'r9', 'tools_wip'))
import hz_r9  # noqa: E402

NL = '\n'
I3 = '\t\t\t'


def esc(s):
    assert all(ord(ch) < 128 for ch in s), s
    for bad in ('&', '<', '>', '%'):
        assert bad not in s, (bad, s)
    return s


def block(tag, child, vals, ind):
    return ['%s<%s>' % (ind, tag)] + ['%s\t<%s>%d</%s>' % (ind, child, v, child) for v in vals] + ['%s</%s>' % (ind, tag)]


def trim(vals):
    vals = list(vals)
    while len(vals) > 1 and vals[-1] == 0:
        vals.pop()
    return vals


SLOTS = hz_r9.load_slots()
COST = hz_r9.load_cost_levels()


def cost_col(tech):
    return SLOTS[tech]['cost_col']


def era(tech):
    return SLOTS[tech]['era']


def res(key):
    return [r for r in T.R if r['key'] == key][0]


def imp(key):
    return [i for i in T.I if i['key'] == key][0]


# ------------------------------------------------------------------------------------------------ bonuses
def bonus_xml():
    L = ['<?xml version="1.0"?>',
         '<!-- Horizons module, batch BR (round 9 "Firmament", "Lodes"): the first map resources of open space.',
         '     Placed by the map generator itself on new Sol maps (CvMapGenerator::addBonuses; BR_STAGE1.md 1):',
         '     BONUSCLASS_MISC (no class crowding), order 9 (after every live resource), bFlatlands 1 (every space plot is',
         '     flat land), no latitude limits, the zone map category as a second lock. Written by _work\\gen_br.py. -->',
         '<Civ4BonusInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4TerrainSchema.xml">',
         '\t<BonusInfos>']
    for r in T.R:
        k = r['key']
        L.append('\t\t<!-- %s: %s; reveal and trade %s (cost column %d); worked by %s; glyph %d -->'
                 % (r['name'], ', '.join(t[8:] for t in r['terr']), r['reveal'][5:], cost_col(r['reveal']),
                    imp(r['imp'])['name'], r['glyph']))
        L.append('\t\t<BonusInfo>')
        L.append(I3 + '<Type>BONUS_HZ_%s</Type>' % k)
        L.append(I3 + '<Description>TXT_KEY_BONUS_HZ_%s</Description>' % k)
        L.append(I3 + '<Civilopedia>TXT_KEY_BONUS_HZ_%s_PEDIA</Civilopedia>' % k)
        L.append(I3 + '<BonusClassType>BONUSCLASS_MISC</BonusClassType>')
        L.append(I3 + '<ArtDefineTag>ART_DEF_BONUS_HZ_%s</ArtDefineTag>' % k)
        L.append(I3 + '<TechReveal>%s</TechReveal>' % r['reveal'])
        L.append(I3 + '<TechCityTrade>%s</TechCityTrade>' % r['reveal'])
        L += block('YieldChanges', 'iYieldChange', r['yields'], I3)
        cats = sorted(set(T.CAT[t] for t in r['terr']))
        L += [I3 + '<MapCategoryTypes>'] + [I3 + '\t<MapCategoryType>%s</MapCategoryType>' % c for c in cats] + \
             [I3 + '</MapCategoryTypes>']
        if r.get('health'):
            L.append(I3 + '<iHealth>%d</iHealth>' % r['health'])
        if r.get('happy'):
            L.append(I3 + '<iHappiness>%d</iHappiness>' % r['happy'])
        L.append(I3 + '<iPlacementOrder>9</iPlacementOrder>')
        L.append(I3 + '<iConstAppearance>100</iConstAppearance>')
        L += [I3 + '<Rands>'] + [I3 + '\t<iRandApp%d>25</iRandApp%d>' % (n, n) for n in (1, 2, 3, 4)] + [I3 + '</Rands>']
        L.append(I3 + '<iTilesPer>%d</iTilesPer>' % r['tiles'])
        L.append(I3 + '<iUniqueRange>%d</iUniqueRange>' % r['uniq'])
        L.append(I3 + '<bFlatlands>1</bFlatlands>')
        L.append(I3 + '<TerrainBooleans>')
        for t in r['terr']:
            L.append(I3 + '\t<TerrainBoolean><TerrainType>%s</TerrainType><bTerrain>1</bTerrain></TerrainBoolean>' % t)
        L.append(I3 + '</TerrainBooleans>')
        L.append('\t\t</BonusInfo>')
    L += ['\t</BonusInfos>', '</Civ4BonusInfos>']
    return NL.join(L) + NL


ART_HEAD = '<Civ4ArtDefines xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="..\\..\\Xml\\Schema\\Caveman2Cosmos.xsd">'


def bonus_art_xml():
    L = ['<?xml version="1.0"?>',
         '<!-- Horizons module, batch BR: art defines of the 14 resources (validated by the game against Caveman2Cosmos.xsd:',
         '     Type, fScale, fInterfaceScale, NIF, KFM, Button, FontButtonIndex - nothing else). Models: new static NIFs of',
         '     the art3d kit (art_BR.tsv "model" rows), floating, no ground. Glyphs: font symbol row 13 = FontButtonIndex',
         '     -100 ... -87 (empty in both textures, BR_STAGE1.md 4); fallback if they do not show: %d. -->' % T.GLYPH_FALLBACK,
         ART_HEAD,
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
              '\t\t\t<FontButtonIndex>%d</FontButtonIndex>' % (T.GLYPH_FALLBACK if T.USE_GLYPH_FALLBACK else r['glyph']),
              '\t\t</BonusArtInfo>']
    L += ['\t</BonusArtInfos>', '</Civ4ArtDefines>']
    return NL.join(L) + NL


# ------------------------------------------------------------------------------------------------ improvements
def improvement_xml():
    L = ['<?xml version="1.0" encoding="UTF-8"?>',
         '<!-- Horizons module, batch BR: the tile improvements of the 14 space resources. Each is valid ONLY through its',
         '     resources (BonusTypeStructs: bBonusMakesValid + bBonusTrade; no TerrainMakesValids), so it never competes',
         '     with a habitat, array or concentrator on any other plot (CvPlot::canHaveImprovement 2961-2969). On its own',
         '     resource plot the AI values it x5 and anything else /5 (CvValueService::CalculateCityPlotValue): its yields',
         '     therefore follow the parity rule - never below the best live improvement of that terrain, at most 25',
         '     percent above (verify_br.py, DECISIONS 11). Tech rungs on the techs that raise the live ladders.',
         '     Written by _work\\gen_br.py. -->',
         '<Civ4ImprovementInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4TerrainSchema.xml">',
         '\t<ImprovementInfos>']
    for i in T.I:
        k = i['key']
        rs = [r for r in T.R if r['imp'] == k]
        L.append('\t\t<!-- %s: %s; %s (cost column %d) -->' % (i['name'], ', '.join(r['name'] for r in rs), i['tech'][5:],
                                                               cost_col(i['tech'])))
        L.append('\t\t<ImprovementInfo>')
        L.append(I3 + '<Type>IMPROVEMENT_HZ_%s</Type>' % k)
        L.append(I3 + '<Description>TXT_KEY_IMPROVEMENT_HZ_%s</Description>' % k)
        L.append(I3 + '<Civilopedia>TXT_KEY_IMPROVEMENT_HZ_%s_PEDIA</Civilopedia>' % k)
        L.append(I3 + '<ArtDefineTag>ART_DEF_IMPROVEMENT_HZ_%s</ArtDefineTag>' % k)
        L.append(I3 + '<bExtraterresial>1</bExtraterresial>')
        L += block('YieldChanges', 'iYieldChange', i['base'], I3)
        L.append(I3 + '<PrereqTech>%s</PrereqTech>' % i['tech'])
        L.append(I3 + '<iAdvancedStartCost>-1</iAdvancedStartCost>')
        L.append(I3 + '<iPillageGold>50</iPillageGold>')
        L.append(I3 + '<BonusTypeStructs>')
        for r in rs:
            L += [I3 + '\t<BonusTypeStruct>',
                  I3 + '\t\t<BonusType>BONUS_HZ_%s</BonusType>' % r['key'],
                  I3 + '\t\t<bBonusMakesValid>1</bBonusMakesValid>',
                  I3 + '\t\t<bBonusTrade>1</bBonusTrade>',
                  I3 + '\t</BonusTypeStruct>']
        L.append(I3 + '</BonusTypeStructs>')
        if i['rungs']:
            L.append(I3 + '<TechYieldChanges>')
            for tech, y in i['rungs']:
                L += [I3 + '\t<TechYieldChange>', I3 + '\t\t<PrereqTech>%s</PrereqTech>' % tech]
                L += block('TechYields', 'iYield', y, I3 + '\t\t')
                L.append(I3 + '\t</TechYieldChange>')
            L.append(I3 + '</TechYieldChanges>')
        L.append('\t\t</ImprovementInfo>')
    L += ['\t</ImprovementInfos>', '</Civ4ImprovementInfos>']
    return NL.join(L) + NL


def improvement_art_xml():
    L = ['<?xml version="1.0" encoding="iso-8859-1"?>',
         '<!-- Horizons module, batch BR: improvement art defines. Header and element order as P2K_CIV4ArtDefines_Improvement.xml.',
         '     Every model is one a live space improvement already uses (as batch OT did); only the buttons are new. -->',
         ART_HEAD,
         '\t<ImprovementArtInfos>']
    for i in T.I:
        L += ['\t\t<ImprovementArtInfo>',
              '\t\t\t<Type>ART_DEF_IMPROVEMENT_HZ_%s</Type>' % i['key'],
              '\t\t\t<bExtraAnimations>0</bExtraAnimations>',
              '\t\t\t<fScale>%s</fScale>' % i['scale'],
              '\t\t\t<fInterfaceScale>0.5</fInterfaceScale>',
              '\t\t\t<NIF>%s</NIF>' % i['nif'],
              ('\t\t\t<KFM>%s</KFM>' % i['kfm']) if i['kfm'] else '\t\t\t<KFM/>',
              '\t\t\t<Button>Art/Interface/Buttons/Horizons/hz_impr_%s.dds</Button>' % i['key'].lower(),
              '\t\t</ImprovementArtInfo>']
    L += ['\t</ImprovementArtInfos>', '</Civ4ArtDefines>']
    return NL.join(L) + NL


def build_xml():
    L = ['<?xml version="1.0" encoding="UTF-8"?>',
         '<!-- Horizons module, batch BR: one build per improvement (the AI weighs only improvements that have a build).',
         '     iTime below 10000 (CvWorkerService::GetFastestBuildForImprovementType starts its search there); iCost is gold.',
         '     The units that carry the builds: zDepend_Horizons_BR_CIV4UnitInfos.xml. -->',
         '<Civ4BuildInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">',
         '\t<BuildInfos>']
    for i in T.I:
        k = i['key']
        L += ['\t\t<BuildInfo>',
              I3 + '<Type>BUILD_HZ_%s</Type>' % k,
              I3 + '<Description>TXT_KEY_BUILD_HZ_%s</Description>' % k,
              I3 + '<PrereqTech>%s</PrereqTech>' % i['tech'],
              I3 + '<iTime>%d</iTime>' % i['time'],
              I3 + '<iCost>%d</iCost>' % i['gold'],
              I3 + '<bKill>0</bKill>',
              I3 + '<ImprovementType>IMPROVEMENT_HZ_%s</ImprovementType>' % k,
              I3 + '<EntityEvent>ENTITY_EVENT_BUILD</EntityEvent>',
              I3 + '<HotKey>%s</HotKey>' % i['hotkey'],
              I3 + '<iHotKeyPriority>0</iHotKeyPriority>',
              I3 + '<Button>Art/Interface/Buttons/Horizons/hz_impr_%s.dds</Button>' % k.lower(),
              '\t\t</BuildInfo>']
    L += ['\t</BuildInfos>', '</Civ4BuildInfos>']
    return NL.join(L) + NL


def unit_merge_xml():
    L = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<!-- Horizons module, batch BR: gives the 11 BR builds to the three live space workers (as batch OT did; DECISIONS 1).',
         '     Each entry re-declares a P2K unit with nothing but Builds; the loader merges it into the live entry and',
         '     CvUnitInfo::copyNonDefaults unites the Builds lists (OT and WI merge into the same units already).',
         '     FormationType is restated on purpose (read() leaves it empty when absent; CvUnitInfo.cpp 4362 / 5854).',
         '     Do not add other tags here: a restated tag replaces the P2K value. -->',
         '<Civ4UnitInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml">',
         '\t<UnitInfos>']
    for u in T.SPACE_WORKERS:
        L += ['\t\t<UnitInfo>', I3 + '<Type>%s</Type>' % u, I3 + '<Builds>']
        L += [I3 + '\t<BuildType>BUILD_HZ_%s</BuildType>' % i['key'] for i in T.I]
        L += [I3 + '</Builds>', I3 + '<FormationType>FORMATION_TYPE_DEFAULT</FormationType>', '\t\t</UnitInfo>']
    L += ['\t</UnitInfos>', '</Civ4UnitInfos>']
    return NL.join(L) + NL


# ------------------------------------------------------------------------------------------------ buildings
def building_xml():
    L = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<!-- Horizons module, batch BR: one building per space resource. Each needs its resource on an owned plot inside the',
         '     city radius (RawVicinityBonus, CvCity::hasRawVicinityBonus): no improvement, route or connection needed.',
         '     Ordinary buildings, round-9 shape (guide 5). Written by _work\\gen_br.py. -->',
         '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
         '\t<BuildingInfos>']
    for b in T.B:
        k = b['key']
        r = res(b['res'])
        tech = r['reveal']
        cc = cost_col(tech)
        cost = COST[cc]['REG']
        cats = sorted(set(T.CAT[t] for t in r['terr']))
        fx = b['fx']
        L.append('\t\t<!-- %s - %s; needs %s; %s, cost column %d -->' % (b['name'], b['one_line'], r['name'], tech[5:], cc))
        L.append('\t\t<BuildingInfo>')
        L.append(I3 + '<Type>BUILDING_HZ_%s</Type>' % k)
        L += [I3 + '<MapCategoryTypes>'] + [I3 + '\t<MapCategoryType>%s</MapCategoryType>' % c for c in cats] + \
             [I3 + '</MapCategoryTypes>']
        L.append(I3 + '<Description>TXT_KEY_BUILDING_HZ_%s</Description>' % k)
        L.append(I3 + '<Civilopedia>TXT_KEY_BUILDING_HZ_%s_PEDIA</Civilopedia>' % k)
        L.append(I3 + '<Strategy>TXT_KEY_BUILDING_HZ_%s_STRATEGY</Strategy>' % k)
        L.append(I3 + '<Advisor>%s</Advisor>' % b['advisor'])
        L.append(I3 + '<ArtDefineTag>ART_DEF_BUILDING_HZ_%s</ArtDefineTag>' % k)
        L.append(I3 + '<fVisibilityPriority>1</fVisibilityPriority>')
        L.append(I3 + '<PrereqTech>%s</PrereqTech>' % tech)
        L.append(I3 + '<RawVicinityBonus>BONUS_HZ_%s</RawVicinityBonus>' % b['res'])
        L.append(I3 + '<iCost>%d</iCost>' % cost)
        for t in ('iCostSizeModifier', 'iCostCountModifier', 'iCostMaterialsModifier', 'iCostComplexityModifier'):
            L.append(I3 + '<%s>1</%s>' % (t, t))
        L.append(I3 + '<iHurryCostModifier>10000</iHurryCostModifier>')
        if 'yields' in fx:
            L += block('YieldChanges', 'iYield', trim(fx['yields']), I3)
        if 'commerce' in fx:
            L += block('CommerceChanges', 'iCommerce', trim(fx['commerce']), I3)
        if fx.get('health'):
            L.append(I3 + '<iHealth>%d</iHealth>' % fx['health'])
        if fx.get('happy'):
            L.append(I3 + '<iHappiness>%d</iHappiness>' % fx['happy'])
        if fx.get('trademod'):
            L.append(I3 + '<iTradeRouteModifier>%d</iTradeRouteModifier>' % fx['trademod'])
        if fx.get('spacemod'):
            L.append(I3 + '<iSpaceProductionModifier>%d</iSpaceProductionModifier>' % fx['spacemod'])
        if fx.get('specialists'):
            L.append(I3 + '<SpecialistCounts>')
            for s, n in fx['specialists']:
                L += [I3 + '\t<SpecialistCount>', I3 + '\t\t<SpecialistType>%s</SpecialistType>' % s,
                      I3 + '\t\t<iSpecialistCount>%d</iSpecialistCount>' % n, I3 + '\t</SpecialistCount>']
            L.append(I3 + '</SpecialistCounts>')
        L.append(I3 + '<iAsset>4</iAsset>')
        L.append(I3 + '<Flavors>')
        for f, v in b['flavors']:
            L += [I3 + '\t<Flavor>', I3 + '\t\t<FlavorType>%s</FlavorType>' % f, I3 + '\t\t<iFlavor>%d</iFlavor>' % v,
                  I3 + '\t</Flavor>']
        L.append(I3 + '</Flavors>')
        L.append(I3 + '<iConquestProb>66</iConquestProb>')
        L.append('\t\t</BuildingInfo>')
    L += ['\t</BuildingInfos>', '</Civ4BuildingInfos>']
    return NL.join(L) + NL


# ------------------------------------------------------------------------------------------------ text
def text_xml():
    L = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
         'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']

    def t(tag, eng):
        L.extend(['\t<TEXT>', '\t\t<Tag>%s</Tag>' % tag, '\t\t<English>%s</English>' % esc(eng), '\t</TEXT>'])
    for r in T.R:
        t('TXT_KEY_BONUS_HZ_%s' % r['key'], r['name'])
        t('TXT_KEY_BONUS_HZ_%s_PEDIA' % r['key'], r['pedia'])
    for i in T.I:
        t('TXT_KEY_IMPROVEMENT_HZ_%s' % i['key'], i['name'])
        t('TXT_KEY_IMPROVEMENT_HZ_%s_PEDIA' % i['key'], i['pedia'])
        t('TXT_KEY_BUILD_HZ_%s' % i['key'], 'Build [LINK=IMPROVEMENT_HZ_%s]%s[\\LINK]' % (i['key'], i['name']))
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
        rows.append('hz_bonus_%s\ticon\t%s (map resource of open space)\t%s' % (n, r['name'], esc(r['icon_brief'])))
        rows.append('hz_bn_%s\tmodel\t%s (map resource, model on a space plot; 1 plot = 180 units)\t%s'
                    % (n, r['name'], esc(r['model_brief'])))
        rows.append('hz_glyph_%s\tglyph\t%s (font glyph, bonus FontButtonIndex %d = symbol row 13 column %d; fallback '
                    'index %d)\tA sign that reads at 16 pixels: %s.'
                    % (n, r['name'], r['glyph'], r['glyph'] + 100, T.GLYPH_FALLBACK, esc(r['glyph_brief'])))
    for i in T.I:
        n = i['key'].lower()
        rows.append('hz_impr_%s\ticon\t%s (tile improvement and its build)\t%s' % (n, i['name'], esc(i['icon_brief'])))
    for b in T.B:
        n = b['key'].lower()
        rows.append('hz_%s\ticon\t%s\t%s' % (n, b['name'], esc(b['icon_brief'])))
    return NL.join(rows) + NL


def glyph_tsv():
    rows = ['bonus\tfont_index\tsymbol_row\tcolumn\tfallback_index\tglyph']
    for r in T.R:
        rows.append('BONUS_HZ_%s\t%d\t13\t%d\t%d\t%s' % (r['key'], r['glyph'], r['glyph'] + 100, T.GLYPH_FALLBACK,
                                                        r['glyph_brief']))
    return NL.join(rows) + NL


def candidates():
    out = []
    for r in T.R:
        out.append({'Type': 'BONUS_HZ_' + r['key'], 'cls': 'BONUSCLASS_MISC', 'order': 9, 'const': 100,
                    'rands': [25, 25, 25, 25], 'iTilesPer': r['tiles'], 'iUniqueRange': r['uniq'], 'iMinAreaSize': 0,
                    'terrains': r['terr'], 'features': [], 'featterrains': [],
                    'mapcats': sorted(set(T.CAT[t] for t in r['terr'])), 'bArea': 0, 'bHills': 0, 'bFlatlands': 1,
                    'bPeaks': 0})
    return out


def write(rel, text):
    p = os.path.join(BR, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)
    print('wrote', rel, len(text))


def main():
    write(r'Modules\Horizons\Horizons_BR_CIV4BonusInfos.xml', bonus_xml())
    write(r'Modules\Horizons\Horizons_BR_CIV4ArtDefines_Bonus.xml', bonus_art_xml())
    write(r'Modules\Horizons\Horizons_BR_CIV4ImprovementInfos.xml', improvement_xml())
    write(r'Modules\Horizons\Horizons_BR_CIV4ArtDefines_Improvement.xml', improvement_art_xml())
    write(r'Modules\Horizons\Horizons_BR_CIV4BuildInfos.xml', build_xml())
    write(r'Modules\Horizons\zDepend_Horizons_BR_CIV4UnitInfos.xml', unit_merge_xml())
    write(r'Modules\Horizons\Horizons_BR_CIV4BuildingInfos.xml', building_xml())
    write(r'XML\GameText\Modules\Horizons\Horizons_BR_CIV4GameText.xml', text_xml())
    write('art_BR.tsv', art_tsv())
    write('glyphs_BR.tsv', glyph_tsv())
    write(r'_work\sim\cand_BR.json', json.dumps(candidates(), indent=1) + NL)


if __name__ == '__main__':
    main()
