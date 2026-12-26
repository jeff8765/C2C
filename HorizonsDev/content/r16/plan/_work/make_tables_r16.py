# -*- coding: utf-8 -*-
"""make_tables_r16.py - writes the plan tables of round 16 "Sunward" (r16-design, 2026-12-07).

    python make_tables_r16.py          -> ..\\items_r16.tsv, events_r16.tsv, models_r16.tsv, techs_r16.tsv,
                                          constants_r16.tsv, road_r16.tsv and ..\\..\\BATCHES_R16.tsv

Change numbers HERE (the block CONSTANTS) and run again; the papers quote these tables. Python 3.
"""
import csv, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
PLAN = os.path.normpath(os.path.join(HERE, '..'))
R16 = os.path.normpath(os.path.join(PLAN, '..'))

# ------------------------------------------------------------------------------------------------ CONSTANTS
C = dict(
    RING_DEPTH=2,                 # places = plots at Chebyshev distance 1..2 of a Sun plot
    MIN_PLACES=8,                 # fewer: the map has no Sun worth the name, the round stays dormant
    STAGE_PCT=(0, 1, 15, 40, 70, 90),            # stage s needs this percent of the places filled (stage 1: one field)
    STAGE_MULT=(100, 100, 110, 125, 140, 150),   # beam points per field, percent, by world stage 0..5
    FEATURES_PER_TURN=40,         # look changes per game turn (round 12's budget, HzWorldwrightData.SOL)
    SCAN_PER_TURN=6000,           # plots read per game turn while the Sun is being found (once per game)
    AUDIT_EVERY=10,
    COHORT_COST=6000,             # iCost of the field unit
    COHORT_MOVES=24, COHORT_WORK=2000, FIELD_TIME=1000,
    QUARRY_TIME=4000, QUARRY_GOLD=1000,
    MASS_PER_FIELD=12,            # x speed percent / 100
    MASS_CAP_FIELDS=12,           # the stock holds this many fields' worth
    QUARRY_RATE=(1, 2, 3),        # mass a turn by quarry stage (not scaled by speed)
    QUARRY_TURNS=(15, 45),        # turns x speed / 100 after opening: stage 2, stage 3
    DIAL_STEPS=8,
    RESEARCH_FLAT=600,            # research in the capital per beam point
    RESEARCH_PCT_PER_4=1,         # percent research in every city per 4 beam points
    INDUSTRY_UNIT=4, INDUSTRY_FLAT=80, INDUSTRY_PCT=1,     # per unit, in every space city
    SAIL_PCT=1, SAIL_CAP=60, SAIL_MAX_OFF=40,              # percent speed per point; cap; most taken off a flight
    MIRROR_UNIT=8, MIRROR_PCT=5, SOL_CAP=400,              # percent per unit on M1 M2 V1 V2; round 12's cap while active
    KEYSTONE_FLOOR=25,            # percent of the places the leader must hold
    CAPSTONE_ICOST=650000, CAPSTONE_OLD=6000000,
    COORDINATOR_ICOST=80000, COORDINATOR_OLD=160000,
    AI_ENABLED=1, AI_LAG=15, AI_PERIOD=6, AI_GOLD_PERCENT=10, AI_MAX_SHARE=15, AI_TOTAL_SHARE=45,
    AI_SPLIT=(5, 3, 0, 0),        # research, industry, sails, mirrors
    FORECAST_WINDOW=20,
)
SPEEDS = (('Normal', 100), ('Snail', 600))
BITS_R = (1, 2, 4, 8, 16, 32, 64, 128)
BITS_I = (1, 2, 4, 8, 16, 32)
BITS_M = (1, 2, 4, 8, 16)
SPACE_CATS = 'CISLUNAR LUNAR MARTIAN VENUSIAN JOVIAN SOLAR_SYSTEM TITANIC (the Swarm Rigger\'s list)'


def w(path, head, rows):
    with open(path, 'w', encoding='utf-8', newline='') as f:
        wr = csv.writer(f, delimiter='\t', lineterminator='\n')
        wr.writerow(head)
        for r in rows:
            r = list(r) + [''] * (len(head) - len(r))
            assert len(r) == len(head), (path, r[0], len(r), len(head))
            wr.writerow(r)
    print('%-22s %3d rows' % (os.path.basename(path), len(rows)))


