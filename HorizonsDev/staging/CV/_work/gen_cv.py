# -*- coding: ascii -*-
"""Generator for Horizons batch CV (round 8 "Crescendo"): the thread "the Wing" - flight.

    python gen_cv.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_CV_CIV4BuildingInfos.xml     9 ordinary buildings, 4 World Wonders, 1 National Wonder
  XML\\GameText\\Modules\\Horizons\\Horizons_CV_CIV4GameText.xml   buildings + the four texts of the 7 technologies
  techs_CV.tsv, art_CV.tsv, rehome_CV.tsv, gp_names_CV.tsv, hints_CV.json
Edit here and re-run; never hand-edit the generated files. notes_CV.md is written by hand.
"""
import io, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CV = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(CV))
PLAN = os.path.join(HZ, 'content', 'r8', 'TECH_PLAN_R8.tsv')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
MULT = {'REG': 1, 'NW': 2, 'WW': 6}

# switches (ROUND8_GUIDE 4.3): the tradition promotion comes from batch NT
USE_TRADITION = True

EARTH = ['MAPCATEGORY_EARTH']
CIS = ['MAPCATEGORY_CISLUNAR']
ORB = ['MAPCATEGORY_CISLUNAR', 'MAPCATEGORY_SOLAR_SYSTEM']


def plan_rows():
    rows = {}
    lines = io.open(PLAN, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    for ln in lines[1:]:
        if not ln.strip():
            continue
        d = dict(zip(head, ln.split('\t')))
        if d.get('thread') == 'CV':
            rows[d['type']] = d
    return rows


PLAN_CV = plan_rows()


def cost(tech, kind):
    """The mod's cost table at the technology's cost_col (TECH_PLAN_R8.tsv), x1 / x2 / x6."""
    return COST_BASE[int(PLAN_CV[tech]['cost_col'])] * MULT[kind]


# ------------------------------------------------------------------ XML value helpers (TK pattern)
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


def gbec(pairs):
    return ('raw', [('BuildingExtraCommerce', [('BuildingType', b), ('CommerceChanges', commerce(*c))]) for b, c in pairs])


def bhappy(pairs):
    return ('raw', [('BuildingHappinessChange', [('BuildingType', b), ('iHappinessChange', h)]) for b, h in pairs])


def amount(pairs):
    return ('raw', [('PrereqBuilding', [('BuildingType', b), ('iNumBuildingNeeded', n)]) for b, n in pairs])


def specialists(pairs):
    return ('raw', [('SpecialistCount', [('SpecialistType', s), ('iSpecialistCount', n)]) for s, n in pairs])


def domain_xp(pairs):
    return ('raw', [('DomainFreeExperience', [('DomainType', d), ('iExperience', n)]) for d, n in pairs])


def domain_prod(pairs):
    return ('raw', [('DomainProductionModifier', [('DomainType', d), ('iProductionModifier', n)]) for d, n in pairs])


def unit_prod(units, n):
    return ('raw', [('UnitProductionModifier', [('UnitType', u), ('iProductionModifier', n)]) for u in units])


def heal(pairs):
    return ('raw', [('HealUnitCombatType', [('UnitCombatType', u), ('iHeal', n)]) for u, n in pairs])


def bonuses(items):
    return ('raw', [('Bonus', b) for b in items])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def culture_doubling(n):
    return [('CommerceChangeDoubleTimes', commerce(0, 0, 1000))] if n else []


KI, AE, AL, ATC, RL, ISA, CO = ('TECH_HZ_KITES', 'TECH_HZ_AERODYNAMICS', 'TECH_HZ_AIRLINES', 'TECH_HZ_AIR_TRAFFIC_CONTROL',
                                'TECH_HZ_REUSABLE_LAUNCHERS', 'TECH_HZ_IN_SPACE_ASSEMBLY', 'TECH_HZ_CYCLER_ORBITS')
# every live airfield of the Earth; the Airport is replaced by the Commercial Airport and the Airfield and the
# Military Airbase by the Aerospace Complex, so a list of all of them never locks a city out
AIRFIELDS = ['BUILDING_AIRPORT', 'BUILDING_COMMERCIAL_AIRPORT', 'BUILDING_AIRFIELD', 'BUILDING_MILITARY_AIRBASE',
             'BUILDING_AEROSPACE_COMPLEX']
# space-going units an Earth city can build (all carry MAPCATEGORY_EARTH in P2K_CIV4UnitInfos.xml)
LAUNCHED = ['UNIT_SATELLITE', 'UNIT_SPACE_SHUTTLE', 'UNIT_PLANET_PROBE', 'UNIT_HEAVY_ROCKET', 'UNIT_SOLARSAIL_WORKER',
            'UNIT_CISLUNARSETTLER', 'UNIT_LUNARSETTLER', 'UNIT_PLANETARYSETTLER']

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[KI] = (
    'ADVISOR_CULTURE', 'FLAVOR_CULTURE:4;FLAVOR_SCIENCE:3;FLAVOR_GROWTH:1', '',
    'Mozi, chapter 49 ("Lu Wen"), paragraph 21: Gongshu Zi\'s bird of bamboo and wood; English after W. P. Mei\'s '
    'translation as given by the Chinese Text Project and Wikipedia "Lu Ban" (editorial "[in the air]" left out)',
    "A kite is the oldest heavier-than-air craft: a light frame covered with a sail and held on a line, so that the "
    "wind lifts it. Chinese tradition credits the first kites to the philosopher Mozi and the craftsman Lu Ban in the "
    "fifth century BC, and the book of Mozi tells of a bird of bamboo and wood that stayed aloft for three days. After "
    "paper was invented under the Han dynasty, paper kites became popular. By 549 a kite carried a call for rescue out of a besieged city, and under the Tang "
    "dynasty kites were given whistles and flutes that sang in the wind. Kites spread across Asia and the Pacific as "
    "far as New Zealand. Europe heard of them from Marco Polo at the end of the thirteenth century, and sailors "
    "brought kites home from Japan and the Malay lands. In July 1749 Alexander Wilson and Thomas Melvill lifted "
    "thermometers on kites near Glasgow, the first use of kites to study the air, and in 1752 Benjamin Franklin "
    "published his kite experiment showing that lightning is electricity. Measuring the upper air led on to Weather "
    "Forecasting.",
    '"Gongshuzi constructed a bird from bamboo and wood and when it was completed he flew it. It stayed up for three '
    'days." - Mozi',
    "Kites brings the Kite Maker's Workshop, a little happiness and culture wherever paper, silk or cloth is at hand, "
    "and leads on to Weather Forecasting.",
    'A diamond-shaped kite of red paper on a cross of split bamboo, its long ribbon tail curling in the wind and a '
    'taut line running down out of the picture. Red, bamboo yellow and sky blue.')
TECHS[AE] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:6;FLAVOR_PRODUCTION:3;FLAVOR_MILITARY:2', '',
    'George Cayley, "On Aerial Navigation", part 1, Nicholson\'s Journal of Natural Philosophy, Chemistry and the Arts '
    '24 (November 1809), pp. 164-174 (transcription at invention.psychology.msstate.edu/i/Cayley/CayleyP1.html)',
    "Aerodynamics is the science of how air pushes on a body that moves through it. In 1799 the Yorkshire baronet "
    "George Cayley set out the idea of the modern aeroplane: a fixed wing for lift, a separate engine for propulsion "
    "and a tail for control. He measured the forces on wings with a whirling arm and published his findings in On "
    "Aerial Navigation (1809-1810), and in 1853 a glider of his carried a man, perhaps his coachman, across Brompton "
    "Dale. The Aeronautical Society of Great Britain was founded in London in 1866, and in 1871 Francis Wenham and "
    "John Browning built the first enclosed wind tunnel, which showed that long, narrow wings lift better than short, "
    "stubby ones of the same area. Otto Lilienthal made more than two thousand glider flights from 1891 to 1896, and "
    "in 1901 the Wright brothers built a wind tunnel of their own to test wing shapes for their Flyer. With wings "
    "that could be calculated and tested, powered Flight needed only a light enough engine.",
    '"The whole problem is confined within these limits, viz. to make a surface support a given weight by the '
    'application of power to the resistance of air." - George Cayley',
    "Aerodynamics brings the Wind Tunnel and the Gliding Club and the race for Lilienthal's Flying Hill, and it leads "
    "to Flight.",
    'A cross-section of a curved wing in a stream of thin white flow lines that bend over and under it, a small '
    'upward arrow above. Steel blue, white and a touch of red.')
