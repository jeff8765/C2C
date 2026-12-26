# -*- coding: ascii -*-
"""Generator for Horizons batch BZ "Reaches" (round 9 "Firmament"): four place-bound lines of orbital buildings -
near-Earth (10), sunward (8), the belt and the giants (8), the far dark (6); 32 slot buildings, 5 of them National
Wonders.

    python gen_bz.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_BZ_CIV4BuildingInfos.xml
  XML\\GameText\\Modules\\Horizons\\Horizons_BZ_CIV4GameText.xml
  art_BZ.tsv, _work\\table_bz.md
Edit here and re-run; never hand-edit the generated files. notes_BZ.md is written by hand.
Costs and slots come from the round-9 tables (content\\r9\\SLOTS_R9.tsv, content\\r8\\cost_levels_r8.tsv) through
content\\r9\\tools_wip\\hz_r9.py, read-only.
"""
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BZ = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(BZ))
sys.path.insert(0, os.path.join(HZ, 'content', 'r9', 'tools_wip'))
import hz_r9  # noqa: E402

SLOTS = hz_r9.load_slots()
COSTS = hz_r9.load_cost_levels()

# ------------------------------------------------------------------ the four lines (ROUND9_GUIDE 6.7)
CIS = ['MAPCATEGORY_CISLUNAR']
DEEP = ['MAPCATEGORY_SOLAR_SYSTEM']
DEEP_CORE = 'BUILDING_SPACE_COLONY_DEEP_SPACE'     # auto-built core of every deep-space city (FB10 / OW / IG pattern)
LINES = {
    'NEAR': ('near-Earth', CIS, None),
    'SUN': ('sunward', DEEP, ('terrain', 'TERRAIN_INNER_SOLAR_SYSTEM')),
    'BELT': ('the belt and the giants', DEEP, ('terrain', 'TERRAIN_OUTER_SOLAR_SYSTEM')),
    'DARK': ('the far dark', DEEP, ('terrain', 'TERRAIN_TRANSNEPTUNIAN_SPACE')),
}
LINE_ORDER = ['NEAR', 'SUN', 'BELT', 'DARK']

# ====================================================================================== THE TABLE
# key = Type without BUILDING_; kind REG / NW; line = NEAR / SUN / BELT / DARK; gate = None (the line's terrain) or
# ('feature', FEATURE_X) replacing it; needs = extra buildings required in the city (construction only).
# Effects: com = CommerceChanges (gold, research, culture, espionage); prod = flat production; hap / hea; spec =
# specialist slots; cmod = CommerceModifiers (one percent modifier at most); maint = iMaintenanceModifier;
# props = constant property sources per turn; gbec = GlobalBuildingExtraCommerces; gp = great-people points.
# real = the pedia tells a real proposal or history (90-160 words) or an extrapolation (60-110 words).
SPEC = []


def B(**k):
    base = dict(kind='REG', gate=None, needs=[], com=(0, 0, 0, 0), prod=0, hap=0, hea=0, spec=[], cmod=None,
                maint=0, props=[], gbec=[], gp=None, splash=None)
    base.update(k)
    SPEC.append(base)


# ---------------------------------------------------------------------------------------------- NEAR-EARTH (10)
B(key='HZ_LUNAR_REGOLITH_SMELTERY', line='NEAR', name='Lunar Regolith Smeltery', tech='TECH_LIQUID_METALS',
  adv='ADVISOR_ECONOMY', com=(10, 0, 0, 0), prod=8, props=[('PROPERTY_AIR_POLLUTION', 10)],
  flav=[('PRODUCTION', 5), ('GOLD', 2)], real=True,
  summary='+8 production, +10 gold; +10 air pollution a turn',
  pedia="Lunar soil is a mixture of oxides: almost half of its mass is oxygen, and most of the rest is silicon, iron, "
        "calcium, aluminium and magnesium. Molten oxide electrolysis, developed by Donald Sadoway's group at MIT for "
        "making steel without carbon, melts such oxides at about 1,600 degrees Celsius and passes a current through "
        "the melt: oxygen bubbles off at one electrode and liquid metal gathers at the other. NASA engineers tested "
        "the method on simulated lunar soil in the 2000s. A near-Earth habitat buys the regolith that the Moon's mass "
        "drivers throw up to it and runs it through a smeltery of this kind, pouring iron and silicon for its works "
        "and breathing the oxygen.",
  strategy="A first works for a young near-Earth habitat: production and some gold from the Moon's soil, at the cost "
           "of a little foul air.",
  icon='A glowing crucible of molten orange metal inside an open truss frame in orbit, the grey Moon behind it. '
       'Orange, steel grey and black.')

B(key='HZ_LUNAR_TELEPRESENCE_HALL', line='NEAR', name='Lunar Telepresence Hall', tech='TECH_THOUGHT_SCANNING',
  adv='ADVISOR_SCIENCE', com=(0, 12, 0, 0), prod=5, spec=[('SPECIALIST_ENGINEER', 1)],
  flav=[('SCIENCE', 4), ('PRODUCTION', 3)], real=True,
  summary='+12 research, +5 production, 1 Engineer slot',
  pedia="A signal from the Earth to the Moon and back takes about two and a half seconds, too long for a driver to "
        "steer a rover over rough ground or a robot hand through delicate work. In 2013 Jack Burns and his colleagues "
        "proposed sending astronauts to the Earth-Moon L2 point, some 60,000 kilometres beyond the far side, to drive "
        "rovers on the far side with a delay of only a fraction of a second. A telepresence hall makes that idea "
        "permanent: rows of operators in a near-Earth habitat, their intentions read straight into the controls by "
        "the neural interfaces of Thought Scanning, working machines on the Moon as if they stood beside them.",
  strategy="Research, some production and an Engineer's post: the near-Earth habitat's short light delay lets its "
           "people work the Moon by hand from orbit.",
  icon='A seated operator wearing a light neural headband, both hands raised, facing a curved window onto a lunar rover '
       'on grey ground. Blue-white, grey and black.')

B(key='HZ_GEOSTATIONARY_SLOT_EXCHANGE', line='NEAR', name='Geostationary Slot Exchange',
  tech='TECH_UBIQUITOUS_COMPUTING', adv='ADVISOR_ECONOMY', com=(25, 5, 0, 0),
  flav=[('GOLD', 6)], real=True,
  summary='+25 gold, +5 research',
  pedia="In October 1945 Arthur C. Clarke, then an officer of the Royal Air Force, described in the magazine Wireless "
        "World three relay stations circling the Earth once a day at a height of about 36,000 kilometres, so that "
        "each would hang still above one place. Syncom 3 reached that orbit in 1964. Because every satellite there "
        "must keep its distance and its own radio frequencies, the ring became a scarce resource: the International "
        "Telecommunication Union allots its positions, and in 1976 eight equatorial states claimed the arc above "
        "their territory in the Bogota Declaration. With Ubiquitous Computing, thousands of stations coordinate "
        "themselves; a near-Earth habitat runs the exchange where their places are leased, swapped and settled.",
  strategy="Gold from the trade in orbital places around the Earth; worth building in any near-Earth habitat.",
  icon='A thin golden ring around a blue Earth, dotted with evenly spaced small satellites, one of them highlighted by a '
       'bright marker. Gold, blue and black.')

