# -*- coding: ascii -*-
"""Generator for Horizons batch FU (round 17 "Mosaic", Atomic II = live columns 110-126): 30 buildings on the 28 thin
technologies of plan rows FU (content/r17/research/thin_techs_r17.tsv).

    python -B gen_fu.py

ONE table (ITEMS + TXT below) holds every name, number and text. It writes (through wlib_r17.py):
  Modules/Horizons/Horizons_FU_CIV4BuildingInfos.xml, Modules/Horizons/Horizons_FU_CIV4ArtDefines_Building.xml,
  XML/GameText/Modules/Horizons/Horizons_FU_CIV4GameText.xml, _work/art_FU.tsv, _work/table_fu.md
Edit here and re-run; never hand-edit the generated files.  Notes and sources: _work/notes_FU.md.
"""
import os
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import wlib_r17 as W  # noqa: E402

BATCH, TITLE = 'FU', 'Atomic II'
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


# ---------------------------------------------------------------- Atompunk (col 110, need 2)
I(key='HZ_THEME_BUILDING', name='Theme Building', tech='TECH_ATOMPUNK', kind='WW', adv='ADVISOR_CULTURE',
  flav=[('CULTURE', 6), ('GOLD', 4)],
  ints=[('iHappiness', 3), ('iTradeRoutes', 1), ('iTradeRouteModifier', 25)], commerce=(12, 0, 10, 0),
  gp=('UNIT_ARTIST', 2), props=[('TOURISM', 10)],
  effect='the flying-saucer landmark of a jet-age airport: +3 happy, an extra and richer trade route, gold 12, culture '
         '10, Great Artist 2, tourism',
  icon='A white flying-saucer disc resting on four tall crossed parabolic arches, seen against a deep blue sky.',
  splash='A white space-age building like a landed flying saucer on four soaring crossed arches, an airport around it, '
         'jet airliners on the apron, palm trees and a clear evening sky.')
I(key='HZ_GOOGIE_COFFEE_SHOP', name='Googie Coffee Shop', tech='TECH_ATOMPUNK', kind='REG', adv='ADVISOR_GROWTH',
  flav=[('GROWTH', 3), ('GOLD', 3)],
  ints=[('iHappiness', 1)], commerce=(4, 0, 2, 0), yields=(1, 0, 0), props=[('TOURISM', 2)],
  effect='+1 happy, food 1, gold 4, culture 2, a little tourism (the roadside landmark)',
  icon='A roadside diner with a sharply upswept zigzag roof, a tall neon starburst sign and big plate-glass windows.')

# ---------------------------------------------------------------- Deep Sea Exploration (col 110)
I(key='HZ_UNDERWATER_HABITAT', name='Underwater Habitat', tech='TECH_DEEP_SEA_EXPLORATION', kind='REG',
  adv='ADVISOR_SCIENCE', flav=[('SCIENCE', 4), ('GROWTH', 2)], water=True,
  commerce=(0, 6, 0, 0), yields=(1, 0, 0), specs=[('SPECIALIST_SCIENTIST', 1)], props=[('EDUCATION', 3)],
  effect='research 6, food 1, a Scientist slot, a little education; coastal',
  icon='A yellow star-shaped steel house standing on legs on the sea floor, divers and fish around it, light from above.')

# ---------------------------------------------------------------- Legalized Gambling (col 110)
I(key='HZ_GAMING_CONTROL_BOARD', name='Gaming Control Board', tech='TECH_LEGALIZED_GAMBLING', kind='NW',
  adv='ADVISOR_ECONOMY', flav=[('GOLD', 6), ('ESPIONAGE', 2)],
  commerce=(12, 0, 0, 4), cmod=(10, 0, 0, 0), specs=[('SPECIALIST_INVESTIGATOR', 1)], props=[('CRIME', -3)],
  effect='the licensing and enforcement board for casinos: gold 12 +10 percent, espionage 4, less crime, an '
         'Investigator slot',
  icon='A stack of casino chips beside a gold law-enforcement badge and a set of balance scales.',
  splash='A plain government office in a desert city at night, neon casino signs glowing through its windows, '
         'inspectors in shirtsleeves checking slot machines, ledgers and licence files on steel desks.')

# ---------------------------------------------------------------- Supersonic Flight (col 110)
I(key='HZ_FLIGHT_TEST_CENTRE', name='Flight Test Centre', tech='TECH_SUPERSONIC_FLIGHT', kind='NW',
  adv='ADVISOR_MILITARY', flav=[('MILITARY', 5), ('SCIENCE', 3)],
  yields=(0, 6, 0), commerce=(0, 6, 0, 0), dprod=[('DOMAIN_AIR', 25)], dxp=[('DOMAIN_AIR', 4)],
  specs=[('SPECIALIST_ENGINEER', 1)], gp=('UNIT_GREAT_ENGINEER', 2),
  effect='the national flight test centre on a desert lakebed: +6 hammers, research 6, aircraft built faster and with '
         'experience, an Engineer slot, Great Engineer 2',
  icon='A needle-nosed white rocket plane on a vast flat dry lakebed with long runway markings painted on the clay.',
  splash='A huge dry lakebed at dawn with hangars and a control tower at its edge, a chase plane banking and a '
         'bright orange rocket plane dropping away from the belly of a four-engined bomber high above.')

# ---------------------------------------------------------------- Radiometric Dating (col 111)
I(key='HZ_TREE_RING_LABORATORY', name='Tree-Ring Laboratory', tech='TECH_HZ_RADIOMETRIC_DATING', kind='REG',
  adv='ADVISOR_SCIENCE', flav=[('SCIENCE', 4), ('CULTURE', 2)],
  commerce=(0, 5, 2, 0), specs=[('SPECIALIST_SCIENTIST', 1)], props=[('EDUCATION', 3)],
  effect='research 5, culture 2 (archaeological dates), a Scientist slot, a little education',
  icon='A polished cross-section of a great tree trunk showing its rings, with a magnifying glass and a pin marker.')

# ---------------------------------------------------------------- Laser (col 111)
I(key='HZ_LIDAR_STATION', name='Lidar Station', tech='TECH_LASER', kind='REG', adv='ADVISOR_SCIENCE',
  flav=[('SCIENCE', 4), ('GOLD', 2)], prereq_power=POWER,
  commerce=(3, 5, 2, 0), specs=[('SPECIALIST_ENGINEER', 1)], props=[('EDUCATION', 2)],
  effect='research 5, gold 3 (survey work), culture 2 (archaeological survey), an Engineer slot, a little education; needs power',
  icon='A small white dome with its roof open, a thin green laser beam shooting straight up into a night sky.')

