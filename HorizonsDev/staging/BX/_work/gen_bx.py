# -*- coding: ascii -*-
"""Generator for Horizons batch BX (round 9 "Firmament", "Wonders I"): 16 World Wonders of the Nanotech era for
orbital cities (ROUND9_GUIDE 6.9).

    python gen_bx.py

ONE table (B, T, A below) holds every name, number and text. It writes:
  Modules\\Horizons\\Horizons_BX_CIV4BuildingInfos.xml
  XML\\GameText\\Modules\\Horizons\\Horizons_BX_CIV4GameText.xml
  art_BX.tsv                      (icon + splash per wonder)
  _work\\table_bx.md               (the table of what was made, for notes_BX.md)
Edit here and re-run; never hand-edit the generated files. notes_BX.md is written by hand.

Cost: the mod's cost table at the technology's cost_col (content\\r8\\cost_levels_r8.tsv, rule_WW, read through
content\\r9\\tools_wip\\hz_r9.py); a megastructure (mega=True) costs the largest number ending in 55 that is not
above 1.5 x rule_WW (guide 5).
"""
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(OUT))
sys.path.insert(0, os.path.join(HZ, 'content', 'r9', 'tools_wip'))
import hz_r9  # noqa: E402  (read-only tables)

CIS = ['MAPCATEGORY_CISLUNAR']
BOTH = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']
# a near-Earth-only wonder (CISLUNAR alone) carries a vicinity gate (guide 6.9; R9-M1): PrereqOrTerrain tests the
# plots the city can work (CvCity::isValidTerrainForBuildings), and every cislunar habitat works cislunar space
NEAR = ['TERRAIN_CISLUNAR_SPACE']

DEPTH = hz_r9.load_depth()
COSTS = hz_r9.load_cost_levels()


def cost_of(tech, mega=False):
    ww = COSTS[int(DEPTH[tech]['cost_col'])]['WW']
    if not mega:
        return ww
    top = ww * 3 // 2
    return (top - 55) // 100 * 100 + 55