B(key='HZ_LUNAR_WATER_DEPOT', line='NEAR', name='Lunar Water Depot', tech='TECH_PLANETARY_EXTRACTION',
  adv='ADVISOR_ECONOMY', com=(15, 0, 0, 0), prod=6, hea=1,
  flav=[('GOLD', 4), ('PRODUCTION', 3)], real=True,
  summary='+15 gold, +6 production, +1 health',
  pedia="On 9 October 2009 the LCROSS spacecraft struck the floor of Cabeus crater near the Moon's south pole, where "
        "sunlight never reaches, and found water ice in the plume of debris - a few percent of the soil by mass. Water "
        "is drink, air and, split into hydrogen and oxygen, rocket propellant. In 2011 Paul Spudis and Tony Lavoie "
        "proposed extracting the polar ice and storing the propellant at a depot in space, so that ships leaving "
        "the Earth's neighbourhood need not lift their fuel out of the planet's deep gravity well. With Planetary "
        "Extraction the plan becomes a business: the depot of a near-Earth habitat buys the Moon's water and sells "
        "it to every passing ship.",
  strategy="Gold and production from the Moon's water, and a little health; the Lagrange Port Authority needs one in "
           "its city.",
  icon='A large white spherical tank with a docked tanker craft, a thin stream of ice blocks arriving from a crescent '
       'Moon. White, pale blue and grey.')

B(key='HZ_DOWNMASS_TERMINAL', line='NEAR', name='Downmass Terminal', tech='TECH_PLANETARY_MANUFACTURING',
  adv='ADVISOR_ECONOMY', com=(30, 0, 0, 0), spec=[('SPECIALIST_MERCHANT', 1)],
  flav=[('GOLD', 6)], real=True,
  summary='+30 gold, 1 Merchant slot',
  pedia="The first thing ever brought back from orbit was a capsule of film: on 19 August 1960 an aircraft caught the "
        "return capsule of Discoverer 14 in mid-air over the Pacific. Since then spacecraft have returned crews, "
        "samples and experiments, and space engineers call the cargo sent down to the Earth downmass. Some goods are "
        "better made in free fall, among them fluoride glass fibres that carry light further when no crystals form "
        "while they are drawn. Planetary Manufacturing makes such goods by the shipload, and a near-Earth habitat is "
        "the one place close enough to sell them below: its terminal packs them into heat-shielded capsules and "
        "drops them to buyers on the Earth.",
  strategy="Gold and a Merchant's post from freight sent down to the Earth; a near-Earth habitat's best earner of the "
           "middle Nanotech era.",
  icon='A blunt cone-shaped return capsule glowing at its heat shield as it falls toward a blue Earth, a parachute '
       'pack on its back. Orange, white and blue.')

B(key='HZ_WHOLE_EARTH_WATCH', line='NEAR', name='Whole-Earth Watch', tech='TECH_ADVANCED_COMPUTERS',
  adv='ADVISOR_SCIENCE', com=(5, 15, 0, 0), cmod=(0, 3, 0, 0),
  flav=[('SCIENCE', 5), ('GOLD', 1)], real=True,
  summary='+15 research, +5 gold, +3 percent research',
  pedia="On 11 December 1966 the satellite ATS-1, a few days after its launch, took one of the first pictures of the "
        "Earth's full disk from geostationary orbit, and weather satellites there have watched the planet's faces "
        "ever since. From 2015 the camera EPIC on the satellite DSCOVR has photographed the whole sunlit Earth many "
        "times a day from the Sun-Earth L1 point, 1.5 million kilometres sunward. A near-Earth habitat sees the whole "
        "Earth all the time. Its watch, running on the Advanced Computers of the age, follows storms, ice, ocean "
        "currents and forests on the scale of the planet and sends its warnings and forecasts to those living below.",
  strategy="Research from watching the weather and climate of the whole Earth, with a small boost to all the city's "
           "research; good in any near-Earth habitat that studies.",
  icon='A full, sunlit blue and white Earth with a great spiral storm, framed in the round lens of a camera mounted on '
       'a satellite. Blue, white and black.')

B(key='HZ_EARTHSIDE_EXOCORTEX_RELAY', line='NEAR', name='Earthside Exocortex Relay', tech='TECH_EXOCORTEX_NETWORKS',
  adv='ADVISOR_SCIENCE', com=(0, 12, 10, 0), props=[('PROPERTY_EDUCATION', 10)],
  flav=[('SCIENCE', 4), ('CULTURE', 3)], real=False,
  summary='+12 research, +10 culture, +10 education a turn',
  pedia="Light needs about an eighth of a second to come down from geostationary orbit and little more than a second "
        "from the Moon. That is quick enough for a mind that works partly in machines, through the Exocortex Networks "
        "of the age, to stay joined to the networks of the Earth: to think together with friends below, to borrow "
        "their archives and to sit in their classrooms. A habitat near Mars is minutes away, one in the outer system "
        "hours, and must think alone. The relay is the near-Earth habitat's wide optical link to the planet, and the "
        "reason many scholars choose to live there.",
  strategy="Research, culture and education from staying joined to the Earth's networks - something only a near-Earth "
           "habitat can do.",
  icon='A beam of light linking a small habitat ring to a blue Earth, the beam drawn as branching neural fibres. Violet, '
       'blue and white.')

B(key='HZ_LAGRANGE_PORT_AUTHORITY', kind='NW', line='NEAR', name='Lagrange Port Authority',
  tech='TECH_SUPERSTRONG_ALLOYS', adv='ADVISOR_ECONOMY', needs=['BUILDING_HZ_LUNAR_WATER_DEPOT'],
  com=(40, 10, 0, 0), prod=10, cmod=(5, 0, 0, 0), gbec=[('BUILDING_HZ_LUNAR_WATER_DEPOT', (4, 0, 0, 0))],
  flav=[('GOLD', 8), ('PRODUCTION', 3)], real=True,
  summary='National Wonder: +40 gold, +10 research, +10 production, +5 percent gold; every Lunar Water Depot of the '
          'empire +4 gold; needs a Lunar Water Depot',
  pedia="A small body can keep station with two large ones at five points where their pulls balance: Leonhard Euler "
        "found three of them around 1750, and in 1772 Joseph-Louis Lagrange added the two that lead and trail the "
        "smaller body. In 1966 Robert Farquhar proposed a relay satellite in a halo orbit around the Earth-Moon L2 "
        "point for an Apollo landing on the far side, and in 1974 Gerard K. O'Neill placed his first space colonies "
        "at the L4 and L5 points. Ships between the Earth, the Moon and the rest of the "
        "system meet at these points, and their traffic needs one authority: it assigns berths, sets the standards "
        "for the trusses and docks built of the Superstrong Alloys of the age, and keeps the record of who is moored "
        "where.",
  strategy="The near-Earth habitats' great port: gold, research and production in its city, and more gold from every "
           "Lunar Water Depot you own. Build it early in a near-Earth habitat that already has a Lunar Water Depot.",
  icon='An emblem: five small stars set in the Lagrange pattern around a large and a small circle, an anchor in the '
       'centre. Gold, navy and white.',
  splash='A vast lattice port hanging in space where five beacon lights mark the balance points between a blue Earth '
         'and the Moon; tankers, tugs and passenger ships queue at its long docking trusses while pilots watch from a '
         'glass control ring. Gold light, steel and deep blue.')

