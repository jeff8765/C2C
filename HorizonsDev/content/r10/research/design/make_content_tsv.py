"""Round 10 "Strata" - the content table as data. Writes CONTENT_R10.tsv and prints the arithmetic the plan quotes.

python make_content_tsv.py <out tsv>            (reads nothing of the game; the live numbers below are quoted from
                                                 research\\design\\show_key.txt / totals_all.txt, written by imp_full.py)
Every number of a NEW Type is a design value of r10-design (2026-11-16); live values are marked live.
"""
import sys

ALL17 = 'GRASSLAND LUSH PLAINS BARREN ROCKY BADLAND JAGGED DESERT SCRUB DUNES SALT_FLATS TAIGA TUNDRA PERMAFROST ICE MARSH MUDDY'
SOLAR15 = 'GRASSLAND LUSH PLAINS BARREN ROCKY BADLAND JAGGED DESERT SCRUB DUNES SALT_FLATS TAIGA TUNDRA MARSH MUDDY'
OPEN4 = 'CISLUNAR_SPACE INNER_SOLAR_SYSTEM OUTER_SOLAR_SYSTEM TRANSNEPTUNIAN_SPACE'
COLONY16 = 'LUNAR_DOME LUNAR_MARE LUNAR_HIGHLAND LUNAR_REGOLITH LUNAR_RILLE GREEN_MOON MARTIAN_ICE MARTIAN_PERMAFROST MARTIAN_DESERT MARTIAN_DUNES MARTIAN_BARREN MARTIAN_PLAINS GREEN_MARS VENUS VENUS_HIGHLANDS VENUS_LOWLANDS'
COLONY13 = 'LUNAR_DOME LUNAR_MARE LUNAR_HIGHLAND LUNAR_REGOLITH LUNAR_RILLE GREEN_MOON MARTIAN_ICE MARTIAN_PERMAFROST MARTIAN_DESERT MARTIAN_DUNES MARTIAN_BARREN MARTIAN_PLAINS GREEN_MARS'
ROADS = 'ROAD PAVED_ROAD RAILROAD ELECTRIC_RAILROAD HIGHWAY MAGLEV VACTRAIN GRAVITY_TRAIN JUMPLANE'

SET_FARM = 'the 27 units that carry BUILD_FARM'
SET_MILL = 'the 23 units that carry BUILD_WATERMILL'
SET_TURB = 'the 7 units that carry BUILD_MODERN_WINDMILL (WORKER_INDUSTRIAL WORKER_MODERN CLONES WORKER_ANDROID STEAMPUNK_WORKER FORTY_NINER HZ_ROBOTIC_WORK_CREW)'
SET_VF = 'the 4 units that carry BUILD_VERTICAL_FARM (WORKER_MODERN CLONES WORKER_ANDROID HZ_ROBOTIC_WORK_CREW)'
SET_TIDE = 'the 5 units that carry BUILD_HZ_TIDE_MILL (WORKBOAT_CLASSIC WORKBOAT_MIDDLE WORKBOAT_MODERN CONSTRUCT_SHIP GONE_DAU)'
SET_SEA = 'the 2 units that carry BUILD_SEA_MILL (WORKBOAT_MODERN CONSTRUCT_SHIP)'
SET_COL = 'the 4 units that carry BUILD_COLONY_SOLAR_ARRAY (CONSTRUCTION_SHIP MARTIAN_WORKER VENUS_WORKER LUNAR_WORKER)'
SET_SPACE = 'the 3 units that carry BUILD_HZ_HABITAT_OUTPOST (SOLARSAIL_WORKER MAGSAIL_WORKER NANOWORKER)'

COLS = ['type', 'batch', 'status', 'name', 'layer', 'home', 'family', 'upgrade_to', 'upgrade_time', 'pillage_to', 'tech', 'tech_col', 'era',
        'yields_built', 'tech_yields', 'yields_all_tech', 'other_yields', 'bonus_structs', 'terrains', 'features', 'validity_flags',
        'carries', 'refuses', 'effects', 'unique_range', 'build', 'build_time', 'build_cost', 'build_extra', 'builders',
        'model', 'model_group', 'footprint', 'animated', 'ai', 'pedia', 'note']

R = []


def row(**kw):
    d = dict((c, '-') for c in COLS)
    d.update(kw)
    for k in kw:
        assert k in COLS, k
    R.append(d)


def tot(base, techs):
    y = [int(x) for x in base.split('/')]
    for t in techs:
        a = [int(x) for x in t[2].split('/')]
        y = [p + q for p, q in zip(y, a)]
    return '%d/%d/%d' % tuple(y)


def ty(techs):
    return '; '.join('%s(%d) %s' % t for t in techs) if techs else '-'


def new(typ, batch, name, home, family, tech, col, era, built, techs, **kw):
    row(type=typ, batch=batch, status=kw.pop('status', 'NEW'), name=name, layer='C', home=home, family=family, tech=tech, tech_col=str(col), era=era,
        yields_built=built, tech_yields=ty(techs), yields_all_tech=tot(built, techs), **kw)


# ------------------------------------------------------------------------------------------------ GS: solar and wind
S1 = [('NANOTECHNOLOGY', 108, '0/0/1'), ('MICROMECHANICS', 118, '0/0/1'), ('WIRELESS_ELECTRICITY', 129, '0/1/0'), ('FUEL_CELLS', 106, '0/0/1'),
      ('RAPID_PROTOTYPING', 115, '0/0/1'), ('ENVIRONMENTAL_ECONOMICS', 132, '0/1/1')]
S2 = [('HZ_GRID_STORAGE', 114, '0/1/1'), ('WIRELESS_ELECTRICITY', 129, '0/1/0'), ('ENVIRONMENTAL_ECONOMICS', 132, '0/0/1'), ('WEATHER_CONTROL', 146, '0/0/1')]
S3 = [('WIRELESS_ELECTRICITY', 129, '0/1/2'), ('ENVIRONMENTAL_ECONOMICS', 132, '0/1/2'), ('WEATHER_CONTROL', 146, '0/2/2')]
WT = [('WIRELESS_ELECTRICITY', 129, '0/1/1'), ('WEATHER_CONTROL', 146, '0/1/2')]
SOLAR_REF = 'CROPLAND PASTURE WOODLAND PRESERVE WATER_SURFACE'
SOLAR_FEAT = 'the build removes the 32 features the live BUILD_SOLAR_PANELS removes (forest kinds, jungle, bamboo, savanna, swamp, peat bog, tall grass, cactus, rock forms)'