# Each entry: key (Type without BUILDING_), name, kind ('structure' | 'institution'), real (True = a real proposal or
# a real event anchors the text: pedia 90-160 words; False = extrapolated: 60-110), cats, tech, mega, advisor, sound,
# flavors, then effects:
#   commerce (gold, research, culture, espionage)   yields (food, production, commerce)   cpp: per-citizen commerce
#   cmod / ymod: percent modifiers                   ints: plain integer tags              specs: specialist slots
#   gp: (great-people unit, points)                   incity: PrereqInCityBuildings          pop: one-time gate "more than N"
#   gbec: GlobalBuildingExtraCommerces               unitprod: UnitProductionModifiers      props: PropertySource per turn
B = [
    # review 2026-11-15: replaces The Jubilee of the Hull-Born (Nanotech Lifestyle), a near-repeat of the live
    # Monument to the First Billion; same class, rule_WW cost, same effects without the population gate
    dict(key='HZ_FALLEN_ASTRONAUT_MEMORIAL', name='The Fallen Astronaut Memorial', kind='institution', real=True,
         cats=BOTH, tech='TECH_LUNAR_TOURISM', adv='ADVISOR_CULTURE', sound='AS2D_BUILD_MUSEUM',
         flav=[('FLAVOR_CULTURE', 10), ('FLAVOR_GROWTH', 4)],
         commerce=(20, 0, 50, 0), cpp=(0, 0, 50, 0), ints=[('iHappiness', 4)], gp=('UNIT_ARTIST', 2),
         props=[('PROPERTY_TOURISM', 20)],
         effect='culture 50 + 0.5 per citizen, gold 20, +4 happy, Great Artist 2, tourism'),
    dict(key='HZ_RESCUE_ACCORD', name='The Rescue Accord', kind='institution', real=True,
         cats=BOTH, tech='TECH_AUTOMATED_TRAFFIC', adv='ADVISOR_GROWTH', sound='AS2D_BUILD_HOSPITAL',
         flav=[('FLAVOR_GROWTH', 10)], incity=['BUILDING_FB6_DOCKING_TRAFFIC_CONTROL'],
         commerce=(20, 0, 30, 0), ints=[('iHealth', 3), ('iHappiness', 2), ('iGlobalHealth', 1)],
         specs=[('SPECIALIST_DOCTOR', 2)],
         props=[('PROPERTY_DISEASE', -20)], sprops=[('PROPERTY_FLAMMABILITY', -20)],
         effect='+3 health +2 happy, +1 health in all cities, 2 Doctors, gold 20 culture 30, less disease and fire'),
    dict(key='HZ_FUSION_PROVING_GROUND', name='Fusion Drive Proving Ground', kind='structure', real=False,
         cats=BOTH, tech='TECH_FUSION', adv='ADVISOR_MILITARY', sound='AS2D_BUILD_NANOFACTORY',
         flav=[('FLAVOR_MILITARY', 8), ('FLAVOR_PRODUCTION', 6)], pop=10,
         # review: iMilitaryProductionModifier reaches only units with bMilitaryProduction (CvCity::getProductionModifier),
         # and no space warship has it (only the four space infantry units): the modifier goes to the ships' combat type
         yields=(0, 30, 0), commerce=(0, 30, 0, 0), ucp=[('UNITCOMBAT_NUCLEAR_SPACESHIP', 15)],
         specs=[('SPECIALIST_ENGINEER', 2)], gp=('UNIT_GREAT_ENGINEER', 2),
         effect='Nuclear Spaceships +15 percent production, production 30, research 30, 2 Engineers, Great Engineer 2'),
    dict(key='HZ_KONDRATYUK_STATION', name='Kondratyuk Station', kind='structure', real=True,
         cats=CIS, terrain=NEAR, tech='TECH_LUNAR_COLONIZATION', adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_SPACEWAY',
         flav=[('FLAVOR_GOLD', 8), ('FLAVOR_SCIENCE', 5)], incity=['BUILDING_FB11_LUNAR_TRANSFER_TERMINAL'],
         yields=(0, 20, 0), commerce=(50, 30, 0, 0), ints=[('iTradeRoutes', 1), ('iTradeRouteModifier', 15)],
         effect='+1 trade route, +15 percent trade route yield, gold 50 research 30, production 20 (near-Earth only)'),
    dict(key='HZ_MASS_DRIVER_TUG', name='The Mass-Driver Tug', kind='structure', real=True,
         cats=BOTH, tech='TECH_MASS_DRIVER', adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_FACTORY',
         flav=[('FLAVOR_PRODUCTION', 10)],
         yields=(0, 40, 0), commerce=(20, 0, 0, 0), ymod=(0, 10, 0), specs=[('SPECIALIST_ENGINEER', 2)],
         gbec=[('BUILDING_FB11_MASS_DRIVER_CATCHER', (5, 0, 0, 0))],
         effect='production 40 +10 percent, gold 20, 2 Engineers; every Mass-Driver Catcher Station +5 gold'),
    dict(key='HZ_PIRQUET_STATION', name='Pirquet Station', kind='structure', real=True,
         cats=CIS, terrain=NEAR, tech='TECH_PLANETARY_COLONIZATION', adv='ADVISOR_GROWTH', sound='AS2D_BUILD_SPACEWAY',
         flav=[('FLAVOR_GROWTH', 8), ('FLAVOR_GOLD', 5)], incity=['BUILDING_FB11_DEPARTURE_GATE'],
         yields=(0, 20, 0), commerce=(40, 20, 0, 0), specs=[('SPECIALIST_MERCHANT', 2)],
         unitprod=[('UNIT_CISLUNARSETTLER', 15), ('UNIT_ONEILLSETTLER', 15)],
         effect='space settlers +15 percent faster, gold 40 research 20, production 20, 2 Merchants (near-Earth only)'),
    dict(key='HZ_GLASERS_POWERSAT', name="Glaser's Powersat", kind='structure', real=True, mega=True,
         cats=CIS, terrain=NEAR, tech='TECH_HZ_ORBITAL_SOLAR_POWER', adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_SPACEWAY',
         flav=[('FLAVOR_PRODUCTION', 10), ('FLAVOR_GOLD', 4)], incity=['BUILDING_HZ_POWERSAT_ASSEMBLY_YARD'],
         yields=(0, 40, 0), commerce=(40, 0, 0, 0), ymod=(0, 10, 0),
         gbec=[('BUILDING_HZ_POWERSAT_ASSEMBLY_YARD', (5, 0, 0, 0))], props=[('PROPERTY_AIR_POLLUTION', -20)],
         effect='production 40 +10 percent, gold 40, cleaner air; every Powersat Assembly Yard +5 gold (near-Earth)'),
    dict(key='HZ_GREAT_ORBITAL_EXPOSITION', name='The Great Orbital Exposition', kind='institution', real=True,
         cats=BOTH, tech='TECH_PLANETARY_MANUFACTURING', adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_MARKETPLACE',
         flav=[('FLAVOR_GOLD', 10), ('FLAVOR_CULTURE', 4)], incity=['BUILDING_HZ_SPINDLE_WORKSHOPS'],
         commerce=(30, 0, 40, 0), cpp=(50, 0, 0, 0), ints=[('iHappiness', 3)], gp=('UNIT_GREAT_ENGINEER', 2),
         props=[('PROPERTY_TOURISM', 30)],
         effect='gold 30 + 0.5 per citizen, culture 40, +3 happy, Great Engineer 2, tourism'),
    dict(key='HZ_CONJUNCTION_RELAYS', name='The Conjunction Relays', kind='structure', real=False,
         cats=BOTH, tech='TECH_HZ_INTERPLANETARY_INTERNET', adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_BROADCASTTOWER',
         flav=[('FLAVOR_GOLD', 6), ('FLAVOR_SCIENCE', 6)], incity=['BUILDING_HZ_BUNDLE_RELAY_STATION'],
         commerce=(40, 40, 0, 20), ints=[('iTradeRouteModifier', 10)], specs=[('SPECIALIST_MERCHANT', 1)],
         effect='gold 40 research 40 espionage 20, +10 percent trade route yield, 1 Merchant'),
    dict(key='HZ_ARAGOSCOPE', name='The Aragoscope', kind='structure', real=True,
         cats=BOTH, tech='TECH_AMPLIFIED_WAVELENGTHS', adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_OBSERVATORY',
         flav=[('FLAVOR_SCIENCE', 10), ('FLAVOR_ESPIONAGE', 4)], incity=['BUILDING_HZ_RING_COLLEGES'],
         commerce=(0, 70, 0, 30), cmod=(0, 10, 0, 0), ints=[('iLineOfSight', 2)],
         specs=[('SPECIALIST_SCIENTIST', 2)], gp=('UNIT_SCIENTIST', 3), props=[('PROPERTY_EDUCATION', 20)],
         effect='research 70 +10 percent, espionage 30, 2 Scientists, Great Scientist 3, +2 sight, education'),
    dict(key='HZ_OBERTHS_MIRROR', name="Oberth's Mirror", kind='structure', real=True, mega=True,
         cats=CIS, terrain=NEAR, tech='TECH_PHOTON_THERMODYNAMICS', adv='ADVISOR_GROWTH', sound='AS2D_BUILD_SPACEWAY',
         flav=[('FLAVOR_GROWTH', 8), ('FLAVOR_CULTURE', 5)], pop=25,
         commerce=(30, 0, 40, 0), ints=[('iHappiness', 4), ('iHealth', 2), ('iGlobalHappiness', 1)],
         props=[('PROPERTY_TOURISM', 15)],
         effect='+4 happy +2 health here, +1 happy in all cities, gold 30 culture 40, tourism; near-Earth, 26+'),
    dict(key='HZ_L1_SUNSHADE', name='The L1 Sunshade', kind='structure', real=True, mega=True,
         cats=CIS, terrain=NEAR, tech='TECH_HZ_SOLAR_GEOENGINEERING', adv='ADVISOR_GROWTH', sound='AS2D_BUILD_SPACEWAY',
         flav=[('FLAVOR_GROWTH', 10)], pop=30,
         commerce=(30, 0, 30, 0), ints=[('iHealth', 4), ('iHappiness', 2), ('iGlobalHealth', 1)],
         props=[('PROPERTY_AIR_POLLUTION', -30)],
         effect='+4 health +2 happy, +1 health in all cities, gold 30 culture 30, much cleaner air; near-Earth, 31+'),
    dict(key='HZ_VON_BRAUNS_WHEEL', name="Von Braun's Wheel", kind='structure', real=True,
         cats=BOTH, tech='TECH_ORBITAL_FLIGHT', adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_SPACEWAY',
         flav=[('FLAVOR_SCIENCE', 6), ('FLAVOR_GROWTH', 6)], incity=['BUILDING_HZ_STANFORD_TORUS'],
         yields=(0, 20, 0), commerce=(20, 40, 20, 0), ints=[('iHappiness', 3), ('iHealth', 3)],
         specs=[('SPECIALIST_ENGINEER', 2), ('SPECIALIST_SCIENTIST', 1)],
         effect='research 40 gold 20 culture 20, production 20, +3 happy +3 health, 2 Engineers 1 Scientist'),
    dict(key='HZ_HABITAT_PRIZE', name='The Habitat Prize', kind='institution', real=True,
         cats=BOTH, tech='TECH_PLANETARY_ECONOMICS', adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_BANK',
         flav=[('FLAVOR_GOLD', 10)], pop=30,
         commerce=(60, 0, 20, 0), cmod=(10, 0, 0, 0), ints=[('iHappiness', 2)], gp=('UNIT_MERCHANT', 2),
         effect='gold 60 +10 percent, culture 20, +2 happy, Great Merchant 2; city of 31+'),
    dict(key='HZ_HABITAT_COMPACT', name='The Habitat Compact', kind='institution', real=True,
         cats=BOTH, tech='TECH_HZ_COMMONS_GOVERNANCE', adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_COURTHOUSE',
         flav=[('FLAVOR_GOLD', 6), ('FLAVOR_CULTURE', 6)], incity=['BUILDING_HZ_RESOURCE_RIGHTS_REGISTRY'], pop=40,
         commerce=(30, 0, 40, 30), ints=[('iHappiness', 3), ('iMaintenanceModifier', -15)],
         gp=('UNIT_GREAT_STATESMAN', 2), props=[('PROPERTY_CRIME', -25)],
         effect='-15 percent maintenance, gold 30 culture 40 espionage 30, +3 happy, Great Statesman 2, less crime; 41+'),
    dict(key='HZ_DEEP_TIME_BEACON', name='The Deep-Time Beacon', kind='structure', real=True,
         cats=BOTH, tech='TECH_HZ_DEEP_TIME_ARCHIVES', adv='ADVISOR_CULTURE', sound='AS2D_BUILD_MUSEUM',
         flav=[('FLAVOR_CULTURE', 10)], incity=['BUILDING_HZ_ORBITAL_MEMORY_VAULT'],
         # culture percent: the author's 10 (decision 23 undid the halving of decision 13)
         commerce=(0, 0, 80, 0), cmod=(0, 0, 10, 0), ints=[('iHappiness', 2)], props=[('PROPERTY_TOURISM', 20)],
         effect='culture 80 +10 percent, +2 happy, tourism'),
]