B(key='HZ_EARTHSONG_HALL', line='NEAR', name='Earthsong Hall', tech='TECH_SENTIENT_EARTH',
  adv='ADVISOR_CULTURE', com=(10, 0, 30, 0), hap=3, props=[('PROPERTY_TOURISM', 20)],
  flav=[('CULTURE', 6), ('GOLD', 1)], real=True,
  summary='+30 culture, +10 gold, +3 happiness, +20 tourism a turn',
  pedia="In 1970 the bio-acoustician Roger Payne released Songs of the Humpback Whale, recordings of whales singing in "
        "the deep, and the record helped to start a worldwide campaign to save the whales. In 1998 seismologists in "
        "Japan reported that the Earth itself hums: even on days without earthquakes the planet rings in slow free "
        "oscillations, far below anything an ear can hear. When the planet's sensor networks have grown into the "
        "nervous system of a Sentient Earth, every wind, tide, migration and tremor reaches orbit as it happens. The "
        "Earthsong Hall turns that stream into music, played live a second after it happens below, and the people of "
        "the near-Earth habitats come to listen to the world they came from.",
  strategy="Culture, happiness and visitors from the live sound of the Earth; the Homeworld Trust needs one in its "
           "city.",
  icon='A concert hall with a huge curved window onto a blue Earth, rings of sound waves spreading from the planet '
       'toward a seated audience. Blue, warm gold and white.')

B(key='HZ_HOMEWORLD_TRUST', kind='NW', line='NEAR', name='Homeworld Trust', tech='TECH_HZ_EARTH_RESTORATION',
  adv='ADVISOR_CULTURE', needs=['BUILDING_HZ_EARTHSONG_HALL'], com=(40, 0, 60, 0), hap=3, hea=2,
  cmod=(0, 0, 5, 0), props=[('PROPERTY_TOURISM', 25)], gp=('UNIT_ARTIST', 2),
  flav=[('CULTURE', 8), ('GOLD', 3)], real=True,
  summary='National Wonder: +60 culture, +40 gold, +3 happiness, +2 health, +5 percent culture, +25 tourism, 2 Great '
          'Artist points; needs an Earthsong Hall',
  pedia="In September 1974 Gerard K. O'Neill argued in Physics Today that colonies in space could help with the "
        "Earth's own troubles, among them the search for clean, practical sources of energy, and he later proposed "
        "that the colonies pay their way by building solar power satellites for the planet below. When Earth "
        "Restoration becomes possible, the near-Earth habitats are the ones closest to "
        "the work and most bound to the old world by family, trade and history. The Homeworld Trust is their great "
        "institution: an endowment fed by the habitats' commerce that pays for forests replanted, coasts mended and "
        "wild land given back, and that keeps the habitats' promise to the planet that sent them out.",
  strategy="The near-Earth habitats' tie to the old world: culture, gold, happiness and Great Artist points. Build it "
           "in a near-Earth habitat with an Earthsong Hall.",
  icon='An emblem: a green and blue Earth held in two open hands drawn as orbit lines. Green, blue and gold.',
  splash='A great hall in a near-Earth habitat whose whole far wall is a window onto the Earth, its continents green '
         'again; delegates in plain clothes stand at a long table under hanging banners of leaves and waves. Green, '
         'blue and soft gold.')

# ---------------------------------------------------------------------------------------------- SUNWARD (8)
B(key='HZ_SUNWARD_LOUVRE_ARRAY', line='SUN', name='Sunward Louvre Array', tech='TECH_HZ_SOLAR_GEOENGINEERING',
  adv='ADVISOR_GROWTH', prod=6, hap=2, hea=1,
  flav=[('GROWTH', 4), ('PRODUCTION', 3)], real=False,
  summary='+6 production, +2 happiness, +1 health',
  pedia="Sunlight at the orbit of Venus is nearly twice as strong as at the Earth, and at the orbit of Mercury more "
        "than six times as strong. A habitat sunward of the Earth has more light than it can use and more heat than "
        "it can shed. The louvre array is its heat works: banks of movable vanes and mirrors along the sunward hull that "
        "turn the surplus onto collectors and radiators and hold the hull at a temperature people can live in, "
        "whatever the habitat decides about the length of its days: Solar Geoengineering on the scale of one hull.",
  strategy="The first building of a sunward habitat: production from surplus light, and a gentler climate. The Venus "
           "Shade Directorate needs one in its city.",
  icon='A cylindrical habitat half covered by rows of angled silver louvres, a blazing Sun at one side. Silver, white '
       'and orange.')

B(key='HZ_VENUS_CLOUD_SAMPLING_STATION', line='SUN', name='Venus Cloud Sampling Station',
  tech='TECH_HYPOTHETICAL_BIOCHEMISTRY', adv='ADVISOR_SCIENCE', com=(0, 20, 5, 0),
  spec=[('SPECIALIST_SCIENTIST', 1)], flav=[('SCIENCE', 6)], real=True,
  summary='+20 research, +5 culture, 1 Scientist slot',
  pedia="The surface of Venus is hotter than an oven, but about 50 to 55 kilometres up, in the clouds, temperature and "
        "pressure are close to those at the Earth's surface. In 1967 Harold Morowitz and Carl Sagan asked in the "
        "journal Nature whether life might float there, and in 2020 a team led by Jane Greaves reported phosphine in "
        "those clouds as a possible sign of it; the finding has been disputed ever since. Hypothetical Biochemistry "
        "asks what life could be like in droplets of sulphuric acid. A sunward habitat sends gliders and balloons "
        "into the clouds, lifts the samples back up and studies them in its laboratories.",
  strategy="Research and a Scientist's post from the clouds of Venus; for sunward habitats that study.",
  icon='A small balloon probe with a long sampling line floating in thick pale yellow clouds, a habitat glinting in '
       'the sky above. Pale yellow, ochre and white.')