# ------------------------------------------------------------------------------------------------ items
IH = ['batch', 'type', 'name', 'kind', 'tech', 'tech_col', 'gate', 'effect', 'python', 'anchor', 'picture', 'status']
SO, MD = 'TECH_HZ_SWARM_ORCHESTRATION', 'TECH_HZ_MERCURY_DISASSEMBLY'
items = [
    ('MF', 'UNIT_HZ_SW_COLLECTOR_COHORT', 'Collector Cohort', 'unit (work unit, consumed by its one build)', SO, 177,
     'trained in a city that has a Cislunar or Deep Space Docking Bay (PrereqOrBuildings, as the Swarm Rigger) AND the effect building BUILDING_HZ_SW_FEEDSTOCK (PrereqAndBuildings = the mass gate)',
     'copy of UNIT_HZ_SWARM_RIGGER (domain land, bCanMoveImpassable 1, bCanMoveAllTerrain 1, bIgnoreTerrainCost 1, the seven space map categories, UNITAI_WORKER, FormationType default) with iCost %(COHORT_COST)d, iHurryCostModifier 10000, iMoves %(COHORT_MOVES)d, iWorkRate %(COHORT_WORK)d, ONE build BUILD_HZ_SW_LAY_FIELD; art define of the Rigger reused (no new unit model)' % C,
     'unitBuilt: the owner pays MASS_PER_FIELD; unitBuildImprovement (finished): the field enters the ledger',
     'solar sails have flown (IKAROS 2010); a statite hovers on light pressure where no orbit is possible (R. L. Forward, US patent 5,183,225, 1993)', 'button', 'planned'),
    ('MF', 'BUILD_HZ_SW_LAY_FIELD', 'Lay a Collector Field', 'build', SO, 177,
     'legal only on a plot that holds FEATURE_HZ_SW_BERTH (the placeholder improvement is valid by FeatureMakesValid alone) and not in another team\'s territory (bOutsideBorders, CvPlot.cpp 4149-4158)',
     'iTime %(FIELD_TIME)d, iCost 0, bKill 1, ImprovementType IMPROVEMENT_HZ_SW_FIELD_SITE, FeatureChange FEATURE_HZ_SW_FILMS_NEW (the engine places the feature and no improvement: CvPlot.cpp changeBuildProgress, the round-12 KS pattern)' % C,
     'HzSunward.onUnitBuildImprovement', 'F. J. Dyson, Science 131 (1960): a star\'s light caught by a swarm of collectors', 'button', 'planned'),
    ('MF', 'BUILD_HZ_SW_OPEN_QUARRY', 'Open a Mass Quarry', 'build', MD, 171,
     'on TERRAIN_MERCURY and TERRAIN_ASTEROID_SURFACE, not where a quarry or the Caloris wonder stands (FeatureStructs with PrereqTech TECH_DUMMY for FEATURE_HZ_SW_CUT_B, _CUT_C, FEATURE_PLATY_HZ_NW_CALORIS; the same feature again is refused by the engine), not in another team\'s territory',
     'iTime %(QUARRY_TIME)d, iCost %(QUARRY_GOLD)d, bKill 0, ImprovementType IMPROVEMENT_HZ_SW_QUARRY_SITE, FeatureChange FEATURE_HZ_SW_CUT_A' % C,
     'HzSunward.onUnitBuildImprovement', 'electromagnetic mass drivers (O\'Neill 1974; Mass Driver 1, MIT 1976-77); Mercury as the quarry of a swarm is a published thought experiment (Acta Astronautica 89, 2013)', 'button', 'planned'),
    ('MF', 'IMPROVEMENT_HZ_SW_FIELD_SITE', 'Collector Field Site', 'placeholder improvement (never on the map)', '', '',
     'FeatureMakesValid FEATURE_HZ_SW_BERTH and NO TerrainMakesValid; map category SOLAR_SYSTEM',
     'shape of IMPROVEMENT_HZ_THAW_WORKS (Horizons_KS): bOutsideBorders 1, bPlacesFeature 1, bGraphicalOnly 1, bExtraterresial 1, iAdvancedStartCost -1, iAirBombDefense -1, no PrereqTech, no yields, art define of a live placeholder',
     '', '', 'none', 'planned'),
    ('MF', 'IMPROVEMENT_HZ_SW_QUARRY_SITE', 'Mass Quarry Site', 'placeholder improvement (never on the map)', '', '',
     'TerrainMakesValid TERRAIN_MERCURY, TERRAIN_ASTEROID_SURFACE; map categories SOLAR_SYSTEM + JOVIAN (the two terrains\' own)',
     'as FIELD_SITE', '', '', 'none', 'planned'),
    ('MF', 'FEATURE_HZ_SW_BERTH', 'Collector Berth', 'feature (the marker of an open place)', '', '',
     'set by Python on every place when the first player knows Swarm Orchestration; never by the map generator (iAppearance -1); never on a plot that holds an improvement or lies within one plot of a city',
     'yields 0, bNoImprovement 1 (only the field site lists it in FeatureMakesValid, so neither Place Asteroid nor a Mirror Swarm can take a berth: CvPlot.cpp 3693), no bNoCity, iPopDestroys 0 (a city founded on it clears it: CvCity.cpp 324-329), bNukeImmune 1, iMovement = the terrain\'s (author reads CvPlot::movementCost 5205-), TerrainBooleans TERRAIN_INNER_SOLAR_SYSTEM, map category SOLAR_SYSTEM; 1 variety',
     'seeding; the audit counts them', 'sober extrapolation: station-keeping slots, as the numbered slots of the geostationary arc', 'model + button', 'planned'),
    ('MF', 'FEATURE_HZ_SW_FILMS_NEW', 'Collector Field (unfurling)', 'feature (a field as the build leaves it)', '', '',
     'placed by BUILD_HZ_SW_LAY_FIELD; Python replaces it at once by the stage look, except beside a city',
     'yields 0, bNoImprovement 1 (no improvement and no feature-placing build such as Place Asteroid is legal on a field: CvPlot::canHaveImprovement 3693; pillage acts on improvements and routes only), bNoCity 1 (CvPlayer.cpp 6359), bNukeImmune 1, iMovement as BERTH; 1 variety',
     '', '', 'model + button', 'planned'),
    ('MF', 'FEATURE_HZ_SW_FILMS_A', 'Collector Field (glitter)', 'feature (field look of stage 1)', '', '', 'set by Python only', 'tags as FILMS_NEW; 8 varieties = the plot\'s bearing from the Sun\'s centre', 'stage looks', 'Dyson 1960', 'model', 'planned'),
    ('MF', 'FEATURE_HZ_SW_FILMS_B', 'Collector Field (arcs)', 'feature (field look of stage 2)', '', '', 'set by Python only', 'as FILMS_A', 'stage looks', '', 'model', 'planned'),
    ('MF', 'FEATURE_HZ_SW_FILMS_C', 'Collector Field (bands)', 'feature (field look of stages 3-5)', '', '', 'set by Python only', 'as FILMS_A', 'stage looks', '', 'model', 'planned'),
    ('MF', 'FEATURE_HZ_SW_VEIL_A', 'Swarm Veil', 'feature (stage 4, on the Sun)', '', '', 'set by Python on TERRAIN_SUN plots only',
     'bImpassable 1 (a feature decides impassability: CvPlot::isImpassable 6466-6481), yields 0, no bNoImprovement (the Sun Scoop stays legal), bNukeImmune 1, TerrainBooleans TERRAIN_SUN, map categories SOLAR_SYSTEM + PLASMA; 3 varieties (pattern offsets)',
     'stage looks', 'a swarm thins the light that passes it: what Dyson proposed to look for is its waste heat near 10 microns', 'model + button', 'planned'),
    ('MF', 'FEATURE_HZ_SW_VEIL_B', 'Swarm Veil (closed)', 'feature (stage 5, on the Sun)', '', '', 'set by Python on TERRAIN_SUN plots only', 'as VEIL_A, darker', 'stage looks', '', 'model', 'planned'),
    ('MF', 'FEATURE_HZ_SW_CUT_A', 'Mass Quarry', 'feature (a quarry as built)', MD, 171, 'placed by BUILD_HZ_SW_OPEN_QUARRY',
     'yields 0 (so that no worker automation values it), no bNoImprovement (a solar array may share the plot), no bNoCity, iPopDestroys 0, bNukeImmune 1, TerrainBooleans TERRAIN_MERCURY + TERRAIN_ASTEROID_SURFACE, map categories SOLAR_SYSTEM + JOVIAN; 2 varieties',
     'mass %d a turn' % C['QUARRY_RATE'][0], 'mass driver studies of the 1970s', 'model + button', 'planned'),
    ('MF', 'FEATURE_HZ_SW_CUT_B', 'Deep Quarry', 'feature (quarry stage 2)', '', '', 'set by Python %d turns x speed after opening' % C['QUARRY_TURNS'][0], 'as CUT_A', 'mass %d a turn' % C['QUARRY_RATE'][1], '', 'model', 'planned'),
    ('MF', 'FEATURE_HZ_SW_CUT_C', 'Hollowed Crust', 'feature (quarry stage 3)', '', '', 'set by Python %d turns x speed after opening' % C['QUARRY_TURNS'][1], 'as CUT_A', 'mass %d a turn' % C['QUARRY_RATE'][2], 'the disassembly of Mercury (thought experiment, 2013)', 'model', 'planned'),
]
for u in ('UNIT_HZ_SWARM_RIGGER', 'UNIT_HZ_ORBITAL_ASSEMBLY_SWARM', 'UNIT_HZ_BELT_PROSPECTOR'):
    items.append(('MF', u, '(live unit)', 'sparse merge entry in zDepend_Horizons_MF_CIV4UnitInfos.xml', '', '', '',
                  'adds BUILD_HZ_SW_OPEN_QUARRY to the unit\'s Builds (lists are united); restates FormationType FORMATION_TYPE_DEFAULT and whatever tools\\rehome_model.py LOST names for the unit (model: zDepend_Horizons_KS_CIV4UnitInfos.xml)',
                  '', '', 'none', 'planned'))