TECHS[AL] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:6;FLAVOR_GROWTH:3;FLAVOR_CULTURE:2', 'iGlobalForeignTradeModifier:10',
    'Convention on International Civil Aviation, signed at Chicago on 7 December 1944, Preamble, first clause '
    '(Wikisource, "Convention on International Civil Aviation"; "WHEREAS" left out)',
    "An airline sells seats and cargo space on aircraft that fly to a published timetable. The first was DELAG, "
    "founded in Germany in November 1909, which from June 1910 carried passengers in Zeppelin airships. Mail paid "
    "for the aeroplane lines: on 18 February 1911 Henri Pequet flew about 6,500 letters from Allahabad to Naini in "
    "India in the first official airmail flight, and from 1918 the United States Post Office flew its own mail "
    "between Washington and New York while the Latecoere line carried letters from Toulouse to Barcelona. On 25 "
    "August 1919 Aircraft Transport and Travel opened the first daily international service, between London and "
    "Paris, and KLM, which first flew in 1920, is the oldest airline still flying under its own name. Governments "
    "merged small carriers into national airlines such as Imperial Airways (1924), and in 1931 airmail still brought "
    "in about 85 percent of the revenue of American domestic airlines. The Chicago Convention of 1944 set the rules "
    "of international flying. Airlines put distant places a few hours away and opened the age of World Heritage "
    "travel, and their crowded skies called for Air Traffic Control.",
    '"...the future development of international civil aviation can greatly help to create and preserve friendship '
    'and understanding among the nations and peoples of the world..." - Chicago Convention, 1944',
    "Airlines makes trade with foreign partners more profitable, brings the Air Mail Service and the race for "
    "Croydon Airport, and leads to Air Traffic Control.",
    'A twin-engined propeller airliner seen from the front-left in a clean silver livery, a mail sack with a red '
    'stripe hanging from its open cargo door. Silver, navy and red.')
TECHS[ATC] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:4;FLAVOR_SCIENCE:4;FLAVOR_MILITARY:3', '',
    'Federal Aviation Act of 1958 (Public Law 85-726, signed 23 August 1958), long title (Wikipedia, "Federal '
    'Aviation Act of 1958")',
    "Air traffic control keeps aircraft apart in the sky and on the ground. It began at Croydon, the airport of "
    "London, where an aerodrome control tower with windows on all four sides was commissioned in February 1920, and "
    "where in 1923 the radio officer Frederick Mockford introduced Mayday, from the French m'aider, as the call of "
    "distress. In 1929 Archie League, the first American controller, stood on the field at St. Louis with a "
    "checkered flag for go and a red one for hold; the first American airport tower opened at Cleveland in 1930 and "
    "the first center to control airliners on the routes between airports at Newark in 1935. Radar came to approach "
    "control in the 1950s. On 30 June 1956 two airliners collided over the Grand Canyon in uncontrolled airspace, "
    "killing all 128 people aboard, and the Federal Aviation Act of 1958 put all American airspace, civil and "
    "military, under one agency. Controlled airspace made crowded skies safe, and fitting pilotless aircraft into "
    "it became the task of Unmanned Air Vehicles.",
    '"...to provide for the safe and efficient use of the airspace by both civil and military aircraft..." - Federal '
    'Aviation Act of 1958',
    "Air Traffic Control raises the Aerodrome Control Tower at your airfields, lets you found the Royal Aeronautical "
    "Society and opens the race for Tempelhof Airport; it leads to Unmanned Air Vehicles.",
    'A round green radar screen with a sweeping bright line and three small aircraft blips, each with a short trail. '
    'Phosphor green on black, with a white rim.')
TECHS[RL] = (
    'ADVISOR_SCIENCE', 'FLAVOR_PRODUCTION:5;FLAVOR_SCIENCE:5;FLAVOR_GOLD:2', '',
    'Richard Nixon, "Statement Announcing Decision To Proceed With Development of the Space Shuttle", 5 January 1972 '
    '(The American Presidency Project, presidency.ucsb.edu)',
    "For half a century almost every rocket was thrown away after a single flight, as if an airliner were scrapped "
    "after every trip. The Space Shuttle, first launched on 12 April 1981, recovered its winged orbiter, its main "
    "engines and its two solid boosters, but refitting them between flights cost so much that the promised savings "
    "never came; the Soviet Buran made a single uncrewed flight in 1988. In the 1990s the experimental Delta Clipper "
    "showed that a rocket could take off and land upright and be readied quickly for its next flight. On 23 November "
    "2015 the New Shepard rocket returned from space to land on its tail, and on 21 December 2015 the first stage of "
    "a Falcon 9 landed near its launch site at Cape Canaveral after sending eleven satellites toward orbit. A "
    "booster that had already flown to orbit flew a second time on 30 March 2017. Recovering the costliest part of "
    "the rocket cut the price of reaching orbit, and with cheap and frequent launches the lunar industry of Lunar "
    "Colonization began to look affordable.",
    '"It will take the astronomical costs out of astronautics." - Richard Nixon',
    "Reusable Launchers makes satellites, rockets and space settlers cheaper to build at a Booster Landing Zone and "
    "puts an Orbital Propellant Depot in your near-Earth habitats; it leads to Lunar Colonization.",
    'A tall white rocket stage standing upright on four splayed landing legs, a soft cloud of exhaust at its foot and '
    'a curved return arrow above it. White, black and flame orange.')
