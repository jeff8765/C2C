# -*- coding: ascii -*-
"""Generator for Horizons batch TK (round 7 "Tapestry"): the thread "the Hour" - clocks and time.

    python gen_tk.py

ONE table (the data section below) holds every name, number and text of the batch. It writes:
  Modules\\Horizons\\Horizons_TK_CIV4BuildingInfos.xml     6 ordinary buildings, 4 World Wonders, 1 National Wonder
  XML\\GameText\\Modules\\Horizons\\Horizons_TK_CIV4GameText.xml   buildings + the four texts of the 5 technologies
  techs_TK.tsv, art_TK.tsv, rehome_TK.tsv, gp_names_TK.tsv, hints_TK.json
Edit here and re-run; never hand-edit the generated files. notes_TK.md is written by hand.
"""
import io, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
TK = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(TK))
PLAN = os.path.join(HZ, 'content', 'r7', 'TECH_PLAN_R7.tsv')
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())
EARTH = ['MAPCATEGORY_EARTH']
MULT = {'REG': 1, 'NW': 2, 'WW': 6}


def plan_rows():
    rows = {}
    lines = io.open(PLAN, encoding='utf-8').read().splitlines()
    head = lines[0].split('\t')
    for ln in lines[1:]:
        if not ln.strip():
            continue
        d = dict(zip(head, ln.split('\t')))
        if d.get('thread') == 'TK':
            rows[d['type']] = d
    return rows


PLAN_TK = plan_rows()


def cost(tech, kind):
    """The mod's cost table at the technology's cost_col (TECH_PLAN_R7.tsv), x1 / x2 / x6."""
    return COST_BASE[int(PLAN_TK[tech]['cost_col'])] * MULT[kind]


# ------------------------------------------------------------------ XML value helpers (QF pattern)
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


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def culture_doubling(n):
    return [('CommerceChangeDoubleTimes', commerce(0, 0, 1000))] if n else []


WC, PC, MC, ST, AT = ('TECH_HZ_WATER_CLOCKS', 'TECH_HZ_PENDULUM_CLOCK', 'TECH_HZ_MARINE_CHRONOMETER',
                      'TECH_HZ_STANDARD_TIME', 'TECH_HZ_ATOMIC_TIMEKEEPING')
PORTS = ['BUILDING_HARBOR', 'BUILDING_PORT', 'BUILDING_COMMERCIAL_PORT', 'BUILDING_INTERNATIONAL_PORT',
         'BUILDING_OCEAN_ADMINISTRATION']

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
# type: (advisor, flavors, effect, quote_source, pedia, quote, strategy, icon brief)
TECHS = {}
TECHS[WC] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:5;FLAVOR_GROWTH:3;FLAVOR_RELIGION:2', '',
    'Vitruvius, De architectura IX.8.6 (about 30-15 BC), trans. M. H. Morgan, The Ten Books on Architecture (1914)',
    "A water clock measures time by the steady flow of water into or out of a vessel. The oldest one that survives is a "
    "stone vessel from the temple of Amun at Karnak in Egypt, made in the reign of Amenhotep III in the fourteenth "
    "century BC, and the star-watchers of Babylon timed the watches of the night by how much water ran out of a "
    "cylinder. Where the sundial fails, the water clock goes on: at night, indoors and under cloud, and it can measure "
    "out a fixed share of time. Persian villages divided the water of their qanats among the farmers by counting how "
    "often a small bowl filled and sank, and the Greek physician Herophilos carried a little clock to time his "
    "patients' pulse. In the third century BC Ctesibius of Alexandria made the rising water lift a float that turned "
    "toothed racks and wheels, so that his clocks moved figures and pointed to the hours by themselves. Clocks that "
    "regulate and move themselves lead on to the gears and automata of Ancient Machinery.",
    '"The hours are marked in these clocks on a column or a pilaster, and a figure emerging from the bottom points to '
    'them with a rod throughout the whole day." - Vitruvius',
    "Water Clocks brings the Water Master's Clock, which feeds and calms towns on fresh water, and the Water Clock of "
    "Ctesibius, a wonder for engineers; it opens the way to Ancient Machinery.",
    'A tall clay outflow water pot seen from the side, a thin silver stream running from a small hole near its base, '
    'hour lines scratched down its flank. Terracotta red, water blue, a touch of white for the stream.')
TECHS[PC] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:7;FLAVOR_PRODUCTION:3;FLAVOR_GOLD:2', '',
    'Galileo Galilei, letter to Giovanni Battista Baliani, 1 August 1639, trans. Stillman Drake, Galileo at Work '
    '(1978), pp. 399-401 (as given by Wikiquote, Galileo Galilei)',
    "Around 1602 Galileo Galilei found that a pendulum of a given length swings in very nearly the same time whether its "
    "swing is wide or narrow. In 1637, in his last years, he described to his son Vincenzo a mechanism that would keep a "
    "pendulum swinging, but it was only partly built. On Christmas Day 1656 the Dutch scientist Christiaan Huygens made the "
    "first working pendulum clock, and in 1657 Salomon Coster of The Hague began to build them under licence. The best "
    "clocks before it had erred by about a quarter of an hour a day; the pendulum brought that down to about a quarter of "
    "a minute. Clockmakers in France and England were soon fitting pendulums to old clocks, and the anchor escapement of "
    "about 1670 let a long, slow seconds pendulum swing in the tall longcase clock. Astronomers who had put the Sun at "
    "the centre of the heavens now had a clock fit to time them, and the measured second became a tool of Physics.",
    '"This we shall obtain from the marvelous property of the pendulum, which is that it makes all its vibrations, '
    'large or small, in equal times." - Galileo Galilei',
    "Pendulum Clock opens the Clockmaker's Workshop, which adds an engineer, gold and research wherever brass wares are "
    "at hand, and the Strasbourg Astronomical Clock; it leads on to Physics.",
    'A brass pendulum with a large round golden bob caught at the end of its swing, a faint arc of motion lines below '
    'it. Gold and brass on a deep blue ground.')