# ---------------------------------------------------------------- Modern Seismology (col 111)
I(key='HZ_SEISMIC_MONITORING_ARRAY', name='Seismic Monitoring Array', tech='TECH_MODERN_SEISMOLOGY', kind='REG',
  adv='ADVISOR_SCIENCE', flav=[('SCIENCE', 3), ('ESPIONAGE', 3)],
  commerce=(0, 5, 0, 5), ints=[('iEspionageDefense', 15)], specs=[('SPECIALIST_SCIENTIST', 1)], props=[('EDUCATION', 2)],
  effect='research 5, espionage 5 (it hears distant tests), espionage defence, a Scientist slot',
  icon='A paper drum of a seismograph with a jagged ink trace, small vault huts spread across open ground behind.')

# ---------------------------------------------------------------- Chromatography (col 112)
I(key='HZ_WATER_QUALITY_LABORATORY', name='Water Quality Laboratory', tech='TECH_HZ_CHROMATOGRAPHY', kind='REG',
  adv='ADVISOR_GROWTH', flav=[('GROWTH', 4), ('SCIENCE', 2)],
  ints=[('iHealth', 2)], props=[('WATER_POLLUTION', -2), ('DISEASE', -1)], specs=[('SPECIALIST_SCIENTIST', 1)],
  effect='+2 health, less water pollution and disease, a Scientist slot (the chemists)',
  icon='A row of glass sample bottles of water in front of a gas chromatograph with its paper chart of sharp peaks.')

# ---------------------------------------------------------------- Astronautics (col 113)
I(key='HZ_MISSION_CONTROL_CENTRE', name='Mission Control Centre', tech='TECH_ASTRONAUTICS', kind='REG',
  adv='ADVISOR_SCIENCE', flav=[('SCIENCE', 4), ('PRODUCTION', 2)], prereq_power=POWER,
  commerce=(0, 7, 0, 2), yields=(0, 2, 0), ints=[('iSpaceProductionModifier', 10)], specs=[('SPECIALIST_ENGINEER', 1)],
  effect='research 7, +2 hammers, espionage 2, space production +10 percent, an Engineer slot; needs power',
  icon='Tiered rows of grey consoles with glowing screens facing a large wall map with a curving orbit track.')

# ---------------------------------------------------------------- Glass Fiber (col 113)
I(key='HZ_FIBREGLASS_BOATYARD', name='Fibreglass Boatyard', tech='TECH_HZ_GLASS_FIBER', kind='REG',
  adv='ADVISOR_ECONOMY', flav=[('PRODUCTION', 4), ('MILITARY', 1)], water=True,
  yields=(0, 8, 0), commerce=(2, 0, 0, 0), dprod=[('DOMAIN_SEA', 10)],
  effect='+8 hammers, gold 2, ships built faster; coastal',
  icon='A white fibreglass boat hull upside down on a mould in an open shed by the water, a worker brushing resin.')

# ---------------------------------------------------------------- Modern Warfare (col 113)
I(key='HZ_COMBAT_TRAINING_CENTRE', name='Combat Training Centre', tech='TECH_MODERN_WARFARE', kind='REG',
  adv='ADVISOR_MILITARY', flav=[('MILITARY', 5)],
  yields=(0, 5, 0), ucxp=[('UNITCOMBAT_GUN', 4), ('UNITCOMBAT_HELICOPTER', 3)],
  specs=[('SPECIALIST_MILITARY_INSTRUCTOR', 1)], ints=[('iGreatGeneralRateModifier', 10)],
  effect='gun units +4 and helicopters +3 experience, a Military Instructor slot, +5 hammers, +10 percent Great '
         'General points',
  icon='A desert valley with a mock village of plain block houses, tanks and a helicopter raising dust in the distance.')

# ---------------------------------------------------------------- Fire Suppression (col 114)
I(key='HZ_SMOKEJUMPER_BASE', name='Smokejumper Base', tech='TECH_FIRE_SUPPRESSION', kind='REG',
  adv='ADVISOR_GROWTH', flav=[('GROWTH', 3), ('MILITARY', 1)],
  ints=[('iHappiness', 1), ('iHealth', 1)], props=[('FLAMMABILITY', -20)], dxp=[('DOMAIN_AIR', 2)],
  effect='+1 happy, +1 health (cleaner air in fire season), much less fire risk, a little experience for aircraft',
  icon='A parachutist in a padded suit and caged helmet drifting down toward a pine forest with a column of smoke.')

# ---------------------------------------------------------------- Public-Key Cryptography (col 114)
I(key='HZ_SMART_CARD_WORKS', name='Smart Card Works', tech='TECH_HZ_PUBLIC_KEY_CRYPTOGRAPHY', kind='REG',
  adv='ADVISOR_ECONOMY', flav=[('PRODUCTION', 3), ('GOLD', 3)], prereq_power=POWER,
  yields=(0, 5, 0), commerce=(5, 0, 0, 0), ints=[('iEspionageDefense', 15)],
  effect='+5 hammers, gold 5, espionage defence; needs power',
  icon='A plastic card with a gold eight-pad chip contact, a fan of identical cards coming off a production belt.')

# ---------------------------------------------------------------- Microprocessor (col 114)
I(key='HZ_EMBEDDED_SYSTEMS_WORKSHOP', name='Embedded Systems Workshop', tech='TECH_MICROPROCESSOR', kind='REG',
  adv='ADVISOR_ECONOMY', flav=[('PRODUCTION', 4), ('SCIENCE', 2)], prereq_power=POWER,
  yields=(0, 4, 0), commerce=(0, 3, 0, 0), ymod=(0, 5, 0), specs=[('SPECIALIST_ENGINEER', 1)],
  effect='+4 hammers +5 percent, research 3, an Engineer slot; needs power',
  icon='A small green circuit board with a single black chip, wired into the open control panel of a machine.')

# ---------------------------------------------------------------- Genetics (col 115)
I(key='HZ_ASILOMAR_CONFERENCE', name='Asilomar Conference', tech='TECH_GENETICS', kind='WW', adv='ADVISOR_SCIENCE',
  flav=[('SCIENCE', 6), ('GROWTH', 3)],
  ints=[('iHealth', 3)], commerce=(0, 18, 0, 0), cmod=(0, 10, 0, 0), specs=[('SPECIALIST_SCIENTIST', 2)],
  gp=('UNIT_SCIENTIST', 3), props=[('DISEASE', -4), ('EDUCATION', 6)],
  effect='the scientists who wrote their own safety rules: +3 health, research 18 +10 percent, Scientist slots, Great '
         'Scientist 3, less disease, education',
  icon='A rustic timber-and-stone conference lodge among wind-bent cypress trees by sand dunes.',
  splash='A long timber-and-stone lodge among wind-sculpted cypress trees above dunes and the Pacific, scientists in '
         'coats walking to it in grey winter light.')

