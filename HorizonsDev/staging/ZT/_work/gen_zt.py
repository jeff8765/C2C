# -*- coding: ascii -*-
"""Generator for Horizons batch ZT (round 14 "Cavalcade", Part III World Wonders, plan rows W5 = Information era).

    python gen_zt.py

ONE table (ITEMS, T, A, PLACE below) holds every name, number and text. It writes:
  Modules\\Horizons\\Horizons_ZT_CIV4BuildingInfos.xml
  XML\\GameText\\Modules\\Horizons\\Horizons_ZT_CIV4GameText.xml
  art_ZT.tsv                      (icon + splash per wonder)
  _work\\table_zt.md               (the table of what was made, for notes_ZT.md)
Edit here and re-run; never hand-edit the generated files. notes_ZT.md is written by hand.

Shape: the round-11 wonder batches HZ\\staging\\PA (Earth) and PH (space), _work\\gen_pa.py / gen_ph.py.
Price: content\\r14\\tools\\cost_r14.py (house rule at the technology's cost_col, x6 for a World Wonder).
Strength: tools\\wonder_rebalance.py value() against the era's core median (content\\balance\\era_targets.tsv); the
run prints the ratio; AUTHOR_BRIEF_R14 caps a World Wonder at about 1.6 x the median.
"""
import io
import os
import sys
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
R14 = os.path.dirname(os.path.dirname(OUT))
sys.path.insert(0, os.path.join(R14, 'tools'))
import cost_r14 as C  # noqa: E402  (read-only: prices, tech facts, era targets)
import wonder_rebalance as WR  # noqa: E402  (read-only: value model, schema order; on cost_r14's path)

BATCH = 'ZT'
EARTH = ['MAPCATEGORY_EARTH']
POLAR = ['TERRAIN_TUNDRA', 'TERRAIN_PERMAFROST', 'TERRAIN_ICE']
HIGH = ['TERRAIN_PEAK', 'TERRAIN_HILL']