TECHS[MC] = (
    'ADVISOR_ECONOMY', 'FLAVOR_GOLD:6;FLAVOR_SCIENCE:4;FLAVOR_MILITARY:2', 'iGlobalForeignTradeModifier:10',
    'James Cook, A Voyage Towards the South Pole and Round the World (1777), vol. 1, book 1, at the Cape of Good '
    'Hope, late 1772 (Project Gutenberg ebook 15777)',
    "At sea, latitude can be read from the Sun or the Pole Star, but longitude is a matter of time: each hour by which "
    "local noon differs from noon at home means fifteen degrees east or west. A ship that carried home time with it "
    "could find its longitude, but no clock of the seventeenth century kept time on a rolling, damp deck. After a fleet "
    "was wrecked on the Scilly Isles in 1707, the Longitude Act of 1714 offered up to twenty thousand pounds for a "
    "practical method. John Harrison, a self-taught joiner from the north of England, spent decades on his timekeepers; the fourth, a large "
    "watch, was found only about five seconds slow after the voyage of 81 days to Jamaica in 1761 and 1762. James Cook "
    "carried a copy round the world and called it his never-failing guide. In the 1780s John Arnold and Thomas Earnshaw "
    "simplified the design, and by 1825 the Royal Navy issued chronometers routinely. Exact longitudes made the great "
    "surveys of Geodesy possible.",
    '"Mr Kendal\'s watch had answered beyond all expectation, by pointing out the longitude of this place to within '
    'one minute of time..." - James Cook',
    "Marine Chronometer makes trade with foreign partners more profitable, brings the Harbor Time Ball to your ports "
    "and lets you found the Worshipful Company of Clockmakers; it leads to Geodesy.",
    'A marine chronometer in its square brass-bound wooden box with the lid open: a white dial with black Roman '
    'numerals and blue steel hands. Warm mahogany, brass and white.')
TECHS[ST] = (
    'ADVISOR_ECONOMY', 'FLAVOR_PRODUCTION:5;FLAVOR_GOLD:4;FLAVOR_GROWTH:2', '',
    'Henry David Thoreau, Walden; or, Life in the Woods (1854), chapter "Sounds" (Project Gutenberg ebook 205)',
    "Until the railways came, every town kept its own time by the Sun, a few minutes ahead of the town to its west. "
    "Timetables made that intolerable. In November 1840 the Great Western Railway ran its trains on London time, in "
    "1847 the Railway Clearing House urged every British line to do the same, and from 1852 the Royal Observatory at "
    "Greenwich sent its time down the telegraph wires; Parliament made Greenwich time the legal time of Great Britain in "
    "1880. In North America, where dozens of railway times competed, the railways of the United States and Canada reset "
    "their clocks to five time zones on 18 November 1883, on a telegraph signal at noon. The engineer Sandford Fleming "
    "had proposed a world of hourly zones counted from a single meridian, and in October 1884 an international "
    "conference in Washington chose Greenwich as the prime meridian of the world. Precise, shared time became the "
    "discipline of factories and offices and the foundation of scientific Management.",
    '"...the farmers set their clocks by them, and thus one well conducted institution regulates a whole country." '
    '- Henry David Thoreau',
    "Standard Time puts time clocks in your factories, sells exact time to every business and raises the Royal "
    "Observatory at Greenwich; it is the doorway to Management.",
    'A round white railway station clock with a black frame and bold black hands at exactly twelve, hanging from a '
    'short iron bracket. Black, white and a touch of signal red.')
TECHS[AT] = (
    'ADVISOR_SCIENCE', 'FLAVOR_SCIENCE:8;FLAVOR_PRODUCTION:2;FLAVOR_MILITARY:2', '',
    '13th General Conference on Weights and Measures (CGPM), Resolution 1 (1967), definition of the second '
    '(BIPM, bipm.org/en/committees/cg/cgpm/13-1967/resolution-1)',
    "Every atom of a given kind absorbs and emits radiation at exactly the same frequencies, which makes atoms better "
    "pendulums than anything a clockmaker can cut. Physicists such as Isidor Rabi, who built atomic beam apparatus in "
    "the 1930s, proposed to keep time by them. A first prototype, steered by ammonia molecules, was shown in the United "
    "States in 1949, and in 1955 Louis Essen and Jack Parry at the National Physical Laboratory near London built the "
    "first practical caesium clock, which tuned a quartz oscillator to a microwave line of the caesium atom. Essen and "
    "William Markowitz of the United States Naval Observatory then measured that frequency against the astronomers' "
    "second, and in 1967 the General Conference on Weights and Measures redefined the second as a count of caesium "
    "oscillations. The same microwave physics produced the maser and then the Laser, and atomic clocks carried in orbit "
    "made Satellite Navigation possible, since a receiver finds its place by timing the signals of several satellites.",
    '"The second is the duration of 9 192 631 770 periods of the radiation corresponding to the transition between '
    'the two hyperfine levels of the ground state of the caesium 133 atom." - CGPM, 1967',
    "Atomic Timekeeping brings radio time signals that sharpen production and research, and the Teddington Caesium "
    "Clock; it leads to the Laser and to Satellite Navigation.",
    'A stylised atom - a small glowing orange nucleus with three electron orbits - set inside the round face of a '
    'clock with a single sweeping hand. Electric cyan and orange on dark navy.')