# ------------------------------------------------------------------ texts: (pedia, strategy)
T = {}
T['HZ_FALLEN_ASTRONAUT_MEMORIAL'] = (
    "In August 1971, at their landing site beside Hadley Rille, the crew of Apollo 15 left a small memorial on the "
    "Moon: an aluminium figure 8.9 centimetres long, a stylised astronaut in a spacesuit lying in the grey dust, and "
    "beside it a plaque with the names of fourteen men who had died in the advance of spaceflight, eight American "
    "astronauts and six Soviet cosmonauts, listed together while their two countries were still racing each other "
    "to the Moon. The figure is called the Fallen Astronaut. The memorial that bears its name is the habitats' own: a "
    "quiet hall in which the name of everyone who has died beyond the Earth is kept, read aloud on one day each year, "
    "and from which visitors set out for Hadley to see the little figure where it still lies, behind a ring of "
    "markers that no rover may cross.",
    "A memorial to the dead of spaceflight: culture that grows with the city's population, gold, happiness, Great "
    "Artist points and visitors. Build it in a large habitat that can turn its population into culture.")
T['HZ_RESCUE_ACCORD'] = (
    "The Agreement on the Rescue of Astronauts was opened for signature on 22 April 1968 and came into force on 3 "
    "December of the same year. It binds its parties to tell the launching state and the Secretary-General of the "
    "United Nations when a crew is in distress, to give every possible help to crews that come down on their "
    "territory, and to join the search where help is needed beyond it. The Rescue Accord carries that promise into "
    "crowded orbits: every hull keeps a lifeboat berth and a rescue tug ready at a stated hour, any habitat answers "
    "any distress call, and the bill is settled afterwards, never before.",
    "Safety for every crew: health, happiness and Doctor slots here, less disease and fire risk, and every city is "
    "a little healthier. Needs Docking Traffic Control in the city.")
T['HZ_FUSION_PROVING_GROUND'] = (
    "A fusion rocket is a reactor that is allowed to leak on purpose: the hot plasma escapes through a magnetic "
    "nozzle and pushes the ship. No one can fire such an engine at full power on the ground, where its exhaust "
    "would melt the test stand and its neutrons would make the hall radioactive. The Proving Ground is a test range "
    "far out from any hull, a long open truss where new drives are clamped down, fired for days on end and taken "
    "apart again, and where every fusion ship of the young spacefaring age earns its certificate.",
    "Nuclear Spaceships are built faster here, with production, research, Engineer slots and Great Engineer points. "
    "Take it in the habitat that will build your fleets; the city needs more than 10 citizens while it is being "
    "built.")