items += [
    ('MF', 'CONCEPT_HZ_SW_SWARM', 'The Swarm around the Sun', 'encyclopedia page (CIV4NewConceptInfos) + 6 hints', '', '', '', 'how fields, mass, the beam and the keystone work; model Horizons_KX', '', '', 'none', 'planned'),
    ('DY', 'BUILDING_HZ_SW_KEYSTONE', 'Swarm Keystone', 'marker building = the victory gate', '', '',
     'given by Python to the capital of the player who holds the leading share (at least %(KEYSTONE_FLOOR)d percent of the places) when the world\'s swarm reaches stage 5; kept there' % C,
     'iCost -1, no PrereqTech, bNeverCapture 1, VictoryThresholds VICTORY_DYSON_SWARM 1 (CvGame::testVictory 7499-7510 asks every building\'s threshold: the win needs the Coordinator AND this); +2 happiness in every city',
     'keystone rule; destiny station 2', 'N. Kardashev 1964: a civilization that uses the whole output of its star', 'button', 'planned'),
    ('DY', 'BUILDING_DYSON_SWARM_COORDINATOR', '(live building)', 'sparse merge entry: Type + iCost', 'TECH_KARDASHEV_ASCENSION', 188, '',
     'iCost %(COORDINATOR_OLD)d -> %(COORDINATOR_ICOST)d (it has none of the four tags a sparse building merge loses; nothing else is restated)' % C, '', '', 'none', 'planned'),
    ('DY', 'TECH_KARDASHEV_ASCENSION', '(live technology)', 'sparse merge entry: Type + iCost', '', 188, '',
     'iCost %(CAPSTONE_OLD)d -> %(CAPSTONE_ICOST)d in Horizons_DY_CIV4TechInfos.xml (CvTechInfo::copyNonDefaults, CvInfos.cpp 1577-1752, keeps every other tag of the live entry; prerequisites are united)' % C, '', '', 'none', 'planned'),
    ('ST', 'BUILDING_HZ_SW_FIRST_FIELD', 'First Collector Field', 'marker (story gate, destiny station 1)', '', '', 'given with the player\'s first field', 'iCost -1, bNeverCapture 1, +50 culture in the capital', 'keep step', '', 'button', 'planned'),
]
STAGE_NAMES = ('', 'Glitter', 'Arcs', 'Rings', 'The Veil', 'The Swarm Entire')
for s in range(1, 6):
    items.append(('ST', 'BUILDING_HZ_SW_STAGE_%d' % s, 'The Sun\'s Swarm: %s' % STAGE_NAMES[s], 'marker (story gate)', '', '',
                  'given to every living player who knows Swarm Orchestration when the world\'s swarm reaches stage %d (%s)' % (s, 'the first field' if s == 1 else '%d percent of the places' % C['STAGE_PCT'][s]),
                  'iCost -1, bNeverCapture 1, no effect (the stage\'s effect is the beam multiplier %d percent, in Python)' % C['STAGE_MULT'][s], 'stage step', '', 'shared button', 'planned'))