# ------------------------------------------------------------------ THE TABLE
# key (Type without BUILDING_), name, tech (LIVE), adv, flav,
# effects: commerce (gold, research, culture, espionage)  yields (food, production, commerce)  ymod / cmod: percent
#          ints: plain integer tags (schema order is restored by the writer)  specs: specialist slots
#          gp: (unit, points)  props: PropertySource per turn  ucxp: UnitCombatFreeExperiences
#          river / water: gates  terrain: PrereqOrTerrain list  power: bPower  cats: MapCategoryTypes (default Earth)
#          effect: the one-line effect for the notes
ITEMS = [
    dict(key='HZ_MAUNAKEA_OBSERVATORIES', name='Maunakea Observatories',
         tech='TECH_PLANETARY_EXPLORATION', adv='ADVISOR_SCIENCE',
         flav=[('FLAVOR_SCIENCE', 9)], terrain=HIGH,
         commerce=(0, 18, 0, 0), cmod=(0, 10, 0, 0), specs=[('SPECIALIST_SCIENTIST', 2)],
         gp=('UNIT_SCIENTIST', 3),
         effect='telescopes above the clouds: research 18 +10 percent, 2 Scientists, Great Scientist 3; peaks or '
                'hills in the vicinity'),
    dict(key='HZ_LIVE_AID', name='Live Aid',
         tech='TECH_COMMUNICATION_NETWORKS', adv='ADVISOR_CULTURE',
         flav=[('FLAVOR_CULTURE', 7), ('FLAVOR_GROWTH', 3)],
         commerce=(0, 0, 15, 0), ints=[('iHealth', 2), ('iHappiness', 2)],
         gp=('UNIT_ARTIST', 3), props=[('PROPERTY_TOURISM', 10)],
         effect='the global jukebox for famine relief: +2 health, +2 happy, culture 15, Great Artist 3, tourism'),
    dict(key='HZ_SESAME_SYNCHROTRON', name='SESAME Synchrotron',
         tech='TECH_NANOTECHNOLOGY', adv='ADVISOR_SCIENCE',
         flav=[('FLAVOR_SCIENCE', 8), ('FLAVOR_CULTURE', 2)],
         commerce=(0, 20, 0, 0), specs=[('SPECIALIST_SCIENTIST', 2), ('SPECIALIST_HZ_ENVOY', 2)],
         gp=('UNIT_SCIENTIST', 3), props=[('PROPERTY_EDUCATION', 10)],
         effect='a light source shared by rival nations: research 20, 2 Scientists, 2 Envoys, Great Scientist 3, '
                'education'),
    dict(key='HZ_ARGO_FLOAT_ARRAY', name='Argo Float Array',
         tech='TECH_UNMANNED_NAVAL_VEHICLES', adv='ADVISOR_SCIENCE',
         flav=[('FLAVOR_SCIENCE', 8), ('FLAVOR_GROWTH', 2)], water=True,
         commerce=(0, 18, 0, 0), cmod=(0, 10, 0, 0), specs=[('SPECIALIST_SCIENTIST', 2)],
         gp=('UNIT_SCIENTIST', 2), props=[('PROPERTY_WATER_POLLUTION', -10)],
         effect='robot floats in every ocean: research 18 +10 percent, 2 Scientists, Great Scientist 2, cleaner '
                'water; coast'),
    dict(key='HZ_GUGGENHEIM_BILBAO', name='Guggenheim Museum Bilbao',
         tech='TECH_DIGITIZATION', adv='ADVISOR_CULTURE',
         flav=[('FLAVOR_CULTURE', 9), ('FLAVOR_GOLD', 4)],
         commerce=(10, 0, 25, 0), ints=[('iHappiness', 2)],
         gp=('UNIT_ARTIST', 3), props=[('PROPERTY_TOURISM', 20)],
         effect='the museum that remade a city: culture 25, gold 10, +2 happy, Great Artist 3, tourism'),
    dict(key='HZ_RUBIN_OBSERVATORY', name='Vera C. Rubin Observatory',
         tech='TECH_HZ_SPACE_DOMAIN_AWARENESS', adv='ADVISOR_SCIENCE',
         flav=[('FLAVOR_SCIENCE', 9)],
         commerce=(0, 20, 0, 0), cmod=(0, 15, 0, 0), specs=[('SPECIALIST_SCIENTIST', 2)],
         gp=('UNIT_SCIENTIST', 3),
         effect='a ten-year film of the southern sky: research 20 +15 percent, 2 Scientists, Great Scientist 3'),
    dict(key='HZ_ICECUBE', name='IceCube Neutrino Observatory',
         tech='TECH_HZ_MULTI_MESSENGER_ASTRONOMY', adv='ADVISOR_SCIENCE',
         flav=[('FLAVOR_SCIENCE', 9)], terrain=POLAR,
         commerce=(0, 30, 0, 0), cmod=(0, 15, 0, 0), specs=[('SPECIALIST_SCIENTIST', 3)],
         gp=('UNIT_SCIENTIST', 3),
         effect='a cubic kilometre of instrumented ice: research 30 +15 percent, 3 Scientists, Great Scientist 3; '
                'tundra, permafrost or ice in the vicinity'),
    dict(key='HZ_ROSETTA_COMET_MISSION', name='Rosetta Comet Mission',
         tech='TECH_ASTEROID_BELT_PROBES', adv='ADVISOR_SCIENCE',
         flav=[('FLAVOR_SCIENCE', 8), ('FLAVOR_CULTURE', 3)],
         commerce=(0, 25, 15, 0), ints=[('iSpaceProductionModifier', 15)], specs=[('SPECIALIST_SCIENTIST', 2)],
         gp=('UNIT_SCIENTIST', 3), props=[('PROPERTY_TOURISM', 10)],
         effect='first comet orbiter and lander: research 25, culture 15, 2 Scientists, Great Scientist 3, +15 '
                'percent space production, tourism'),
    dict(key='HZ_HAYABUSA_SAMPLE_RETURN', name='Hayabusa Sample Return',
         tech='TECH_ASTEROID_MINING', adv='ADVISOR_ECONOMY',
         flav=[('FLAVOR_PRODUCTION', 7), ('FLAVOR_SCIENCE', 5)],
         yields=(0, 15, 0), ymod=(0, 5, 0), commerce=(0, 22, 0, 0),
         ints=[('iSpaceProductionModifier', 20)], specs=[('SPECIALIST_ENGINEER', 2)],
         gp=('UNIT_GREAT_ENGINEER', 3),
         effect='first asteroid sample brought home: production 15 +5 percent, research 22, 2 Engineers, Great '
                'Engineer 3, +20 percent space production'),
    dict(key='HZ_DART_PLANETARY_DEFENCE_TEST', name='DART Planetary Defence Test',
         tech='TECH_HZ_ASTEROID_DEFLECTION', adv='ADVISOR_SCIENCE',
         flav=[('FLAVOR_SCIENCE', 7), ('FLAVOR_MILITARY', 3)],
         commerce=(0, 30, 0, 0), ints=[('iSpaceProductionModifier', 15), ('iHappiness', 3)],
         gp=('UNIT_GREAT_ENGINEER', 3),
         effect='first deliberate nudge of an asteroid: research 30, +3 happy (security), Great Engineer 3, +15 '
                'percent space production'),
]