new('IMPROVEMENT_SOLAR_PANELS', 'GS', 'Solar Panels', 'BAND', 'solar', 'SOLAR_POWER', 95, 'Atomic', '0/14/12', S1, status='RETUNE (live 0/3/3)',
    upgrade_to='IMPROVEMENT_HZ_PHOTOVOLTAIC_PARK', upgrade_time='20', terrains=SOLAR15 + ' (live: DESERT BARREN SCRUB DUNES SALT_FLATS)',
    validity_flags='bRequiresFlatlands 1 -> 0 (hills allowed; peaks never)', carries='SOLAR', refuses=SOLAR_REF,
    effects='iAirBombDefense 5 (live); iPillageGold 10 -> 40', build='BUILD_SOLAR_PANELS (live)', build_time='1200 (live 800)', build_cost='40 (live 30)',
    build_extra=SOLAR_FEAT, builders=SET_TURB + ' (live, unchanged)', model='NEW A1 fixed-tilt panel rows, 3 band pieces', model_group='A',
    footprint='3 pieces of 50 x 40, 8 high, at SW S SE', animated='no',
    ai='value added 184 on any free place: the AI and automated workers will put it on every worked tile that takes it',
    pedia='Rows of silicon panels on fixed frames: no moving parts, no fuel, and the land beneath them given up to the sun.',
    note='full bForceOverwrite entry needed: a sparse merge cannot set bRequiresFlatlands back to 0; tech additions are the six live ones, unchanged')
new('IMPROVEMENT_HZ_PHOTOVOLTAIC_PARK', 'GS', 'Photovoltaic Park', 'BAND', 'solar', 'RENEWABLE_ENERGY', 108, 'Information', '0/22/18', S2,
    upgrade_to='IMPROVEMENT_HZ_TANDEM_SOLAR_PARK', upgrade_time='30', pillage_to='IMPROVEMENT_SOLAR_PANELS', terrains=SOLAR15,
    validity_flags='hills allowed', carries='SOLAR', refuses=SOLAR_REF, effects='iAirBombDefense 5; iPillageGold 80',
    build='BUILD_HZ_PHOTOVOLTAIC_PARK', build_time='1600', build_cost='90', build_extra=SOLAR_FEAT, builders=SET_VF,
    model='NEW A2 single-axis tracker rows + one inverter hut, 3 band pieces', model_group='A', footprint='3 pieces of 55 x 42, 10 high', animated='no',
    ai='value added 284 (100 more than rung 1): built over rung 1 as a family replacement, or reached by upgrade on a worked tile',
    pedia='Utility-scale solar: trackers turn thousands of modules after the sun, and inverter stations feed the grid.')
new('IMPROVEMENT_HZ_TANDEM_SOLAR_PARK', 'GS', 'Tandem-Cell Solar Park', 'BAND', 'solar', 'PLASTIC_ELECTRONICS', 127, 'Nanotech', '0/30/24', S3,
    pillage_to='IMPROVEMENT_HZ_PHOTOVOLTAIC_PARK', terrains=SOLAR15, validity_flags='hills allowed', carries='SOLAR', refuses=SOLAR_REF,
    effects='iAirBombDefense 5; iPillageGold 150', build='BUILD_HZ_TANDEM_SOLAR_PARK', build_time='2200', build_cost='200', build_extra=SOLAR_FEAT,
    builders=SET_VF, model='NEW A3 dense bifacial tandem rows, dark blue-violet, with storage blocks, 3 band pieces', model_group='A',
    footprint='3 pieces of 58 x 44, 12 high', animated='no', ai='value added 384; top of the ladder',
    pedia='Perovskite laid over silicon catches the light that one cell alone lets pass; printed by the kilometre, it covers the ground like a lake.')
CSA = [('ENVIRONMENTAL_ECONOMICS', 132, '0/1/1'), ('PLANETARY_ECONOMICS', 133, '0/1/1'), ('SOLAR_ORDNANCE', 148, '0/6/6'), ('STELLAR_ENGINE', 162, '0/8/8'),
       ('KARDASHEV_ASCENSION', 164, '0/10/10')]
new('IMPROVEMENT_COLONY_SOLAR_ARRAY', 'GX+GS', 'Colony Solar Array', 'BAND', 'solar_colony', 'LUNAR_MANUFACTURING', 126, 'Nanotech', '0/5/5', CSA,
    status='RETAG (yields live, unchanged)', terrains=COLONY16 + ' (live)', carries='SOLAR', refuses=SOLAR_REF,
    effects='iPillageGold 50 (live)', build='BUILD_COLONY_SOLAR_ARRAY (live)', build_time='1000 (live)', build_cost='300 (live)', builders=SET_COL + ' (live)',
    model='NEW A4 regolith variant of the rung-1 pieces (dust-grey frames, gold foil, no posts in soil)', model_group='A', footprint='3 pieces of 50 x 40, 8 high',
    animated='no', ai='value added 80 when built, 434 with every technology: goes on every colony tile that takes it',
    pedia='-', note='decision 16: complementary without condition; shares with Lunar / Martian / Venus mines, colony habitats, hydroponics, manufactory; '
    'refused beside Martian Farm, open-sky fields, gardens, meadow, woodland, Crater Lake; measure M4 of the plan')
AW = [('WIRELESS_ELECTRICITY', 129, '0/1/1'), ('WEATHER_CONTROL', 146, '0/1/2')]
new('IMPROVEMENT_HZ_AIRBORNE_WIND', 'GS', 'Airborne Wind Station', 'NW', 'airwind', 'AUTONOMOUS_VEHICLES', 116, 'Information', '0/6/5', AW,
    terrains=ALL17, validity_flags='hills allowed', carries='AIRSPACE', refuses='-', effects='iAirBombDefense 5; iPillageGold 40',
    build='BUILD_HZ_AIRBORNE_WIND', build_time='1200', build_cost='60', build_extra='removes NO feature (it stands in a clearing)', builders=SET_VF,
    model='NEW E8 winch hut + taut tether + rigid kite wing at z 140', model_group='E', footprint='hut 22 x 22, 14 high; wing 30 span at z 140', animated='no',
    ai='value added 78 (turbine 92): chosen where the turbine or solar cannot go, or as the second energy layer of a farm tile',
    pedia='A tethered wing flies figure-eights in the steady wind far above any tower and reels a generator on the ground.',
    note='NOT an upgrade of the Wind Turbine (own family): decision 6 keeps the turbine at 0/9/9')