for v in BITS_R:
    pct = v // 4 * C['RESEARCH_PCT_PER_4']
    items.append(('ST', 'BUILDING_HZ_SW_BEAM_R_B%d' % v, 'Research Beam (%d)' % v, 'beam marker, capital', '', '', 'binary digit %d of the research beam\'s points' % v,
                  'iCost -1, bNeverCapture 1, CommerceChanges research +%d%s' % (v * C['RESEARCH_FLAT'], (', GlobalCommerceModifiers research +%d percent' % pct) if pct else ''), 'beam markers', '', 'shared button', 'planned'))
for v in BITS_I:
    items.append(('ST', 'BUILDING_HZ_SW_BEAM_I_B%d' % v, 'Industry Beam (%d)' % v, 'beam marker, capital', '', '', 'binary digit %d of the industry beam\'s units (1 unit = %d points)' % (v, C['INDUSTRY_UNIT']),
                  'iCost -1, bNeverCapture 1, FreeBuilding BUILDING_HZ_SW_RECTENNA_B%d (CvPlayer::changeFreeBuildingCount 13650: into every city where the building is valid, new cities too, withdrawn with the marker)' % v, 'beam markers', '', 'shared button', 'planned'))
    items.append(('ST', 'BUILDING_HZ_SW_RECTENNA_B%d' % v, 'Beam Receiver (%d)' % v, 'effect building, every space city', '', '', 'free from BEAM_I_B%d; map categories %s, so no Earth city gets it (CvCity::setFreeBuilding 14781 asks isValidBuildingLocation)' % (v, SPACE_CATS),
                  'iCost -1, YieldChanges production +%d, YieldModifiers production +%d percent' % (v * C['INDUSTRY_FLAT'], v * C['INDUSTRY_PCT']), '', 'microwave power sent 1.5 km to a rectenna at Goldstone, 1975', 'shared button', 'planned'))
for v in BITS_M:
    items.append(('ST', 'BUILDING_HZ_SW_BEAM_M_B%d' % v, 'Mirror Beam (%d)' % v, 'beam marker, capital', '', '', 'binary digit %d of the mirror beam\'s units (1 unit = %d points)' % (v, C['MIRROR_UNIT']),
                  'iCost -1, bNeverCapture 1, no XML effect: round 12 reads it as the condition of a bonus row (+%d percent on M1 M2 V1 V2)' % (v * C['MIRROR_PCT']), 'mirror hook', 'space mirrors: Oberth 1923; Znamya 2, 1993', 'shared button', 'planned'))
items += [
    ('ST', 'BUILDING_HZ_SW_FEED_LEDGER', 'Feedstock on Hand', 'gate marker, capital', '', '', 'held while the player\'s mass covers one more Collector Cohort and a place is open for it',
     'iCost -1, bNeverCapture 1, FreeBuilding BUILDING_HZ_SW_FEEDSTOCK', 'mass ledger', '', 'shared button', 'planned'),
    ('ST', 'BUILDING_HZ_SW_FEEDSTOCK', 'Collector Feedstock', 'effect building, every space city', '', '', 'free from FEED_LEDGER; map categories as the Beam Receiver',
     'iCost -1, no effect; the Collector Cohort lists it in PrereqAndBuildings (CvCity::isPlotTrainable 1977-1990), so its hover text names what is missing', '', '', 'shared button', 'planned'),
]