# ---------------------------------------------------------------- buildings
# key = Type without BUILDING_; kind REG / NW / WW; sizes = iCost Size/Count/Materials/Complexity
SPEC = []


def B(**k):
    SPEC.append(k)


# ------------------------------------------------------------------ Water Clocks (Ancient, cost column 31)
B(key='HZ_WATER_MASTERS_CLOCK', kind='REG', name="Water Master's Clock", tech=WC, adv='ADVISOR_GROWTH',
  sizes=(1, 1, 1, 1), gates=[('bFreshWater', 1)],
  eff=[('YieldChanges', yields(1))], props=[('CRIME', -5)], flav=[('GROWTH', 4), ('GOLD', 1)],
  summary='+1 food, -5 crime per turn; needs fresh water',
  pedia="In the dry country of Iran a village lived on the water of its qanat, the underground channel that brings water "
        "from the hills, and every shareholder owned a length of time in its flow. To keep the shares fair, towns from "
        "Yazd to Gonabad kept a water clock, the pengan or fenjan: a bowl with a small hole in its bottom, floating in "
        "a large pot of water. When the bowl filled, it sank; the keeper emptied it, set it floating again and dropped "
        "a pebble into a jar, and the pebbles told each farmer when his turn began and ended. The village elected the "
        "keeper, the mir ab or water master, and the clock was kept in an upper room with windows to east and west, so "
        "that sunrise and sunset could be seen. The water clock of Zibad was still in use in 1965.",
  strategy="Fair shares of water mean fuller fields and fewer quarrels: this city gains food and loses some crime. It "
           "needs fresh water.",
  icon='A large dark clay pot of water with a small copper bowl floating in it, a little jar of pebbles beside it. Earth '
       'brown, copper and water blue.',
  splash=None)

# ------------------------------------------------------------------ Pendulum Clock (Renaissance, cost column 55)
B(key='HZ_CLOCKMAKERS_WORKSHOP', kind='REG', name="Clockmaker's Workshop", tech=PC, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2), gates=[('Bonus', 'BONUS_BRASS_WARES')],
  eff=[('CommerceChanges', commerce(2, 2)), ('SpecialistCounts', specialists([('SPECIALIST_ENGINEER', 1)]))],
  props=[('EDUCATION', 3)], flav=[('PRODUCTION', 3), ('SCIENCE', 3), ('GOLD', 3)],
  summary='+2 gold, +2 research, 1 Engineer slot, +3 education; needs Brass Wares',
  pedia="Once the pendulum had made clocks worth trusting, clockmaking became one of the great precision trades of "
        "Europe. A clockmaker's shop cut its own brass wheels and steel pinions, filed escapements and springs, and "
        "made movement, dial and case fit together to a hair. In London the clockmakers had their own Company from "
        "1631, and Thomas Tompion, later its Master, made the two great pendulum clocks of the Royal Observatory in "
        "1676; his partner George Graham improved the escapement and the pendulum after him. Whole districts and "
        "valleys lived by the trade. Its skills did not stay in the clock trade: the gear-cutting engines, fine tools "
        "and habits of exact measurement of the clockmakers passed to the instrument makers and machine builders of "
        "the Industrial Revolution.",
  strategy="A clockmaker adds an engineer, gold and research to the city and raises its education. It needs brass "
           "wares, and several are needed before the Worshipful Company of Clockmakers can be founded.",
  icon='A clockmaker\'s bench seen close: an open brass clock movement with gear wheels, a pair of tweezers and a '
       'jeweller\'s loupe. Brass gold, steel grey, dark wood.',
  splash=None)