# ---------------------------------------------------------------- Guided Weapons (col 115)
I(key='HZ_MISSILE_TEST_RANGE', name='Missile Test Range', tech='TECH_GUIDED_WEAPONS', kind='NW',
  adv='ADVISOR_MILITARY', flav=[('MILITARY', 5), ('SCIENCE', 3)],
  yields=(0, 8, 0), commerce=(0, 10, 0, 0), ucprod=[('UNITCOMBAT_MISSILE', 25)],
  ints=[('iSpaceProductionModifier', 10)], specs=[('SPECIALIST_ENGINEER', 1)], gp=('UNIT_GREAT_ENGINEER', 2),
  effect='the national missile range in the desert: +8 hammers, research 10, Great Engineer 2, missiles built faster, space production '
         '+10 percent, an Engineer slot',
  icon='A slim rocket on a launch rail in white gypsum desert, a blockhouse and tracking dish nearby.',
  splash='White gypsum dunes under a hard blue sky, a black-and-white rocket rising from a gantry on a column of '
         'flame, a low concrete blockhouse and tracking telescopes in the foreground, mountains far off.')

# ---------------------------------------------------------------- Astrobiology (col 116)
I(key='HZ_MILLER_UREY_EXPERIMENT', name='Miller-Urey Experiment', tech='TECH_ASTROBIOLOGY', kind='WW',
  adv='ADVISOR_SCIENCE', flav=[('SCIENCE', 7)],
  commerce=(0, 16, 8, 0), cmod=(0, 15, 0, 0), ints=[('iGreatPeopleRateModifier', 15), ('iHappiness', 1)],
  specs=[('SPECIALIST_SCIENTIST', 1)], gp=('UNIT_SCIENTIST', 6), props=[('EDUCATION', 12)],
  effect='the spark in the flask: research 16 +15 percent, culture 8, +1 happy, Great People +15 percent, Great Scientist 6, a '
         'Scientist slot, education',
  icon='Two glass flasks joined by looping tubes, a small violet spark between electrodes in the larger flask.',
  splash='A laboratory bench of the 1950s with a large glass flask of gas lit by an electric spark, tubes looping to a '
         'boiling flask of water, a brownish tint gathering in the trap.')

# ---------------------------------------------------------------- Astrogeology (col 116, need 2)
I(key='HZ_ASTROGEOLOGY_CENTRE', name='Astrogeology Centre', tech='TECH_ASTROGEOLOGY', kind='NW', adv='ADVISOR_SCIENCE',
  flav=[('SCIENCE', 6)],
  commerce=(0, 12, 2, 0), cmod=(0, 10, 0, 0), specs=[('SPECIALIST_SCIENTIST', 2), ('SPECIALIST_ENGINEER', 1)],
  gp=('UNIT_SCIENTIST', 2), props=[('EDUCATION', 6)],
  effect='the national centre for planetary geology and astronaut training: research 12 +10 percent, culture 2, '
         'Scientist slots, an Engineer slot, Great Scientist 2, education',
  icon='A geologist in a spacesuit-style backpack studying volcanic rock beside a crater rim under a pale sky.',
  splash='A great bowl-shaped meteor crater in red desert, trainee astronauts in field gear with rock hammers on its '
         'rim, a geologist pointing at layered rock, pine-covered volcanic peaks on the horizon.')
I(key='HZ_PLANETARY_MAPPING_OFFICE', name='Planetary Mapping Office', tech='TECH_ASTROGEOLOGY', kind='REG',
  adv='ADVISOR_SCIENCE', flav=[('SCIENCE', 3), ('CULTURE', 2)],
  commerce=(3, 5, 4, 0), props=[('EDUCATION', 4)],
  effect='research 5, culture 4, gold 3, education (the maps of other worlds)',
  icon='A large drafting table with a coloured geological map of the Moon, craters outlined in ink, a lamp over it.')

# ---------------------------------------------------------------- Urban Culture (col 116)
I(key='HZ_MURAL_ARTS_CENTRE', name='Mural Arts Centre', tech='TECH_URBAN_CULTURE', kind='REG', adv='ADVISOR_CULTURE',
  flav=[('CULTURE', 5)],
  commerce=(0, 0, 5, 0), ints=[('iHappiness', 1)], specs=[('SPECIALIST_ARTIST', 1)], props=[('CRIME', -1)],
  effect='culture 5, +1 happy, less crime (graffiti writers turned muralists), an Artist slot',
  icon='The blank side wall of a brick row house half covered by a bright mural, scaffolding and paint pots below.')

# ---------------------------------------------------------------- Solid-State Physics (col 118)
I(key='HZ_MATERIALS_RESEARCH_LABORATORY', name='Materials Research Laboratory', tech='TECH_HZ_SOLID_STATE_PHYSICS',
  kind='REG', adv='ADVISOR_SCIENCE', flav=[('SCIENCE', 4), ('PRODUCTION', 2)], prereq_power=POWER,
  yields=(0, 4, 0), commerce=(0, 7, 0, 0), props=[('EDUCATION', 3)],
  effect='research 7, +4 hammers, a little education; needs power',
  icon='A gleaming crystal ingot in a clamp under a microscope, a lattice diagram of atoms on a blackboard behind.')

# ---------------------------------------------------------------- Land Consolidation (col 122)
I(key='HZ_MACHINERY_RING', name='Machinery Ring', tech='TECH_HZ_LAND_CONSOLIDATION', kind='REG', adv='ADVISOR_GROWTH',
  flav=[('GROWTH', 4), ('PRODUCTION', 2)],
  yields=(4, 4, 0), ymod=(5, 0, 0),
  effect='farmers share their machines: food 4 +5 percent, +4 hammers',
  icon='A red combine harvester and a green tractor side by side in a farmyard under a shared timber machine shed.')

# ---------------------------------------------------------------- Laser Machining (col 122)
I(key='HZ_LASER_WELDING_LINE', name='Laser Welding Line', tech='TECH_HZ_LASER_MACHINING', kind='REG',
  adv='ADVISOR_ECONOMY', flav=[('PRODUCTION', 5)], prereq_power=POWER,
  yields=(0, 8, 0), ymod=(0, 5, 0), ucprod=[('UNITCOMBAT_TRACKED', 10)], props=[('AIR_POLLUTION', 1)],
  effect='+8 hammers +5 percent, tracked vehicles built faster, a little air pollution; needs power',
  icon='Robot arms over a bare steel car body, a bright point of light and a spray of sparks along a seam.')