# ------------------------------------------------------------------ texts: (pedia, strategy)
T = {}
T['HZ_MAUNAKEA_OBSERVATORIES'] = (
    "Maunakea, on the island of Hawaii, rises 4,207 metres above the Pacific, above most of the water vapour in the "
    "air, with dark skies, steady air and little cloud. In the 1960s the astronomer Gerard Kuiper found its dry air "
    "ideal for infrared work and persuaded the governor of Hawaii to bulldoze a road to the summit; the University "
    "of Hawaii then won a NASA contract for a telescope of about two metres there. Building began in 1967 and first "
    "light came in 1970. A science reserve was set up in 1968, and by 2012 the reserve held thirteen "
    "observing facilities, each funded by as many as eleven countries. The mountain is also central to Native "
    "Hawaiian religion and culture, and the building of telescopes on it has long been contested; under later "
    "plans several of the existing telescopes are to be taken down.",
    "Telescopes above the clouds: research, a research bonus, Scientist slots and Great Scientist points. The city "
    "must have peaks or hills nearby.")
T['HZ_LIVE_AID'] = (
    "In October 1984 BBC News reports showed the world a famine in Ethiopia, described from the scene as a biblical "
    "famine in the twentieth century. Two musicians answered in December 1984 with a charity single, Do They Know "
    "It's Christmas?, and then with a concert in two places at once. On Saturday 13 July 1985 Live Aid played at "
    "Wembley Stadium in London and John F. Kennedy Stadium in Philadelphia, with concerts in other countries on the "
    "same day. Billed as the global jukebox, it was one of the largest satellite link-ups and television "
    "broadcasts ever made, watched by an estimated 1.9 billion people in 150 nations. Millions of pounds went to "
    "relief agencies in Ethiopia. How much good the money did has been argued over ever since, but the day is "
    "remembered as one on which a single broadcast turned much of the world towards one emergency.",
    "A concert for the hungry: happiness, health, culture, Great Artist points and visitors.")
T['HZ_SESAME_SYNCHROTRON'] = (
    "Synchrotron light, given off when fast charged particles are bent by magnets, is the brightest artificial "
    "source of X-rays and shows the structure of molecules and materials. The hope of a laboratory where scientists "
    "of rival Middle Eastern nations would work side by side goes back to the 1980s, when the physicist Abdus "
    "Salam proposed an international materials laboratory for the region; in 1997 two physicists suggested building "
    "it from the parts of BESSY I, a light source in Berlin about to be closed. Under the auspices of UNESCO, "
    "SESAME was founded on 30 May 2002 at Allan in Jordan, the one country that then had diplomatic relations with "
    "all the founding members: Bahrain, Cyprus, Egypt, Iran, Israel, Pakistan, the Palestinian Authority and "
    "Turkey. Ground was broken on 6 January 2003, and the laboratory, modelled on CERN, was inaugurated on 16 May "
    "2017 as the only synchrotron light source in the Middle East.",
    "Science across borders: research, Scientist and Envoy slots, Great Scientist points and education.")
T['HZ_ARGO_FLOAT_ARRAY'] = (
    "Argo watches the ocean from inside. Proposed at an international ocean-observing conference in 1999, it was "
    "named after the ship of Greek myth to pair with the Jason satellites that measure the height of the sea. Each "
    "float weighs 20 to 30 kilograms and drifts at a parking depth of 1,000 metres; every ten days it changes its "
    "buoyancy, sinks to 2,000 metres and rises to the surface, measuring temperature, salinity and pressure on the "
    "way, then sends its readings ashore by satellite. The planned array of 3,000 floats was complete and global in "
    "November 2007, and today almost 4,000 drift in the oceans of the world, kept by more than 30 nations from every "
    "continent. Its data are free to everyone, without restriction, and serve climate and ocean research, above all "
    "the measurement of the heat stored in the sea.",
    "Robot floats in every ocean: research, a research bonus, Scientist slots, Great Scientist points and cleaner "
    "water. The city must be on the coast.")
