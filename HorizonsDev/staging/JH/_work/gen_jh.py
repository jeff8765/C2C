# -*- coding: ascii -*-
"""Generator for Horizons batch JH (round 14 "Cavalcade"): the thread "the Tide" - the sea's level and its floor.

    python gen_jh.py

ONE table (below) holds every name, number and text of the batch. It writes (through emit_r14t.py, which holds no
names, numbers or texts): Modules/Horizons/Horizons_JH_CIV4BuildingInfos.xml (10 ordinary, 2 World Wonders,
capstone), XML/GameText/Modules/Horizons/Horizons_JH_CIV4GameText.xml, techs_JH.tsv, art_JH.tsv.
Prices: content/r14/tools/cost_r14.py at every run. Never hand-edit the XML.
Pattern: HZ/staging/RK/_work/gen_rk.py; sister batches JI, JP. Sources: notes_JH.md section 4.
"""
import os, sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import emit_r14t as X  # noqa: E402
from emit_r14t import (EARTH, commerce, yields, blist, gbec, amount, domain_xp, domain_prod, heal)  # noqa: E402

CODE, TITLE = 'JH', 'the Tide'
PLAN = X.plan_techs(CODE)
TT, HS, ES, SA = ('TECH_HZ_TIDE_TABLES', 'TECH_HZ_HYDROGRAPHIC_SURVEY', 'TECH_HZ_ECHO_SOUNDING',
                  'TECH_HZ_SATELLITE_ALTIMETRY')
NAVAL = 'UNITCOMBAT_HEALS_AS_NAVAL'                          # as the live Tide Gauge Station
COAST = [('bWater', 1)]

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[TT] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:4;FLAVOR_SCIENCE:2;FLAVOR_GROWTH:1', '',
    'Isaac Newton, Philosophiae Naturalis Principia Mathematica (1687), Book III, Proposition XXIV, Theorem XIX, '
    'trans. Andrew Motte (1729); wording checked by the reviewer in the first American edition (New York: Adee, 1848), '
    'archive.org bub_gb_KaAIAAAAIAAJ (fetched 2026-12-05; replaces a Galileo line whose Drake translation could not be '
    'seen in print)',
    "Sailors knew long before any theory that the tide follows the Moon. The Venerable Bede, in The Reckoning of Time, "
    "tied the twice-daily tides and the cycle of spring and neap tides to the Moon and noted that the hour of high water "
    "changes along a single coast. In 1546 Guillaume Brouscon of Le Conquet in Brittany published almanacs that "
    "English, French and Breton sailors used to find the direction of the tidal streams and the height of the tide "
    "from the age of the Moon. The causes stayed in dispute: in 1609 Johannes Kepler put the tides down to the pull of "
    "the Moon, while Galileo, in his Discourse on the Tides of 1616, mocked that idea and explained them by the motion "
    "of the Earth. Isaac Newton's Principia of 1687 gave the first correct account of the tidal force. A tide table "
    "gives the daily times and heights of high and low water for a standard port; smaller ports are worked out from "
    "it by fixed differences.",
    '"That the flux and reflux of the sea arise from the actions of the sun and moon." - Isaac Newton, Principia, '
    '1687',
    "Tide Tables bring the Tide Almanac Printer, the Harbour Tide Pole and the Bar Pilots' Lookout for coastal cities.",
    'A small printed almanac page with a crescent moon and a column of times beside a wavy waterline. Cream paper, '
    'black type and sea blue.')
TECHS[HS] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:4;FLAVOR_GOLD:3;FLAVOR_MILITARY:1', '',
    'Psalm 107, verses 23-24, King James Version (1611), text at en.wikisource.org "Bible (King James)/Psalms" '
    '(fetched 2026-12-05)',
    "For centuries a survey of the sea meant a lead on a marked line or a sounding pole, each depth read by hand and "
    "placed on the chart by sextant angles to marks on shore. States began to collect and publish the results. France "
    "had a naval chart office, the Depot des cartes et plans de la Marine, from 1720. In 1795 King George III ordered "
    "the Admiralty to appoint a Hydrographer, and Alexander Dalrymple, who had made charts for the East India Company, "
    "gathered and catalogued the charts the navy already held; his first chart as Hydrographer, of Quiberon Bay, "
    "appeared in 1800. From 1821 the office sold its charts to the public, and under Francis Beaufort it brought out "
    "official tide tables in 1833. By 1855 its catalogue listed 1,981 charts. In the 1860s William Thomson, later Lord "
    "Kelvin, began to break the tide at each port into harmonic parts that could be measured and predicted.",
    '"They that go down to the sea in ships, that do business in great waters; These see the works of the LORD, and his '
    'wonders in the deep." - Psalm 107',
    "Hydrographic Survey brings the Chart Depot, the Survey Sloop Yard, the Harbour Datum Office, the Tidal Institute, "
    "the Hydrographic Office and the Kelvin Tide-Predicting Machine.",
    'A lead weight on a marked line hanging over a chart with depth numbers and a coastline. Grey lead, cream paper '
    'and navy blue.')
