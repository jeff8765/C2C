# -*- coding: ascii -*-
"""Generator for Horizons batch FT (round 17 "Mosaic", Atomic I = live columns 100-109): 28 buildings on the 22 thin
technologies of plan rows FT (content/r17/research/thin_techs_r17.tsv).

    python -B gen_ft.py

ONE table (ITEMS + TXT below) holds every name, number and text. It writes (through wlib_r17.py):
  Modules/Horizons/Horizons_FT_CIV4BuildingInfos.xml, Modules/Horizons/Horizons_FT_CIV4ArtDefines_Building.xml,
  XML/GameText/Modules/Horizons/Horizons_FT_CIV4GameText.xml, _work/art_FT.tsv, _work/table_ft.md
Edit here and re-run; never hand-edit the generated files.  Notes and sources: _work/notes_FT.md.
"""
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wlib_r17 as W  # noqa: E402

BATCH, TITLE = 'FT', 'Atomic I'
ROOT = os.path.dirname(HERE)
POWER = True

# ====================================================================================== THE TABLE
# key, name, tech, kind REG|NW|WW, adv, flav [(FLAVOR, n)]
# effects: yields (food, production, commerce)  ymod: percent  commerce (gold, research, culture, espionage)  cmod: percent
#          ints [(tag, value)]  specs [(SPECIALIST, n)]  gp (unit, points)  props [(PROPERTY, per turn)]
#          ucxp / dxp / dprod / ucprod / heal: unit-combat or domain lists  bonus_ymod [(BONUS, (f, p, c))]
# gates:   water (coast)  river  prereq_power  terrain [TERRAIN]  orbld [BUILDING ...] (construction only)
# icon / splash: one-line art brief (what it LOOKS like);  effect: one line for the notes
ITEMS = []


def I(**k):
    ITEMS.append(k)


# ---------------------------------------------------------------- Atomic Lifestyle (col 100, need 2)
I(key='HZ_UNITE_D_HABITATION', name="Unite d'Habitation", tech='TECH_ATOMIC_LIFESTYLE', kind='WW', adv='ADVISOR_GROWTH',
  flav=[('GROWTH', 6), ('CULTURE', 5)],
  ints=[('iHappiness', 3), ('iHealth', 2)], commerce=(6, 0, 8, 0), gp=('UNIT_ARTIST', 2),
  props=[('EDUCATION', 5), ('TOURISM', 4)],
  effect='a vertical neighbourhood on pilotis: +3 happy, +2 health, gold 6, culture 8, Great Artist 2, a little '
         'education (the roof-top school) and tourism',
  icon='A long concrete slab block raised on massive tapering pillars, its facade a grid of deep balconies painted in '
       'primary colours.',
  splash='A huge raw-concrete apartment block on sculpted pillars above a park, colourful loggias in rows, a roof terrace '
         'with a funnel-like ventilation stack and a running track, Mediterranean light.')
I(key='HZ_HOLIDAY_CAMP', name='Holiday Camp', tech='TECH_ATOMIC_LIFESTYLE', kind='REG', adv='ADVISOR_GROWTH',
  flav=[('GROWTH', 3), ('GOLD', 3)],
  ints=[('iHappiness', 1), ('iHealth', 1)], commerce=(3, 0, 1, 0),
  effect='+1 happy, +1 health (sea air and the pool), gold 3, culture 1',
  icon='Rows of small painted chalets around a swimming pool with a diving board and a striped flag on a pole.')

# ---------------------------------------------------------------- Propaganda (col 101, need 2)
I(key='HZ_MINISTRY_OF_INFORMATION', name='Ministry of Information', tech='TECH_PROPAGANDA', kind='NW',
  adv='ADVISOR_CULTURE', flav=[('ESPIONAGE', 6), ('CULTURE', 4)],
  ints=[('iWarWearinessModifier', -25), ('iEspionageDefense', 25), ('iHappiness', 1)],
  commerce=(0, 0, 8, 8), cmod=(0, 0, 0, 25), specs=[('SPECIALIST_SPY', 1)],
  effect='the wartime information ministry: culture 8, espionage 8 +25 percent, -25 percent war weariness here, +1 '
         'happy, espionage defence, a Spy slot',
  icon='A tall pale stone tower of stepped blocks with a flagpole on top, seen from below against a grey sky.',
  splash='A stepped pale Portland-stone tower over Bloomsbury in wartime, sandbags at the doors, typists and censors at '
         'long desks inside lit windows, propaganda posters drying on a line, barrage balloons in a grey sky.')
I(key='HZ_SHORTWAVE_BROADCASTING_STATION', name='Shortwave Broadcasting Station', tech='TECH_PROPAGANDA', kind='REG',
  adv='ADVISOR_CULTURE', flav=[('CULTURE', 4), ('ESPIONAGE', 2)], prereq_power=POWER,
  ints=[('iHappiness', 1)], commerce=(0, 0, 3, 3),
  effect='culture 3, espionage 3, +1 happy; needs power',
  icon='A row of tall lattice masts carrying curtain antennas of wire strung between them over a low transmitter hall.')

# ---------------------------------------------------------------- Trench Warfare (col 101)
I(key='HZ_CASUALTY_CLEARING_STATION', name='Casualty Clearing Station', tech='TECH_TRENCH_WARFARE', kind='REG',
  adv='ADVISOR_GROWTH', flav=[('GROWTH', 3), ('MILITARY', 3)],
  ints=[('iHealth', 2), ('iHealRateChange', 15)], specs=[('SPECIALIST_DOCTOR', 1)],
  effect='+2 health, units heal faster here, a Doctor slot',
  icon='A cluster of canvas marquee tents with a red cross on white, stretchers and a field ambulance in front.')

# ---------------------------------------------------------------- Automatic Weapons (col 102)
I(key='HZ_MACHINE_GUN_TRAINING_CENTRE', name='Machine Gun Training Centre', tech='TECH_AUTOMATIC_WEAPONS', kind='REG',
  adv='ADVISOR_MILITARY', flav=[('MILITARY', 5), ('PRODUCTION', 2)],
  yields=(0, 3, 0), ucxp=[('UNITCOMBAT_GUN', 4)], specs=[('SPECIALIST_MILITARY_INSTRUCTOR', 1)],
  ints=[('iGreatGeneralRateModifier', 10)],
  effect='gun units trained here +4 experience, a Military Instructor slot, +3 hammers (the armourers), +10 percent '
         'Great General points',
  icon='A water-cooled machine gun on a tripod behind a low wall of sandbags, with targets on a bank behind it.')