TECHS[ISA] = (
    'ADVISOR_SCIENCE', 'FLAVOR_PRODUCTION:7;FLAVOR_SCIENCE:3', '',
    'Ronald Reagan, Address before a Joint Session of the Congress on the State of the Union, 25 January 1984 '
    '(Ronald Reagan Presidential Library, reaganlibrary.gov)',
    "Anything larger than the nose fairing of a rocket has to be put together in space, and the International Space "
    "Station shows how. Its first module, Zarya, was launched on 20 November 1998, and two weeks later a Shuttle crew "
    "joined the Unity node to it. More than forty assembly flights followed, thirty-six of them by Shuttle, carrying "
    "modules, a long girder truss for the solar arrays and radiators, and the Canadian robot arm Canadarm2 (2001), "
    "which walks end over end along the station and berths arriving cargo ships. Spacewalking crews and robots "
    "fitted the pieces together; the American part of the station was finished in 2011, and the whole station has "
    "a mass of about 410 tonnes. Engineers now study robots that join trusses and fit parts without a crew, so that "
    "telescopes, power stations and ships too large for any launcher can be built where they will work. Structures "
    "assembled in orbit are the road to Orbital Megastructures, and the published designs for worldships assume the "
    "same method.",
    '"Tonight, I am directing NASA to develop a permanently manned space station and to do it within a decade." '
    '- Ronald Reagan',
    "In-Space Assembly gives your orbital cities the Robotic Assembly Bay and the race for the Canadarm, and leads "
    "to Orbital Megastructures.",
    'Two jointed white robot arms in black space fitting a square girder segment onto the end of a long truss, a '
    'small spark at the joint. White, gold foil and black.')
TECHS[CO] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:6;FLAVOR_GROWTH:3;FLAVOR_SCIENCE:2', 'iGlobalTradeModifier:5',
    'Konstantin Tsiolkovsky, "Vozdukhoplavanie v nashe vremya" (Aeronautics in Our Time), Sovremenny mir, 1912; '
    'English as in Beyond the Planet Earth (Wikiquote, Konstantin Tsiolkovsky); used as his epitaph',
    "A cycler is a spacecraft placed on an orbit that keeps bringing it back past two worlds at regular intervals, "
    "so that it can shuttle between them for years with little fuel. Walter Hollister examined an orbit cycling "
    "between the Earth and Venus in 1969, and in 1985 the former astronaut Buzz Aldrin found one between the Earth "
    "and Mars that repeats every synodic period of about two years and two months and reaches Mars in 146 days. In "
    "1993 Aldrin worked the idea out further with Dennis Byrnes and James Longuski. The great ship, which Aldrin "
    "called a castle, would carry the heavy parts of every voyage, its living quarters, radiation shelter and life "
    "support, round and round for good; small, fast taxis would fly up to meet it as it passed and leave it at the "
    "far end. Because the orbit itself does the travelling, only small corrections are needed to keep the castle on "
    "it. Regular liners between the planets turn exploration into traffic, and their timetables fed the search "
    "for still easier ways of moving through space, Weightless Flight.",
    '"Man will not always stay on earth; the pursuit of light and space will lead him to penetrate the bounds of the '
    'atmosphere, timidly at first, but in the end to conquer the whole of solar space." - Konstantin Tsiolkovsky',
    "Cycler Orbits makes every trade route a little richer and gives your orbital cities the Cycler Taxi Port; it "
    "leads to Weightless Flight.",
    'Two overlapping elliptical orbits around a small yellow Sun, a blue dot and a red dot on them, and a tiny ship '
    'on the loop that touches both. Gold, blue, red and white on black.')

# ---------------------------------------------------------------- buildings
# key = Type without BUILDING_; kind REG / NW / WW; sizes = iCost Size/Count/Materials/Complexity
SPEC = []


def B(**k):
    k.setdefault('cats', EARTH)
    SPEC.append(k)


# ------------------------------------------------------------------ Kites (Medieval, cost column 48)
B(key='HZ_KITE_MAKERS_WORKSHOP', kind='REG', name="Kite Maker's Workshop", tech=KI, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1), gates=[('PrereqBonuses', bonuses(['BONUS_PAPER', 'BONUS_SILK_FIBERS', 'BONUS_CLOTH']))],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(0, 0, 1))],
  props=[('TOURISM', 2)], flav=[('CULTURE', 3), ('GROWTH', 2)],
  summary='+1 happiness, +1 culture, +2 tourism; needs Paper, Silk Fibers or Cloth',
  pedia="Kites have always been made by hand, from a frame of split bamboo or light wood and a sail of paper, silk "
        "or cloth. In the village of Yangjiabu near Weifang in Shandong the same families made kites and printed "
        "New Year pictures, and Weifang has held an international kite festival every April since 1984. In India "
        "kites fill the sky at Makar Sankranti and Vasant Panchami, in Pakistan at the spring festival of Basant in "
        "Lahore, and on the rooftops of Dhaka at Shakrain; fighter kites fly on lines coated with crushed glass, "
        "called manja, to cut a rival loose. Thailand has its duels between the big chula and the small pakpao, and "
        "the nimble Nagasaki hata is thought to have come to Japan with Dutch traders. A kite maker's shop sells to "
        "children and to champions alike, and on festival days it cannot make kites fast enough.",
  strategy="Kite days brighten the festival calendar: a little happiness, culture and tourism for the city. It "
           "needs paper, silk fibers or cloth.",
  icon='A small open workshop table with a half-finished paper kite on it, a bundle of split bamboo, a pot of glue '
       'and a reel of line, finished kites hanging on the wall behind. Red, yellow, bamboo brown.',
  splash=None)

# ------------------------------------------------------------------ Aerodynamics (Industrial, cost column 70)
B(key='HZ_WIND_TUNNEL', kind='REG', name='Wind Tunnel', tech=AE, adv='ADVISOR_SCIENCE',
  sizes=(2, 1, 1, 2), gates=[('PrereqOrBuildings', blist(['BUILDING_UNIVERSITY', 'BUILDING_ENGINEERING_SCHOOL']))],
  eff=[('CommerceChanges', commerce(0, 3)), ('SpecialistCounts', specialists([('SPECIALIST_ENGINEER', 1)])),
       ('DomainProductionModifiers', domain_prod([('DOMAIN_AIR', 10)]))],
  props=[('EDUCATION', 3)], flav=[('SCIENCE', 5), ('PRODUCTION', 3)],
  summary='+3 research, 1 Engineer slot, +10 percent production of aircraft, +3 education; needs a University or '
          'an Engineering School; never obsolete',
  pedia="A wind tunnel turns the problem of flight around: instead of moving a wing through still air, it blows a "
        "steady stream of air past a wing held still, where the forces on it can be weighed. Before it, experimenters "
        "such as Benjamin Robins and George Cayley whirled their models on the end of a rotating arm. In 1871 "
        "Francis Wenham and John Browning built the first enclosed tunnel for the Aeronautical Society of Great "
        "Britain, and in 1897 Konstantin Tsiolkovsky built an open one in Russia to measure the drag of plates, "
        "cylinders and spheres. The Wright brothers tested wing shapes in a tunnel of their own in 1901, and Gustave "
        "Eiffel built his first tunnel on the Champ de Mars in Paris in 1909 and ran about four thousand tests by "
        "1912. Later tunnels shaped cars, bridges and tall buildings as well as aircraft.",
  strategy="Wings that have been measured make better aircraft: research and an engineer's post for the city, and "
           "aircraft are built faster here. It needs a University or an Engineering School.",
  icon='A long horizontal tube with a large fan at one end and a small model wing on a stand in its open middle '
       'section, thin flow lines streaming past. Steel grey, wood brown and white.',
  splash=None)