B(key='HZ_PERIHELION_RELATIVITY_STATION', line='SUN', name='Perihelion Relativity Station',
  tech='TECH_UNIFICATION_PHYSICS', adv='ADVISOR_SCIENCE', com=(0, 30, 5, 0), spec=[('SPECIALIST_SCIENTIST', 1)],
  flav=[('SCIENCE', 7)], real=True,
  summary='+30 research, +5 culture, 1 Scientist slot',
  pedia="In 1859 Urbain Le Verrier found that Mercury's orbit turns a little faster than the pull of the other planets "
        "can explain; later measurements put the excess at about 43 seconds of arc a century. Albert Einstein's "
        "general theory of relativity accounted for exactly that in November 1915. In 1964 Irwin Shapiro proposed a fourth test: radio signals passing close "
        "to the Sun should be delayed by its gravity, and radar echoes from Mercury and Venus soon showed it; in 2002 "
        "the Cassini probe measured the effect to a few parts in a hundred thousand. Where the physicists of "
        "Unification Physics hunt for the smallest flaw in Einstein's theory, the deep gravity near the Sun is the "
        "best laboratory there is, and a sunward habitat keeps the station that uses it.",
  strategy="Research and a Scientist's post; a sunward habitat's main laboratory of the early Transhuman era.",
  icon='A bright Sun with a radio beam bending visibly around its edge between two small spacecraft. Orange, white and '
       'deep violet.')

B(key='HZ_ZERO_BOILOFF_DEPOT', line='SUN', name='Zero-Boil-Off Depot', tech='TECH_CRYONICS',
  adv='ADVISOR_ECONOMY', com=(30, 0, 0, 0), prod=8,
  flav=[('GOLD', 5), ('PRODUCTION', 3)], real=True,
  summary='+30 gold, +8 production',
  pedia="Liquid hydrogen, the best rocket fuel, boils at 20 degrees above absolute zero, and liquid oxygen at 90. In "
        "sunlight a tank warms and its fuel boils away through the vents. Engineers call the cure zero boil-off: "
        "sunshields that keep the tank in shadow, insulation of many thin layers, and small refrigerators that carry "
        "off whatever heat still leaks in. The James Webb Space Telescope, launched on 25 December 2021, shows how far "
        "shielding alone can go - its five-layer sunshield keeps the instruments below about 50 degrees above "
        "absolute zero. Sunward of the Earth the problem is harder still, and a depot that solves it with the "
        "cryogenic engineering of Cryonics becomes the inner system's filling station.",
  strategy="Gold and production from keeping fuel cold where the Sun is fierce; worth building in every sunward "
           "habitat.",
  icon='A cluster of white fuel spheres hidden in the shadow of a stack of thin shining shields facing a blazing Sun. '
       'White, silver and orange.')

B(key='HZ_SUNWARD_SANATORIUM', line='SUN', name='Sunward Sanatorium', tech='TECH_ADVANCED_SHIELDING',
  adv='ADVISOR_GROWTH', hea=3, hap=2, props=[('PROPERTY_DISEASE', -10)],
  flav=[('GROWTH', 5)], real=True,
  summary='+3 health, +2 happiness, -10 disease a turn',
  pedia="In 1903 Niels Finsen received the Nobel Prize in Physiology or Medicine for treating lupus vulgaris, a "
        "tuberculosis of the skin, with concentrated light, and in the same year Auguste Rollier opened his institute "
        "of heliotherapy at Leysin in the Swiss Alps, where patients with tuberculosis of the bones lay for hours in "
        "the mountain sun. Sunward of the Earth the light is far stronger and far more dangerous. Advanced Shielding "
        "lets a habitat choose which part of it comes in: the hard radiation and the burning ultraviolet are stopped, "
        "and a measured dose of the rest falls on the sanatorium's terraces, where the sick rest, air and water are "
        "cleansed by light, and the healthy come to recover from the dim inner hull.",
  strategy="Health, happiness and less disease for a sunward habitat that lets in just the right sunlight.",
  icon='Patients resting on long sunlit terraces behind a filtering screen of violet glass, a blazing Sun beyond. '
       'Gold, violet and white.')

B(key='HZ_VENUS_SHADE_DIRECTORATE', kind='NW', line='SUN', name='Venus Shade Directorate',
  tech='TECH_HZ_PLANETARY_CLIMATE_ENGINEERING', adv='ADVISOR_SCIENCE', needs=['BUILDING_HZ_SUNWARD_LOUVRE_ARRAY'],
  com=(30, 30, 40, 0), prod=10, cmod=(0, 5, 0, 0), gp=('UNIT_GREAT_ENGINEER', 2),
  flav=[('SCIENCE', 5), ('CULTURE', 4), ('GOLD', 2)], real=True,
  summary='National Wonder: +40 culture, +30 research, +30 gold, +10 production, +5 percent research, 2 Great Engineer '
          'points; needs a Sunward Louvre Array',
  pedia="Venus is the hottest planet: its carbon dioxide air, about ninety times as heavy as the Earth's, holds the "
        "surface at about 460 degrees Celsius. In 1991 Paul Birch proposed in the Journal of the British "
        "Interplanetary Society to cool it with a vast sunshade hung near the point between Venus and the Sun where "
        "their pulls balance, cutting off the light until the air itself would freeze out and could be cleared away. "
        "Planetary Climate Engineering makes such a shade buildable, but steering it is the work of generations: how "
        "much light to block, how fast, and for whose good. The directorate in a sunward habitat holds that charge "
        "for its civilization.",
  strategy="The sunward habitats' great institution: research, culture, gold and Great Engineer points. Build it in a "
           "sunward habitat with a Sunward Louvre Array.",
  icon='An emblem: a dark disc partly covering a bright Sun, a yellow planet in its shadow. Black, gold and pale '
       'yellow.',
  splash='A control room with a curved window onto an immense dark sunshade edged in fire, Venus a pale yellow globe '
         'in its shadow far beyond; engineers at long consoles trace the shade on glowing charts. Black, gold and '
         'pale yellow.')

B(key='HZ_BRIGHTFIELD_BIOME', line='SUN', name='Brightfield Biome', tech='TECH_HZ_ECOPOIESIS',
  adv='ADVISOR_GROWTH', com=(0, 0, 10, 0), hea=3, hap=2, props=[('PROPERTY_AIR_POLLUTION', -15)],
  flav=[('GROWTH', 5), ('CULTURE', 2)], real=False,
  summary='+3 health, +2 happiness, +10 culture, -15 air pollution a turn',
  pedia="A leaf on the Earth can use only part of full noon sunlight; beyond that its photosynthesis is saturated and "
        "the extra light only heats and harms it. In the inner system the light is stronger still. Ecopoiesis, the "
        "craft of assembling whole ecosystems, gives a sunward habitat gardens bred for that glare: plants with "
        "paler, tougher leaves, deep shade under several tiers of canopy, and soil life that thrives in the warmth. "
        "They clean the air, cool the hull and give people under the fierce Sun a living landscape that does not "
        "wilt.",
  strategy="Health, happiness and cleaner air for a sunward habitat.",
  icon='Tiers of pale silvery-green foliage under a blinding white sky inside a habitat, deep cool shade beneath. '
       'Silver green, white and dark green.')