# ---------------------------------------------------------------- Theory of Relativity (col 102)
I(key='HZ_EINSTEIN_TOWER', name='Einstein Tower', tech='TECH_THEORY_OF_RELATIVITY', kind='WW', adv='ADVISOR_SCIENCE',
  flav=[('SCIENCE', 7), ('CULTURE', 4)],
  commerce=(0, 15, 8, 0), cmod=(0, 10, 0, 0), specs=[('SPECIALIST_SCIENTIST', 2)], gp=('UNIT_SCIENTIST', 3),
  props=[('EDUCATION', 10), ('TOURISM', 5)],
  effect='solar tower built to test relativity: research 15 +10 percent, culture 8, 2 Scientists, Great Scientist 3, '
         'education, tourism',
  icon='A rounded, flowing white tower with a small observatory dome on top and deep-set curved windows.',
  splash='A smooth, sculpted pale tower like a ship\'s bridge rising among pine trees on a hill, a small dome on its top, '
         'curving windows and a low wing behind, soft morning light.')

# ---------------------------------------------------------------- Armored Vehicles (col 103)
I(key='HZ_TANK_PROVING_GROUND', name='Tank Proving Ground', tech='TECH_ARMORED_VEHICLES', kind='REG',
  adv='ADVISOR_MILITARY', flav=[('MILITARY', 5), ('PRODUCTION', 3)],
  yields=(0, 4, 0), ucxp=[('UNITCOMBAT_TRACKED', 3), ('UNITCOMBAT_WHEELED', 3)],
  ucprod=[('UNITCOMBAT_TRACKED', 15)],
  effect='+4 hammers (the test workshops), tracked units built 15 percent faster, tracked and wheeled units +3 '
         'experience',
  icon='An early tank climbing a steep earth ramp on a muddy test track marked with posts.')

# ---------------------------------------------------------------- Coast Guard (col 103)
I(key='HZ_INTERNATIONAL_ICE_PATROL', name='International Ice Patrol', tech='TECH_COAST_GUARD', kind='WW',
  adv='ADVISOR_ECONOMY', flav=[('GOLD', 6), ('SCIENCE', 3)], water=True,
  ints=[('iTradeRoutes', 2), ('iTradeRouteModifier', 25), ('iHappiness', 2)],
  commerce=(8, 12, 0, 0), dxp=[('DOMAIN_SEA', 4)], gp=('UNIT_GREAT_ADMIRAL', 2),
  effect='safe North Atlantic lanes: +2 trade routes, +25 percent trade yield, gold 8, research 12 (ice and current '
         'surveys), +2 happy, sea units +4 experience, Great Admiral 2; coast',
  icon='A white patrol cutter beside a towering iceberg on a dark sea.',
  splash='A white patrol cutter with a red stripe steaming past a tall jagged iceberg in grey North Atlantic fog, a '
         'patrol aircraft overhead and a liner far off on the horizon.')

# ---------------------------------------------------------------- Guerrilla Warfare (col 103, need 2)
I(key='HZ_CU_CHI_TUNNELS', name='Cu Chi Tunnels', tech='TECH_GUERRILLA_WARFARE', kind='WW', adv='ADVISOR_MILITARY',
  flav=[('MILITARY', 5), ('CULTURE', 4)],
  ints=[('iEspionageDefense', 30), ('iHappiness', 1)], commerce=(8, 0, 12, 3),
  ucxp=[('UNITCOMBAT_GUN', 4)], gp=('UNIT_GREAT_GENERAL', 2), props=[('TOURISM', 10)],
  effect='the tunnel network, now a memorial park: culture 12, gold 8 and tourism (visitors), espionage 3 and defence, gun '
         'units +4 experience, Great General 2, +1 happy',
  icon='A narrow square trapdoor opening in a forest floor, covered in leaves, a tunnel dropping into darkness below.',
  splash='Cut-away view of a forest floor in southern Vietnam: narrow tunnels and small chambers branch through red '
         'earth beneath tall rubber trees, a hidden trapdoor at the surface.')
I(key='HZ_UNDERGROUND_PRINTING_PRESS', name='Underground Printing Press', tech='TECH_GUERRILLA_WARFARE', kind='REG',
  adv='ADVISOR_CULTURE', flav=[('ESPIONAGE', 4), ('CULTURE', 3)],
  yields=(0, 1, 0), commerce=(0, 0, 2, 3), ints=[('iEspionageDefense', 10), ('iHappiness', 1)],
  effect='culture 2, espionage 3, +1 happy, espionage defence, +1 hammer',
  icon='A small hand-cranked press in a cellar lit by one bulb, sheets of leaflets hanging to dry on a string.')

# ---------------------------------------------------------------- Agrichemicals (col 104)
I(key='HZ_CROP_DUSTING_AIRSTRIP', name='Crop-Dusting Airstrip', tech='TECH_AGRICHEMICALS', kind='REG',
  adv='ADVISOR_GROWTH', flav=[('GROWTH', 5), ('PRODUCTION', 1)],
  yields=(2, 1, 0), ymod=(10, 0, 0), props=[('WATER_POLLUTION', 2)],
  effect='+2 food, +10 percent food, +1 hammer; a little water pollution',
  icon='A yellow biplane flying low over striped green fields, trailing a white cloud of spray.')

# ---------------------------------------------------------------- Amphibious Warfare (col 104)
I(key='HZ_LANDING_CRAFT_YARD', name='Landing Craft Yard', tech='TECH_AMPHIBIOUS_WARFARE', kind='REG',
  adv='ADVISOR_MILITARY', flav=[('PRODUCTION', 4), ('MILITARY', 3)], water=True,
  yields=(0, 4, 0), dprod=[('DOMAIN_SEA', 20)], dxp=[('DOMAIN_SEA', 2)],
  effect='+4 hammers, ships built 20 percent faster and +2 experience; coast',
  icon='A flat-bottomed landing boat with a lowered square bow ramp on a slipway beside a boat shed.')

# ---------------------------------------------------------------- Dieselpunk (col 104, need 2)
I(key='HZ_PIONEER_ZEPHYR', name='Pioneer Zephyr', tech='TECH_DIESELPUNK', kind='WW', adv='ADVISOR_ECONOMY',
  flav=[('GOLD', 5), ('PRODUCTION', 4)],
  ints=[('iTradeRoutes', 1), ('iTradeRouteModifier', 20), ('iHappiness', 2)], ymod=(0, 10, 0),
  commerce=(10, 0, 10, 0), gp=('UNIT_GREAT_ENGINEER', 2),
  effect='the streamlined diesel train: +1 trade route, +20 percent trade yield, +10 percent hammers, gold 10, culture 10, '
         '+2 happy, Great Engineer 2',
  icon='The rounded shining steel nose of a streamlined train with a fluted stainless skin, seen head-on.',
  splash='A gleaming fluted stainless-steel streamlined train racing across a flat prairie at dawn, its rounded nose '
         'catching the light, a dust plume and telegraph poles beside the track.')