# ---------------------------------------------------------------- Proportional Representation (col 122)
I(key='HZ_ELECTORAL_REFORM_SOCIETY', name='Proportional Representation Society',  # r17-rev3: the living body's 1884-1958 name
  tech='TECH_HZ_PROPORTIONAL_REPRESENTATION', kind='NW', adv='ADVISOR_CULTURE', flav=[('CULTURE', 4), ('GOLD', 2)],
  ints=[('iHappiness', 2)], commerce=(4, 0, 8, 0), gp=('UNIT_GREAT_STATESMAN', 3),
  specs=[('SPECIALIST_LAWYER', 1)],
  effect='the society for fair voting: +2 happy, culture 8, gold 4, Great Statesman 3, a Lawyer slot',
  icon='A paper ballot with numbered preferences 1, 2, 3 in boxes, dropping into a wooden ballot box.',
  splash='A Victorian-panelled London meeting room, members in suits sorting piles of paper ballots into pigeonholes '
         'on a long table for a demonstration count, a blackboard of quotas and transfers behind them.')

# ---------------------------------------------------------------- Digital Typography (col 125)
I(key='HZ_DESKTOP_PUBLISHING_BUREAU', name='Desktop Publishing Bureau', tech='TECH_HZ_DIGITAL_TYPOGRAPHY', kind='REG',
  adv='ADVISOR_CULTURE', flav=[('CULTURE', 3), ('GOLD', 3)], prereq_power=POWER,
  commerce=(5, 3, 5, 0), props=[('EDUCATION', 3)],
  effect='gold 5, culture 5, research 3, a little education; needs power',
  icon='A beige desktop computer showing a page layout with columns, a laser printer beside it pushing out a page.')

# ---------------------------------------------------------------- Land Information Systems (col 125)
I(key='HZ_CANADA_GIS', name='Canada Geographic Information System', tech='TECH_HZ_LAND_INFORMATION_SYSTEMS', kind='WW',
  adv='ADVISOR_GROWTH', flav=[('GROWTH', 5), ('SCIENCE', 4)],
  yields=(8, 6, 0), ymod=(10, 0, 0), commerce=(8, 16, 0, 0), gp=('UNIT_GREAT_STATESMAN', 3),
  ints=[('iHappiness', 2), ('iHealth', 2)], specs=[('SPECIALIST_ENGINEER', 1)], props=[('EDUCATION', 4)],
  effect='the first national land inventory by computer: food 8 +10 percent, +6 hammers, research 16, gold 8, +2 '
         'happy, +2 health (land use planned), an Engineer slot, Great Statesman 3, a little education',
  icon='A map of forests, farmland and lakes broken into coloured polygons, laid over a reel of magnetic tape.',
  splash='A 1960s computer room with tape drives and a large drum scanner reading a land-use map of lakes, forest and '
         'farmland, coloured polygon overlays on the wall.')

# ---------------------------------------------------------------- Telework (col 125)
I(key='HZ_VIDEOCONFERENCE_STUDIO', name='Videoconference Studio', tech='TECH_HZ_TELEWORK', kind='REG',
  adv='ADVISOR_ECONOMY', flav=[('GOLD', 3), ('ESPIONAGE', 2)], prereq_power=POWER,
  yields=(0, 1, 0), commerce=(4, 3, 0, 2), ints=[('iTradeRoutes', 1)],
  effect='an extra trade route (meetings without the journey), gold 4, research 3, espionage 2, +1 hammer; needs power',
  icon='A curved desk with five chairs facing a wall of television screens showing people at a matching desk far away.')

# ---------------------------------------------------------------- Trauma Systems (col 125)
I(key='HZ_AIR_AMBULANCE_BASE', name='Air Ambulance Base', tech='TECH_HZ_TRAUMA_SYSTEMS', kind='REG',
  adv='ADVISOR_GROWTH', flav=[('GROWTH', 5)],
  ints=[('iHealth', 2), ('iHappiness', 1), ('iHealRateChange', 10)], specs=[('SPECIALIST_DOCTOR', 1)],
  effect='+2 health, +1 happy, units heal faster here, a Doctor slot',
  icon='A red and white rescue helicopter on a rooftop helipad marked with a large H, rotor blades blurred.')

# ---------------------------------------------------------------- Election Observation (col 126)
I(key='HZ_QUICK_COUNT_CENTRE', name='Quick Count Centre', tech='TECH_HZ_ELECTION_OBSERVATION', kind='REG',
  adv='ADVISOR_CULTURE', flav=[('CULTURE', 3), ('ESPIONAGE', 2)],
  commerce=(0, 2, 3, 3), ints=[('iHappiness', 1)], props=[('CRIME', -1)],
  effect='culture 3, espionage 3, research 2, +1 happy, less crime (counts that cannot be quietly changed)',
  icon='A wall of tally sheets and telephones, volunteers at long tables adding columns of numbers under a big clock.')

# ====================================================================================== TEXTS (pedia, strategy)
# paragraph breaks are written ' || ' (wlib_r17.PARA, emitted as [PARAGRAPH:1])
TXT = {}
TXT['HZ_THEME_BUILDING'] = (
    "The Theme Building stands at the heart of Los Angeles International Airport, a white structure that looks like a "
    "flying saucer landed on four legs. The first plan for the airport, drawn by Pereira and Luckman in 1959, would have "
    "joined every terminal and car park to a huge glass dome; the plan was scaled down, and the Theme Building was built "
    "to mark the spot meant for the dome. || The design began with James Langenheim and was carried through by a team "
    "under William Pereira and Charles Luckman that included Paul Williams and Welton Becket. The soaring crossed arches "
    "are an illusion: four concrete legs rise about 15 feet and are topped by hollow steel trusses covered in stucco. || "
    "Vice President Lyndon B. Johnson dedicated the building on 25 June 1961. Los Angeles made it a historic-cultural "
    "monument in 1993, and in 2010 it was fitted with a tuned mass damper against earthquakes without a change to its "
    "look.",
    "The jet-age landmark: happiness, an extra and richer trade route, gold, culture, tourism and Great Artist points.")
TXT['HZ_GOOGIE_COFFEE_SHOP'] = (
    "Googie is the futurist roadside architecture of car culture, jets and the atomic and space ages: upswept roofs, "
    "boomerangs, starbursts and flying saucers, bold glass and steel, and neon signs meant to catch a driver's eye. Its "
    "roots lay in the Streamline Moderne of the 1930s. || The name comes from Googie's, a coffee shop designed in 1949 by "
    "the architect John Lautner at the corner of Sunset Boulevard and Crescent Heights in Los Angeles. The editor Douglas "
    "Haskell of House and Home magazine, driving through the city with the photographer Julius Shulman, stopped the car "
    "at the sight of it and declared it Googie architecture, and his article of 1952 made the name stick. || From about "
    "1945 to the early 1970s the style was popular with roadside businesses across the United States, motels, coffee "
    "houses and gas stations among them. Googie's itself was demolished in 1989.",
    "A space-age roadside diner: happiness, gold, a little food, culture and a little tourism.")