B(key='HZ_CORONA_DIVE_HANGAR', line='SUN', name='Corona Dive Hangar', tech='TECH_STELLAR_ENGINE',
  adv='ADVISOR_SCIENCE', com=(0, 45, 0, 0), prod=12, spec=[('SPECIALIST_SCIENTIST', 1)],
  flav=[('SCIENCE', 6), ('PRODUCTION', 2)], real=True,
  summary='+45 research, +12 production, 1 Scientist slot',
  pedia="In 1958 Eugene Parker predicted that the Sun's hot outer atmosphere, the corona, must stream away into space "
        "as a wind. The probe named after him, launched on 12 August 2018, became the first spacecraft to fly through "
        "the corona, and on 24 December 2024 passed about 6.1 million kilometres from the Sun's surface behind a "
        "carbon heat shield. A Stellar Engine works by steering the Sun's own outflow of light and wind, and that "
        "cannot be done without measuring it from inside. The hangar of a sunward habitat builds, launches and "
        "recovers the shielded craft that dive through the corona again and again.",
  strategy="Research, production and a Scientist's post for a sunward habitat of the late Stellar era.",
  icon='A small craft behind a white disc-shaped heat shield plunging into the bright streamers of the solar corona. '
       'White, orange and black.')

# ---------------------------------------------------------------------------------------------- THE BELT AND THE GIANTS (8)
B(key='HZ_ATMOSPHERE_SKIMMER_HANGAR', line='BELT', name='Atmosphere Skimmer Hangar',
  tech='TECH_INTERNAL_SHOCKWAVE_ENGINE', adv='ADVISOR_ECONOMY', com=(15, 0, 0, 0), prod=8,
  flav=[('PRODUCTION', 4), ('GOLD', 3)], real=True,
  summary='+8 production, +15 gold',
  pedia="The giant planets are mostly hydrogen and helium, and Uranus and Neptune hold helium-3, a prized fusion fuel. "
        "Project Daedalus of the British Interplanetary Society (1973-1978) imagined mining helium-3 from Jupiter with "
        "factories hanging from balloons, and in the 2000s Bryan Palaszewski of NASA's Glenn Research Center studied "
        "fleets of aircraft that would cruise in the atmosphere of Uranus, separate the helium-3 and carry it up to "
        "orbit. Engines of the Internal Shockwave kind can breathe the giant's own hydrogen as they fly. A habitat "
        "near a giant keeps the hangar where the skimmers are fitted, fuelled and sent down again.",
  strategy="Production and gold from skimming a giant planet's air; needs outer-system space in the city's reach.",
  icon='A swept-wing craft skimming the banded blue-green cloud tops of an ice giant, a faint shock cone at its nose. '
       'Blue green, white and silver.')

B(key='HZ_ROCK_CRAWLER_GARAGE', line='BELT', name='Rock-Crawler Garage', tech='TECH_HZ_PRESSURIZED_ROVERS',
  gate=('feature', 'FEATURE_ASTEROIDS'), adv='ADVISOR_ECONOMY', com=(10, 0, 0, 0), prod=8,
  spec=[('SPECIALIST_ENGINEER', 1)], flav=[('PRODUCTION', 5), ('GOLD', 2)], real=True,
  summary='+8 production, +10 gold, 1 Engineer slot',
  pedia="On a small asteroid a careless step could throw a walker off into space: gravity there is tens of thousands "
        "of times weaker than on the Earth. In September 2018 the Japanese probe Hayabusa2 set two small rovers down on "
        "the asteroid Ryugu, the first working rovers on an asteroid, and they moved by hopping. Pressurized "
        "Rovers for a crew must hold on instead: they crawl on tracks or legs, anchored with drills, harpoons and "
        "nets, and carry their people from one claim to the next. A habitat among the asteroids keeps a garage where "
        "its crawlers are mended between sorties.",
  strategy="Production, gold and an Engineer's post for a habitat with asteroids in reach; the Belt Claims Registry "
           "needs one in its city.",
  icon='A squat pressurized rover with many short legs and anchor cables gripping a dark boulder-strewn asteroid. '
       'Dark grey, yellow and white.')

B(key='HZ_ELECTRODYNAMIC_TETHER_STATION', line='BELT', name='Electrodynamic Tether Station',
  tech='TECH_HZ_ARTIFICIAL_MAGNETOSPHERES', adv='ADVISOR_ECONOMY', com=(15, 0, 0, 0), prod=12,
  flav=[('PRODUCTION', 5), ('GOLD', 2)], real=True,
  summary='+12 production, +15 gold',
  pedia="A wire moving through a magnetic field becomes a generator. In February 1996 the Space Shuttle Columbia "
        "unreeled the Italian tethered satellite TSS-1R on a conducting line; more than 19 kilometres of it were out, "
        "at about 3,500 volts, when the current melted the line and it snapped. Around a giant planet, whose magnetic field is "
        "strong and turns with the planet, a long tether can draw power from the motion between itself and the "
        "field. Artificial Magnetospheres teach a habitat how to live inside such fields; the tether station turns "
        "them into work.",
  strategy="Production and gold from a giant planet's magnetic field; needs outer-system space in the city's reach.",
  icon='A long thin glowing line trailing from a small station across the curved bands of a giant planet, faint '
       'aurora below. Blue, violet and gold.')

B(key='HZ_PROSPECTORS_SUIT_HALL', line='BELT', name="Prospectors' Suit Hall", tech='TECH_COMPREHENSIVE_CYBERNETICS',
  gate=('feature', 'FEATURE_ASTEROIDS'), adv='ADVISOR_GROWTH', prod=10, hea=1, hap=1,
  spec=[('SPECIALIST_ENGINEER', 1)], flav=[('PRODUCTION', 4), ('GROWTH', 2)], real=True,
  summary='+10 production, +1 health, +1 happiness, 1 Engineer slot',
  pedia="A space suit is a small spacecraft and an awkward one: filled with gas it is stiff, and a day's work in it "
        "exhausts the hands. In 1968 Paul Webb proposed the Space Activity Suit, an elastic garment that would press "
        "directly on the skin instead, and from the early 2000s Dava Newman's team at MIT developed the BioSuit on the "
        "same idea. Prospectors on the asteroids spend more of their lives outside than anyone, and Comprehensive "
        "Cybernetics joins the suit to its wearer: powered joints, and sensors felt as directly as touch. The suit "
        "hall fits, mends and adapts them.",
  strategy="Production, a little health and happiness, and an Engineer's post for a habitat with asteroids in reach.",
  icon='A sleek close-fitting space suit with lines of powered joints, standing on a rock with a hand-held drill. '
       'White, orange and dark grey.')