I(key='HZ_DIESEL_ENGINE_WORKS', name='Diesel Engine Works', tech='TECH_DIESELPUNK', kind='REG', adv='ADVISOR_ECONOMY',
  flav=[('PRODUCTION', 6)],
  yields=(0, 5, 0), ymod=(0, 5, 0), ucprod=[('UNITCOMBAT_DIESEL_SHIPS', 20)], props=[('AIR_POLLUTION', 3)],
  effect='+5 hammers, +5 percent hammers, diesel ships built 20 percent faster; a little air pollution',
  icon='A huge black multi-cylinder diesel engine on a test bed in a tall factory hall, a crane hook above.')

# ---------------------------------------------------------------- Mechanized Warfare (col 104)
I(key='HZ_ARMOURED_CORPS_TRAINING_SCHOOL', name='Armoured Corps Training School', tech='TECH_MECHANIZED_WARFARE',
  kind='REG', adv='ADVISOR_MILITARY', flav=[('MILITARY', 5), ('SCIENCE', 1)],
  yields=(0, 1, 0), commerce=(0, 2, 0, 0), ucxp=[('UNITCOMBAT_TRACKED', 4)],
  specs=[('SPECIALIST_MILITARY_INSTRUCTOR', 1)], props=[('EDUCATION', 5)],
  effect='tracked units +4 experience, a Military Instructor slot, research 2 and education (the gunnery and driving '
         'schools), +1 hammer',
  icon='A brick barracks with a tank on a plinth before it and a black beret badge on the gate.')

# ---------------------------------------------------------------- Rocketry (col 104)
I(key='HZ_ROCKET_TRACKING_STATION', name='Rocket Tracking Station', tech='TECH_ROCKETRY', kind='REG',
  adv='ADVISOR_SCIENCE', flav=[('SCIENCE', 4), ('MILITARY', 2)],
  commerce=(0, 4, 0, 2), cmod=(0, 5, 0, 0), ints=[('iSpaceProductionModifier', 10)], ucprod=[('UNITCOMBAT_MISSILE', 10)],
  effect='research 4 +5 percent, espionage 2, +10 percent space production, missiles built 10 percent faster',
  icon='A tracking telescope on a heavy mount inside a small open-roofed hut in the desert, a rocket trail in the sky.')

# ---------------------------------------------------------------- Dada (col 105)
I(key='HZ_PHOTOMONTAGE_STUDIO', name='Photomontage Studio', tech='TECH_DADA', kind='REG', adv='ADVISOR_CULTURE',
  flav=[('CULTURE', 5)],
  commerce=(1, 0, 4, 0), ints=[('iHappiness', 1)], specs=[('SPECIALIST_ARTIST', 1)],
  effect='culture 4, gold 1, +1 happy, an Artist slot',
  icon='A collage of cut-out photographs, letters and a gear wheel pinned to a board, scissors and paste pot beside it.')

# ---------------------------------------------------------------- Physical Chemistry (col 105, need 2)
I(key='HZ_SOLVAY_CONFERENCE', name='Solvay Conference', tech='TECH_PHYSICAL_CHEMISTRY', kind='WW', adv='ADVISOR_SCIENCE',
  flav=[('SCIENCE', 8), ('GOLD', 2)],
  commerce=(6, 16, 0, 0), cmod=(0, 10, 0, 0), ints=[('iGreatPeopleRateModifier', 20)],
  specs=[('SPECIALIST_SCIENTIST', 1)], gp=('UNIT_SCIENTIST', 4), props=[('EDUCATION', 8)],
  effect='the invited councils of physics and chemistry: research 16 +10 percent, gold 6, +20 percent Great People, '
         'Great Scientist 4, a Scientist slot, education',
  icon='A long green-baize conference table with a blackboard of equations behind it.',
  splash='Two rows of scientists in dark suits posing on steps before a hotel window in Brussels, a blackboard and '
         'papers at their feet, sepia light.')
I(key='HZ_CATALYST_WORKS', name='Catalyst Works', tech='TECH_PHYSICAL_CHEMISTRY', kind='REG', adv='ADVISOR_ECONOMY',
  flav=[('PRODUCTION', 5), ('GOLD', 2)],
  yields=(0, 4, 0), commerce=(3, 0, 0, 0), ymod=(0, 5, 0), props=[('WATER_POLLUTION', 3)],
  effect='+4 hammers, +5 percent hammers, gold 3; a little water pollution',
  icon='Rows of steel reactor tubes packed with pellets in a chemical plant, pipes and a pressure gauge.')

# ---------------------------------------------------------------- Mass Spectrometry (col 106)
I(key='HZ_ISOTOPE_SEPARATION_PLANT', name='Isotope Separation Plant', tech='TECH_HZ_MASS_SPECTROMETRY', kind='REG',
  adv='ADVISOR_SCIENCE', flav=[('PRODUCTION', 4), ('SCIENCE', 3)], prereq_power=POWER,
  yields=(0, 4, 0), commerce=(0, 3, 0, 0), specs=[('SPECIALIST_ENGINEER', 1)],
  effect='+4 hammers, research 3, an Engineer slot; needs power',
  icon='A long oval racetrack of huge magnet coils with operators at control panels in a vast hall.')

# ---------------------------------------------------------------- Biological Warfare (col 107, need 2)
I(key='HZ_BIOLOGICAL_WEAPONS_CONVENTION', name='Biological Weapons Convention', tech='TECH_BIOLOGICAL_WARFARE',
  kind='WW', adv='ADVISOR_GROWTH', flav=[('GROWTH', 5), ('CULTURE', 3)],
  ints=[('iHealth', 2), ('iHappiness', 1)], commerce=(0, 6, 6, 0), gp=('UNIT_GREAT_STATESMAN', 3),
  specs=[('SPECIALIST_DOCTOR', 2)], props=[('DISEASE', -5)],
  effect='the treaty that banned a whole class of weapons: +2 health, +1 happy, less disease, research 6, culture 6, '
         '2 Doctors, Great Statesman 3',
  icon='A signed treaty document with ribbons and a seal beside a closed laboratory flask.',
  splash='Diplomats signing a treaty at a long table under chandeliers, flags of many nations behind them and a sealed '
         'laboratory flask on a pedestal in the foreground.')
