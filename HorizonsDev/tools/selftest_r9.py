# -*- coding: utf-8 -*-
"""The proof of validate_r9.py: the correct fixtures pass, and one deliberate violation per rule is caught.

    python selftest_r9.py                 every case (about 10 s each, one at a time, one core)
    python selftest_r9.py --good          only the correct fixtures
    python selftest_r9.py --case <text>   only the cases whose name contains <text>

The correct batches come from gen_fixtures_r9.py (fixtures\\good\\<B>). Each case copies one of them to
fixtures\\broken\\<case>\\<B>, changes one thing, runs the validator on it and expects a line with the rule id at the
level the case names. HZ_STAGING is a scratch staging root (fixtures\\staging) holding only a copy of the good BG, so
the proof does not depend on what the authors have staged (and R9-F4 has a round-9 batch to refer to).
Writes only under tools\\fixtures_r9. Result table: fixtures\\SELFTEST_R9.txt.
"""
import io
import os
import re
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
FIX = os.path.join(HERE, 'fixtures_r9')     # HZ\tools\fixtures_r9 (tools_wip: fixtures)
GOOD = os.path.join(FIX, 'good')
BROKEN = os.path.join(FIX, 'broken')
STAGE = os.path.join(FIX, 'staging')
BLD = 'Modules/Horizons/Horizons_%s_CIV4BuildingInfos.xml'
TXT = 'XML/GameText/Modules/Horizons/Horizons_%s_CIV4GameText.xml'


def rd(root, rel):
    return io.open(os.path.join(root, rel), encoding='utf-8').read()


def wr(root, rel, s):
    p = os.path.join(root, rel)
    if not os.path.isdir(os.path.dirname(p)):
        os.makedirs(os.path.dirname(p))
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s)


def entry_sub(root, b, typ, old, new, rel=None, count=1):
    """replace old -> new inside the <BuildingInfo> (or other entry) whose Type is typ"""
    rel = rel or BLD % b
    s = rd(root, rel)
    i = s.index('<Type>%s</Type>' % typ)
    start = s.rfind('\n<', 0, i)
    end = s.index('\n</', i)
    block = s[start:end]
    if old not in block:
        raise AssertionError('%s not in %s' % (old, typ))
    s = s[:start] + block.replace(old, new, count) + s[end:]
    wr(root, rel, s)


def add_tag(root, b, typ, xml, rel=None):
    entry_sub(root, b, typ, '<Type>%s</Type>' % typ, '<Type>%s</Type>%s' % (typ, xml), rel)


def file_sub(root, rel, old, new, count=1):
    s = rd(root, rel)
    if old not in s:
        raise AssertionError('%s not in %s' % (old, rel))
    wr(root, rel, s.replace(old, new, count))


def T(b, n):
    return 'BUILDING_HZ_FIXTURE_%s_%02d' % (b, n)


def nw_of(root, b):
    s = rd(root, BLD % b)
    return re.findall(r'<Type>(\w+)</Type>\s*<iMaxPlayerInstances>1', s)


def reg_of(root, b, k=0):
    s = rd(root, BLD % b)
    ts = re.findall(r'<Type>(\w+)</Type>\s*<Description>', s)
    return ts[k]


# ---------------------------------------------------------------- the cases: (name, batch, change(root), rule, level)
def c_bad_name(r):
    os.rename(os.path.join(r, BLD % 'BS'), os.path.join(r, 'Modules/Horizons/Horizons_XQ_CIV4BuildingInfos.xml'))


def c_tech_file(r):
    wr(r, 'Modules/Horizons/Horizons_BS_CIV4TechInfos.xml', "<?xml version='1.0'?><Civ4TechInfos "
       'xmlns="x-schema:../../XML/Schema/C2C_CIV4TechnologiesSchema.xml"><TechInfos></TechInfos></Civ4TechInfos>')


def c_merge(r):
    wr(r, 'Modules/Horizons/zDepend_Horizons_BS_CIV4BuildingInfos.xml', "<?xml version='1.0'?><Civ4BuildingInfos "
       'xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml"><BuildingInfos><BuildingInfo>'
       '<Type>BUILDING_HZ_BERNAL_SPHERE</Type><iHealth>1</iHealth></BuildingInfo></BuildingInfos></Civ4BuildingInfos>')


def c_other_batch(r):
    entry_sub(r, 'BS', T('BS', 2), '</MapCategoryTypes>',
              '</MapCategoryTypes><PrereqInCityBuildings><BuildingType>BUILDING_HZ_CHARTER_ACADEMY</BuildingType>'
              '</PrereqInCityBuildings>')


def c_one_cat(r):
    entry_sub(r, 'BS', T('BS', 2), '<MapCategoryType>MAPCATEGORY_SOLAR_SYSTEM</MapCategoryType>', '')


def c_earth(r):
    entry_sub(r, 'BS', T('BS', 2), '<MapCategoryTypes>', '<MapCategoryTypes><MapCategoryType>MAPCATEGORY_EARTH'
                                                          '</MapCategoryType>')


def c_gate(r):
    entry_sub(r, 'BS', T('BS', 2), '</MapCategoryTypes>', '</MapCategoryTypes><PrereqOrTerrain><PrereqTerrain>'
              '<TerrainType>TERRAIN_INNER_SOLAR_SYSTEM</TerrainType><bPrereqTerrain>1</bPrereqTerrain></PrereqTerrain>'
              '</PrereqOrTerrain>')


def c_early_tech(r):
    s = rd(r, BLD % 'BS')
    m = re.search(r'<Type>%s</Type>.*?<PrereqTech>(\w+)</PrereqTech>' % T('BS', 3), s, re.S)
    entry_sub(r, 'BS', T('BS', 3), m.group(1), 'TECH_COMPUTERS')


def c_cost(r):
    s = rd(r, BLD % 'BS')
    m = re.search(r'<Type>%s</Type>.*?<iCost>(\d+)</iCost>' % T('BS', 2), s, re.S)
    entry_sub(r, 'BS', T('BS', 2), '<iCost>%s</iCost>' % m.group(1), '<iCost>%d</iCost>' % (int(m.group(1)) + 5))


def c_hurry(r):
    entry_sub(r, 'BS', T('BS', 2), '<iHurryCostModifier>10000', '<iHurryCostModifier>100')