B(key='HZ_ABLATION_TUG_STATION', line='BELT', name='Ablation Tug Station', tech='TECH_SOLAR_ORDNANCE',
  gate=('feature', 'FEATURE_ASTEROIDS'), adv='ADVISOR_ECONOMY', com=(20, 0, 0, 0), prod=12,
  flav=[('PRODUCTION', 5), ('GOLD', 3)], real=True,
  summary='+12 production, +20 gold',
  pedia="In 1993 Jay Melosh and Ivan Nemchinov proposed in Nature a gentle way to move an asteroid: focus sunlight with a large "
        "mirror onto a spot of its surface, and the rock boiling off acts as a rocket exhaust that pushes it, slowly "
        "but without fuel. The idea was studied for turning dangerous asteroids aside. With the Solar Ordnance of the "
        "age, mirrors and lasers able to deliver concentrated light across great distances, a habitat among the "
        "asteroids can steer chosen rocks to its smelters instead. The tug station aims the beams and tracks the "
        "rocks on their way in.",
  strategy="Production and gold from steering asteroids home with light; needs asteroids in the city's reach.",
  icon='A large concave mirror focusing a bright beam onto a tumbling asteroid, a plume of glowing vapour jetting from '
       'the spot. Silver, orange and black.')

B(key='HZ_BELT_CLAIMS_REGISTRY', kind='NW', line='BELT', name='Belt Claims Registry', tech='TECH_GEOSCULPTING',
  gate=('feature', 'FEATURE_ASTEROIDS'), adv='ADVISOR_ECONOMY', needs=['BUILDING_HZ_ROCK_CRAWLER_GARAGE'],
  com=(70, 20, 0, 0), prod=20, cmod=(5, 0, 0, 0), props=[('PROPERTY_CRIME', -15)],
  flav=[('GOLD', 8), ('PRODUCTION', 3)], real=True,
  summary='National Wonder: +70 gold, +20 research, +20 production, +5 percent gold, -15 crime a turn; needs a '
          'Rock-Crawler Garage and asteroids in reach',
  pedia="The Outer Space Treaty, opened for signature on 27 January 1967, forbids any state to claim the Moon or other "
        "celestial bodies as its own. It says nothing clear about the rock taken from them, and the United States "
        "in 2015 and Luxembourg in 2017 passed laws granting their citizens ownership of resources they mine in "
        "space. When habitats can reshape whole asteroids - the work of Geosculpting - who may take which rock "
        "becomes the belt's great question. The registry keeps the record of claims, surveys and boundaries among "
        "the asteroids and settles disputes, and every crew trusts it because no single crew runs it.",
  strategy="The belt's great institution: gold, research, production and order. Build it in a habitat among the "
           "asteroids that has a Rock-Crawler Garage.",
  icon='An emblem: a rough asteroid outlined in gold over a ledger page with a stamped seal. Gold, dark grey and red.',
  splash='A crowded registry hall carved inside a hollowed asteroid, its walls lined with glowing maps of rocks and '
         'claim boundaries; prospectors in work suits queue at long counters while clerks stamp records. Gold, '
         'rust and dark stone.')

B(key='HZ_SMALL_MOON_WORLDHOUSE', line='BELT', name='Small-Moon Worldhouse', tech='TECH_PARATERRAFORMING',
  gate=('feature', 'FEATURE_SMALL_MOON'), adv='ADVISOR_CULTURE', com=(0, 0, 25, 0), prod=10, hea=3, hap=2,
  props=[('PROPERTY_TOURISM', 15)], flav=[('CULTURE', 4), ('GROWTH', 4)], real=True,
  summary='+25 culture, +10 production, +3 health, +2 happiness, +15 tourism a turn; needs a small moon in reach',
  pedia="In 1992 Richard Taylor proposed in the Journal of the British Interplanetary Society a shortcut to "
        "terraforming that he called paraterraforming: instead of changing a whole world's air, build a roof over "
        "part of it - a worldhouse - and fill the space underneath with breathable air that holds the roof up. On a "
        "small moon of a giant planet, weak gravity makes the roof light, and the whole moon can be covered. A "
        "habitat near a giant builds such a worldhouse on its moonlet as park, farm and second home, where people "
        "walk on real ground under the planet's banded face.",
  strategy="Culture, health, happiness and some production for a habitat with a small moon in reach.",
  icon='A small cratered moon wrapped in a clear quilted dome, green patches beneath, a ringed giant planet behind. '
       'Green, clear blue and tan.')

B(key='HZ_CLOUD_CITY_CONSULATE', line='BELT', name='Cloud-City Consulate', tech='TECH_JOVIAN_TERRAFORMING',
  adv='ADVISOR_ECONOMY', com=(50, 0, 20, 0), spec=[('SPECIALIST_MERCHANT', 1)],
  flav=[('GOLD', 6), ('CULTURE', 2)], real=False,
  summary='+50 gold, +20 culture, 1 Merchant slot',
  pedia="Jovian Terraforming fills the skies of the giant planets with floating cities, hanging in the layers where "
        "the air is warm and the pressure bearable. Their people live far below the habitats in orbit, at the bottom "
        "of a deep gravity well, and everything they buy or sell and everyone who visits them passes through the "
        "habitats above. The consulate in such a habitat speaks for the cloud cities there: it books freight, "
        "registers ships, settles disputes and hosts their envoys, and much of the trade between the giant's skies "
        "and the rest of the system is signed in its rooms.",
  strategy="Gold, culture and a Merchant's post from the trade of a giant planet's cloud cities; needs outer-system "
           "space in the city's reach.",
  icon='A domed floating city hanging under a balloon in orange cloud bands, a shuttle rising from it toward a habitat '
       'ring above. Orange, cream and blue.')

# ---------------------------------------------------------------------------------------------- THE FAR DARK (6)
B(key='HZ_AUTONOMY_WORKS', line='DARK', name='Autonomy Works', tech='TECH_CYBERNETICS',
  adv='ADVISOR_SCIENCE', com=(0, 10, 0, 0), prod=8,
  flav=[('PRODUCTION', 4), ('SCIENCE', 3)], real=True,
  summary='+8 production, +10 research',
  pedia="Norbert Wiener named the science of control and communication in animals and machines cybernetics in 1948. "
        "Its oldest lesson is feedback: a system that measures its own result and corrects itself. Beyond Neptune "
        "feedback must be local, because a radio message to the Earth and back takes eight hours or more. In May 1999 "
        "the program Remote Agent flew the probe Deep Space 1 with no human in the loop, the first time an "
        "artificial-intelligence system controlled a spacecraft without human supervision. The autonomy works of a far-dark habitat build machines in "
        "that spirit - tugs, miners and probes that decide for themselves because no one can answer them in time.",
  strategy="Production and research for a habitat beyond Neptune; the Wild Worlds Trust needs one in its city.",
  icon='A small spider-like robot probe on an icy rock, its sensor head lit, a faint dot of the distant Sun behind it. '
       'Ice blue, grey and amber.')

