# -*- coding: ascii -*-
"""Generator for Horizons batch BQ "Wonders III" (round 9 "Firmament"): 21 World Wonders of the Stellar era for
orbital cities - stellar engines, shells and lanterns, the last great instruments and archives, and the institutions
of a people numbering in the trillions.

    python gen_bq.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_BQ_CIV4BuildingInfos.xml           21 World Wonders
  XML\\GameText\\Modules\\Horizons\\Horizons_BQ_CIV4GameText.xml   name, Civilopedia and Strategy of each
  art_BQ.tsv                                                      an icon and a splash per wonder
  _work\\table_bq.md                                              the table of what was made (for notes_BQ.md)
Costs: the mod's cost table (content\\r8\\cost_levels_r8.tsv, rule_WW) at the technology's cost_col in
content\\r9\\TECH_DEPTH_R9.tsv (ROUND9_GUIDE 5); a megastructure (mega=1.25 or 1.5) costs that factor times rule_WW,
rounded DOWN to a number ending in 55. Edit here and re-run; never hand-edit the generated files. notes_BQ.md is
written by hand.
"""
import csv, io, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
BQ = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(BQ))
R9 = os.path.join(HZ, 'content', 'r9')
DEPTH = os.path.join(R9, 'TECH_DEPTH_R9.tsv')
COSTS = os.path.join(HZ, 'content', 'r8', 'cost_levels_r8.tsv')

ORBITAL = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']
DEEP = ['MAPCATEGORY_SOLAR_SYSTEM']
NEAR = ['MAPCATEGORY_CISLUNAR']


def read_tsv(path):
    with io.open(path, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t', quoting=csv.QUOTE_NONE))


DEPTH_ROWS = dict((r['type'], r) for r in read_tsv(DEPTH))
COST_RULE = {}
for _r in read_tsv(COSTS):
    if not (_r.get('cost_col') or '').strip() or not (_r.get('rule_WW') or '').strip():
        continue
    COST_RULE.setdefault(int(_r['cost_col']), int(_r['rule_WW']))


def rule_ww(tech):
    return COST_RULE[int(DEPTH_ROWS[tech]['cost_col'])]


def building_cost(e):
    base = rule_ww(e['tech'])
    if not e['mega']:
        return base
    top = int(base * e['mega'])
    return top - ((top - 55) % 100)          # largest number ending in 55 not above mega x rule_WW


# ------------------------------------------------------------------ XML value helpers (DS / BS pattern)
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


def terrains(items):
    return ('raw', [('PrereqTerrain', [('TerrainType', t), ('bPrereqTerrain', 1)]) for t in items])


def features(items):
    return ('raw', [('PrereqFeature', [('FeatureType', f), ('bPrereqFeature', 1)]) for f in items])


def popgate(n):
    """one-time gate (CvCity::canConstruct, asked again while queued): more than n citizens"""
    return ('ConstructCondition', [('Greater', [('AttributeType', 'ATTRIBUTE_POPULATION'), ('Constant', n)])])


def specialists(pairs):
    return ('raw', [('SpecialistCount', [('SpecialistType', s), ('iSpecialistCount', n)]) for s, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', p),
                                        ('iAmountPerTurn', n)]) for p, n in pairs])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


INNER = ['TERRAIN_SUN', 'TERRAIN_MERCURY', 'TERRAIN_INNER_SOLAR_SYSTEM']
GIANTS = ['TERRAIN_JUPITER', 'TERRAIN_SATURN', 'TERRAIN_URANUS', 'TERRAIN_NEPTUNE']
FAR_DARK = ['TERRAIN_TRANSNEPTUNIAN_SPACE', 'TERRAIN_KUIPER_BELT_OBJECT']
VENUS = ['TERRAIN_VENUS', 'TERRAIN_VENUS_LOWLANDS', 'TERRAIN_VENUS_HIGHLANDS']
SCI, ENG = 'SPECIALIST_SCIENTIST', 'SPECIALIST_ENGINEER'
GS, GE, GA, GST = 'UNIT_SCIENTIST', 'UNIT_GREAT_ENGINEER', 'UNIT_ARTIST', 'UNIT_GREAT_STATESMAN'
EDU, TOUR, DIS, CRIME = 'PROPERTY_EDUCATION', 'PROPERTY_TOURISM', 'PROPERTY_DISEASE', 'PROPERTY_CRIME'

# ====================================================================================== THE TABLE
# key = Type without BUILDING_; tech = a Stellar technology (TECH_DEPTH_R9.tsv); kind 'build' (a thing a habitat
# builds) or 'inst' (an institution or event of a spacefaring people); real = the pedia tells real history or a real
# proposal (90-160 words) or not (60-110); mega = cost factor over rule_WW for a megastructure (or None);
# cats = MapCategoryTypes; gates = requirement tags; eff = effect tags in the order written; gp = (unit, points);
# sound = ConstructSound
SPEC = []


def B(**k):
    k.setdefault('gates', [])
    k.setdefault('gp', None)
    k.setdefault('mega', None)
    k.setdefault('real', True)
    k.setdefault('cats', ORBITAL)
    SPEC.append(k)


# ------------------------------------------------------------------ cost column 123
B(key='HZ_FIFTEEN_HOUR_WEEK', kind='inst', name='The Fifteen-Hour Week', tech='TECH_GALACTIC_LIFESTYLE',
  adv='ADVISOR_CULTURE', sound='AS2D_BUILD_COLOSSEUM',
  eff=[('iHappiness', 6), ('iHealth', 2), ('CommerceChanges', commerce(0, 0, 60)),
       ('CommercePerPopChanges', commerce(0, 0, 50)), ('PropertyManipulators', props([(TOUR, 20)]))],
  flav=[('CULTURE', 6), ('GROWTH', 5)],
  summary='+6 happiness, +2 health, +60 culture, +0.5 culture per citizen (per-citizen commerce 1 of 2), +20 tourism',
  pedia="In 1930, in the depth of the Depression, the economist John Maynard Keynes published Economic "
        "Possibilities for our Grandchildren in The Nation and Athenaeum. In a hundred years, he predicted, the "
        "problem of making enough would be solved, and people might work three-hour shifts or a fifteen-hour week; "
        "the real task would be to use the new freedom well. On Earth the forecast failed: productivity rose much as "
        "he expected, but working hours did not fall with it. In the habitats of a mature Solar System, where "
        "machines build machines and sunlight is plentiful, the Fifteen-Hour Week became law: a short working week "
        "for every citizen, and halls, studios, gardens and schools for the rest of their time. Its charter hall is "
        "the busiest place in the city on every one of the four days of rest.",
  strategy="Leisure as an institution: a large, steady gain in happiness and culture that grows with the city's "
           "population. Build it early in the Stellar era in a crowded habitat that is short of happiness.",
  icon='A wall clock whose face shows only a small slice of the dial shaded for work and the rest painted as a sunny '
       'garden. Gold, green and white.',
  splash='A great open hall inside a cylinder habitat on a day of rest: families picnic on terraced lawns, musicians '
         'play, children fly kites in the low gravity near the axis, and a huge clock face on the far end cap shows '
         'the short working day as a thin wedge. Warm sunlight from long window strips; green, gold and sky blue.')