# ------------------------------------------------------------------------------------------------ events
EH = ['batch', 'trigger', 'name', 'scope', 'xml_gate', 'python_rule', 'gives', 'anchor', 'fact_checked', 'status']
A = 'author fetches and checks before the text is written'
events = [
    ('SF', 'EVENTTRIGGER_HZ_SW_BERTHS', 'The Survey of the Stations', 'player', 'PrereqOrTechs TECH_HZ_SWARM_ORCHESTRATION', 'hzSunwardStory: the places are seeded', 'research (free) / or gold for a larger sum',
     'a statite hovers on light pressure where no orbit exists: R. L. Forward, US patent 5,183,225 (1993); the geostationary arc is shared out in slots by the ITU', 'census C6 (statite) + ' + A, 'planned'),
    ('SF', 'EVENTTRIGGER_HZ_SW_FIRST_FIELD', 'The First Field', 'player, capital', 'BuildingsRequired BUILDING_HZ_SW_FIRST_FIELD', 'none (the gate is exact)', 'culture (free) / or research',
     'IKAROS (JAXA, 2010): the first sail to fly on sunlight between the planets, with thin-film solar cells in its membrane', 'census C6 + ' + A, 'planned'),
    ('SF', 'EVENTTRIGGER_HZ_SW_TENTH_FIELD', 'Close to the Fire', 'player', 'BuildingsRequired BUILDING_HZ_SW_FIRST_FIELD', 'hzSunwardStory: own fields >= 10', 'a great engineer point source / or production in the capital',
     'Parker Solar Probe passed 6.1 million km above the Sun\'s surface on 24 December 2024 behind an 11.4 cm carbon heat shield', A, 'planned'),
    ('SF', 'EVENTTRIGGER_HZ_SW_FIRST_CUT', 'The First Cut', 'player', 'PrereqOrTechs TECH_HZ_MERCURY_DISASSEMBLY', 'hzSunwardStory: own quarries >= 1', 'production in the capital (free) / or research',
     'MESSENGER orbited Mercury from March 2011 to April 2015 and mapped the whole surface; Caloris Planitia is 1,550 km across', 'census C6 (Caloris) + ' + A, 'planned'),
    ('SF', 'EVENTTRIGGER_HZ_SW_MASS_DRIVER', 'The Driver Sings', 'player', 'PrereqOrTechs TECH_HZ_MERCURY_DISASSEMBLY', 'hzSunwardStory: an own quarry is at stage 2', 'gold (free) / or mass for one field',
     'Mass Driver 1 (G. K. O\'Neill and H. Kolm, MIT, 1976-77) threw its bucket at 33 g along two metres of track', A, 'planned'),
    ('SF', 'EVENTTRIGGER_HZ_SW_HOLLOW', 'The Worked World', 'player', 'PrereqOrTechs TECH_HZ_MERCURY_DISASSEMBLY', 'hzSunwardStory: an own quarry is at stage 3', 'culture (free) / or happiness for some turns',
     'the dismantling of Mercury into collectors by machines that build more machines: a thought experiment published in Acta Astronautica 89 (2013), doi 10.1016/j.actaastro.2013.04.002 (authors living: cite the paper, not the names)', 'census C6 (Crossref) + ' + A, 'planned'),
    ('SF', 'EVENTTRIGGER_HZ_SW_GLITTER', 'Glitter', 'player, capital', 'BuildingsRequired BUILDING_HZ_SW_STAGE_1', 'none', 'culture / or research',
     'F. J. Dyson, "Search for Artificial Stellar Sources of Infrared Radiation", Science 131 (1960): look for the waste heat of such a swarm near 10 microns', 'census C6', 'planned'),
    ('SF', 'EVENTTRIGGER_HZ_SW_ARCS', 'Arcs', 'player, capital', 'BuildingsRequired BUILDING_HZ_SW_STAGE_2', 'none', 'research / or gold',
     'sunlight presses on a perfect mirror at the Earth\'s distance with about 9 micronewtons on every square metre (2 x 1361 W/m2 / c)', 'arithmetic; the solar constant: ' + A, 'planned'),
    ('SF', 'EVENTTRIGGER_HZ_SW_RINGS', 'Rings', 'player, capital', 'BuildingsRequired BUILDING_HZ_SW_STAGE_3', 'none', 'culture / or production',
     'the Sun gives 3.828 x 10^26 W (IAU 2015); the Earth catches 1.74 x 10^17 W of it, one part in 2.2 billion', 'census C6', 'planned'),
    ('SF', 'EVENTTRIGGER_HZ_SW_VEIL', 'The Veil', 'player, capital', 'BuildingsRequired BUILDING_HZ_SW_STAGE_4', 'none', 'research / or culture',
     'searches of the IRAS and WISE infrared surveys have found no confirmed swarm around another star', A, 'planned'),
    ('SF', 'EVENTTRIGGER_HZ_SW_ENTIRE', 'The Dimmed Sun', 'player, capital', 'BuildingsRequired BUILDING_HZ_SW_STAGE_5', 'none', 'a golden age is NOT given here (the Epilogue gives it); culture / or research',
     'KIC 8462852 dipped by up to 22 percent in the Kepler data (2015); the dimming is deeper in blue than in red light, the mark of dust (2018)', A, 'planned'),
    ('SF', 'EVENTTRIGGER_HZ_SW_KEYSTONE', 'The Keystone', 'player, capital', 'BuildingsRequired BUILDING_HZ_SW_KEYSTONE', 'none', 'happiness for some turns / or great people points',
     'N. S. Kardashev, "Transmission of Information by Extraterrestrial Civilizations", Soviet Astronomy 8 (1964): the second type uses the output of its star, about 4 x 10^26 W', 'census C6 + ' + A, 'planned'),
    ('SF', 'EVENTTRIGGER_HZ_SW_DIAL', 'The Dial', 'player', 'BuildingsRequired BUILDING_HZ_SW_FIRST_FIELD', 'hzSunwardStory: the split was changed at least once and the beam has 8 points', 'research / or production',
     '34 kilowatts were sent 1.5 km by microwave to a rectenna at Goldstone in 1975 (JPL)', A, 'planned'),
    ('SF', 'EVENTTRIGGER_HZ_SW_SAILS', 'Sails in the Beam', 'player', 'BuildingsRequired BUILDING_HZ_SW_FIRST_FIELD', 'hzSunwardStory: the beam has taken at least one turn off an own flight', 'culture / or research',
     'R. L. Forward, "Roundtrip Interstellar Travel Using Laser-Pushed Lightsails", Journal of Spacecraft and Rockets 21 (1984)', A, 'planned'),
    ('SF', 'EVENTTRIGGER_HZ_SW_MIRRORS', 'Mirrors over Mars', 'player', 'BuildingsRequired BUILDING_HZ_SW_BEAM_M_B1', 'hzSunwardStory: round 12\'s stage M1 or M2 is running', 'culture / or food in the capital',
     'Znamya 2 (4 February 1993): a 20 m mirror unfurled from a Progress craft swept a spot of light about 5 km wide across Europe; the idea is Oberth\'s (1923)', 'census C6 (Oberth) + ' + A, 'planned'),
    ('SF', 'EVENTTRIGGER_HZ_SW_SHADE', 'A Shade for Venus', 'player', 'BuildingsRequired BUILDING_HZ_SW_BEAM_M_B1', 'hzSunwardStory: round 12\'s stage V1 or V2 is running', 'research / or culture',
     'P. Birch, "Terraforming Venus Quickly", Journal of the British Interplanetary Society 44 (1991): a shade at the Sun-Venus L1 point', A, 'planned'),
    ('SF', 'EVENTTRIGGER_HZ_SW_RIVAL', 'A Rival Field', 'player', 'PrereqOrTechs TECH_HZ_SWARM_ORCHESTRATION', 'hzSunwardStory: a civilization this player has met holds a field and this player holds one too', 'espionage against them / or gold',
     'the Outer Space Treaty (1967), Article II: outer space is not subject to national appropriation; eight equatorial states claimed the arc above them at Bogota in 1976', A, 'planned'),
    ('SF', 'EVENTTRIGGER_HZ_SW_CROWDED', 'The Crowded Sun', 'player', 'BuildingsRequired BUILDING_HZ_SW_STAGE_3', 'hzSunwardStory: other civilizations together hold at least a fifth of the places', 'research / or production',
     'on 10 February 2009 a working and a dead satellite met at 11.7 km/s, 790 km above Siberia: the first collision of two whole satellites', A, 'planned'),
]