# ------------------------------------------------------------------------------------------------ GL: land
new('IMPROVEMENT_HZ_APIARY', 'GL', 'Apiary', 'CE', 'apiary', 'APICULTURE', 22, 'Ancient', '1/0/0',
    [('HZ_SELECTIVE_BREEDING', 67, '0/0/1'), ('AGRICULTURAL_ENGINEERING', 75, '1/0/0')],
    terrains='GRASSLAND LUSH PLAINS SCRUB MARSH MUDDY TAIGA', features='FOREST FOREST_ANCIENT SAVANNA JUNGLE BAMBOO VERY_TALL_GRASS (make valid)',
    validity_flags='PrereqNatureYields food 1', carries='-', refuses='MINING INDUSTRY', effects='iPillageGold 5', unique_range='1',
    build='BUILD_HZ_APIARY', build_time='200', build_cost='3', build_extra='removes no feature', builders=SET_FARM,
    model='NEW D1 six straw skeps on a bench under a thatch lean-to (era art: white box hives from Industrial)', model_group='D', footprint='24 x 16, 12 high',
    animated='no', ai='value added 10: a cheap filler the AI adds to worked green tiles', pedia='Hives set where the forage is: honey, wax, and fuller orchards for a day\'s walk around.')
new('IMPROVEMENT_HZ_WAYSIDE_SHRINE', 'GL', 'Wayside Shrine', 'CN', 'shrine', 'CEREMONY', 25, 'Ancient', '0/0/0',
    [('PRIESTHOOD', 27, '0/0/1'), ('HZ_PILGRIMAGE', 48, '0/0/1'), ('TOURISM', 94, '0/0/2')],
    terrains=ALL17, validity_flags='hills allowed', carries='-', refuses='MINING INDUSTRY', effects='iCulture 3; iCultureRange 1; iPillageGold 10',
    unique_range='2', build='BUILD_HZ_WAYSIDE_SHRINE', build_time='300', build_cost='5', build_extra='removes no feature', builders=SET_FARM,
    model='NEW E3 small roofed stone shrine with an offering step and a marker post', model_group='E', footprint='18 x 18, 22 high', animated='no',
    ai='no value until Priesthood, then 6 to 24: built late and rarely; the culture is not valued by the AI (CvCityAI.cpp 7814 is commented out)',
    pedia='A cairn, a herm, a roofed image at the field edge: travellers leave a coin, and the ground around it is known to be somebody\'s.')
new('IMPROVEMENT_HZ_TERRACES', 'GL', 'Terraces', 'BAND', 'terraces', 'HZ_TERRACE_FARMING', 28, 'Ancient', '1/0/0',
    [('AGRICULTURAL_TOOLS', 49, '1/0/0'), ('AGRICULTURAL_ENGINEERING', 75, '1/0/0')], other_yields='IrrigatedYieldChange 1/0/0',
    terrains='- (none)', validity_flags='bHillsMakesValid 1 (hills only); bCarriesIrrigation 1', carries='CROPLAND', refuses='MINING INDUSTRY WOODLAND PRESERVE',
    effects='iPillageGold 10', build='BUILD_HZ_TERRACES', build_time='700', build_cost='10', build_extra='removes the features BUILD_FARM removes', builders=SET_FARM,
    model='NEW D2 three curved dry-stone retaining walls stepping down the front, sunk ends', model_group='D', footprint='3 arcs of 55 x 10, 6 high, at SW S SE',
    animated='no', ai='value added 10 to 40; on a bare hill a mine adds more, so the AI terraces hills it wants food from; after that it never mines them (decision 11 Q2)',
    pedia='Walls of fitted stone turn a slope into a stair of level fields and lead the water down from step to step.')
new('IMPROVEMENT_HZ_QANAT', 'GL', 'Qanat', 'CW', 'qanat', 'HZ_QANATS', 38, 'Classical', '0/0/0', [],
    terrains='SCRUB PLAINS DESERT DUNES BARREN BADLAND ROCKY JAGGED SALT_FLATS', validity_flags='bHillsMakesValid 1; bCarriesIrrigation 1',
    carries='WATERWORKS', refuses='-', effects='iPillageGold 10', build='BUILD_HZ_QANAT', build_time='600', build_cost='10', build_extra='removes no feature',
    builders=SET_FARM, model='NEW D6 a line of five ring-shaped spoil mounds ending in a stone outlet with a short channel', model_group='D',
    footprint='50 x 14, 6 high', animated='no',
    ai='no yield: built only by the irrigation routine (AI_irrigateTerritory, a complementary carrier beside a primary that carries none)',
    pedia='A gently sloping tunnel, dug from shaft to shaft, brings the water of the hill foot out under the desert without losing a drop to the sun.')
new('IMPROVEMENT_HZ_HEDGEROWS', 'GL', 'Hedgerows', 'BAND', 'hedge', 'CROP_ROTATION', 48, 'Medieval', '1/0/0', [('HZ_SELECTIVE_BREEDING', 67, '0/0/1')],
    upgrade_to='IMPROVEMENT_HZ_SHELTERBELT', upgrade_time='25', terrains='GRASSLAND LUSH PLAINS MARSH MUDDY TAIGA SCRUB', validity_flags='hills allowed',
    carries='WOODLAND', refuses='MINING INDUSTRY SETTLEMENT', effects='iDefenseModifier 10; iHealthPercent 25; iPillageGold 5',
    build='BUILD_HZ_HEDGEROWS', build_time='500', build_cost='8', build_extra='removes no feature', builders=SET_FARM,
    model='NEW D3 three low hedge lines with a gate and two standard trees', model_group='D', footprint='3 lines of 55 x 8, 10 high (trees 22)', animated='no',
    ai='value added 10 to 16: filler on green tiles; blocks solar there later (WOODLAND), which the AI will not undo',
    pedia='Laid hawthorn and hazel, stock-proof in three years: a fence that feeds birds, breaks the wind and stops a cavalry charge.')
new('IMPROVEMENT_HZ_SHELTERBELT', 'GL', 'Shelterbelt', 'BAND', 'hedge', 'HZ_SILVICULTURE', 62, 'Renaissance', '1/1/0',
    [('ECOLOGY', 95, '1/0/0'), ('ECOLOGICAL_ENGINEERING', 110, '0/0/1')], pillage_to='IMPROVEMENT_HZ_HEDGEROWS',
    terrains='GRASSLAND LUSH PLAINS MARSH MUDDY TAIGA SCRUB', validity_flags='hills allowed', carries='WOODLAND', refuses='WIND MINING INDUSTRY SETTLEMENT',
    effects='iDefenseModifier 15; iHealthPercent 50; PropertyManipulators PROPERTY_AIR_POLLUTION -3 (plot, RELATION_NEAR 1); iPillageGold 15',
    build='BUILD_HZ_SHELTERBELT', build_time='900', build_cost='20', build_extra='removes no feature', builders=SET_FARM,
    model='NEW D4 three staggered rows of tall poplars over the hedge line', model_group='D', footprint='3 lines of 55 x 12, 40 high', animated='no',
    ai='value added 18 to 34; the upgrade waits while a windmill or turbine stands on the tile (it refuses WIND)',
    pedia='Belts of trees planted across the prevailing wind hold the soil, the snow and the moisture on the fields behind them.')