T['HZ_GUGGENHEIM_BILBAO'] = (
    "In 1991 the Basque Government offered to pay for a Guggenheim museum in the run-down port area of Bilbao, once "
    "the source of the city's wealth, if the Solomon R. Guggenheim Foundation would run it and lend it art. The "
    "building rose beside the Nervion river, curving forms of stone, glass and titanium, its outer "
    "skin made of 33,000 thin titanium plates laid like fish scales, and its shapes worked out on the computer with "
    "three-dimensional design software. It opened on 18 October 1997, and critics hailed it; in a 2010 "
    "survey architects named it more often than any other building as one of the most important works completed "
    "since 1980. Visitors came from all over the world, and the regional council reckoned that the taxes on their "
    "spending more than paid back the building's cost. The change it brought to the city became known as the Bilbao "
    "effect, though some critics use the phrase to mean gentrification.",
    "A museum that remade a city: much culture, gold and happiness from visitors, tourism and Great Artist points.")
T['HZ_RUBIN_OBSERVATORY'] = (
    "On the El Penon peak of Cerro Pachon, 2,682 metres up in northern Chile, stands an observatory built to film the "
    "sky. Proposed in 2001 as the Large Synoptic Survey Telescope, it began construction on 1 August 2014 for "
    "the United States National Science Foundation and Department of Energy, and in 2019 it was renamed "
    "for Vera Rubin, the astronomer whose studies of how galaxies rotate probed the nature of dark matter. Its "
    "telescope has an 8.4-metre main mirror and a field of view 3.5 degrees wide, and its 3.2-gigapixel camera is "
    "the largest ever built. First light came in June 2025. Taking an image every 40 seconds and covering the whole "
    "southern sky every few nights for ten years, it is expected to catalogue millions of supernovae and more than "
    "five million asteroids, about 100,000 of them near-Earth objects, and to find nine in ten "
    "of all near-Earth objects larger than 300 metres.",
    "A camera that films the sky: research, a large research bonus, Scientist slots and Great Scientist points.")
T['HZ_ICECUBE'] = (
    "Neutrinos are among the hardest particles to catch, so a detector for them must be very large. At the "
    "Amundsen-Scott South Pole Station, the University of Wisconsin-Madison and its partners melted holes deep into "
    "the Antarctic ice with a hot-water drill, working in the short summer when the sun never sets, and lowered "
    "into each a string of 60 light sensors, set between 1,450 and 2,450 metres down. When the work was completed "
    "in December 2010, 86 strings had turned a cubic kilometre of clear ice into a telescope for neutrinos. In 2018 "
    "IceCube traced a neutrino of extremely high energy back to the blazar TXS 0506+056, about 3.7 billion "
    "light-years away in the direction of Orion, and in 2023 it mapped neutrinos coming from the plane of our own "
    "galaxy. An upgrade with new, denser strings was completed in February 2026.",
    "A telescope made of ice: much research, a research bonus, Scientist slots and Great Scientist points. The city "
    "must have tundra, permafrost or ice nearby.")
T['HZ_ROSETTA_COMET_MISSION'] = (
    "The European Space Agency launched Rosetta on 2 March 2004 from Kourou in French Guiana to chase comet 67P. It "
    "swung past the Earth and Mars and flew by two asteroids, and on 6 August 2014 it reached the comet and became "
    "the first spacecraft to orbit one, at distances down to 10 kilometres. On 12 November 2014 its lander Philae "
    "came down on the comet: its harpoons did not fire, it bounced twice and came to rest in the shadow of a cliff, "
    "but it had made the first soft landing on a comet nucleus and worked until its battery ran out two days later. "
    "Rosetta stayed with the comet until 30 September 2016, when it ended its mission by landing hard on the "
    "surface. Its name recalls the Rosetta Stone, and its lander's the obelisk of Philae, whose inscriptions helped "
    "to decipher Egyptian hieroglyphs.",
    "The first comet orbiter and lander: research, culture, Scientist slots, Great Scientist points, visitors and "
    "faster space production.")
T['HZ_HAYABUSA_SAMPLE_RETURN'] = (
    "Hayabusa, Japanese for peregrine falcon, was launched by the Japan Aerospace Exploration Agency on 9 May 2003 "
    "to bring back a piece of Itokawa, a small near-Earth asteroid. Xenon ion engines, running almost without pause "
    "for two years, carried it to a rendezvous in September 2005, though one of the wheels that turned it had "
    "already failed and a second soon followed. In November 2005 it landed and sat on the asteroid for about half an hour; the little hopping "
    "robot MINERVA it released never reached the ground. A fuel leak, a power failure and in December a loss of "
    "contact turned the voyage home into a long struggle. At last, on 13 June 2010, its capsule came down by "
    "parachute near Woomera in Australia. Inside were about 1,500 grains of rock, the first sample of an asteroid "
    "ever returned to Earth.",
    "The first asteroid sample brought home: production and a production bonus, research, Engineer slots, Great "
    "Engineer points and faster space production.")