T['HZ_KONDRATYUK_STATION'] = (
    "Aleksandr Shargei (1897-1942), a self-taught engineer from Poltava who lived from 1921 under the borrowed name "
    "Yuri Kondratyuk, filled notebooks with the arithmetic of spaceflight while serving in the First World War. In "
    "1929 he paid a printing shop in Novosibirsk to print 2,000 copies of his book The Conquest of Interplanetary "
    "Spaces, doing much of the typesetting himself. In it he proposed that a ship bound for the Moon should not land "
    "whole: its main body would stay in orbit around the Moon while a small craft went down to the surface and "
    "came back up to meet it. Forty years later the Apollo missions flew the same scheme, lunar orbit rendezvous. "
    "Kondratyuk died in 1942, during the Second World War. Kondratyuk Station is the mother ship he imagined, made "
    "permanent: a port in lunar orbit where landers come and go.",
    "A port in lunar orbit: gold, research, production, an extra trade route and richer routes from this city (an "
    "orbital city trades only with cities joined to it by trajectory routes). Needs a Lunar Transfer Terminal in a "
    "near-Earth city.")
T['HZ_MASS_DRIVER_TUG'] = (
    "In the NASA summer study of 1977 at the Ames Research Center, the planetary scientist Brian O'Leary, once "
    "chosen as a NASA scientist-astronaut, and his colleagues asked whether the metal and water for space factories "
    "could come from asteroids instead of the Moon. Their answer was a tug driven by a mass driver, an electric "
    "catapult that hurls pellets of rock backwards at about eight kilometres a second and so pushes itself forward, "
    "using the asteroid's own substance as propellant. For a test case they took the small asteroid 1977 HB and a "
    "fragment about 100 metres across, a million tonnes, of which about half could reach high Earth orbit after a "
    "voyage of some years. They judged that asteroid material could compete with lunar soil for building in space.",
    "Heavy industry from the asteroids: a large production bonus, gold and Engineer slots here, and every "
    "Mass-Driver Catcher Station you own earns gold. Build it in your industrial habitat.")
T['HZ_PIRQUET_STATION'] = (
    "Guido von Pirquet (1880-1966), an Austrian engineer, worked out in 1928 and 1929 how ships could travel to "
    "Venus and Mars, in articles for Die Rakete, the journal of the German rocket society, and in a book of essays "
    "edited by Willy Ley. His figures showed that a ship able to reach the planets straight from the ground would be "
    "far too big to build, so he proposed stations in orbit instead: one close to the Earth for watching the "
    "weather and the ground, a second on an orbit of about 200 minutes as the place where interplanetary ships would "
    "be assembled, fuelled and sent off, and a third on an elliptical orbit shuttling between the two. Pirquet "
    "Station, named in his honour, is that second station.",
    "The gateway for settlers: Cislunar Settlers and Deep Space Settlers are built faster here, with gold, "
    "research, production and Merchant slots. Needs an Interplanetary Departure Gate in a near-Earth city.")
T['HZ_GLASERS_POWERSAT'] = (
    "On 22 November 1968 Peter Glaser, an engineer at Arthur D. Little in Cambridge, Massachusetts, proposed in "
    "Science that sunlight could be gathered in space, where it is never clouded and hardly ever eclipsed, turned "
    "into microwaves and beamed to receiving antennas on the ground; his patent followed in 1973. From 1978 the "
    "United States Department of Energy and NASA studied the idea at length. Their reference design was a "
    "satellite in geostationary orbit that would deliver 5 gigawatts to the grid through a transmitting antenna a "
    "kilometre across and a receiving field about ten kilometres wide, working at 2.45 gigahertz, and their plan "
    "assumed two such satellites a year for thirty years. Glaser, who had also managed the laser reflector that "
    "Apollo 11 left on the Moon, died in 2014. Glaser's Powersat is the first one built at full size.",
    "Energy from orbit: a large production bonus, gold and cleaner air here, and every Powersat Assembly Yard you "
    "own earns gold. Needs a Powersat Assembly Yard in a near-Earth city.")
T['HZ_GREAT_ORBITAL_EXPOSITION'] = (
    "On 1 May 1851 the Great Exhibition of the Works of Industry of All Nations opened in the Crystal Palace in "
    "London's Hyde Park; by the time it closed in October some six million visits had been counted. Fairs of that "
    "kind showed a whole age what its industry could make. The Great Orbital Exposition is the first held in space: "
    "every hull sends its finest machines, alloys, crystals, gardens and crafts, the halls are printed on the spot "
    "from panels the exhibitors bring, and visitors from Earth come up by the shipload to float through the future "
    "that their taxes paid for.",
    "A showcase of industry: gold that grows with the city's population, culture, happiness, visitors and Great "
    "Engineer points. Needs Spindle Workshops in the city.")
T['HZ_CONJUNCTION_RELAYS'] = (
    "About every 26 months Mars passes behind the Sun as seen from the Earth, and for some two weeks the Sun's "
    "glare and plasma garble the radio link between them; mission controllers stop sending commands to their "
    "spacecraft until it is over. The Conjunction Relays end that silence. Relay stations parked well off the line "
    "between Earth and Sun, at the Lagrange points that lead and trail the Earth along its orbit, pass messages "
    "around the Sun instead of through it, so that traders, families and governments on opposite sides of the Sun "
    "never lose touch.",
    "Keeps the talk and trade of the hulls flowing: gold, research, espionage, a Merchant slot and richer trade "
    "routes from this city. Needs a Bundle Relay Station in the city.")