# ------------------------------------------------------------------ cost column 124
B(key='HZ_SNOW_LINE_AQUEDUCT', kind='build', name='The Snow Line Aqueduct', tech='TECH_HZ_VOLATILE_IMPORT',
  adv='ADVISOR_GROWTH', sound='AS2D_BUILD_HARBOR',
  eff=[('iHealth', 5), ('iHappiness', 2), ('iGlobalHealth', 1), ('YieldChanges', yields(0, 30)),
       ('CommerceChanges', commerce(80, 0, 20)), ('PropertyManipulators', props([(DIS, -30)]))],
  flav=[('GROWTH', 7), ('GOLD', 3)],
  summary='+5 health, +2 happiness, +1 health in every city, +30 production, +80 gold, +20 culture, -30 disease',
  pedia="Most of the Solar System's water lies beyond the snow line, the distance from the Sun beyond which water "
        "stayed frozen while the planets were forming: in the asteroid belt it ran at about 2.7 times the Earth's "
        "distance, and the belt's inner asteroids are dry rock while its outer ones are icy. Habitats near the Sun "
        "need water for air, for crops and for shielding against radiation, and they lose a little to space every "
        "day. The Aqueduct is the answer Rome once gave its thirst, built across hundreds of millions of kilometres: "
        "a steady procession of ice blocks quarried in the outer belt, wrapped in foil and sent sunward by mass "
        "drivers on slow, cheap orbits, arriving at the inner habitats on schedule, one every hour, for as long as "
        "anyone remembers.",
  strategy="Water for the inner habitats: health here and a little in every city, with gold from the trade in ice. "
           "Build it where health limits growth.",
  icon='A line of small white ice blocks in foil wrappers stretching in a gentle curve from a dark icy asteroid toward '
       'a bright Sun. White, silver and blue.',
  splash='A procession of foil-wrapped ice blocks, each the size of a house, strung out like beads along a faint '
         'curving path from a cold blue-grey asteroid field toward the warm inner system, where a catcher ring beside '
         'a cylinder habitat takes them in. A mass-driver track glints on the asteroid in the foreground. Blue, '
         'silver and gold.')

B(key='HZ_CHAMBER_OF_HULLS', kind='inst', name='The Chamber of Hulls', tech='TECH_HZ_WEIGHTED_REPRESENTATION',
  adv='ADVISOR_CULTURE', sound='AS2D_BUILD_COURTHOUSE',
  eff=[('iHappiness', 3), ('iGlobalHappiness', 1), ('CommerceChanges', commerce(60, 0, 80))],
  gp=(GST, 3), flav=[('CULTURE', 6), ('GOLD', 4)],
  summary='+3 happiness, +1 happiness in every city, +60 gold, +80 culture, 3 Great Statesman points',
  pedia="On 16 July 1787 the Constitutional Convention in Philadelphia settled its bitterest quarrel by five states "
        "to four: one house of the new Congress would count people, the other would give every state an equal "
        "voice. Roger Sherman of Connecticut had proposed it, and it is remembered as the Connecticut Compromise. A "
        "Solar System of habitats faces the same quarrel on a larger scale: a great hull holds a million citizens, a "
        "small one a few thousand, and neither will join a union that ignores it. The Chamber of Hulls is the answer "
        "worked out for them, one chamber weighted by population and one in which every hull speaks as an equal, "
        "with a long bench of clerks who keep count of both.",
  strategy="Representation that every habitat accepts: culture, gold, Great Statesmen and a little happiness in every "
           "city. A good wonder for a large culture city.",
  icon='Two curved rows of seats facing each other, one row large and crowded, one small with equal seats, under a '
       'ring-shaped roof. Bronze, blue and white.',
  splash='A great double debating hall in free fall: on one side a vast curved amphitheatre packed with delegates, on '
         'the other a single ring of identical seats, one for every hull, each marked with a small habitat emblem. '
         'Clerks float between them with glowing tally boards. Bronze, deep blue and ivory.')

# ------------------------------------------------------------------ cost column 125
B(key='HZ_EARTH_SHEPHERDS', kind='build', name='The Earth Shepherds', tech='TECH_HZ_EARTH_RESTORATION',
  adv='ADVISOR_GROWTH', sound='AS2D_BUILD_SPACEWAY', mega=1.25,
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_HABITAT_CONSTELLATION']))],
  eff=[('iGlobalHealth', 2), ('iGlobalHappiness', 1), ('YieldChanges', yields(0, 30)),
       ('CommerceChanges', commerce(0, 40, 120))],
  flav=[('GROWTH', 6), ('CULTURE', 5)],
  summary='+2 health and +1 happiness in every city, +30 production, +40 research, +120 culture; needs a Habitat '
          'Constellation; megastructure (1.25 x rule_WW)',
  pedia="The Sun grows slowly brighter, and within about a billion years it will make the Earth too hot for its "
        "oceans and its life. In 2001 the astronomers Donald Korycansky, Gregory Laughlin and Fred Adams showed in "
        "Astrophysics and Space Science how the Earth could step out of the way. A large asteroid or Kuiper belt "
        "object is steered to pass close by the Earth, giving it a tiny gravitational tug outward; the object then "
        "swings out to Jupiter, takes back the energy it gave, and returns for the next pass. By their reckoning, one "
        "such encounter every 6,000 years or so would keep the Earth's sunlight as it is today for the rest of the "
        "Sun's life. The Earth Shepherds are the crews and machines that keep that appointment: a watch older than "
        "any nation, guiding a stone the size of a small moon past the old home world.",
  strategy="Keeps the home world habitable: health and happiness in every city, with culture and research here. Needs "
           "a Habitat Constellation in the city.",
  icon='A small grey asteroid on a looping dotted path passing close to a blue Earth, an arrow nudging the Earth '
       'outward. Blue, grey and gold.',
  splash='A dark, cratered body the size of a small moon sweeps past the blue Earth at close range, its course traced '
         'as a fine golden arc that loops back out toward a distant Jupiter. Tug craft with bright thrusters ride '
         'alongside it, and a habitat ring in the foreground holds the control halls of the Shepherds. Blue, gold '
         'and black.')