# ------------------------------------------------------------------------------------------------ models
MH = ['batch', 'piece', 'for', 'files', 'tris_each', 'material', 'size', 'notes']
models = [
    ('MF', 'hz_sw_berth', 'FEATURE_HZ_SW_BERTH', 1, 12, 'cutout_nb, emissive 0.5', '6 small lights on a 60-unit circle, z 2-6', 'faint on purpose: it marks, it must not read as a field'),
    ('MF', 'hz_sw_films_new', 'FEATURE_HZ_SW_FILMS_NEW', 1, 24, 'cutout_nb, emissive 0.7', 'a tight cluster of 12 films, 60 units across', 'no bearing: also the lasting look of a field beside a city'),
    ('MF', 'hz_sw_films_a_o0..o7', 'FEATURE_HZ_SW_FILMS_A, varieties 0-7', 8, 20, 'cutout_nb, silver / gold faces, emissive 0.7', '10 films of 25-35 units scattered along the tangent', 'ONE piece built facing east, the other seven are rotations by 45 degrees written by the script'),
    ('MF', 'hz_sw_films_b_o0..o7', 'FEATURE_HZ_SW_FILMS_B, varieties 0-7', 8, 56, 'as A', '28 films in two arcs bowed round the Sun, plot-wide', 'arcs of neighbouring plots must meet: ends at the plot edge at mid height'),
    ('MF', 'hz_sw_films_c_o0..o7', 'FEATURE_HZ_SW_FILMS_C, varieties 0-7', 8, 110, 'as A, plus one small blended glow', '5 rows of films, plot-wide', 'the probe\'s band, brighter and larger (LOOK_R16 recommendation i)'),
    ('MF', 'hz_sw_veil_a_v0..v2', 'FEATURE_HZ_SW_VEIL_A, varieties 0-2', 3, 72, 'blend (translucent, proven on the Sun at every zoom: picture E1)', 'dark hex lattice sheet over one plot, z 4, tileable', 'opacity about 0.35; variety = plot index mod 3'),
    ('MF', 'hz_sw_veil_b_v0..v2', 'FEATURE_HZ_SW_VEIL_B, varieties 0-2', 3, 72, 'blend', 'as A', 'opacity about 0.7, gold glints at the lattice nodes'),
    ('MF', 'hz_sw_cut_a_v0..v1', 'FEATURE_HZ_SW_CUT_A, varieties 0-1', 2, 80, 'cutout_nb or opaque, dark', 'low terraces and one rail, under 12 units high', 'no straight-edged slab on Mercury\'s bright ground (LOOK_R16 iii)'),
    ('MF', 'hz_sw_cut_b_v0..v1', 'FEATURE_HZ_SW_CUT_B, varieties 0-1', 2, 120, 'as CUT_A', 'a stepped pit, two rails', ''),
    ('MF', 'hz_sw_cut_c_v0..v1', 'FEATURE_HZ_SW_CUT_C, varieties 0-1', 2, 160, 'as CUT_A', 'the pit broken through to a dark hollow, spoil fans', ''),
    ('MF', '(optional) hz_sw_great_ring', 'not a game item', 1, 240, 'cutout_nb', 'one ring of radius 4.2 plots', 'NOT PLANNED: decision 8.4 allows it as polish for the close view; no stage depends on it; only if usage is left after the picture run'),
]