B(key='HZ_GLIDING_CLUB', kind='REG', name='Gliding Club', tech=AE, adv='ADVISOR_CULTURE',
  sizes=(1, 1, 1, 1), gates=[],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(0, 0, 2)),
       ('DomainFreeExperiences', domain_xp([('DOMAIN_AIR', 2)]))],
  props=[('TOURISM', 2)], flav=[('CULTURE', 3), ('MILITARY', 2)],
  summary='+1 happiness, +2 culture, +2 experience for aircraft built here, +2 tourism',
  pedia="Gliding became a sport on the Wasserkuppe, the highest summit of the Rhoen hills in Germany. After the "
        "Treaty of Versailles restricted powered flying in Germany, students and engineers met there every summer "
        "from 1920 for contests in unpowered flight organised by Oskar Ursinus, setting records for height, distance "
        "and time aloft; in 1924 Ursinus built the first clubhouse on the mountain. In 1922 Arthur Martens stayed up "
        "for a long time by riding the wind that rises over the slope, and he went on to found the first school for "
        "glider pilots there. Gliding clubs spread across the world, building their own sailplanes in club "
        "workshops and launching them by rubber rope, winch or tow, and in 1970 the German Gliding Museum opened on "
        "the Wasserkuppe to mark fifty years of the contests.",
  strategy="A club of amateur pilots brings happiness and culture to the city and gives the aircraft built there a "
           "head start in experience.",
  icon='A slender white sailplane with long thin wings banking over a green hilltop, a small windsock on the slope. '
       'White, grass green and sky blue.',
  splash=None)

B(key='HZ_LILIENTHALS_FLYING_HILL', kind='WW', name="Lilienthal's Flying Hill", tech=AE, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 1, 2), gates=[('iPrereqPopulation', 6),
                             ('PrereqOrBuildings', blist(['BUILDING_HZ_GLIDING_CLUB', 'BUILDING_HZ_WIND_TUNNEL']))],
  eff=[('CommerceChanges', commerce(0, 4, 3))] + culture_doubling(1) +
      [('BuildingHappinessChanges', bhappy([('BUILDING_HZ_GLIDING_CLUB', 1)]))],
  gp=('UNIT_GREAT_ENGINEER', 2), props=[('TOURISM', 4)], flav=[('SCIENCE', 5), ('CULTURE', 4)], nuke=True,
  summary='+4 research, +3 culture (doubles), Great Engineer points, +1 happiness in every city with a Gliding '
          'Club; needs pop 6 and a Gliding Club or Wind Tunnel',
  pedia="Otto Lilienthal, born at Anklam in Pomerania in 1848, studied the flight of birds with his brother Gustav "
        "and published Bird Flight as the Basis of Aviation in 1889. From 1891 he flew gliders of his own design, "
        "more than two thousand flights in all and some of them about 250 meters long, and he sold at least nine "
        "copies of his standard glider to other flyers. In 1894 he had a cone of earth about fifteen meters high "
        "raised near his home at Lichterfelde, outside Berlin, so that he could launch into the wind whichever way "
        "it blew. Photographs of him in flight appeared in newspapers and magazines around the world, and the "
        "Wright brothers named him as a major inspiration. On 9 August 1896 he fell from about fifteen meters in the Rhinow hills and died "
        "in Berlin the next day. In 1932 the Flying Hill was rebuilt as his memorial.",
  strategy="The hill where people learned to fly by practice brings research, lasting culture and Great Engineers, "
           "and every Gliding Club you own makes its city happier. It needs a Gliding Club or a Wind Tunnel.",
  icon='A man in a white shirt hanging beneath a pair of ribbed, bat-like white wings, gliding off the top of a '
       'small round grassy hill. White, grass green and pale sky.',
  splash='A summer afternoon in 1894 at Lichterfelde: a steep, round, grassy hill with a crowd of townspeople in '
         'hats around its foot, and from its top a bearded man in shirt sleeves glides off beneath large ribbed '
         'white cloth wings shaped like a bat, his legs swinging to steer. Pale blue sky, green grass, white wings, '
         'a few red roofs of the suburb behind.')

# ------------------------------------------------------------------ Airlines (Atomic, cost column 85)
B(key='HZ_AIR_MAIL_SERVICE', kind='REG', name='Air Mail Service', tech=AL, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), gates=[('PrereqOrBuildings', blist(AIRFIELDS))],
  eff=[('iTradeRoutes', 1), ('CommerceChanges', commerce(3, 0, 0, 2))],
  props=[], flav=[('GOLD', 5), ('ESPIONAGE', 2)],
  summary='+1 trade route, +3 gold, +2 espionage; needs an airfield or airport',
  pedia="Airmail paid for the first air routes. On 18 February 1911 the French pilot Henri Pequet carried about "
        "6,500 letters the thirteen kilometers from Allahabad to Naini in India, the first official airmail flight. "
        "On 15 May 1918 the United States Post Office opened a scheduled air service between Washington and New "
        "York by way of Philadelphia, and on 25 December of the same year the Latecoere line began to fly mail "
        "from Toulouse to Barcelona, reaching Casablanca in 1919; as Aeropostale it later carried the mail to South "
        "America. Countries printed special stamps for air letters from 1917. For years the airlines lived on mail "
        "contracts, and in 1931 mail still brought in about 85 percent of the revenue of American domestic "
        "airlines. An air mail service sorts the letters at the airfield and puts them on the first flight out.",
  strategy="Letters by air bind your cities together: a trade route, gold and a little espionage for the city. It "
           "needs an airfield or an airport.",
  icon='A canvas mail sack with a red and blue striped band and a pair of small wings stamped on it, leaning against '
       'an aircraft wheel. Khaki, red, blue and white.',
  splash=None)