def c_conquest(r):
    entry_sub(r, 'BS', T('BS', 2), '<iConquestProb>66', '<iConquestProb>50')


def c_nw_capture(r):
    entry_sub(r, 'BS', nw_of(r, 'BS')[0], '<bNeverCapture>1</bNeverCapture>', '')


def c_no_strategy(r):
    entry_sub(r, 'BS', T('BS', 2), '<Strategy>TXT_KEY_%s_STRATEGY</Strategy>' % T('BS', 2), '')


def c_prereq_pop(r):
    add_tag(r, 'BS', T('BS', 2), '<iPrereqPopulation>30</iPrereqPopulation>')


def c_ww_in_slots(r):
    add_tag(r, 'BS', T('BS', 2), '<iMaxGlobalInstances>1</iMaxGlobalInstances>')


def c_commerce(r):
    entry_sub(r, 'BS', T('BS', 2), '<iCommerce>10</iCommerce>', '<iCommerce>100</iCommerce>')


def c_production(r):
    add_tag(r, 'BS', T('BS', 2), '<YieldChanges><iYield>0</iYield><iYield>50</iYield><iYield>0</iYield></YieldChanges>')


def c_happy(r):
    add_tag(r, 'BS', T('BS', 2), '<iHappiness>6</iHappiness><iHealth>3</iHealth>')


def c_specialists(r):
    add_tag(r, 'BS', T('BS', 2), '<SpecialistCounts><SpecialistCount><SpecialistType>SPECIALIST_SCIENTIST'
                                 '</SpecialistType><iSpecialistCount>3</iSpecialistCount></SpecialistCount>'
                                 '</SpecialistCounts>')


def c_property(r):
    add_tag(r, 'BS', T('BS', 2), '<PropertyManipulators><PropertySource><PropertySourceType>PROPERTYSOURCE_CONSTANT'
                                 '</PropertySourceType><PropertyType>PROPERTY_EDUCATION</PropertyType><iAmountPerTurn>60'
                                 '</iAmountPerTurn></PropertySource></PropertyManipulators>')


def c_modifier(r):
    add_tag(r, 'BS', T('BS', 2), '<CommerceModifiers><iCommerce>0</iCommerce><iCommerce>5</iCommerce></CommerceModifiers>')


def c_two_modifiers(r):
    add_tag(r, 'BS', T('BS', 2), '<CommerceModifiers><iCommerce>0</iCommerce><iCommerce>2</iCommerce></CommerceModifiers>'
                                 '<iGreatPeopleRateModifier>2</iGreatPeopleRateModifier>')


def c_global_modifier(r):
    add_tag(r, 'BS', T('BS', 2), '<GlobalCommerceModifiers><iCommerce>0</iCommerce><iCommerce>1</iCommerce>'
                                 '</GlobalCommerceModifiers>')


def c_other_modifier(r):
    add_tag(r, 'BS', T('BS', 2), '<iAnarchyModifier>-20</iAnarchyModifier>')


def c_maintenance(r):
    add_tag(r, 'BS', T('BS', 2), '<iMaintenanceModifier>-10</iMaintenanceModifier>')


def c_food(r):
    add_tag(r, 'BS', T('BS', 2), '<YieldChanges><iYield>2</iYield><iYield>0</iYield><iYield>0</iYield></YieldChanges>')


def c_food_kept(r):
    add_tag(r, 'BS', T('BS', 2), '<iFoodKept>10</iFoodKept>')


def c_per_pop(r):
    add_tag(r, 'BS', T('BS', 2), '<CommercePerPopChanges><iCommerce>0</iCommerce><iCommerce>10</iCommerce>'
                                 '</CommercePerPopChanges>')


def c_free_tech(r):
    add_tag(r, 'BS', T('BS', 2), '<iFreeTechs>1</iFreeTechs>')


def c_golden(r):
    add_tag(r, 'BS', T('BS', 2), '<bGoldenAge>1</bGoldenAge>')


def c_pop_gift(r):
    add_tag(r, 'BS', T('BS', 2), '<iGlobalPopulationChange>1</iGlobalPopulationChange>')


def c_station(r):
    entry_sub(r, 'BS', T('BS', 2), '</MapCategoryTypes>', '</MapCategoryTypes><PrereqInCityBuildings><BuildingType>'
              'BUILDING_HZ_SWARM_FOUNDRY</BuildingType></PrereqInCityBuildings>')


def c_route(r):
    add_tag(r, 'BS', T('BS', 2), '<iTradeRoutes>1</iTradeRoutes>')


def c_free_spec(r):
    add_tag(r, 'BS', T('BS', 2), '<FreeSpecialistCounts><SpecialistCount><SpecialistType>SPECIALIST_SCIENTIST'
                                 '</SpecialistType><iSpecialistCount>1</iSpecialistCount></SpecialistCount>'
                                 '</FreeSpecialistCounts>')


def c_plot_yield(r):
    add_tag(r, 'BS', T('BS', 2), '<TerrainYieldChanges><TerrainYieldChange><TerrainType>TERRAIN_INNER_SOLAR_SYSTEM'
                                 '</TerrainType><YieldChanges><iYield>0</iYield><iYield>1</iYield></YieldChanges>'
                                 '</TerrainYieldChange></TerrainYieldChanges>')


def c_religion(r):
    add_tag(r, 'BS', T('BS', 2), '<PrereqReligion>RELIGION_CHRISTIANITY</PrereqReligion>')


def c_wrong_era_move(r):
    s = rd(r, BLD % 'BS')
    m = re.search(r'<Type>%s</Type>.*?<PrereqTech>(\w+)</PrereqTech>' % T('BS', 3), s, re.S)
    entry_sub(r, 'BS', T('BS', 3), m.group(1), 'TECH_PHASING')


def c_drop_building(r):
    s = rd(r, BLD % 'BS')
    i = s.index('<Type>%s</Type>' % T('BS', 4))
    start = s.rfind('<BuildingInfo>', 0, i)
    end = s.index('</BuildingInfo>', i) + len('</BuildingInfo>')
    wr(r, BLD % 'BS', s[:start] + s[end:])


def c_nw_count(r):
    entry_sub(r, 'BS', nw_of(r, 'BS')[0], '<iMaxPlayerInstances>1</iMaxPlayerInstances>', '')