# ------------------------------------------------------------------------------------------------ techs (none new)
TH = ['type', 'name', 'col_live', 'role', 'change', 'why']
techs = [
    ('TECH_HZ_MERCURY_DISASSEMBLY', 'Mercury Disassembly', 171, 'gate: Open a Mass Quarry; the pulse starts here', 'none', 'the live technology is the subject by name'),
    ('TECH_HZ_SWARM_ORCHESTRATION', 'Swarm Orchestration', 177, 'gate: Collector Cohort, Lay a Collector Field, the berths, the beam, rivals', 'none', 'round 8 put the Swarm Rigger here; fields are what it orchestrates'),
    ('TECH_HZ_STATITES', 'Statites', 176, 'required by Swarm Orchestration (AND): nothing new hangs on it', 'none', ''),
    ('TECH_HZ_INTERPLANETARY_POWER_BEAMING', 'Interplanetary Power Beaming', 176, 'named in the texts of the beam; no gate', 'none', 'a gate per use would be a second lock on a dial the fields already limit'),
    ('TECH_KARDASHEV_ASCENSION', 'Kardashev Ascension', 188, 'the capstone', 'iCost %(CAPSTONE_OLD)d -> %(CAPSTONE_ICOST)d by a sparse merge entry of batch DY' % C, 'decision 7.1'),
]

# ------------------------------------------------------------------------------------------------ batches
BH = ['code', 'group', 'title', 'status', 'holds', 'model', 'agents', 'pictures']
batches = [
    ('SW', 'python', 'the swarm', 'planned', 'HzSunward.py + HzSunwardData.py (Contrib): finding the Sun, the berths, the two ledgers, stages and looks, mass and the feedstock gate, the beam and its markers, the sail and mirror hooks, rivals, the keystone, the Epilogue and destiny hooks, story rules, Book facts; ONE pulse trigger + event (XML); the fenced blocks for CvRandomEventInterface.py and init.xml',
     'HzVoyages.py + batch LV (round 15: record, pulse, keep, rivals, hooks); HzWorldwright._solConvert (feature budget)', '1 author, 1 reviewer', 'none'),
    ('SU', 'python', 'the Swarm tab', 'planned', 'HzSunwardScreen.py: tab 4 of the History screen (chart of the Sun, shares, stage and forecast, mass, the dial)', 'HzVoyagesScreen.py (round 15) and its patches 15.1 / 15.2', 'the SW author in a second turn', 'none (the chart is drawn by code)'),
    ('ST', 'xml generated', 'markers', 'planned', '%d marker and effect buildings from one script: research 8, industry 6 + 6 receivers, mirrors 5, feedstock 2, first field 1, stages 5; their texts' % (8 + 6 + 6 + 5 + 2 + 1 + 5),
     'batch LK (round 15: generated markers)', 'the tools agent', '6 shared buttons'),
    ('MF', 'xml + art', 'fields and mass', 'planned', '1 unit, 2 builds, 2 placeholder improvements, 10 features + art defines, 3 unit merge entries, 1 encyclopedia page + 6 hints, texts; the 38 small model files (10 built pieces, the rest rotations and offsets written by one script)',
     'batch KS (round 12: FeatureChange builds, placeholder improvements, Python-set stage features, unit merge entries); LOOK_R16 probe scripts for the models', '1 XML author, 1 modeller, the shared reviewer', '6 buttons'),
    ('DY', 'xml', 'victory and pace', 'planned', 'the Swarm Keystone (victory threshold); two sparse merge entries: Coordinator iCost, capstone technology iCost', 'round 8\'s destiny markers; E10 of ENGINE_SWARM.md', 'the MF author', '1 button'),
    ('SF', 'events', 'stories', 'planned', '%d events (events_r16.tsv)' % len(events), 'batch LS / LP (round 15)', '1 author, the shared reviewer', '6 event pictures (shared)'),
    ('SP', 'pictures', 'pictures', 'planned', 'every button and event picture named above', 'batch LI (round 15)', '1 painter', 'about 19 buttons, 6 event pictures'),
]