B(key='HZ_POLAR_STATITE', kind='build', name='The Polar Statite', tech='TECH_HZ_STATITES', cats=NEAR,
  adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_OBSERVATORY',
  gates=[('PrereqOrTerrain', terrains(['TERRAIN_CISLUNAR_SPACE', 'TERRAIN_ORBIT']))],
  eff=[('CommerceChanges', commerce(40, 60, 0, 80)), ('CommerceModifiers', commerce(0, 0, 0, 15))],
  flav=[('ESPIONAGE', 6), ('SCIENCE', 4)],
  summary='+40 gold, +60 research, +80 espionage, +15 percent espionage; near-Earth only (cislunar space or orbit in '
          'reach)',
  pedia="Satellites above the Equator see the high latitudes badly, at a slant or not at all. The American "
        "physicist Robert L. Forward proposed a spacecraft that would "
        "not orbit at all: a sail of film so light that the push of sunlight on it balances the pull of gravity, so "
        "that it can hang still high over one of the Earth's poles. He called it a statite, and in February 1993 he "
        "and a co-inventor were granted United States patent 5,183,225 for it. Colin McInnes reached the same idea "
        "independently in his work on solar-sail orbits. The Polar Statite is that relay grown to the size of a "
        "city's sky: a vast mirror-bright sail standing above the pole, carrying the messages of the high north and "
        "watching the Earth, the Moon and every ship that passes between them.",
  strategy="Watches near-Earth space from a fixed post: espionage above all, with research and gold. Only a "
           "near-Earth habitat can build it.",
  icon='A huge square silver sail hanging motionless above the white north pole of the Earth, a thin beam linking it '
       'to the ground. Silver, white and blue.',
  splash='Seen from high above the Arctic, a vast square sail of shining film hangs still over the white polar cap '
         'of the Earth, a small instrument pod at its centre, faint beams of light linking it to towns along the '
         'night side and to a cislunar habitat in the distance. The Sun behind the viewer lights the sail. Silver, '
         'ice white and deep blue.')

B(key='HZ_ASILOMAR_COMPACT', kind='inst', name='The Asilomar Compact', tech='TECH_HZ_REPLICATOR_SAFEGUARDS',
  adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_LABORATORY',
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_REPLICATOR_CONTAINMENT_FACILITY']))],
  eff=[('iHealth', 3), ('YieldChanges', yields(0, 20)), ('CommerceChanges', commerce(0, 100, 0, 60)),
       ('CommerceModifiers', commerce(0, 5)), ('PropertyManipulators', props([(CRIME, -20)]))],
  flav=[('SCIENCE', 6), ('ESPIONAGE', 4)],
  summary='+3 health, +20 production, +100 research, +60 espionage, +5 percent research, -20 crime; needs a '
          'Replicator Containment Facility',
  pedia="In February 1975 about 140 biologists, with some lawyers and physicians, met at the Asilomar conference "
        "grounds on the California coast to decide what to do with a new power: joining the DNA of different "
        "organisms. Called together by Paul Berg and colleagues, they set rules for themselves before any law "
        "required them, matching the "
        "strength of containment to the estimated risk and forbidding some experiments outright. Machines that copy "
        "themselves raised the same question again, on a larger scale. The Asilomar Compact is the treaty and the "
        "inspectorate that answer it across the Solar System: every design that can reproduce must be registered, "
        "made to depend on a supply it cannot find in the wild, and opened to inspection by the officers of any "
        "member habitat.",
  strategy="Science that keeps its own rules: research and espionage, a little health and lower crime. Needs a "
           "Replicator Containment Facility in the city.",
  icon='A sealed glass sphere holding a small gear-like machine, ringed by a band of signatures. Green, glass blue '
       'and steel.',
  splash='A circular council chamber in a habitat, its walls lined with sealed glass cases each holding a small '
         'self-copying machine under inspection; delegates in plain clothes sign a long scroll on a central table '
         'while inspectors in grey look on. Through a window the Pacific-blue curve of the Earth. Steel grey, '
         'glass green and warm wood.')

# ------------------------------------------------------------------ cost column 126
B(key='HZ_ATOMIC_LIBRARY', kind='build', name='The Atomic Library', tech='TECH_ATOMIC_SCALE_ENGINEERING',
  adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_LIBRARY',
  eff=[('CommerceChanges', commerce(0, 120, 80, 20)), ('CommerceModifiers', commerce(0, 0, 10)),
       ('PropertyManipulators', props([(EDU, 40)]))],
  gp=(GS, 2), flav=[('SCIENCE', 6), ('CULTURE', 6)],
  summary='+120 research, +80 culture, +20 espionage, +10 percent culture, +40 education, 2 Great Scientist points',
  pedia="In 1989 Donald Eigler and Erhard Schweizer, physicists at a company laboratory in San Jose, California, "
        "pushed 35 single xenon atoms across a chilled nickel crystal with the tip of a scanning tunnelling "
        "microscope until they spelled out three letters; Nature published the work in 1990. In 2016 a team at Delft "
        "University of Technology stored a kilobyte of data, each bit held by the position of one chlorine atom on "
        "copper, hundreds of times denser than the best hard disks of the day. The Atomic Library is that "
        "craft made permanent and vast: everything written, sung, drawn or measured by the peoples of the Sun, set "
        "atom by atom into cold crystal vaults small enough to copy into every habitat, and kept by librarians who "
        "check each atom against its copies.",
  strategy="The archive of everything: research, culture and education, and Great Scientists. Build it in the city "
           "that leads your research.",
  icon='A small cube of dark crystal with a pattern of tiny bright dots arranged like letters on one face. Black, '
       'silver and cyan.',
  splash='A long, cold vault in free fall lined with racks of fist-sized black crystal blocks, each faintly glittering '
         'with ordered points of light; a librarian in a white suit floats beside a microscope arm that hovers over '
         'one open block, a magnified view of single atoms in neat rows on a screen beside her. Cyan, silver and '
         'black.')

