# -*- coding: utf-8 -*-
"""Batch YP (round 8 "Crescendo"): the city property Preparedness.

Writes, from the ONE table below:
  Modules\\Horizons\\Horizons_YP_CIV4PropertyInfos.xml   PROPERTY_HZ_PREPAREDNESS (decay, drain, 7 levels)
  Modules\\Horizons\\Horizons_YP_CIV4BuildingInfos.xml   the 7 level buildings (no iCost, granted by the engine)
  XML\\GameText\\Modules\\Horizons\\Horizons_YP_CIV4GameText.xml
  art_YP.tsv
Never hand-edit the outputs; change the table and run:  python gen_yp.py
"""
import io
import os

HERE = os.path.dirname(os.path.abspath(__file__))
YP = os.path.dirname(HERE)

# ----------------------------------------------------------------------------------------------------------------
# THE TABLE
# ----------------------------------------------------------------------------------------------------------------
PROP = dict(
    type='PROPERTY_HZ_PREPAREDNESS',
    ai_weight=40,                 # > 0 = good; the AI's only knowledge of the property
    range_min=-1000,              # AI normalisation only, no clamp
    range_max=2500,
    font_index=16,                # row 12 of GameFont(.tga/_75.tga), cell 16 = first empty cell (art request)
    decay_percent=3,              # pulls toward 0 from both sides; settles at 100/3 x net sources
    drain_divisor=-10,            # source = population / -10 per turn (C++ int division: -(pop/10))
)

# level: (KEY, display word, min, max, effects)
#   effects: happy, happy_pct_pop, health, health_pct_pop, flamm (static Properties), prod_pct, ww (war weariness pct)
BIG = 2000000
LEVELS = [
    ('EXPOSED',    'Exposed',    -BIG, -900,  dict(happy=-2, happy_pct_pop=-1)),
    ('UNREADY',    'Unready',    -899, -400,  dict(happy=-1)),
    ('WATCHFUL',   'Watchful',    100,  299,  dict(health=1)),
    ('PREPARED',   'Prepared',    300,  699,  dict(health=1, health_pct_pop=1, flamm=-10)),
    ('RESILIENT',  'Resilient',   700, 1299,  dict(health=2, health_pct_pop=1, flamm=-20, prod_pct=2)),
    ('STEADFAST',  'Steadfast',  1300, 2199,  dict(health=2, health_pct_pop=2, flamm=-30, prod_pct=3, ww=-10)),
    ('UNSHAKABLE', 'Unshakable', 2200,  BIG,  dict(health=3, health_pct_pop=2, flamm=-40, prod_pct=5, ww=-20)),
]
# Coordinator 2026-11-14: the penalty levels are Earth-only like all 188 live property levels (space cities may
# sink in value - the Filters read the value - but get no penalty building); the good levels go everywhere.
EARTH_ONLY = ('EXPOSED', 'UNREADY')