B(key='HZ_STRASBOURG_ASTRONOMICAL_CLOCK', kind='WW', name='Strasbourg Astronomical Clock', tech=PC, adv='ADVISOR_CULTURE',
  sizes=(2, 0, 2, 3), gates=[('iPrereqPopulation', 6), ('PrereqInCityBuildings', blist(['BUILDING_HZ_CLOCKMAKERS_WORKSHOP']))],
  eff=[('CommerceChanges', commerce(0, 4, 4))] + culture_doubling(1) +
      [('BuildingHappinessChanges', bhappy([('BUILDING_TOWNCLOCK', 1)]))],
  gp=('UNIT_SCIENTIST', 2), props=[('TOURISM', 5)], flav=[('CULTURE', 5), ('SCIENCE', 4)], nuke=True,
  summary='+4 research, +4 culture (doubles), +1 happy in every city with a Townclock, Great Scientist points; '
          "needs pop 6 and a Clockmaker's Workshop",
  pedia="The cathedral of Strasbourg has had an astronomical clock since the 1350s. The first, built between 1352 and "
        "1354, had a gilded cockerel that flapped its wings and crowed at noon; it is believed to be the oldest "
        "surviving automaton in the world. The second clock was finished in 1574 under the mathematician Conrad Dasypodius, with "
        "the Swiss clockmakers Isaac and Josias Habrecht and paintings by Tobias Stimmer; it showed the planets and the "
        "eclipses and turned a great celestial globe. It stopped around 1788. From 1838 to 1843 Jean-Baptiste "
        "Schwilgue, who had dreamed of it since boyhood, built the present clock with thirty workers. It keeps a "
        "perpetual calendar that works out the date of Easter, shows the true places of the Sun and the Moon, and "
        "every day at half past twelve the apostles file past Christ while the cockerel crows three times.",
  strategy="A clock that is also a calendar, an orrery and a show draws scholars and crowds: research, lasting culture "
           "and Great Scientists, and every Townclock you own makes its city happier. It needs a Clockmaker's Workshop.",
  icon='The tall carved and painted Renaissance case of the Strasbourg clock with its big calendar wheel and a golden '
       'cockerel crowing on top. Red, gold and stone grey.',
  splash='Inside the Gothic south transept of Strasbourg cathedral: the towering painted case of the astronomical '
         'clock, three storeys high, with its great calendar ring, planetary dial and celestial globe in front, a '
         'golden cockerel on the side tower spreading its wings. Small figures of the apostles pass before Christ in '
         'the top niche while a crowd of townspeople and children look up. Soft coloured light through stained glass; '
         'red, gold, deep blue and pink sandstone.')

# ------------------------------------------------------------------ Marine Chronometer (Renaissance, cost column 58)
B(key='HZ_HARBOR_TIME_BALL', kind='REG', name='Harbor Time Ball', tech=MC, adv='ADVISOR_ECONOMY',
  sizes=(2, 0, 1, 1), gates=[('bWater', 1), ('PrereqOrBuildings', blist(PORTS))],
  eff=[('iTradeRouteModifier', 10), ('DomainFreeExperiences', domain_xp([('DOMAIN_SEA', 2)]))],
  props=[], flav=[('GOLD', 4), ('MILITARY', 2)],
  summary='+10 percent trade route yield, +2 experience for ships built here; coastal, needs a harbor',
  pedia="A chronometer is only as good as the moment it was set by. In 1829 Robert Wauchope, a captain of the Royal "
        "Navy, put up the first modern time ball at Portsmouth: a large ball hoisted up a mast and dropped at an exact "
        "moment, so that every ship in the harbour could check its chronometer at a glance. In 1833 the Astronomer "
        "Royal John Pond fitted one to the Royal Observatory at Greenwich for the ships on the Thames, and it has "
        "dropped at one o'clock every afternoon since. Ports around the world copied it, from Lyttelton in New Zealand "
        "to the naval observatory of San Fernando near Cadiz, and from 1852 balls in Britain could be dropped by "
        "telegraph from the Greenwich clock. Radio time signals ended their working life, but some still drop every day.",
  strategy="Ships that know the exact time know where they are: trade routes of this port earn more, and ships built "
           "here start with extra experience. It needs a coast and a harbor.",
  icon='A large black ball halfway down a tall white mast on a harbour signal tower, motion lines above it. Black, '
       'white and sea blue.',
  splash=None)

B(key='HZ_CLOCKMAKERS_COMPANY', kind='NW', name='Worshipful Company of Clockmakers', tech=MC, adv='ADVISOR_ECONOMY',
  sizes=(1, 0, 0, 1),
  gates=[('PrereqAmountBuildings', amount([('BUILDING_HZ_CLOCKMAKERS_WORKSHOP', 3), ('BUILDING_HZ_WATER_MASTERS_CLOCK', 2)]))],
  eff=[('CommerceChanges', commerce(0, 0, 3)),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HZ_CLOCKMAKERS_WORKSHOP', (1, 1)),
                                               ('BUILDING_HZ_WATER_MASTERS_CLOCK', (1,))]))],
  gp=('UNIT_GREAT_ENGINEER', 1), props=[('EDUCATION', 10)], flav=[('GOLD', 5), ('SCIENCE', 3)], nuke=False,
  summary="capstone: every Clockmaker's Workshop +1 gold +1 research, every Water Master's Clock +1 gold; +3 culture, "
          "+10 education, Great Engineer points; needs 3 Clockmaker's Workshops and 2 Water Master's Clocks",
  pedia="From 1620 the clockmakers of London tried to form a guild of their own, against the opposition of the "
        "Blacksmiths' Company, and in 1631 King Charles I granted them a royal charter as the Master, Wardens and "
        "Fellowship of the Art and Mystery of Clockmaking, with power to regulate the trade in the City of London and "
        "for ten miles around. Thomas Tompion was its Master in 1703. Its motto is Tempus Rerum Imperator, time the "
        "ruler of all things. In 1813 the Company began a library and a collection of clocks and watches, thought to "
        "be the oldest of its kind; it is shown today in the Science Museum and includes the fifth marine timekeeper "
        "of John Harrison, although Harrison never belonged to the Company. It still awards a Tompion Medal and a "
        "Harrison Medal for the craft and science of timekeeping.",
  strategy="The guild that crowns the Hour: every Clockmaker's Workshop and Water Master's Clock in your realm earns "
           "more. It needs several of both, and it raises education and Great Engineers. A National Wonder.",
  icon='A heraldic shield with a gilded clock face under a royal crown, framed by a ribbon. Gold, black and crimson.',
  splash='The livery hall of a London guild in the eighteenth century: master clockmakers in dark coats and wigs '
         'gather around a long oak table covered with open clock and watch movements, a great longcase clock '
         'against the panelled wall, the Company\'s coat of arms with a clock face above the fireplace, and an '
         'apprentice holding up a finished watch to the candlelight. Warm wood browns, gold and crimson.')