B(key='HZ_LAST_MINE', kind='inst', name='The Last Mine', tech='TECH_CLOSED_ECONOMIES',
  adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_BANK',
  eff=[('iMaintenanceModifier', -10), ('YieldChanges', yields(0, 30)), ('CommerceChanges', commerce(120, 0, 40))],
  flav=[('GOLD', 8), ('PRODUCTION', 3)],
  summary='-10 percent maintenance, +30 production, +120 gold, +40 culture',
  pedia="On 18 December 2015 Kellingley Colliery in North Yorkshire closed, and with it the last deep coal mine in "
        "Britain, the country whose pits had fed the first industrial age. The colliery had produced its first coal "
        "in 1965; at its closure 450 miners lost their jobs. In the closed economy of the habitats almost every atom "
        "is used again and again, and the quarries of the asteroids grow quieter each century, until one day the "
        "last of them shuts. The Last Mine keeps that day: the final shaft is sealed but preserved, its machines "
        "cleaned and left where they stood, and the peoples of the Sun come to see where their cities were dug from "
        "the dark.",
  strategy="Marks the end of mining in a closed economy: gold, lower maintenance and some production. A sound wonder "
           "for any wealthy city.",
  icon='A sealed round hatch in grey rock with a miner\'s lamp hung on it, a small laurel wreath beneath. Grey, amber '
       'and green.',
  splash='Inside a hollowed asteroid, the last mining shaft is closed by a great round hatch; old cutting machines '
         'stand cleaned and still in the gallery, lit by amber lamps, while visitors drift quietly along a railing '
         'and a single miner\'s lamp hangs on the hatch. Grey stone, amber light and deep shadow.')

# ------------------------------------------------------------------ cost column 127
B(key='HZ_SOLAR_POSTAL_UNION', kind='inst', name='The Solar Postal Union', tech='TECH_HZ_INTERPLANETARY_FEDERALISM',
  adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_HARBOR',
  eff=[('iTradeRoutes', 1), ('iHappiness', 2), ('CommerceChanges', commerce(100, 40, 0, 20))],
  flav=[('GOLD', 8), ('CULTURE', 2)],
  summary='+1 trade route, +2 happiness, +100 gold, +40 research, +20 espionage',
  pedia="Before 1874 a letter crossing Europe paid a different charge at almost every border, under a tangle of "
        "treaties between pairs of countries. On 9 October that year 21 countries signed the Treaty of Bern at a "
        "congress called by the German postmaster-general Heinrich von Stephan, and founded the General Postal "
        "Union: one flat rate for a letter anywhere among them, foreign mail treated like domestic, and each country "
        "keeping the postage it collected. In 1878 it took the name Universal Postal Union. The Solar Postal Union "
        "does the same for a system where a letter takes hours at the speed of light and months by ship: one "
        "tariff, one address book for a trillion people, and a mail that never stops moving.",
  strategy="One post for the whole union: gold, an extra trade route and a little happiness. The route pays only in a "
           "city joined to other cities by trajectory routes.",
  icon='A sealed letter with a small Sun stamp, flying along an orbit line between two tiny habitats. Red, cream and '
       'blue.',
  splash='A vast sorting hall at the hub of a habitat: streams of small message capsules and parcels float along '
         'guide rails into docking tubes, each tube marked with a planet or habitat symbol, while postal workers in '
         'red jackets tend the flow. Through a great window a mail ship departs for the outer planets. Red, cream '
         'and deep blue.')

B(key='HZ_CAPITAL_HULL', kind='build', name='The Capital Hull', tech='TECH_COLONY_GOVERNANCE',
  adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_COURTHOUSE',
  gates=[popgate(150)],
  eff=[('iHappiness', 3), ('iMaintenanceModifier', -15), ('CommerceChanges', commerce(80, 0, 60, 40))],
  gp=(GST, 3), flav=[('GOLD', 6), ('CULTURE', 4)],
  summary='+3 happiness, -15 percent maintenance, +80 gold, +60 culture, +40 espionage, 3 Great Statesman points; the '
          'city must have more than 150 citizens while it is built',
  pedia="When the United States chose a seat of government, no single state was trusted to hold it. The Residence "
        "Act, signed by George Washington on 16 July 1790, set aside a federal district of no more than ten miles "
        "square on the Potomac, outside every state and governed by Congress alone, with Philadelphia serving as the "
        "capital while the new one was built. A union of habitats faces the same jealousy. The Capital Hull belongs "
        "to none of them: a habitat raised for the purpose, with its own spin and its own sky, home to the "
        "officials, envoys and families who serve the union, so that no member city can call the government its "
        "guest.",
  strategy="A neutral seat of government: lower maintenance, gold, culture and Great Statesmen. The city must have more "
           "than 150 citizens while it is being built.",
  icon='A white cylinder habitat with a domed government hall on its end cap and a ring of small flags around it. '
       'White, blue and gold.',
  splash='A gleaming white cylinder habitat floats apart from a crowd of other hulls; on its sunward end cap rises a '
         'domed assembly hall ringed by the banners of many habitats, and envoy ships queue at its docks. Inside a '
         'cutaway window, broad avenues and public squares. White, gold and deep blue.')

# ------------------------------------------------------------------ cost column 128
B(key='HZ_GREAT_WHIPPLE_SHIELD', kind='build', name='The Great Whipple Shield', tech='TECH_NANOMORPHIC_TROIDS',
  adv='ADVISOR_GROWTH', sound='AS2D_BUILD_WALLS',
  eff=[('iHealth', 4), ('iHappiness', 2), ('YieldChanges', yields(0, 40)), ('CommerceChanges', commerce(0, 60, 40)),
       ('YieldModifiers', yields(0, 5)), ('PropertyManipulators', props([(DIS, -20)]))],
  flav=[('GROWTH', 6), ('PRODUCTION', 4)],
  summary='+4 health, +2 happiness, +40 production, +5 percent production, +60 research, +40 culture, -20 disease',
  pedia="In 1947 the astronomer Fred Whipple, writing on meteorites and space travel, proposed a way to protect a "
        "spacecraft from tiny, fast particles: a thin outer bumper set some distance in front of the wall. The bumper "
        "does not stop the particle; it shatters it, so that its energy spreads over a cloud of fragments before they "
        "reach the hull. NASA's Stardust probe flew behind such shields, and the International Space Station carries "
        "more than a hundred configurations of them, built to stop debris up to about a centimetre across. The Great "
        "Whipple Shield is that bumper made alive: a cloud of shape-changing machines that hangs around a whole "
        "habitat, thickening where the debris is densest, healing itself after every strike and folding aside for "
        "ships to pass.",
  strategy="A living shield against debris and radiation: health and happiness, with production and research from "
           "the work that no longer stops for repairs. Build it in a large habitat in crowded space.",
  icon='A habitat cylinder inside a thin shimmering shell of tiny silver particles, a small streak of debris bursting '
       'into sparks against the shell. Silver, blue and orange.',
  splash='A great cylinder habitat floats inside a vast, faintly glittering veil of countless tiny machines that '
         'ripple like a flock of birds; where a streak of debris strikes the veil it bursts into a harmless spray of '
         'sparks, and the cloud is already flowing back to close the gap. Silver, steel blue and spark orange.')