def c_gp(r):
    add_tag(r, 'BS', T('BS', 2), '<iGreatPeopleRateChange>5</iGreatPeopleRateChange>')


def c_gp_count(r):
    for n in range(2, 10):
        add_tag(r, 'BS', reg_of(r, 'BS', n), '<iGreatPeopleRateChange>1</iGreatPeopleRateChange>')


def c_no_pedia(r):
    entry_sub(r, 'BS', T('BS', 2), '<Civilopedia>TXT_KEY_%s_PEDIA</Civilopedia>' % T('BS', 2), '')


def c_percent(r):
    file_sub(r, TXT % 'BS', 'its era and class', 'its era and 100 &#37; class')


def c_dash(r):
    file_sub(r, TXT % 'BS', 'its era and class', 'its era &#8212; and class')


def c_short_pedia(r):
    file_sub(r, TXT % 'BS', 'This fixture stands in for a real building of the round.', 'Short.')
    s = rd(r, TXT % 'BS')
    s = re.sub(r'(<Tag>TXT_KEY_%s_PEDIA</Tag><English>)[^<]*' % T('BS', 2), r'\1Too short a pedia text.', s)
    wr(r, TXT % 'BS', s)


def c_long_strategy(r):
    s = rd(r, TXT % 'BS')
    s = re.sub(r'(<Tag>TXT_KEY_%s_STRATEGY</Tag><English>)[^<]*' % T('BS', 2), r'\1One. Two. Three.', s)
    wr(r, TXT % 'BS', s)


def c_no_art(r):
    os.remove(os.path.join(r, 'art_BS.tsv'))


def c_art_row(r):
    s = rd(r, 'art_BS.tsv')
    s = re.sub(r'\nhz_fixture_bs_02\ticon[^\n]*', '', s)
    wr(r, 'art_BS.tsv', s)


def c_art_id(r):
    s = rd(r, 'art_BS.tsv')
    wr(r, 'art_BS.tsv', s + 'HZ-Bad Id\ticon\tx\ty\n')


def c_name(r):
    s = rd(r, TXT % 'BS')
    s = re.sub(r'(<Tag>TXT_KEY_%s</Tag><English>)[^<]*' % T('BS', 2), r'\1Bernal Sphere', s)
    wr(r, TXT % 'BS', s)


def c_no_work(r):
    os.remove(os.path.join(r, 'notes_BS.md'))


# BG
def c_bg_exclusive(r):
    entry_sub(r, 'BG', 'BUILDING_HZ_CHARTER_ACADEMY', '</MapCategoryTypes>', '</MapCategoryTypes><PrereqNotInCityBuildings>'
              '<BuildingType>BUILDING_HZ_CHARTER_FORUM</BuildingType></PrereqNotInCityBuildings>')


def c_bg_hull(r):
    entry_sub(r, 'BG', 'BUILDING_HZ_CHARTER_ACADEMY', 'BUILDING_HZ_BERNAL_SPHERE', 'BUILDING_HZ_STANFORD_TORUS')


def c_bg_gate30(r):
    entry_sub(r, 'BG', 'BUILDING_HZ_CHARTER_ACADEMY', '<Constant>30</Constant>', '<Constant>20</Constant>')


def c_bg_gate_step(r):
    entry_sub(r, 'BG', 'BUILDING_HZ_FIXTURE_BG_RETREAT_2', '<Constant>90</Constant>', '<Constant>80</Constant>')


def c_bg_chain(r):
    entry_sub(r, 'BG', 'BUILDING_HZ_FIXTURE_BG_RETREAT_3', '<BuildingType>BUILDING_HZ_FIXTURE_BG_RETREAT_2</BuildingType>', '')


def c_bg_missing(r):
    file_sub(r, BLD % 'BG', '<Type>BUILDING_HZ_CHARTER_FORUM</Type>', '<Type>BUILDING_HZ_CHARTER_FORUMS</Type>')


def c_bg_flavor(r):
    entry_sub(r, 'BG', 'BUILDING_HZ_CHARTER_FORUM', '<iFlavor>10</iFlavor>', '<iFlavor>40</iFlavor>')


def c_bg_perpop_step(r):
    add_tag(r, 'BG', 'BUILDING_HZ_FIXTURE_BG_FORUM_2', '<CommercePerPopChanges><iCommerce>0</iCommerce><iCommerce>0'
                                                       '</iCommerce><iCommerce>0</iCommerce><iCommerce>10</iCommerce>'
                                                       '</CommercePerPopChanges>')


def c_bg_perpop_big(r):
    entry_sub(r, 'BG', 'BUILDING_HZ_CHARTER_ACADEMY', '<iCommerce>20</iCommerce>', '<iCommerce>40</iCommerce>')


def c_bg_modifier(r):
    add_tag(r, 'BG', 'BUILDING_HZ_FIXTURE_BG_FOUNDRY_2', '<YieldModifiers><iYield>0</iYield><iYield>5</iYield>'
                                                         '</YieldModifiers>')


def c_bg_charter_modifier_ok(r):
    add_tag(r, 'BG', 'BUILDING_HZ_CHARTER_FOUNDRY', '<YieldModifiers><iYield>0</iYield><iYield>5</iYield></YieldModifiers>')


def c_bg_granary_food(r):
    for n in (1, 2, 3, 4):
        add_tag(r, 'BG', 'BUILDING_HZ_FIXTURE_BG_GRANARY_%d' % n, '<YieldChanges><iYield>30</iYield><iYield>0</iYield>'
                                                                 '</YieldChanges>')


def c_bg_route(r):
    add_tag(r, 'BG', 'BUILDING_HZ_FIXTURE_BG_FREE_PORT_3', '<iTradeRoutes>1</iTradeRoutes>')


# BZ
def c_bz_both(r):
    entry_sub(r, 'BZ', T('BZ', 1), '<MapCategoryTypes>', '<MapCategoryTypes><MapCategoryType>MAPCATEGORY_SOLAR_SYSTEM'
                                                          '</MapCategoryType>')


def c_bz_terrain(r):
    entry_sub(r, 'BZ', T('BZ', 12), 'TERRAIN_INNER_SOLAR_SYSTEM', 'TERRAIN_ORBIT')