# ------------------------------------------------------------------ Water Clocks wonder
B(key='HZ_CTESIBIUS_WATER_CLOCK', kind='WW', name='Water Clock of Ctesibius', tech=WC, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 1, 2), gates=[('iPrereqPopulation', 4), ('PrereqInCityBuildings', blist(['BUILDING_HZ_WATER_MASTERS_CLOCK']))],
  eff=[('CommerceChanges', commerce(0, 3, 2))] + culture_doubling(1) +
      [('SpecialistCounts', specialists([('SPECIALIST_ENGINEER', 1)]))],
  gp=('UNIT_GREAT_ENGINEER', 2), props=[('TOURISM', 3)], flav=[('SCIENCE', 5), ('PRODUCTION', 3)], nuke=True,
  summary="+3 research, +2 culture (doubles), 1 Engineer slot, Great Engineer points; needs pop 4 and a Water "
          "Master's Clock",
  pedia="Ctesibius lived in Alexandria in the third century BC. The Roman architect Vitruvius says he was the son of a "
        "barber and first showed his talent by hanging a mirror in his father's shop on a hidden counterweight. He "
        "went on to write the first treatises on compressed air, built pumps and invented the water organ, and he may "
        "have been the first head of the Museum of Alexandria. His water clocks were the marvels of their age. Water "
        "ran in through an opening bored in gold or in a gem, so that it would neither wear nor clog, and lifted a "
        "float; the float turned a toothed rack and drums, and these moved figures, turned cones, dropped pebbles and "
        "sounded trumpets, while a little figure pointed with a rod to the hours marked on a column. Two centuries "
        "later Vitruvius still described them in detail.",
  strategy="The birthplace of self-moving machinery brings research, culture that grows with age and Great Engineers "
           "to this city. It needs a Water Master's Clock.",
  icon='A tall Hellenistic water clock: a column with hour lines and a small bronze figure pointing to them with a rod, '
       'water trickling into a basin at its foot. Marble white, bronze and blue.',
  splash='A sunlit courtyard of the Museum of Alexandria: a tall marble water clock with a column of hour lines, a '
         'small bronze figure rising on a float and pointing with a rod, toothed bronze wheels visible behind a '
         'panel, little trumpets and turning figures on top. A young Greek engineer in a pale chiton adjusts the '
         'flow while scholars watch; the harbour and the lighthouse are glimpsed between columns. White marble, '
         'bronze, Mediterranean blue.')

# ------------------------------------------------------------------ Standard Time (Industrial, cost column 68)
B(key='HZ_FACTORY_TIME_CLOCK', kind='REG', name='Factory Time Clock', tech=ST, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 1), gates=[('PrereqInCityBuildings', blist(['BUILDING_FACTORY']))],
  eff=[('YieldModifiers', yields(0, 5)), ('iHappiness', -1)],
  props=[], flav=[('PRODUCTION', 6)],
  summary='+5 percent production, -1 happiness; needs a Factory',
  pedia="Standard time made it possible to say exactly when work began. On 20 November 1888 Willard Bundy, a jeweller "
        "of Auburn, New York, invented a time recorder in which every worker had his own key, so that each arrival "
        "and departure was recorded against the clock. A year later his brother Harlow set up a company to make them "
        "in quantity; in 1900 it joined two other makers of time recorders, and through further mergers the business "
        "grew into one of the great computing firms of the next century. Card machines followed, and clocking in "
        "entered the language. The time clock settled arguments over hours and wages, and it was also resented as the "
        "plainest sign of the rule of the clock over the working day.",
  strategy="Clocking in makes this city's factory work harder and longer, raising production, but the workers resent "
           "it and the city is a little less happy. It needs a Factory.",
  icon='A wall-mounted factory time clock with a round dial on top and a rack of paper time cards beside it. Oak brown, '
       'brass and cream.',
  splash=None)

B(key='HZ_TIME_SERVICE_OFFICE', kind='REG', name='Time Service Office', tech=ST, adv='ADVISOR_ECONOMY',
  sizes=(1, 0, 1, 1), gates=[('PrereqOrBuildings', blist(['BUILDING_TELEGRAPH_STATION', 'BUILDING_TELEPHONE_NETWORK']))],
  eff=[('CommerceChanges', commerce(3)), ('CommerceModifiers', commerce(1))],
  props=[], flav=[('GOLD', 5)],
  summary='+3 gold, +1 percent gold; needs a Telegraph Station or Telephone Network',
  pedia="Before radio, exact time travelled by wire. From 1852 the Royal Observatory at Greenwich sent its time "
        "signals down the telegraph, and from 1865 the United States Naval Observatory did the same. Other "
        "observatories went into the business: in 1869 Samuel Pierpont Langley's Allegheny Observatory in Pittsburgh "
        "began a regular time service for the Pennsylvania Railroad and for the city, and by the end of the century "
        "many American observatories sold a regional time signal. Railways, cities and businesses paid to "
        "have the beat of the observatory clock carried to them, and in 1883 the railways of North America set their "
        "new zone time by such a signal. Exact time had become something a city could buy.",
  strategy="Selling exact time to railways, banks and traders adds gold and makes this city's gold income grow. It "
           "needs a Telegraph Station or a Telephone Network.",
  icon='A brass telegraph key and a round wall clock joined by a coiled wire, a small spark at the key. Brass, black and '
       'white.',
  splash=None)