I(key='HZ_DECONTAMINATION_STATION', name='Decontamination Station', tech='TECH_BIOLOGICAL_WARFARE', kind='REG',
  adv='ADVISOR_GROWTH', flav=[('GROWTH', 4)],
  props=[('DISEASE', -1), ('WATER_POLLUTION', -2)], specs=[('SPECIALIST_DOCTOR', 1)],
  effect='less disease and water pollution, a Doctor slot',
  icon='A low building with shower doors and a hose rack, workers in rubber suits and gas masks at the entrance.')

# ---------------------------------------------------------------- Surrealism (col 107)
I(key='HZ_CINE_CLUB', name='Cine-Club', tech='TECH_SURREALISM', kind='REG', adv='ADVISOR_CULTURE',
  flav=[('CULTURE', 5)], prereq_power=POWER,
  commerce=(1, 0, 5, 0), ints=[('iHappiness', 1)], props=[('EDUCATION', 5)],
  effect='culture 5, gold 1, +1 happy, a little education; needs power',
  icon='A small dark screening room with a beam of projector light over rows of folding seats and an eye on the screen.')

# ---------------------------------------------------------------- Advanced Aviation (col 108)
I(key='HZ_AIRCRAFT_OVERHAUL_DEPOT', name='Aircraft Overhaul Depot', tech='TECH_ADVANCED_AVIATION', kind='REG',
  adv='ADVISOR_MILITARY', flav=[('PRODUCTION', 4), ('MILITARY', 3)],
  yields=(0, 5, 0), dprod=[('DOMAIN_AIR', 15)], dxp=[('DOMAIN_AIR', 3)],
  effect='+5 hammers, aircraft built 15 percent faster and +3 experience',
  icon='A propeller plane with its engine cowling off, standing in a hangar on trestles, a mechanic on a ladder.')

# ---------------------------------------------------------------- Microwaves (col 108)
I(key='HZ_MICROWAVE_RELAY_STATION', name='Microwave Relay Station', tech='TECH_MICROWAVES', kind='REG',
  adv='ADVISOR_ECONOMY', flav=[('GOLD', 4), ('ESPIONAGE', 2)], prereq_power=POWER,
  commerce=(4, 0, 0, 2), ints=[('iTradeRoutes', 1), ('iTradeRouteModifier', 10)],
  effect='gold 4, espionage 2, +1 trade route, +10 percent trade yield; needs power',
  icon='A tall steel tower on a hill carrying horn-shaped dish antennas pointing in different directions.')

# ---------------------------------------------------------------- Jet Propulsion (col 109)
I(key='HZ_TURBINE_BLADE_FOUNDRY', name='Turbine Blade Foundry', tech='TECH_JET_PROPULSION', kind='REG',
  adv='ADVISOR_ECONOMY', flav=[('PRODUCTION', 6)],
  yields=(0, 6, 0), ymod=(0, 5, 0), dprod=[('DOMAIN_AIR', 10)], props=[('AIR_POLLUTION', 2)],
  effect='+6 hammers, +5 percent hammers, aircraft built 10 percent faster; a little air pollution',
  icon='A fan of curved shining metal turbine blades laid out on a bench, a glowing furnace behind.')

# ---------------------------------------------------------------- Semiconductors (col 109)
I(key='HZ_SILICON_REFINERY', name='Silicon Refinery', tech='TECH_SEMICONDUCTORS', kind='REG', adv='ADVISOR_SCIENCE',
  flav=[('PRODUCTION', 4), ('SCIENCE', 3)], prereq_power=POWER,
  yields=(0, 4, 0), commerce=(2, 2, 0, 0), cmod=(0, 5, 0, 0),
  effect='+4 hammers, gold 2, research 2 +5 percent; needs power',
  icon='A long grey silicon crystal rod clamped in a vertical furnace with a glowing ring of heat moving along it.')

# ====================================================================================== TEXTS (pedia, strategy)
TXT = {}
TXT['HZ_UNITE_D_HABITATION'] = (
    "Le Corbusier had worked on the idea since 1920: not a row of houses but a whole neighbourhood stacked in one block. "
    "The first and most famous Unite d'Habitation rose in the south of Marseille between 1947 and 1952. Its 337 flats of "
    "23 layouts fill twelve storeys raised on massive pilotis; most flats span two levels, and every third floor carries a "
    "wide internal corridor, a street in the sky. The block also holds shops, a hotel and a restaurant; its flat roof "
    "was laid out as a communal terrace with sculptural ventilation stacks, a running track, a paddling pool and a "
    "children's school. It was built in rough concrete because steel was short after the war, and it became a model "
    "for Brutalist housing across Europe. Unlike many of its imitators it is still popular with its residents, and in "
    "2016 it joined the UNESCO World Heritage List with sixteen other works of Le Corbusier.",
    "A whole neighbourhood in one block: happiness, health, gold, culture, Great Artist points and a little education "
    "and tourism.")
TXT['HZ_HOLIDAY_CAMP'] = (
    "A holiday camp keeps its guests inside its own grounds and entertains them from morning to night, with lodging in "
    "wooden chalets rather than tents and the shows and games included in the price. The idea grew up in Britain. "
    "Cunningham's camp on the Isle of Man, from 1894, still housed its campers in tents; Caister Camp in Norfolk opened "
    "in 1906, and in 1920 Potters Camp at Hemsby became the first built entirely of wooden huts with permanent main "
    "buildings. Harry Warner opened a camp on Hayling Island in 1931, and Billy Butlin, who had watched Warner's camp at "
    "Seaton being built, opened his first at Skegness in 1936, with staff in red blazers to run the entertainments. By the "
    "outbreak of the Second World War he had a second camp at Clacton-on-Sea.",
    "A seaside camp of chalets and entertainments: a little happiness, health, gold and culture.")
TXT['HZ_MINISTRY_OF_INFORMATION'] = (
    "In the First World War Britain's department of information became a ministry, led from early 1918 by the press "
    "owner Lord Beaverbrook; it lasted only into 1919. In the late 1930s planners feared that a "
    "new war would put a huge strain on civilians and that government propaganda would be needed to keep up morale, and "
    "on 4 September 1939, the day after Britain declared war, the Ministry of Information was formed. From Senate House "
    "of the University of London it handled censorship, the issue of official news, and publicity at home and "
    "abroad. Its first poster campaign misfired, its slogan criticised as class-bound; a later minister "
    "insisted that it stop lecturing the public, and its Home Intelligence division gathered reports on how people "
    "really felt. The ministry was dissolved in March 1946 and its remaining work passed to the Central Office of "
    "Information.",
    "A wartime information ministry: culture and espionage with an espionage bonus, espionage defence, less war "
    "weariness in its city, a little happiness and a Spy slot.")