def c_bz_line(r):
    entry_sub(r, 'BZ', T('BZ', 12), 'TERRAIN_INNER_SOLAR_SYSTEM', 'TERRAIN_OUTER_SOLAR_SYSTEM')


def c_bz_feature(r):
    entry_sub(r, 'BZ', T('BZ', 12), '<PrereqOrTerrain><PrereqTerrain><TerrainType>TERRAIN_INNER_SOLAR_SYSTEM</TerrainType>'
              '<bPrereqTerrain>1</bPrereqTerrain></PrereqTerrain></PrereqOrTerrain>',
              '<PrereqOrFeature><PrereqFeature><FeatureType>FEATURE_FOREST</FeatureType><bPrereqFeature>1</bPrereqFeature>'
              '</PrereqFeature></PrereqOrFeature>')


# tools 2026-11-16: decisions 12, 21, 22 and the BZ line count
def c_flammability(r):
    add_tag(r, 'BS', T('BS', 2), '<PropertyManipulators><PropertySource><PropertySourceType>PROPERTYSOURCE_CONSTANT'
                                 '</PropertySourceType><PropertyType>PROPERTY_FLAMMABILITY</PropertyType><iAmountPerTurn>-5'
                                 '</iAmountPerTurn></PropertySource></PropertyManipulators>')


def c_flammability_static_ok(r):
    add_tag(r, 'BS', T('BS', 2), '<Properties><Property><PropertyType>PROPERTY_FLAMMABILITY</PropertyType>'
                                 '<iPropertyValue>-10</iPropertyValue></Property></Properties>')


def _gbec(partner, amount):
    return ('<GlobalBuildingExtraCommerces><BuildingExtraCommerce><BuildingType>%s</BuildingType><CommerceChanges>'
            '<iCommerce>0</iCommerce><iCommerce>0</iCommerce><iCommerce>%d</iCommerce></CommerceChanges>'
            '</BuildingExtraCommerce></GlobalBuildingExtraCommerces>' % (partner, amount))


def c_gbec_big(r):
    add_tag(r, 'BS', nw_of(r, 'BS')[0], _gbec(T('BS', 2), 7))


def c_gbec_five(r):
    for t in nw_of(r, 'BS')[:5]:
        add_tag(r, 'BS', t, _gbec(T('BS', 2), 2))


def c_gbec_four_ok(r):
    for t in nw_of(r, 'BS')[:4]:
        add_tag(r, 'BS', t, _gbec(T('BS', 2), 5))


def c_gbec_live(r):
    # decision 25: a live building an orbital city can build is a lawful partner (the round-3 hull)
    add_tag(r, 'BS', nw_of(r, 'BS')[0], _gbec('BUILDING_HZ_BERNAL_SPHERE', 3))


def c_gbec_not_orbital(r):
    # a live building no orbital city can build (the Martian colony core)
    add_tag(r, 'BS', nw_of(r, 'BS')[0], _gbec('BUILDING_SPACE_COLONY_MARTIAN', 3))


def c_gbec_other_r9(r):
    # a building of ANOTHER round-9 batch (BG's charter, staged in the scratch staging)
    add_tag(r, 'BS', nw_of(r, 'BS')[0], _gbec('BUILDING_HZ_CHARTER_ACADEMY', 3))


def c_gbec_ordinary(r):
    add_tag(r, 'BS', T('BS', 2), _gbec(T('BS', 3), 3))


def c_military(r):
    add_tag(r, 'BS', T('BS', 2), '<iMilitaryProductionModifier>3</iMilitaryProductionModifier>')


_OUTER = ('<PrereqOrTerrain><PrereqTerrain><TerrainType>TERRAIN_OUTER_SOLAR_SYSTEM</TerrainType>'
          '<bPrereqTerrain>1</bPrereqTerrain></PrereqTerrain></PrereqOrTerrain>')


def _feature(f):
    return ('<PrereqOrFeature><PrereqFeature><FeatureType>%s</FeatureType><bPrereqFeature>1</bPrereqFeature>'
            '</PrereqFeature></PrereqOrFeature>' % f)


def c_bz_asteroids_ok(r):
    entry_sub(r, 'BZ', T('BZ', 20), _OUTER, _feature('FEATURE_ASTEROIDS'))


def c_bz_oort_in_belt(r):
    entry_sub(r, 'BZ', T('BZ', 20), _OUTER, _feature('FEATURE_OORT_CLOUD'))


# BA (support batch, R9-F6): the fixture is a copy of the real staging\BA
def c_ba_building(r):
    wr(r, 'Modules/Horizons/Horizons_BA_CIV4BuildingInfos.xml', "<?xml version='1.0'?><Civ4BuildingInfos "
       'xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml"><BuildingInfos><BuildingInfo>'
       '<Type>BUILDING_HZ_FIXTURE_BA_01</Type></BuildingInfo></BuildingInfos></Civ4BuildingInfos>')


def c_ba_python(r):
    wr(r, 'Python/Contrib/HzStray.py', '# not registered\n')


def c_ba_ok(r):
    pass


# BI
def c_bi_three_makers(r):
    for n in (3, 4):
        entry_sub(r, 'BI', T('BI', n), 'BONUS_HZ_BEAMED_POWER', 'BONUS_HZ_FIXTURE_FOAM')


def c_bi_unused(r):
    for n in (14, 16):
        entry_sub(r, 'BI', T('BI', n), 'BONUS_HZ_FIXTURE_FIBRE', 'BONUS_HZ_ORBITAL_HARVEST')


def c_bi_live(r):
    for n in (1, 2):
        entry_sub(r, 'BI', T('BI', n), '<ExtraFreeBonuses><ExtraFreeBonus><FreeBonus>BONUS_HZ_BEAMED_POWER</FreeBonus>'
                  '<iNumFreeBonuses>1</iNumFreeBonuses></ExtraFreeBonus></ExtraFreeBonuses>', '')


def c_bi_prefix(r):
    file_sub(r, 'Modules/Horizons/Horizons_BI_CIV4BonusInfos.xml', '<Type>BONUS_HZ_FIXTURE_FOAM</Type>',
             '<Type>BONUS_FIXTURE_FOAM</Type>')


