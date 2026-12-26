# -*- coding: ascii -*-
"""Generator for Horizons batch BS "Instruments" (round 9 "Firmament"): observing science for orbital cities -
telescopes, detectors, probe and sample-return programmes, sky surveys, timing and navigation.

    python gen_bs.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_BS_CIV4BuildingInfos.xml           28 ordinary buildings, 5 National Wonders
  XML\\GameText\\Modules\\Horizons\\Horizons_BS_CIV4GameText.xml   name, Civilopedia and Strategy of each
  art_BS.tsv                                                      an icon per building, a splash per National Wonder
  _work\\table_bs.md                                              the table of what was made (for notes_BS.md)
Costs come from the mod's cost table (content\\r8\\cost_levels_r8.tsv, rule_REG / rule_NW) at the technology's
cost_col in content\\r9\\SLOTS_R9.tsv (ROUND9_GUIDE 5). Edit here and re-run; never hand-edit the generated files.
notes_BS.md is written by hand.
"""
import csv, io, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
BS = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(BS))
R9 = os.path.join(HZ, 'content', 'r9')
SLOTS = os.path.join(R9, 'SLOTS_R9.tsv')
COSTS = os.path.join(HZ, 'content', 'r8', 'cost_levels_r8.tsv')

ORBITAL = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']