# review 2026-11-15: replaces The Thousand-Year Endowment (Millennial Institutions), a repeat of the live Perpetual
# Trust House (round 8, DK) on the same technology, which tells the same story of Franklin's 1789 bequest; same class,
# rule_WW cost at the new technology's cost column, effects of the same size (220 commerce and a 10 percent bonus)
B(key='HZ_HYPERTELESCOPE', kind='build', name='The Hypertelescope', tech='TECH_PLANET_SCOUTING',
  adv='ADVISOR_SCIENCE', sound='AS2D_BUILD_OBSERVATORY',
  eff=[('CommerceChanges', commerce(0, 160, 40, 20)), ('CommerceModifiers', commerce(0, 10))],
  flav=[('SCIENCE', 10)],
  summary='+160 research, +40 culture, +20 espionage, +10 percent research',
  pedia="In 1996 the French astronomer Antoine Labeyrie proposed in Astronomy and Astrophysics a telescope made "
        "mostly of empty space. Many small mirrors would be spread over a bowl tens of kilometres across, and their "
        "beams gathered and squeezed together, a densified pupil in his words, so that the faint light of a planet "
        "beside its star would form a true image instead of a blur of fringes. With mirrors spread over a hundred "
        "kilometres, he argued, such a hypertelescope could show features on an Earth-like planet of a nearby star. "
        "Small versions have been tried on the ground, with mirrors set out across a valley in the southern French "
        "Alps and the camera hung high above them. The Hypertelescope is the full instrument: thousands of mirrors "
        "flying in formation across a hundred kilometres of space, held in place to a fraction of a wavelength, that "
        "show a spacefaring people the faces of the worlds their ships may one day reach.",
  strategy="A window on the planets of other stars: much research, a research bonus, culture and espionage. Build it "
           "in the city that leads your research.",
  icon='A wide shallow bowl of many small round mirrors floating apart in black space, one bright beam meeting at '
       'a point above them. Silver, gold and black.',
  splash='Thousands of small round mirrors hang in a vast, gently curved formation against the stars, each catching '
         'a pinpoint of light; at the focus far above them a small gathering craft glows, and on its screen a tiny '
         'blue-and-white world with clouds and a dark continent can be made out. Silver, gold, deep blue.')

# ------------------------------------------------------------------ cost column 129
B(key='HZ_GREAT_ASSEMBLER', kind='build', name='The Great Assembler', tech='TECH_MOLECULAR_ASSEMBLY',
  adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_FACTORY',
  eff=[('iMaintenanceModifier', -15), ('YieldChanges', yields(0, 80)), ('YieldModifiers', yields(0, 10)),
       ('CommerceChanges', commerce(60)), ('SpecialistCounts', specialists([(ENG, 2)]))],
  flav=[('PRODUCTION', 10)],
  summary='-15 percent maintenance, +80 production, +10 percent production, +60 gold, 2 engineer slots',
  pedia="On 29 December 1959, at a meeting of the American Physical Society at Caltech, Richard Feynman gave a talk "
        "called There's Plenty of Room at the Bottom. Nothing in physics, he argued, forbids building things atom by "
        "atom. He offered two prizes of 1,000 dollars: one for a working electric motor that would fit in a cube a "
        "sixty-fourth of an inch on a side, won by William McLellan in 1960, and one for writing a page 25,000 times "
        "smaller than print, won in 1985 by Tom Newman, a Stanford student who wrote the opening of A Tale of Two "
        "Cities at that scale. The Great Assembler is the end of that road: a factory hall in free fall where "
        "countless molecular assemblers build hulls, engines and instruments from raw feedstock, so that a design "
        "becomes a thing in hours.",
  strategy="Industry at the molecular scale: much production, cheaper upkeep and engineer slots. Build it in your "
           "main industrial habitat.",
  icon='A glowing hexagonal lattice of atoms forming the outline of a gear inside an open frame. Cyan, steel and '
       'orange.',
  splash='A cavernous free-fall factory hall: shimmering clouds of microscopic machines condense into a ship\'s hull '
         'section, an engine bell and a telescope mirror, each growing layer by layer out of glowing feedstock '
         'streams, while engineers watch from a gallery. Steel, cyan glow and warm orange.')

B(key='HZ_TRIBUNAL_OF_THE_COMMONS', kind='inst', name='The Tribunal of the Commons', tech='TECH_HZ_STELLAR_COMMONS',
  adv='ADVISOR_CULTURE', sound='AS2D_BUILD_COURTHOUSE',
  eff=[('iHappiness', 4), ('iGlobalHappiness', 1), ('iMaintenanceModifier', -10),
       ('CommerceChanges', commerce(60, 0, 80, 40)), ('PropertyManipulators', props([(CRIME, -30)]))],
  gp=(GST, 2), flav=[('CULTURE', 6), ('GOLD', 4)],
  summary='+4 happiness, +1 happiness in every city, -10 percent maintenance, +60 gold, +80 culture, +40 espionage, '
          '-30 crime, 2 Great Statesman points',
  pedia="Every Thursday at noon, at the Apostles' Door of Valencia Cathedral, the Water Tribunal of the Plain of "
        "Valencia sits in public to settle quarrels over the irrigation canals of the farmland around the city, as "
        "it has by tradition for a thousand years. Its judges are the syndics of the eight canals; the parties speak "
        "for themselves, without lawyers, in Valencian, and the verdict is given at once and admits no appeal. UNESCO "
        "inscribed it in 2009 among the intangible heritage of humanity. The Tribunal of the Commons judges what the "
        "habitats share: sunlight, orbits, ice and quiet radio sky. It sits in an open hall at a set hour every "
        "week, and any hull may bring its neighbour before it.",
  strategy="Quick, trusted justice over what the habitats share: happiness here and everywhere, culture, lower "
           "maintenance and less crime. A good wonder for a central city.",
  icon='Eight simple chairs in a half circle before a stone arch, a small Sun above the arch. Stone grey, warm brown '
       'and gold.',
  splash='An open hall in a habitat at midday, built like a great stone doorway: eight judges in plain black smocks '
         'sit in a half circle of wooden chairs while two habitat delegates argue before them; behind, through '
         'the open arch, sunlight-mirrors and the hulls of neighbouring habitats fill the sky. Warm stone, black and '
         'gold.')