# ------------------------------------------------------------------------------------------------ constants + road
consts = [(k, repr(v)) for k, v in C.items()]


def road(speed, places=104, quarries0=6, quarries1=10, cities=5, hammers=7500, bpt=(3.25e6, 5e6), cols_bk=383380860):
    """Turn-by-turn sketch of a strong late empire, alone at the Sun. T = 0 when Swarm Orchestration is known; the
    quarries were opened after Mercury Disassembly and are at stage 3; the stock is full."""
    sp = speed / 100.0
    mpf = C['MASS_PER_FIELD'] * sp
    mass = mpf * C['MASS_CAP_FIELDS']
    cap = mass
    ucost = C['COHORT_COST'] * sp
    prod = 0.0
    fields = 0
    t = 0
    marks = {}
    thr = [max(1, math.ceil(places * p / 100.0)) for p in C['STAGE_PCT']]
    thr[1] = 1
    while fields < places and t < 5000:
        t += 1
        q = quarries0 if t < 10 * sp else quarries1
        mass = min(cap, mass + q * C['QUARRY_RATE'][2])
        prod += cities * hammers
        while prod >= ucost and mass >= mpf and fields < places:
            prod -= ucost
            mass -= mpf
            fields += 1
            for s in range(1, 6):
                if fields >= thr[s] and s not in marks:
                    marks[s] = t + math.ceil(C['FIELD_TIME'] * sp * 1.4 / C['COHORT_WORK'])
        prod = min(prod, ucost * cities)
    out = [('stage %d (%d fields)' % (s, thr[s]), marks.get(s)) for s in range(1, 6)]
    # research: all 84 technologies of columns 176-186 (census C2b) at the two rates, then the capstone with the beam on research
    res = []
    for b in bpt:
        tech_turns = cols_bk * sp / b
        beam = 1.20
        cap_turns = C['CAPSTONE_ICOST'] * 30 * sp / (b * beam)
        coord = C['COORDINATOR_ICOST'] * sp / 10000.0
        coord_beam = C['COORDINATOR_ICOST'] * sp / (10000.0 * 1.39 + 39 * C['INDUSTRY_FLAT'])
        res.append((b, tech_turns, cap_turns, coord, coord_beam))
    return out, res


road_rows = []
for name, sp in SPEEDS:
    out, res = road(sp)
    for label, t in out:
        road_rows.append((name, label, t, 'mass-limited: 6 quarries at stage 3 for 10 x speed turns, then 10; 5 space cities at 7,500 hammers; stock full at T = 0'))
    for b, tt, ct, co, cb in res:
        road_rows.append((name, 'the 84 technologies of columns 176-186 at %.2f M research a turn' % (b / 1e6), round(tt), 'census C2b: 383 M at Normal; UNVERIFIED rate (census C2c)'))
        road_rows.append((name, 'the capstone (iCost %d) at %.2f M + the beam on research (+20 percent)' % (C['CAPSTONE_ICOST'], b / 1e6), round(ct, 1), 'iCost x 30 x speed'))
    road_rows.append((name, 'the Coordinator (iCost %d) at 10,000 hammers / with the industry beam full' % C['COORDINATOR_ICOST'], '%d / %d' % (round(res[0][3]), round(res[0][4])), 'iCost x speed'))

w(os.path.join(PLAN, 'items_r16.tsv'), IH, items)
w(os.path.join(PLAN, 'events_r16.tsv'), EH, events)
w(os.path.join(PLAN, 'models_r16.tsv'), MH, models)
w(os.path.join(PLAN, 'techs_r16.tsv'), TH, techs)
w(os.path.join(PLAN, 'constants_r16.tsv'), ['name', 'value'], consts)
w(os.path.join(PLAN, 'road_r16.tsv'), ['speed', 'step', 'turn_or_turns', 'assumption'], road_rows)
w(os.path.join(R16, 'BATCHES_R16.tsv'), BH, batches)
n_nif = sum(m[3] for m in models if not m[1].startswith('(optional)'))
print('items %d, markers/effects %d, events %d, model files %d' % (len(items), sum(1 for i in items if i[0] in ('ST',)) + 1, len(events), n_nif))
for r in road_rows:
    print(' | '.join(str(x) for x in r[:3]))