# ----------------------------------------------------------------------------------------------------------------
# Space sources (coordinator 2026-11-14): one ordinary building per kind of space city, so that a space megacity
# can climb. Population-scaled (YP's own exception to the 2 / 5 / 10 rule of preparedness_block.md): one point per
# SPACE_DIV citizens against the drain of one per 10 -> the building alone lifts a city out of the red.
SPACE_DIV = 8
SPACE = [
    dict(key='LIFEBOAT_MOORINGS', name='Lifeboat Moorings', tech='TECH_WEIGHTLESS_FLIGHT', grid=125, cost=5455,
         cats=['MAPCATEGORY_CISLUNAR'], kind='cislunar', advisor='ADVISOR_GROWTH',
         eff=dict(happy=2), flavors=[('FLAVOR_GROWTH', 4)],
         pedia=("Docking ports on the habitat's hub where small return craft wait, fuelled and stocked, with a "
                "seat for every person aboard. The rule is old at sea: the first International Convention for the "
                "Safety of Life at Sea, agreed in 1914 after the Titanic sank, prescribed the lifeboats a ship must "
                "carry. In space it was learned on Apollo 13 in April 1970, when an oxygen tank exploded and the "
                "crew lived in the lunar module Aquarius, used as a lifeboat, until shortly before re-entry. When a "
                "micrometeoroid holed the radiator of the Soyuz MS-22 docked at the International Space Station in "
                "December 2022, one seat liner was moved to a Crew Dragon so that every crew member kept a way "
                "home, and an empty Soyuz was sent up in February 2023 to replace the damaged ship."),
         art=('A short row of small white return capsules docked around the dark hub of a rotating habitat, each '
              'with a green ready light. White, steel grey, one bright green. One bold shape that reads at 48 '
              'pixels; no text.')),
    dict(key='BULKHEAD_COMPARTMENTS', name='Bulkhead Compartment Grid', tech='TECH_ORBITAL_MEGASTRUCTURES',
         grid=127, cost=5905, cats=['MAPCATEGORY_SOLAR_SYSTEM'], kind='deep-space', advisor='ADVISOR_GROWTH',
         eff=dict(health=3), flavors=[('FLAVOR_GROWTH', 3), ('FLAVOR_PRODUCTION', 2)],
         pedia=("Pressure bulkheads divide a deep-space habitat into sections whose hatches close by themselves "
                "when the pressure on one side begins to fall, so that a breach empties one compartment instead of "
                "the whole hull. Ships work the same way: the Safety of Life at Sea convention of 1974 still sets "
                "rules for dividing passenger ships into watertight compartments. So does the International Space "
                "Station. From September 2019 air leaked slowly through tiny cracks in the transfer tunnel of its "
                "Zvezda module. For years the tunnel's hatch was kept shut except when a crew needed to pass, and "
                "while it was open the hatch to the American segment was closed, so that a failure would have "
                "stayed sealed off in one part of the station - until the cracks were sealed; in January 2026 "
                "NASA reported that the tunnel was holding its pressure."),
         art=('A cutaway of a cylindrical hull divided into segments by thick bulkheads, one segment shown red and '
              'empty behind a closed round hatch, the others lit and blue. Steel, blue, one red segment. One bold '
              'shape that reads at 48 pixels; no text.')),
    dict(key='DISTRICT_AIR_RESERVES', name='District Air Reserves', tech='TECH_ARTIFICIAL_PHOTOSYNTHESIS',
         grid=123, cost=5055,
         cats=['MAPCATEGORY_LUNAR', 'MAPCATEGORY_MARTIAN', 'MAPCATEGORY_VENUSIAN', 'MAPCATEGORY_TITANIC'],
         kind='planetary-surface', advisor='ADVISOR_GROWTH',
         eff=dict(health=3), flavors=[('FLAVOR_GROWTH', 4)],
         pedia=("Every district of a surface colony keeps its own store of breathable air, sealed safe rooms and "
                "the machines to refill them from what the world around offers: oxygen split from water ice on "
                "the Moon and Mars, from the carbon dioxide of Mars and Venus, from frozen water on Titan. If a "
                "dome is breached or a plant fails, people walk to the nearest reserve instead of waiting for "
                "rescue. The first step has been taken: the MOXIE experiment aboard NASA's Perseverance rover made "
                "oxygen from the air of Mars for the first time on 20 April 2021 and had made 122 grams of it by "
                "its last run in August 2023."),
         art=('A row of tall pale-blue oxygen tanks behind a sealed round door in a rust-red rock wall, a small '
              'green air symbol above the door. Rust red, pale blue, green. One bold shape that reads at 48 '
              'pixels; no text.')),
]