TXT['HZ_SHORTWAVE_BROADCASTING_STATION'] = (
    "Radio on short waves can reach across oceans. Guglielmo Marconi pioneered shortwave for long-distance transmission "
    "in the early 1920s, and Germany began shortwave broadcasting from Nauen to the Americas and the Far East in 1926. On "
    "11 March 1927 the Dutch station PCJJ began international programmes in Dutch for the colonies and in German, Spanish "
    "and English for the rest of the world. Vatican Radio followed in February 1931, and the BBC Empire Service opened on "
    "19 December 1932 with transmissions aimed at Australia and New Zealand; Radio Moscow and many others joined them. "
    "International stations carried news, music and culture, but also propaganda and counter-propaganda, each country "
    "telling its own story to listeners beyond its borders.",
    "A station broadcasting abroad on short waves: culture, espionage and a little happiness. Needs power.")
TXT['HZ_CASUALTY_CLEARING_STATION'] = (
    "In the British Army and other Commonwealth forces a casualty clearing station was the medical unit behind the front "
    "line that received the wounded from the regimental aid posts of the fighting zone. It stood just beyond the range "
    "of the enemy's artillery and usually near a railway or other transport, so that men could be moved on quickly. Its "
    "surgeons treated what could be treated there and stabilised the rest before sending them back to a field hospital "
    "or a military hospital. The chain of aid post, clearing station and hospital moved each wounded man back by stages, "
    "and it carried the casualties of the trench fighting of the First World War. In 1970 the Royal Army Medical Corps "
    "renamed its casualty clearing stations field hospitals.",
    "A medical post behind the line: health, faster healing for units in the city and a Doctor slot.")
TXT['HZ_MACHINE_GUN_TRAINING_CENTRE'] = (
    "In October 1915 the British Army formed the Machine Gun Corps in response to the need for more effective use of "
    "machine guns on the Western Front. Its depot and training centre was set up at Belton Park near Grantham in "
    "Lincolnshire, with a base depot at Camiers in France; new machine gun companies were raised at Grantham and sent "
    "to the divisions, and in 1918 the companies of each division were joined into a machine gun battalion. A Heavy "
    "Branch of the corps took over the first tanks and in 1917 became the Tank Corps. Some 170,500 officers and men "
    "served in the Machine Gun Corps; 62,049 became casualties, 12,498 of them killed, and the corps was nicknamed the "
    "Suicide Club. It was disbanded in 1922.",
    "A school for machine gunners: experience for gun units, a Military Instructor slot, some hammers and Great General "
    "points.")
TXT['HZ_EINSTEIN_TOWER'] = (
    "The astronomer Erwin Finlay-Freundlich wanted a solar telescope with which to put Albert Einstein's theory of "
    "relativity to the test. The tower was conceived around 1917, built from 1919 to 1921 on the Telegraphenberg in "
    "Potsdam after a fund-raising drive, and went into service in 1924. Its architect, the young Erich Mendelsohn, made "
    "sketch after sketch for a building that would reflect the new physics; it was planned in concrete, but shortages "
    "and the difficult curves meant that much of it was built of brick and covered in stucco. A mirror on top sends "
    "sunlight down the tower to a spectrograph laboratory in the basement. Einstein, shown round, gave his verdict hours "
    "later in a single whispered word, organic. Badly damaged by bombing in the Second World War, it is a landmark of "
    "expressionist architecture and still a working solar observatory.",
    "The solar tower built to test relativity: research and a research bonus, culture, Scientist slots, Great Scientist "
    "points, education and tourism.")
TXT['HZ_TANK_PROVING_GROUND'] = (
    "The first tanks were secret machines, and the word tank was chosen in 1915 to hide what the British landships "
    "were. Every armoured vehicle since has had to be driven, climbed, fired and broken on purpose before soldiers would "
    "trust it, and armies built proving grounds for the work: test tracks of mud, sand, slopes and ditches, ranges for "
    "guns and armour, and workshops where vehicles are taken apart. The United States Army set up Aberdeen Proving Ground "
    "in Maryland on 20 October 1917, six months after it entered the First World War; it is the army's oldest active "
    "proving ground. In Britain the camps at Bovington and Lulworth in Dorset trained the tank crews of the Heavy Branch "
    "from 1916, and an armoured trials and development unit works there beside the Tank Museum today.",
    "Test tracks and workshops for armoured vehicles: hammers, faster production of tracked units and experience for "
    "tracked and wheeled units.")
TXT['HZ_INTERNATIONAL_ICE_PATROL'] = (
    "In April 1912 the liner Titanic struck an iceberg just south of the Grand Banks of Newfoundland "
    "and sank in less than three hours. The United States Navy sent the cruisers Chester and Birmingham to watch the ice for the rest of that "
    "season, and in 1913 the Revenue Cutter Service took over with the cutters Seneca and Miami. At the first "
    "International Conference on the Safety of Life at Sea, which met in London from 12 November 1913, the maritime "
    "powers agreed on an international service to observe the ice, destroy derelicts and patrol the shipping lanes, and "
    "the convention was signed on 30 January 1914. Funded by the nations whose ships cross the North Atlantic and run by "
    "the United States Coast Guard, the patrol added a ship for oceanographic work in 1931 and later aircraft. Every year "
    "on 15 April, the anniversary of the sinking, it lays a wreath where Titanic went down.",
    "The patrol that guards the Atlantic lanes from ice: extra and richer trade routes, gold, research, happiness, "
    "experience for ships and Great Admiral points. Needs a coast.")
TXT['HZ_CU_CHI_TUNNELS'] = (
    "Under the Cu Chi district of Ho Chi Minh City, the former Saigon, lies part of a network of tunnels that runs under "
    "much of Vietnam. During the Vietnam War the Viet Cong used them as hiding places in battle and as routes for "
    "messages and supplies, with hospitals, caches of food and weapons and living quarters underground, ventilation "
    "shafts against smoke and gas, and booby traps for intruders. American and allied forces tried for years to clear "
    "the area: Operation Crimp began on 7 January 1966 with heavy bombing, and volunteers known as tunnel rats went in "
    "alone with a handgun, a knife, a torch and a piece of string. After reunification the government of Vietnam "
    "preserved some 121 kilometres of the tunnels as a war memorial park with two sites, Ben Dinh and Ben Duoc, where "
    "visitors may crawl through the safer sections and see displays of the traps.",
    "The tunnel network, now a memorial park: culture, gold and tourism, espionage and its defence, experience for gun units, "
    "Great General points and a little happiness.")