T['HZ_DART_PLANETARY_DEFENCE_TEST'] = (
    "If an asteroid were ever found on course for the Earth, could it be pushed aside? NASA and the Johns Hopkins "
    "University Applied Physics Laboratory built the Double Asteroid Redirection Test to find out. Its target was "
    "Dimorphos, a moonlet about 160 metres wide that circles a larger asteroid, Didymos; neither threatens the "
    "Earth, and the pair let astronomers measure the result by timing the moonlet's orbit. Launched on 24 November "
    "2021, DART struck Dimorphos head-on at about 23,000 kilometres an hour on 26 September 2022, some 11 million "
    "kilometres from Earth, while the small Italian craft LICIACube photographed the plume. The impact shortened "
    "the moonlet's orbit by 32 minutes, far more than the 73 seconds counted as success, because the debris thrown "
    "off pushed back harder than the blow itself. It even changed the pair's path around the Sun slightly, the "
    "first time a human act had measurably done so to a celestial body.",
    "A rehearsal for planetary defence: much research, happiness from security, Great Engineer points and faster "
    "space production.")

# ------------------------------------------------------------------ art: (icon brief, splash brief, palette)
A = {}
A['HZ_MAUNAKEA_OBSERVATORIES'] = (
    "A row of white and silver telescope domes on a bare reddish volcanic summit above a sea of clouds.",
    "The barren red-brown summit of a volcano above a sea of white clouds at sunset, a dozen white and silver "
    "telescope domes along the ridge, two of them open with laser guide beams rising into a starry sky; a small "
    "stone shrine on a cinder cone in the foreground.",
    "Volcanic red, dome silver and twilight indigo; serene, lofty.")
A['HZ_LIVE_AID'] = (
    "A huge outdoor concert stage with a crowd, a satellite dish beside it beaming to a globe.",
    "Two packed stadiums at once, split down the middle of the picture: one in London daylight, one in Philadelphia, "
    "each with a vast stage and banners; above them satellite beams arc to a globe dotted with glowing televisions.",
    "Stage red, summer blue and screen glow; exuberant, hopeful.")
A['HZ_SESAME_SYNCHROTRON'] = (
    "A large ring-shaped building with straight beamlines radiating out like spokes, on a hillside.",
    "Inside a long curved hall: the grey ring of a particle accelerator with magnets in blue and red, beamlines "
    "leading off to small experiment huts; scientists of different backgrounds at a shared table with a sample; a "
    "dry Jordanian hillside with solar panels seen through high windows.",
    "Magnet blue, warm stone and solar silver; cooperative, modern.")
A['HZ_ARGO_FLOAT_ARRAY'] = (
    "A slim yellow cylinder float with an antenna rising out of the blue sea surface.",
    "A cross-section of the ocean: yellow cylindrical robot floats at many depths, one sinking, one rising, one "
    "bobbing at the surface sending a beam to a satellite above; a research ship lowering another float; schools "
    "of fish and light fading to deep blue.",
    "Float yellow, ocean blues and satellite white; calm, global.")
A['HZ_GUGGENHEIM_BILBAO'] = (
    "A cluster of curving, billowing titanium shapes like a metal ship, shining silver.",
    "A museum of swirling, sail-like titanium curves gleaming beside a river, a stone plaza with sculptures and "
    "crowds of visitors; an old industrial bridge and green hills behind.",
    "Titanium silver, river green and limestone; dazzling.")
A['HZ_RUBIN_OBSERVATORY'] = (
    "A squat boxy white observatory building with a short wide telescope inside, on a desert mountain.",
    "A compact angular white observatory on a dry Andean ridge at night, its shutter open on a short, wide telescope; "
    "the Milky Way and streaks of moving asteroids traced across the sky like a long-exposure film; a winding road "
    "below.",
    "Building white, Andean ochre and star-field black; vigilant.")
A['HZ_ICECUBE'] = (
    "A box-shaped station on stilts on white ice, with glowing sensor strings hanging deep beneath the surface.",
    "A cutaway of the polar ice: a small station on stilts on the surface under a pale sun, and below, in the deep "
    "clear blue ice, a lattice of vertical strings of glowing spherical sensors; a faint cone of light crossing the "
    "lattice.",
    "Ice blue, sensor gold and polar white; mysterious.")