ICON_BRIEF = {
    'EXPOSED': 'A small house with a cracked roof standing alone under a dark storm cloud, rain slanting across it. '
               'Slate grey and a dull red; the only warm spot is one lit window. One bold shape that reads at 32 '
               'pixels; no text.',
    'UNREADY': 'An empty hook on a brick wall where a red fire bucket should hang, the bucket lying tipped over on '
               'the ground below it. Brick red and grey. One bold shape that reads at 32 pixels; no text.',
    'WATCHFUL': 'A plain watchtower against a dusk sky with one lantern lit at the top. Deep blue sky, warm yellow '
                'lantern. One bold shape that reads at 32 pixels; no text.',
    'PREPARED': 'A red fire bucket and a coil of canvas hose hanging side by side on a whitewashed wall. Bright red, '
                'white, brass fittings. One bold shape that reads at 32 pixels; no text.',
    'RESILIENT': 'A stone house with a steep roof, sandbags along its door and a calm sky behind, water receding in '
                 'the foreground. Warm stone, sand, light blue. One bold shape that reads at 32 pixels; no text.',
    'STEADFAST': 'A broad round shield-shaped emblem in steel blue with a white house outline inside and a bell '
                 'hanging above the roof. One bold emblem that reads at 32 pixels; no text.',
    'UNSHAKABLE': 'A city skyline of three towers inside a ring of soft light, a storm breaking against the ring '
                  'and leaving the towers untouched. Gold ring, night blue, white towers. One bold emblem that reads '
                  'at 32 pixels; no text.',
}

GLYPH_BRIEF = ('Font glyph for the city property Preparedness, row 12 cell 16 of GameFont.tga and GameFont_75.tga '
               '(the same cell size and style as the crime handcuffs, cell 0, and the education book, cell 12). ONE '
               'shape: a bell with a short clapper, seen from the front. ONE colour: safety orange (about RGB 240, '
               '120, 0) with the thin dark outline the other property glyphs have. Must read at 16 pixels.')

PEDIA = (
    "Preparedness measures how ready a city is for fire, flood, storm, epidemic and attack: how many people keep "
    "watch, how well its houses are built, how quickly a warning reaches the streets and where people can take "
    "shelter. The idea is old. In AD 6 the emperor Augustus set up the vigiles of Rome, seven cohorts who fought "
    "fires and kept watch at night. After the Great Fire of London of 1666, the Rebuilding Act of 1667 laid down "
    "rules for the new houses and favoured brick and stone over timber. In March 2015 the member states of the "
    "United Nations, meeting at Sendai in Japan, adopted the Sendai Framework for Disaster Risk Reduction "
    "2015-2030, whose four priorities run from understanding the risks a place faces to being ready to respond "
    "and to build back better."
    "[NEWLINE][NEWLINE]"
    "Preparedness rises with fire stations, levees, warning services, shelters and similar buildings and with "
    "Civil Wardens, and it falls as a city grows: every ten citizens cost one point a turn, and three percent of "
    "the value fades every turn, so a city settles at about 33 times what its sources give less what its size "
    "takes. A city holds one level at a time. Exposed (-900 or less) and Unready (-899 to -400) make the people "
    "of a city on Earth unhappy (a city in space can sink as low but suffers no penalty for it); "
    "Watchful (100 or more), Prepared (300), Resilient (700), Steadfast (1,300) and Unshakable (2,200) bring "
    "health, a lower risk of fire, a little more production and, at the top, less war weariness."
)

PROP_TEXT = [
    ('TXT_KEY_PROPERTY_HZ_PREPAREDNESS', 'Preparedness'),
    ('TXT_KEY_PROPERTY_HZ_PREPAREDNESS_DISPLAY', 'Preparedness: %D1'),
    ('TXT_KEY_PROPERTY_HZ_PREPAREDNESS_CHANGE', '[ICON_BULLET]Changes Preparedness by %D1'),
    ('TXT_KEY_PROPERTY_HZ_PREPAREDNESS_CHANGE_ALL_CITIES', '[ICON_BULLET]Changes Preparedness in all cities by %D1'),
    ('TXT_KEY_PROPERTY_HZ_PREPAREDNESS_PREREQ_MIN',
     '[COLOR_WARNING_TEXT]Needs a Preparedness of at least %D1[COLOR_REVERT]'),
    ('TXT_KEY_PROPERTY_HZ_PREPAREDNESS_PREREQ_MAX',
     '[COLOR_WARNING_TEXT]Needs a Preparedness of at most %D1[COLOR_REVERT]'),
    ('TXT_KEY_BUILDING_HZ_PREPAREDNESS_PEDIA', PEDIA),
]