TXT['HZ_UNDERGROUND_PRINTING_PRESS'] = (
    "Wherever printing was forbidden, someone printed anyway. From the middle of the nineteenth century underground "
    "presses circulated the papers of banned Marxist parties in many countries, and in German-occupied Europe during "
    "the Second World War clandestine presses worked with the Resistance. The French resistance printed over two million "
    "newspapers a month; its leading titles, Combat, Liberation, Defense de la France and Le Franc-Tireur, each spoke for "
    "a separate network, and funds sent from London were shared out among them by Jean Moulin. Under communist rule the "
    "same work went on in the Soviet Union and Poland, where such publishing was called samizdat and bibula. A hidden "
    "press needed paper, ink, a safe room and couriers, and every one of them was a danger to those who kept it.",
    "A clandestine press: culture, espionage, a little happiness, espionage defence and a hammer.")
TXT['HZ_CROP_DUSTING_AIRSTRIP'] = (
    "On 3 August 1921 an army aeroplane, modified at McCook Field, the Signal Corps research station at Dayton, Ohio, "
    "flew over a catalpa grove near Troy, Ohio, and dusted it with lead arsenate against the caterpillars of the catalpa "
    "sphinx moth. It was the first known use of a heavier-than-air machine to spread such products, and the test was "
    "judged a great success. Commercial crop dusting began in 1924 at Macon, Georgia. In 1951 Leland Snow designed the "
    "first aircraft built for the work, and in 1957 the Ag-Cat became the first designed for it by a major firm. Aerial "
    "application can treat large fields in hours, but spray drift is a hazard to health and to the land around, and in "
    "2009 the European Union severely limited the aerial spraying of pesticides.",
    "A strip for crop-spraying aircraft: food, a food bonus and a hammer, at the price of a little water pollution.")
TXT['HZ_LANDING_CRAFT_YARD'] = (
    "Putting an army ashore on an open beach needs boats that can run onto the sand and let men and vehicles off over "
    "the bow. Andrew Higgins based his design on boats made for working in swamps and marshes, and his Landing Craft, "
    "Vehicle, Personnel, the Higgins boat, was used by the Allied forces in amphibious landings throughout the Second "
    "World War. Just over 11 metres long and built largely of plywood, which saved steel and weight, it could carry a "
    "platoon of 36 men, or a jeep and twelve men, to the shore at 12 knots, its plywood sides giving little protection "
    "from fire. Men climbed down cargo nets from their transport ships into the boats and charged out over the ramp. "
    "Higgins Industries and its licensees built 23,358 of them.",
    "A yard for landing boats: hammers, and ships built faster and with experience. Needs a coast.")
TXT['HZ_PIONEER_ZEPHYR'] = (
    "The Great Depression cost the American railways a catastrophic loss of business, and passengers had been leaving "
    "for the motor car since the mid-1920s. Ralph Budd, president of the Chicago, Burlington and Quincy Railroad, wanted "
    "a train fast and cheap enough to win them back. The Budd Company built the train of "
    "stainless steel joined by a new kind of spot welding, shotwelding, and it ran on a 660-horsepower diesel engine "
    "from the Winton Engine Company. Built in 1934, the articulated trainset was the first streamliner powered by a diesel engine. "
    "On 26 May 1934 it ran non-stop from Denver to Chicago, 1,015 miles, from dawn to dusk in 13 hours 5 minutes at an "
    "average of almost 78 miles an hour, and inspired a film, The Silver Streak. It served until 1960 and now stands in "
    "the Museum of Science and Industry in Chicago.",
    "The streamlined diesel train: an extra and richer trade route, a production bonus, gold, culture, happiness and "
    "Great Engineer points.")
TXT['HZ_DIESEL_ENGINE_WORKS'] = (
    "As a student in Munich in 1878 Rudolf Diesel heard Carl von Linde lecture on heat engines and set out to build an "
    "engine far more efficient than any before it. He won patents in 1892 for a method of converting heat into work and "
    "published his theory in 1893, and in April of that year he signed contracts with Krupp and the Maschinenfabrik "
    "Augsburg. The first prototype was built in Augsburg that summer; a redesigned engine ran for a minute in February "
    "1894, and by the end of 1895 a second prototype had run more than 111 hours on the test bench. A diesel engine "
    "compresses air until it is hot enough to ignite the fuel, and it became the most efficient practical combustion "
    "engine. Diesels replaced stationary steam engines, went into submarines and ships from the 1910s and later into "
    "locomotives, lorries, tractors and power stations.",
    "A works building heavy diesel engines: hammers and a production bonus, faster production of diesel ships, a little "
    "air pollution.")
TXT['HZ_ARMOURED_CORPS_TRAINING_SCHOOL'] = (
    "A tank crew must drive, maintain, signal and shoot as one, and every army that built tanks had to teach those "
    "skills. In Britain the camps at Bovington and Lulworth in Dorset, laid out in 1899 as infantry training areas, "
    "became training camps in 1916 for the Heavy Branch of the Machine Gun Corps, the men who crewed the first tanks. In "
    "1917 the Heavy Branch became the Tank Corps, with its depot and central schools at Bovington. In 1937 the schools "
    "became the Armoured Fighting Vehicles School, teaching driving and maintenance at Bovington and gunnery at Lulworth, "
    "and in 1947 the Royal Armoured Corps Centre, today the Armour Centre. T. E. Lawrence lived nearby at Clouds Hill "
    "and died in the camp's hospital after a motorcycle crash in May 1935.",
    "A school for armoured crews: experience for tracked units, a Military Instructor slot, research, education and a "
    "hammer.")
TXT['HZ_ROCKET_TRACKING_STATION'] = (
    "A rocket test is only as good as the record of the flight. During the Second World War German and British ranges "
    "began to track rockets, missiles and aircraft with large cinetheodolites: surveying instruments with a motion "
    "picture camera added, used in synchronised pairs, so that the angles recorded on film could later be turned by "
    "trigonometry into the position of the vehicle at each moment, and from that its speed and acceleration, out to "
    "some 30 kilometres. Clear air and an all-land range with room to place the instruments suited them best, and they "
    "worked beside other tracking and timing equipment. From such records engineers learned whether a rocket had flown "
    "as designed, and why it had failed when it had not.",
    "A range station tracking rockets in flight: research and a research bonus, espionage, a space production bonus and faster missile "
    "production.")