T['HZ_ARAGOSCOPE'] = (
    "In 1819 the French physicist Francois Arago showed that the shadow of a round disc has a bright spot at its "
    "very centre, as the wave theory of light demanded: light bends around the edge and meets itself in the middle. "
    "In 2014 the astronomer Webster Cash of the University of Colorado proposed to NASA's Innovative Advanced "
    "Concepts programme a telescope built on that effect. A thin opaque disc up to 800 metres across would stand "
    "in space, and a telescope tens to hundreds of kilometres behind it would gather the light bent around its rim, "
    "which forms an image almost as sharp as a lens the size of the whole disc would give. A disc is far easier to "
    "make than a lens or mirror of that size. His team named it the Aragoscope.",
    "A great observatory: much research, a research bonus, espionage, Scientist slots, Great Scientist points and "
    "education, and the city sees farther. Needs Ring Colleges in the city.")
T['HZ_OBERTHS_MIRROR'] = (
    "In The Rocket into Planetary Space of 1923, and at greater length in Ways to Spaceflight in 1929, Hermann "
    "Oberth, the Transylvanian-born pioneer of German rocketry, proposed a mirror in orbit 100 to 300 kilometres "
    "across. Turned to throw sunlight on the ground, it could keep the frosts of spring and autumn off the "
    "harvests and make cold northern lands warmer; in 1929 Oberth also warned that it could be used as a weapon.On 4 February 1993 the Russian experiment Znamya 2 unfolded a mirror 20 metres across beside the "
    "station Mir and swept a spot of light about five kilometres wide, as bright as a full moon, across Europe. "
    "Oberth's Mirror is his idea at full size, steered from a near-Earth habitat that sells its light by the hour.",
    "Sunlight on demand for Earth's fields: happiness and health here, a little happiness in every city, gold, culture "
    "and visitors. Build it in a near-Earth city; the city needs more than 25 citizens while it is being built.")
T['HZ_L1_SUNSHADE'] = (
    "In 2006 the astronomer Roger Angel of the University of Arizona proposed in the Proceedings of the National "
    "Academy of Sciences a way to cool the Earth should warming run out of control: turn aside 1.8 percent of the "
    "sunlight before it arrives. His sunshade is not one sheet but a cloud of trillions of thin transparent flyers, "
    "each about 60 centimetres across and weighing about a gram, sent to the inner Lagrange point 1.5 million "
    "kilometres sunward of the Earth and kept there by steering against the pressure of sunlight. He estimated that "
    "electromagnetic launchers could put it in place within about 25 years for a few trillion dollars, and warned "
    "that it could never replace clean energy. The L1 Sunshade is that cloud, made and launched from orbit instead of "
    "from the ground.",
    "A climate wonder: health and happiness here, a little health in every city, gold, culture and much cleaner "
    "air. Build it in a near-Earth city; the city needs more than 30 citizens while it is being built.")
T['HZ_VON_BRAUNS_WHEEL'] = (
    "In March 1952 the American magazine Collier's began a series, Man Will Conquer Space Soon!, in which Wernher "
    "von Braun, Willy Ley and other writers set out a whole programme of spaceflight, with paintings by Chesley "
    "Bonestell among others. Its centrepiece was a station: a wheel 76 metres across with three decks, turning three "
    "times a minute to give its crew of 80 a third of their weight on Earth, about 1,730 kilometres above the "
    "ground. It was to be the staging point where the ships of an expedition to Mars would be assembled and sent "
    "off.Von Braun, who had built the V-2 missile for Nazi Germany before he came "
    "to the United States, later led the development of the Saturn V. The wheel was never built.",
    "A station that does everything: research, gold, culture, production, health, happiness, Engineer and "
    "Scientist slots. Needs a Stanford Torus in the city.")
T['HZ_HABITAT_PRIZE'] = (
    "In 1919 the New York hotel owner Raymond Orteig offered 25,000 dollars to the first aviator to fly without a "
    "stop between New York and Paris. Several men died trying; on 20 and 21 May 1927 Charles Lindbergh made the "
    "crossing alone in about 33 and a half hours and took the prize, and the money the contestants had put into the "
    "chase came to many times the purse.The Habitat Prize works the same way: a standing purse, paid into by every "
    "habitat, for the first hull to feed, mend and govern itself for ten years without a single cargo from Earth, "
    "and smaller purses for every record after it.",
    "A purse that pays for itself: gold, a gold bonus, culture, happiness and Great Merchant points. The city needs "
    "more than 30 citizens while it is being built.")
T['HZ_HABITAT_COMPACT'] = (
    "On 11 November 1620, at anchor off Cape Cod, 41 men aboard the Mayflower signed a short compact that bound "
    "them together into a civil body politic, to make just and equal laws for the general good of the colony. The "
    "Outer Space Treaty of 1967 settled what nations owe one another in space, but said little about how the people "
    "living there would govern themselves. The Habitat Compact is the answer the hulls wrote for themselves: a short "
    "text that every habitat signs, saying how its people choose those who run it, how quarrels between hulls are "
    "settled, and what no habitat may ever do to another.",
    "Self-government for the hulls: lower maintenance, less crime, gold, culture, espionage, happiness and Great "
    "Statesman points. Needs a Resource Rights Registry; the city needs more than 40 citizens while it is being "
    "built.")
T['HZ_DEEP_TIME_BEACON'] = (
    "On 4 May 1976 NASA launched LAGEOS, a sphere 60 centimetres across studded with 426 small reflectors, so that "
    "lasers on the ground could time the light it sent back and measure the slow drift of the continents. It circles "
    "about 5,900 kilometres up and is expected to fall back only after some 8.4 million years, so Carl Sagan designed "
    "a small plaque for whoever might find it: the continents as they were 268 million years ago, as they are now and "
    "as they will be when the satellite comes down, with the numbers written in binary. The Deep-Time Beacon takes "
    "that idea further: a whole library of the age, set on an orbit chosen to last for millions of years, with the "
    "key to reading it drawn in pictures on its outer shell.",
    "A message to the far future: much culture, a culture bonus, happiness and visitors. Needs an Orbital Memory "
    "Vault in the city.")