# ------------------------------------------------------------------ cost column 130
B(key='HZ_PSYCHE_WORKS', kind='build', name='The Psyche Works', tech='TECH_PLANET_CRACKING', cats=DEEP,
  adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_FACTORY', mega=1.25,
  gates=[('PrereqOrFeature', features(['FEATURE_ASTEROIDS'])),
         ('PrereqInCityBuildings', blist(['BUILDING_HZ_HABITAT_BELT']))],
  eff=[('YieldChanges', yields(0, 100)), ('YieldModifiers', yields(0, 10)), ('CommerceChanges', commerce(80)),
       ('SpecialistCounts', specialists([(ENG, 4)]))],
  gp=(GE, 3), flav=[('PRODUCTION', 10)],
  summary='+100 production, +10 percent production, +80 gold, 4 engineer slots, 3 Great Engineer points; deep space, '
          'an asteroid field in reach and a Habitat Belt; megastructure (1.25 x rule_WW)',
  pedia="16 Psyche, found by Annibale de Gasparis at Naples on 17 March 1852, is one of the largest bodies of the "
        "asteroid belt, about 222 kilometres across, and one of the strangest: much of it appears to be metal. It "
        "was long taken for the bare iron core of a small planet whose rocky mantle had been blasted away; later "
        "observations suggest a mix of metal and rock. NASA's Psyche probe, launched on 13 October 2023, is due to "
        "reach it in 2029. The Psyche Works takes the little world apart: mirror furnaces and electromagnetic "
        "cutters slice it, and mass drivers send its iron and nickel sunward and outward, "
        "the raw frames of a thousand habitats.",
  strategy="The great foundry of the belt: a large production bonus, engineer slots and Great Engineers. Needs a "
           "deep-space city with an asteroid field in reach and a Habitat Belt.",
  icon='A dull metallic potato-shaped asteroid with a bright glowing cut across it and a mirror beam focused on the '
       'cut. Steel grey, orange and black.',
  splash='The metal asteroid Psyche, a lumpy grey-silver body, is being cut into slabs: great curved mirrors focus '
         'white sunlight onto glowing orange seams, and a long mass-driver track flings ingots away toward a distant '
         'cylinder habitat. Smaller asteroids scattered in the dark. Steel, molten orange and black.')

# ------------------------------------------------------------------ cost column 131
B(key='HZ_FOLDED_CITY', kind='build', name='The Folded City', tech='TECH_ADAPTIVE_ARCHITECTURE',
  adv='ADVISOR_CULTURE', sound='AS2D_BUILD_SPACEWAY', gates=[popgate(120)],
  eff=[('iHappiness', 3), ('YieldChanges', yields(0, 40)), ('CommerceChanges', commerce(60, 40, 120)),
       ('CommerceModifiers', commerce(0, 0, 10)), ('PropertyManipulators', props([(TOUR, 40)]))],
  gp=(GE, 2), flav=[('CULTURE', 7), ('PRODUCTION', 4)],
  summary='+3 happiness, +40 production, +60 gold, +40 research, +120 culture, +10 percent culture, +40 tourism, 2 '
          'Great Engineer points; the city must have more than 120 citizens while it is built',
  pedia="The Japanese astrophysicist Koryo Miura devised a way of folding a flat sheet into a pattern of "
        "parallelograms that opens in a single motion when its opposite corners are pulled, and closes again just as "
        "easily. Japan's Space Flyer Unit, launched in March 1995 and brought home by a Space Shuttle crew in "
        "January 1996, unfolded a test array folded that way, and large solar panels for Japanese satellites have "
        "been packed in the Miura fold. The Folded City is that idea "
        "at the scale of a habitat: districts of thin, strong panels that open into squares and halls for a festival, "
        "close into quiet streets at night, and unfold whole new quarters when the city grows, so that its plan is "
        "never fixed and its people rebuild it every season.",
  strategy="A city that reshapes itself: culture above all, with tourism, gold and Great Engineers. The city must "
           "have more than 120 citizens while it is being built.",
  icon='A sheet folded into a zigzag pattern of parallelograms, half opened, with tiny lit windows on its faces. '
       'White, pale gold and blue.',
  splash='Inside a vast habitat, whole city districts made of huge folded panels are opening like paper fans: a '
         'quiet street of closed folds on one side, a sunlit square with crowds and stalls blooming open on the '
         'other, the zigzag creases glowing with lights. White, pale gold and sky blue.')

# ------------------------------------------------------------------ cost column 132
B(key='HZ_CAPLAN_THRUSTER', kind='build', name='Caplan Thruster', tech='TECH_STAR_LIFTING', cats=DEEP,
  adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_SPACEWAY', mega=1.25,
  gates=[('PrereqOrTerrain', terrains(INNER)), ('PrereqInCityBuildings', blist(['BUILDING_DEEP_SPACE_SUN_SCOOP']))],
  eff=[('YieldChanges', yields(0, 80)), ('CommerceChanges', commerce(80, 80)), ('CommerceModifiers', commerce(0, 10))],
  gp=(GE, 2), flav=[('PRODUCTION', 6), ('SCIENCE', 5)],
  summary='+80 production, +80 gold, +80 research, +10 percent research, 2 Great Engineer points; deep space near the '
          'Sun and a Deep Space Sun Scoop; megastructure (1.25 x rule_WW)',
  pedia="In 2019 the astrophysicist Matthew Caplan, then at Illinois State University, published in Acta "
        "Astronautica a design for a faster stellar engine. Mirrors hovering near the Sun focus sunlight onto patches "
        "of its surface and heat them until they boil off streams of solar wind. A great machine poised near the Sun "
        "gathers the gas with magnetic fields, burns part of it in fusion and fires it away as a fast jet, and uses "
        "the rest to hold its station against the Sun's pull, so that star and engine travel together. By "
        "Caplan's rough estimate the Sun could gain about 200 kilometres per second in five million years, quick "
        "enough to dodge a star that wanders too close. The thruster is the first engine to treat a star as a "
        "vehicle, and its by-products, lifted hydrogen and helium, feed the industry of the inner system.",
  strategy="A star engine fed by star lifting: production, gold and research. Needs a deep-space city near the Sun "
           "with a Deep Space Sun Scoop.",
  icon='A bright yellow Sun with a small dark machine beside it, a thin blue jet shooting away from the machine and a '
       'faint stream of gas rising from the Sun into it. Yellow, blue and black.',
  splash='Close to the blazing surface of the Sun, a colossal ring-shaped machine hangs in space, drawing glowing '
         'streams of plasma up from bright spots on the Sun beneath mirror beams; from its far side a narrow, intense '
         'blue-white jet stretches away into the dark. Tiny habitats glint in the distance for scale. Yellow, white '
         'and electric blue.')