TXT['HZ_UNDERWATER_HABITAT'] = (
    "An underwater habitat lets divers live on the sea floor for days or weeks. A diver who stays deep for long becomes "
    "saturated with the breathing gas, so the occupants decompress only once, at the end of their stay, and can dive again "
    "and again in between. || Jacques-Yves Cousteau's Conshelf I, the first inhabited underwater habitat, "
    "was placed in 10 metres of water near Marseille in 1962, and two divers lived in it for seven days. In 1963 a "
    "half-dozen oceanauts spent 30 days in Conshelf II, a starfish-shaped house in the Red Sea off Sudan, and in 1965 six "
    "aquanauts lived for weeks in Conshelf III at 100 metres. The United States Navy built the Sealab stations, but ended "
    "such projects after a diver died while preparing Sealab III. || Habitats have served research on diving physiology "
    "and marine life and even astronaut training; the Aquarius reef base, built in the mid-1980s, is still in use.",
    "A station on the sea floor: research, a Scientist slot, a little food and education. Needs a coast.")
TXT['HZ_GAMING_CONTROL_BOARD'] = (
    "Where gambling is legal, the state has to make sure the games are honest, the operators are fit to hold a licence "
    "and the taxes are paid. Nevada, one of only two American states that allow casino gambling statewide, created its "
    "State Gaming Control Board through the legislature in 1955. Together with the Nevada Gaming Commission it licenses "
    "and regulates gaming and enforces the gaming laws throughout the state. || The board has three members appointed "
    "by the governor for four-year terms. Its divisions handle audit, investigations, tax and licensing and technology, "
    "its enforcement division is staffed by sworn law enforcement officers, and it reports the gaming revenue of every "
    "district of the state month by month. || Other countries built similar bodies. In Britain the Gaming Board for "
    "Great Britain oversaw the trade until 2007, when the Gambling Commission, set up under the Gambling Act 2005, took "
    "over the regulation of arcades, betting, bingo, casinos, slot machines and lotteries.",
    "The national regulator of gambling: gold with a gold bonus, espionage, less crime and an Investigator slot.")
TXT['HZ_FLIGHT_TEST_CENTRE'] = (
    "New aircraft must be flown to their limits before they enter service, and test pilots need room: long runways, "
    "open sky and somewhere to come down when things go wrong. The United States found it in the Mojave Desert at "
    "Muroc, where flight testing began during the Second World War; the XP-59A, an early jet, arrived there in "
    "September 1942. On 14 October 1947 Captain Chuck Yeager flew the Bell X-1 rocket plane faster than sound for the "
    "first time. || Muroc was renamed Edwards Air Force Base, and on 25 June 1951 the Air Force Flight Test Center was "
    "formed there. The Century Series fighters tested at Edwards made supersonic flight commonplace, the X-15 reached "
    "Mach 6.72 in October 1967, and in April 1981 the first space shuttle to return from orbit landed on Rogers Dry "
    "Lakebed. The centre also runs a school for test pilots and flight-test engineers.",
    "The national flight test centre: hammers, research, aircraft built faster and with experience, an Engineer slot "
    "and Great Engineer points.")
TXT['HZ_TREE_RING_LABORATORY'] = (
    "A tree adds one growth ring a year, wide in good years and narrow in bad ones, so a run of rings is both a calendar "
    "and a record of climate. Matching the pattern of rings between living trees and old timbers, called cross-dating, "
    "can date a piece of wood to the exact year it grew. || The astronomer A. E. Douglass, who looked to tree rings for "
    "traces of the sunspot cycle, founded the modern science of dendrochronology, and in 1937 he established the "
    "Laboratory of Tree-Ring Research at the University of Arizona in Tucson. Its scholars have worked on climate change, "
    "fire history, ecology, archaeology and hydrology. || Tree rings also check radiocarbon dating, which always gives a "
    "range rather than an exact year. Long chronologies, such as that of the bristlecone pines of the White Mountains of "
    "California, reaching back 8,500 years, are used to calibrate radiocarbon ages.",
    "A laboratory that dates wood by its rings: research, culture, a Scientist slot and a little education.")
TXT['HZ_LIDAR_STATION'] = (
    "Lidar does with light what radar does with radio waves: it sends out pulses of laser light and times their "
    "reflections to measure distance. The Hughes Aircraft Company introduced the first lidar-like system in 1961, "
    "shortly after the invention of the laser, and called it Colidar, for coherent light detecting and ranging; the "
    "Colidar Mark II rangefinder of 1963 could range out to 11 kilometres. || Lidar's first uses were in meteorology, "
    "where the National Center for Atmospheric Research used it to measure clouds and pollution. The public learned of "
    "its accuracy in 1971, when the Apollo 15 astronauts used a laser altimeter to map the surface of the Moon. || "
    "Mounted on the ground, in aircraft and on satellites, lidar now makes high-resolution maps for surveying, geology, "
    "forestry, archaeology and atmospheric physics.",
    "A laser ranging and survey station: research, gold, culture, an Engineer slot and a little education. Needs "
    "power.")
TXT['HZ_SEISMIC_MONITORING_ARRAY'] = (
    "In the 1950s the leaders of the nuclear powers talked of banning nuclear tests, but the United States would not "
    "ban tests it could not detect, and seismology could not yet tell a small underground explosion from an earthquake. "
    "A panel's report of 1959 led to Project Vela Uniform, which developed seismic ways of detecting underground tests "
    "and used seven underground nuclear tests between October 1963 and July 1971. || The programme also paid for the "
    "World-Wide Standardized Seismograph Network. Its first station opened at Albuquerque in October 1961, and by the "
    "end of 1967 it had 117. Its records made seismology a quantitative science and helped establish plate tectonics. || "
    "In 1968 Norway and the United States founded NORSAR, the Norwegian Seismic Array at Kjeller north of Oslo, to detect "
    "earthquakes and nuclear explosions; in 1973 it became the first site outside the United States on the ARPANET.",
    "A field of seismometers that hears distant blasts: research, espionage, espionage defence, a Scientist slot and a "
    "little education.")
TXT['HZ_WATER_QUALITY_LABORATORY'] = (
    "Clean water has to be proved, not assumed, and the laboratory that proves it relies on chromatography, which "
    "separates a mixture into its parts as a moving gas or liquid carries it through a column. || In 1947 the German "
    "physical chemist Erika Cremer and her student Fritz Prior built what could be considered the first gas "
    "chromatograph. In 1951 Anthony James and Archer Martin at the National Institute for Medical Research in London "
    "invented the gas chromatography that came into general use; Martin shared the 1952 Nobel Prize in Chemistry with "
    "Richard Synge, with whom he had suggested in an earlier paper that chromatography could also separate gases. || "
    "Joined to a mass spectrometer, a gas chromatograph can identify chemicals present in tiny amounts, and laboratories "
    "use it to measure what is in soil, air and water, down to the very low levels needed in environmental and "
    "forensic work.",
    "A laboratory testing the water supply: health, less water pollution and disease, and a Scientist slot.")