new('IMPROVEMENT_HZ_WAYSIDE_INN', 'GL', 'Wayside Inn', 'NW', 'inn', 'HZ_MERCHANT_INNS', 50, 'Medieval', '0/0/1',
    [('HZ_TURNPIKE_ROADS', 57, '0/0/1'), ('HZ_PACKAGE_TOURS', 81, '0/0/1'), ('TOURISM', 94, '0/0/1')],
    other_yields='RouteYieldChanges: ROAD 0/0/1; PAVED_ROAD RAILROAD ELECTRIC_RAILROAD 0/0/2; HIGHWAY MAGLEV VACTRAIN GRAVITY_TRAIN JUMPLANE 0/0/3',
    terrains=ALL17, validity_flags='hills allowed', carries='-', refuses='MINING INDUSTRY PRESERVE', effects='iPillageGold 30', unique_range='2',
    build='BUILD_HZ_WAYSIDE_INN', build_time='500', build_cost='20', build_extra='removes no feature', builders=SET_MILL,
    model='NEW E4 two-storey inn with a yard gate and a hanging sign', model_group='E', footprint='28 x 24, 24 high', animated='no',
    ai='value added 6 to 42 with the route: built on road tiles as filler',
    pedia='A day\'s stage apart along the road: stabling, a common table, and news from both directions.',
    note='the route yield is the point: 0/0/1 off the road, up to 0/0/7 on a highway with every technology')
new('IMPROVEMENT_HZ_PUMPJACK', 'GL', 'Pumpjack', 'CE', 'prospect', 'HZ_OIL_DRILLING', 81, 'Industrial', '0/1/1',
    [('HZ_PETROCHEMICALS', 82, '0/0/1'), ('MODERN_SEISMOLOGY', 96, '0/1/0')],
    bonus_structs='OIL, NATURAL_GAS: bBonusMakesValid 1, bBonusTrade 1, yields 0/2/2, iDepletionRand 1000 (the live Hydrocarbon Well values)',
    terrains='- (none: valid only on the two resources)', carries='INDUSTRY', refuses='PRESERVE WATER_SURFACE',
    effects='PropertyManipulators PROPERTY_WATER_POLLUTION +2 (plot, RELATION_NEAR 1); iAirBombDefense 10; iPillageGold 60',
    build='BUILD_HZ_PUMPJACK', build_time='800', build_cost='40', build_extra='removes no feature', builders=SET_TURB,
    model='NEW E5 nodding-donkey pump: A-frame, walking beam, horsehead, small tank', model_group='E', footprint='26 x 12, 20 high', animated='no (static, beam half-raised)',
    ai='built by the resource routine as an additive provider on an improved tile whose oil or gas no layer connects (ENGINE_AI_BUILD B.1.6)',
    pedia='The walking beam nods day and night in the middle of the wheat: the farmer keeps the field, the well keeps the oil.',
    note='connects the resource WITHOUT replacing the primary; weaker than the primary Hydrocarbon Well (0/7/6 + 0/2/2)')
new('IMPROVEMENT_HZ_BROADCAST_MAST', 'GL', 'Broadcast Mast', 'NW', 'broadcast', 'TELEVISION', 90, 'Atomic', '0/0/2',
    [('MASS_MEDIA', 92, '0/0/1'), ('COMMUNICATION_NETWORKS', 108, '0/0/1')], terrains='- (none)', validity_flags='bHillsMakesValid 1 (hills only)',
    carries='-', refuses='AIRSPACE', effects='iCulture 40; iCultureRange 2; iAirBombDefense 5; iPillageGold 40', unique_range='3',
    build='BUILD_HZ_BROADCAST_MAST', build_time='800', build_cost='60', build_extra='removes no feature', builders=SET_TURB,
    model='LIVE Art/terrain/Improvements/RadioTower/RadioTower.nif at scale 1.8 (the Radio Tower uses 1.5), with the translate that centres it',
    model_group='-', footprint='about 24 x 26, 80 high', animated='no', ai='value added 12 to 24: rarely built; culture not valued',
    pedia='A guyed steel mast on the high ground carries one voice and one picture to every roof within sight of it.')
new('IMPROVEMENT_HZ_CENTRE_PIVOT', 'GL', 'Centre-Pivot Irrigation', 'CW', 'pivot', 'HZ_GREEN_REVOLUTION', 93, 'Atomic', '3/0/0',
    [('GENE_MANIPULATION', 106, '1/0/0'), ('HZ_PRECISION_AGRICULTURE', 114, '1/0/1')], terrains='PLAINS SCRUB GRASSLAND DESERT BARREN',
    validity_flags='bRequiresFlatlands 1; bRequiresIrrigation 1; bNoFreshWater 1; bCarriesIrrigation 1', carries='CROPLAND WATERWORKS',
    refuses='WOODLAND MINING INDUSTRY SETTLEMENT PRESERVE', effects='PropertyManipulators PROPERTY_WATER_POLLUTION +1 (as the Farm); iPillageGold 30',
    build='BUILD_HZ_CENTRE_PIVOT', build_time='1000', build_cost='40', build_extra='removes the features BUILD_FARM removes', builders=SET_TURB,
    model='NEW D5 pivot arm: pump house and a 60-long truss on four wheeled towers', model_group='D', footprint='64 x 10, 12 high', animated='no',
    ai='value added 30 to 56: the AI adds it to irrigated dry farm tiles; it then keeps solar off that tile (CROPLAND)',
    pedia='A quarter-mile of pipe on wheels walks round a well and paints a green disc on the dry plain.',
    note='needs an irrigated neighbour and NO river or lake beside the tile itself: the far end of an irrigation chain')
new('IMPROVEMENT_HZ_SEISMIC_SURVEY', 'GL', 'Seismic Survey Station', 'CE', 'prospect', 'MODERN_SEISMOLOGY', 96, 'Atomic', '0/0/1',
    [('HZ_PLATE_TECTONICS', 97, '0/0/1'), ('NANOMINING', 142, '0/1/0')], upgrade_to='IMPROVEMENT_HZ_PUMPJACK', upgrade_time='5',
    bonus_structs='iDiscoverRand only (no trade, no make-valid): OIL 300, NATURAL_GAS 300, COAL 600, GEOTHERMAL_ENERGY 600', terrains=ALL17, validity_flags='hills allowed', carries='-', refuses='PRESERVE',
    effects='iPillageGold 20', unique_range='2', build='BUILD_HZ_SEISMIC_SURVEY', build_time='600', build_cost='30', build_extra='removes no feature',
    builders=SET_TURB, model='NEW E6 recording cabin, vibrator truck and a line of geophone stakes with a cable reel', model_group='E', footprint='30 x 16, 12 high',
    animated='no', ai='value added 6: a filler the AI may build; it then finds resources for the AI too',
    pedia='Thumper trucks shake the ground and a line of geophones listens for what lies two miles down.',
    note='turns into a Pumpjack by itself only when the tile holds oil or gas (the Pumpjack is valid nowhere else); live odds for comparison: Hydrocarbon Well 2500, '
    'mines 250 to 5000 (CIV4ImprovementInfos.xml, 254 iDiscoverRand lines)')