A['HZ_ROSETTA_COMET_MISSION'] = (
    "A box spacecraft with two very long solar wings beside a dark two-lobed comet like a rubber duck.",
    "A dark, two-lobed comet nucleus jetting dust and gas into the Sun, a boxy spacecraft with huge blue solar "
    "wings hovering nearby, and on the surface a small three-legged lander tilted in the shadow of a cliff.",
    "Comet charcoal, solar blue and dust gold; adventurous.")
A['HZ_HAYABUSA_SAMPLE_RETURN'] = (
    "A small glowing capsule under a parachute over red outback desert.",
    "Above a potato-shaped rubbly asteroid a small spacecraft with a sampling horn reaches down; in an inset sky, "
    "its glowing capsule streaks over a red Australian desert at night and floats down under a white parachute.",
    "Asteroid grey, desert red and fireball orange; triumphant.")
A['HZ_DART_PLANETARY_DEFENCE_TEST'] = (
    "A small spacecraft streaking toward a little boulder-strewn moonlet beside a bigger asteroid.",
    "A boxy spacecraft with two rolled-out solar arrays diving at a small egg-shaped moonlet orbiting a larger "
    "asteroid; a bright flash and a fan of debris on impact; a tiny companion craft photographing from a distance; "
    "the blue Earth far off.",
    "Impact white, rock grey and deep-space blue; decisive.")

PLACE = {
    'HZ_MAUNAKEA_OBSERVATORIES': 'Maunakea, Hawaii, USA', 'HZ_LIVE_AID': 'London, UK and Philadelphia, USA',
    'HZ_SESAME_SYNCHROTRON': 'Allan, Jordan', 'HZ_ARGO_FLOAT_ARRAY': 'the world ocean',
    'HZ_GUGGENHEIM_BILBAO': 'Bilbao, Spain', 'HZ_RUBIN_OBSERVATORY': 'Cerro Pachon, Chile',
    'HZ_ICECUBE': 'South Pole, Antarctica', 'HZ_ROSETTA_COMET_MISSION': 'comet 67P (Europe, ESA)',
    'HZ_HAYABUSA_SAMPLE_RETURN': 'asteroid Itokawa and Woomera, Australia (Japan, JAXA)',
    'HZ_DART_PLANETARY_DEFENCE_TEST': 'asteroid Didymos and Dimorphos (USA)',
}

# plan rows of the batch (wonders_r14.tsv, W5) and what became of each: key or reason
PLAN_ROWS = [
    ('Mauna Kea Observatories', 'HZ_MAUNAKEA_OBSERVATORIES'), ('Live Aid', 'HZ_LIVE_AID'),
    ('SESAME Synchrotron', 'HZ_SESAME_SYNCHROTRON'), ('Argo Float Array', 'HZ_ARGO_FLOAT_ARRAY'),
    ('Guggenheim Museum Bilbao', 'HZ_GUGGENHEIM_BILBAO'), ('Vera C. Rubin Observatory', 'HZ_RUBIN_OBSERVATORY'),
    ('IceCube Neutrino Observatory', 'HZ_ICECUBE'), ('Rosetta Comet Mission', 'HZ_ROSETTA_COMET_MISSION'),
    ('Hayabusa Sample Return', 'HZ_HAYABUSA_SAMPLE_RETURN'),
    ('DART Planetary Defence Test', 'HZ_DART_PLANETARY_DEFENCE_TEST'),
    ('Large Binocular Telescope', 'reserve: not written (no main row fell away)'),
]

# ================================================================== writer (shape of gen_pa.py / gen_ph.py)
ORDER = WR.schema_order()
SPACE = False   # set per item by its MapCategoryTypes


def tagline(ind, tag, val):
    return '%s<%s>%s</%s>' % ('\t' * ind, tag, val, tag)


def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def vec(tag, child, vals):
    return ['\t\t\t<%s>' % tag] + [tagline(4, child, v) for v in trim(vals)] + ['\t\t\t</%s>' % tag]


def pairs(tag, child, a, b, rows):
    L = ['\t\t\t<%s>' % tag]
    for x, n in rows:
        L += ['\t\t\t\t<%s>' % child, tagline(5, a, x), tagline(5, b, n), '\t\t\t\t</%s>' % child]
    return L + ['\t\t\t</%s>' % tag]


def resolve(b):
    info = C.tech_info(b['tech'])
    assert info is not None, b['tech']
    col, cc, era, src = info
    return b['tech'], col, era, cc