# ------------------------------------------------------------------ art: (icon brief, splash brief, palette)
A = {}
A['HZ_FALLEN_ASTRONAUT_MEMORIAL'] = (
    "A small simple silver figure of a spacesuited astronaut lying on grey lunar dust beside a small rectangular "
    "plaque.",
    "A quiet circular hall inside a habitat, its curved walls lined floor to ceiling with engraved names; a few "
    "visitors float in silence; through a great round window the grey Moon fills the view, and a soft spotlight "
    "on a pedestal shows a model of a tiny fallen figure and its plaque in lunar dust.",
    "Silver, moon grey and deep blue with one warm light; solemn, still.")
A['HZ_RESCUE_ACCORD'] = (
    "A white rescue tug with a red cross band and a bright searchlight, reaching a tumbling escape pod.",
    "A rescue in near-Earth orbit: a stubby white tug with red bands and a long grappling arm closes on a crippled "
    "capsule venting a plume of frost; behind it two habitats of different shapes flash signal lights in answer; the "
    "Earth below.",
    "White, signal red and night blue; urgent but calm.")
A['HZ_FUSION_PROVING_GROUND'] = (
    "A long open truss with an engine clamped at one end firing a thin violet-white plasma jet.",
    "A test range far from any habitat: a kilometre-long open girder frame holds a squat fusion engine in heavy "
    "clamps; a narrow violet-white exhaust jet streams away into black space; small observation pods hang at a safe "
    "distance, their windows lit.",
    "Steel grey, violet and white glare on black; powerful, technical.")
A['HZ_KONDRATYUK_STATION'] = (
    "A long station in orbit above the grey Moon, a tiny lander rising on a bright flame to meet it.",
    "A long, plain station in low lunar orbit, the cratered grey Moon filling the lower half of the picture; a "
    "small lander climbs from the surface on a bright flame toward its docking port while another waits, docked; "
    "the Earth hangs small and blue above the lunar horizon.",
    "Lunar greys, steel and Earth blue; patient, practical.")
A['HZ_MASS_DRIVER_TUG'] = (
    "A long tube of ring-shaped coils fixed to a lumpy asteroid, a stream of small pellets shooting out behind.",
    "A mass-driver tug pushing an asteroid fragment: a long straight track of copper coil rings bolted to a dark "
    "rocky body about a hundred metres across, firing a thin line of glowing pellets backwards; solar panels and a "
    "crew module ride on the rock; the Earth a small blue disc ahead.",
    "Rock brown, copper and pale blue; heavy, patient.")
A['HZ_PIRQUET_STATION'] = (
    "A plain cylindrical station with a fuel tank cluster and a half-built rocket docked beside it.",
    "An orbital departure station in the style of 1920s engineering drawings brought to life: a large cylindrical "
    "station with tank farms, cranes holding the sections of a long interplanetary ship being assembled alongside; "
    "far below, the Earth; in the distance, a small ferry on an elliptical path.",
    "Ivory, rust red and steel; a little retro, practical.")
A['HZ_GLASERS_POWERSAT'] = (
    "A huge flat rectangle of blue solar panels with a round dish at one end sending a soft beam down.",
    "A solar power satellite in geostationary orbit: a vast flat lattice of dark blue solar panels kilometres long "
    "catches full sunlight; at one end a round transmitting antenna sends an invisible beam, shown as a faint "
    "shimmer, down to the night side of the Earth, where a grid of city lights glows.",
    "Deep blue, gold sunlight and night-side amber; grand and clean.")
A['HZ_GREAT_ORBITAL_EXPOSITION'] = (
    "A glittering hall of glass panels shaped like a long vaulted nave, floating in space.",
    "A vaulted exhibition hall of printed glass panels floating near a habitat, its long nave filled with "
    "machines, crystals, gardens and gleaming models of ships; crowds of visitors in bright clothes drift along its "
    "length; flags of many habitats hang from the arches; the Earth through the glass.",
    "Crystal white, brass and many bright flag colours; festive, Victorian echo.")
A['HZ_CONJUNCTION_RELAYS'] = (
    "A bright Sun with a dotted golden signal path curving around it between two small relay dishes.",
    "A clear, diagram-like view of the inner Solar System: the Sun blazing at the centre, the Earth and Mars on "
    "opposite sides of it; two relay stations with large dish antennas ride ahead of and behind the Earth on its "
    "orbit, and a dotted golden signal path arcs around the Sun from Earth to Mars.",
    "Black, gold and cool blue; clear and orderly.")
A['HZ_ARAGOSCOPE'] = (
    "A large dark disc with a thin bright ring of light around its edge, a tiny telescope far behind it.",
    "A thin black disc a kilometre wide hangs in space, rimmed by a fine bright ring where starlight bends around "
    "its edge; far behind it, on the same line, a small telescope spacecraft catches a bright point at the centre of "
    "the disc's shadow.",
    "Black, white and a cool blue glow; stark, geometric.")
A['HZ_OBERTHS_MIRROR'] = (
    "A huge round mirror in orbit throwing a soft pale beam onto the night side of the Earth.",
    "The night side of the Earth with scattered city lights; above it in orbit, an enormous round mirror of "
    "hexagonal panels catches the Sun beyond the limb and sends a broad pale beam down that lights a patch of snowy "
    "farmland like full moonlight; a small control station hangs beside the mirror.",
    "Silver, pale gold and night blue; quiet wonder.")
A['HZ_L1_SUNSHADE'] = (
    "A faint cloud of countless tiny transparent discs between a bright Sun and a small blue Earth.",
    "Seen from the side, a long thin cloud of trillions of tiny glittering transparent flyers hangs between the "
    "blazing Sun and the distant blue Earth, casting no visible shadow but a faint shimmer; a small launch station "
    "near the Earth sends out a fine stream of new flyers.",
    "White-gold Sun, glittering silver haze, Earth blue; delicate, enormous.")