TXT['HZ_MISSION_CONTROL_CENTRE'] = (
    "A crewed spaceflight is flown as much from the ground as from the cockpit. The Mercury flights and the first Gemini "
    "missions of the United States were controlled from the Mercury Control Center at Cape Canaveral in Florida, while "
    "each launch was run from a blockhouse at the Cape. || From June 1965, with Gemini 4, control moved to a new Mission "
    "Control Center in Building 30 of the Manned Spacecraft Center in Houston, Texas, and its radio call sign, Houston, "
    "became known around the world. From its control rooms flight controllers commanded, monitored and planned the "
    "Gemini and Apollo flights, Skylab and the Apollo-Soyuz Test Project. || The centre was later named after "
    "Christopher C. Kraft Jr., and it still manages flight control for the American human space programme, including "
    "the International Space Station.",
    "A control room for spaceflight: research, espionage, a space production bonus, a few hammers and an Engineer "
    "slot. Needs power.")
TXT['HZ_FIBREGLASS_BOATYARD'] = (
    "Fibreglass is a plastic reinforced with fibres of glass. Mass production of glass strands was discovered by accident "
    "in 1932, when Games Slayter, a researcher at a glass company, directed a jet of compressed air at a stream of molten "
    "glass and produced fibres. A resin suitable for combining the fibres with plastic was developed in 1936, and the "
    "first ancestor of modern polyester resins followed in 1942. In the Second World War fibreglass replaced moulded "
    "plywood in aircraft radomes, because microwaves pass through it. || Its first main civilian use was for boats and "
    "sports car bodies, where it won acceptance in the 1950s. A yard builds a hull by hand lay-up: sheets of glass cloth "
    "are laid in a mould and brushed with resin, and when the resin has cured the hull is lifted out and finished. One "
    "mould turns out hull after identical hull in a material that is strong for its weight and chemically inert.",
    "A yard moulding fibreglass hulls: hammers, a little gold and ships built faster. Needs a coast.")
TXT['HZ_COMBAT_TRAINING_CENTRE'] = (
    "Armies try to make training as close to battle as they can. On 9 August 1979 the United States Army chose Fort "
    "Irwin in the Mojave Desert of California, 37 miles north-east of Barstow, as its National Training Center, and the "
    "centre was activated on 16 October 1980. || Units come to it in rotation to fight a resident opposing force, the 11th "
    "Armored Cavalry Regiment, over a large desert range. The first mission in urban terrain was run there in December "
    "1993, and the training now uses twelve mock-up villages, complete with religious sites, hotels and traffic circles, "
    "that stand in for the imaginary country of Atropia. || There the visiting units face a strong opposing force and an "
    "insurgent force at the same time, while they must also help the local people of the towns and villages in any way "
    "they can.",
    "A large training range with a resident opposing force: experience for gun units and helicopters, a Military "
    "Instructor slot, hammers and Great General points.")
TXT['HZ_SMOKEJUMPER_BASE'] = (
    "Smokejumpers are firefighters who parachute to wildfires in remote country, to reach them while they are still "
    "small. Parachuting firefighters were first tried in 1934 in Utah and in the Soviet Union, and in 1939 professional "
    "parachutists jumped into timbered, mountainous terrain in the Methow Valley of Washington and proved that the idea "
    "could work. || On 12 July 1940 Rufus Robinson and Earl Cooley made the first fire jump, at Rock Pillar in the Nez "
    "Perce National Forest, flying out of Ninemile Camp near Missoula, Montana. Permanent jump bases were set up at "
    "Winthrop, Washington, and at Ninemile in 1942, and the Ninemile operation later moved to Missoula. || Once the "
    "jumpers are down, food, water and firefighting tools are dropped to them by parachute, enough for them to work on "
    "their own for 48 hours.",
    "A base for parachuting firefighters: much less fire risk, happiness, health and a little experience for aircraft.")
TXT['HZ_SMART_CARD_WORKS'] = (
    "A smart card is a plastic card with an integrated circuit chip inside. The German engineer Helmut Groettrup first "
    "proposed putting a chip on a card, filing patents in February 1967 for a tamper-proof identification switch, and in "
    "September 1968 he and Juergen Dethloff filed further patents; in 1974 Roland Moreno patented a secured memory card. "
    "|| The first mass use of the cards was as telephone cards for French payphones from 1983, and in 1992 chips were "
    "built into all French debit cards. Because the chip can compute, smart cards came to carry cryptography: some act "
    "as cryptoprocessors that generate one-time passwords, and card systems built on public key infrastructure were "
    "deployed at large scale. || The SIM card of a mobile phone is a smart card too, and in 2015 more than ten billion "
    "smart card chips were made.",
    "A works making chip cards: hammers, gold and espionage defence. Needs power.")
TXT['HZ_EMBEDDED_SYSTEMS_WORKSHOP'] = (
    "An embedded system is a computer built into another machine to control it. One of the first recognisably modern "
    "ones was the Apollo Guidance Computer, developed around 1965 at the MIT Instrumentation Laboratory, and the D-17 "
    "guidance computer of the Minuteman missile, from 1961, was an early mass-produced one. || The first single-chip "
    "microprocessor, released in 1971, was designed for calculators and other small systems, though it still needed "
    "separate memory and support chips. By the early 1980s memory, input and output had joined the processor on one "
    "chip, the microcontroller, cheap enough to go where a general-purpose computer would cost too much. || Embedded "
    "controllers now run digital watches, home appliances, assembly lines, robots, vehicles, traffic lights and medical "
    "scanners; in 2009 an estimated 98 of every 100 microprocessors made went into embedded systems.",
    "A workshop that builds controllers into machines: hammers with a production bonus, research and an Engineer slot. "
    "Needs power.")
TXT['HZ_ASILOMAR_CONFERENCE'] = (
    "Recombinant DNA, the joining of genes from different organisms, became possible in the 1970s, and its pioneers "
    "were the first to worry about it. In 1974 the biochemist Paul Berg at Stanford held back the last step of an "
    "experiment with the monkey virus SV40 after colleagues warned of the danger; a group of leading researchers wrote to "
    "the president of the National Academy of Sciences, and a committee asked that such experiments stop until an "
    "international conference could meet. || In February 1975 about 140 professionals, mostly biologists but also "
    "lawyers and physicians, met at the conference centre at Asilomar State Beach on the Monterey Peninsula of "
    "California. They drew up voluntary guidelines: containment should be an essential part of every experimental "
    "design, and its strength should match the estimated risk. || Research then went on, and the conference is "
    "remembered for bringing the public into a scientific debate.",
    "The scientists who wrote their own safety rules: research and a research bonus, health, less disease, education, "
    "Scientist slots and Great Scientist points.")