def building_xml(b):
    t = 'BUILDING_' + b['key']
    tech, x, era, cc = resolve(b)
    b['_tech'], b['_x'], b['_era'], b['_cc'] = tech, x, era, cc
    b['cost'] = C.price('WW', tech)
    cats = b.get('cats', EARTH)
    space = 'MAPCATEGORY_EARTH' not in cats
    S = []

    def one(tag, val):
        S.append((tag, [tagline(3, tag, val)]))

    one('iMaxGlobalInstances', 1)
    S.append(('MapCategoryTypes', ['\t\t\t<MapCategoryTypes>'] + [tagline(4, 'MapCategoryType', c) for c in cats]
              + ['\t\t\t</MapCategoryTypes>']))
    one('Description', 'TXT_KEY_' + t)
    one('Civilopedia', 'TXT_KEY_' + t + '_PEDIA')
    one('Strategy', 'TXT_KEY_' + t + '_STRATEGY')
    one('Advisor', b['adv'])
    one('ArtDefineTag', 'ART_DEF_' + t)
    one('MovieDefineTag', 'ART_DEF_MOVIE_' + b['key'])
    one('fVisibilityPriority', 1)
    one('PrereqTech', tech)
    if b.get('river'):
        one('bRiver', 1)
    if b.get('water'):
        one('bWater', 1)
        one('iMinAreaSize', 10)
    if b.get('terrain'):
        L = ['\t\t\t<PrereqOrTerrain>']
        for tr in b['terrain']:
            L += ['\t\t\t\t<PrereqTerrain>', tagline(5, 'TerrainType', tr), tagline(5, 'bPrereqTerrain', 1),
                  '\t\t\t\t</PrereqTerrain>']
        S.append(('PrereqOrTerrain', L + ['\t\t\t</PrereqOrTerrain>']))
    one('iCost', b['cost'])
    for nm, v in zip(('iCostSizeModifier', 'iCostCountModifier', 'iCostMaterialsModifier',
                      'iCostComplexityModifier'), (2, 0, 1, 3) if space else (2, 0, 1, 2)):
        one(nm, v)
    one('iHurryCostModifier', 10000 if space else 100)
    if b.get('power'):
        one('bPower', 1)
    for nm, v in b.get('ints', []):
        one(nm, v)
    if b.get('yields'):
        S.append(('YieldChanges', vec('YieldChanges', 'iYield', b['yields'])))
    if b.get('ymod'):
        S.append(('YieldModifiers', vec('YieldModifiers', 'iYield', b['ymod'])))
    if b.get('commerce'):
        S.append(('CommerceChanges', vec('CommerceChanges', 'iCommerce', b['commerce'])))
        if b['commerce'][2] > 0:
            S.append(('CommerceChangeDoubleTimes', vec('CommerceChangeDoubleTimes', 'iCommerce', (0, 0, 1000))))
    if b.get('cmod'):
        S.append(('CommerceModifiers', vec('CommerceModifiers', 'iCommerce', b['cmod'])))
    if b.get('specs'):
        S.append(('SpecialistCounts', pairs('SpecialistCounts', 'SpecialistCount', 'SpecialistType',
                                            'iSpecialistCount', b['specs'])))
    if b.get('ucxp'):
        S.append(('UnitCombatFreeExperiences', pairs('UnitCombatFreeExperiences', 'UnitCombatFreeExperience',
                                                     'UnitCombatType', 'iExperience', b['ucxp'])))
    if b.get('gp'):
        one('GreatPeopleUnitType', b['gp'][0])
        one('iGreatPeopleRateChange', b['gp'][1])
    one('iAsset', 20 if space else 10)
    L = ['\t\t\t<Flavors>']
    for f, n in b['flav']:
        L += ['\t\t\t\t<Flavor>', tagline(5, 'FlavorType', f), tagline(5, 'iFlavor', n), '\t\t\t\t</Flavor>']
    S.append(('Flavors', L + ['\t\t\t</Flavors>']))
    one('iConquestProb', 100)
    one('bNukeImmune', 1)
    if b.get('props'):
        L = ['\t\t\t<PropertyManipulators>']
        for p, n in b['props']:
            L += ['\t\t\t\t<PropertySource>', tagline(5, 'PropertySourceType', 'PROPERTYSOURCE_CONSTANT'),
                  tagline(5, 'PropertyType', p), tagline(5, 'iAmountPerTurn', n), '\t\t\t\t</PropertySource>']
        S.append(('PropertyManipulators', L + ['\t\t\t</PropertyManipulators>']))
    tags = [s[0] for s in S]
    missing = [g for g in tags if g not in ORDER and g != 'PrereqOrTerrain']
    assert not missing, (b['key'], missing)
    assert len(tags) == len(set(tags)), (b['key'], tags)
    keys, last = {}, 0.0
    for g in tags:
        last = float(ORDER.index(g)) if g in ORDER else last + 0.1
        keys[g] = last
    S.sort(key=lambda s: keys[s[0]])
    L = ['\t\t<BuildingInfo>', tagline(3, 'Type', t)]
    for _, lines in S:
        L += lines
    return L + ['\t\t</BuildingInfo>']