A['HZ_VON_BRAUNS_WHEEL'] = (
    "A white three-deck spoked wheel station with a central hub, the Earth below.",
    "A 1950s magazine-painting style space station: a gleaming white wheel 76 metres across with fat tubular rim, "
    "spokes and a central hub, a winged ferry rocket approaching; beyond it a half-built Moon ship in a framework; "
    "below, the curve of the Earth over Central America.",
    "Clean white, chrome and Earth blue; optimistic mid-century feel.")
A['HZ_HABITAT_PRIZE'] = (
    "A large gold medal stamped with the silhouette of a small habitat.",
    "A prize ceremony in a habitat hall: a crew in worn work clothes receives a huge golden medal from delegates of "
    "many hulls; behind them a great window shows their own small, patched habitat docked outside; banners and a "
    "cheering crowd floating in free fall.",
    "Gold, warm wood and bright banners; triumphant.")
A['HZ_HABITAT_COMPACT'] = (
    "A single sheet of paper with many small habitat seals pressed along its foot.",
    "A plain round chamber in a habitat: delegates from many hulls, each wearing a different coloured sash, float "
    "around a table holding one short document; one signs with a stylus while the others wait; behind them a window "
    "shows the habitats of near-Earth space in a loose cluster.",
    "Parchment cream, dark wood, coloured sashes; serious, hopeful.")
A['HZ_DEEP_TIME_BEACON'] = (
    "A golden sphere studded with many small round reflectors, a plaque of simple continent outlines on its side.",
    "A large golden sphere covered in hundreds of small glinting reflectors drifts in high orbit; one panel of its "
    "shell is engraved with simple pictures of the Earth's continents in three arrangements joined by arrows; a "
    "habitat tug backs away after releasing it; the whole Earth below.",
    "Gold, silver glints and Earth blue; calm, timeless.")


# ------------------------------------------------------------------ writers
def tagline(ind, tag, val):
    return '%s<%s>%s</%s>' % ('\t' * ind, tag, val, tag)


def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def vec(tag, child, vals):
    out = ['\t\t\t<%s>' % tag]
    for v in trim(vals):
        out.append(tagline(4, child, v))
    out.append('\t\t\t</%s>' % tag)
    return out