TECHS[ES] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:4;FLAVOR_MILITARY:2;FLAVOR_GROWTH:1', '',
    'Job 38:16, King James Version (1611), text at en.wikisource.org "Bible (King James)/Job" (fetched 2026-12-05)',
    "An echo sounder sends a pulse of sound down from the ship and times its return from the sea floor; half that time "
    "multiplied by the speed of sound in water, about one and a half kilometres a second, gives the depth. The German "
    "inventor Alexander Behm was granted a patent for echo sounding on 22 July 1913, and one of the first commercial "
    "sets went to sea on a liner in 1924. The German Meteor expedition of 1925 to 1927 zigzagged across the South "
    "Atlantic between Africa and South America and made some 67,000 soundings, the first detailed survey of that ocean "
    "floor; it showed that the Mid-Atlantic Ridge runs on through the South Atlantic into the Indian Ocean. Its leader, "
    "the oceanographer Alfred Merz, died during the voyage. From the 1930s single-beam echo sounders entered the "
    "survey service and gathered depths along lines far faster than the lead.",
    '"Hast thou entered into the springs of the sea? or hast thou walked in the search of the depth?" - Job 38:16',
    "Echo Sounding brings the Echo Sounding Survey Base and the Storm Surge Warning Centre.",
    'A ship in profile above a jagged sea floor, with curved sound pulses going down and echoing back. Dark blue, '
    'white arcs and sandy brown.')
TECHS[SA] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:5;FLAVOR_GROWTH:1;FLAVOR_GOLD:1', '',
    'Walter Munk, testimony to the U.S. Commission on Ocean Policy, San Pedro, California, 18 April 2002; wording '
    'checked by the reviewer in the statement PDF, govinfo.library.unt.edu/oceancommission/meetings/apr18_19_02/'
    'munk_statement.pdf (fetched 2026-12-05)',
    "Satellite geodesy began soon after Sputnik in 1957, when the tracking of the first satellites gave the flattening "
    "of the Earth. A radar altimeter on a satellite times a microwave pulse to the sea and back; once tides, winds and "
    "currents are removed and the orbit is known precisely, the height of the sea surface shows the geoid, and its "
    "hills and valleys show the currents. Seasat, launched on 27 June 1978, was the first satellite built to observe "
    "the oceans and carried such an altimeter; it worked only until 10 October of that year. The United States Navy "
    "launched Geosat on 12 March 1985 on a secret mission to map the marine gravity field; its data for the whole "
    "ocean were released in July 1995 and used to estimate the depth of the sea floor everywhere. TOPEX/Poseidon "
    "followed in 1992, and the Jason satellites carried the record on from 2001.",
    '"I consider this the most successful ocean experiment of all times." - Walter Munk, on TOPEX/Poseidon, 2002',
    "Satellite Altimetry brings the Altimetry Data Centre and TOPEX/Poseidon.",
    'A strip of sea surface seen edge-on, swelling in coloured hills and hollows, with a thin vertical measuring '
    'line touching its crest. Red, yellow, deep blue and white.')

# ---------------------------------------------------------------- buildings
SPEC = []


def B(**k):
    k.setdefault('cats', EARTH)
    k.setdefault('gp', None)
    k.setdefault('nuke', False)
    k.setdefault('props', [])
    SPEC.append(k)