def read_tsv(path):
    with io.open(path, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


SLOT_ROWS = dict((r['type'], r) for r in read_tsv(SLOTS))
COST_RULE = {}
for _r in read_tsv(COSTS):
    if not (_r.get('cost_col') or '').strip() or not (_r.get('rule_REG') or '').strip():
        continue
    COST_RULE.setdefault(int(_r['cost_col']), (int(_r['rule_REG']), int(_r['rule_NW']), int(_r['rule_WW'])))


def cost(tech, kind):
    reg, nw, ww = COST_RULE[int(SLOT_ROWS[tech]['cost_col'])]
    return {'REG': reg, 'NW': nw, 'WW': ww}[kind]


# ------------------------------------------------------------------ XML value helpers (DS pattern)
def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals


def commerce(g=0, r=0, c=0, e=0):            # gold, research, culture, espionage
    return ('list', 'iCommerce', trim([g, r, c, e]))


def yields(f=0, p=0, c=0):                    # food, production, commerce
    return ('list', 'iYield', trim([f, p, c]))


def blist(items):
    return ('raw', [('BuildingType', b) for b in items])


def specialists(pairs):
    return ('raw', [('SpecialistCount', [('SpecialistType', s), ('iSpecialistCount', n)]) for s, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', p),
                                        ('iAmountPerTurn', n)]) for p, n in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


TELESCOPES = ('PrereqOrBuildings', blist(['BUILDING_CISLUNAR_TELESCOPE', 'BUILDING_DEEP_SPACE_TELESCOPE']))
SCI = 'SPECIALIST_SCIENTIST'
ENG = 'SPECIALIST_ENGINEER'
EDU = 'PROPERTY_EDUCATION'
GS = 'UNIT_SCIENTIST'

# ====================================================================================== THE TABLE
# key = Type without BUILDING_; kind REG / NW; tech = the slot's technology (SLOTS_R9.tsv); moved = the slot's
# original technology when the slot was moved (guide 4); real = the pedia tells a real thing (90-160 words) or not
# (60-110); eff = effect tags in the order written; gp = (unit, points)
SPEC = []


def B(**k):
    k.setdefault('gates', [])
    k.setdefault('gp', None)
    k.setdefault('moved', None)
    k.setdefault('real', True)
    k.setdefault('adv', 'ADVISOR_SCIENCE')
    k.setdefault('splash', None)
    SPEC.append(k)


# ------------------------------------------------------------------ Nanotech (15 slots)
B(key='HZ_LASER_RANGING_STATION', kind='REG', name='Laser Ranging Station', tech='TECH_AUTOMATED_TRAFFIC',
  eff=[('CommerceChanges', commerce(5, 20))],
  flav=[('SCIENCE', 4), ('GOLD', 2)],
  summary='+20 research, +5 gold',
  pedia="Laser ranging times a pulse of light on its way to a reflector and back. NASA first ranged a satellite this "
        "way in October 1964, bouncing laser pulses off the Beacon Explorer-B satellite, and the crews of Apollo 11, "
        "14 and 15 and the Soviet Lunokhod rovers left reflectors on the Moon that observatories still range today. "
        "Those measurements show that the Moon draws away from the Earth by about 3.8 centimetres a year. A ranging "
        "station in orbit fixes the paths of its neighbours to a few millimetres: the precise orbits on which "
        "automated traffic depends, with measurements of gravity and of the shape of the Earth and Moon as a free "
        "gift.",
  strategy="Research and a little gold from the precise orbits that automated traffic depends on. The Interplanetary "
           "Tracking Network needs one in its city.",
  icon='A small dome on a space truss firing a thin green laser line at a distant cube-cornered reflector. Green, steel '
       'and black.')

B(key='HZ_SAMPLE_RECEIVING_FACILITY', kind='NW', name='Orbital Sample Receiving Facility',
  tech='TECH_PROTOTYPED_PATHOGENS',
  eff=[('CommerceChanges', commerce(0, 40, 10)), ('iHealth', 2),
       ('SpecialistCounts', specialists([(SCI, 2)])),
       ('PropertyManipulators', props([('PROPERTY_DISEASE', -10)]))],
  gp=(GS, 2), flav=[('SCIENCE', 6), ('GROWTH', 2)],
  summary='+40 research, +10 culture, +2 health, 2 Scientist slots, -10 disease a turn, Great Scientist points',
  pedia="A returned sample is worth only as much as the care taken of it. The Moon rocks of Apollo were opened in the "
        "Lunar Receiving Laboratory in Houston, built in case they carried life, and most are kept in Houston still. "
        "Later "
        "capsules brought back dust from asteroids: Japan's Hayabusa2 landed at Woomera in Australia in December "
        "2020 with grains of Ryugu, and NASA's OSIRIS-REx landed in Utah on 24 September 2023 with rock from Bennu, "
        "each opened in clean rooms where nothing from the Earth may touch it. Samples from Mars and the icy moons, "
        "where life has not been ruled out, would need more; the Outer Space Treaty of 1967 already asks states to "
        "avoid harmful changes to the Earth's environment from anything brought back. An orbital receiving facility "
        "opens such samples far from any biosphere, behind the containment methods first worked out for engineered "
        "organisms, and shares them out only when they are understood.",
  strategy="A National Wonder: research, Scientist slots and Great Scientists, and its quarantine practice keeps "
           "disease down and the city a little healthier. Build it early in the habitat that leads your science.",
  icon='A sealed white canister held by two robot arms inside a glass containment sphere. White, amber and steel.',
  splash='Inside a spherical containment hall in orbit, a small battered sample canister sits in a glass glovebox at '
         'the centre while scientists in clean suits work it through sealed gloves; beyond the windows the Earth '
         'hangs small and far away. White, amber and deep blue.')

B(key='HZ_HOLOGRAPHIC_STAR_ATLAS', kind='REG', name='Holographic Star Atlas', tech='TECH_HOLOGRAPHICS',
  eff=[('CommerceChanges', commerce(0, 15, 10)), ('iHappiness', 1),
       ('PropertyManipulators', props([(EDU, 10)]))],
  flav=[('SCIENCE', 4), ('CULTURE', 3)],
  summary='+15 research, +10 culture, +1 happiness, +10 education a turn',
  pedia="Dennis Gabor invented holography in 1947 while trying to sharpen the images of the electron microscope; a "
        "hologram records not only how bright light is but the shape of its wavefront, and so keeps depth. He "
        "received the Nobel Prize in Physics for it in 1971. ESA's Gaia spacecraft, launched in December 2013, "
        "measured the positions, distances and motions of nearly two billion stars, and its third catalogue, "
        "published in 2022, turned the night sky into a map in three dimensions. A holographic atlas lets a visitor "
        "walk through that map: stars at their true distances, moving as they will over a million years, with the "
        "Sun one point among them. Schools hold their lessons in it, and astronomers check their surveys against "
        "it.",
  strategy="Research and culture, a little happiness and education: a building for teaching as much as for science.",
  icon='A glowing cloud of star points floating above a round projector plate, one small yellow star marked at its '
       'heart. Blue, white and gold.')

B(key='HZ_ASTEROSEISMOLOGY_OBSERVATORY', kind='REG', name='Asteroseismology Observatory',
  tech='TECH_ACOUSTOPHORESIS',
  eff=[('CommerceChanges', commerce(0, 25)), ('SpecialistCounts', specialists([(SCI, 1)]))],
  flav=[('SCIENCE', 5)],
  summary='+25 research, 1 Scientist slot',
  pedia="Stars ring. Sound waves travel through their interiors and make their surfaces rise and fall by tiny "
        "amounts, and the pitch of those waves depends on what lies inside, as the note of a bell depends on its "
        "metal. The French CoRoT satellite (2006) and NASA's Kepler (2009) recorded such oscillations in thousands of "
        "stars, and in 2011 Kepler data showed which red giants already burn helium in their cores and which do not. "
        "Asteroseismology now gives the ages and sizes of stars more precisely than almost any other method. An "
        "orbital observatory watches thousands of stars at once, for years, with no day and no cloud to interrupt "
        "it. It reads the same physics of standing sound waves that Acoustophoresis uses to hold matter still.",
  strategy="Research and a Scientist slot.",
  icon='A star drawn as a disc of rippling concentric rings beside a small telescope tube. Orange, white and black.')

B(key='HZ_CITIZEN_SKY_SURVEY', kind='REG', name='Citizen Sky Survey', tech='TECH_MEDIA_HIVEMIND',
  eff=[('CommerceChanges', commerce(0, 15, 5)), ('iHappiness', 1),
       ('PropertyManipulators', props([(EDU, 10)]))],
  flav=[('SCIENCE', 3), ('CULTURE', 2), ('GROWTH', 2)],
  summary='+15 research, +5 culture, +1 happiness, +10 education a turn',
  pedia="Amateurs have long done real astronomy: the American Association of Variable Star Observers has collected "
        "their measurements since 1911. In July 2007 the Galaxy Zoo project asked volunteers on the internet to sort "
        "a million galaxy images by shape, and within its first year more than 150,000 people had made over 50 "
        "million classifications. Surveys now take more images than professionals can ever look at, and many people "
        "looking briefly often notice what software misses. In a habitat linked by Media Hivemind the whole "
        "population can join the night's work, each person shown a few images between other tasks, and their "
        "combined judgement flows back to the observatories within the hour.",
  strategy="A little research, culture, happiness and education: the whole habitat takes part in its astronomy.",
  icon='Many small hands pointing at a single spiral galaxy on a large screen. Violet, white and warm orange.')

B(key='HZ_INTERPLANETARY_TRACKING_NETWORK', kind='NW', name='Interplanetary Tracking Network',
  tech='TECH_HZ_INTERPLANETARY_INTERNET',
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_LASER_RANGING_STATION']))],
  eff=[('CommerceChanges', commerce(25, 30, 0, 10)), ('iMaintenanceModifier', -5)],
  flav=[('SCIENCE', 5), ('GOLD', 3), ('ESPIONAGE', 2)],
  summary='+30 research, +25 gold, +10 espionage, -5 percent maintenance; needs a Laser Ranging Station',
  pedia="NASA's Deep Space Network, set up in December 1963, has three stations about a third of the way around the "
        "world from each other - at Goldstone in California, near Madrid in Spain and near Canberra in Australia - so "
        "that as the Earth turns, at least one of them faces any spacecraft in the Solar System. Its largest dishes "
        "are 70 metres across, and they still hear the two Voyagers, launched in 1977, from beyond the edge of the "
        "heliosphere. Between the planets the network must work the other way round: stations on habitats spread "
        "around the Sun keep every probe and ship in sight at once, measure their distances and speeds from the "
        "timing of their signals, and carry the traffic of the interplanetary internet. A civilization keeps one "
        "such network, and directs it from one place.",
  strategy="A National Wonder: research, gold and espionage, and slightly lower maintenance in its city. Needs a "
           "Laser Ranging Station in the city.",
  icon='Three great dish antennas set around a small Sun, thin lines joining them to tiny spacecraft. Steel, white and '
       'deep blue.',
  splash='A control room in a habitat ring, its curved wall a map of the Solar System crossed by hundreds of thin '
         'signal lines; outside the window a huge dish antenna turns slowly against the stars. Calm operators at '
         'their consoles. Steel blue, white and amber.')

B(key='HZ_RADIO_QUIET_ARRAY', kind='REG', name='Radio-Quiet Array', tech='TECH_AMPLIFIED_WAVELENGTHS',
  eff=[('CommerceChanges', commerce(0, 30)), ('SpecialistCounts', specialists([(SCI, 1)]))],
  flav=[('SCIENCE', 5)],
  summary='+30 research, 1 Scientist slot',
  pedia="The Earth is a loud radio source, and its ionosphere blocks the longest radio waves from space altogether. In "
        "1973 NASA's Radio Astronomy Explorer 2 went into orbit around the Moon and found that whenever it passed "
        "behind the far side, the Moon screened off the Earth's radio noise. Astronomers have wanted radio arrays in "
        "that shadow ever since, or far from the Earth, to listen at wavelengths of many metres, where hydrogen from "
        "the cosmic dark ages before the first stars should still be faintly audible. A Dutch-Chinese receiver flew "
        "toward the far side on the Queqiao relay satellite in 2018 for this purpose. A radio-quiet array is a swarm "
        "of small antennas, each feeding amplifiers quiet enough to hear that oldest whisper, spread far from any "
        "transmitter.",
  strategy="Research and a Scientist slot from the quietest radio sky there is.",
  icon='A scatter of small cross-shaped antennas floating in the shadow of a dark Moon, the bright Earth hidden behind '
       'it. Black, silver and pale green.')

B(key='HZ_SUNSHIELDED_INFRARED_TELESCOPE', kind='REG', name='Sunshielded Infrared Telescope',
  tech='TECH_PHOTON_THERMODYNAMICS', gates=[TELESCOPES],
  eff=[('CommerceChanges', commerce(0, 25)), ('CommerceModifiers', commerce(0, 3))],
  flav=[('SCIENCE', 6)],
  summary='+25 research, +3 percent research; needs a Cislunar or Deep Space Telescope',
  pedia="An infrared telescope must be colder than the faint warmth it looks for. Early ones carried tanks of liquid "
        "helium: IRAS mapped the infrared sky in 1983 until its coolant ran out after ten months, and Spitzer, "
        "launched in 2003, used up its helium in 2009 and carried on with only its two shortest-wavelength channels. "
        "The James Webb Space Telescope, launched on 25 December 2021, cools itself instead: a five-layer sunshield "
        "about the size of a tennis court keeps sunlight, earthlight and moonlight off its mirror, which radiates its "
        "heat into the dark until it is below about 50 kelvin. That is photon thermodynamics in its plainest form, "
        "and every habitat with a telescope can copy it.",
  strategy="Research, and a little more research in percent. Needs a Cislunar or Deep Space Telescope in the city.",
  icon='A gold hexagonal mirror standing above a stack of thin silver-violet sunshield layers. Gold, violet and '
       'black.')

B(key='HZ_QUANTUM_REPEATER_TELESCOPE', kind='REG', name='Quantum Repeater Telescope', tech='TECH_QUANTUM_COMPUTING',
  gates=[TELESCOPES],
  eff=[('CommerceChanges', commerce(0, 30, 0, 5))],
  flav=[('SCIENCE', 5), ('ESPIONAGE', 1)],
  summary='+30 research, +5 espionage; needs a Cislunar or Deep Space Telescope',
  pedia="The sharpness of a telescope grows with its width, and interferometers combine several telescopes to act as "
        "one as wide as the distance between them. For visible light, though, the starlight itself has to be carried "
        "between the telescopes and combined, and losses limit optical interferometers to baselines of a few hundred "
        "metres. In 2012 Daniel Gottesman, Thomas Jennewein and Sarah Croke proposed in Physical Review Letters to "
        "link telescopes with quantum repeaters instead: entangled photons shared between distant stations would let "
        "each one record its starlight where it falls and compare it later, with no starlight carried between them. "
        "With quantum computers to store and compare the states, telescopes on habitats thousands of kilometres apart "
        "could image the surfaces of other stars.",
  strategy="Research and a little espionage - the same quantum links guard the habitat's own messages. Needs a "
           "Cislunar or Deep Space Telescope in the city.",
  icon='Two small telescopes far apart joined by a pair of twisting entangled light threads. Indigo, cyan and white.')

B(key='HZ_SOLAR_IRRADIANCE_MONITOR', kind='REG', name='Solar Irradiance Monitor', tech='TECH_HZ_SOLAR_GEOENGINEERING',
  moved='TECH_BATTLEFIELD_SPORTS',
  eff=[('CommerceChanges', commerce(10, 20))],
  flav=[('SCIENCE', 4), ('GOLD', 2)],
  summary='+20 research, +10 gold',
  pedia="The Sun is not quite constant. Radiometers in space have measured its total output without a break since "
        "1978, when Nimbus 7 carried one into orbit, and they show that it varies by about a tenth of a percent over "
        "the eleven-year cycle of sunspots; the accepted value is now about 1,361 watts on every square metre facing "
        "the Sun at the Earth's distance. Since 2015 the DSCOVR satellite has watched the sunlit face of the Earth "
        "from the Lagrange point L1, about a million and a half kilometres sunward. Every proposal to shade the Earth "
        "or to reflect sunlight away from it depends on such numbers: nobody can adjust the sunlight a planet "
        "receives without first measuring it far better than that.",
  strategy="Research and a little gold from the measurements that every sunshade and solar mirror depends on.",
  icon='A small boxy satellite with a round radiometer eye facing a large yellow Sun, a thin graph line below it. '
       'Yellow, white and black.')

B(key='HZ_NIGHT_LIGHTS_SURVEY', kind='REG', name='Night Lights Survey', tech='TECH_PLANETARY_ECONOMICS',
  adv='ADVISOR_ECONOMY',
  eff=[('CommerceChanges', commerce(20, 15))],
  flav=[('GOLD', 4), ('SCIENCE', 3)],
  summary='+20 gold, +15 research',
  pedia="Where people work, lights burn at night. In 2012 the economists Vernon Henderson, Adam Storeygard and David "
        "Weil showed in the American Economic Review that the brightness of a region seen from space at night tracks "
        "its income well enough to improve official figures, and to measure growth where no reliable figures exist. "
        "The Suomi NPP satellite, launched on 28 October 2011, carries a day-and-night band sensitive enough to map "
        "the lights of the Earth's towns and cities. Planetary Economics joins the markets of many worlds, few of "
        "which publish honest accounts. The survey watches the light, heat and traffic of every settlement and "
        "habitat in the system and sells its estimates of their output to traders and treasuries.",
  strategy="Gold and research from measuring the economies of the worlds by their lights.",
  icon='A dark planet face scattered with clusters of warm city lights, a small satellite above it with a single '
       'graph line rising. Amber, navy and white.')

B(key='HZ_ACTIVE_OPTICS_BAY', kind='REG', name='Active Optics Bay', tech='TECH_CYBERNETICS', gates=[TELESCOPES],
  eff=[('YieldChanges', yields(0, 5)), ('CommerceChanges', commerce(0, 20)),
       ('SpecialistCounts', specialists([(ENG, 1)]))],
  flav=[('SCIENCE', 4), ('PRODUCTION', 2)],
  summary='+20 research, +5 production, 1 Engineer slot; needs a Cislunar or Deep Space Telescope',
  pedia="Norbert Wiener named the science of feedback and control cybernetics in 1948. Telescope makers took it up as "
        "active optics: a thin mirror whose shape is measured and corrected continuously by actuators behind it, "
        "first used on the European Southern Observatory's New Technology Telescope in 1989. The James Webb Space "
        "Telescope carried the idea into space. Its mirror of 18 hexagonal segments unfolded in orbit and was "
        "brought into alignment over several months in 2022, each segment moved by small motors in steps of "
        "nanometres until all of them acted as one surface. An active optics bay builds, aligns and maintains such "
        "mirrors for the habitat's telescopes, and its workshops serve other precise machinery too.",
  strategy="Research, a little production and an Engineer slot. Needs a Cislunar or Deep Space Telescope in the city.",
  icon='A honeycomb mirror of hexagonal segments, small pistons visible behind each one. Gold, steel and black.')

B(key='HZ_TRANSIENT_ALERT_EXCHANGE', kind='REG', name='Transient Alert Exchange',
  tech='TECH_CYBERSOCIAL_INTEGRATION',
  eff=[('CommerceChanges', commerce(0, 25, 5)), ('PropertyManipulators', props([(EDU, 10)]))],
  flav=[('SCIENCE', 4), ('CULTURE', 1)],
  summary='+25 research, +5 culture, +10 education a turn',
  pedia="The sky changes all the time: stars flare and explode, asteroids pass, black holes tear stars apart. Since "
        "the 1990s the GRB Coordinates Network, today the General Coordinates Network, has passed the positions of "
        "gamma-ray bursts to observatories around the world within seconds of their detection, so that other "
        "telescopes can turn and look before the afterglow fades. The Vera C. Rubin Observatory in Chile, which "
        "released its first images in 2025, is expected to send out about ten million alerts a night, more than "
        "anyone can read; brokers - programs written and steered by astronomers - sort them and pass the promising "
        "few on. A transient alert exchange does that work among the habitats, human and machine judgement woven "
        "together as Cybersocial Integration describes.",
  strategy="Research, a little culture and education: a habitat's people and machines watch the changing sky "
           "together.",
  icon='A dark star field with one sudden bright flash, a ring of small arrows pointing to it from all sides. Black, '
       'white and red.')

B(key='HZ_LYOT_CORONAGRAPH', kind='REG', name='Lyot Coronagraph Telescope', tech='TECH_HZ_EXO_EARTH_IMAGING',
  gates=[TELESCOPES],
  eff=[('CommerceChanges', commerce(0, 30, 5))],
  flav=[('SCIENCE', 5), ('CULTURE', 1)],
  summary='+30 research, +5 culture; needs a Cislunar or Deep Space Telescope',
  pedia="In 1930 the French astronomer Bernard Lyot built the coronagraph, a telescope with a disc inside that blots "
        "out the Sun so that its faint corona can be studied without waiting for an eclipse; his stop, a second mask "
        "that removes the light scattered at the edges, still carries his name. Coronagraphs on SOHO have watched the "
        "Sun's outbursts since 1995. To see an Earth-like planet beside another star, a coronagraph must suppress "
        "the starlight about ten billion times, on a telescope whose shape is held steady to a fraction of the width "
        "of an atom. A Lyot coronagraph telescope is one of the instruments Exo-Earth Imaging calls for, working "
        "beside the starshades and nulling interferometers.",
  strategy="Research and a little culture: the planets of other stars, seen at last. Needs a Cislunar or Deep Space "
           "Telescope in the city.",
  icon='A black disc hiding a bright star, a tiny blue dot visible just beside its edge. Black, white and blue.')

B(key='HZ_LAUE_LENS_TELESCOPE', kind='REG', name='Laue Lens Telescope', tech='TECH_SUPERCHARGED_CRYSTALLOGRAPHY',
  eff=[('CommerceChanges', commerce(0, 35))],
  flav=[('SCIENCE', 6)],
  summary='+35 research',
  pedia="Gamma rays pass straight through ordinary lenses and mirrors, so gamma-ray telescopes have mostly been able "
        "to tell the direction of a source only roughly. In 1912 Max von Laue showed that X-rays are diffracted by "
        "the regular lattice of a crystal, which won him the Nobel Prize in Physics in 1914. A Laue lens uses that "
        "effect: thousands of crystals set in rings, each tilted to deflect gamma rays of one energy onto a common "
        "focus far behind. A balloon-borne prototype called CLAIRE flew over France in 2001 and focused gamma rays "
        "from the Crab Nebula. Real lenses need focal lengths of tens to hundreds of metres, so lens and detector "
        "fly as two spacecraft, and flawless crystals grown in orbit make them sharper.",
  strategy="Research: a sharp eye for the gamma rays of exploding stars, made with crystals that only orbit can grow.",
  icon='A ring of many small glittering crystal tiles focusing violet rays onto one point behind it. Violet, silver '
       'and black.')

# ------------------------------------------------------------------ Transhuman (10 slots)
B(key='HZ_PLUME_SAMPLING_PROGRAM', kind='REG', name='Plume Sampling Program', tech='TECH_HZ_OCEAN_WORLDS',
  eff=[('CommerceChanges', commerce(0, 35, 5)), ('SpecialistCounts', specialists([(SCI, 1)]))],
  flav=[('SCIENCE', 5), ('CULTURE', 1)],
  summary='+35 research, +5 culture, 1 Scientist slot',
  pedia="Some ice moons throw their oceans into space. Cassini flew through the jets of Saturn's moon Enceladus many "
        "times between 2005 and 2015, the closest pass on 28 October 2015 only 49 kilometres above the surface. "
        "Jupiter's moon Europa may do the same: in late 2012 the Hubble Space Telescope saw what looked like plumes "
        "of water vapour about 200 kilometres high above its south pole, though later searches did not always find "
        "them. Europa Clipper, launched on 14 October 2024 and due at Jupiter in 2030, carries a dust analyser to read "
        "the grains thrown up from the surface. A plume sampling program does not land or drill. Its probes cross "
        "the jets at a chosen speed, catch grains in collectors that keep them intact, and bring the catch home.",
  strategy="Research, a little culture and a Scientist slot from the oceans under the ice moons, sampled from above.",
  icon='A small probe flying through tall white jets rising from a cracked icy surface. White, ice blue and black.')

B(key='HZ_INTERPLANETARY_ALMANAC', kind='NW', name='Office of the Interplanetary Almanac',
  tech='TECH_HZ_PULSAR_NAVIGATION',
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_PULSAR_TIMING_STATION']))],
  eff=[('CommerceChanges', commerce(40, 50)), ('iMaintenanceModifier', -10)],
  gp=(GS, 2), flav=[('SCIENCE', 5), ('GOLD', 4)],
  summary='+50 research, +40 gold, -10 percent maintenance, Great Scientist points; needs a Pulsar Timing Station',
  pedia="In 1766 the Astronomer Royal Nevil Maskelyne published the first Nautical Almanac, for the year 1767: tables "
        "of the Moon's distance from the Sun and stars, computed years in advance, from which a navigator could "
        "work out longitude at sea. Pulsars, found at Cambridge in 1967, are the stars of the almanac between the "
        "planets: spinning neutron stars whose beams sweep past the Solar System as regularly as clocks. But even "
        "they must be watched. In March 1969 astronomers in Australia and California saw the Vela pulsar suddenly "
        "spin faster, the first known glitch, and every pulsar slows a little year by year. A navigator's receiver "
        "is only as good as the tables it compares with. The Office of the Interplanetary Almanac keeps those "
        "tables: it follows every useful pulsar, corrects for each glitch, and publishes the predicted pulses years "
        "ahead to every ship and habitat.",
  strategy="A National Wonder: research, gold, Great Scientists and lower maintenance in its city. Needs a Pulsar "
           "Timing Station in the city.",
  icon='An open book of tables with a small spinning pulsar and its two beams rising from the page. Ivory, blue and '
       'gold.',
  splash='A quiet hall of tall windows in a habitat, clerks and machines at long desks under a ceiling painted with '
         'pulsars as lighthouses sweeping the dark; a printed almanac lies open in the foreground beside a brass '
         'clock. Ivory, deep blue and gold.')

B(key='HZ_STELLAR_OCCULTATION_NETWORK', kind='REG', name='Stellar Occultation Network',
  tech='TECH_KUIPER_BELT_EXPLORATION',
  eff=[('CommerceChanges', commerce(5, 35)), ('SpecialistCounts', specialists([(SCI, 1)]))],
  flav=[('SCIENCE', 5)],
  summary='+35 research, +5 gold, 1 Scientist slot',
  pedia="When a small body passes in front of a star, the star winks out for a moment, and observers spread across "
        "the path of the shadow can measure the body's size and shape from where and for how long it vanished. On 9 "
        "June 1988 the Kuiper Airborne Observatory watched Pluto pass in front of a star and saw the starlight fade "
        "gradually instead of all at once: proof that Pluto has an atmosphere. In July 2017 a line of small "
        "telescopes in Argentina caught the shadow of the Kuiper belt object that New Horizons was to visit and "
        "showed it to be long and perhaps double, which the flyby of 1 January 2019 confirmed. An orbital network "
        "can place its watchers anywhere along a shadow's path.",
  strategy="Research, a little gold and a Scientist slot: the size and shape of the far small worlds. The Far Planet "
           "Search needs one in its city.",
  icon='A row of small telescopes along a dark band, a star above them blinking out behind a tiny icy body. Black, '
       'white and pale blue.')

B(key='HZ_EARTHS_ATTIC_SURVEY', kind='REG', name="Earth's Attic Survey", tech='TECH_NOVO_PALEONTOLOGY',
  eff=[('CommerceChanges', commerce(0, 30, 15)), ('PropertyManipulators', props([(EDU, 10)]))],
  gp=(GS, 1), flav=[('SCIENCE', 4), ('CULTURE', 3)],
  summary='+30 research, +15 culture, +10 education a turn, Great Scientist points',
  pedia="Large impacts on the young Earth threw rocks into space, and some of them fell on the Moon, which has no "
        "weather or plate tectonics to destroy them. In 2002 John Armstrong and two colleagues argued in the journal "
        "Icarus that the Moon's surface should hold pieces of the early Earth, perhaps with traces of its first "
        "life, and called it Earth's attic. In 2019 a team studying a rock brought back by Apollo 14 reported a "
        "small fragment that had most likely formed on Earth about four billion years ago. Rocks that old are almost "
        "gone from the Earth itself. The survey sends rovers and sifters across the lunar plains to hunt for more "
        "and studies its finds with the methods of Novo Paleontology.",
  strategy="Research, culture, education and a few Great Scientist points from the oldest rocks of the Earth, kept "
           "safe on the Moon.",
  icon='A small grey rock fragment held in tweezers, the cratered Moon behind it and a tiny blue Earth above. Grey, '
       'blue and white.')

B(key='HZ_POSITIONING_BEACONS', kind='REG', name='Heliocentric Positioning Beacons',
  tech='TECH_ASTROGATION_CONSTELLATION', adv='ADVISOR_ECONOMY',
  eff=[('YieldChanges', yields(0, 5)), ('CommerceChanges', commerce(15, 20))],
  flav=[('SCIENCE', 3), ('GOLD', 3), ('PRODUCTION', 2)],
  summary='+20 research, +15 gold, +5 production',
  pedia="Satellite navigation became an everyday tool when the American GPS reached full operation in 1995, and its "
        "signals reach farther than they were designed to: in 2019 NASA's Magnetospheric Multiscale mission took a "
        "position fix from GPS about 187,000 kilometres from the Earth, almost half way to the Moon, and in 2025 a "
        "receiver carried by a commercial lander did so on the Moon itself. Heliocentric positioning extends the "
        "idea to the whole system. Beacons on the habitats, each carrying an atomic clock, broadcast their time and "
        "place, and any ship that hears four of them knows where it is. Freighters and tugs then find their way "
        "without asking the Earth.",
  strategy="Research, gold and a little production: ships and tugs find their way without waiting for the Earth.",
  icon='Four small beacons around a little Sun, each sending rings of signal toward one tiny ship. Cyan, white and '
       'black.')

B(key='HZ_ASTROPHOTONIC_SPECTROGRAPH', kind='REG', name='Astrophotonic Spectrograph', tech='TECH_OPTRONICS',
  eff=[('CommerceChanges', commerce(0, 40)), ('CommerceModifiers', commerce(0, 3))],
  flav=[('SCIENCE', 6)],
  summary='+40 research, +3 percent research',
  pedia="A spectrograph spreads light into its colours, and on a large telescope it is usually an instrument the size "
        "of a room. Astrophotonics shrinks it into fibres and chips. In 2005 Sergio Leon-Saval, Tim Birks, Joss "
        "Bland-Hawthorn and a colleague described the photonic lantern, a tapered bundle of optical fibres that "
        "gathers the blurred light of a star and splits it into single-mode fibres, each as clean as a laboratory "
        "beam. Fibre gratings have since blocked the glow of the upper atmosphere for telescopes on the ground, and "
        "spectrographs have been written onto chips the size of a coin. Optronics lets a habitat fit hundreds of "
        "them behind one telescope, each taking the spectrum of a different star or galaxy.",
  strategy="Research, and a little more research in percent: a spectrograph for every star in the field.",
  icon='A thin glowing optical fibre splitting into a fan of fine threads, each ending in a small rainbow. Rainbow '
       'colours on black.')

B(key='HZ_ORBITING_GUIDE_STAR', kind='REG', name='Orbiting Guide Star', tech='TECH_PHOTONIC_SATELLITES',
  eff=[('CommerceChanges', commerce(0, 40, 5))],
  flav=[('SCIENCE', 5), ('CULTURE', 1)],
  summary='+40 research, +5 culture',
  pedia="Large telescopes on the ground correct the twinkling of the air with adaptive optics, measuring the blur of "
        "a bright guide star and reshaping a mirror hundreds of times a second. Where no bright star is near their "
        "target they make one, shining a laser that lights up sodium atoms about 90 kilometres up. Engineers have "
        "since studied a further step: a satellite carrying a laser or a calibrated lamp, placed so that it shines "
        "into a telescope's view as a brighter and steadier artificial star. NASA's small Landolt mission, planned for "
        "launch in 2029, is to put such a star into orbit to calibrate measurements of the brightness of real ones. A "
        "habitat's guide-star satellites serve its own telescopes and those of every world in sight.",
  strategy="Research and a little culture: sharper sight for every telescope near the habitat.",
  icon='A small satellite shining a single bright point of light down toward a large telescope dome. Gold, white and '
       'navy.')

B(key='HZ_ASTEROID_NEUTRINO_OBSERVATORY', kind='REG', name='Asteroid Neutrino Observatory',
  tech='TECH_SUBTERRANEAN_EXPLORATION',
  eff=[('CommerceChanges', commerce(0, 45)), ('SpecialistCounts', specialists([(SCI, 2)]))],
  flav=[('SCIENCE', 6)],
  summary='+45 research, 2 Scientist slots',
  pedia="Neutrinos pass through almost anything, so they are caught only in huge detectors, and those must be buried "
        "deep to escape the cosmic rays that would swamp them. In the 1960s Raymond Davis caught the first neutrinos "
        "from the Sun in a tank of dry-cleaning fluid 1,478 metres down the Homestake gold mine in South Dakota, and "
        "on 23 February 1987 detectors in a Japanese mine and an American salt mine recorded a burst of neutrinos "
        "from a star exploding in the Large Magellanic Cloud. In space there is no mountain to dig under, but a "
        "small asteroid will serve: a detector hollowed out of its core has rock on every side. Subterranean "
        "Exploration supplies the tunnelling.",
  strategy="Research and two Scientist slots from a detector buried in a captured asteroid.",
  icon='A cut-away asteroid with a glowing spherical detector chamber at its core, lined with small lights. Brown, '
       'gold and black.')

B(key='HZ_OPTICAL_BACKGROUND_PROBE', kind='REG', name='Optical Background Probe',
  tech='TECH_HZ_INTERSTELLAR_PRECURSORS',
  eff=[('CommerceChanges', commerce(0, 40, 10))],
  flav=[('SCIENCE', 5), ('CULTURE', 2)],
  summary='+40 research, +10 culture',
  pedia="Near the Sun the sky is never truly dark: dust between the planets scatters sunlight into a faint glow, the "
        "zodiacal light, which hides the light of the faintest galaxies. Far out it fades. Pioneer 10 made a first "
        "attempt to measure the true darkness of the sky from beyond the asteroid belt, and in 2021 astronomers used "
        "the camera of New Horizons, by then more than 40 times as far from the Sun as the Earth, to measure the "
        "darkest sky yet recorded and so the combined light of all the galaxies there are. The habitat builds small "
        "photometers with long black baffles, sends one out on every probe that leaves the system, and turns their "
        "readings into a measure of everything that has ever shone.",
  strategy="Research and a little culture from the darkest sky within reach.",
  icon='A small probe with a long black baffle tube drifting in deep darkness, faint smudges of galaxies behind it. '
       'Black, grey and faint gold.')

B(key='HZ_MOLECULAR_LINE_OBSERVATORY', kind='REG', name='Molecular Line Observatory', tech='TECH_MOLECULAR_SCANNING',
  eff=[('CommerceChanges', commerce(0, 45))],
  gp=(GS, 2), flav=[('SCIENCE', 6)],
  summary='+45 research, Great Scientist points',
  pedia="Every molecule absorbs and emits light at its own set of wavelengths, a fingerprint that can be read across "
        "light-years. In 1963 radio astronomers found the hydroxyl radical between the stars; ammonia and water "
        "followed in 1968 and 1969, and more than two hundred kinds of molecule are now known in space, from carbon "
        "monoxide to a simple sugar and the football-shaped buckminsterfullerene. Many of their lines fall at "
        "submillimetre and far-infrared wavelengths that the air absorbs, and satellites such as SWAS (1998) and "
        "Herschel (2009) searched there for water and oxygen in the clouds where stars form. A molecular line "
        "observatory scans the sky wavelength by wavelength, as Molecular Scanning reads a sample in a laboratory.",
  strategy="Research and Great Scientist points from the chemistry of the clouds where stars are born.",
  icon='A dark nebula with a bright spectrum strip across it, a few sharp lines marked in the strip. Purple, gold and '
       'black.')

# ------------------------------------------------------------------ Stellar (8 slots)
B(key='HZ_PLANETARY_CLIMATE_WATCH', kind='REG', name='Planetary Climate Watch', tech='TECH_PLANETARY_TERRAFORMING',
  eff=[('CommerceChanges', commerce(15, 45)), ('iHealth', 1)],
  flav=[('SCIENCE', 5), ('GOLD', 2), ('GROWTH', 1)],
  summary='+45 research, +15 gold, +1 health',
  pedia="Terraforming is a climate experiment on a whole planet, and it cannot be steered blind. In 1961 Carl Sagan "
        "suggested in Science that algae seeded in the clouds of Venus might cool it, and in 1991 Christopher McKay, "
        "Owen Toon and James Kasting argued in Nature that Mars could be warmed enough to hold liquid water again. "
        "The watch over Mars has been close for decades: Mars Reconnaissance Orbiter, at Mars since 2006, has "
        "mapped the planet's temperatures, dust and water vapour almost every day. A planetary climate watch does "
        "that for every world being changed, measuring the effect of each mirror and each greenhouse gas so that the "
        "work can be corrected before it goes wrong.",
  strategy="Research, a little gold and health: the instruments that keep terraforming on course. The Bureau of "
           "Planetary Charts needs one in its city.",
  icon='A reddish planet with thin swirling cloud bands and a small satellite above it drawing a temperature curve. '
       'Rust red, white and blue.')

B(key='HZ_GRAVITATIONAL_WAVE_TRIANGLE', kind='REG', name='Gravitational-Wave Triangle',
  tech='TECH_HZ_INTERSTELLAR_LASER_LINKS',
  eff=[('CommerceChanges', commerce(0, 60, 10)), ('SpecialistCounts', specialists([(SCI, 1)]))],
  flav=[('SCIENCE', 6), ('CULTURE', 1)],
  summary='+60 research, +10 culture, 1 Scientist slot',
  pedia="On 14 September 2015 the two LIGO detectors in the United States felt a gravitational wave for the first "
        "time, from two black holes merging more than a billion light-years away; the wave stretched their "
        "four-kilometre arms by far less than the width of a proton. Longer arms hear lower notes, from giant black "
        "holes and perhaps from the early universe. LISA, adopted by the European Space Agency in 2024, is to fly "
        "three spacecraft in a triangle 2.5 million kilometres on a side, joined by laser beams that measure the "
        "distances between them to a few trillionths of a metre. A habitat's triangle uses laser links like those "
        "that reach toward the stars, and stretches its arms wider still.",
  strategy="Research, culture and a Scientist slot from listening to the merging black holes of the universe.",
  icon='Three small spacecraft at the corners of a large triangle of red laser lines, a ripple passing through it. '
       'Red, white and black.')

B(key='HZ_DEEP_FIELD_TELESCOPE', kind='REG', name='Deep Field Telescope', tech='TECH_COSMIC_PERSPECTIVE',
  eff=[('CommerceChanges', commerce(0, 50, 20)), ('iHappiness', 2)],
  flav=[('SCIENCE', 4), ('CULTURE', 3), ('GROWTH', 2)],
  summary='+50 research, +20 culture, +2 happiness',
  pedia="In December 1995 the Hubble Space Telescope spent about ten days staring at a patch of sky in the "
        "constellation Ursa Major so empty that it seemed to hold nothing. The picture, the Hubble Deep Field, showed "
        "about three thousand galaxies, some seen as they were more than ten billion years ago. The Ultra Deep Field "
        "of 2004 found about ten thousand in an even smaller patch, and the first image released from the James Webb "
        "Space Telescope, in July 2022, was another deep field. Such pictures change how people see their place in "
        "the universe as much as they change astronomy. A deep field telescope stares for months, and its pictures "
        "hang in every corridor of the habitat.",
  strategy="Research, culture and happiness: pictures that show a whole people its place in the universe.",
  icon='A small square window of black sky crowded with hundreds of tiny coloured galaxies. Black, gold and blue.')

B(key='HZ_NEARBY_STARS_SURVEY', kind='REG', name='Nearby Stars Survey', tech='TECH_HZ_INTERSTELLAR_DECELERATION',
  eff=[('CommerceChanges', commerce(0, 60)), ('SpecialistCounts', specialists([(SCI, 1)]))],
  flav=[('SCIENCE', 6)],
  summary='+60 research, 1 Scientist slot',
  pedia="A probe that is meant to stop at another star must know exactly where it is going: the star's motion, its "
        "planets, their orbits and the dust around them. The nearest star, Proxima Centauri, is about 4.2 "
        "light-years away, and in August 2016 astronomers announced a planet of at least about the Earth's mass "
        "orbiting it in its habitable zone, found from the faint wobble it gives its star. Most of the stars within "
        "twenty light-years are faint red dwarfs, and many of their planets are still unknown. Interstellar "
        "Deceleration only makes sense with such a survey: one that measures every star near the Sun so closely "
        "that a mission launched today knows what it will brake into centuries from now.",
  strategy="Research and a Scientist slot: the survey every mission to the stars depends on.",
  icon='A small Sun at the centre of a star chart, a few nearby red stars ringed and joined to it by dotted lines. '
       'Red, gold and navy.')

B(key='HZ_COSMIC_SHEAR_SURVEY', kind='REG', name='Cosmic Shear Survey', tech='TECH_HZ_GRAVITATIONAL_LENSING',
  eff=[('CommerceChanges', commerce(0, 65))],
  gp=(GS, 2), flav=[('SCIENCE', 7)],
  summary='+65 research, Great Scientist points',
  pedia="Matter bends light, so the images of distant galaxies are slightly distorted by all the matter, visible and "
        "dark, that their light passes on its way to us. The effect on any one galaxy is tiny, but averaged over "
        "millions it maps the hidden mass of the universe. Four teams first measured this cosmic shear in 2000. The "
        "European Space Agency's Euclid telescope, launched on 1 July 2023, is measuring the shapes of more than a "
        "billion galaxies over about a third of the sky to trace how dark matter and dark energy have shaped the "
        "universe. A cosmic shear survey run from the habitats, with many telescopes and baselines across the "
        "system, goes deeper and wider still.",
  strategy="Research and Great Scientist points from a map of the dark matter of the universe.",
  icon='A field of small galaxies all stretched slightly in the same swirl around an invisible dark centre. Blue, '
       'violet and black.')

B(key='HZ_FAR_PLANET_SEARCH', kind='NW', name='Far Planet Search', tech='TECH_PLANET_SCOUTING',
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_STELLAR_OCCULTATION_NETWORK']))],
  eff=[('CommerceChanges', commerce(0, 100, 30)), ('SpecialistCounts', specialists([(SCI, 2)]))],
  gp=(GS, 3), flav=[('SCIENCE', 7), ('CULTURE', 2)],
  summary='+100 research, +30 culture, 2 Scientist slots, Great Scientist points; needs a Stellar Occultation Network',
  pedia="Planets have been found by searching before. In 1846 Johann Galle found Neptune within about a degree of "
        "where Urbain Le Verrier had calculated it must be from its pull on Uranus. Percival Lowell's search for a "
        "Planet X beyond it led Clyde Tombaugh at Lowell Observatory to Pluto in February 1930, after months of "
        "comparing photographic plates. In 2016 Konstantin Batygin and Michael Brown argued from the clustered orbits "
        "of distant icy bodies that a planet several times as massive as the Earth may circle the Sun far beyond "
        "Neptune; none has yet been seen. The Far Planet Search is one civilization's long, patient hunt through the "
        "outer dark, until every body large enough to matter has been found.",
  strategy="A National Wonder: much research, culture, Scientist slots and Great Scientists. Needs a Stellar "
           "Occultation Network in the city.",
  icon='A magnifying lens over a dark star field, a single faint dot circled inside it. Black, silver and pale blue.',
  splash='A long dim gallery in a far habitat lined with screens of black sky; astronomers compare two images side by '
         'side while, through the window, the Sun is only a bright star. In the centre screen one faint dot has '
         'moved. Black, silver and cold blue.')

B(key='HZ_HABITAT_ARCHAEOLOGY_SURVEY', kind='REG', name='Habitat Archaeology Survey', tech='TECH_ASTROANTHROPOLOGY',
  adv='ADVISOR_CULTURE',
  eff=[('CommerceChanges', commerce(0, 40, 30)),
       ('PropertyManipulators', props([(EDU, 15), ('PROPERTY_TOURISM', 5)]))],
  flav=[('SCIENCE', 4), ('CULTURE', 4)],
  summary='+40 research, +30 culture, +15 education and +5 tourism a turn',
  pedia="Archaeology need not wait for ruins. From 21 January to 21 March 2022 the crew of the International Space "
        "Station photographed six marked squares of its walls once a day, for the International Space Station "
        "Archaeological Project, which called it the first archaeological fieldwork in space. The pictures showed "
        "how the station was really lived in rather than how it had been planned: a workstation meant for "
        "maintenance had become mainly a place to store things, and a bare stretch of wall had become a corner for "
        "washing and grooming. Astroanthropology asks how people live off the Earth. The survey answers it in the "
        "habitat itself, recording day after day how every deck, square and corridor is used, and shows its "
        "findings to residents and visitors alike.",
  strategy="Research, culture, education and visitors: a spacefaring people studying how it really lives.",
  icon='A square of habitat wall marked out with tape at its corners, a few objects floating fixed to it, a camera '
       'frame around it. Ivory, teal and black.')

B(key='HZ_BUREAU_OF_PLANETARY_CHARTS', kind='NW', name='Bureau of Planetary Charts', tech='TECH_PLANET_SCANNING',
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_PLANETARY_CLIMATE_WATCH']))],
  eff=[('CommerceChanges', commerce(40, 90)), ('CommerceModifiers', commerce(0, 5))],
  flav=[('SCIENCE', 7), ('GOLD', 3)],
  summary='+90 research, +40 gold, +5 percent research; needs a Planetary Climate Watch',
  pedia="In 1651 Giovanni Battista Riccioli published a map of the Moon, drawn by Francesco Maria Grimaldi, that "
        "named its craters after astronomers and philosophers; many of those names are still used. The "
        "International Astronomical Union, founded in 1919, settled the names on the Moon in 1935 and now names the "
        "features of every planet and moon, and from 1960 Eugene Shoemaker's astrogeology branch of the United "
        "States Geological Survey drew the first geological maps of another world for the Apollo landings. Orbiters "
        "have since mapped Mercury, Venus, Mars and the Moon in great detail. The Bureau of Planetary Charts turns "
        "the scans of every world, moon and small body into one atlas of the Solar System, kept current as its "
        "worlds are changed.",
  strategy="A National Wonder: much research and gold, and more research in percent. Needs a Planetary Climate Watch "
           "in the city.",
  icon='A rolled chart opening to show a grid map of a cratered moon, a pair of dividers lying across it. Parchment, '
       'brown and blue.',
  splash='A great drafting hall in an orbital habitat, its floor a glowing map of the whole Solar System; cartographers '
         'walk across it while huge globes of the planets turn overhead. Parchment gold, deep blue and white.')


# ====================================================================================== EMIT
def esc(s):
    return s.replace('&', 'and')


def emit_value(out, ind, tag, v):
    t = '\t' * ind
    if isinstance(v, tuple) and v[0] == 'list':
        _, child, vals = v
        out.append('%s<%s>' % (t, tag))
        for x in vals:
            out.append('%s\t<%s>%s</%s>' % (t, child, x, child))
        out.append('%s</%s>' % (t, tag))
    elif isinstance(v, tuple) and v[0] == 'raw':
        out.append('%s<%s>' % (t, tag))
        for ctag, cval in v[1]:
            emit_value(out, ind + 1, ctag, cval)
        out.append('%s</%s>' % (t, tag))
    elif isinstance(v, list):
        out.append('%s<%s>' % (t, tag))
        for ctag, cval in v:
            emit_value(out, ind + 1, ctag, cval)
        out.append('%s</%s>' % (t, tag))
    else:
        out.append('%s<%s>%s</%s>' % (t, tag, v, tag))


def building_xml(e):
    t = 'BUILDING_' + e['key']
    L_ = [('Type', t)]
    if e['kind'] == 'NW':
        L_.append(('iMaxPlayerInstances', 1))
    L_.append(('MapCategoryTypes', [('MapCategoryType', c) for c in ORBITAL]))
    L_ += [('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
           ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'), ('Advisor', e['adv']), ('ArtDefineTag', 'ART_DEF_' + t)]
    if e['kind'] == 'NW':
        L_.append(('MovieDefineTag', 'ART_DEF_MOVIE_' + e['key']))
    L_.append(('fVisibilityPriority', 1))
    L_.append(('PrereqTech', e['tech']))
    L_ += e['gates']
    sizes = {'REG': (1, 1, 1, 1), 'NW': (1, 0, 0, 1)}[e['kind']]
    L_ += [('iCost', cost(e['tech'], e['kind'])), ('iCostSizeModifier', sizes[0]), ('iCostCountModifier', sizes[1]),
           ('iCostMaterialsModifier', sizes[2]), ('iCostComplexityModifier', sizes[3]),
           ('iHurryCostModifier', 10000)]
    L_ += e['eff']
    if e['gp']:
        L_ += [('GreatPeopleUnitType', e['gp'][0]), ('iGreatPeopleRateChange', e['gp'][1])]
    L_.append(('iAsset', {'NW': 10, 'REG': 4}[e['kind']]))
    L_.append(('Flavors', flavors(e['flav'])))
    if e['kind'] == 'NW':
        L_.append(('bNeverCapture', 1))
    else:
        L_.append(('iConquestProb', 66))
    out = ['\t\t<BuildingInfo>']
    for tag, v in L_:
        emit_value(out, 3, tag, v)
    out.append('\t\t</BuildingInfo>')
    return out


def write(path, text):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    io.open(path, 'w', encoding='ascii', newline='\n').write(text)


def text_entries():
    out = []
    for e in SPEC:
        k = 'TXT_KEY_BUILDING_' + e['key']
        out += [(k, e['name']), (k + '_PEDIA', e['pedia']), (k + '_STRATEGY', e['strategy'])]
    return out


def era(e):
    return SLOT_ROWS[e['tech']]['era']


def main():
    for e in SPEC:
        if e['tech'] not in SLOT_ROWS:
            sys.exit('unknown technology %s (%s)' % (e['tech'], e['key']))
    gen = 'Generated by HorizonsDev/staging/BS/_work/gen_bs.py - do not edit by hand.'
    n = dict((k, sum(1 for e in SPEC if e['kind'] == k)) for k in ('REG', 'NW'))
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch BS (round 9 "Firmament", "Instruments"): observing science for orbital cities - '
           '%d ordinary buildings and %d National Wonders. %s -->' % (n['REG'], n['NW'], gen),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">', '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(BS, 'Modules', 'Horizons', 'Horizons_BS_CIV4BuildingInfos.xml'), '\n'.join(xml))

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(BS, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_BS_CIV4GameText.xml'), '\n'.join(txt))

    art = ['id\tkind\tsubject\tbrief']
    for e in SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        art.append('\t'.join((i, 'icon', e['name'], e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; '
                                                                 'no text.')))
        if e['kind'] == 'NW':
            art.append('\t'.join((i, 'splash', e['name'], e['splash'] + ' National Wonder splash; no readable text.')))
    write(os.path.join(BS, 'art_BS.tsv'), '\n'.join(art) + '\n')

    tab = ['# Batch BS - what the generator wrote (table)', '',
           '| Type | name | class | era | technology | cost | effect |', '|---|---|---|---|---|---|---|']
    for e in SPEC:
        tech = e['tech'] + (' (slot moved from %s)' % e['moved'] if e['moved'] else '')
        tab.append('| BUILDING_%s | %s | %s | %s | %s | %d | %s |' % (e['key'], e['name'], e['kind'], era(e), tech,
                                                                   cost(e['tech'], e['kind']), e['summary']))
    write(os.path.join(HERE, 'table_bs.md'), '\n'.join(tab) + '\n')

    print('written: %d buildings (%d REG, %d NW), %d text entries, %d art rows'
          % (len(SPEC), n['REG'], n['NW'], len(text_entries()), len(art) - 1))
    for e in SPEC:
        print('  %-3s %-10s %-36s %-36s %6d  %s' % (e['kind'], era(e), e['key'], e['tech'], cost(e['tech'], e['kind']),
                                                    e['summary'][:70]))


if __name__ == '__main__':
    main()