B(key='HZ_CROYDON_AIRPORT', kind='WW', name='Croydon Airport', tech=AL, adv='ADVISOR_ECONOMY',
  sizes=(2, 0, 1, 2), gates=[('iPrereqPopulation', 10),
                             ('PrereqOrBuildings', blist(['BUILDING_AIRPORT', 'BUILDING_COMMERCIAL_AIRPORT']))],
  eff=[('iTradeRoutes', 2), ('CommerceChanges', commerce(0, 0, 3))] + culture_doubling(1) +
      [('GlobalBuildingExtraCommerces', gbec([('BUILDING_AIRPORT', (2,)), ('BUILDING_COMMERCIAL_AIRPORT', (2,))]))],
  gp=('UNIT_MERCHANT', 2), props=[('TOURISM', 5)], flav=[('GOLD', 6), ('CULTURE', 3)], nuke=True,
  summary='+2 trade routes, +3 culture (doubles), every Airport and Commercial Airport +2 gold, Great Merchant '
          'points; needs pop 10 and an Airport or Commercial Airport',
  pedia="Croydon Airport opened south of London on 29 March 1920, joining two wartime airfields, Beddington and "
        "Waddon, and for nearly forty years it was the gateway of Britain to the world. It was the first airport to "
        "introduce air traffic control: its control tower, about five meters high with windows on all four sides, "
        "was commissioned in February 1920. From 1924 it was the base of Imperial Airways, and in 1928 it opened the "
        "first purpose-designed airport terminal. Charles Lindbergh landed there in 1927 to a crowd of more than "
        "100,000, and on 5 May 1930 Amy Johnson took off from Croydon for her record flight to Australia. The last "
        "scheduled flight left on 30 September 1959. The terminal survives as Airport House, with a visitor center "
        "in the old control tower and an old airliner standing outside.",
  strategy="The airport of the first airline age brings trade routes, lasting culture and Great Merchants, and every "
           "Airport and Commercial Airport you own earns more gold. It needs an Airport or a Commercial Airport.",
  icon='A white neoclassical airport terminal with a square control tower rising from its middle and a biplane '
       'airliner parked in front. White stone, silver and grass green.',
  splash='Croydon Airport on a bright morning in 1930: the long pale terminal with its square control tower and '
         'clock, a large biplane airliner with four engines on the grass apron, passengers in coats and hats walking '
         'out to it past porters with trunks, a small green two-seat aeroplane taxiing in the distance. Cream stone, '
         'silver, grass green and a soft blue English sky.')

# ------------------------------------------------------------------ Air Traffic Control (Atomic, cost column 85)
B(key='HZ_AERODROME_CONTROL_TOWER', kind='REG', name='Aerodrome Control Tower', tech=ATC, adv='ADVISOR_ECONOMY',
  sizes=(2, 1, 1, 2), gates=[('PrereqOrBuildings', blist(AIRFIELDS))],
  eff=[('iTradeRouteModifier', 10), ('iAirlift', 1), ('iAirUnitCapacity', 2)],
  props=[], flav=[('GOLD', 4), ('MILITARY', 3)],
  summary='+10 percent trade route yield, +1 airlift, +2 air unit capacity; needs an airfield or airport; never '
          'obsolete',
  pedia="A control tower gives the controllers what they need most: a clear view of the field and of the sky around "
        "it. The first, commissioned at Croydon in February 1920, was a room raised high above the field with "
        "windows on all four sides. In 1929 Archie League controlled the airfield of St. Louis from a wheelbarrow "
        "shaded by a beach umbrella, with a checkered flag for go and a red flag for hold, and the first American "
        "airport tower opened at Cleveland in 1930. Towers soon had radios and signal lamps for aircraft without "
        "them, and after the war radar. The tower controls aircraft on the runways and in the air close to the "
        "field and hands them over to the approach and route controllers as they climb away, so that a busy "
        "airport can take off and land far more aircraft safely.",
  strategy="Controlled skies let an airfield handle more traffic: room for more aircraft, airlift and richer trade "
           "routes for the city. It needs an airfield or an airport.",
  icon='A modern airport control tower with a slanted glass cab on a tall concrete shaft, a red beacon light on its '
       'roof. Concrete grey, glass green and red.',
  splash=None)

B(key='HZ_TEMPELHOF_AIRPORT', kind='WW', name='Tempelhof Airport', tech=ATC, adv='ADVISOR_ECONOMY',
  # one-time population gate (review r8-rev-threads-2: it keeps food, so no continuous iPrereqPopulation)
  sizes=(2, 0, 1, 2), gates=[('ConstructCondition', [('Greater', [('AttributeType', 'ATTRIBUTE_POPULATION'),
                                                                   ('Constant', 11)])]),
                             ('PrereqInCityBuildings', blist(['BUILDING_HZ_AERODROME_CONTROL_TOWER']))],
  eff=[('iAirlift', 3), ('iFoodKept', 20), ('CommerceChanges', commerce(0, 0, 3))] + culture_doubling(1),
  gp=('UNIT_GREAT_STATESMAN', 2), props=[('TOURISM', 4)], flav=[('GROWTH', 5), ('GOLD', 3)], nuke=True,
  summary='+3 airlift, keeps 20 percent of food on growth, +3 culture (doubles), Great Statesman points; needs pop '
          '12 and an Aerodrome Control Tower',
  pedia="Tempelhof, in the south of Berlin, became an airport on 8 October 1923, and Deutsche Luft Hansa was founded "
        "there in 1926. Its terminal, built from 1936 to 1941 to plans by Ernst Sagebiel, curves in a quadrant 1.2 "
        "kilometers long. When the Soviet Union closed the land routes to West Berlin in June 1948, the Western "
        "Allies supplied the city by air for fifteen months, and Tempelhof was the center of the airlift. Under "
        "General William Tunner the transports flew in at fixed intervals of three minutes, and in the twenty-four "
        "hours to noon on 16 April 1949 crews flew 1,383 flights with 12,941 tons of coal without an accident. In "
        "all about 278,000 flights brought 2.3 million tons of coal, food and goods. The airport closed on 30 "
        "October 2008, and its field is now a public park.",
  strategy="The airport that fed a besieged city: a strong airlift, food kept when the city grows, lasting culture "
           "and Great Statesmen. It needs an Aerodrome Control Tower.",
  icon='A transport aircraft with propellers coming in low over the long curved roof of an airport terminal, '
       'children waving below. Grey, silver and pale blue.',
  splash='Berlin in the winter of 1948: a four-engined transport aircraft with its landing gear down sweeps in low '
         'over ruined apartment blocks toward the long curved stone terminal of Tempelhof, another aircraft close '
         'behind and a third in the grey sky; on a rubble heap in the foreground a group of children in caps and '
         'scarves wave up at it. Grey stone, silver, dull winter blue.')