# ----------------------------------------------------------------------------------------------------------------
# writers
# ----------------------------------------------------------------------------------------------------------------
def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def btype(key):
    return 'BUILDING_HZ_PREPAREDNESS_' + key


def property_xml():
    p = PROP
    t = p['type']
    o = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<!-- Horizons module, batch YP (round 8 "Crescendo"): the city property Preparedness. Generated by '
         '_work/gen_yp.py - do not edit. -->',
         '<Civ4PropertyInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml">',
         '\t<PropertyInfos>',
         '\t\t<PropertyInfo>',
         '\t\t\t<Type>%s</Type>' % t,
         '\t\t\t<Description>TXT_KEY_%s</Description>' % t,
         '\t\t\t<ValueDisplayText>TXT_KEY_%s_DISPLAY</ValueDisplayText>' % t,
         '\t\t\t<ChangeDisplayText>TXT_KEY_%s_CHANGE</ChangeDisplayText>' % t,
         '\t\t\t<ChangeAllCitiesDisplayText>TXT_KEY_%s_CHANGE_ALL_CITIES</ChangeAllCitiesDisplayText>' % t,
         '\t\t\t<PrereqMinDisplayText>TXT_KEY_%s_PREREQ_MIN</PrereqMinDisplayText>' % t,
         '\t\t\t<PrereqMaxDisplayText>TXT_KEY_%s_PREREQ_MAX</PrereqMaxDisplayText>' % t,
         '\t\t\t<bSourceDrain>1</bSourceDrain>',
         '\t\t\t<iAIWeight>%d</iAIWeight>' % p['ai_weight'],
         '\t\t\t<AIScaleType>AISCALE_CITY</AIScaleType>',
         '\t\t\t<iOperationalRangeMin>%d</iOperationalRangeMin>' % p['range_min'],
         '\t\t\t<iOperationalRangeMax>%d</iOperationalRangeMax>' % p['range_max'],
         '\t\t\t<FontButtonIndex>%d</FontButtonIndex>' % p['font_index'],
         '\t\t\t<PropertyManipulators>',
         '\t\t\t\t<PropertySource>',
         '\t\t\t\t\t<PropertySourceType>PROPERTYSOURCE_DECAY</PropertySourceType>',
         '\t\t\t\t\t<PropertyType>%s</PropertyType>' % t,
         '\t\t\t\t\t<GameObjectType>GAMEOBJECT_CITY</GameObjectType>',
         '\t\t\t\t\t<iPercent>%d</iPercent>' % p['decay_percent'],
         '\t\t\t\t</PropertySource>',
         '\t\t\t\t<PropertySource>',
         '\t\t\t\t\t<PropertySourceType>PROPERTYSOURCE_CONSTANT</PropertySourceType>',
         '\t\t\t\t\t<PropertyType>%s</PropertyType>' % t,
         '\t\t\t\t\t<GameObjectType>GAMEOBJECT_CITY</GameObjectType>',
         '\t\t\t\t\t<iAmountPerTurn>',
         '\t\t\t\t\t\t<Div>',
         '\t\t\t\t\t\t\t<AttributeType>ATTRIBUTE_POPULATION</AttributeType>',
         '\t\t\t\t\t\t\t<Constant>%d</Constant>' % p['drain_divisor'],
         '\t\t\t\t\t\t</Div>',
         '\t\t\t\t\t</iAmountPerTurn>',
         '\t\t\t\t</PropertySource>',
         '\t\t\t</PropertyManipulators>',
         '\t\t\t<PropertyBuildings>']
    for key, word, lo, hi, eff in LEVELS:
        o += ['\t\t\t\t<PropertyBuilding>',
              '\t\t\t\t\t<BuildingType>%s</BuildingType>' % btype(key),
              '\t\t\t\t\t<iMinValue>%d</iMinValue>' % lo,
              '\t\t\t\t\t<iMaxValue>%d</iMaxValue>' % hi,
              '\t\t\t\t</PropertyBuilding>']
    o += ['\t\t\t</PropertyBuildings>',
          '\t\t</PropertyInfo>',
          '\t</PropertyInfos>',
          '</Civ4PropertyInfos>', '']
    return '\n'.join(o)