B(key='HZ_LONG_HAUL_ANTENNA_YARD', line='DARK', name='Long-Haul Antenna Yard', tech='TECH_HZ_IN_SPACE_ASSEMBLY',
  adv='ADVISOR_ECONOMY', com=(15, 10, 5, 0),
  flav=[('GOLD', 3), ('SCIENCE', 3)], real=True,
  summary='+15 gold, +10 research, +5 culture',
  pedia="When New Horizons flew past Pluto on 14 July 2015 it could send its pictures home at only one or two thousand "
        "bits a second, and the last of the data reached the Earth more than a year later. A radio signal weakens "
        "with the square of the distance, so every doubling of distance cuts it fourfold. The cure is size: dishes "
        "and laser telescopes far larger than any rocket could carry, assembled where they are used. In-Space "
        "Assembly lets a far-dark habitat build antennas hundreds of metres across, and the yard that makes them keeps "
        "its people in touch with the inner system.",
  strategy="Gold, research and a little culture from keeping a far-dark habitat in touch with the rest of the system.",
  icon='A huge thin dish antenna being assembled from hexagonal panels by small robots in the dark, a faint Sun far '
       'away. Silver, black and pale blue.')

B(key='HZ_FUSION_HEARTH', line='DARK', name='Fusion Hearth', tech='TECH_HYPERMAGNETICS',
  adv='ADVISOR_ECONOMY', com=(10, 0, 0, 0), prod=15, hap=1,
  flav=[('PRODUCTION', 6)], real=True,
  summary='+15 production, +10 gold, +1 happiness',
  pedia="At Pluto's distance sunlight is more than a thousand times weaker than at the Earth: a solar panel that would "
        "power a house in Earth orbit barely lights a lamp. The probes of the outer system have flown on the heat of "
        "decaying plutonium instead, but the works of a habitat of thousands need far more. Its hearth is a fusion "
        "power plant, its burning plasma held away from every wall by the strong fields of Hypermagnetics and fed "
        "with deuterium from the ices that lie everywhere out here. It runs the smelters, printers and pumps of the "
        "far dark, and its waste heat keeps the hull warm.",
  strategy="Production, gold and a little happiness for a habitat beyond Neptune, where sunlight is too weak to run "
           "industry.",
  icon='A glowing blue-white ring of plasma inside a dark magnetic coil housing, frost on the outer shell. Blue white, '
       'black and frost white.')

B(key='HZ_TERRAFORMERS_ICE_WHARF', line='DARK', name="Terraformers' Ice Wharf", tech='TECH_LUNAR_TERRAFORMING',
  adv='ADVISOR_ECONOMY', com=(45, 0, 0, 0), prod=18,
  flav=[('GOLD', 5), ('PRODUCTION', 4)], real=True,
  summary='+45 gold, +18 production',
  pedia="On 14 July 2015 New Horizons found the heart-shaped plain of Sputnik Planitia on Pluto: a glacier of frozen "
        "nitrogen about a thousand kilometres wide. Nitrogen is what the Earth's air is mostly made of, and what most "
        "moons lack. In 1993 Robert Zubrin and Christopher McKay suggested steering ammonia-rich bodies from the "
        "outer system into Mars to give it nitrogen and warmth. With Lunar Terraforming the moons of the system need "
        "air by the billions of tonnes, and the far dark holds it as ice. The wharf of a far-dark habitat quarries, "
        "packs and launches that ice sunward.",
  strategy="Gold and production from shipping the far dark's ices inward to the moons being terraformed.",
  icon='Large blocks of pale pink-white nitrogen ice stacked on a long open wharf in the dark, a mass-driver rail '
       'pointing sunward. Pale pink, white and black.')

B(key='HZ_WILD_WORLDS_TRUST', kind='NW', line='DARK', name='Wild Worlds Trust',
  tech='TECH_PLANET_ENGINEERING', adv='ADVISOR_ECONOMY', needs=['BUILDING_HZ_AUTONOMY_WORKS'],
  com=(40, 40, 40, 0), prod=20, maint=-5, gp=('UNIT_GREAT_STATESMAN', 2),
  flav=[('GOLD', 4), ('SCIENCE', 4), ('CULTURE', 3), ('PRODUCTION', 3)], real=True,
  summary='National Wonder: +40 gold, +40 research, +40 culture, +20 production, -5 percent maintenance, 2 Great '
          'Statesman points; needs an Autonomy Works',
  pedia="In 2019 Martin Elvis and Tony Milligan asked in the journal Acta Astronautica how much of the Solar System "
        "should be left as wilderness. Their answer was a rule: while economies keep growing exponentially, use no "
        "more than one eighth of the system's exploitable resources and leave the other seven eighths alone - a "
        "tripwire that would leave a few doubling times in which to change course. When Planet Engineering can "
        "reshape whole worlds, most of what is still untouched lies in the far dark. The Wild Worlds Trust is its "
        "great institution: it surveys the dwarf planets and icy bodies, decides with the far habitats which of them "
        "shall stay as they are, licenses the works on the rest and keeps the account.",
  strategy="The far dark's great institution: gold, research, culture, production, lower upkeep and Great Statesman "
           "points. Build it in a habitat beyond Neptune with an Autonomy Works.",
  icon='An emblem: a circle cut into eight parts around a dim distant Sun, seven of them left dark and plain, one '
       'marked with a small tool. Silver, deep blue and amber.',
  splash='A quiet map room inside an ice-walled habitat, wardens in plain coats around a great dark globe-chart of '
         'icy worlds, most of them ringed in green as untouched, a few marked for work; through a window a pale '
         'dwarf planet hangs in the dark. Deep blue, green and amber lamplight.')

B(key='HZ_FOUR_SEASONS_GARDEN', line='DARK', name='Garden of the Four Seasons', tech='TECH_ARTIFICIAL_STARS',
  adv='ADVISOR_CULTURE', com=(0, 0, 35, 0), hap=3, hea=2,
  flav=[('CULTURE', 5), ('GROWTH', 4)], real=True,
  summary='+35 culture, +3 happiness, +2 health',
  pedia="In 1949 the botanist Frits Went opened the first phytotron, the Earhart Plant Research Laboratory at the "
        "California Institute of Technology, where plants grew under whatever climate he set: day length, warmth and "
        "damp chosen room by room. Beyond Neptune there is no climate to choose from. The Sun is only the brightest "
        "star, and a habitat's year is whatever it decides. Artificial Stars give light of any colour and strength, "
        "and with them a far-dark habitat runs the Earth's old year in one great garden: lengthening days and "
        "blossom, long warm evenings, harvest and falling leaves, short days and snow. Its people keep their "
        "festivals by it, and children born in the dark learn what a season was.",
  strategy="Culture, happiness and health for a habitat beyond Neptune: the Earth's seasons kept in a garden.",
  icon='A walled garden inside a cylindrical habitat in four quarters - spring blossom, green summer, red autumn, '
       'snow - each under its own small bright light. Pink, green, red and white.')


# ====================================================================================== EMIT
def esc(s):
    return s.replace('&', 'and')


def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def slot_of(e):
    return SLOTS[e['tech']]


def era(e):
    return slot_of(e)['era']


def cost(e):
    return COSTS[slot_of(e)['cost_col']][e['kind']]


def cats(e):
    return LINES[e['line']][1]