B(key='HZ_ROYAL_OBSERVATORY_GREENWICH', kind='WW', name='Royal Observatory, Greenwich', tech=ST, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 1, 2), gates=[('iPrereqPopulation', 8),
                             ('PrereqOrBuildings', blist(['BUILDING_OBSERVATORY', 'BUILDING_HZ_HARBOR_TIME_BALL']))],
  eff=[('CommerceChanges', commerce(0, 6, 3))] + culture_doubling(1) +
      [('GlobalBuildingExtraCommerces', gbec([('BUILDING_RAILROAD_STATION', (2,))]))],
  gp=('UNIT_SCIENTIST', 2), props=[('TOURISM', 4), ('EDUCATION', 10)], flav=[('SCIENCE', 5), ('GOLD', 4)], nuke=True,
  summary='+6 research, +3 culture (doubles), every Railroad Station +2 gold, Great Scientist points; needs pop 8 and '
          'an Observatory or a Harbor Time Ball',
  pedia="In 1675 King Charles II founded an observatory on the hill in Greenwich Park, to a design by Christopher Wren, "
        "and charged his first Astronomer Royal, John Flamsteed, with finding the longitude of places for the "
        "perfecting of navigation. Its two clocks by Thomas Tompion, with pendulums swinging once in four seconds, kept "
        "time to about seven seconds a day. From 1833 a time ball dropped from its roof at one o'clock so that ships "
        "on the Thames could set their chronometers, and from 1852 an electric master clock sent Greenwich time by "
        "telegraph across Britain and drove the clock at its gate. Its transit circle, set up by George Airy in 1851, "
        "marked the line that the International Meridian Conference of 1884 chose as the prime meridian of the "
        "world. The working observatory left Greenwich in the twentieth century, and the old buildings are now a "
        "museum.",
  strategy="Where the world's time begins: research, lasting culture and Great Scientists here, and every Railroad "
           "Station you own earns gold by Greenwich time. It needs an Observatory or a Harbor Time Ball.",
  icon='Flamsteed House on its hill with a red time ball on a mast above the octagon roof, a bright line running '
       'down the hill in front. Red brick, white stone, gold.',
  splash='Greenwich Park on a clear autumn afternoon: the red-brick Flamsteed House on its hilltop with the time ball '
         'on its mast just dropping at one o\'clock, the domes of the observatory behind. Visitors in Victorian dress '
         'gather at the gate clock, a brass meridian line runs across the courtyard, and far below on the Thames tall '
         'ships and steamers check their chronometers against the falling ball. Brick red, white stone, autumn gold.')

# ------------------------------------------------------------------ Atomic Timekeeping (Atomic, cost column 79)
B(key='HZ_RADIO_TIME_STATION', kind='REG', name='Radio Time Signal Station', tech=AT, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 1, 2), gates=[('PrereqOrBuildings', blist(['BUILDING_BROADCAST_TOWER', 'BUILDING_COMMUNICATION_TOWER',
                                                          'BUILDING_NETWORK_NODE']))],
  eff=[('YieldModifiers', yields(0, 5)), ('CommerceChanges', commerce(0, 2)), ('CommerceModifiers', commerce(0, 1))],
  props=[], flav=[('SCIENCE', 4), ('PRODUCTION', 3)],
  summary='+5 percent production, +2 research, +1 percent research; needs a Broadcast Tower or a later tower',
  pedia="Time signals have been sent by radio since 1905, at first above all for ships at sea. National stations "
        "followed: the British station at Rugby broadcast a time signal from the Royal Observatory from 1927, the MSF "
        "service began in 1950, and stations such as WWV in the United States and DCF77 in Germany now send out time "
        "taken from atomic clocks. Laboratories, broadcasters, railways and anyone with a receiver can set their clocks "
        "by them, and since the 1980s ordinary clocks and watches have set themselves by radio. A time station is a "
        "quiet place: a transmitter hall and a field of tall masts sending out a steady beat of pulses, one each "
        "second, day and night, with the date and the hour coded into the pattern.",
  strategy="Time sent through the air keeps every workshop and laboratory of this city in step, raising its "
           "production and research. It needs a Broadcast Tower or a later tower.",
  icon='Three tall radio masts with concentric signal arcs rising from them and a small clock face in the arcs. '
       'Steel grey, signal red and sky blue.',
  splash=None)