ALMANAC, POLE, LOOKOUT, DEPOT, SLOOP, DATUM, INSTITUTE, ECHO, SURGE, ALTI = (
    'BUILDING_HZ_TIDE_ALMANAC_PRINTER', 'BUILDING_HZ_HARBOUR_TIDE_POLE', 'BUILDING_HZ_BAR_PILOTS_LOOKOUT',
    'BUILDING_HZ_CHART_DEPOT', 'BUILDING_HZ_SURVEY_SLOOP_YARD', 'BUILDING_HZ_HARBOUR_DATUM_OFFICE',
    'BUILDING_HZ_TIDAL_INSTITUTE', 'BUILDING_HZ_ECHO_SOUNDING_SURVEY_BASE', 'BUILDING_HZ_STORM_SURGE_WARNING_CENTRE',
    'BUILDING_HZ_ALTIMETRY_DATA_CENTRE')

# ------------------------------------------------------------------ Tide Tables (Renaissance)
B(key='HZ_TIDE_ALMANAC_PRINTER', kind='REG', name='Tide Almanac Printer', tech=TT, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), gates=COAST,
  eff=[('CommerceChanges', commerce(1, 1)), ('iTradeRouteModifier', 5), ('HealUnitCombatTypes', heal([(NAVAL, 3)]))],
  props=[('EDUCATION', 1)], flav=[('GOLD', 3), ('SCIENCE', 1)], into=(INSTITUTE, HS),
  summary='+1 gold, +1 research, +5 percent trade route yield, ships heal faster (HEALS_AS_NAVAL +3), education 1; '
          'coastal; becomes the Tidal Institute at Hydrographic Survey',
  pedia="A small printing shop in a port turned the tide into a book a sailor could carry. Its almanac gave, day by "
        "day, the hour of high water and the height of the tide, with the phases of the Moon, the times of spring "
        "and neap tides and the direction of the streams off the coast. Guillaume Brouscon of Le Conquet printed such "
        "almanacs in Brittany in the 1540s, with tidal diagrams according to the age of the Moon, and they were used "
        "by English, French and Breton sailors. The printer sold them to masters, pilots and fishermen, and every year the tables had "
        "to be set again for the new year.",
  strategy="Printed tables of high water add a little gold and research, trade route income and faster repair of ships "
           "to a coastal city; the printer later becomes the Tidal Institute.",
  icon='A wooden hand press with a sheet showing a moon and rows of times, a ship\'s mast through the window. Brown '
       'wood, cream paper and blue.')

B(key='HZ_HARBOUR_TIDE_POLE', kind='REG', name='Harbour Tide Pole', tech=TT, adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 1),
  gates=COAST, eff=[('CommerceChanges', commerce(2))], flav=[('GOLD', 3)], into=(DATUM, HS),
  summary='+2 gold; coastal; becomes the Harbour Datum Office at Hydrographic Survey',
  pedia="Until about 1830 the level of the sea was measured with a simple pole or tide staff, marked in feet or "
        "inches and set up on a quay where the water could be read. A watchman noted the height at fixed hours or "
        "signalled from it when there was water enough over the sill of a dock or the bar of the harbour, so that "
        "ships knew when they could come in or leave. Records of such readings are the oldest series of sea level "
        "we have; at Amsterdam they go back to 1700.",
  strategy="A marked staff and a watchman on the quay tell ships when the water serves and bring a coastal city gold; "
           "the pole later becomes the Harbour Datum Office.",
  icon='A tall black and white striped pole standing in green harbour water beside a stone quay. Black, white and '
       'green.')

B(key='HZ_BAR_PILOTS_LOOKOUT', kind='REG', name="Bar Pilots' Lookout", tech=TT, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), gates=COAST,
  eff=[('CommerceChanges', commerce(1)), ('iTradeRouteModifier', 10), ('iForeignTradeRouteModifier', 5)],
  flav=[('GOLD', 4)],
  summary='+1 gold, +10 percent trade route yield, +5 percent foreign trade route yield; coastal',
  pedia="A maritime pilot is a mariner with special knowledge of a dangerous or crowded waterway, such as a harbour "
        "or a river mouth, who boards an arriving ship and guides it in. Where a sand bar lay across the entrance, "
        "a ship could only cross it near high water, so the pilots kept watch on the shore for arriving sails and "
        "for the tide, and pilot boats were built to reach incoming ships quickly. Harbour masters came to require licensed and insured pilots and obliged incoming ships to take one on "
        "board.",
  strategy="Licensed pilots who take ships over the bar at the right tide add trade route income to a coastal city.",
  icon='A small wooden lookout tower on dunes over a river mouth, a pilot boat with a red sail beyond. Sand, brown '
       'and red.')