B(key='HZ_VENUS_SPIN_WORKS', kind='build', name='The Venus Spin Works', tech='TECH_PLANET_ENGINEERING', cats=DEEP,
  adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_SPACEWAY', mega=1.25,
  gates=[('PrereqOrTerrain', terrains(VENUS))],
  eff=[('YieldChanges', yields(0, 60)), ('CommerceChanges', commerce(60, 40, 80))],
  gp=(GE, 2), flav=[('PRODUCTION', 6), ('CULTURE', 4)],
  summary='+60 production, +60 gold, +40 research, +80 culture, 2 Great Engineer points; deep space with Venus in '
          'reach; megastructure (1.25 x rule_WW)',
  pedia="Venus turns once in 243 days, backwards, so that a single day there lasts for months of searing light and "
        "months of darkness. Earlier proposals had been to spin it faster by striking the planet off-centre, again "
        "and again, with ice moons and asteroids. In 1993 the British engineer Paul Birch, who had already proposed "
        "cooling Venus behind a great sunshade, weighed that plan in How to Spin a Planet, in the Journal of the "
        "British Interplanetary Society, and found it wanting: it would not easily bring the day down to 24 hours, "
        "it would use up a great many asteroids and far more ice than the planet's future oceans need, and it could "
        "strip away much of the atmosphere. The Venus Spin Works takes the patient road instead: mass drivers in "
        "orbit fire endless streams of small pellets that graze the planet near its equator, each adding a "
        "little spin, year after year, for centuries.",
  strategy="A planet-scale engineering works beside Venus: production, culture, gold and Great Engineers. Needs a "
           "deep-space city with Venus in reach.",
  icon='The pale yellow globe of Venus with a curved arrow around it and a thin bright stream of pellets grazing '
       'its edge. Yellow, white and blue.',
  splash='Long mass-driver tracks in orbit around the cloud-wrapped yellow globe of Venus fire thin glowing streams '
         'of pellets that skim the edge of the clouds near the equator, leaving faint bright streaks; a control '
         'station with radiator wings watches from the foreground. Pale yellow, white and deep blue.')

# ------------------------------------------------------------------ cost column 133
B(key='HZ_SUPRAMUNDANE_SHELL', kind='build', name='The Supramundane Shell', tech='TECH_ARTIFICIAL_PLANETS', cats=DEEP,
  adv='ADVISOR_GROWTH', sound='AS2D_BUILD_SPACEWAY', mega=1.5,
  gates=[('PrereqOrTerrain', terrains(GIANTS)), ('PrereqInCityBuildings', blist(['BUILDING_HZ_HABITAT_BELT'])),
         popgate(200)],
  eff=[('iHappiness', 5), ('iHealth', 5), ('YieldChanges', yields(0, 40)), ('CommerceChanges', commerce(60, 0, 80)),
       ('CommercePerPopChanges', commerce(50))],
  flav=[('GROWTH', 8), ('GOLD', 5)],
  summary='+5 happiness, +5 health, +40 production, +60 gold, +80 culture, +0.5 gold per citizen (per-citizen '
          'commerce 2 of 2); a giant planet in reach, a Habitat Belt and more than 200 citizens while it is built; '
          'megastructure (1.5 x rule_WW)',
  pedia="Paul Birch, the British engineer who had worked out the orbital ring, carried the idea much further in "
        "Supramundane Planets, published in the Journal of the British Interplanetary Society in 1991. An orbital ring "
        "is a stream of mass moving faster than orbital speed inside a magnetic channel; the stream presses outward "
        "and can carry a load that stands still above a planet. Enough of them, crossing at many angles, can hold up "
        "a whole shell, to be spread with soil, air and seas and lit by mirrors. Simple arithmetic shows the scale: "
        "over Jupiter, at the height where its pull matches the Earth's, such a shell would have some three hundred "
        "times the surface of the Earth. The "

        "Supramundane Shell begins that work: a first continent of land hung on mass streams above the clouds of a "
        "giant.",
  strategy="Land hung over a giant planet: happiness, health and gold that grows with the population. Needs a "
           "deep-space city with a giant planet in reach, a Habitat Belt and more than 200 citizens while it is "
           "being built.",
  icon='A banded giant planet with a thin bright arc of green-and-blue land suspended above part of its clouds. '
       'Orange, green and blue.',
  splash='Above the banded clouds of a giant planet, a vast curved shell of land arcs across the sky, its upper '
         'surface green with forests and blue with lakes, held up by glowing lines of mass streams; mirrors hang '
         'above it bringing sunlight, and the giant\'s storms swirl far below. Orange, green and luminous blue.')

# ------------------------------------------------------------------ cost column 134
B(key='HZ_KUIPER_LANTERN', kind='build', name='The Kuiper Lantern', tech='TECH_ARTIFICIAL_STARS', cats=DEEP,
  adv='ADVISOR_GROWTH', sound='AS2D_BUILD_SPACEWAY', mega=1.25, real=True,
  gates=[('PrereqOrTerrain', terrains(FAR_DARK))],
  eff=[('iHappiness', 4), ('iHealth', 4), ('YieldChanges', yields(0, 60)), ('CommerceChanges', commerce(60, 0, 60))],
  flav=[('GROWTH', 6), ('PRODUCTION', 4)],
  summary='+4 happiness, +4 health, +60 production, +60 gold, +60 culture; deep space with the far dark '
          '(trans-Neptunian space or a Kuiper belt object) in reach; megastructure (1.25 x rule_WW)',
  pedia="Beyond Neptune the Sun is only a bright star: at forty times the Earth's distance it gives one "
        "sixteen-hundredth of the light the Earth receives, and mirrors that gathered enough of it would be wider "
        "than the habitats they serve. The Lantern makes its own daylight. On 5 December 2022 the National Ignition "
        "Facility in California made the first controlled fusion reaction that released more energy than its lasers "
        "put in, 3.15 megajoules from 2.05. The Lantern is that shot's far descendant: a fusion furnace burning the "
        "deuterium of the icy bodies at the hub of a cluster of habitats, so that the people of the Kuiper belt "
        "watch a small sun of their own rise every morning.",
  strategy="Light and warmth for the far dark: happiness, health, production and culture. Needs a deep-space city "
           "beyond Neptune or beside a Kuiper belt object.",
  icon='A small glowing white-gold sphere hanging among a ring of dark habitats in black space. White, gold and deep '
       'blue.',
  splash='Far beyond Neptune, a small brilliant artificial sun hangs at the centre of a cluster of cylinder habitats '
         'and icy bodies, its warm light falling across their windows and frost-covered hulls; the real Sun is only '
         'a bright star in the background. White-gold, deep blue and black.')