def building_xml():
    o = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<!-- Horizons module, batch YP (round 8 "Crescendo"): the 7 Preparedness levels, granted and taken away '
         'by the engine (CvCity::checkPropertyBuildings). Generated by _work/gen_yp.py - do not edit. -->',
         '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
         '\t<BuildingInfos>']
    for key, word, lo, hi, eff in LEVELS:
        b = btype(key)
        o += ['\t\t<BuildingInfo>',
              '\t\t\t<Type>%s</Type>' % b]
        # good levels: no MapCategoryTypes = every map (CvGameCoreUtils.h isMapCategory 389-391), space included;
        # penalty levels: Earth only (coordinator)
        if key in EARTH_ONLY:
            o += ['\t\t\t<MapCategoryTypes>',
                  '\t\t\t\t<MapCategoryType>MAPCATEGORY_EARTH</MapCategoryType>',
                  '\t\t\t</MapCategoryTypes>']
        o += ['\t\t\t<Description>TXT_KEY_%s</Description>' % b,
              '\t\t\t<Civilopedia>TXT_KEY_BUILDING_HZ_PREPAREDNESS_PEDIA</Civilopedia>',
              '\t\t\t<Strategy>TXT_KEY_%s_STRATEGY</Strategy>' % b,
              '\t\t\t<ArtDefineTag>ART_DEF_BUILDING_HZ_PREPAREDNESS_%s</ArtDefineTag>' % key,
              # -1 = the reader's own default (CvBuildingInfo.cpp 2119) = never built by hand (CvPlayer.cpp
              # 6810); checkPropertyBuildings asks canConstruct with bIgnoreCost. Written out for the validator.
              '\t\t\t<iCost>-1</iCost>']
        if eff.get('prod_pct'):
            o += ['\t\t\t<YieldModifiers>',
                  '\t\t\t\t<iYield>0</iYield>',
                  '\t\t\t\t<iYield>%d</iYield>' % eff['prod_pct'],
                  '\t\t\t</YieldModifiers>']
        if eff.get('ww'):
            o.append('\t\t\t<iWarWearinessModifier>%d</iWarWearinessModifier>' % eff['ww'])
        if eff.get('health'):
            o.append('\t\t\t<iHealth>%d</iHealth>' % eff['health'])
        if eff.get('happy'):
            o.append('\t\t\t<iHappiness>%d</iHappiness>' % eff['happy'])
        if eff.get('health_pct_pop'):
            o.append('\t\t\t<iHealthPercentPerPopulation>%d</iHealthPercentPerPopulation>' % eff['health_pct_pop'])
        if eff.get('happy_pct_pop'):
            o.append('\t\t\t<iHappinessPercentPerPopulation>%d</iHappinessPercentPerPopulation>'
                     % eff['happy_pct_pop'])
        if eff.get('flamm'):
            o += ['\t\t\t<Properties>',
                  '\t\t\t\t<Property>',
                  '\t\t\t\t\t<PropertyType>PROPERTY_FLAMMABILITY</PropertyType>',
                  '\t\t\t\t\t<iPropertyValue>%d</iPropertyValue>' % eff['flamm'],
                  '\t\t\t\t</Property>',
                  '\t\t\t</Properties>']
        o += ['\t\t\t<iConquestProb>100</iConquestProb>',
              '\t\t\t<bNukeImmune>1</bNukeImmune>',
              '\t\t</BuildingInfo>']
    for s in SPACE:
        b = 'BUILDING_HZ_' + s['key']
        o += ['\t\t<BuildingInfo>',
              '\t\t\t<Type>%s</Type>' % b,
              '\t\t\t<Description>TXT_KEY_%s</Description>' % b,
              '\t\t\t<Civilopedia>TXT_KEY_%s_PEDIA</Civilopedia>' % b,
              '\t\t\t<Strategy>TXT_KEY_%s_STRATEGY</Strategy>' % b,
              '\t\t\t<Advisor>%s</Advisor>' % s['advisor'],
              '\t\t\t<ArtDefineTag>ART_DEF_%s</ArtDefineTag>' % b,
              '\t\t\t<PrereqTech>%s</PrereqTech>' % s['tech'],
              '\t\t\t<iCost>%d</iCost>' % s['cost'],
              '\t\t\t<iCostSizeModifier>1</iCostSizeModifier>',
              '\t\t\t<iCostCountModifier>1</iCostCountModifier>',
              '\t\t\t<iCostMaterialsModifier>1</iCostMaterialsModifier>',
              '\t\t\t<iCostComplexityModifier>1</iCostComplexityModifier>',
              '\t\t\t<iHurryCostModifier>10000</iHurryCostModifier>',
              '\t\t\t<iConquestProb>66</iConquestProb>',
              '\t\t\t<MapCategoryTypes>']
        o += ['\t\t\t\t<MapCategoryType>%s</MapCategoryType>' % c for c in s['cats']]
        o += ['\t\t\t</MapCategoryTypes>']
        if s['eff'].get('health'):
            o.append('\t\t\t<iHealth>%d</iHealth>' % s['eff']['health'])
        if s['eff'].get('happy'):
            o.append('\t\t\t<iHappiness>%d</iHappiness>' % s['eff']['happy'])
        o += ['\t\t\t<iAsset>4</iAsset>',
              '\t\t\t<fVisibilityPriority>1</fVisibilityPriority>',
              '\t\t\t<Flavors>']
        for f, n in s['flavors']:
            o += ['\t\t\t\t<Flavor>', '\t\t\t\t\t<FlavorType>%s</FlavorType>' % f,
                  '\t\t\t\t\t<iFlavor>%d</iFlavor>' % n, '\t\t\t\t</Flavor>']
        o += ['\t\t\t</Flavors>',
              '\t\t\t<PropertyManipulators>',
              '\t\t\t\t<PropertySource>',
              '\t\t\t\t\t<PropertySourceType>PROPERTYSOURCE_CONSTANT</PropertySourceType>',
              '\t\t\t\t\t<PropertyType>%s</PropertyType>' % PROP['type'],
              '\t\t\t\t\t<iAmountPerTurn>',
              '\t\t\t\t\t\t<Div>',
              '\t\t\t\t\t\t\t<AttributeType>ATTRIBUTE_POPULATION</AttributeType>',
              '\t\t\t\t\t\t\t<Constant>%d</Constant>' % SPACE_DIV,
              '\t\t\t\t\t\t</Div>',
              '\t\t\t\t\t</iAmountPerTurn>',
              '\t\t\t\t</PropertySource>',
              '\t\t\t</PropertyManipulators>',
              '\t\t</BuildingInfo>']
    o += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    return '\n'.join(o)