# ------------------------------------------------------------------ Hydrographic Survey (Renaissance)
B(key='HZ_CHART_DEPOT', kind='REG', name='Chart Depot', tech=HS, adv='ADVISOR_SCIENCE', sizes=(1, 1, 1, 1),
  gates=COAST, eff=[('CommerceChanges', commerce(0, 2)), ('DomainFreeExperiences', domain_xp([('SEA', 2)]))],
  props=[('EDUCATION', 1)], flav=[('SCIENCE', 3), ('MILITARY', 1)],
  summary='+2 research, sea units +2 experience, education 1; coastal',
  pedia="A chart depot gathered the work of the surveying ships, checked it against the older charts and turned it "
        "into printed charts; by 1797 the Admiralty office had three copper-plate engravers and a printer. When Alexander Dalrymple became Hydrographer of "
        "the Admiralty in 1795, his first task was to bring together and catalogue the charts the navy already held. "
        "The depot also issued sailing directions and notices to mariners. By 1855 the British office had issued "
        "64,000 copies of its charts to the Royal Navy, and from 1821 it also sold them to the public.",
  strategy="Charts engraved and issued from the depot add research and give ships built in a coastal city "
           "experience. Two of them are needed for the Hydrographic Office.",
  icon='Rolled and flat sea charts in pigeonholes with a copper engraving plate on a table. Copper, cream and navy '
       'blue.')

B(key='HZ_SURVEY_SLOOP_YARD', kind='REG', name='Survey Sloop Yard', tech=HS, adv='ADVISOR_MILITARY', sizes=(1, 1, 1, 1),
  gates=COAST,
  eff=[('YieldChanges', yields(0, 1)), ('DomainProductionModifiers', domain_prod([('SEA', 10)])),
       ('DomainFreeExperiences', domain_xp([('SEA', 1)]))],
  flav=[('MILITARY', 2), ('PRODUCTION', 2), ('SCIENCE', 1)],
  summary='+1 production, +10 percent production of sea units, sea units +1 experience; coastal',
  pedia="Surveys were made from small, handy ships that could work close inshore, and their boats did most of the "
        "sounding. A survey yard fitted them out with leads and lines, sounding machines, boats, sextants and "
        "chronometers. From 1802 many ships carried the sounding machine of the clockmaker Edward Massey, a rotor fixed "
        "to the lead that turned a dial as it sank and locked when it struck bottom. A lead armed with tallow brought "
        "up sand, shells or mud from the bottom, which were marked on the chart. HMS Beagle, which carried Charles "
        "Darwin, was one such survey ship.",
  strategy="Fitting out small ships with leads, boats and instruments makes sea units cheaper and more experienced in a "
           "coastal city.",
  icon='A small two-masted ship on a slipway with a sounding lead and coiled line on the quay. Brown wood, white '
       'canvas and grey.')

B(key='HZ_HARBOUR_DATUM_OFFICE', kind='REG', name='Harbour Datum Office', tech=HS, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 1), gates=COAST,
  eff=[('CommerceChanges', commerce(1, 2))], props=[('HZ_PREPAREDNESS', 2)], flav=[('SCIENCE', 3), ('GOLD', 2)],
  summary='+1 gold, +2 research, preparedness 2; coastal; successor of the Harbour Tide Pole',
  pedia="Around 1830 the tide pole gave way to the self-recording gauge: a mechanical float in a stilling well, a pipe "
        "that calmed the waves, recorded the level of the water continuously, day and night. From such records a harbour office fixed its chart datum, the low-water level from which the depths "
        "on its charts and the heights in its tide tables are counted. Long records of sea level also showed which "
        "tides ran dangerously high, and they became the base for flood warnings and for measuring the slow rise of "
        "the sea.",
  strategy="The self-recording gauge and the harbour datum add research and gold and prepare a coastal city for "
           "floods; the office takes over from the Harbour Tide Pole. Two of them are needed for the Hydrographic "
           "Office.",
  icon='A small stone hut on a pier with a clock drum and a pen drawing a wavy line on paper. Grey stone, white '
       'paper and black ink.')