# ------------------------------------------------------------------ cost column 135
B(key='HZ_SHKADOV_THRUSTER', kind='build', name='Shkadov Thruster', tech='TECH_STELLAR_ENGINE', cats=DEEP,
  adv='ADVISOR_ECONOMY', sound='AS2D_BUILD_SPACEWAY', mega=1.5,
  gates=[('PrereqOrTerrain', terrains(INNER)), ('PrereqInCityBuildings', blist(['BUILDING_HZ_SUNWARD_HABITAT_SHELL'])),
         popgate(250)],
  eff=[('iGlobalHappiness', 1), ('YieldChanges', yields(0, 100)), ('YieldModifiers', yields(0, 15)),
       ('CommerceChanges', commerce(0, 100, 80))],
  gp=(GE, 3), flav=[('PRODUCTION', 8), ('SCIENCE', 4)],
  summary='+1 happiness in every city, +100 production, +15 percent production, +100 research, +80 culture, 3 Great '
          'Engineer points; deep space near the Sun, a Sunward Habitat Shell and more than 250 citizens while it is '
          'built; megastructure (1.5 x rule_WW)',
  pedia="In 1987, at the 38th Congress of the International Astronautical Federation in Brighton, the Soviet "
        "scientist Leonid Shkadov described a way to move a star. A vast curved mirror hangs on one side of the Sun, "
        "held up by the push of the sunlight it reflects, which balances the Sun's pull on it. The light it reflects "
        "falls back onto the Sun instead of escaping, so the Sun shines a little more strongly away from the mirror "
        "than toward it, and that imbalance pushes the Sun toward the mirror, which keeps its distance as the Sun "
        "moves. It is gentle: reflecting half the Sun's light, the Sun would gain about "
        "20 metres per second in a million years and 20 kilometres per second in a billion, enough to steer the "
        "Solar System through the Galaxy. Viorel Badescu and Richard Cathcart later called it a Class A stellar "
        "engine. It is a civilization's patience made visible.",
  strategy="The last work of a people that husbands its star: great production, research and culture, and a little "
           "happiness everywhere. Needs a deep-space city near the Sun with a Sunward Habitat Shell and more than 250 "
           "citizens while it is being built.",
  icon='A giant curved mirror like a half-shell beside a bright yellow Sun, a small arrow showing the Sun drifting toward '
       'the mirror\'s side. Gold, silver and black.',
  splash='An immense curved mirror, a shining half-shell many times wider than the Sun\'s disc, hangs beside the '
         'blazing Sun, reflecting part of its light back onto it; tiny habitats and control stations float along its '
         'rim, and far behind, the stars of the Galaxy lie in a faint band. Gold, silver and deep black.')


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
    L_ = [('Type', t), ('iMaxGlobalInstances', 1),
          ('MapCategoryTypes', [('MapCategoryType', c) for c in e['cats']]),
          ('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
          ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'), ('Advisor', e['adv']), ('ArtDefineTag', 'ART_DEF_' + t),
          ('MovieDefineTag', 'ART_DEF_MOVIE_' + e['key']), ('fVisibilityPriority', 1), ('PrereqTech', e['tech'])]
    L_ += e['gates']
    L_ += [('iCost', building_cost(e)), ('iCostSizeModifier', 2), ('iCostCountModifier', 0),
           ('iCostMaterialsModifier', 1), ('iCostComplexityModifier', 3), ('iHurryCostModifier', 10000)]
    L_ += e['eff']
    if e['gp']:
        L_ += [('GreatPeopleUnitType', e['gp'][0]), ('iGreatPeopleRateChange', e['gp'][1])]
    L_ += [('iAsset', 20), ('ConstructSound', e['sound']), ('Flavors', flavors(e['flav'])), ('iConquestProb', 100),
           ('bNukeImmune', 1)]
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


def cost_col(e):
    return int(DEPTH_ROWS[e['tech']]['cost_col'])


def main():
    for e in SPEC:
        if e['tech'] not in DEPTH_ROWS or DEPTH_ROWS[e['tech']]['era'] != 'Stellar':
            sys.exit('not a Stellar technology of TECH_DEPTH_R9: %s (%s)' % (e['tech'], e['key']))
        for s in (e['name'], e['pedia'], e['strategy'], e['icon'], e['splash'], e['summary']):
            bad = [ch for ch in s if ord(ch) > 126 or ch in '%<>&']
            if bad:
                sys.exit('bad characters %r in %s' % (bad, e['key']))
    gen = 'Generated by HorizonsDev/staging/BQ/_work/gen_bq.py - do not edit by hand.'
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch BQ (round 9 "Firmament", "Wonders III"): %d World Wonders of the Stellar era '
           'for orbital cities. %s -->' % (len(SPEC), gen),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">', '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(BQ, 'Modules', 'Horizons', 'Horizons_BQ_CIV4BuildingInfos.xml'), '\n'.join(xml))

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(BQ, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_BQ_CIV4GameText.xml'), '\n'.join(txt))

    art = ['id\tkind\tsubject\tbrief']
    for e in SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        art.append('\t'.join((i, 'icon', e['name'], e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; '
                                                                 'no text.')))
        art.append('\t'.join((i, 'splash', e['name'], e['splash'] + ' World Wonder splash; no readable text.')))
    write(os.path.join(BQ, 'art_BQ.tsv'), '\n'.join(art) + '\n')

    tab = ['# Batch BQ - what the generator wrote (table)', '',
           '| Type | name | kind | technology | cost col | cost | categories | effect |',
           '|---|---|---|---|---|---|---|---|']
    for e in sorted(SPEC, key=cost_col):
        tab.append('| BUILDING_%s | %s | %s | %s | %d | %d | %s | %s |' % (
            e['key'], e['name'], e['kind'], e['tech'], cost_col(e), building_cost(e),
            '+'.join(c.replace('MAPCATEGORY_', '') for c in e['cats']), e['summary']))
    write(os.path.join(HERE, 'table_bq.md'), '\n'.join(tab) + '\n')

    nb = sum(1 for e in SPEC if e['kind'] == 'build')
    print('written: %d World Wonders (%d built things, %d institutions), %d text entries, %d art rows'
          % (len(SPEC), nb, len(SPEC) - nb, len(text_entries()), len(art) - 1))
    for e in sorted(SPEC, key=cost_col):
        print('  %3d %-28s %-34s %6d  %3d words  %s' % (cost_col(e), e['key'], e['tech'], building_cost(e),
                                                        len(e['pedia'].split()), e['summary'][:60]))


if __name__ == '__main__':
    main()