TXT['HZ_PHOTOMONTAGE_STUDIO'] = (
    "Photomontage builds a picture out of other pictures, photographs cut from newspapers and magazines and pasted "
    "together with letters and drawings. George Grosz later wrote that he and John Heartfield invented it in his studio "
    "at five o'clock on a May morning in 1916; both belonged to Club Dada in Berlin, with Hannah Hoch, who began her own "
    "photomontages in 1918, and Raoul Hausmann. The name became widely known at the end of the First World War. "
    "Heartfield used the technique for book jackets and, from 1930 to 1938, made 240 photomontages against the Nazis, many "
    "for the cover of the magazine AIZ, which earned him fifth place on the Gestapo's most wanted list. In the Soviet "
    "Union El Lissitzky, Alexander Rodchenko, Gustav Klutsis and Valentina Kulagina used it for posters and journals.",
    "A studio of cut-and-paste pictures: culture, a little gold and happiness, and an Artist slot.")
TXT['HZ_SOLVAY_CONFERENCE'] = (
    "The Belgian industrialist Ernest Solvay paid for an invited council of the leading physicists of Europe, held in "
    "Brussels from 30 October to 3 November 1911 with Hendrik Lorentz in the chair, on radiation and the quanta: the "
    "clash between classical physics and quantum theory. Albert Einstein, then 32, Marie Sklodowska-Curie, Ernest "
    "Rutherford and Henri Poincare were among those present. From 1912 international institutes for physics and for "
    "chemistry in Brussels organised the councils. The fifth conference on physics, from 24 to 29 October 1927 on "
    "electrons and photons, saw the great debates between Einstein and Niels Bohr over the new quantum theory; 17 of its "
    "29 members were or would become Nobel laureates. The conferences still meet, by invitation only, on the outstanding "
    "unsolved problems of physics, chemistry and biology.",
    "The invited councils of physics and chemistry: research and a research bonus, gold, a bonus to Great People, Great "
    "Scientist points, a Scientist slot and education.")
TXT['HZ_CATALYST_WORKS'] = (
    "A catalyst speeds a chemical reaction without being used up by it. Gottlieb Kirchhoff turned starch into sugar with "
    "acid in 1811, Jons Jakob Berzelius named the effect catalysis in 1835, and in the 1880s Wilhelm Ostwald at Leipzig "
    "began the systematic study of reaction rates that won him the Nobel Prize in Chemistry in 1909. In the twentieth "
    "century catalysts became the hidden heart of heavy chemistry: iron for the Haber process that makes ammonia from the "
    "nitrogen of the air, vanadium oxide for the contact process that makes sulfuric acid, nickel for hardening fats, "
    "and others for cracking and reforming petroleum. Each process needs its own catalyst, and making them became an "
    "industry of its own.",
    "A plant making industrial catalysts: hammers and a production bonus, a little gold, some water pollution.")
TXT['HZ_ISOTOPE_SEPARATION_PLANT'] = (
    "A mass spectrometer bends a beam of ions in a magnetic field, and lighter isotopes curve more than heavier ones. In "
    "April 1940 Alfred Nier at the University of Minnesota used one to collect a microscopic amount of uranium-235, and "
    "during the Manhattan Project Ernest Lawrence of Berkeley scaled the method up into the calutron, named after the "
    "California University Cyclotron. Calutrons worked at the industrial scale in the Y-12 plant at Oak Ridge, Tennessee. "
    "The process needed thousands of tons of copper, which was scarce in wartime, so silver from the West Point Bullion "
    "Depository was used instead. The uranium they enriched went into the bomb dropped on Hiroshima on 6 August 1945. "
    "Most calutrons were dismantled after the war, but some went on separating isotopes of other elements for military, "
    "scientific and medical use.",
    "A plant separating isotopes by mass: hammers, research and an Engineer slot. Needs power.")
TXT['HZ_BIOLOGICAL_WEAPONS_CONVENTION'] = (
    "Disease has been used as a weapon at least since the siege of Caffa in 1346, but the first international limit came "
    "only with the Geneva Protocol of 1925, which banned the use of biological and chemical weapons but not their "
    "development or possession. In 1969 President Nixon ended the American biological weapons programme, and from 1969 "
    "to 1972 the Conference of the Committee on Disarmament in Geneva negotiated a further treaty. The Convention was "
    "opened for signature on 10 April 1972 in London, Moscow and Washington and entered into force on 26 March 1975. It "
    "was the first multilateral disarmament treaty to ban the production of a whole category of weapons of mass "
    "destruction: its parties undertake never under any circumstances to develop, produce, stockpile, acquire or retain "
    "biological weapons. By 2025, 189 states had joined it, though it still has no formal means of checking that they "
    "comply.",
    "The treaty that banned germ weapons: health, happiness, less disease, research, culture, Doctor slots and Great "
    "Statesman points.")
TXT['HZ_DECONTAMINATION_STATION'] = (
    "Decontamination removes or neutralises what should not be there, chemicals, microorganisms or radioactive "
    "substances, from people, objects and places, by physical cleaning, disinfection, chemical treatment and, where "
    "needed, sterilisation. Civil defence planners of the 1920s and 1930s, remembering the gas attacks of the First "
    "World War, planned a gas mask for every citizen; in Britain the Air Raid Precautions Department was created in March "
    "1935 and the wardens' service in April 1937, with rescue parties and ambulance crews in every local council. The "
    "threat of biological and chemical attack kept such preparations alive, and hospitals, laboratories and emergency "
    "services today use decontamination in health care, laboratories and emergency response.",
    "A station for cleansing people and equipment: less disease and water pollution, and a Doctor slot.")
TXT['HZ_CINE_CLUB'] = (
    "A cine-club or film society shows films to its members for their own sake, and a screening often begins with an "
    "introduction to the film and ends in a discussion of it, sometimes with the film-maker present. The movement began "
    "in France between the two world wars. After the First World War the critic and director Louis Delluc founded one "
    "of the first film societies and the film magazine Cinea, and the Italian theorist Ricciotto Canudo founded another "
    "in Paris; the earliest societies were formed in Paris in 1924 and in London the following year. After the Second "
    "World War the movement boomed: in 1947 clubs from many countries founded an international federation at Cannes, "
    "and in 1948 Andre Bazin and his friends started the avant-garde society Objectif 49.",
    "A film society: culture, a little gold and happiness, and some education. Needs power.")
TXT['HZ_AIRCRAFT_OVERHAUL_DEPOT'] = (
    "An air force at war lives on its repair shops. In Britain the Air Ministry formed the Civilian Repair Organisation "
    "in 1939 to have military aircraft maintained and repaired by civilian firms. Lord Nuffield, head of Morris Motors, "
    "ran it from Magdalen College, Oxford, with its first civilian repair unit at the Cowley works, and from May 1940 it "
    "came under the new Ministry of Aircraft Production. Maintenance units collected damaged aircraft and parts and "
    "carried them to the firms; repairs were made in dispersed factories, the aircraft were "
    "reassembled and test-flown at airfields and returned to their squadrons, and scrap went for reclamation. For small "
    "repairs an aircraft could be flown in, mended and flown out the next day by the same pilot.",
    "A depot repairing and overhauling aircraft: hammers, and aircraft built faster and with experience.")