B(key='HZ_CAPSTONE_WING', kind='NW', name='Royal Aeronautical Society', tech=ATC, adv='ADVISOR_SCIENCE',
  sizes=(1, 0, 0, 1), tradition='PROMOTION_HZ_TRADITION_WING',
  gates=[('PrereqAmountBuildings', amount([('BUILDING_HZ_WIND_TUNNEL', 3), ('BUILDING_HZ_AERODROME_CONTROL_TOWER', 2)]))],
  eff=[('CommerceChanges', commerce(0, 5, 2)),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_WIND_TUNNEL', (0, 2)),
                                               ('BUILDING_HZ_AERODROME_CONTROL_TOWER', (2,))])),
       ('DomainFreeExperiences', domain_xp([('DOMAIN_AIR', 2)]))],
  gp=('UNIT_SCIENTIST', 2), props=[('EDUCATION', 10)], flav=[('SCIENCE', 5), ('MILITARY', 3), ('GOLD', 2)], nuke=False,
  summary='capstone: every Wind Tunnel +2 research, every Aerodrome Control Tower +2 gold; +5 research, +2 culture, '
          '+10 education, +2 experience for aircraft built here, Great Scientist points, Tradition of the Wing for '
          'units trained here; needs 3 Wind Tunnels and 2 Aerodrome Control Towers',
  pedia="The Aeronautical Society of Great Britain was founded in London in January 1866, when flying was still the "
        "dream of balloonists and a few experimenters. Among its founders were the Duke of Argyll, the meteorologist "
        "James Glaisher and the engineer Francis Wenham, whose paper on aerial locomotion was read at its first "
        "meeting. In 1868 it held an aeronautical exhibition at the Crystal Palace, and in 1870 and 1871 it sponsored "
        "the wind tunnel of Wenham and John Browning. From 1897 it published the Aeronautical Journal, which still "
        "appears. It took the name Royal Aeronautical Society in 1918, the year the Royal Air Force was formed, and "
        "today, from its house at 4 Hamilton Place in London, it is a professional body for the engineers and "
        "scientists of air and space. It is the oldest aeronautical society in the world.",
  strategy="The capstone of the Wing: it needs Wind Tunnels and Aerodrome Control Towers in your empire, then makes "
           "every one of them earn more, raises education and Great Scientists, and gives aircraft trained in its "
           "city the Tradition of the Wing. A National Wonder.",
  icon='A heraldic shield of sky blue with a pair of white outspread wings and a small gold crown above them. Sky '
       'blue, white and gold.',
  splash='The lecture room of a learned society in Victorian London: gentlemen in frock coats on rows of benches, a '
         'speaker at a lectern pointing to a large drawing of a bird\'s wing, and on a long table in front of him '
         'model gliders, a small wooden wind tunnel with a fan and a stuffed seagull under glass. Gaslight gold, dark '
         'wood, deep blue wallpaper.')

# ------------------------------------------------------------------ Reusable Launchers (Information, cost column 98)
B(key='HZ_BOOSTER_LANDING_ZONE', kind='REG', name='Booster Landing Zone', tech=RL, adv='ADVISOR_SCIENCE',
  sizes=(2, 1, 1, 2),
  gates=[('PrereqOrBuildings', blist(['BUILDING_EFFECT_LAUNCH_SITE', 'BUILDING_COMMERCIAL_SPACEPORT']))],
  eff=[('CommerceChanges', commerce(3)), ('UnitProductionModifiers', unit_prod(LAUNCHED, 20))],
  props=[], flav=[('PRODUCTION', 5), ('SCIENCE', 3)],
  summary='+20 percent production of satellites, shuttles, probes, heavy rockets, solar-sail workers and space '
          'settlers, +3 gold; needs a launch site or a Commercial Spaceport',
  pedia="A booster that comes back must have somewhere to land. The two solid boosters of the Space Shuttle fell into "
        "the Atlantic under parachutes, and ships towed them home, where more than five thousand parts had to be "
        "refurbished after every flight. The "
        "new boosters fly themselves back: after separating they turn round, relight their engines to brake and "
        "come down upright on four legs, onto a concrete pad near the launch site or onto a barge far out at sea. "
        "The first to land after sending a payload toward orbit came down near Cape Canaveral on 21 December 2015. "
        "A landing zone is a broad circle of reinforced concrete with a target painted in its middle, kept clear of "
        "everything, and beside it stand the hangars where the boosters are inspected, refueled and readied to fly "
        "again.",
  strategy="Boosters that fly again make every launch cheaper: satellites, rockets, probes and space settlers are "
           "built faster in this city. It needs a launch site or a Commercial Spaceport.",
  icon='A rocket stage on four legs settling onto a round concrete pad marked with a large white X in a circle, '
       'flame and dust spreading out beneath it. Concrete grey, white and flame orange.',
  splash=None)

B(key='HZ_ORBITAL_PROPELLANT_DEPOT', kind='REG', name='Orbital Propellant Depot', tech=RL, adv='ADVISOR_ECONOMY',
  cats=CIS, hurry=10000, sizes=(1, 1, 1, 1), gates=[],
  eff=[('YieldChanges', yields(0, 10)), ('CommerceChanges', commerce(10)),
       ('HealUnitCombatTypes', heal([('UNITCOMBAT_HEALS_AS_SPACECRAFT', 10)]))],
  props=[], flav=[('GOLD', 5), ('PRODUCTION', 4)],
  summary='near-Earth space: +10 production, +10 gold, spacecraft heal +10 per turn here',
  pedia="A rocket that must carry all its fuel from the ground spends most of its strength lifting fuel. A depot in "
        "orbit changes the sums: tankers bring up propellant on cheap reusable flights, and ships fill their tanks "
        "in orbit before they set out for the Moon or beyond. Depots were proposed in the 1960s. In April 2007 the "
        "Orbital Express mission made the first automatic transfer of fuel from one spacecraft to another, from 2011 "
        "a robotic refueling experiment on the International Space Station practised the same work, and in 2024 a "
        "large test rocket moved propellant between its own tanks in orbit. The hard problem is keeping liquid "
        "hydrogen and oxygen from boiling away in sunlight, and a depot answers it with sunshades, insulation and "
        "refrigeration.",
  strategy="Fuel waiting in orbit makes a near-Earth habitat the filling station of the Solar System: production and "
           "gold, and spacecraft are repaired faster here.",
  icon='A cluster of white spherical fuel tanks on a frame in orbit, a slim ship docked to one of them by a hose, '
       'the blue Earth below. White, silver and blue.',
  splash=None)

# ------------------------------------------------------------------ In-Space Assembly (Nanotech, cost column 109)
B(key='HZ_ROBOTIC_ASSEMBLY_BAY', kind='REG', name='Robotic Assembly Bay', tech=ISA, adv='ADVISOR_ECONOMY',
  cats=ORB, hurry=10000, sizes=(1, 1, 1, 1), gates=[],
  eff=[('YieldChanges', yields(0, 15)), ('YieldModifiers', yields(0, 10)),
       ('SpecialistCounts', specialists([('SPECIALIST_ENGINEER', 1)]))],
  props=[], flav=[('PRODUCTION', 7)],
  summary='orbital: +15 production, +10 percent production, 1 Engineer slot',
  pedia="The International Space Station was built by arms as much as by astronauts. Canada's Canadarm2, 17.6 "
        "meters long, moves end over end between fixtures on the station; Japan's 10 meter arm, with a small fine "
        "arm at its tip, has served the Japanese laboratory since 2008; and the European Robotic Arm, launched in "
        "July 2021 with the Russian Nauka module, does the same work on the Russian segment. The two-armed Canadian "
        "robot Dextre, added in 2008, changes units that once needed a spacewalk. The assembly bay of an orbital "
        "city carries the work further: a hangar open to space where robots, guided from inside, fit girders, weld "
        "seams, bolt on panels and test every joint, so that structures grow larger than any launcher could carry.",
  strategy="Robots that join girders in free fall: production and an engineer's post for an orbital city.",
  icon='Three slim robot arms reaching into an open hangar in space, holding a girder between them, small lights '
       'on their joints. White, gold and black.',
  splash=None)