new('IMPROVEMENT_HZ_RECTENNA_FIELD', 'GL', 'Rectenna Field', 'BAND', 'rectenna', 'HZ_ORBITAL_SOLAR_POWER', 128, 'Nanotech', '0/14/10',
    [('WIRELESS_ELECTRICITY', 129, '0/2/2'), ('HZ_INTERPLANETARY_POWER_BEAMING', 152, '0/4/4')], terrains=ALL17 + ' + ' + COLONY13,
    validity_flags='bRequiresFlatlands 1', carries='-', refuses='SOLAR WOODLAND SETTLEMENT AIRSPACE PRESERVE', effects='iAirBombDefense 5; iPillageGold 100',
    build='BUILD_HZ_RECTENNA_FIELD', build_time='2000', build_cost='250',
    build_extra='PrereqBonusTypes BONUS_HZ_BEAMED_POWER (a neighbouring plot must be joined to a network that has it: CvPlot.cpp 3293); removes forest kinds as the solar build',
    builders=SET_VF + ' + ' + SET_COL, model='NEW A5 see-through dipole mesh on thin posts, 3 band pieces (alpha-cutout texture)', model_group='A',
    footprint='3 pieces of 55 x 42, 14 high', animated='no', ai='value added 172 once Beamed Power is connected; before that the build is illegal',
    pedia='A mesh of dipoles on poles turns a microwave beam from orbit back into current; rain and four fifths of the sunlight fall through to the crop below.',
    note='the energy layer for land that refuses solar: cropland, pasture, pivot circles, green Mars; never beside solar (it refuses SOLAR)')
new('IMPROVEMENT_HZ_CARBON_CAPTURE', 'GL', 'Carbon-Capture Array', 'CE', 'capture', 'HZ_CARBON_CAPTURE', 131, 'Nanotech', '0/-2/2',
    [('ENVIRONMENTAL_ECONOMICS', 132, '0/0/2'), ('HZ_PLANETARY_CLIMATE_ENGINEERING', 147, '0/1/1')], terrains=ALL17, validity_flags='hills allowed',
    carries='INDUSTRY', refuses='PRESERVE', effects='PropertyManipulators PROPERTY_AIR_POLLUTION -12 (plot, RELATION_NEAR 1); iHealthPercent 50; iPillageGold 100',
    build='BUILD_HZ_CARBON_CAPTURE', build_time='1800', build_cost='300', build_extra='removes no feature', builders=SET_VF,
    model='NEW E7 a wall of twelve fan boxes on a pipe rack with two sorbent columns', model_group='E', footprint='34 x 12, 18 high', animated='no',
    ai='value added -4: the AI never builds it; that changes nothing against today (AI cities carry their pollution as now)',
    pedia='Walls of fans draw the air through sorbent and send the carbon down a well; what it costs in power it pays back in clean sky.')

# ------------------------------------------------------------------------------------------------ GW: water
COAST3 = 'COAST COAST_POLAR COAST_TROPICAL'
SHELF9 = 'COAST COAST_POLAR COAST_TROPICAL COAST_DEEP COAST_DEEP_POLAR COAST_DEEP_TROPICAL SEA SEA_POLAR SEA_TROPICAL'
OPEN9 = 'OCEAN OCEAN_POLAR OCEAN_TROPICAL SEA_DEEP SEA_DEEP_POLAR SEA_DEEP_TROPICAL TRENCH TRENCH_POLAR TRENCH_TROPICAL'
new('IMPROVEMENT_HZ_NAVIGATION_BUOY', 'GW', 'Navigation Buoy', 'CW', 'buoy', 'NAVIGATION', 59, 'Renaissance', '0/0/1',
    [('COAST_GUARD', 88, '0/0/1'), ('HZ_SATELLITE_NAVIGATION', 106, '0/0/1')], terrains=SHELF9 + ' LAKE_SHORE', validity_flags='bWaterImprovement 1',
    carries='-', refuses='-', effects='iVisibilityChange 1 (a ship on the tile sees one tile farther: CvUnit.cpp 11997); iPillageGold 5', unique_range='2',
    build='BUILD_HZ_NAVIGATION_BUOY', build_time='300', build_cost='10', builders=SET_TIDE, model='NEW C4 red can buoy with a topmark and a bell cage',
    model_group='C', footprint='10 x 10, 16 high', animated='no', ai='value added 6 to 18: filler on worked water tiles',
    pedia='A painted cask on a chain marks the edge of the channel; later ones ring, flash and answer a radar.')
new('IMPROVEMENT_HZ_ARTIFICIAL_REEF', 'GW', 'Artificial Reef', 'CE', 'reef', 'MARINE_BIOLOGY', 71, 'Industrial', '1/0/0', [('AQUACULTURE', 106, '1/0/0')],
    bonus_structs='iDiscoverRand 800 (no trade, no make-valid) for each of the ten sea resources the live Fishing Boats list (FISH CLAM CRAB SHRIMP HZ_OYSTERS HZ_STURGEON PEARLS MUREX and two more)',
    terrains=COAST3 + ' LAKE_SHORE', validity_flags='bWaterImprovement 1', carries='SEABED', refuses='SEABED',
    effects='PropertyManipulators PROPERTY_WATER_POLLUTION -2 (plot, RELATION_NEAR 1); iPillageGold 10', build='BUILD_HZ_ARTIFICIAL_REEF', build_time='600',
    build_cost='20', builders=SET_TIDE, model='LIVE Art/terrain/features/coral/coral.nif at scale 0.25 (the Coral Reef feature uses 0.45) + NEW marker stake in the same production',
    model_group='-', footprint='about 40 x 40, at the water line', animated='no', ai='value added 10 to 20: filler under fishing boats',
    pedia='Stone, old hulls and cast reef balls sunk on bare sand: in five years the fish cannot tell it from the real thing.',
    note='a worked reef can bring a sea resource onto its own tile (CvPlot::doBonusDiscovery takes the best odds of the layers)')