def building_xml(b):
    t = 'BUILDING_' + b['key']
    b['cost'] = cost_of(b['tech'], b.get('mega'))
    L = ['\t\t<BuildingInfo>', tagline(3, 'Type', t), tagline(3, 'iMaxGlobalInstances', 1),
         '\t\t\t<MapCategoryTypes>']
    for c in b['cats']:
        L.append(tagline(4, 'MapCategoryType', c))
    L.append('\t\t\t</MapCategoryTypes>')
    if b.get('terrain'):
        L.append('\t\t\t<PrereqOrTerrain>')
        for tr in b['terrain']:
            L += ['\t\t\t\t<PrereqTerrain>', tagline(5, 'TerrainType', tr), tagline(5, 'bPrereqTerrain', 1),
                  '\t\t\t\t</PrereqTerrain>']
        L.append('\t\t\t</PrereqOrTerrain>')
    L += [tagline(3, 'Description', 'TXT_KEY_' + t), tagline(3, 'Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
          tagline(3, 'Strategy', 'TXT_KEY_' + t + '_STRATEGY'), tagline(3, 'Advisor', b['adv']),
          tagline(3, 'ArtDefineTag', 'ART_DEF_' + t), tagline(3, 'MovieDefineTag', 'ART_DEF_MOVIE_' + b['key']),
          tagline(3, 'fVisibilityPriority', 1), tagline(3, 'PrereqTech', b['tech'])]
    if b.get('incity'):
        L.append('\t\t\t<PrereqInCityBuildings>')
        for x in b['incity']:
            L.append(tagline(4, 'BuildingType', x))
        L.append('\t\t\t</PrereqInCityBuildings>')
    if b.get('pop'):
        # ONE-TIME gate (round-3 guide): the city needs more than N citizens while it is being built
        L += ['\t\t\t<ConstructCondition>', '\t\t\t\t<Greater>',
              tagline(5, 'AttributeType', 'ATTRIBUTE_POPULATION'), tagline(5, 'Constant', b['pop']),
              '\t\t\t\t</Greater>', '\t\t\t</ConstructCondition>']
    L.append(tagline(3, 'iCost', b['cost']))
    for nm, v in zip(('iCostSizeModifier', 'iCostCountModifier', 'iCostMaterialsModifier', 'iCostComplexityModifier'),
                     (2, 0, 1, 3)):
        L.append(tagline(3, nm, v))
    L.append(tagline(3, 'iHurryCostModifier', 10000))
    for nm, v in b.get('ints', []):
        L.append(tagline(3, nm, v))
    if b.get('yields'):
        L += vec('YieldChanges', 'iYield', b['yields'])
    if b.get('ymod'):
        L += vec('YieldModifiers', 'iYield', b['ymod'])
    if b.get('commerce'):
        L += vec('CommerceChanges', 'iCommerce', b['commerce'])
    if b.get('cmod'):
        L += vec('CommerceModifiers', 'iCommerce', b['cmod'])
    if b.get('cpp'):
        L += vec('CommercePerPopChanges', 'iCommerce', b['cpp'])
    if b.get('specs'):
        L.append('\t\t\t<SpecialistCounts>')
        for s, n in b['specs']:
            L += ['\t\t\t\t<SpecialistCount>', tagline(5, 'SpecialistType', s), tagline(5, 'iSpecialistCount', n),
                  '\t\t\t\t</SpecialistCount>']
        L.append('\t\t\t</SpecialistCounts>')
    if b.get('gbec'):
        L.append('\t\t\t<GlobalBuildingExtraCommerces>')
        for x, cs in b['gbec']:
            L += ['\t\t\t\t<BuildingExtraCommerce>', tagline(5, 'BuildingType', x), '\t\t\t\t\t<CommerceChanges>']
            for c in trim(cs):
                L.append(tagline(6, 'iCommerce', c))
            L += ['\t\t\t\t\t</CommerceChanges>', '\t\t\t\t</BuildingExtraCommerce>']
        L.append('\t\t\t</GlobalBuildingExtraCommerces>')
    if b.get('ucp'):
        L.append('\t\t\t<UnitCombatProdModifiers>')
        for u, n in b['ucp']:
            L += ['\t\t\t\t<UnitCombatProdModifier>', tagline(5, 'UnitCombatProd', u),
                  tagline(5, 'iUnitCombatProdModifier', n), '\t\t\t\t</UnitCombatProdModifier>']
        L.append('\t\t\t</UnitCombatProdModifiers>')
    if b.get('unitprod'):
        L.append('\t\t\t<UnitProductionModifiers>')
        for u, n in b['unitprod']:
            L += ['\t\t\t\t<UnitProductionModifier>', tagline(5, 'UnitType', u), tagline(5, 'iProductionModifier', n),
                  '\t\t\t\t</UnitProductionModifier>']
        L.append('\t\t\t</UnitProductionModifiers>')
    if b.get('gp'):
        L.append(tagline(3, 'GreatPeopleUnitType', b['gp'][0]))
        L.append(tagline(3, 'iGreatPeopleRateChange', b['gp'][1]))
    L.append(tagline(3, 'iAsset', 20))
    L.append(tagline(3, 'ConstructSound', b['sound']))
    L.append('\t\t\t<Flavors>')
    for f, n in b['flav']:
        L += ['\t\t\t\t<Flavor>', tagline(5, 'FlavorType', f), tagline(5, 'iFlavor', n), '\t\t\t\t</Flavor>']
    L.append('\t\t\t</Flavors>')
    if b.get('sprops'):
        # follow-up by r9-rev-b (decision 22): static form for flammability (no decay; a per-turn source grows
        # without limit)
        L.append('\t\t\t<Properties>')
        for p, n in b['sprops']:
            L += ['\t\t\t\t<Property>', tagline(5, 'PropertyType', p), tagline(5, 'iPropertyValue', n),
                  '\t\t\t\t</Property>']
        L.append('\t\t\t</Properties>')
    if b.get('props'):
        L.append('\t\t\t<PropertyManipulators>')
        for p, n in b['props']:
            L += ['\t\t\t\t<PropertySource>', tagline(5, 'PropertySourceType', 'PROPERTYSOURCE_CONSTANT'),
                  tagline(5, 'PropertyType', p), tagline(5, 'iAmountPerTurn', n), '\t\t\t\t</PropertySource>']
        L.append('\t\t\t</PropertyManipulators>')
    L.append(tagline(3, 'iConquestProb', 100))
    L.append(tagline(3, 'bNukeImmune', 1))
    L.append('\t\t</BuildingInfo>')
    return L


def check_text(key, s):
    assert all(ord(ch) < 128 for ch in s), (key, s)
    for bad in ('%', '<', '>', '&', '--'):
        assert bad not in s, (key, bad, s)


def write(path, lines):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    with io.open(path, 'w', encoding='ascii', newline='\n') as f:
        f.write('\n'.join(lines))


def main():
    keys = [b['key'] for b in B]
    assert len(keys) == len(set(keys))
    for b in B:
        assert b['key'] in T and b['key'] in A, b['key']
        for s in T[b['key']] + A[b['key']] + (b['name'],):
            check_text(b['key'], s)

    bx = ["<?xml version='1.0' encoding='UTF-8'?>",
          '<!-- Horizons module, batch BX (round 9 "Firmament", Wonders I): %d World Wonders of the Nanotech era '
          'for orbital cities. Generated by _work/gen_bx.py - do not edit by hand. -->' % len(B),
          '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">', '\t<BuildingInfos>']
    for b in B:
        bx += building_xml(b)
    bx += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_BX_CIV4BuildingInfos.xml'), bx)

    tx = ["<?xml version='1.0' encoding='UTF-8'?>",
          '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
          'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for b in B:
        t = 'TXT_KEY_BUILDING_' + b['key']
        for k, v in ((t, b['name']), (t + '_PEDIA', T[b['key']][0]), (t + '_STRATEGY', T[b['key']][1])):
            tx += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % v, '\t</TEXT>']
    tx += ['</Civ4GameText>', '']
    write(os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_BX_CIV4GameText.xml'), tx)

    rows = ['id\tkind\tsubject\tbrief']
    for b in B:
        i = b['key'].lower()
        icon, splash, pal = A[b['key']]
        rows.append('\t'.join((i, 'icon', b['name'], icon + ' ' + pal +
                               ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        rows.append('\t'.join((i, 'splash', b['name'], splash + ' ' + pal + ' World Wonder splash; no readable text.')))
    write(os.path.join(OUT, 'art_BX.tsv'), rows + [''])

    md = ['| name | Type | kind | technology (x / cost col) | cats | cost | effect |', '|---|---|---|---|---|---|---|']
    for b in B:
        d = DEPTH[b['tech']]
        md.append('| %s | BUILDING_%s | %s | %s (%s / %s) | %s | %d%s | %s |' % (
            b['name'], b['key'], b['kind'], d['name'], d['x'], d['cost_col'],
            'both' if len(b['cats']) == 2 else 'cislunar', b['cost'], ' (mega)' if b.get('mega') else '',
            b['effect']))
    write(os.path.join(HERE, 'table_bx.md'), md + [''])

    print('BX: %d World Wonders written' % len(B))
    for b in B:
        print('%-30s %-34s x%-4s cost %6d  pedia %3d words  strat %2d words' % (
            b['key'], b['tech'], DEPTH[b['tech']]['x'], b['cost'], len(T[b['key']][0].split()),
            len(T[b['key']][1].split())))


if __name__ == '__main__':
    main()