B(key='HZ_TIDAL_INSTITUTE', kind='REG', name='Tidal Institute', tech=HS, adv='ADVISOR_SCIENCE', sizes=(1, 1, 1, 1),
  gates=COAST, eff=[('CommerceChanges', commerce(1, 2)), ('iTradeRouteModifier', 10)], props=[('EDUCATION', 2)],
  flav=[('SCIENCE', 3), ('GOLD', 3)],
  summary='+1 gold, +2 research, +10 percent trade route yield, education 2; coastal; successor of the Tide Almanac '
          'Printer',
  pedia="Harmonic analysis broke the tide at a port into constituents, each a regular rise and fall with its own "
        "period set by the Moon and the Sun and its own local strength and timing. A tidal institute took a year or "
        "more of gauge records, worked out these harmonic constants and from them predicted the tides for years "
        "ahead. William Thomson introduced the method in the 1860s, George Darwin extended it, and his symbols for "
        "the constituents are still in use. Institutes of this kind supplied the official tide tables of many "
        "countries, and their predictions were kept secret for the landings of the Second World War.",
  strategy="Harmonic constants for every port add research, gold and trade route income to a coastal city; the "
           "institute takes over from the Tide Almanac Printer.",
  icon='A red-brick institute building on a sea wall with a large round tide-clock dial on its front showing a '
       'single hand. Red brick, white and sea green.')

B(key='HZ_KELVIN_TIDE_PREDICTING_MACHINE', kind='WW', name='Kelvin Tide-Predicting Machine', tech=HS,
  adv='ADVISOR_SCIENCE', sizes=(2, 0, 2, 3), gates=[('bWater', 1), ('iPrereqPopulation', 8),
                                                    ('PrereqInCityBuildings', blist([INSTITUTE]))],
  eff=[('CommerceChanges', commerce(2, 4)), ('CommerceModifiers', commerce(0, 10)), ('iTradeRouteModifier', 10),
       ('GlobalBuildingExtraCommerces', gbec([(INSTITUTE, (0, 1))]))],
  gp=('UNIT_SCIENTIST', 2), props=[('EDUCATION', 3), ('TOURISM', 2)], flav=[('SCIENCE', 5), ('GOLD', 3)], nuke=True,
  summary='+2 gold, +4 research, +10 percent research, +10 percent trade route yield, every Tidal Institute +1 '
          'research, Great Scientist points, education 3, tourism 2; coastal; needs pop 8 and a Tidal Institute',
  pedia="The first tide-predicting machine was designed in 1872 and 1873 by William Thomson, later Lord Kelvin, with "
        "Edward Roberts of the Nautical Almanac Office, who calculated its ratios, and Alexander Lege, who built it. "
        "It combined ten tidal constituents. Each was a crank turning at its own speed and moving a pulley up and "
        "down; one cord running over and under all the pulleys added their motions together, and a pen on its end "
        "drew the tide on a moving band of paper. Its larger successors of 1876 and 1879 could plot a year of tides for "
        "a port in about four hours. Such machines made the official tide tables until the 1960s, and the first "
        "is kept in the Science Museum in London.",
  strategy="The brass calculator that draws a year of tides for any port brings research, gold, trade route income "
           "and Great Scientists, and every Tidal Institute you own works harder. It needs a Tidal Institute in a "
           "coastal city.",
  icon='A large brass and wood machine with a row of pulleys, gear wheels and a pen tracing a wave on a paper roll. '
       'Brass, dark wood and cream.',
  splash='A Victorian laboratory around 1873: a long mahogany table carries a brass machine with ten pulleys on cranks '
         'and gear trains, one fine cord running over them all to a pen that draws an irregular tidal curve on a '
         'moving paper band; a bearded scientist in a frock coat turns the handle while an assistant checks a ledger '
         'of tide tables, a window showing a harbour at low water. Brass, mahogany, cream paper and grey light.')