B(key='HZ_TEDDINGTON_CAESIUM_CLOCK', kind='WW', name='Teddington Caesium Clock', tech=AT, adv='ADVISOR_SCIENCE',
  sizes=(2, 0, 1, 3), gates=[('iPrereqPopulation', 10),
                             ('PrereqOrBuildings', blist(['BUILDING_ATOMIC_CLOCK', 'BUILDING_HZ_RADIO_TIME_STATION']))],
  eff=[('CommerceModifiers', commerce(0, 10)),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_ATOMIC_CLOCK', (0, 2))]))],
  gp=('UNIT_SCIENTIST', 2), props=[('TOURISM', 2), ('EDUCATION', 10)], flav=[('SCIENCE', 7)], nuke=True,
  summary='+10 percent research, every Atomic Clock +2 research, Great Scientist points; needs pop 10 and an Atomic '
          'Clock or a Radio Time Signal Station',
  pedia="In 1955 Louis Essen and Jack Parry switched on the first practical caesium clock at the National Physical "
        "Laboratory in Teddington, on the western edge of London. A beam of caesium atoms flew down a tube through a "
        "microwave field, and the apparatus found the frequency at which the atoms responded most strongly; that "
        "frequency, fixed by nature, was used to correct quartz clocks. American workers had shown that it could be "
        "done, but this was the first such clock built to keep time. Essen then worked with William Markowitz of the "
        "United States Naval Observatory to measure the caesium frequency against the astronomers' second, which was "
        "defined by the Earth's motion round the Sun. Their figure, 9,192,631,770 cycles, became the definition of the "
        "second in 1967, and it is still the number on which the world's clocks agree.",
  strategy="The atom's own second makes this city a centre of research, trains Great Scientists and adds research to "
           "every Atomic Clock you own. It needs an Atomic Clock or a Radio Time Signal Station.",
  icon='A long horizontal metal beam tube on a laboratory bench with a glowing blue line of atoms through it and a '
       'dial at one end. Steel, cyan and white.',
  splash='A 1950s physics laboratory at Teddington: a long horizontal caesium beam tube of polished metal on trestles, '
         'surrounded by racks of valve electronics with glowing dials and a pen recorder drawing a sharp peak. Two '
         'scientists in jackets and ties, one adjusting a knob, one checking a wall of quartz clocks, while a ghostly '
         'stream of tiny blue atoms is drawn flying through the tube. Cream walls, steel, warm valve orange and cyan.')

# ---------------------------------------------------------------- re-home proposals (verdicts of tools\rehome_check.py)
REHOME = [
    ('BUILDING_WATERCLOCK', 'building', 'TECH_WATERWHEELS', WC,
     'The Waterclock IS the water clock of the technology. rehome_check.py: VERDICT: SAFE-EARLIER (column 40 -> 31; '
     'its AND tech Calendar keeps it at column 35; nothing stranded; it still waits for an Aqueduct)'),
    ('BUILDING_TIME_ZONES', 'building', 'TECH_MANAGEMENT', ST,
     'Time Zones is the subject of Standard Time (railway time, zones, 1883-84). rehome_check.py: VERDICT: SAFE-EARLIER '
     '(column 69 -> 68.5; nothing stranded)'),
    ('BUILDING_ATOMIC_CLOCK', 'building', 'TECH_MODERN_PHYSICS', AT,
     'The Atomic Clock is the subject of Atomic Timekeeping. rehome_check.py: VERDICT: SAFE-LATER (nothing stranded) '
     '(column 76 -> 79)'),
]

# ---------------------------------------------------------------- great people names
GP = [
    ('UNIT_GREAT_ENGINEER', 'Ctesibius', 'Alexandrian inventor, died 222 BC; geared water clocks, pumps, the water organ (Vitruvius IX.8)'),
    ('UNIT_SCIENTIST', 'Yi Xing', 'Tang monk and astronomer, 683-727; with Liang Lingzan put the first known escapement into a water-driven celestial globe'),
    ('UNIT_SCIENTIST', 'Taqi al-Din', 'Ottoman astronomer, 1526-1585; built mechanical clocks for his Istanbul observatory and wrote on clockmaking'),
    ('UNIT_SCIENTIST', 'Conrad Dasypodius', 'Swiss mathematician of Strasbourg, 1532-1600; directed the second Strasbourg astronomical clock (1574)'),
    ('UNIT_GREAT_ENGINEER', 'Thomas Tompion', 'English clockmaker, 1639-1713; made the Greenwich observatory clocks (1676), Master of the Clockmakers 1703'),
    ('UNIT_GREAT_ENGINEER', 'George Graham', 'English clockmaker, 1673-1751; Tompion\'s partner, deadbeat escapement and mercury pendulum'),
    ('UNIT_GREAT_ENGINEER', 'John Harrison', 'English clockmaker, 1693-1776; the marine timekeepers H1-H5'),
    ('UNIT_SCIENTIST', 'John Flamsteed', 'first Astronomer Royal, 1646-1719'),
    ('UNIT_SCIENTIST', 'Nevil Maskelyne', 'fifth Astronomer Royal, 1732-1811; founded the Nautical Almanac'),
    ('UNIT_GREAT_ENGINEER', 'Jean-Baptiste Schwilgue', 'French clockmaker, 1776-1856; built the third Strasbourg astronomical clock (1838-1843)'),
    ('UNIT_GREAT_ENGINEER', 'Sandford Fleming', 'Scottish-Canadian railway engineer, 1827-1915; proposed worldwide standard time zones (1876-1879)'),
    ('UNIT_SCIENTIST', 'Louis Essen', 'English physicist, 1908-1997; built the first practical caesium clock with Jack Parry (1955)'),
]

HINTS = [
    "The Water Master's Clock needs fresh water, and the Worshipful Company of Clockmakers needs both Water Master's "
    "Clocks and Clockmaker's Workshops - so plan your river towns early if you want the Hour's guild.",
    "The Royal Observatory at Greenwich makes every Railroad Station you own earn gold, and the Strasbourg Astronomical "
    "Clock makes every Townclock a source of happiness.",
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


def building_xml(e):
    t = 'BUILDING_' + e['key']
    L = [('Type', t)]
    if e['kind'] == 'WW':
        L.append(('iMaxGlobalInstances', 1))
    elif e['kind'] == 'NW':
        L.append(('iMaxPlayerInstances', 1))
    L.append(('MapCategoryTypes', [('MapCategoryType', c) for c in EARTH]))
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
          ('iCostMaterialsModifier', s[2]), ('iCostComplexityModifier', s[3]), ('iHurryCostModifier', 100)]
    L += e['eff']
    if e.get('gp'):
        L += [('GreatPeopleUnitType', e['gp'][0]), ('iGreatPeopleRateChange', e['gp'][1])]
    L.append(('iAsset', {'WW': 10, 'NW': 6, 'REG': 4}[e['kind']]))
    L.append(('Flavors', flavors(e['flav'])))
    if e['kind'] == 'WW':
        L.append(('iConquestProb', 100))
    elif e['kind'] == 'NW':
        L.append(('bNeverCapture', 1))
    else:
        L.append(('iConquestProb', 75))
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


def text_entries():
    out = []
    for t in sorted(PLAN_TK, key=lambda x: float(PLAN_TK[x]['x_new'])):
        adv, fl, effx, qs, pedia, quote, strat, icon = TECHS[t]
        base = 'TXT_KEY_' + t
        out += [(base, PLAN_TK[t]['name']), (base + '_PEDIA', pedia), (base + '_QUOTE', quote), (base + '_STRATEGY', strat)]
    for e in SPEC:
        t = 'TXT_KEY_BUILDING_' + e['key']
        out += [(t, e['name']), (t + '_PEDIA', e['pedia']), (t + '_STRATEGY', e['strategy'])]
    return out


def main():
    missing = [t for t in PLAN_TK if t not in TECHS] + [t for t in TECHS if t not in PLAN_TK]
    if missing:
        sys.exit('techs not matching the plan: %s' % missing)
    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch TK (round 7 "Tapestry", thread "the Hour"): clocks and time - %d ordinary '
           'buildings, %d World Wonders, %d National Wonder -->' % (
               sum(1 for e in SPEC if e['kind'] == 'REG'), sum(1 for e in SPEC if e['kind'] == 'WW'),
               sum(1 for e in SPEC if e['kind'] == 'NW')),
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    write(os.path.join(TK, 'Modules', 'Horizons', 'Horizons_TK_CIV4BuildingInfos.xml'), '\n'.join(xml))

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
           'xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for k, v in text_entries():
        txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    write(os.path.join(TK, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_TK_CIV4GameText.xml'), '\n'.join(txt))

    rows = ['type\tadvisor\tflavors\teffects\tquote_source']
    for t in sorted(PLAN_TK, key=lambda x: float(PLAN_TK[x]['x_new'])):
        adv, fl, effx, qs = TECHS[t][:4]
        rows.append('\t'.join((t, adv, fl, effx, qs)))
    write(os.path.join(TK, 'techs_TK.tsv'), '\n'.join(rows) + '\n')

    art = ['id\tkind\tsubject\tbrief']
    for t in sorted(PLAN_TK, key=lambda x: float(PLAN_TK[x]['x_new'])):
        art.append('\t'.join(('hz_tech_' + t[len('TECH_HZ_'):].lower(), 'icon', PLAN_TK[t]['name'] + ' (technology)',
                              TECHS[t][7] + ' One bold object that reads at 48 pixels; no text.')))
    for e in SPEC:
        i = 'hz_' + e['key'][len('HZ_'):].lower()
        art.append('\t'.join((i, 'icon', e['name'], e['icon'] + ' Button icon: one bold silhouette, readable at 64 px; no text.')))
        if e['kind'] != 'REG':
            label = 'World Wonder' if e['kind'] == 'WW' else 'National Wonder'
            art.append('\t'.join((i, 'splash', e['name'], e['splash'] + ' %s splash; no readable text.' % label)))
    write(os.path.join(TK, 'art_TK.tsv'), '\n'.join(art) + '\n')

    rh = ['type\tkind\told_tech\tnew_tech\twhy'] + ['\t'.join(r) for r in REHOME]
    write(os.path.join(TK, 'rehome_TK.tsv'), '\n'.join(rh) + '\n')
    gp = ['unit\tname\tnote'] + ['\t'.join(r) for r in GP]
    write(os.path.join(TK, 'gp_names_TK.tsv'), '\n'.join(gp) + '\n')
    write(os.path.join(TK, 'hints_TK.json'), json.dumps(HINTS, indent=2) + '\n')

    print('written: %d buildings, %d text entries, %d art rows, %d re-homes, %d great-people names, %d hints'
          % (len(SPEC), len(text_entries()), len(art) - 1, len(REHOME), len(GP), len(HINTS)))
    for e in SPEC:
        print('  %-3s %-33s %-28s %6d  %s' % (e['kind'], e['key'], e['tech'], cost(e['tech'], e['kind']), e['summary']))


if __name__ == '__main__':
    main()