def value_of(b, lines):
    el = ET.fromstring('\n'.join(lines))
    v = WR.value(WR.kids(el), WR.era_index(b['_era']))[0]
    tgt = C.targets().get(b['_era'], 0.0)
    return v, tgt, 1000.0 * v / b['cost']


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
    keys = [b['key'] for b in ITEMS]
    assert len(keys) == len(set(keys))
    assert len(set(b['tech'] for b in ITEMS)) == len(ITEMS), 'one wonder per technology'
    for b in ITEMS:
        assert b['key'] in T and b['key'] in A and b['key'] in PLACE, b['key']
        for s in T[b['key']] + A[b['key']] + (b['name'],):
            check_text(b['key'], s)
        assert ':' not in b['name'], b['key']
    head = ["<?xml version='1.0' encoding='UTF-8'?>",
            '<!-- Horizons module, batch %s (round 14 "Cavalcade", Part III): %d World Wonders. Generated by '
            '_work/gen_%s.py - do not edit by hand. -->' % (BATCH, len(ITEMS), BATCH.lower()),
            '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">', '\t<BuildingInfos>']
    body = []
    for b in ITEMS:
        lines = building_xml(b)
        body += lines
        b['_value'], b['_target'], b['_per'] = value_of(b, lines)
    write(os.path.join(OUT, 'Modules', 'Horizons', 'Horizons_%s_CIV4BuildingInfos.xml' % BATCH),
          head + body + ['\t</BuildingInfos>', '</Civ4BuildingInfos>', ''])

    tx = ["<?xml version='1.0' encoding='UTF-8'?>",
          '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
          'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for b in ITEMS:
        t = 'TXT_KEY_BUILDING_' + b['key']
        for k, v in ((t, b['name']), (t + '_PEDIA', T[b['key']][0]), (t + '_STRATEGY', T[b['key']][1])):
            tx += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % v, '\t</TEXT>']
    tx += ['</Civ4GameText>', '']
    write(os.path.join(OUT, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_%s_CIV4GameText.xml' % BATCH), tx)

    art = ['id\tkind\tsubject\tbrief']
    for b in ITEMS:
        i = b['key'].lower()
        icon, splash, pal = A[b['key']]
        pre = '%s; %s; ' % (b['_era'].replace('C2C_ERA_', '').title(), PLACE[b['key']])
        art.append('\t'.join((i, 'icon', b['name'], pre + icon + ' ' + pal +
                              ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        art.append('\t'.join((i, 'splash', b['name'], pre + splash + ' ' + pal +
                              ' World Wonder splash; no readable text.')))
    write(os.path.join(OUT, 'art_%s.tsv' % BATCH), art + [''])

    md = ['| name | Type | technology (live col / cost col) | era | cost | value / 1000 (target) | ratio | effect |',
          '|---|---|---|---|---|---|---|---|']
    for b in ITEMS:
        md.append('| %s | BUILDING_%s | %s (%s / %s) | %s | %d | %.2f (%.2f) | %.2f | %s |' % (
            b['name'], b['key'], b['_tech'], b['_x'], b['_cc'], b['_era'].replace('C2C_ERA_', '').title(),
            b['cost'], b['_per'], b['_target'], b['_per'] / b['_target'], b['effect']))
    md += ['', '| plan row | written as |', '|---|---|'] + ['| %s | %s |' % r for r in PLAN_ROWS]
    write(os.path.join(HERE, 'table_%s.md' % BATCH.lower()), md + [''])

    print('%s: %d World Wonders written' % (BATCH, len(ITEMS)))
    for b in ITEMS:
        r = b['_per'] / b['_target']
        flag = '  BELOW' if r < 1.0 else ('  OVER 1.6' if r > 1.6 else '')
        print('%-32s %-32s x%-4s cc%-3s cost %6d  v/1000 %5.2f (t %4.2f) ratio %4.2f%s  pedia %3d strat %2d' % (
            b['key'], b['_tech'], b['_x'], b['_cc'], b['cost'], b['_per'], b['_target'], r, flag,
            len(T[b['key']][0].split()), len(T[b['key']][1].split())))


if __name__ == '__main__':
    main()