B(key='HZ_CAPSTONE_TIDE', kind='NW', name='Hydrographic Office', tech=HS, adv='ADVISOR_SCIENCE', capstone='TIDE',
  sizes=(1, 0, 0, 2),
  # capstone rule (PRIMER 4.2, tools/capstone_plan.py): value >= 1.5 x Renaissance 4.07 x own iCost / 1000 (ordinary
  # prerequisites that never obsolete)
  gates=[('PrereqAmountBuildings', amount([(DEPOT, 2), (DATUM, 2)])), ('bForceNoPrereqScaling', 1)],
  eff=[('CommerceChanges', commerce(1, 1)),
       ('GlobalBuildingExtraCommerces', gbec([(DEPOT, (0, 2)), (DATUM, (1,)), (LOOKOUT, (1,))]))],
  flav=[('SCIENCE', 4), ('GOLD', 2)],
  summary='capstone: every Chart Depot +2 research, every Harbour Datum Office and Bar Pilots\' Lookout +1 gold; '
          '+1 gold, +1 research; needs 2 Chart Depots and 2 Harbour Datum '
          'Offices (not scaled by map size)',
  pedia="A hydrographic office is a state's chart maker: it plans the surveys of its coasts, keeps the results, "
        "publishes the nautical charts, sailing directions, tide tables and notices to mariners, and keeps them up to "
        "date. France had one, the Depot des cartes et plans de la Marine, from 1720. Britain followed in 1795, when "
        "Alexander Dalrymple was appointed the first Hydrographer of the Admiralty on the order of King George III. In "
        "1819 the British office agreed with Denmark to exchange charts, thought to be its earliest formal "
        "arrangement with a foreign office. Today the national offices work together in the International Hydrographic "
        "Organization.",
  strategy="The national chart office makes every Chart Depot you own more useful for research. It needs two Chart "
           "Depots and two Harbour Datum Offices in your empire.",
  icon='A classical government building on a quay with an anchor and a chart rolled over the door. Grey stone, '
       'navy blue and gold.',
  splash='The chart office of a naval power around 1800: in a long room with tall windows on a harbour, engravers bend '
         'over copper plates, clerks file charts in wooden pigeonholes and a gray-haired hydrographer studies a fresh '
         'survey of a rocky bay, a globe and a ship model beside him. Copper, cream paper, dark wood and navy blue.')

# ------------------------------------------------------------------ Echo Sounding (Atomic)
B(key='HZ_ECHO_SOUNDING_SURVEY_BASE', kind='REG', name='Echo Sounding Survey Base', tech=ES, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2), gates=COAST,
  eff=[('CommerceChanges', commerce(1, 4)), ('DomainFreeExperiences', domain_xp([('SEA', 2)]))],
  props=[('EDUCATION', 2)], flav=[('SCIENCE', 4), ('MILITARY', 2)],
  summary='+1 gold, +4 research, sea units +2 experience, education 2; coastal',
  pedia="An echo sounding survey base kept the ships, launches and instruments that measured the sea floor by sound. "
        "Single-beam echo sounders entered survey work in the 1930s and recorded the depth below the ship continuously "
        "along lines a fixed distance apart, far faster than the lead. Between the lines the sounder saw nothing, so "
        "the base also worked with wire drags, a wire towed between two boats at a set depth, to make sure that no "
        "wreck or rock was missed. Its profiles of the bottom served navigation, fishing, the laying of cables and "
        "pipelines, and the navy.",
  strategy="Ships that profile the sea floor by echo add research and give ships built in a coastal city experience.",
  icon='A low grey harbour building with a radio mast and two small survey launches moored at its slipway. Grey, '
       'white and dark blue.')

B(key='HZ_STORM_SURGE_WARNING_CENTRE', kind='REG', name='Storm Surge Warning Centre', tech=ES, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=COAST,
  eff=[('CommerceChanges', commerce(0, 1)), ('iHealth', 1), ('iHappiness', 1)], props=[('HZ_PREPAREDNESS', 5)],
  flav=[('GROWTH', 3), ('SCIENCE', 1)],
  summary='+1 research, +1 health, +1 happiness, preparedness 5; coastal',
  pedia="On the night of 31 January 1953 a severe storm drove the North Sea onto the coasts of the Netherlands, "
        "Belgium and England at the time of a high spring tide. More than 2,000 people died on land, 1,836 of them in "
        "the Netherlands and 307 in England. A warning had been broadcast, but radio stations in the Netherlands then "
        "went off the air for the night and the warning did not reach the threatened area in time. The Netherlands "
        "built the Delta Works, and today the Netherlands, the United Kingdom, Spain and the United States run special "
        "storm surge warnings for their most threatened coasts, built on tide predictions and weather forecasts.",
  strategy="Tide predictions and weather forecasts combined give a coastal city warning of floods and make it "
           "healthier and happier.",
  icon='A coastal control room with a map of the sea and a red warning light, a storm wave beyond the window. Dark '
       'blue, red and white.')