TXT['HZ_MISSILE_TEST_RANGE'] = (
    "Guided missiles have to be fired, tracked and recovered somewhere empty and secure. In southern New Mexico the "
    "United States turned the Alamogordo Bombing and Gunnery Range of 1941 into White Sands Proving Ground on 9 July "
    "1945; seven days later the first atomic bomb was detonated at the Trinity site near its northern boundary. || After "
    "the war about 100 captured German V-2 rockets were brought to White Sands. Sixty-seven of them were fired between "
    "1946 and 1951, the first American V-2 launch rising on 16 April 1946, and two strayed off course within two weeks "
    "in May 1947. || Renamed White Sands Missile Range, it covers almost 3,200 square miles and is the largest military "
    "installation in the United States. The V-2 launching site is a national historic landmark, and the range museum "
    "shows a restored V-2.",
    "The national missile range: hammers, research, missiles built faster, a space production bonus, an Engineer slot "
    "and Great Engineer points.")
TXT['HZ_MILLER_UREY_EXPERIMENT'] = (
    "In 1952 Stanley Miller, working under the Nobel laureate Harold Urey at the University of Chicago, tried to recreate "
    "the atmosphere of the young Earth in glass. He sealed methane, ammonia and hydrogen in a five-litre flask joined to "
    "a smaller flask of boiling water, and passed a continuous electric spark between electrodes to stand for lightning. "
    "The run produced amino acids, the building blocks of proteins. || Miller's paper appeared in Science in May 1953. It "
    "supported the idea of Alexander Oparin and J. B. S. Haldane that the chemistry of the early Earth could build "
    "complex organic compounds from simple ones. || The early atmosphere is now thought to have been different, but "
    "experiments of the kind still produce amino acids, and after Miller's death in 2007 sealed vials from his original "
    "runs were found to hold more amino acids than he had reported.",
    "The spark in the flask: research and a research bonus, culture, happiness, a bonus to Great People, Great Scientist "
    "points, a Scientist slot and education.")
TXT['HZ_ASTROGEOLOGY_CENTRE'] = (
    "Astrogeology applies the methods of geology to the Moon and the planets. Eugene Shoemaker founded the Astrogeology "
    "Research Program of the United States Geological Survey on 25 August 1960, at first as a study group in Menlo Park, "
    "California. Between December 1962 and 1963 it moved to Flagstaff, Arizona, chosen for its nearness to Meteor Crater "
    "and to the volcanic craters and lava flows of the San Francisco volcanic field. || From 1963 the centre made "
    "geologic maps of the Moon and helped train the astronauts bound for it, with lectures and field trips through the "
    "1960s and early 1970s. || It went on to process data from missions across the Solar System, help choose landing "
    "sites and map the planets and their moons, and its building in Flagstaff bears Shoemaker's name.",
    "The national centre for planetary geology: research and a research bonus, Scientist and Engineer slots, Great "
    "Scientist points, culture and education.")
TXT['HZ_PLANETARY_MAPPING_OFFICE'] = (
    "Before anyone could land on the Moon, someone had to map it. In 1966 and 1967 the United States launched five Lunar "
    "Orbiter spacecraft to help choose landing sites for Apollo. Each carried a dual-lens camera that exposed 70 mm film, "
    "developed it on board, scanned it and sent the images back to Earth. || All five missions succeeded, and 99 parts in "
    "a hundred of the lunar surface were photographed at a resolution of 60 metres or better. Lunar Orbiter 1 also took "
    "the first picture of the Earth rising over the Moon, in August 1966. || The photographs became the base for the "
    "geologic maps of the Moon drawn by planetary geologists, such as those of the astrogeology centre set up at "
    "Flagstaff in 1963, and later missions have let mapping offices chart the planets and their moons in the same way.",
    "An office drawing maps of other worlds: research, culture, gold and education.")
TXT['HZ_MURAL_ARTS_CENTRE'] = (
    "In 1984 Philadelphia's Anti-Graffiti Network looked for a way to turn graffiti writers toward other art. Several "
    "taggers were given the choice of going to jail or joining a new programme to beautify the city, and in 1986 the "
    "Mural Arts Project was founded as a division of the network to bring professional artists and prosecuted graffiti "
    "writers together to paint murals. || Renamed Mural Arts Philadelphia in 2016, it has helped create more than 4,000 "
    "murals and calls itself the nation's largest public art programme; about 2,000 can still be seen on the city's "
    "walls. It employs more than 300 artists at least part-time and hires more than 100 prosecuted graffiti writers a "
    "year. || It works with community groups, involves children in painting the murals, and also maintains the murals "
    "already on the walls.",
    "A public art programme on the city's walls: culture, happiness, an Artist slot and a little less crime.")
TXT['HZ_MATERIALS_RESEARCH_LABORATORY'] = (
    "The transistor and the laser came out of industrial laboratories such as Bell Laboratories, where physicists, "
    "chemists and engineers studied solids side by side. In the years after Sputnik the United States set out to build "
    "the same kind of interdisciplinary work into its universities. || On 11 July 1960 the Advanced Research Projects "
    "Agency announced three Interdisciplinary Laboratories for the solid state and materials sciences, at Cornell "
    "University, the University of Pennsylvania and Northwestern University; eight more followed in 1961 and a twelfth "
    "in 1962. || In 1970 the decision was taken to move the laboratories to the National Science Foundation, which ran "
    "them as Materials Research Laboratories from 1972 and as Materials Research Science and Engineering Centers from "
    "1994. Their impact on the training of students was significant.",
    "A university laboratory for materials: research, hammers and a little education. Needs power.")
TXT['HZ_MACHINERY_RING'] = (
    "Farm machinery grew bigger and dearer after the Second World War, and many family farms could not afford the "
    "investment alone. In 1958 the agricultural scientist Erich Geiersberger founded the first machinery ring, or "
    "Maschinenring, at Buchhofen in Lower Bavaria. The principle was simple: the farms of a district share their "
    "machines, so that each machine works more days in the year, and the ring arranges the work. || The idea spread first "
    "through Bavaria and then across Germany, and Austria's first ring was founded at Andorf in 1961. The rings grew from "
    "agencies for machinery into networks that arrange labour and services of every kind between farms. || Germany now "
    "has about 230 regional machinery rings with 178,000 member farms, joined in a federal association.",
    "Farmers sharing their machines: food with a food bonus, and hammers.")
TXT['HZ_LASER_WELDING_LINE'] = (
    "The first laser worked on 16 May 1960 at the Hughes Research Laboratories in California, using a flashlamp-pumped "
    "ruby crystal, and in 1964 the carbon-dioxide laser became the first high-power continuous gas laser, later one of "
    "the most widely used in industry. || Industry soon put the beam to work. In 1965 a production laser drilled holes in "
    "diamond dies, in 1967 British engineers pioneered laser-assisted oxygen jet cutting of metals, and in the early "
    "1970s lasers were cutting titanium for aerospace. || In laser beam welding a concentrated beam melts a narrow, deep "
    "keyhole along the seam, giving deep welds at high speed. The process suits automated work in high volume and to "
    "close tolerances, in aeronautics and above all in the automotive industry, where it is dominant.",
    "An automated line of laser welders: hammers with a production bonus, tracked vehicles built faster and a little "
    "air pollution. Needs power.")