def c_bi_modifier(r):
    add_tag(r, 'BI', T('BI', 20), '<BonusProductionModifiers><BonusProductionModifier><BonusType>BONUS_HZ_FIXTURE_FOAM'
                                  '</BonusType><iProductonModifier>8</iProductonModifier></BonusProductionModifier>'
                                  '</BonusProductionModifiers>')


# BH
def c_bh_food(r):
    entry_sub(r, 'BH', T('BH', 1), '<iYield>15</iYield>', '<iYield>16</iYield>')


def c_bh_perpop(r):
    add_tag(r, 'BH', T('BH', 14), '<iHappinessPercentPerPopulation>2</iHappinessPercentPerPopulation>')


# BX
def c_bx_nw(r):
    entry_sub(r, 'BX', T('BX', 3), '<iMaxGlobalInstances>1</iMaxGlobalInstances>', '<iMaxPlayerInstances>1</iMaxPlayerInstances>')


def c_bx_same_tech(r):
    s = rd(r, BLD % 'BX')
    t1 = re.search(r'<Type>%s</Type>.*?<PrereqTech>(\w+)</PrereqTech>' % T('BX', 3), s, re.S).group(1)
    t2 = re.search(r'<Type>%s</Type>.*?<PrereqTech>(\w+)</PrereqTech>' % T('BX', 4), s, re.S).group(1)
    s2 = re.search(r'<Type>%s</Type>.*?<iCost>(\d+)</iCost>' % T('BX', 3), s, re.S).group(1)
    s4 = re.search(r'<Type>%s</Type>.*?<iCost>(\d+)</iCost>' % T('BX', 4), s, re.S).group(1)
    entry_sub(r, 'BX', T('BX', 4), '<PrereqTech>%s</PrereqTech>' % t2, '<PrereqTech>%s</PrereqTech>' % t1)
    entry_sub(r, 'BX', T('BX', 4), '<iCost>%s</iCost>' % s4, '<iCost>%s</iCost>' % s2)


def c_bx_count(r):
    for n in (5, 6):
        s = rd(r, BLD % 'BX')
        i = s.index('<Type>%s</Type>' % T('BX', n))
        start = s.rfind('<BuildingInfo>', 0, i)
        end = s.index('</BuildingInfo>', i) + len('</BuildingInfo>')
        wr(r, BLD % 'BX', s[:start] + s[end:])


def _bx_cost(r, f):
    s = rd(r, BLD % 'BX')
    c = int(re.search(r'<Type>%s</Type>.*?<iCost>(\d+)</iCost>' % T('BX', 5), s, re.S).group(1))
    entry_sub(r, 'BX', T('BX', 5), '<iCost>%d</iCost>' % c, '<iCost>%d</iCost>' % f(c))