# ------------------------------------------------------------------ Satellite Altimetry (Atomic)
B(key='HZ_ALTIMETRY_DATA_CENTRE', kind='REG', name='Altimetry Data Centre', tech=SA, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 1), gates=[('PrereqInCityBuildings', blist(['BUILDING_LABORATORY']))],
  # reviewer: upkeep as the live Atomic laboratories (Electron Microscope Suite -8, Radiocarbon Laboratory -10)
  eff=[('CommerceChanges', commerce(-4, 3)), ('CommerceModifiers', commerce(0, 10))], props=[('EDUCATION', 3)],
  flav=[('SCIENCE', 5), ('GOLD', 1)],
  summary='-4 gold, +3 research, +10 percent research, education 3; needs a Laboratory',
  pedia="An altimetry data centre turns the timed radar echoes of a satellite into a map of the sea surface. It "
        "computes the satellite's orbit as precisely as it can, corrects each echo for the air, the waves and the "
        "tides, and sets the heights against the geoid to show currents, eddies and the slow rise of sea level. The "
        "same data, freed from the ocean currents, show the gravity of seamounts and trenches and so the depth of the "
        "sea floor. The results serve climate research, hurricane forecasting, fisheries management and the routing of "
        "ships.",
  strategy="Turning radar echoes from orbit into maps of the sea adds research to a city with a Laboratory.",
  icon='Rows of computer racks before a big screen showing a colourful map of ocean heights. Grey, rainbow colours '
       'and black.')

B(key='HZ_TOPEX_POSEIDON', kind='WW', name='TOPEX/Poseidon', tech=SA, adv='ADVISOR_SCIENCE', sizes=(2, 0, 2, 3),
  gates=[('iPrereqPopulation', 12), ('PrereqInCityBuildings', blist([ALTI]))],
  eff=[('CommerceChanges', commerce(4, 12)), ('CommerceModifiers', commerce(0, 15)), ('iHealth', 2),
       ('GlobalBuildingExtraCommerces', gbec([(ALTI, (0, 2))]))],
  gp=('UNIT_SCIENTIST', 3), props=[('EDUCATION', 6), ('TOURISM', 3), ('HZ_PREPAREDNESS', 5)],
  flav=[('SCIENCE', 6), ('GROWTH', 2)], nuke=True,
  summary='+4 gold, +12 research, +15 percent research, +2 health, every Altimetry Data Centre +2 research, Great '
          'Scientist points, education 6, tourism 3, preparedness 5; needs pop 12 and an Altimetry Data Centre',
  pedia="TOPEX/Poseidon was a joint satellite mission of the American and French space agencies to map the topography "
        "of the ocean surface. Launched from Kourou on 10 August 1992, it carried two radar altimeters sharing one "
        "antenna, and from 1,330 kilometres up it measured the height of 95 percent of the ice-free ocean to about "
        "3.3 centimetres. Planned for three years, it returned more than ten years of data: it mapped the global tides "
        "for the first time, followed El Nino and La Nina, measured the rise of sea level and the heat stored in the "
        "upper ocean, and improved the knowledge of the Earth's gravity field. It stopped in October 2005.",
  strategy="The satellite that measured the level of every ocean brings research, Great Scientists and health, and "
           "every Altimetry Data Centre you own works harder. It needs an Altimetry Data Centre in the city.",
  icon='A boxy satellite with a large dish pointing down and a long solar panel over a blue ocean globe. Gold foil, '
       'blue and white.',
  splash='Earth seen from orbit in 1992: a boxy satellite wrapped in gold foil, with one long solar panel and a large '
         'dish pointed straight down, flies over the Pacific, a faint radar beam touching the ocean, which is '
         'coloured in bands of red, yellow and blue by the height of the sea surface, with the bulge of El Nino along '
         'the equator. Black space, gold, deep blue and warm colours.')

UNITS = []


# ====================================================================================== WRITE
def main():
    want = set(r['type'] for r in PLAN)
    missing = sorted(want ^ set(TECHS))
    if missing:
        sys.exit('techs not matching the plan: %s' % missing)
    entries, art = X.write_all(sys.modules[__name__])
    print('written: %d buildings, %d text entries, %d art rows' % (len(SPEC), len(entries), len(art) - 1))
    X.report(sys.modules[__name__])


if __name__ == '__main__':
    sys.modules.setdefault('gen_jh', sys.modules[__name__])
    main()