def gate(e):
    """('terrain', T) / ('feature', F) / None"""
    return e['gate'] if e['gate'] else LINES[e['line']][2]


def in_city(e):
    return ([DEEP_CORE] if e['line'] != 'NEAR' else []) + list(e['needs'])


def L(tag, items):
    return (tag, items)


def emit(out, ind, tag, v):
    t = '\t' * ind
    if isinstance(v, list):
        out.append('%s<%s>' % (t, tag))
        for ctag, cval in v:
            emit(out, ind + 1, ctag, cval)
        out.append('%s</%s>' % (t, tag))
    else:
        out.append('%s<%s>%s</%s>' % (t, tag, v, tag))


def building_xml(e):
    t = 'BUILDING_' + e['key']
    T = [('Type', t)]
    if e['kind'] == 'NW':
        T.append(('iMaxPlayerInstances', 1))
    T.append(('MapCategoryTypes', [('MapCategoryType', c) for c in cats(e)]))
    T += [('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
          ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'), ('Advisor', e['adv']), ('ArtDefineTag', 'ART_DEF_' + t)]
    if e['kind'] == 'NW':
        T.append(('MovieDefineTag', 'ART_DEF_MOVIE_' + e['key']))
    T += [('fVisibilityPriority', 1), ('PrereqTech', e['tech'])]
    g = gate(e)
    if g and g[0] == 'terrain':
        T.append(('PrereqOrTerrain', [('PrereqTerrain', [('TerrainType', g[1]), ('bPrereqTerrain', 1)])]))
    elif g and g[0] == 'feature':
        T.append(('PrereqOrFeature', [('PrereqFeature', [('FeatureType', g[1]), ('bPrereqFeature', 1)])]))
    if in_city(e):
        T.append(('PrereqInCityBuildings', [('BuildingType', b) for b in in_city(e)]))
    sizes = {'REG': (1, 1, 1, 1), 'NW': (1, 0, 0, 1)}[e['kind']]
    T += [('iCost', cost(e)), ('iCostSizeModifier', sizes[0]), ('iCostCountModifier', sizes[1]),
          ('iCostMaterialsModifier', sizes[2]), ('iCostComplexityModifier', sizes[3]), ('iHurryCostModifier', 10000)]
    if e['hap']:
        T.append(('iHappiness', e['hap']))
    if e['hea']:
        T.append(('iHealth', e['hea']))
    if e['prod']:
        T.append(('YieldChanges', [('iYield', x) for x in trim([0, e['prod']])]))
    if any(e['com']):
        T.append(('CommerceChanges', [('iCommerce', x) for x in trim(e['com'])]))
    if e['cmod']:
        T.append(('CommerceModifiers', [('iCommerce', x) for x in trim(e['cmod'])]))
    if e['maint']:
        T.append(('iMaintenanceModifier', e['maint']))
    if e['spec']:
        T.append(('SpecialistCounts', [('SpecialistCount', [('SpecialistType', s), ('iSpecialistCount', n)])
                                       for s, n in e['spec']]))
    if e['gbec']:
        T.append(('GlobalBuildingExtraCommerces',
                  [('BuildingExtraCommerce', [('BuildingType', b), ('CommerceChanges', [('iCommerce', x)
                                                                                        for x in trim(c)])])
                   for b, c in e['gbec']]))
    if e['props']:
        T.append(('PropertyManipulators', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'),
                                                               ('PropertyType', p), ('iAmountPerTurn', n)])
                                           for p, n in e['props']]))
    if e['gp']:
        T += [('GreatPeopleUnitType', e['gp'][0]), ('iGreatPeopleRateChange', e['gp'][1])]
    T.append(('iAsset', {'NW': 10, 'REG': 4}[e['kind']]))
    T.append(('Flavors', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in e['flav']]))
    if e['kind'] == 'NW':
        T.append(('bNeverCapture', 1))
    else:
        T.append(('iConquestProb', 66))
    out = ['\t\t<BuildingInfo>']
    for tag, v in T:
        emit(out, 3, tag, v)
    out.append('\t\t</BuildingInfo>')
    return out


def write(path, text):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    io.open(path, 'w', encoding='ascii', newline='\n').write(text)


def art_id(e):
    return 'hz_' + e['key'][len('HZ_'):].lower()


def text_entries():
    out = []
    for e in SPEC:
        k = 'TXT_KEY_BUILDING_' + e['key']
        out += [(k, e['name']), (k + '_PEDIA', e['pedia']), (k + '_STRATEGY', e['strategy'])]
    return out


def ordered():
    return sorted(SPEC, key=lambda e: (LINE_ORDER.index(e['line']), slot_of(e)['x'], e['key']))


def main():
    gen = 'Generated by HorizonsDev/staging/BZ/_work/gen_bz.py - do not edit by hand.'
    nreg = sum(1 for e in SPEC if e['kind'] == 'REG')
    nnw = sum(1 for e in SPEC if e['kind'] == 'NW')
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch BZ (round 9 "Firmament", Reaches): place-bound buildings for orbital cities in '
           'four lines - near-Earth, sunward, the belt and the giants, the far dark - %d ordinary buildings and %d '
           'National Wonders. %s -->' % (nreg, nnw, gen),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">', '\t<BuildingInfos>']
    for e in ordered():
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(BZ, 'Modules', 'Horizons', 'Horizons_BZ_CIV4BuildingInfos.xml'), '\n'.join(xml))

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(BZ, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_BZ_CIV4GameText.xml'), '\n'.join(txt))

    art = ['id\tkind\tsubject\tbrief']
    for e in ordered():
        art.append('\t'.join((art_id(e), 'icon', e['name'],
                              e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        if e['kind'] == 'NW':
            art.append('\t'.join((art_id(e), 'splash', e['name'],
                                  e['splash'] + ' National Wonder splash; no readable text.')))
    write(os.path.join(BZ, 'art_BZ.tsv'), '\n'.join(art) + '\n')

    tab = ['# Batch BZ - what the generator wrote (table)', '',
           '| Type | name | class | line | technology | era | cost | gate | effect |',
           '|---|---|---|---|---|---|---|---|---|']
    for e in ordered():
        g = gate(e)
        tab.append('| BUILDING_%s | %s | %s | %s | %s | %s | %d | %s | %s |' % (
            e['key'], e['name'], e['kind'], LINES[e['line']][0], e['tech'], era(e), cost(e),
            ('%s %s' % (g[0], g[1])) if g else 'CISLUNAR only', e['summary']))
    write(os.path.join(HERE, 'table_bz.md'), '\n'.join(tab) + '\n')

    print('written: %d buildings (%d REG, %d NW), %d text entries, %d art rows' % (
        len(SPEC), nreg, nnw, len(text_entries()), len(art) - 1))
    for e in ordered():
        print('  %-3s %-4s %-38s %-38s %6d  %s' % (e['kind'], e['line'], e['key'], e['tech'], cost(e),
                                                 e['summary'][:70]))


if __name__ == '__main__':
    main()