def c_bx_mega_ok(r):
    _bx_cost(r, lambda c: (int(c * 1.4) // 100) * 100 + 55)


def c_bx_mega_bad(r):
    _bx_cost(r, lambda c: (int(c * 1.6) // 100) * 100 + 55)


def c_bx_asset(r):
    entry_sub(r, 'BX', T('BX', 5), '<iAsset>20</iAsset>', '')


def c_bx_perpop(r):
    add_tag(r, 'BX', T('BX', 5), '<CommercePerPopChanges><iCommerce>0</iCommerce><iCommerce>0</iCommerce><iCommerce>40'
                                 '</iCommerce></CommercePerPopChanges>')


def c_bx_splash(r):
    s = rd(r, 'art_BX.tsv')
    wr(r, 'art_BX.tsv', re.sub(r'\nhz_fixture_bx_05\tsplash[^\n]*', '', s))


def c_bx_planet_gate(r):
    entry_sub(r, 'BX', T('BX', 6), '<MapCategoryType>MAPCATEGORY_CISLUNAR</MapCategoryType>', '')
    entry_sub(r, 'BX', T('BX', 6), '</MapCategoryTypes>', '</MapCategoryTypes><PrereqOrTerrain><PrereqTerrain>'
              '<TerrainType>TERRAIN_VENUS</TerrainType><bPrereqTerrain>1</bPrereqTerrain></PrereqTerrain>'
              '</PrereqOrTerrain>')


def c_bx_one_cat(r):
    entry_sub(r, 'BX', T('BX', 6), '<MapCategoryType>MAPCATEGORY_CISLUNAR</MapCategoryType>', '')


# BR
BRB = 'Modules/Horizons/Horizons_BR_CIV4BonusInfos.xml'


def c_br_reveal(r):
    s = rd(r, BRB)
    t = re.search(r'<TechReveal>(\w+)</TechReveal>', s).group(1)
    file_sub(r, BRB, '<TechReveal>%s</TechReveal>' % t, '<TechReveal>TECH_AGRICULTURE</TechReveal>')


def c_br_terrain(r):
    file_sub(r, BRB, 'TERRAIN_INNER_SOLAR_SYSTEM', 'TERRAIN_GRASSLAND')


def c_br_food(r):
    file_sub(r, BRB, '<YieldChanges><iYieldChange>0</iYieldChange>', '<YieldChanges><iYieldChange>2</iYieldChange>')


def c_br_artdef(r):
    file_sub(r, 'Modules/Horizons/Horizons_BR_CIV4ArtDefines_Bonus.xml', '<Type>ART_DEF_BONUS_HZ_FIXTURE_LODE</Type>',
             '<Type>ART_DEF_BONUS_HZ_FIXTURE_LODES</Type>')


def c_br_font(r):
    file_sub(r, 'Modules/Horizons/Horizons_BR_CIV4ArtDefines_Bonus.xml', '<FontButtonIndex>-364</FontButtonIndex>',
             '<FontButtonIndex>-50</FontButtonIndex>')


def c_br_vicinity(r):
    entry_sub(r, 'BR', T('BR', 1), '<PrereqVicinityBonuses><VicinityBonus>BONUS_HZ_FIXTURE_LODE</VicinityBonus>'
              '</PrereqVicinityBonuses>', '')


def c_br_glyph(r):
    s = rd(r, 'art_BR.tsv')
    wr(r, 'art_BR.tsv', re.sub(r'\nhz_glyph_fixture_lode\tglyph[^\n]*', '', s))


def c_br_improvement(r):
    wr(r, 'Modules/Horizons/Horizons_BR_CIV4ImprovementInfos.xml', "<?xml version='1.0'?><Civ4ImprovementInfos "
       'xmlns="x-schema:../../XML/Schema/C2C_CIV4TerrainSchema.xml"><ImprovementInfos><ImprovementInfo>'
       '<Type>IMPROVEMENT_HZ_FIXTURE_RIG</Type><Description>TXT_KEY_BONUS_HZ_FIXTURE_LODE</Description>'
       '<Civilopedia>TXT_KEY_BONUS_HZ_FIXTURE_LODE_PEDIA</Civilopedia>'
       '<YieldChanges><iYieldChange>3</iYieldChange><iYieldChange>1</iYieldChange><iYieldChange>0</iYieldChange>'
       '</YieldChanges></ImprovementInfo></ImprovementInfos></Civ4ImprovementInfos>')


def c_br_worker(r):
    wr(r, 'Modules/Horizons/zDepend_Horizons_BR_CIV4UnitInfos.xml', "<?xml version='1.0'?><Civ4UnitInfos "
       'xmlns="x-schema:../../XML/Schema/C2C_CIV4UnitSchema.xml"><UnitInfos><UnitInfo><Type>UNIT_WORKER</Type>'
       '<iCost>5</iCost></UnitInfo></UnitInfos></Civ4UnitInfos>')


CASES = [
    ('F1 file of another batch', 'BS', c_bad_name, 'R9-F1', 'ERROR'),
    ('F2 a technology file', 'BS', c_tech_file, 'R9-F2', 'ERROR'),
    ('F3 a merge entry', 'BS', c_merge, 'R9-F3', 'ERROR'),
    ('F4 another round-9 batch named', 'BS', c_other_batch, 'R9-F4', 'ERROR'),
    ('F5 notes missing', 'BS', c_no_work, 'R9-F5', 'WARN'),
    ('M1 one orbital category', 'BS', c_one_cat, 'R9-M1', 'ERROR'),
    ('M2 Earth category', 'BS', c_earth, 'R9-M2', 'ERROR'),
    ('M3 terrain gate in BS', 'BS', c_gate, 'R9-M3', 'WARN'),
    ('K1 early technology', 'BS', c_early_tech, 'R9-K1', 'ERROR'),
    ('C1 cost off the table', 'BS', c_cost, 'R9-C1', 'ERROR'),
    ('S1 hurry modifier', 'BS', c_hurry, 'R9-S1', 'ERROR'),
    ('S2 conquest probability', 'BS', c_conquest, 'R9-S2', 'ERROR'),
    ('S3 NW without bNeverCapture', 'BS', c_nw_capture, 'R9-S3', 'ERROR'),
    ('S5 no Strategy', 'BS', c_no_strategy, 'R9-S5', 'ERROR'),
    ('S6 iPrereqPopulation', 'BS', c_prereq_pop, 'R9-S6', 'ERROR'),
    ('S7 World Wonder in a slot batch', 'BS', c_ww_in_slots, 'R9-S7', 'ERROR'),
    ('E1 commerce cap', 'BS', c_commerce, 'R9-E1', 'ERROR'),
    ('E2 production cap', 'BS', c_production, 'R9-E2', 'ERROR'),
    ('E3 happiness + health cap', 'BS', c_happy, 'R9-E3', 'ERROR'),
    ('E4 specialist cap', 'BS', c_specialists, 'R9-E4', 'ERROR'),
    ('E5 property source', 'BS', c_property, 'R9-E5', 'WARN'),
    ('E6 modifier 5 percent', 'BS', c_modifier, 'R9-E6', 'ERROR'),
    ('E6 two modifiers', 'BS', c_two_modifiers, 'R9-E6', 'ERROR'),
    ('E6 empire-wide modifier', 'BS', c_global_modifier, 'R9-E6', 'ERROR'),
    ('E16 anarchy modifier', 'BS', c_other_modifier, 'R9-E16', 'WARN'),
    ('E7 maintenance', 'BS', c_maintenance, 'R9-E7', 'ERROR'),
    ('E8 food in BS', 'BS', c_food, 'R9-E8', 'ERROR'),
    ('E8 food kept in BS', 'BS', c_food_kept, 'R9-E8', 'ERROR'),
    ('E9 per-citizen commerce in BS', 'BS', c_per_pop, 'R9-E9', 'ERROR'),
    ('E10 free technology', 'BS', c_free_tech, 'R9-E10', 'ERROR'),
    ('E10 golden age', 'BS', c_golden, 'R9-E10', 'ERROR'),
    ('E10 population gift', 'BS', c_pop_gift, 'R9-E10', 'ERROR'),
    ('E10 a destiny building named', 'BS', c_station, 'R9-E10', 'ERROR'),
    ('E11 trade route in BS', 'BS', c_route, 'R9-E11', 'ERROR'),
    ('E12 free specialist', 'BS', c_free_spec, 'R9-E12', 'WARN'),
    ('E13 terrain yields', 'BS', c_plot_yield, 'R9-E13', 'WARN'),
    ('E14 religion', 'BS', c_religion, 'R9-E14', 'ERROR'),
    ('L1 move across eras', 'BS', c_wrong_era_move, 'R9-L1', 'ERROR'),
    ('L1 empty slot', 'BS', c_drop_building, 'R9-L1', 'ERROR'),
    ('L3 four National Wonders', 'BS', c_nw_count, 'R9-L3', 'ERROR'),
    ('BS1 great-people points 5', 'BS', c_gp, 'R9-BS1', 'ERROR'),
    ('BS1 seven great-people buildings', 'BS', c_gp_count, 'R9-BS1', 'ERROR'),
    ('T1 no pedia', 'BS', c_no_pedia, 'R9-T1', 'ERROR'),
    ('T2 percent sign', 'BS', c_percent, 'R9-T2', 'ERROR'),
    ('T2 long dash', 'BS', c_dash, 'R9-T2', 'ERROR'),
    ('T3 short pedia', 'BS', c_short_pedia, 'R9-T3', 'WARN'),
    ('T4 three-sentence Strategy', 'BS', c_long_strategy, 'R9-T4', 'WARN'),
    ('A1 no art table', 'BS', c_no_art, 'R9-A1', 'ERROR'),
    ('A2 icon row missing', 'BS', c_art_row, 'R9-A2', 'ERROR'),
    ('A3 bad art id', 'BS', c_art_id, 'R9-A3', 'WARN'),
    ('N1 live pack name', 'BS', c_name, 'R9-N1', 'ERROR'),
    ('G2 exclusive charter', 'BG', c_bg_exclusive, 'R9-G2', 'ERROR'),
    ('G3 charter without the first hull', 'BG', c_bg_hull, 'R9-G3', 'ERROR'),
    ('G3 charter gate 20', 'BG', c_bg_gate30, 'R9-G3', 'ERROR'),
    ('G4 step gate 80', 'BG', c_bg_gate_step, 'R9-G4', 'ERROR'),
    ('G4 step without the step before', 'BG', c_bg_chain, 'R9-G4', 'ERROR'),
    ('G1 charter Type missing', 'BG', c_bg_missing, 'R9-G1', 'ERROR'),
    ('G5 flavour weights', 'BG', c_bg_flavor, 'R9-G5', 'WARN'),
    ('E9 per-citizen on step 2', 'BG', c_bg_perpop_step, 'R9-E9', 'ERROR'),
    ('E9 charter per-citizen 40', 'BG', c_bg_perpop_big, 'R9-E9', 'ERROR'),
    ('E6 step 2 modifier 5', 'BG', c_bg_modifier, 'R9-E6', 'ERROR'),
    ('E6 charter modifier 5 is fine', 'BG', c_bg_charter_modifier_ok, None, None),
    ('E8 Granary line 120 exceeded', 'BG', c_bg_granary_food, 'R9-E8', 'ERROR'),
    ('E11 second Free Port route', 'BG', c_bg_route, 'R9-E11', 'ERROR'),
    ('Z1 near-Earth with both categories', 'BZ', c_bz_both, 'R9-Z1', 'ERROR'),
    ('Z1 orbit terrain gate', 'BZ', c_bz_terrain, 'R9-Z1', 'ERROR'),
    ('Z2 line sizes', 'BZ', c_bz_line, 'R9-Z2', 'WARN'),
    ('Z1 forest feature gate', 'BZ', c_bz_feature, 'R9-Z1', 'ERROR'),
    ('P1 per-turn flammability', 'BS', c_flammability, 'R9-P1', 'ERROR'),
    ('P1 one-time flammability is fine', 'BS', c_flammability_static_ok, 'R9-P1', 'NONE'),
    ('GB1 seven commerce per copy', 'BS', c_gbec_big, 'R9-GB1', 'ERROR'),
    ('GB1 five wonders with it', 'BS', c_gbec_five, 'R9-GB1', 'ERROR'),
    ('GB1 four wonders of 5 are fine', 'BS', c_gbec_four_ok, 'R9-GB1', 'NONE'),
    ('GB1 inside the limits: no E13', 'BS', c_gbec_four_ok, 'R9-E13', 'NONE'),
    ('GB2 live orbital partner is fine', 'BS', c_gbec_live, 'R9-GB2', 'NONE'),
    ('GB2 partner no orbital city builds', 'BS', c_gbec_not_orbital, 'R9-GB2', 'WARN'),
    ('GB1 partner of another round-9 batch', 'BS', c_gbec_other_r9, 'R9-GB1', 'ERROR'),
    ('F6 BA holds a building', 'BA', c_ba_building, 'R9-F6', 'ERROR'),
    ('F6 BA unregistered Python file', 'BA', c_ba_python, 'R9-F6', 'ERROR'),
    ('F6 BA as staged passes', 'BA', c_ba_ok, None, None),
    ('E13 GBEC on an ordinary building', 'BS', c_gbec_ordinary, 'R9-E13', 'WARN'),
    ('K2 military production modifier', 'BS', c_military, 'R9-K2', 'WARN'),
    ('Z2 asteroid gate counts with the belt', 'BZ', c_bz_asteroids_ok, 'R9-Z2', 'NONE'),
    ('Z2 Oort gate leaves the belt short', 'BZ', c_bz_oort_in_belt, 'R9-Z2', 'WARN'),
    ('BI2 a good made three times', 'BI', c_bi_three_makers, 'R9-BI2', 'ERROR'),
    ('BI3 a good nobody uses', 'BI', c_bi_unused, 'R9-BI3', 'ERROR'),
    ('BI4 eight live makers', 'BI', c_bi_live, 'R9-BI4', 'ERROR'),
    ('BI1 good without _HZ_', 'BI', c_bi_prefix, 'R9-BI1', 'ERROR'),
    ('BI3 bonus production modifier 8', 'BI', c_bi_modifier, 'R9-BI3', 'ERROR'),
    ('E8 BH food 16', 'BH', c_bh_food, 'R9-E8', 'ERROR'),
    ('E9 BH third happiness per population', 'BH', c_bh_perpop, 'R9-E9', 'ERROR'),
    ('W1 National Wonder in BX', 'BX', c_bx_nw, 'R9-W1', 'ERROR'),
    ('W2 two wonders on one technology', 'BX', c_bx_same_tech, 'R9-W2', 'ERROR'),
    ('W3 fourteen wonders', 'BX', c_bx_count, 'R9-W3', 'WARN'),
    ('C2 megastructure 1.4x', 'BX', c_bx_mega_ok, 'R9-C2', 'WARN'),
    ('C2 megastructure 1.6x', 'BX', c_bx_mega_bad, 'R9-C2', 'ERROR'),
    ('S4 wonder without iAsset', 'BX', c_bx_asset, 'R9-S4', 'ERROR'),
    ('E9 third per-citizen wonder', 'BX', c_bx_perpop, 'R9-E9', 'ERROR'),
    ('A2 splash row missing', 'BX', c_bx_splash, 'R9-A2', 'ERROR'),
    ('W6 wonder gated on Venus', 'BX', c_bx_planet_gate, 'R9-W6', 'WARN'),
    ('M1 ungated wonder with one category', 'BX', c_bx_one_cat, 'R9-M1', 'ERROR'),
    ('R1 early reveal technology', 'BR', c_br_reveal, 'R9-R1', 'ERROR'),
    ('R2 Earth terrain', 'BR', c_br_terrain, 'R9-R2', 'ERROR'),
    ('R3 plot food 2', 'BR', c_br_food, 'R9-R3', 'ERROR'),
    ('R4 art define missing', 'BR', c_br_artdef, 'R9-R4', 'ERROR'),
    ('R4 font index -50', 'BR', c_br_font, 'R9-R4', 'ERROR'),
    ('R5 building without its resource', 'BR', c_br_vicinity, 'R9-R5', 'ERROR'),
    ('A2 glyph row missing', 'BR', c_br_glyph, 'R9-A2', 'ERROR'),
    ('R6 improvement without build', 'BR', c_br_improvement, 'R9-R6', 'ERROR'),
    ('R8 improvement food 3', 'BR', c_br_improvement, 'R9-R8', 'ERROR'),
    ('F3 merge of a non-space unit', 'BR', c_br_worker, 'R9-F3', 'ERROR'),
]


def run_validator(roots, staging):
    env = dict(os.environ)
    env['HZ_STAGING'] = staging
    env['PYTHONIOENCODING'] = 'utf-8'
    p = subprocess.run([sys.executable, os.path.join(HERE, 'validate_r9.py')] + roots, cwd=HERE, env=env,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    return p.returncode, p.stdout.decode('utf-8', 'replace')


def prepare_staging():
    if os.path.isdir(STAGE):
        shutil.rmtree(STAGE)
    os.makedirs(STAGE)
    shutil.copytree(os.path.join(GOOD, 'BG'), os.path.join(STAGE, 'BG'))
    # BA's wrappers are found through its staged core-patch script (the live validator applies staged scripts to a
    # scratch copy of the mod's Python): the scratch staging holds the BA copy too
    if os.path.isdir(os.path.join(GOOD, 'BA')):
        shutil.copytree(os.path.join(GOOD, 'BA'), os.path.join(STAGE, 'BA'))


def copy_ba():
    """fixtures_r9/good/BA = the real staged batch BA (its XML, texts, Python and core-patch script)"""
    import hz_r9
    src = os.path.join(hz_r9.HZ, 'staging', 'BA')
    dst = os.path.join(GOOD, 'BA')
    if os.path.isdir(dst):
        shutil.rmtree(dst)
    if os.path.isdir(src):
        shutil.copytree(src, dst, ignore=shutil.ignore_patterns('__pycache__', 'py_check'))


def main(argv):
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    copy_ba()
    import gen_fixtures_r9
    for f in (gen_fixtures_r9.gen_bs, gen_fixtures_r9.gen_bg, gen_fixtures_r9.gen_bz, gen_fixtures_r9.gen_bi,
              gen_fixtures_r9.gen_bh, gen_fixtures_r9.gen_bx, gen_fixtures_r9.gen_br):
        f()
    prepare_staging()
    out = []
    t0 = time.time()
    # the correct batches (BG is also in the scratch staging: run it alone, against an empty one)
    rc, s = run_validator([os.path.join(GOOD, b) for b in ('BS', 'BZ', 'BI', 'BH', 'BX', 'BR')], STAGE)
    last = s.strip().split('\n')[-1]
    errs = [l for l in s.split('\n') if re.match(r'^\s*ERROR\s', l)]
    ok_good = rc == 0 and not errs
    out.append('%-44s %-6s %s' % ('GOOD BS BZ BI BH BX BR', 'PASS' if ok_good else 'FAIL', last))
    empty = os.path.join(FIX, 'staging_empty')
    os.makedirs(empty, exist_ok=True)
    rc2, s2 = run_validator([os.path.join(GOOD, 'BG')], empty)
    last2 = s2.strip().split('\n')[-1]
    ok_bg = rc2 == 0
    out.append('%-44s %-6s %s' % ('GOOD BG', 'PASS' if ok_bg else 'FAIL', last2))
    print('\n'.join(out))
    if not (ok_good and ok_bg):
        print(s if not ok_good else s2)
    if '--good' in argv:
        return 0 if ok_good and ok_bg else 1
    want = None
    if '--case' in argv:
        want = argv[argv.index('--case') + 1].lower()
    n_ok = n_bad = 0
    if os.path.isdir(BROKEN):
        shutil.rmtree(BROKEN)
    for k, (name, b, fn, rid, level) in enumerate(CASES):
        if want and want not in name.lower():
            continue
        root = os.path.join(BROKEN, '%02d' % k, b)
        shutil.copytree(os.path.join(GOOD, b), root)
        fn(root)
        rc, s = run_validator([root], empty if b == 'BG' else STAGE)
        lines = [l for l in s.split('\n') if rid and (' %s ' % rid) in l and re.match(r'^\s*%s\s' % level, l)]
        tool = [l for l in s.split('\n') if 'TOOL FAULT' in l or 'Traceback' in l]
        if level == 'NONE':
            # tools 2026-11-16: the rule must stay silent (no line of it at any level)
            hit = not [l for l in s.split('\n') if (' %s ' % rid) in l] and not tool
            shown = ('no %s line (as expected)' % rid) if hit else 'unexpected: ' + ' | '.join(
                l.strip() for l in s.split('\n') if (' %s ' % rid) in l)[:200]
        elif rid is None:
            hit = not [l for l in s.split('\n') if re.match(r'^\s*ERROR\s', l)] and not tool
            shown = 'no ERROR (as expected)' if hit else 'unexpected: ' + ' | '.join(
                l.strip() for l in s.split('\n') if re.match(r'^\s*ERROR\s', l))[:200]
        else:
            hit = bool(lines) and not tool
            shown = lines[0].strip()[:150] if lines else ('TOOL FAULT ' + tool[0][:150] if tool else 'NOT CAUGHT; last: '
                                                          + s.strip().split('\n')[-1])
        n_ok += hit
        n_bad += not hit
        row = '%-44s %-6s %s' % (name, 'PASS' if hit else 'FAIL', shown)
        out.append(row)
        print(row)
        sys.stdout.flush()
    out.append('cases: %d caught as expected, %d not; correct fixtures %s; %.0f s'
               % (n_ok, n_bad, 'pass' if ok_good and ok_bg else 'FAIL', time.time() - t0))
    print(out[-1])
    if not want:
        io.open(os.path.join(FIX, 'SELFTEST_R9.txt'), 'w', encoding='utf-8', newline='\n').write('\n'.join(out) + '\n')
    print('SELFTEST END')
    return 0 if (n_bad == 0 and ok_good and ok_bg) else 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