def space_strategy(s):
    extra = []
    if s['eff'].get('happy'):
        extra.append('+%d happiness' % s['eff']['happy'])
    if s['eff'].get('health'):
        extra.append('+%d health' % s['eff']['health'])
    return ('Only in %s cities. Raises Preparedness by one point a turn for every %d citizens - more than the '
            'city\'s size takes away (one for every 10) - so on its own it lifts a big habitat out of the red; '
            'other sources and Civil Wardens let it climb further. Also %s.'
            % (s['kind'], SPACE_DIV, ' and '.join(extra)))


def level_strategy(key, word, lo, hi, eff):
    if hi >= BIG:
        rng = '%s or more' % fmt(lo)
    elif lo <= -BIG:
        rng = '%s or less' % fmt(hi)
    else:
        rng = '%s to %s' % (fmt(lo), fmt(hi))
    parts = []
    if eff.get('happy'):
        n = -eff['happy']
        s = '%d more unhappy citizen%s' % (n, '' if n == 1 else 's')
        if eff.get('happy_pct_pop'):
            s += ' plus one more for every %d citizens' % (100 // -eff['happy_pct_pop'])
        parts.append(s)
    if eff.get('health'):
        s = '+%d health' % eff['health']
        if eff.get('health_pct_pop'):
            s += ' plus one for every %d citizens' % (100 // eff['health_pct_pop'])
        parts.append(s)
    if eff.get('flamm'):
        parts.append('flammability %d' % eff['flamm'])
    if eff.get('prod_pct'):
        parts.append('+%d percent production' % eff['prod_pct'])
    if eff.get('ww'):
        parts.append('%d percent less war weariness' % -eff['ww'])
    if key in EARTH_ONLY:
        tail = (' Only cities on Earth suffer it. Build fire stations, levees, warning services and shelters, or '
                'hire Civil Wardens, to climb out of it.')
    else:
        tail = ' The city keeps it while its Preparedness stays in that range.'
    return ('A city whose Preparedness is %s is %s: %s.%s'
            % (rng, word, ', '.join(parts), tail))


def fmt(n):
    s = '{:,}'.format(abs(n))
    return ('-' if n < 0 else '') + s


def text_entries():
    e = list(PROP_TEXT)
    for key, word, lo, hi, eff in LEVELS:
        b = btype(key)
        e.append(('TXT_KEY_%s' % b, 'Preparedness (%s)' % word))
        e.append(('TXT_KEY_%s_STRATEGY' % b, level_strategy(key, word, lo, hi, eff)))
    for s in SPACE:
        b = 'BUILDING_HZ_' + s['key']
        e.append(('TXT_KEY_%s' % b, s['name']))
        e.append(('TXT_KEY_%s_PEDIA' % b, s['pedia']))
        e.append(('TXT_KEY_%s_STRATEGY' % b, space_strategy(s)))
    return e


def gametext_xml():
    o = ["<?xml version='1.0' encoding='UTF-8'?>",
         '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
         'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for tag, eng in text_entries():
        o += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % tag, '\t\t<English>%s</English>' % esc(eng), '\t</TEXT>']
    o += ['</Civ4GameText>', '']
    return '\n'.join(o)


def art_tsv():
    o = ['id\tkind\tsubject\tbrief',
         'hz_glyph_preparedness\tglyph\tPreparedness (city property, FontButtonIndex %d)\t%s'
         % (PROP['font_index'], GLYPH_BRIEF)]
    for key, word, lo, hi, eff in LEVELS:
        o.append('hz_preparedness_%s\ticon\tPreparedness (%s) (level building)\t%s'
                 % (key.lower(), word, ICON_BRIEF[key]))
    for s in SPACE:
        o.append('hz_%s\ticon\t%s (building, %s cities)\t%s' % (s['key'].lower(), s['name'], s['kind'], s['art']))
    return '\n'.join(o) + '\n'


def write(path, text):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    text.encode('ascii')          # ASCII only (guide 1.2) - raises if not
    io.open(path, 'w', encoding='ascii', newline='\n').write(text)


def main():
    write(os.path.join(YP, 'Modules', 'Horizons', 'Horizons_YP_CIV4PropertyInfos.xml'), property_xml())
    write(os.path.join(YP, 'Modules', 'Horizons', 'Horizons_YP_CIV4BuildingInfos.xml'), building_xml())
    write(os.path.join(YP, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_YP_CIV4GameText.xml'), gametext_xml())
    write(os.path.join(YP, 'art_YP.tsv'), art_tsv())
    print('YP: 1 property, %d level buildings, %d space source buildings, %d texts, %d art rows'
          % (len(LEVELS), len(SPACE), len(text_entries()), len(LEVELS) + len(SPACE) + 1))


if __name__ == '__main__':
    main()