TXT['HZ_MICROWAVE_RELAY_STATION'] = (
    "Microwaves travel only in straight lines, so a long-distance link needs a chain of relay stations in sight of one "
    "another, each receiving a narrow beam and sending it on, typically 48 to 80 kilometres apart. An experimental "
    "64-kilometre microwave link was shown across the English Channel in 1931, and the radar work of the Second World War "
    "made the technique practical. In 1947 the first American system, TDX, joined New York and Boston through eight "
    "relay stations, and in the 1950s and 1960s transcontinental relay networks in North America and Europe carried "
    "thousands of telephone calls at once, television programmes for cross-country broadcast and later computer data. "
    "Satellites and optical fibre took over most of that traffic from the 1970s on, and many of the towers stand "
    "abandoned.",
    "A tower in a chain of microwave links: gold, espionage and an extra, richer trade route. Needs power.")
TXT['HZ_TURBINE_BLADE_FOUNDRY'] = (
    "The blades of a jet engine's turbine spin at tens of thousands of revolutions a minute in the hottest gas in the "
    "engine, and they must resist fracture and the slow stretching called creep. At the Wiggin works of Inco-Mond in "
    "England, Leonard Bessemer Pfeil developed the nickel-chromium alloy Nimonic 80 in 1941 in support of Frank "
    "Whittle's jet engine, and it flew in the Power Jets W.2B; stronger Nimonic alloys followed in 1945, 1955, 1960 and 1964. Turbine "
    "blades of nickel superalloys came to be cooled inside and out and given coatings against heat, and the hottest stages "
    "are now cast as single crystals with no grain boundaries at all. The gas meeting the first stage has risen from "
    "about 820 degrees Celsius in early gas turbines to about 1,370 today.",
    "A foundry for hot-section turbine blades: hammers and a production bonus, faster aircraft production, a little air "
    "pollution.")
TXT['HZ_SILICON_REFINERY'] = (
    "A transistor needs a semiconductor of a purity that ordinary chemistry cannot reach. Zone refining, invented by "
    "John Desmond Bernal and developed by William Pfann at Bell Labs, passes a narrow molten zone slowly along a bar of "
    "the crystal: the impurities prefer the liquid, travel with the zone and gather at one end, which is cut off, and the "
    "pass is repeated. Its first commercial use was on germanium, refined to one atom of impurity in ten billion, and "
    "the same float-zone method came to prepare silicon for transistors, diodes and integrated circuits. A small, "
    "measured amount of a chosen impurity can then be spread evenly through the purified crystal to give it the "
    "properties the device needs.",
    "A refinery for semiconductor-grade silicon: hammers, gold, research and a research bonus. Needs power.")

PLACEHOLDER = ('Placeholder text for the Civilopedia of this building, written before the facts were fetched; it is '
               'replaced by the real text in the texts step of the batch. ' * 5,
               'Placeholder strategy line.')

# paragraph breaks: each text is cut before these sentence openings (two or three paragraphs)
BREAKS = {
    'HZ_UNITE_D_HABITATION': ['The block also holds', 'Unlike many of its imitators'],
    'HZ_HOLIDAY_CAMP': ['Harry Warner opened'],
    'HZ_MINISTRY_OF_INFORMATION': ['In the late 1930s', 'Its first poster campaign'],
    'HZ_SHORTWAVE_BROADCASTING_STATION': ['Vatican Radio followed', 'International stations carried'],
    'HZ_CASUALTY_CLEARING_STATION': ['The chain of aid post'],
    'HZ_MACHINE_GUN_TRAINING_CENTRE': ['A Heavy Branch', 'Some 170,500'],
    'HZ_EINSTEIN_TOWER': ['Its architect', 'Badly damaged'],
    'HZ_TANK_PROVING_GROUND': ['The United States Army set up'],
    'HZ_INTERNATIONAL_ICE_PATROL': ['At the first', 'Funded by the nations'],
    'HZ_CU_CHI_TUNNELS': ['American and allied forces', 'After reunification'],
    'HZ_UNDERGROUND_PRINTING_PRESS': ['The French resistance', 'Under communist rule'],
    'HZ_CROP_DUSTING_AIRSTRIP': ['Commercial crop dusting', 'Aerial application can'],
    'HZ_LANDING_CRAFT_YARD': ['Just over 11 metres', 'Men climbed down'],
    'HZ_PIONEER_ZEPHYR': ['The Budd Company built', 'On 26 May 1934'],
    'HZ_DIESEL_ENGINE_WORKS': ['The first prototype', 'A diesel engine'],
    'HZ_ARMOURED_CORPS_TRAINING_SCHOOL': ['In Britain the camps', 'In 1937 the schools'],
    'HZ_ROCKET_TRACKING_STATION': ['Clear air'],
    'HZ_PHOTOMONTAGE_STUDIO': ['The name became', 'In the Soviet'],
    'HZ_SOLVAY_CONFERENCE': ['From 1912', 'The conferences still'],
    'HZ_CATALYST_WORKS': ['In the twentieth'],
    'HZ_ISOTOPE_SEPARATION_PLANT': ['Calutrons worked', 'Most calutrons'],
    'HZ_BIOLOGICAL_WEAPONS_CONVENTION': ['In 1969 President Nixon', 'It was the first multilateral'],
    'HZ_DECONTAMINATION_STATION': ['Civil defence planners', 'The threat of biological'],
    'HZ_CINE_CLUB': ['After the First World War', 'After the Second'],
    'HZ_AIRCRAFT_OVERHAUL_DEPOT': ['Maintenance units collected', 'For small'],
    'HZ_MICROWAVE_RELAY_STATION': ['In 1947 the first', 'Satellites and optical'],
    'HZ_TURBINE_BLADE_FOUNDRY': ['At the Wiggin works', 'Turbine blades of nickel'],
    'HZ_SILICON_REFINERY': ['Its first commercial use', 'A small, measured'],
}

for b in ITEMS:
    p, s = TXT.get(b['key'], PLACEHOLDER)
    p = p.strip()
    for ph in BREAKS.get(b['key'], []):
        assert p.count(' ' + ph) == 1, (b['key'], ph)
        p = p.replace(' ' + ph, W.PARA + ph)
    b['pedia'], b['strategy'] = p, s

if __name__ == '__main__':
    W.write_all(BATCH, TITLE, ITEMS, ROOT)