B(key='HZ_CANADARM', kind='WW', name='Canadarm', tech=ISA, adv='ADVISOR_ECONOMY',
  cats=CIS, hurry=10000, sizes=(3, 0, 1, 2),
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_ROBOTIC_ASSEMBLY_BAY']))],
  eff=[('YieldChanges', yields(0, 40)), ('YieldModifiers', yields(0, 15)), ('YieldPerPopChanges', yields(0, 20)),
       ('CommerceChanges', commerce(0, 0, 15))],
  gp=('UNIT_GREAT_ENGINEER', 3), props=[], flav=[('PRODUCTION', 9), ('CULTURE', 3)], nuke=True,
  summary='near-Earth space: +40 production, +15 percent production, +0.2 production per citizen, +15 culture, '
          'Great Engineer points; needs a Robotic Assembly Bay',
  pedia="Canada agreed in 1975 to build the robot arm of the Space Shuttle, and on 11 February 1981, at a ceremony "
        "in Toronto, the arm received its informal name, Canadarm. It was 15.2 meters long and was first tested in "
        "orbit on the second Shuttle flight that year. Five arms were built, one was lost with Challenger, and the "
        "arm flew on 90 missions until the last Shuttle flight in July 2011, setting satellites free, catching them "
        "for repair and lifting the heavy parts of the International Space Station. Its successor Canadarm2 went "
        "up in April 2001; it moved modules into place, catches and berths visiting cargo ships, and since 2013 it "
        "has been pictured on the Canadian five-dollar note. The wonder is that line of arms grown to the scale of "
        "an orbital shipyard.",
  strategy="The arm that built the space station gives a near-Earth city great production that grows with its "
           "people, some culture and Great Engineers. It needs a Robotic Assembly Bay.",
  icon='A long white jointed robot arm with a red maple leaf on its boom, its hand gripping a module against black '
       'space. White, red and black.',
  splash='Low Earth orbit above a blue ocean and white clouds: a long white robot arm marked with a red maple leaf '
         'swings a cylindrical station module toward a growing framework of trusses and solar wings, a spacewalker '
         'in a white suit standing on a foot platform at its tip, the thin line of the atmosphere glowing on the '
         'horizon. White, gold foil, ocean blue and black.')

# ------------------------------------------------------------------ Cycler Orbits (Transhuman, cost column 112)
B(key='HZ_CYCLER_TAXI_PORT', kind='REG', name='Cycler Taxi Port', tech=CO, adv='ADVISOR_ECONOMY',
  cats=ORB, hurry=10000, sizes=(1, 1, 1, 1), gates=[],
  eff=[('CommerceChanges', commerce(15)), ('CommercePerPopChanges', commerce(10)), ('iTradeRouteModifier', 15)],
  props=[], flav=[('GOLD', 7)],
  summary='orbital: +15 gold, +0.1 gold per citizen, +15 percent trade route yield',
  pedia="A cycler never stops, so its passengers must catch it. In Buzz Aldrin's plan small, fast craft called taxis "
        "meet the great cycling ship, the castle, as it sweeps past, and leave it again at the far end of the run. "
        "A taxi port is their home harbor: a dock where taxis are fueled and serviced, crews and travelers are "
        "examined for the months ahead, cargo is packed into the light containers a taxi can carry, and the "
        "timetable of the next encounter is posted weeks in advance, because a castle that is missed will not come "
        "back for more than two years. Travelers come for work, for family and for the voyage itself, and the port "
        "lives on their fares and on the trade they bring.",
  strategy="The harbor of the interplanetary liners: gold that grows with the city's people and richer trade routes "
           "for an orbital city.",
  icon='A small winged shuttle leaving a ring-shaped dock in space toward a large dark ship passing in the distance, '
       'a dotted path between them. Silver, amber and black.',
  splash=None)

# ---------------------------------------------------------------- re-home proposals
# rehome_check.py does not know the round-8 plan (it answers "unknown technology"); each row was checked against a
# live technology at the SAME cost column instead (proxy named in the row); see notes_CV.md
REHOME = [
    ('BUILDING_HZ_ALDRIN_CYCLERS', 'building', 'TECH_PLANETARY_ECONOMICS', CO,
     'The Aldrin Cyclers are the cycler orbits of the technology itself (Aldrin 1985). rehome_check.py with proxy '
     'TECH_HYPERMAGNETICS (cost column 112 = Cycler Orbits): VERDICT: SAFE-LATER (nothing stranded) (column 108 -> 112)'),
    ('BUILDING_MARS_CYCLER', 'building', 'TECH_PLANETARY_TRADE', CO,
     'The Mars Cycler is an Earth-Mars cycler ship. rehome_check.py with proxy TECH_HYPERMAGNETICS (cost column 112): '
     'VERDICT: SAFE-LATER (nothing stranded) (column 111 -> 112); its free Martian effect building keeps Planetary Trade'),
    ('BUILDING_FB9_CYCLER_BERTH', 'building', 'TECH_FUSION_SPACECRAFT', CO,
     'A berth for cycler ships is the subject of Cycler Orbits, not of fusion drives. rehome_check.py with proxy '
     'TECH_HYPERMAGNETICS (cost column 112): VERDICT: SAFE-EARLIER (column 126 -> 112)'),
    ('BUILDING_FB4_CISLUNAR_TRUSS_YARDS', 'building', 'TECH_MEGASTRUCTURE_ENGINEERING', ISA,
     'Truss assembly yards in near-Earth space are in-space assembly itself. rehome_check.py with proxy '
     'TECH_PERSONAL_ROBOTS (cost column 109 = In-Space Assembly): VERDICT: SAFE-EARLIER (column 113 -> 109)'),
]

# ---------------------------------------------------------------- great people names
GP = [
    ('UNIT_GREAT_ENGINEER', 'Francis Wenham', 'English engineer, 1824-1908; paper on aerial locomotion to the Aeronautical Society (1866), first enclosed wind tunnel with John Browning (1871)'),
    ('UNIT_SCIENTIST', 'Thomas Melvill', 'Scottish natural philosopher, 1726-1753; lifted thermometers on kites with Alexander Wilson near Glasgow (1749)'),
    ('UNIT_SCIENTIST', 'James Glaisher', 'English meteorologist and balloonist, 1809-1903; a founder of the Aeronautical Society of Great Britain (1866)'),
    ('UNIT_SCIENTIST', 'Nikolai Zhukovsky', 'Russian scientist, 1847-1921; theorem of the lift of a wing, founder of the Central Aerohydrodynamic Institute (1918)'),
    ('UNIT_SCIENTIST', 'Ludwig Prandtl', 'German physicist, 1875-1953; boundary-layer theory (1904), wind tunnels at Goettingen'),
    ('UNIT_SCIENTIST', 'Theodore von Karman', 'Hungarian-American engineer and physicist, 1881-1963; aerodynamics of wings and rockets, a founder of the Jet Propulsion Laboratory'),
    ('UNIT_GREAT_ENGINEER', 'Hugo Junkers', 'German engineer, 1859-1935; the all-metal monoplane J 1 (1915) and the F 13 airliner (1919)'),
    ('UNIT_GREAT_ENGINEER', 'Frank Whittle', 'English engineer, 1907-1996; patented the turbojet engine (1930)'),
    ('UNIT_MERCHANT', 'Albert Plesman', 'Dutch aviator, 1889-1953; first administrator and director of KLM (founded 1919), which he led until his death'),
    ('UNIT_MERCHANT', 'Pierre-Georges Latecoere', 'French industrialist, 1883-1943; founded the Latecoere lines, later Aeropostale, which flew mail from Toulouse to Morocco, Senegal and South America'),
    ('UNIT_MERCHANT', 'Juan Trippe', 'American airline founder, 1899-1981; built Pan American Airways into a world airline'),
    ('UNIT_GREAT_GENERAL', 'William Tunner', 'American air force general, 1906-1983; commanded the Berlin Airlift (1948-1949)'),
]

