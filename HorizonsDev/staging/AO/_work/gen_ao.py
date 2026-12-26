# -*- coding: utf-8 -*-
"""gen_ao.py - single source of truth for Horizons batch AO (round 6 "Atlas", Outbound part 1):
six World Wonders that look and reach beyond the Solar System, and 15 "the report comes back" events.

Writes, relative to the batch folder (the parent of this _work folder):
    Modules/Horizons/Horizons_AO_CIV4BuildingInfos.xml
    Modules/Horizons/Horizons_AO_CIV4EventTriggerInfos.xml
    Modules/Horizons/Horizons_AO_CIV4EventInfos.xml
    XML/GameText/Modules/Horizons/Horizons_AO_CIV4GameText.xml
    art_AO.tsv

Wonder writer derived from staging/OW/_work/gen_ow.py, event writer from staging/OE/_work/gen_oe.py (element order of
C2C_CIV4BuildingsSchema / C2C_CIV4EventSchema).  Edit the DATA section, then:  python gen_ao.py [--table]
verify_ao.py checks the written files independently.
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
BUTTON = ',Art/Interface/Buttons/Process/Blank.dds,Art/Interface/Buttons/Beyond_the_Sword_Atlas.dds,8,5'
CIS = ['MAPCATEGORY_CISLUNAR']
DEEP = ['MAPCATEGORY_SOLAR_SYSTEM']
LUNAR = ['MAPCATEGORY_LUNAR']
R, G, C, E = 'COMMERCE_RESEARCH', 'COMMERCE_GOLD', 'COMMERCE_CULTURE', 'COMMERCE_ESPIONAGE'

# ====================================================================================== DATA: WONDERS
# key = Type without BUILDING_.  commerce / cmod = (gold, research, culture, espionage); yields = (food, prod, commerce)
# gbec = GlobalBuildingExtraCommerces [(building, (g, r, c, e))]
# ypp = YieldPerPopChanges (f, p, c), cpp = CommercePerPopChanges (g, r, c, e): hundredths per citizen (100 = 1 each),
#   the round-3 megacity standard (OW: Noordung's Wheel 100 research, Droplet Curtain 100 production, Monument 150 culture)
# fspec = FreeSpecialistCounts: free GREAT specialists instead of GreatPeopleUnitType points - great-person UNITS are
#   MAPCATEGORY_EARTH and would be trapped in a space city (review B, AO-1); a specialist stays in the city by nature
#   (CvCity::processBuilding loops every specialist type, CvCity.cpp 4759-4765)
W = [
    dict(key='HZ_LUNAR_ARK', name='The Lunar Ark', cats=LUNAR, tech='TECH_CRYONICS', cost=30255,
         adv='ADVISOR_GROWTH', sound='AS2D_BUILD_ARBORETUM', flav=[('FLAVOR_GROWTH', 10), ('FLAVOR_SCIENCE', 4)],
         terrain=['TERRAIN_LUNAR_RILLE'], incity=['BUILDING_SPACE_COLONY_LUNAR_BASE'],
         ints=[('iGlobalHealth', 2)], commerce=(0, 0, 40, 0), ypp=(100, 0, 0),
         gbec=[('BUILDING_PANSPECIES_GENE_BANK', (0, 6, 0, 0)), ('BUILDING_FB11_ORBITAL_GENOME_VAULT', (0, 6, 0, 0))],
         props=[('PROPERTY_DISEASE', -10)],
         where='Luna: a lunar base with a rille (collapsed lava tube) in reach',
         effect='+2 health in all cities; +1 food per citizen in its city (strains for the lunar farms); +6 research on '
                'every Panspecies Gene Bank and Orbital Genome Vault you own; +40 culture, disease -10'),
    dict(key='HZ_STARSHADE_FLOTILLA', name='Starshade Flotilla', cats=CIS, tech='TECH_OPTRONICS', cost=30755,
         adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_OBSERVATORY', flav=[('FLAVOR_SCIENCE', 10)],
         incity=['BUILDING_SPACE_COLONY_CISLUNAR', 'BUILDING_CISLUNAR_TELESCOPE'],
         commerce=(0, 0, 20, 0), cpp=(0, 50, 0, 0), specs=[('SPECIALIST_SCIENTIST', 2)],
         gbec=[('BUILDING_CISLUNAR_TELESCOPE', (0, 12, 0, 0)), ('BUILDING_DEEP_SPACE_TELESCOPE', (0, 12, 0, 0)),
               ('BUILDING_LUNAR_OBSERVATORY', (0, 12, 0, 0))],
         where='cislunar habitat with a Cislunar Telescope',
         effect='+12 research on every Cislunar Telescope, Deep Space Telescope and Lunar Observatory you own; '
                '+0.5 research per citizen; +20 culture, 2 scientist slots'),
    dict(key='HZ_SAILBEAM_ARRAY', name='Sailbeam Array', cats=DEEP, tech='TECH_SOLAR_ORDNANCE', cost=33255,
         adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_SPACEWAY', flav=[('FLAVOR_GOLD', 8), ('FLAVOR_SCIENCE', 4)],
         terrain=['TERRAIN_MERCURY'], incity=['BUILDING_SPACE_COLONY_DEEP_SPACE'],
         commerce=(0, 0, 30, 0), cpp=(100, 0, 0, 0),
         # live FutureBuildings Types only (the installed Horizons Types are unknown to the batch validator):
         # Kare's sailbeam ends at a magnetic sail that catches the plasma; beam directors are the same optics
         gbec=[('BUILDING_FB4_CISLUNAR_MAGSAIL_TUGS', (20, 10, 0, 0)), ('BUILDING_FB12_BEAM_DIRECTOR_ARRAY', (0, 10, 0, 5))],
         where='deep-space colony with Mercury in reach (near the Sun)',
         effect='+1 gold per citizen (beamed freight); +20 gold +10 research on every Magsail Tug Flotilla and +10 '
                'research +5 espionage on every Cislunar Beam Director Array you own; +30 culture'),
    dict(key='HZ_PROJECT_DAEDALUS', name='Project Daedalus', cats=DEEP, tech='TECH_NUCLEAR_PULSE_PROPULSION', cost=33755,
         adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_FACTORY', flav=[('FLAVOR_PRODUCTION', 10), ('FLAVOR_SCIENCE', 4)],
         terrain=['TERRAIN_JUPITER'], incity=['BUILDING_SPACE_COLONY_DEEP_SPACE'],
         fspec=[('SPECIALIST_GREAT_ENGINEER', 2)], ypp=(0, 100, 0), commerce=(0, 0, 30, 0),
         gbec=[('BUILDING_FB5_HELIUM_THREE_SCOOP', (5, 5, 0, 0)), ('BUILDING_FB7_JOVIAN_HELIUM_SEPARATION', (5, 5, 0, 0))],
         where='deep-space colony with Jupiter in reach (its helium-3)',
         effect='+1 production per citizen; 2 free Great Engineer specialists; +30 culture; +5 gold +5 research on '
                'every Helium-3 Scoop Fleet and Helium-3 Separation Plant you own'),
    dict(key='HZ_OORT_RELAY_CHAIN', name='Oort Relay Chain', cats=DEEP, tech='TECH_FUSION_SPACECRAFT', cost=34755,
         adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_SPACEWAY', flav=[('FLAVOR_SCIENCE', 8), ('FLAVOR_ESPIONAGE', 4)],
         feature=['FEATURE_OORT_CLOUD'], incity=['BUILDING_SPACE_COLONY_DEEP_SPACE'],
         ints=[('iLineOfSight', 2)], commerce=(0, 0, 30, 0), cpp=(0, 50, 0, 50),
         gbec=[('BUILDING_SPACE_COLONY_DEEP_SPACE', (0, 10, 0, 5))],
         where='deep-space colony with the Oort cloud in reach (the map rim)',
         effect='+10 research and +5 espionage in every deep-space colony you own; +0.5 research and +0.5 espionage '
                'per citizen; +30 culture, +2 sight'),
    dict(key='HZ_SOLAR_GRAVITATIONAL_LENS', name='Solar Gravitational Lens Telescope', cats=DEEP,
         tech='TECH_PLANET_SCANNING', cost=37755,
         adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_OBSERVATORY', flav=[('FLAVOR_SCIENCE', 10)],
         terrain=['TERRAIN_TRANSNEPTUNIAN_SPACE'], incity=['BUILDING_SPACE_COLONY_DEEP_SPACE'],
         fspec=[('SPECIALIST_GREAT_SCIENTIST', 2)], cpp=(0, 150, 0, 0), commerce=(0, 0, 40, 0), cmod=(0, 25, 0, 0),
         where='deep-space colony with trans-Neptunian space in reach',
         effect='+1.5 research per citizen and +25 percent research in the city; 2 free Great Scientist specialists; '
                '+40 culture'),
]

T = {}  # key -> (pedia, strategy)
T['HZ_LUNAR_ARK'] = (
    "A seed bank on Earth is only as safe as the Earth. The Svalbard Global Seed Vault, opened in 2008 inside an Arctic "
    "mountain, holds more than a million seed samples, and in 2015 it returned seeds that the research centre ICARDA "
    "had stored there before war drove it out of Aleppo, so that the collection could be grown again. In March 2021 "
    "Jekan Thanga and colleagues at the University of Arizona proposed going further: a lunar ark buried in one of "
    "the Moon's lava tubes, holding frozen seeds, spores, sperm and eggs of some 6.7 million species. Rock overhead "
    "would shield it from radiation, meteorites and the swing between lunar day and night; the samples would still "
    "need cryogenic cooling, to about minus 180 degrees for seeds and minus 196 for animal cells, powered by sunlight. "
    "It was a conference paper, not a mission: an insurance policy for life, written by engineers.",
    "A lunar World Wonder for a city beside a rille: better health in every city of the empire, food that grows with "
    "its own city, and extra research from every gene bank and genome vault you own.")
T['HZ_STARSHADE_FLOTILLA'] = (
    "A planet like the Earth, seen from another star, is about ten billion times fainter than its sun and lies almost "
    "in its glare. In 1962 Lyman Spitzer suggested blocking the starlight with a screen flown far in front of a space "
    "telescope. A plain disc does not work, because light bends round its edge; in 2006 Webster Cash of the University "
    "of Colorado showed in Nature that a screen with a ring of carefully shaped petals cancels that bending, and he "
    "called the mission New Worlds Observer. Later NASA studies sized starshades a few tens of metres across, folded "
    "like origami for launch and flown tens of thousands of kilometres ahead of their telescope. A starshade must "
    "travel for days or weeks to line up on each new star, so a flotilla of them, each moving into place while another "
    "is in use, keeps a telescope looking instead of waiting.",
    "A cislunar World Wonder that makes every space telescope you own better: extra research on each Cislunar "
    "Telescope, Deep Space Telescope and Lunar Observatory, and research that grows with its city. Needs a Cislunar "
    "Telescope in the city.")
T['HZ_SAILBEAM_ARRAY'] = (
    "Light carries very little momentum, so a laser cannot push hard - but it can push for a long time and never runs "
    "out of fuel. The physicist Robert Forward first suggested laser-pushed sails in 1962; in 1984 he described "
    "interstellar sails driven by lasers in orbit near Mercury, where sunlight to power them is strongest, focused through a lens about a thousand "
    "kilometres wide. In 2001 Jordin Kare proposed a twist he called the sailbeam: instead of one great sail, a stream "
    "of tiny ones, each accelerated very hard over a short distance, chases the probe and is turned into plasma that "
    "pushes it - a way round the need to keep a laser focused across enormous distances. Breakthrough Starshot, "
    "announced in 2016, scaled the idea down to chips of a few grams riding a laser on the ground. No such array has "
    "been built. A laser this strong is also a weapon; its keepers point it outward.",
    "A gold wonder near Mercury: beamed freight pays gold for every citizen of its city, and the beam serves your "
    "whole beamed-propulsion industry - every Magsail Tug Flotilla and Cislunar Beam Director Array you own earns more.")
T['HZ_PROJECT_DAEDALUS'] = (
    "Between 1973 and 1978 about a dozen members of the British Interplanetary Society, led by Alan Bond, worked out "
    "an unmanned probe that could reach another star within a working lifetime. Their answer was a two-stage rocket "
    "driven by fusion: about 250 small pellets of deuterium and helium-3 every second, each crushed and ignited by "
    "electron beams inside a magnetic nozzle. Fully fuelled it would weigh some 54,000 tonnes, almost all of it "
    "propellant, and the helium-3 would be mined from the atmosphere of Jupiter by floating factories. After nearly "
    "four years of thrust it would coast at about 12 percent of the speed of light and fly through the system of "
    "Barnard's Star, 5.9 light-years away, some fifty years after launch, without slowing down, releasing 18 small "
    "sub-probes on the way in. The planets that made Barnard's Star the target turned out not to exist; in 2024 and "
    "2025 astronomers found four small real ones.",
    "A production wonder for a big colony beside Jupiter: production that grows with every citizen, two Great "
    "Engineers settled in the city, and a little gold and research from every helium-3 operation you own.")
T['HZ_OORT_RELAY_CHAIN'] = (
    "The Oort cloud is the shell of icy bodies thought to surround the Sun out to a hundred thousand astronomical units "
    "or more, the source of the long-period comets. Ernst Opik suggested it in 1932 and Jan Oort argued for it in 1950 "
    "from the orbits of comets; no body of its outer part has ever been seen there directly. Exploring it runs into a "
    "radio problem: a signal weakens with the square of distance, and Voyager 1, still under two hundred astronomical "
    "units away, sends home only about 160 bits a second to dishes 70 metres wide. Claudio Maccone showed that the "
    "Sun's gravitational lens could carry signals between the stars; the Oort Relay Chain applies a plainer idea. "
    "Transmitters strung outward at intervals each pass the faint message on to the next, so that a probe at the edge "
    "of the Sun's reach still has a voice at home.",
    "A World Wonder at the rim of the system: every deep-space colony you own gains research and espionage, its own "
    "city gains both for every citizen, and it sees further.")
T['HZ_SOLAR_GRAVITATIONAL_LENS'] = (
    "Mass bends light, so the Sun itself is a lens. Light from a distant source that grazes the solar rim is bent just "
    "enough to come to a focus about 550 astronomical units away, some fourteen times farther than Pluto. Von R. "
    "Eshleman of Stanford pointed out in 1979 that a spacecraft out there could use the Sun as a giant telescope; "
    "the Italian scientist Claudio Maccone promoted such a mission for decades under the name "
    "FOCAL, and from 2017 Slava Turyshev of NASA's Jet Propulsion Laboratory and the Canadian physicist Viktor Toth "
    "studied one in detail. "
    "The catch is the alignment. The telescope sees only what lies exactly behind the Sun from where it stands, it must "
    "keep moving outward along that line, and the image arrives smeared into a thin ring of light that has to be "
    "rebuilt by computer over months. One instrument, one target - but that target can be a planet of another star.",
    "The great late research wonder of the outer system: research for every citizen of its city, a research "
    "multiplier and two Great Scientists settled there. Build it in your largest colony beyond Neptune.")

A = {}  # key -> (icon brief, splash brief, palette)
A['HZ_LUNAR_ARK'] = (
    "A frosted glass seed capsule with a green sprout inside, set against a grey crescent Moon.",
    "Inside a lunar lava tube: a long natural tunnel of dark basalt, its floor lit by a shaft of hard white sunlight "
    "from a collapsed skylight above; along the tunnel wall stand rows of tall white cryogenic cabinets frosted with "
    "rime, cold blue light leaking from their seams; a single figure in a pressure suit carries a small sealed case "
    "past them. Through the skylight, a black sky and a sliver of blue Earth.",
    "Basalt black and grey, frost white, cold blue, one small green accent; hushed and safe.")
A['HZ_STARSHADE_FLOTILLA'] = (
    "A white flower-shaped screen with long pointed petals, a tiny telescope behind it, black background.",
    "Deep space near Earth: several huge thin flower-shaped screens, each a dark central disc ringed by 20 long "
    "pointed petals, hang at different distances in a line, one of them perfectly aligned in front of a small "
    "cylindrical space telescope far in the foreground; its shadow cone blots out a bright star, and beside the "
    "star's hidden position a faint pale-blue dot of a planet can be seen. Earth and Moon small in a corner.",
    "Black space, silver-white petals, one cold starburst, one tiny blue dot; precise and elegant.")
A['HZ_SAILBEAM_ARRAY'] = (
    "A row of glowing laser emitters shooting thin beams at a tiny silver sail, a big yellow Sun behind.",
    "Close to a huge blazing Sun: a grey cratered Mercury in the lower corner and, in orbit above it, a long array of "
    "hexagonal laser emitters and heat radiators lit gold by sunlight; from it a perfectly straight violet-white beam "
    "runs out into black space, and along the beam a stream of countless tiny glittering sails races away, the "
    "nearest a small bright mirror disc.",
    "Gold and white sunlight, black space, one sharp violet beam; speed and power.")
A['HZ_PROJECT_DAEDALUS'] = (
    "A tall two-stage starship with a big bell-shaped engine, a banded orange planet behind.",
    "Above the banded clouds of Jupiter, a giant two-stage interstellar probe in a construction frame: a huge "
    "bowl-shaped engine nozzle at the bottom, six spherical fuel tanks around the first stage, a smaller second stage "
    "and a disc-shaped payload bay on top; tiny tugs and floodlights around it for scale; far below, small balloon "
    "factories float in the clouds where the helium-3 is mined.",
    "Jupiter's orange and cream bands, steel grey, warm work lights; engineering on a vast scale.")
A['HZ_OORT_RELAY_CHAIN'] = (
    "A string of small dish antennas dwindling into darkness, linked by thin dotted lines.",
    "The edge of the Solar System: the Sun only a bright star in the distance; a long chain of small relay stations, "
    "each a dish antenna on a slender truss with a faint red status light, receding in a line into the dark, each "
    "linked to the next by a faint dotted radio beam; scattered dim icy comet nuclei drift between them, one with a "
    "thin wisp of frost.",
    "Very dark navy and black, cold grey ice, tiny red lights, one warm star far off; lonely and vast.")
A['HZ_SOLAR_GRAVITATIONAL_LENS'] = (
    "A small telescope looking at a bright Sun ringed by a thin circle of light.",
    "Far out in the dark: in the foreground a small spacecraft telescope with a coronagraph shield, looking back "
    "toward a Sun that is only a brilliant point; around the Sun a perfectly thin, faint golden ring of light, the "
    "Einstein ring; in an inset glow on the telescope's screen, a tiny reconstructed image of a blue-white planet "
    "with clouds.",
    "Black, gold ring, one blue-white planet; quiet, precise, astonishing.")

# ====================================================================================== DATA: EVENTS
TRIGGERS = []


def ev(desc, **fx):
    """One choice. Effects: culture, happyturns, happy, bxc=(building, commerce, n), unit=(type, n), golden, gold, anger"""
    d = dict(fx)
    d['desc'] = desc
    return d


# Pacing (lead's decision after review B AO-2): every report is an iWeight -1 trigger (tested every turn, outside the
# random lottery) with PythonCanDo = the stateless pacer of batch AY's HzAtlas module, which lets a report fire only on
# its own turn slot: gameTurn % 30 == (rank * 2) % 30, rank = position of the trigger in XML FILE ORDER among the
# EVENTTRIGGER_HZ_AO_* triggers. So reports whose conditions hold together arrive two turns apart, in this order.
PACER = 'hzAtlasStoryTurn'
STORY_ORDER = [            # the order in which the story should unfold (written to the XML in this order)
    'AO_HELIOPAUSE', 'AO_PLUTO_DOWNLINK', 'AO_CHILDS_QUESTION', 'AO_CENSUS_OF_WORLDS', 'AO_ARGUED_SIGNATURE',
    'AO_PROXIMA_FLYBY', 'AO_SEEDS_RETURNED', 'AO_ALPHA_CEN_A', 'AO_CARRIER_WAVE', 'AO_VOYAGER_OVERTAKEN',
    'AO_COMET_CENSUS', 'AO_BRACEWELL_NULL', 'AO_HELIOSPHERE_SHAPE', 'AO_ANOTHER_EARTH', 'AO_BARNARD_FLYBY',
]


def trigger(name, building, tech, news, text, art, events, weight=-1, source=''):
    TRIGGERS.append(dict(name=name, building=building, tech=tech, news=news, text=text, art=art, events=events,
                         weight=weight, source=source))


# great-person UNITS only where the wonder is an Earth building (the units are MAPCATEGORY_EARTH); in space cities the
# great person becomes a free great SPECIALIST of the same kind (review B, AO-1)
GS, GE = 'UNIT_SCIENTIST', 'UNIT_GREAT_ENGINEER'
GSS, GES = 'SPECIALIST_GREAT_SCIENTIST', 'SPECIALIST_GREAT_ENGINEER'

# ---------- existing wonders of the Information era (reports that fire from the late Information era on)
trigger('AO_HELIOPAUSE', 'BUILDING_VOYAGER_PROGRAM', 'TECH_NANOTECH_LIFESTYLE',
        news='%s1_civ_adjective scientists report that a Voyager probe has left the bubble of the solar wind: the first '
             'made thing in interstellar space.',
        text='Far beyond the last planet, the plasma-wave receiver on the farther Voyager, run from %s2_city, has heard '
             'a new note: the ringing of a gas about forty times denser than the solar wind. The wind of the Sun is '
             'behind it now, and the probe is among the thin gas between the stars. So it went in the real history: '
             'Voyager 1 crossed the heliopause in August 2012 and Voyager 2 in November 2018, both on the power of a '
             'fading nuclear battery, both still answering. How shall we mark it?',
        art=('Voyager at the edge', 'A small spacecraft with a big white dish antenna and long thin booms, the Voyager '
             'shape, drifting in darkness; behind it a faint curved glowing boundary like the skin of a vast bubble, '
             'the Sun a bright star inside it; ahead, only scattered stars. Tiny gold disc visible on the probe\'s side.',
             'Deep blue-black, a soft amber glow on the boundary, white dish; lonely and proud. No text.'),
        source='NASA/JPL: Voyager 1 entered interstellar space 25 Aug 2012 (plasma density about 40x, Gurnett et al., '
               'Science 2013); Voyager 2 on 5 Nov 2018.',
        events=[
            ev('Tell the world: something we made is out among the stars.', culture=2500, happyturns=10),
            ev('Keep every instrument that still works switched on.', bxc=('BUILDING_VOYAGER_PROGRAM', R, 20)),
            ev('Give the old team a chair at the university.', unit=(GS, 1)),
        ])

trigger('AO_PLUTO_DOWNLINK', 'BUILDING_NEW_HORIZONS', 'TECH_ASTEROID_BELT_PROBES',
        news='The last pictures of the %s1_civ_adjective flyby of Pluto have reached home, more than a year after the '
             'flyby itself.',
        text='The flyby took a few hours. Sending it home took more than a year, a trickle of bits across five billion '
             'kilometres, and today the last stored frames reached %s2_city. They show a heart-shaped plain of nitrogen '
             'ice without a single crater, mountains of water ice, and a sky of blue haze in layers. So it was with New '
             'Horizons: the flyby on 14 July 2015, the last bits of it on Earth in October 2016. What shall we do with '
             'the pictures?',
        art=('The heart of Pluto', 'A mission control room at night, people gathered round a big screen showing Pluto: '
             'a pale tan globe with a great bright heart-shaped plain; on a second screen a thin crescent of Pluto '
             'with blue haze layers along its edge. Coffee cups, tired happy faces.',
             'Warm room light against the cool blue and tan of Pluto; quiet joy. No text.'),
        source='NASA/JHUAPL: Pluto flyby 14 Jul 2015; last stored flyby data received 25 Oct 2016; Sputnik Planitia '
               'uncratered, water-ice mountains, layered blue haze.',
        events=[
            ev('Print the heart of Pluto on every school wall.', culture=2500, happyturns=8),
            ev('Aim the probe at the next small world beyond.', bxc=('BUILDING_NEW_HORIZONS', R, 20)),
            ev('Let the people name the mountains and the plains.', happy=3),
        ])

trigger('AO_CENSUS_OF_WORLDS', 'BUILDING_KEPLER_SPACE_TELESCOPE', 'TECH_MACHINE_LEARNING',
        news='The %s1_civ_adjective catalogue of planets around other stars has passed six thousand confirmed worlds.',
        text='The catalogue kept at %s2_city has passed six thousand confirmed worlds around other stars, and thousands '
             'of candidates still wait their turn. Many came from the Kepler telescope, which stared at one patch of '
             'sky for four years and caught planets as tiny dips in starlight; some were dug out of its data by '
             'learning machines long after it fell silent. Small rocky worlds, it turns out, are common. The real '
             'count passed six thousand in September 2025. What shall we do with the census?',
        art=('A census of worlds', 'A dark planetarium dome filled with thousands of tiny glowing dots, each a planet, '
             'arranged by size and colour in a great spiral; schoolchildren and astronomers stand underneath looking '
             'up; one small blue-green dot is highlighted by a ring.',
             'Black dome, a rainbow of tiny lights, faces lit from above; wonder. No text.'),
        source='NASA Exoplanet Archive: 6,000 confirmed on 17 Sep 2025; Kepler primary mission 2009-2013 (one field), '
               'over 2,600 planets; Kepler-90i found with a neural network (Shallue and Vanderburg 2017).',
        events=[
            ev('Publish the whole catalogue, free to anyone.', culture=2500, happyturns=5),
            ev('Build a machine to sift the waiting candidates.', bxc=('BUILDING_KEPLER_SPACE_TELESCOPE', R, 20)),
            ev('Put a great scientist in charge of the next search.', unit=(GS, 1)),
        ])

trigger('AO_ARGUED_SIGNATURE', 'BUILDING_JAMES_WEBB_SPACE_TELESCOPE', 'TECH_GENESIS_BIOLOGY',
        news='%s1_civ_adjective astronomers report a possible sign of life on another world - and other astronomers '
             'dispute it.',
        text='The astronomers of %s2_city have spent weeks on one faint spectrum: starlight that passed through the air '
             'of a world larger than ours, circling a small red star. Methane is plain in it. One team sees a hint of '
             'a gas that on Earth comes almost only from living things; other teams, working on the same light, find '
             'nothing that needs life to explain it. So it went with K2-18 b, a confirmed planet, from 2023 to 2025: a '
             'possible biosignature, still argued over. How shall we speak of it?',
        art=('A possible sign', 'Two astronomers at a desk late at night arguing over a printed spectrum, a jagged line '
             'with one tiny bump circled in red; on the wall screen a small dim red star with a hazy blue planet '
             'crossing its face; one points at the bump, the other shakes her head.',
             'Lamp-lit desk, red circle, blue planet; honest doubt. No text.'),
        source='Madhusudhan et al. 2023 and 2025 (DMS hint); reanalyses Schmidt et al. 2025, Taylor 2025, Welbanks et '
               'al. 2025, Luque et al. 2025 find no conclusive DMS; methane robust. DMS also found in comet 67P (2024).',
        events=[
            ev('Say exactly what we know, and what we do not.', happy=3),
            ev('Point the telescope back at it for another year.', bxc=('BUILDING_JAMES_WEBB_SPACE_TELESCOPE', R, 25)),
            ev('Let the headlines run: life beyond the Earth!', culture=4000, happyturns=10, anger=3),
        ])

trigger('AO_CHILDS_QUESTION', 'BUILDING_SETI_PROGRAM', 'TECH_EXOPLANET_DISCOVERY',
        news='A child visiting the %s1_civ_adjective listening hall in %s2_city asked whether anyone is out there.',
        text='A school class touring the listening hall at %s2_city stopped at the screen where the receivers draw the '
             'sky as noise. One child asked what every visitor wants to ask: is anyone out there? The director told '
             'the truth. People have listened since 1960 and heard nothing that came from anyone else; one strong '
             'signal in 1977, the Wow! signal, never came back. Most stars have planets, and there are hundreds of '
             'billions of stars. We do not know. The child asked if we would keep listening.',
        art=('Is anyone out there?', 'In a big radio observatory control room, a small child in a school uniform '
             'stands on tiptoe looking up at a wall screen of blue static noise; beside her a grey-haired director '
             'kneels to her height; through the window behind them a great white radio dish points at the night sky.',
             'Blue static glow, warm skin tones, starry window; tender and open. No text.'),
        source='Project Ozma (Frank Drake, 1960); Wow! signal 15 Aug 1977 (Big Ear, Ohio), never repeated; '
               'exoplanet statistics: on average about one or more planets per star.',
        events=[
            ev('Yes. For as long as it takes.', happy=3),
            ev('Write the question over the door of the hall.', culture=2000, happyturns=6),
            ev('Teach the class to read the noise themselves.', bxc=('BUILDING_SETI_PROGRAM', R, 15)),
        ])

# ---------- existing wonders of the late eras
trigger('AO_PROXIMA_FLYBY', 'BUILDING_BREAKTHROUGH_STARSHOT', 'TECH_TRANSHUMAN_LIFESTYLE',
        news='A %s1_civ_adjective lightsail probe has flown past Proxima b and sent home the first picture of a planet '
             'of another star taken on the spot.',
        text='The laser array of %s2_city launched a swarm of gram-weight chips on sails toward Proxima Centauri. One '
             'survived the dust and the cold, flew past Proxima b at a fifth of the speed of light after some '
             'twenty-one years in flight, and aimed its tiny laser home; the signal took four years more. The picture is a '
             'handful of pixels: a world in half light, probably always turning the same face to its red star, the '
             'planet confirmed in 2016. Whether it has air or water, this picture cannot tell. How shall we mark it?',
        art=('Proxima b', 'A tiny chip with a wide shimmering sail flashing past a dark half-lit planet; a big dim red '
             'star fills one side of the sky; in the far distance two bright yellow-white stars, Alpha Centauri A and '
             'B. Speed lines faint along the sail.',
             'Deep red and black, one sharp white sail; brief and amazing. No text.'),
        source='Proxima b: Anglada-Escude et al., Nature 2016 (confirmed, minimum mass about 1.1 Earth, 11.2-day '
               'orbit); Breakthrough Starshot plan (2016): gram-scale chips, about 20 percent of light speed, ~20 '
               'years to Alpha Centauri, 4.2 years for the signal.',
        events=[
            ev('Show the picture to the whole world.', culture=8000, happyturns=15),
            ev('Build a bigger receiver for the next swarm.', bxc=('BUILDING_BREAKTHROUGH_STARSHOT', R, 100)),
            ev('Proclaim a golden age: we have touched another star.', golden=True),
        ])

trigger('AO_CARRIER_WAVE', 'BUILDING_INTERSTELLAR_PROBE', 'TECH_GALACTIC_LIFESTYLE',
        news='%s1_civ_adjective engineers have recovered their interstellar probe after weeks of silence.',
        text='For two weeks the interstellar probe of %s2_city was silent: one wrong command had turned its dish two '
             'degrees away from home. Then a listening station caught its carrier wave, the bare hum of the '
             'transmitter, no data, but alive. The fix was a shout: the strongest signal the network could send, aimed '
             'at where the probe should be, telling it to turn back. It worked for Voyager 2 in August 2023. It has '
             'worked again. What do we say to the team?',
        art=('The carrier wave', 'Night at a deep-space tracking station: a huge white dish antenna under the Milky '
             'Way; in the small control building below, a lone engineer in headphones leans toward a screen where a '
             'single thin green spike rises out of flat noise.',
             'Dark blue night, white dish, one bright green line; relief. No text.'),
        source='NASA/JPL and CSIRO: Voyager 2 antenna mispointed 21 Jul 2023, carrier detected by Canberra 1 Aug, '
               'interstellar shout, full contact 4 Aug 2023.',
        events=[
            ev('Thank every station of the network by name.', happy=4, happyturns=10),
            ev('Rebuild the dishes so this never happens again.', bxc=('BUILDING_INTERSTELLAR_PROBE', R, 100)),
            ev('Promote the engineer who heard the hum.', unit=(GE, 1)),
        ])

trigger('AO_HELIOSPHERE_SHAPE', 'BUILDING_FB10_HELIOPAUSE_BEACON', 'TECH_STELLAR_COMPUTING',
        news='%s1_civ_adjective scientists have mapped the whole boundary of the solar wind for the first time.',
        text='From its post at the edge of the solar wind, the Heliopause Beacon of %s2_city has mapped the boundary '
             'all the way round. Astronomers argued for decades over the shape of the Sun\'s bubble: a long tail like a '
             'comet\'s, a round ball, or a short croissant with two lobes. The answer, built from years of faint atoms '
             'streaming in from the boundary, fits none of them neatly, and every camp claims a part of it. The map is '
             'ready. How shall we show it?',
        art=('The shape of the bubble', 'A huge translucent three-dimensional map hanging in a dark hall: the Sun a '
             'small bright point inside a glowing, lopsided bubble with a short blunt tail split into two lobes, faint '
             'streamlines of interstellar gas flowing round it; a few scientists look at it from a balcony.',
             'Amber and teal glows on black; science made visible. No text.'),
        source='Shape debate: comet-tail (classic models), bubble (Dialynas et al. 2017, Cassini INCA), croissant '
               '(Opher et al. 2015/2020); IBEX energetic-neutral-atom maps since 2009.',
        events=[
            ev('Hang the map in every school of the system.', culture=20000, happyturns=15),
            ev('Keep mapping: the bubble breathes with the solar cycle.', bxc=('BUILDING_FB10_HELIOPAUSE_BEACON', R, 300)),
            ev('Keep the best of the team at the Beacon for good.', spec=(GSS, 1)),
        ])

trigger('AO_BRACEWELL_NULL', 'BUILDING_BRACEWELL_PROBES', 'TECH_ASTROANTHROPOLOGY',
        news='A %s1_civ_adjective search of every quiet orbit in the Solar System has found no visitor\'s probe.',
        text='In 1960 Ronald Bracewell suggested that another civilization might send not a radio message but a probe, '
             'parked in a quiet orbit near a sunlike star to wait for someone to notice it. The probes of %s2_city '
             'have now searched every such parking place in our own system: the Lagrange points of the planets, the '
             'Trojan swarms, the orbits round the Moon. They found rock, dust and our own old hardware. Nothing else. '
             'A careful null result is still a result. How shall we report it?',
        art=('Nothing but rock', 'A small probe with a searchlight hovering beside a tumbling grey asteroid in a quiet '
             'orbit; in the background a planet\'s thin crescent; on the asteroid only an old dented human satellite '
             'with a faded flag patch, half covered in dust.',
             'Grey and black with one warm searchlight; calm, slightly wry. No text.'),
        source='Bracewell, Nature 186 (1960) 670: interstellar messenger probes; searches of Earth-Moon Lagrange '
               'points (e.g. Freitas and Valdes 1980) found nothing artificial.',
        events=[
            ev('Publish the empty result as proudly as a find.', culture=15000, happyturns=10),
            ev('Leave a marker of our own in each orbit, for whoever comes.', happy=5),
            ev('Turn the probes outward, to the next search.', bxc=('BUILDING_BRACEWELL_PROBES', R, 300)),
        ])

# ---------- the six new wonders
trigger('AO_SEEDS_RETURNED', 'BUILDING_HZ_LUNAR_ARK', 'TECH_GAIA_ECOLOGY',
        news='Seeds kept frozen in the %s1_civ_adjective Lunar Ark are going home to Earth after a blight.',
        text='A blight has wiped out a staple grain across a whole region of Earth, and the old strains that resisted '
             'it survive nowhere on the planet. They survive in the Lunar Ark of %s2_city, frozen in the dark under the '
             'Moon\'s rock, and the first withdrawal is on its way down. It has happened before: in 2015 researchers '
             'driven from Aleppo by war took back from the Svalbard vault the seeds they had stored there, and grew '
             'their collection again. How shall the ark mark its first return?',
        art=('The first withdrawal', 'A small landing craft descending toward a green-gold field on Earth at sunrise, '
             'a sealed silver case under its belly; in the field, farmers waiting beside a patch of withered grey '
             'stalks; the pale Moon still visible in the morning sky.',
             'Gold sunrise, withered grey and fresh green, silver case; hope. No text.'),
        source='Crop Trust / NordGen: ICARDA withdrawal from Svalbard, Sep 2015 (first ever), seeds regrown in Lebanon '
               'and Morocco and redeposited.',
        events=[
            ev('Send the seeds down at once, free to every farmer.', culture=6000, happyturns=10),
            ev('Grow a second copy of every strain before sending.', bxc=('BUILDING_HZ_LUNAR_ARK', R, 100)),
            ev('Make the young seed-keeper who found them master of the ark.', spec=(GSS, 1)),
        ])

trigger('AO_ALPHA_CEN_A', 'BUILDING_HZ_STARSHADE_FLOTILLA', 'TECH_PHOTONIC_SATELLITES',
        news='The %s1_civ_adjective starshades have seen the candidate giant of Alpha Centauri A again, twice, and '
             'their astronomers now call it confirmed.',
        text='The starshades of %s2_city spent a season lined up on the brighter star of Alpha Centauri, the nearest '
             'star like our Sun. A faint candidate planet was first glimpsed there by the Webb telescope in August '
             '2024, and for a long time it was hard to see again. Our shades have now caught it twice, months apart, '
             'moved along an orbit: a cold giant about the mass of Saturn, in the warm zone of its star. Our '
             'astronomers call it confirmed. No Earth-sized world shows yet. How shall we tell it?',
        art=('A giant at Alpha Centauri', 'A dark petal-shaped starshade silhouette eclipsing a blazing yellow star, '
             'its rays cut off; just outside the petals a small cream-banded planet like Saturn without rings glows '
             'faintly; a second orange star shines further away.',
             'Black, yellow-white starburst, cream planet; triumph of patience. No text.'),
        source='Beichman, Sanghi et al. 2025 (ApJL): JWST/MIRI candidate S1 around Alpha Cen A from Aug 2024 data, '
               'about Saturn mass, 1-2 AU, not re-detected Feb/Apr 2025; status candidate.',
        events=[
            ev('Tell everyone: the nearest sun has a giant of its own.', culture=6000, happyturns=10),
            ev('Keep the shades on Alpha Centauri for a smaller world.', bxc=('BUILDING_HZ_STARSHADE_FLOTILLA', R, 100)),
            ev('Make the lead observer director of the flotilla for life.', spec=(GSS, 1)),
        ])

trigger('AO_VOYAGER_OVERTAKEN', 'BUILDING_HZ_SAILBEAM_ARRAY', 'TECH_GALACTIC_LIFESTYLE',
        news='A %s1_civ_adjective test sail crossed in three and a half days the distance Voyager 1 took thirty-five '
             'years to travel.',
        text='The first full-power test of the sailbeam array at %s2_city has flung a test sail outward at a fifth of '
             'the speed of light, faster than anything people ever made before. It crossed the orbit of Neptune in '
             'under a day and passed the heliopause in about three and a half days, the distance Voyager 1 took '
             'thirty-five years to cover. Somewhere out there the sail has already overtaken the old probe, still '
             'coasting in silence. How shall we mark the day?',
        art=('Overtaken', 'Far out in dark space, the old Voyager probe with its big white dish drifting slowly in the '
             'foreground; above it a tiny silver sail streaks past as a bright line of light, leaving the old probe '
             'behind; the Sun a small star.',
             'Black and silver, one bright streak, the old probe in warm grey; a passing of the torch. No text.'),
        source='Arithmetic: Neptune 30 AU = 4.2 light-hours (21 h at 0.2c); heliopause about 121 AU (Voyager 1, Aug '
               '2012) = 16.8 light-hours (84 h). Voyager 1 launched Sep 1977.',
        events=[
            ev('Broadcast the race: the old probe and the new sail.', culture=8000, happyturns=15),
            ev('Tune the array for a stream of sails, not one.', bxc=('BUILDING_HZ_SAILBEAM_ARRAY', R, 150)),
            ev('Name the test sail after the builders of the Voyagers.', happy=4),
        ])

trigger('AO_COMET_CENSUS', 'BUILDING_HZ_OORT_RELAY_CHAIN', 'TECH_PLANET_SCOUTING',
        news='The %s1_civ_adjective relay stations at the edge of the system have taken the first census of the Oort '
             'cloud.',
        text='The relay stations strung outward from %s2_city were built to pass messages, but each also watches the '
             'stars behind it. When a far star blinks for a fraction of a second, something dark has crossed in front '
             'of it: a comet nucleus a few kilometres wide that the Sun barely lights. After years of blinks the count '
             'is in. It confirms the shell of icy bodies that Jan Oort inferred in 1950 from comets alone, and puts a '
             'number on it: hundreds of billions, perhaps more. What shall we do with the census?',
        art=('Counting in the dark', 'A relay station with a dish antenna on a slender truss in near-total darkness; '
             'through its telescope a field of stars where one star is blinking out behind a small dark lumpy shape; '
             'a counter on a lit panel shows only tally marks.',
             'Black, faint starlight, one tiny warm panel light; patience. No text.'),
        source='Oort 1950 (Bull. Astron. Inst. Neth. 11, 91); Opik 1932; estimates of 10^11-10^12 comets; stellar '
               'occultation detection of a 1.3 km Kuiper-belt object (Arimatsu et al., Nature Astronomy 2019).',
        events=[
            ev('Make a map of the comets for every observatory.', culture=15000, happyturns=15),
            ev('Add watchers to every relay.', bxc=('BUILDING_HZ_OORT_RELAY_CHAIN', R, 300)),
            ev('Chart every comet that could ever fall toward the Earth.', happy=5),
        ])

trigger('AO_ANOTHER_EARTH', 'BUILDING_HZ_SOLAR_GRAVITATIONAL_LENS', 'TECH_STELLAR_COMPUTING',
        news='The %s1_civ_adjective lens telescope has shown the first face of a world of another star.',
        text='For half a year the lens telescope of %s2_city has gathered a ring of light round the distant Sun, and '
             'the computers have turned it back into a picture: TRAPPIST-1 e, a rocky planet confirmed in 2017, forty '
             'light-years away. Pale patches blur where clouds would be; beneath them darker shapes stay where they '
             'are. Seas and land, perhaps, or ice and bare rock: the colours alone cannot say. '
             'It is the first face of a world of another star. How shall we show it?',
        art=('Another face', 'A single round image filling the frame, slightly soft as if rebuilt from data: a planet '
             'half in light, blue-grey with pale cloud swirls and darker irregular patches beneath, a thin bright rim '
             'of atmosphere; a small dim red star glow at one edge.',
             'Muted blue-grey, white swirls, red glow; quiet awe. No text.'),
        source='Gillon et al., Nature 2017 (TRAPPIST-1, seven planets, e in the habitable zone, about 40 ly); '
               'Turyshev and Toth (NIAC 2017-2020): SGL imaging of an exo-Earth with tens-of-km resolution after months '
               'of integration.',
        events=[
            ev('Put the picture on every wall in every world.', culture=25000, happyturns=20),
            ev('Keep the telescope on it through a whole year of seasons.',
               bxc=('BUILDING_HZ_SOLAR_GRAVITATIONAL_LENS', R, 400)),
            ev('Call it a neighbour, not a target.', happy=6),
        ])

trigger('AO_BARNARD_FLYBY', 'BUILDING_HZ_PROJECT_DAEDALUS', 'TECH_STELLAR_ENGINE',
        news='The %s1_civ_adjective fusion probe has flown through the system of Barnard\'s Star and sent home what it '
             'found.',
        text='The fusion probe from the yards of %s2_city has done its work: after half a century of flight and six '
             'years more for its signal to cross the gap, the flyby of Barnard\'s Star is home. Its sub-probes measured four small worlds packed close to the '
             'dim red star, each smaller than the Earth and closer in than water could stay liquid, as astronomers reported in '
             '2024 and 2025. No fifth world, no moon, no surprise: only good measurements, taken on the spot instead of '
             'from afar. How shall we use them?',
        art=('Barnard\'s Star', 'A small sub-probe flashing past a dim red star with four small dark rocky planets '
             'close in, the nearest baked and cracked on its day side; far behind, the long exhaust glow of the great '
             'fusion probe fading away.',
             'Dim red and black, one fiery trail; patient achievement. No text.'),
        source='Gonzalez Hernandez et al. 2024 (A and A, Barnard b, ESPRESSO); Basant et al. 2025 (ApJL 982 L1, four '
               'sub-Earth planets, periods 2.3-6.7 d, none in the habitable zone); Daedalus study 1978 (JBIS supplement).',
        events=[
            ev('Publish every number, free to every school.', culture=25000, happyturns=20),
            ev('Keep listening to the coasting probe as it leaves.', bxc=('BUILDING_HZ_PROJECT_DAEDALUS', R, 400)),
            ev('Keep the design team together: the next one must stop.', spec=(GES, 2)),
        ])

# ====================================================================================== EMITTERS
def tagline(ind, tag, val):
    return '%s<%s>%s</%s>' % ('\t' * ind, tag, val, tag)


def building_xml(b):
    t = 'BUILDING_' + b['key']
    L = ['\t\t<BuildingInfo>', tagline(3, 'Type', t), tagline(3, 'iMaxGlobalInstances', 1),
         tagline(3, 'Description', 'TXT_KEY_' + t), tagline(3, 'Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
         tagline(3, 'Strategy', 'TXT_KEY_' + t + '_STRATEGY'), tagline(3, 'Advisor', b['adv']),
         tagline(3, 'ArtDefineTag', 'ART_DEF_' + t), tagline(3, 'MovieDefineTag', 'ART_DEF_MOVIE_' + b['key']),
         tagline(3, 'PrereqTech', b['tech']), tagline(3, 'iCost', b['cost'])]
    for nm, v in zip(('iCostSizeModifier', 'iCostCountModifier', 'iCostMaterialsModifier', 'iCostComplexityModifier'),
                     (3, 0, 1, 2)):
        L.append(tagline(3, nm, v))
    L.append(tagline(3, 'iHurryCostModifier', 10000))
    L.append(tagline(3, 'iConquestProb', 100))
    L.append('\t\t\t<MapCategoryTypes>')
    for c in b['cats']:
        L.append(tagline(4, 'MapCategoryType', c))
    L.append('\t\t\t</MapCategoryTypes>')
    if b.get('terrain'):
        L.append('\t\t\t<PrereqOrTerrain>')
        for tr in b['terrain']:
            L += ['\t\t\t\t<PrereqTerrain>', tagline(5, 'TerrainType', tr), tagline(5, 'bPrereqTerrain', 1),
                  '\t\t\t\t</PrereqTerrain>']
        L.append('\t\t\t</PrereqOrTerrain>')
    if b.get('feature'):
        L.append('\t\t\t<PrereqOrFeature>')
        for fe in b['feature']:
            L += ['\t\t\t\t<PrereqFeature>', tagline(5, 'FeatureType', fe), tagline(5, 'bPrereqFeature', 1),
                  '\t\t\t\t</PrereqFeature>']
        L.append('\t\t\t</PrereqOrFeature>')
    if b.get('incity'):
        L.append('\t\t\t<PrereqInCityBuildings>')
        for x in b['incity']:
            L.append(tagline(4, 'BuildingType', x))
        L.append('\t\t\t</PrereqInCityBuildings>')
    if b.get('gp'):
        L.append(tagline(3, 'GreatPeopleUnitType', b['gp'][0]))
        L.append(tagline(3, 'iGreatPeopleRateChange', b['gp'][1]))
    for nm, v in b.get('ints', []):
        L.append(tagline(3, nm, v))
    L.append(tagline(3, 'iAsset', 20))
    L.append(tagline(3, 'fVisibilityPriority', 1))

    def vec(tag, child, vals):
        return ['\t\t\t<%s>' % tag] + [tagline(4, child, v) for v in vals] + ['\t\t\t</%s>' % tag]
    if b.get('yields'):
        L += vec('YieldChanges', 'iYield', b['yields'])
    if b.get('commerce'):
        L += vec('CommerceChanges', 'iCommerce', b['commerce'])
    if b.get('cmod'):
        L += vec('CommerceModifiers', 'iCommerce', b['cmod'])
    if b.get('ypp'):
        L += vec('YieldPerPopChanges', 'iYield', b['ypp'])
    if b.get('cpp'):
        L += vec('CommercePerPopChanges', 'iCommerce', b['cpp'])
    if b.get('specs'):
        L.append('\t\t\t<SpecialistCounts>')
        for s, n in b['specs']:
            L += ['\t\t\t\t<SpecialistCount>', tagline(5, 'SpecialistType', s), tagline(5, 'iSpecialistCount', n),
                  '\t\t\t\t</SpecialistCount>']
        L.append('\t\t\t</SpecialistCounts>')
    if b.get('fspec'):
        L.append('\t\t\t<FreeSpecialistCounts>')
        for s, n in b['fspec']:
            L += ['\t\t\t\t<FreeSpecialistCount>', tagline(5, 'SpecialistType', s),
                  tagline(5, 'iFreeSpecialistCount', n), '\t\t\t\t</FreeSpecialistCount>']
        L.append('\t\t\t</FreeSpecialistCounts>')
    if b.get('gbec'):
        L.append('\t\t\t<GlobalBuildingExtraCommerces>')
        for x, cs in b['gbec']:
            L += ['\t\t\t\t<BuildingExtraCommerce>', tagline(5, 'BuildingType', x), '\t\t\t\t\t<CommerceChanges>']
            L += [tagline(6, 'iCommerce', c) for c in cs]
            L += ['\t\t\t\t\t</CommerceChanges>', '\t\t\t\t</BuildingExtraCommerce>']
        L.append('\t\t\t</GlobalBuildingExtraCommerces>')
    L.append(tagline(3, 'ConstructSound', b['sound']))
    L.append('\t\t\t<Flavors>')
    for f, n in b['flav']:
        L += ['\t\t\t\t<Flavor>', tagline(5, 'FlavorType', f), tagline(5, 'iFlavor', n), '\t\t\t\t</Flavor>']
    L.append('\t\t\t</Flavors>')
    if b.get('props'):
        L.append('\t\t\t<PropertyManipulators>')
        for p, n in b['props']:
            L += ['\t\t\t\t<PropertySource>', tagline(5, 'PropertySourceType', 'PROPERTYSOURCE_CONSTANT'),
                  tagline(5, 'PropertyType', p), tagline(5, 'iAmountPerTurn', n), '\t\t\t\t</PropertySource>']
        L.append('\t\t\t</PropertyManipulators>')
    L.append('\t\t</BuildingInfo>')
    return L


def ttype(t):
    return 'EVENTTRIGGER_HZ_' + t['name']


def etype(t, i):
    return 'EVENT_HZ_%s_%d' % (t['name'], i)


def art_id(t):
    return 'hz_' + t['name'].lower()


def k_news(t):
    return 'TXT_KEY_EVENTTRIGGER_HZ_' + t['name']


def k_text(t):
    return 'TXT_KEY_EVENT_TRIGGER_HZ_%s_1' % t['name']


def k_desc(t, i):
    return 'TXT_KEY_EVENT_HZ_%s_%d' % (t['name'], i)


def emit_trigger(t):
    L = ['\t\t<EventTriggerInfo>', tagline(3, 'Type', ttype(t)),
         '\t\t\t<WorldNewsTexts>', tagline(4, 'Text', k_news(t)), '\t\t\t</WorldNewsTexts>',
         '\t\t\t<TriggerTexts>', '\t\t\t\t<TriggerText>', tagline(5, 'Text', k_text(t)), tagline(5, 'Era', 'NONE'),
         '\t\t\t\t</TriggerText>', '\t\t\t</TriggerTexts>',
         tagline(3, 'EventArt', 'Art/Event_Images/Horizons/%s.dds' % art_id(t)),
         tagline(3, 'iPercentGamesActive', 100), tagline(3, 'iWeight', t['weight']),
         '\t\t\t<BuildingsRequired>', tagline(4, 'Building', t['building']), '\t\t\t</BuildingsRequired>',
         tagline(3, 'iNumBuildings', 1), '\t\t\t<Events>']
    L += [tagline(4, 'Event', etype(t, i + 1)) for i in range(len(t['events']))]
    L += ['\t\t\t</Events>', '\t\t\t<AndPreReqs>', tagline(4, 'PrereqTech', t['tech']), '\t\t\t</AndPreReqs>',
          tagline(3, 'bPickCity', 1), tagline(3, 'bShowPlot', 0), tagline(3, 'PythonCanDo', PACER),
          '\t\t</EventTriggerInfo>']
    return L


def emit_event(t, i, e):
    L = ['\t\t<EventInfo>', tagline(3, 'Type', etype(t, i)), tagline(3, 'Description', k_desc(t, i)),
         tagline(3, 'bPickCity', 1)]
    if e.get('gold'):
        L.append(tagline(3, 'iGold', e['gold']))
    if e.get('culture'):
        L.append(tagline(3, 'iCulture', e['culture']))
    if e.get('golden'):
        L.append(tagline(3, 'bGoldenAge', 1))
    if e.get('unit'):
        L.append(tagline(3, 'FreeUnit', e['unit'][0]))
        L.append(tagline(3, 'iNumFreeUnits', e['unit'][1]))
    if e.get('gold'):
        L.append(tagline(3, 'bGameSpeedScale', 1))
    if e.get('bxc'):
        b, c, n = e['bxc']
        L += ['\t\t\t<BuildingExtraCommerces>', '\t\t\t\t<BuildingExtraCommerce>', tagline(5, 'Building', b),
              tagline(5, 'CommerceType', c), tagline(5, 'iExtraCommerce', n), '\t\t\t\t</BuildingExtraCommerce>',
              '\t\t\t</BuildingExtraCommerces>']
    if e.get('happy'):
        L.append(tagline(3, 'iHappy', e['happy']))
    if e.get('anger'):
        L.append(tagline(3, 'iHurryAnger', e['anger']))
    if e.get('happyturns'):
        L.append(tagline(3, 'iHappyTurns', e['happyturns']))
    if e.get('spec'):
        # a free GREAT specialist, the space-city form of a great person (CvCity::applyEvent 18704-18710 accepts any
        # specialist type; live precedent EVENT_HZ_SB_* grants SPECIALIST_GREAT_MERCHANT)
        L += ['\t\t\t<FreeSpecialistCounts>', '\t\t\t\t<FreeSpecialistCount>', tagline(5, 'SpecialistType', e['spec'][0]),
              tagline(5, 'iFreeSpecialistCount', e['spec'][1]), '\t\t\t\t</FreeSpecialistCount>',
              '\t\t\t</FreeSpecialistCounts>']
    L += [tagline(3, 'Button', BUTTON), tagline(3, 'iAIValue', 1), '\t\t</EventInfo>']
    return L


def esc(s):
    return s.replace('&', 'and')


def texts():
    out = []
    for b in W:
        t = 'TXT_KEY_BUILDING_' + b['key']
        out += [(t, b['name'], 'name'), (t + '_PEDIA', T[b['key']][0], 'pedia'), (t + '_STRATEGY', T[b['key']][1], 'strategy')]
    for t in TRIGGERS:
        out.append((k_news(t), t['news'], 'news'))
        out.append((k_text(t), t['text'], 'body'))
        for i, e in enumerate(t['events']):
            out.append((k_desc(t, i + 1), e['desc'], 'button'))
    return out


def write(path, lines):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    with open(path, 'w', encoding='ascii', newline='\n') as f:
        f.write('\n'.join(lines) + '\n')


def words(s):
    return len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'.,-]*", re.sub(r'%s\d+_[a-z_]+', 'X', s)))


def selfcheck():
    bad = []
    for k, v, kind in texts():
        if any(ord(ch) > 127 for ch in v) or any(ch in v for ch in '<>&') or re.search(r'%(?!s[12]_)', v):
            bad.append('%s: forbidden character' % k)
        n = words(v)
        lim = {'pedia': (90, 160), 'body': (60, 100), 'button': (3, 14), 'news': (8, 30), 'strategy': (10, 50)}.get(kind)
        if lim and not lim[0] <= n <= lim[1]:
            bad.append('%s: %d words, want %d-%d' % (k, n, lim[0], lim[1]))
    for b in W:
        assert b['key'] in T and b['key'] in A, b['key']
    for t in TRIGGERS:
        assert len(t['events']) == 3, t['name']
        assert any(not e.get('culture') and not e.get('gold') for e in t['events']), t['name']
        for e in t['events']:
            if e.get('bxc'):
                assert e['bxc'][0] == t['building'], t['name']
    if bad:
        print('\n'.join(bad))
        sys.exit('gen_ao: self-check FAILED')


def build():
    gen = 'Generated by HorizonsDev/staging/AO/_work/gen_ao.py - edit there.'
    bx = ["<?xml version='1.0' encoding='UTF-8'?>",
          '<!-- Horizons module, batch AO (round 6 Atlas, Outbound part 1): six World Wonders that look and reach beyond the Solar System. %s -->' % gen,
          '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">', '\t<BuildingInfos>']
    for b in W:
        bx += building_xml(b)
    bx += ['\t</BuildingInfos>', '</Civ4BuildingInfos>']
    trig = ["<?xml version='1.0' encoding='UTF-8'?>",
            '<!-- Horizons module, batch AO (round 6 Atlas): "the report comes back" - one-time events of the great telescopes and probes. Pure XML. %s -->' % gen,
            '<Civ4EventTriggerInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">', '\t<EventTriggerInfos>']
    evs = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch AO (round 6 Atlas): the choices of the outbound report events. Pure XML. %s -->' % gen,
           '<Civ4EventInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4EventSchema.xml">', '\t<EventInfos>']
    for t in TRIGGERS:
        trig += emit_trigger(t)
        for i, e in enumerate(t['events']):
            evs += emit_event(t, i + 1, e)
    trig += ['\t</EventTriggerInfos>', '</Civ4EventTriggerInfos>']
    evs += ['\t</EventInfos>', '</Civ4EventInfos>']
    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, eng, kind in texts():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(eng), '\t</TEXT>']
    txt.append('</Civ4GameText>')
    art = ['id\tkind\tsubject\tbrief']
    for b in W:
        i = b['key'].lower()
        icon, splash, pal = A[b['key']]
        art.append('%s\ticon\t%s (World Wonder button)\t%s %s 64x64 button, reads at small size, no text.' % (i, b['name'], icon, pal))
        art.append('%s\tsplash\t%s (wonder splash)\t%s %s 720x480, no text.' % (i, b['name'], splash, pal))
    for t in TRIGGERS:
        title, subject, notes = t['art']
        art.append('%s\tevent\t%s\t%s %s 256x256, used by %s.' % (art_id(t), title, subject, notes, ttype(t)))
    mods = os.path.join(OUT, 'Modules', 'Horizons')
    write(os.path.join(mods, 'Horizons_AO_CIV4BuildingInfos.xml'), bx)
    write(os.path.join(mods, 'Horizons_AO_CIV4EventTriggerInfos.xml'), trig)
    write(os.path.join(mods, 'Horizons_AO_CIV4EventInfos.xml'), evs)
    write(os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_AO_CIV4GameText.xml'), txt)
    write(os.path.join(OUT, 'art_AO.tsv'), art)


def table():
    print('| wonder | tech | where | effect |\n|---|---|---|---|')
    for b in W:
        print('| %s | %s | %s | %s |' % (b['name'], b['tech'][5:], b['where'], b['effect']))
    print('\n| event | requires | choices |\n|---|---|---|')
    for t in TRIGGERS:
        cs = []
        for e in t['events']:
            fx = []
            if e.get('culture'):
                fx.append('%d culture' % e['culture'])
            if e.get('happyturns'):
                fx.append('%d festival turns' % e['happyturns'])
            if e.get('happy'):
                fx.append('+%d happy' % e['happy'])
            if e.get('anger'):
                fx.append('%d anger' % e['anger'])
            if e.get('bxc'):
                fx.append('+%d research on the wonder' % e['bxc'][2])
            if e.get('unit'):
                fx.append('%d free %s' % (e['unit'][1], 'Great Scientist' if e['unit'][0] == GS else 'Great Engineer'))
            if e.get('spec'):
                fx.append('%d free %s specialist' % (e['spec'][1], 'Great Scientist' if 'SCIENTIST' in e['spec'][0]
                                                     else 'Great Engineer'))
            if e.get('golden'):
                fx.append('golden age')
            cs.append(', '.join(fx))
        print('| %s | %s + %s | %s |' % (t['name'], t['building'][9:], t['tech'][5:], ' / '.join(cs)))


if __name__ == '__main__':
    assert sorted(STORY_ORDER) == sorted(t['name'] for t in TRIGGERS), 'STORY_ORDER must list every trigger once'
    TRIGGERS.sort(key=lambda t: STORY_ORDER.index(t['name']))
    selfcheck()
    build()
    if '--table' in sys.argv:
        table()
    print('gen_ao: wrote %d wonders, %d triggers, %d events, %d text keys' %
          (len(W), len(TRIGGERS), sum(len(t['events']) for t in TRIGGERS), len(texts())))