new('IMPROVEMENT_HZ_OFFSHORE_WIND_FARM', 'GW', 'Offshore Wind Farm', 'NE', 'seawind', 'RENEWABLE_ENERGY', 108, 'Information', '0/8/8', WT,
    pillage_to='IMPROVEMENT_SEA_MILL', terrains=SHELF9, validity_flags='bWaterImprovement 1', carries='WIND_SEA', refuses='-',
    effects='iAirBombDefense 5; iPillageGold 60', build='BUILD_HZ_OFFSHORE_WIND_FARM', build_time='1600', build_cost='120', builders=SET_SEA,
    model='LIVE Art/Structures/Improvements/WindMill/windmill_mod.nif at scale 1.0 (the Sea Mill uses 0.75)', model_group='-', footprint='about 55 x 36, 97 high',
    animated='yes (the live turbine animation; turns on worked tiles only)', ai='value added 112 (Sea Mill 24 to 48): built and upgraded everywhere on the shelf',
    pedia='Beyond the horizon the wind never drops: towers on monopiles, each blade longer than a football pitch.',
    note='GX gives the live Sea Mill the edge ImprovementUpgrade -> this Type, iUpgradeTime 20; on deep sea the Sea Mill stays (the upgrade target must be valid on the tile)')
new('IMPROVEMENT_HZ_FLOATING_SOLAR', 'GW', 'Floating Solar', 'BAND', 'solar_float', 'ECOLOGICAL_ENGINEERING', 110, 'Information', '0/12/10',
    [('HZ_GRID_STORAGE', 114, '0/1/1'), ('PLASTIC_ELECTRONICS', 127, '0/3/3'), ('WIRELESS_ELECTRICITY', 129, '0/1/1'), ('ENVIRONMENTAL_ECONOMICS', 132, '0/1/1')],
    terrains='LAKE LAKE_SHORE', validity_flags='bWaterImprovement 1', carries='SOLAR WATER_SURFACE', refuses='WATER_SURFACE PRESERVE',
    effects='iAirBombDefense 5; iPillageGold 60', build='BUILD_HZ_FLOATING_SOLAR', build_time='1800', build_cost='100', builders=SET_SEA,
    model='NEW C5 panel rafts on pontoons with a walkway, 3 band pieces', model_group='C', footprint='3 rafts of 50 x 36, 5 high', animated='no',
    ai='value added 156: on a lake without boats the AI builds it; it never removes boats for it (it cannot: boats are primary, the build is refused)',
    pedia='Panels on pontoons, cooled by the water they shade: a lake that makes power instead of fish.',
    note='lakes only; refuses fishing boats and every other WATER_SURFACE improvement: the tile is boats OR panels')
new('IMPROVEMENT_HZ_WAVE_CONVERTER', 'GW', 'Wave-Energy Converter', 'BAND', 'wave', 'MARINE_ARCHITECTURE', 119, 'Information', '0/4/3', WT[:1] + [('WEATHER_CONTROL', 146, '0/1/1')],
    terrains=OPEN9, validity_flags='bWaterImprovement 1', carries='-', refuses='-', effects='iAirBombDefense 5; iPillageGold 40',
    build='BUILD_HZ_WAVE_CONVERTER', build_time='1500', build_cost='100', builders=SET_SEA,
    model='NEW C6 three red hinged tube "snakes" lying head to the swell', model_group='C', footprint='3 tubes of 60 x 6, 4 high', animated='no',
    ai='value added 50: the only build the AI has for open ocean tiles',
    pedia='Hinged steel snakes ride the long ocean swell and pump it into current.', note='the only energy improvement of the open ocean, deep sea and trench')

# ------------------------------------------------------------------------------------------------ GO: space
new('IMPROVEMENT_HZ_PROPELLANT_DEPOT', 'GO', 'Propellant Depot', 'CE', 'depot', 'HZ_REUSABLE_LAUNCHERS', 121, 'Information', '0/1/1',
    [('HZ_CYCLER_ORBITS', 139, '0/1/1'), ('COLONY_ARCOLOGY', 151, '0/1/2')],
    other_yields='RouteYieldChanges: ORBITAL_TRAJECTORY SOLAR_TRAJECTORY HZ_HOP_NETWORK 0/2/2; HZ_TETHER_RELAY 0/2/3; HZ_DEPOT_LANE 0/3/3',
    terrains=OPEN4, validity_flags='bExtraterresial 1', carries='-', refuses='-', effects='iPillageGold 100', unique_range='1',
    build='BUILD_HZ_PROPELLANT_DEPOT', build_time='2500', build_cost='400', builders=SET_SPACE,
    model='NEW B4 cluster of four white tanks behind a sunshade cone with a docking boom', model_group='B', footprint='34 x 20, centred z 40', animated='no',
    ai='value added 14, up to 90 on a route: built on route tiles',
    pedia='Tanks of hydrogen kept cold behind a sunshade: a ship that can refuel in orbit leaves the ground with half the mass.',
    note='pays mostly on a tile that carries a trajectory route: the reason to join orbital cities to the network')
new('IMPROVEMENT_HZ_LASER_RELAY', 'GO', 'Laser Relay Station', 'NE', 'relay', 'HZ_INTERPLANETARY_INTERNET', 129, 'Nanotech', '0/0/3',
    [('HZ_INTERSTELLAR_LASER_LINKS', 153, '0/0/3')], terrains=OPEN4, validity_flags='bExtraterresial 1', carries='-', refuses='-',
    effects='iCulture 30; iCultureRange 2; iPillageGold 100', unique_range='2', build='BUILD_HZ_LASER_RELAY', build_time='3000', build_cost='500', builders=SET_SPACE,
    model='NEW B5 truss with two gimballed telescopes and a radiator fin', model_group='B', footprint='26 x 18, centred z 45', animated='no',
    ai='value added 18 to 36: filler; culture not valued',
    pedia='Two telescopes on a truss pass the solar system\'s traffic along as light; whoever keeps the relays keeps the neighbourhood.',
    note='its culture reaches two tiles: an unowned tile goes to whoever has the most culture on it (CvPlot.cpp 4740-4745), so relays at the border pull open-space resources inside')

# ------------------------------------------------------------------------------------------------ GX: re-tagging diff against LAYERS_R10.tsv
def gx(typ, what, **kw):
    row(type=typ, batch='GX', status='RETAG', note=what, **kw)


gx('IMPROVEMENT_WINDMILL', 'add mark WIND (the Shelterbelt refuses it)', layer='C', home='NE', family='wind', carries='WIND')
gx('IMPROVEMENT_MODERN_WINDMILL', 'add mark WIND', layer='C', home='NE', family='wind', carries='WIND')
gx('IMPROVEMENT_GROUNDWATER_WELL', 'home C -> CW (it never needs to share with the Qanat or the pivot, which are also CW)', layer='C', home='CW', family='well', carries='WATERWORKS')
gx('IMPROVEMENT_SEA_MILL', 'add ImprovementUpgrade IMPROVEMENT_HZ_OFFSHORE_WIND_FARM, iUpgradeTime 20', layer='C', home='NE', family='seawind', carries='WIND_SEA',
   upgrade_to='IMPROVEMENT_HZ_OFFSHORE_WIND_FARM', upgrade_time='20')