HINTS = [
    "The Royal Aeronautical Society needs Wind Tunnels and Aerodrome Control Towers in your empire; aircraft trained "
    "in its city carry the Tradition of the Wing, and it is one of the two capstones the Voyage's first station asks "
    "for.",
    "A Booster Landing Zone beside your launch site makes satellites, probes and space settlers cheaper to build, and "
    "an Orbital Propellant Depot turns a near-Earth habitat into a repair and filling station for spacecraft.",
]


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


def is_space(e):
    return e['cats'] != EARTH


def building_xml(e):
    t = 'BUILDING_' + e['key']
    L = [('Type', t)]
    if e['kind'] == 'WW':
        L.append(('iMaxGlobalInstances', 1))
    elif e['kind'] == 'NW':
        L.append(('iMaxPlayerInstances', 1))
    if e.get('tradition') and USE_TRADITION:
        # ROUND8_GUIDE 4.3 / staging\NT\capstone_tag_NT.md: exactly this block, immediately before MapCategoryTypes
        L.append(('FreePromoTypes', ('raw', [('FreePromoType', [('PromotionType', e['tradition'])])])))
    L.append(('MapCategoryTypes', [('MapCategoryType', c) for c in e['cats']]))
    L += [('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'),
          ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'), ('Advisor', e['adv']), ('ArtDefineTag', 'ART_DEF_' + t)]
    if e['kind'] != 'REG':
        L.append(('MovieDefineTag', 'ART_DEF_MOVIE_' + e['key']))
    L += [('fVisibilityPriority', 1), ('PrereqTech', e['tech'])]
    L += e['gates']
    if e.get('obsolete'):
        L.append(('ObsoleteTech', e['obsolete']))
    s = e['sizes']
    L += [('iCost', cost(e['tech'], e['kind'])), ('iCostSizeModifier', s[0]), ('iCostCountModifier', s[1]),
          ('iCostMaterialsModifier', s[2]), ('iCostComplexityModifier', s[3]), ('iHurryCostModifier', e.get('hurry', 100))]
    L += e['eff']
    if e.get('gp'):
        L += [('GreatPeopleUnitType', e['gp'][0]), ('iGreatPeopleRateChange', e['gp'][1])]
    if is_space(e):
        L.append(('iAsset', {'WW': 20, 'NW': 10, 'REG': 6}[e['kind']]))
    else:
        L.append(('iAsset', {'WW': 10, 'NW': 6, 'REG': 4}[e['kind']]))
    L.append(('Flavors', flavors(e['flav'])))
    if e['kind'] == 'WW':
        L.append(('iConquestProb', 100))
    elif e['kind'] == 'NW':
        L.append(('bNeverCapture', 1))
    else:
        L.append(('iConquestProb', 66 if is_space(e) else 75))
    if e.get('nuke'):
        L.append(('bNukeImmune', 1))
    if e['props']:
        L.append(('PropertyManipulators', props(e['props'])))
    out = ['\t\t<BuildingInfo>']
    for tag, v in L:
        emit_value(out, 3, tag, v)
    out.append('\t\t</BuildingInfo>')
    return out


def write(path, text):
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d)
    io.open(path, 'w', encoding='ascii', newline='\n').write(text)


def tech_order():
    return sorted(PLAN_CV, key=lambda x: (float(PLAN_CV[x]['x_new']), PLAN_CV[x]['type']))


def text_entries():
    out = []
    for t in tech_order():
        adv, fl, effx, qs, pedia, quote, strat, icon = TECHS[t]
        base = 'TXT_KEY_' + t
        out += [(base, PLAN_CV[t]['name']), (base + '_PEDIA', pedia), (base + '_QUOTE', quote), (base + '_STRATEGY', strat)]
    for e in SPEC:
        t = 'TXT_KEY_BUILDING_' + e['key']
        out += [(t, e['name']), (t + '_PEDIA', e['pedia']), (t + '_STRATEGY', e['strategy'])]
    return out


def main():
    missing = [t for t in PLAN_CV if t not in TECHS] + [t for t in TECHS if t not in PLAN_CV]
    if missing:
        sys.exit('techs not matching the plan: %s' % missing)
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch CV (round 8 "Crescendo", thread "the Wing"): flight - %d ordinary '
           'buildings, %d World Wonders, %d National Wonder -->' % (
               sum(1 for e in SPEC if e['kind'] == 'REG'), sum(1 for e in SPEC if e['kind'] == 'WW'),
               sum(1 for e in SPEC if e['kind'] == 'NW')),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(CV, 'Modules', 'Horizons', 'Horizons_CV_CIV4BuildingInfos.xml'), '\n'.join(xml))

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(CV, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_CV_CIV4GameText.xml'), '\n'.join(txt))

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in tech_order():
        adv, fl, effx, qs = TECHS[t][:4]
        rows.append('\t'.join((t, adv, fl, effx, qs)))
    write(os.path.join(CV, 'techs_CV.tsv'), '\n'.join(rows) + '\n')

    art = ['id\tkind\tsubject\tbrief']
    for t in tech_order():
        art.append('\t'.join(('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon', PLAN_CV[t]['name'] + ' (technology)',
                              TECHS[t][7] + ' One bold object that reads at 48 pixels; no text.')))
    for e in SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        art.append('\t'.join((i, 'icon', e['name'], e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        if e['kind'] != 'REG':
            label = 'World Wonder' if e['kind'] == 'WW' else 'National Wonder'
            art.append('\t'.join((i, 'splash', e['name'], e['splash'] + ' %s splash; no readable text.' % label)))
    write(os.path.join(CV, 'art_CV.tsv'), '\n'.join(art) + '\n')

    rh = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(CV, 'rehome_CV.tsv'), '\n'.join(rh) + '\n')
    gp = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(CV, 'gp_names_CV.tsv'), '\n'.join(gp) + '\n')
    write(os.path.join(CV, 'hints_CV.json'), json.dumps(HINTS, indent=2) + '\n')

    print('written: %d buildings, %d text entries, %d art rows, %d re-homes, %d great-people names, %d hints'
          % (len(SPEC), len(text_entries()), len(art) - 1, len(REHOME), len(GP), len(HINTS)))
    for e in SPEC:
        print('  %-3s %-30s %-27s %6d  %s' % (e['kind'], e['key'], e['tech'], cost(e['tech'], e['kind']), e['summary']))


if __name__ == '__main__':
    main()