TXT['HZ_ELECTORAL_REFORM_SOCIETY'] = (
    "The politician John Lubbock founded the Proportional Representation Society in January 1884, with "
    "early members such as Charles Dodgson, "
    "better known as Lewis Carroll, and Thomas Hare, inventor of the single transferable vote; its first aim, to write "
    "proportional representation into the British reform acts of 1884 and 1885, failed. || With its Irish sister "
    "society it won the single transferable vote for local and then national elections in Ireland, and before the Irish "
    "local elections of 1920, the first under the system, the authorities asked it to help educate the voters. || "
    "Enid Lakeman joined it as research secretary in 1946, and in 1958 it became the Electoral Reform Society. Under "
    "Lakeman, its director from 1960, it twice led the campaign that kept the system in Ireland when "
    "referendums in 1959 and 1968 proposed a return to first-past-the-post, and when the single transferable vote came "
    "to Northern Ireland in 1973 it was called on to help teach it.",
    "The society for fair voting: happiness, culture, gold, Great Statesman points and a Lawyer slot.")
TXT['HZ_DESKTOP_PUBLISHING_BUREAU'] = (
    "Until the 1980s, setting pages for print meant expensive phototypesetting equipment and specialist operators. "
    "Desktop typesetting arrived with the TeX system in 1978 and 1979, but the desktop publishing market took off in "
    "1985: in January a laser printer came out for a personal computer launched the year before, and in July a "
    "page-layout program followed that soon became the standard tool. The very term desktop publishing was coined to "
    "stress how small and affordable the new equipment was. || With a personal computer, a laser printer and a layout "
    "program that showed on screen what would appear on paper, anyone could set documents for small-scale local "
    "printing as well as for large-scale publishing, and a desktop publishing bureau would do it for those without "
    "the machines.",
    "A bureau setting pages on computers: gold, culture, research and a little education. Needs power.")
TXT['HZ_CANADA_GIS'] = (
    "Canada is vast, and in the early 1960s its government set out to learn what its land could be used for. The Canada "
    "Land Inventory, headed by Lee Pratt, was charged with mapping all the commercially productive areas of the country "
    "for agriculture, forestry, wildlife and recreation under the same classifications. Roger Tomlinson, of an aerial "
    "survey company in Ottawa, saw that computers could do the work, and after the two men met in 1962 the government "
    "began building the Canada Geographic Information System, with IBM providing the programming. || CGIS stored and "
    "analysed the inventory's land data and could break the national data down by province, for land-use management and "
    "environmental monitoring. Tomlinson is credited with coining the term geographic information system. || CGIS ran "
    "until the late 1980s, and in the early 1990s volunteers rescued its data from the old computer tapes.",
    "The first national land inventory by computer: food with a food bonus, hammers, research, gold, happiness, health, "
    "an Engineer slot, Great Statesman points and a little education.")
TXT['HZ_VIDEOCONFERENCE_STUDIO'] = (
    "Seeing the person at the other end of the line is an old dream. Between 1936 and 1940 the German post office ran a "
    "videotelephone network linking Berlin and several other cities by coaxial cable. "
    "In the United States the Picturephone was shown at the New York World's Fair in 1964 and launched "
    "as a commercial service in 1970, but with only a few hundred sets in the world it was a commercial failure. || In "
    "Britain the Post Office chose shared studios instead. Its Confravision service, launched in 1971, linked studios in "
    "London, Birmingham, Bristol, Manchester and Glasgow by 1972. Each studio seated five participants, up to three "
    "sites could be joined at once, and experimental links to Sweden and the "
    "Netherlands followed in 1975. || Digital video compression later cut the bandwidth needed, and videoconferencing "
    "let people in distant places meet at short notice, saving the time and money of travel.",
    "A studio for meetings at a distance: an extra trade route, gold, research, espionage and a hammer. Needs power.")
TXT['HZ_AIR_AMBULANCE_BASE'] = (
    "The first recorded British air ambulance flight came in 1917 in the Ottoman Empire, when a soldier of the Camel "
    "Corps who had been shot in the ankle was flown to hospital in 45 minutes. In 1928 the Flying Doctor Service, later "
    "the Royal Flying Doctor Service, began to serve the remote Australian outback, and helicopters carried the wounded "
    "in the Korean and Vietnam wars. || On 1 November 1970 the first permanent civil air ambulance helicopter, "
    "Christoph 1, went into service at the Harlaching hospital in Munich. Its success spread the idea quickly across "
    "Germany, and by 2007 there were about 80 helicopters named after Saint Christopher. || Behind the speed lies the "
    "golden hour, the disputed theory that patients with major trauma should reach a specialist trauma centre as "
    "quickly as possible.",
    "A rescue helicopter base: health, happiness, faster healing for units in the city and a Doctor slot.")
TXT['HZ_QUICK_COUNT_CENTRE'] = (
    "A quick count checks an election by projecting its result from a sample of polling stations. In a parallel vote "
    "tabulation, observers watch the voting and the counting at a representative random sample of stations, collect "
    "the official results posted there and tabulate them on their own, parallel to the election authorities. Because "
    "the sample is random, statistics lets them estimate each party's share and the turnout, and see whether the "
    "official count agrees. || The Philippine National Citizen Movement for Free Elections pioneered the method. In the "
    "presidential election of 1986 it tried to mirror the official count of all 90,000 polling stations, gathered "
    "results from most of them, and helped to uncover massive vote-counting fraud attempted by supporters of Marcos. || "
    "Quick counts are now a regular part of elections in Indonesia, Mexico and Bolivia.",
    "An independent count of the vote: culture, espionage, research, happiness and a little less crime.")

PLACEHOLDER = ('Placeholder text for the Civilopedia of this building, written before the facts were fetched; it is '
               'replaced by the real text in the texts step of the batch. ' * 5,
               'Placeholder strategy line.')
BREAKS = {}

for b in ITEMS:
    p, s = TXT.get(b['key'], PLACEHOLDER)
    p = p.strip()
    for ph in BREAKS.get(b['key'], []):
        assert p.count(' ' + ph) == 1, (b['key'], ph)
        p = p.replace(' ' + ph, W.PARA + ph)
    if b['key'] not in TXT:
        p = p.replace('batch. Placeholder', 'batch.' + W.PARA + 'Placeholder', 1)
    b['pedia'], b['strategy'] = p, s

if __name__ == '__main__':
    W.write_all(BATCH, TITLE, ITEMS, ROOT)