gx('IMPROVEMENT_HZ_TIDE_MILL', 'add ImprovementUpgrade IMPROVEMENT_TIDAL_HARNESS, iUpgradeTime 20 (target valid on both its terrains)', layer='C', home='CN', family='tide',
   carries='WATERWORKS', upgrade_to='IMPROVEMENT_TIDAL_HARNESS', upgrade_time='20', model='model C1 (the compact watermill) at scale 0.9', model_group='C',
   footprint='30 x 26, 22 high', animated='no')
gx('IMPROVEMENT_TIDAL_HARNESS', 'add ImprovementPillage IMPROVEMENT_HZ_TIDE_MILL', layer='C', home='CN', family='tide', carries='WATERWORKS', pillage_to='IMPROVEMENT_HZ_TIDE_MILL',
   model='NEW C3 short barrage wall with three turbine housings and a gantry', model_group='C', footprint='44 x 14, 10 high', animated='no')


def art(typ, home, family, model, footprint, note, carries='-'):
    row(type=typ, batch='GX (art)', status='ART', layer='C', home=home, family=family, carries=carries, model=model, model_group=model.split(' ')[1][0],
        footprint=footprint, animated='no', note=note)


art('IMPROVEMENT_WATERMILL', 'CN', 'waterpower', 'NEW C1 mill house with an undershot wheel on a short stone leat', '32 x 28, 24 high',
    'replaces the placeholder WaterMill.nif at 0.6 (its ground plate shows); no plate, the leat sinks at both ends', 'WATERWORKS')
art('IMPROVEMENT_HYDRO_DAM', 'CN', 'waterpower', 'NEW C2 curved concrete dam wall with a powerhouse at its foot and a pylon', '46 x 20, 26 high',
    'replaces the placeholder HydroPlant model at 0.35 (it spills into the next tile at full size); no water plate behind the wall', 'WATERWORKS')
art('IMPROVEMENT_ARCHEOLOGICAL_SITE', 'CN', 'dig', 'NEW E1 stepped trench with a spoil heap, sieve frame and an awning', '30 x 26, 10 high',
    'replaces the placeholder ForestPreserve.nif at 0.4; the trench is cut below ground, no plate')
art('IMPROVEMENT_FOSSIL_DIG_SITE', 'CN', 'dig2', 'NEW E2 plaster-jacketed bones in a shallow pit with a tripod hoist', '30 x 26, 16 high',
    'replaces the placeholder ForestPreserve.nif at 0.4; shares E1\'s pit mesh and textures')
gx('IMPROVEMENT_SPACE_SOLAR_ARRAY', 'add refusal SPACE_COLLECTOR: one collector per tile (pending decision 16)', layer='C', home='BAND', family='solar_space',
   carries='SPACE_COLLECTOR', refuses='SPACE_COLLECTOR', model='NEW B1 two blanket wings on a centre truss', model_group='B', footprint='70 x 24, centred z 30', animated='no')
gx('IMPROVEMENT_SOLAR_CONCENTRATOR', 'add refusal SPACE_COLLECTOR', layer='C', home='BAND', family='solar_space2', carries='SPACE_COLLECTOR', refuses='SPACE_COLLECTOR',
   model='NEW B2 faceted mirror dish with a receiver on three struts', model_group='B', footprint='44 x 44, centred z 30', animated='no')
gx('IMPROVEMENT_HZ_MIRROR_SWARM', 'add refusal SPACE_COLLECTOR', layer='C', home='BAND', family='solar_space3', carries='SPACE_COLLECTOR', refuses='SPACE_COLLECTOR',
   model='NEW B3 loose sheet of forty small glinting mirrors around a dark receiver', model_group='B', footprint='70 x 30, z 20 to 45', animated='no')
gx('IMPROVEMENT_LISTENING_NODE', 'NEW in the table: complementary lookout of cislunar space and orbit (no acts-as-city, no zone of control); it has NO builder today - '
   'batch GO adds BUILD_LISTENING_NODE to the three space workers', layer='C', home='NW', family='lookout_space',
   model='LIVE Radar.nif at 0.45 (its art define uses 0.6)')
gx('IMPROVEMENT_HZ_GEOSTATIONARY_PLATFORM', 'round 9, primary: add mark SPACE_COLLECTOR (a power satellite platform is the tile\'s collector)', layer='P', carries='SPACE_COLLECTOR')
gx('IMPROVEMENT_MERCURY_SOLAR_ARRAY', 'stays PRIMARY (beside the Replicator Mine it would make a 0/102/48 tile); add mark SPACE_COLLECTOR', layer='P', carries='SPACE_COLLECTOR')
gx('IMPROVEMENT_HZ_SOLAR_FUEL_ARRAY', 'stays primary; add mark INDUSTRY; no SOLAR mark (open question 4)', layer='P', carries='INDUSTRY')
for t in ('WORKSHOP', 'FACTORY', 'MANUFACTURING_COMPLEX', 'GEOTHERMAL_FACTORY', 'HYDROCARBON_WELL', 'TAR_GATHERER', 'HZ_REGOLITH_BRICKWORKS', 'COLONY_MANUFACTORY'):
    gx('IMPROVEMENT_' + t, 'add mark INDUSTRY (Apiary, Terraces, hedges, shrine, inn, pivot refuse it)', layer='P', carries='INDUSTRY')
for t in ('PEAT_CUTTER', 'SALT_GATHERER', 'STONE_TOOLS_WORKSHOP', 'LUNAR_MINE', 'LUNAR_MINING_OUTPOST', 'MARTIAN_MINE', 'VENUS_SURFACE_MINE', 'ASTEROID_MINE',
          'COLONY_EXTRACTION_FACILITY', 'HZ_REPLICATOR_MINE', 'HZ_ICE_BOREHOLE', 'HZ_DUNE_QUARRY'):
    gx('IMPROVEMENT_' + t, 'add mark MINING (same rule as the mine line of the table)', layer='P', carries='MINING')
for t in ('DESERT_CAMP', 'WETLANDS_CAMP'):
    gx('IMPROVEMENT_' + t, 'add mark CROPLAND (plants gathered from open ground, as Mushroom Gatherer and Thatch Cutter)', layer='P', carries='CROPLAND')
gx('IMPROVEMENT_HZ_PIONEER_CRUST', 'add mark PASTURE: living ground cover; without it an array may be laid on it and its growth into Tundra Meadow then waits for ever',
   layer='P', carries='PASTURE')
for t in ('GEOGLYPH', 'MOAI', 'MACHU_PICCHU'):
    gx('IMPROVEMENT_' + t, 'add mark PRESERVE (heritage ground: no solar, pumpjack, rectenna or inn beside it)', layer='P', carries='PRESERVE')
for t in ('HZ_CRATER_LAKE', 'HZ_SALT_PANS'):
    gx('IMPROVEMENT_' + t, 'add mark WATER_SURFACE (the solar family refuses it: no array on a lake or on evaporation pans)', layer='P', carries='WATER_SURFACE')
for t in ('OFFSHORE_PLATFORM', 'EXTRACTION_FACILITY'):
    gx('IMPROVEMENT_' + t, 'add marks SEABED INDUSTRY (the Artificial Reef refuses SEABED)', layer='P', carries='SEABED INDUSTRY')
gx('IMPROVEMENT_SUBMERGED_TOWN', 'add marks SEABED SETTLEMENT', layer='P', carries='SEABED SETTLEMENT')
for t in ('COLONY_HABITAT_SMALL', 'COLONY_HABITAT_MEDIUM', 'COLONY_HABITAT_LARGE', 'COLONY_HABITAT_HUGE', 'LUNAR_ARCOLOGY'):
    gx('IMPROVEMENT_' + t, 'add mark SETTLEMENT (the Rectenna Field refuses it)', layer='P', carries='SETTLEMENT')

if __name__ == '__main__':
    out = sys.argv[1]
    with open(out, 'w', encoding='ascii', newline='\n') as f:
        f.write('\t'.join(COLS) + '\n')
        for d in R:
            for c in COLS:
                assert d[c] != '' and '\t' not in d[c], (d['type'], c)
                d[c].encode('ascii')
            f.write('\t'.join(d[c] for c in COLS) + '\n')
    cnt = {}
    for d in R:
        k = (d['batch'], d['status'].split(' ')[0])
        cnt[k] = cnt.get(k, 0) + 1
    print('rows', len(R), sorted(cnt.items()))
    models = sorted(set(d['model'].split(' ')[1] for d in R if d['model'].startswith('NEW')))
    print('new models named in rows', len(models), ' '.join(models))

    def v(y):
        a = [int(x) for x in y.split('/')]
        return a[0] * 10 + a[1] * 8 + a[2] * 6

    def add(*ys):
        t = [0, 0, 0]
        for y in ys:
            t = [p + int(q) for p, q in zip(t, y.split('/'))]
        return '%d/%d/%d' % tuple(t)

    print('\n-- yields with every technology and worker value (10 food + 8 production + 6 commerce) of the NEW / retuned Types')
    for d in R:
        if d['yields_built'] != '-':
            print('%-36s %-9s -> %-9s value %4d -> %4d' % (d['type'].replace('IMPROVEMENT_', ''), d['yields_built'], d['yields_all_tech'], v(d['yields_built']), v(d['yields_all_tech'])))

    # live values, every technology, from research\design\totals_all.txt (imp_full.py totals)
    LIVE = {'Wind Turbine': '0/9/9', 'Core Mine': '0/15/2', 'Core Mine on coal': '0/22/2', 'Modern Mine on coal': '0/20/1', 'Suburbs': '1/6/16', 'Town': '0/4/13',
            'Vertical Farm': '21/1/12', 'Farm, irrigated': '11/0/2', 'Farm, irrigated, rice': '14/0/2', 'Hybrid Forest': '2/12/6', 'Manufacturing Complex': '-3/14/6',
            'Solar Fuel Array': '0/12/3', 'Solar Panels (live)': '0/5/8', 'Hydro Dam': '0/10/7', 'Watermill': '3/5/3', 'Windmill': '3/3/5'}
    T3, T2, T1, W = '0/34/30', '0/24/21', '0/16/17', '0/9/9'
    print('\n-- live late tiles, improvement alone (every technology)')
    for k in LIVE:
        print('%-28s %-9s energy %3d value %4d' % (k, LIVE[k], sum(int(x) for x in LIVE[k].split('/')[1:]), v(LIVE[k])))
    print('\n-- stacks with decision 17 numbers (every technology)')
    for name, parts in (('Tandem park alone', [T3]), ('Turbine + Tandem (any primary that takes both)', [W, T3]), ('Core Mine + Turbine + Tandem', [LIVE['Core Mine'], W, T3]),
                        ('Core Mine on coal + Turbine + Tandem', [LIVE['Core Mine on coal'], W, T3]), ('Vertical Farm + Turbine + Tandem', [LIVE['Vertical Farm'], W, T3]),
                        ('Suburbs + Turbine + Tandem', [LIVE['Suburbs'], W, T3]), ('Solar Fuel Array + Turbine + Tandem', [LIVE['Solar Fuel Array'], W, T3]),
                        ('Farm (irrigated) + Turbine + Airborne Wind', [LIVE['Farm, irrigated'], W, '0/8/8']),
                        ('Farm (irrigated) + Turbine + Centre Pivot', [LIVE['Farm, irrigated'], W, '5/0/1']),
                        ('Farm (irrigated) + Shelterbelt + Apiary', [LIVE['Farm, irrigated'], '2/1/1', '2/0/1']),
                        ('Vertical Farm + Pivot + Rectenna', [LIVE['Vertical Farm'], '5/0/1', '0/20/16']), ('Hybrid Forest + Airborne Wind + Apiary', [LIVE['Hybrid Forest'], '0/8/8', '2/0/1']),
                        ('Hybrid Forest alone (today and after)', [LIVE['Hybrid Forest']])):
        s = add(*parts)
        print('%-78s %-10s energy %3d value %4d' % (name, s, sum(int(x) for x in s.split('/')[1:]), v(s)))
    print('\n-- solar against the turbine by tree column (production + commerce)')
    for col in (95, 106, 108, 114, 115, 118, 127, 129, 132, 146):
        def at(base, techs, c=col):
            return tot(base, [t for t in techs if t[1] <= c])
        best = at('0/14/12', S1)
        if col >= 108:
            best = at('0/22/18', S2)
        if col >= 127:
            best = at('0/30/24', S3)
        wt = at('0/7/6', WT)
        e = lambda y: sum(int(x) for x in y.split('/')[1:])
        print('column %3d  best solar %-8s (%2d)  turbine %-6s (%2d)  ratio %.2f' % (col, best, e(best), wt, e(wt), e(best) / float(e(wt))))
    print('\n-- megacity tiles, all technologies but Kardashev Ascension (live tech lines of show_key.txt)')
    A, H, MS = '13/23/23', '19/3/17', '0/29/14'
    for n in (17,):
        for name, parts in (('array only', [A]), ('flotilla only', [H]), ('flotilla + array', [A, H]), ('swarm only (inner system)', [MS]), ('flotilla + swarm', [MS, H])):
            s = [int(x) * n for x in add(*parts).split('/')]
            print('%2d worked tiles, %-26s %s per tile, %d/%d/%d in all' % (n, name, add(*parts), s[0], s[1], s[2]))
