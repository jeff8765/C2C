# -*- coding: ascii -*-
"""Generator for Horizons batch JS (round 14 "Cavalcade"): the thread "the Signal Box" - railway signalling.

    python gen_js.py

ONE table (below) holds every name, number and text of the batch. It writes (through emit_r14t.py):
  Modules\\Horizons\\Horizons_JS_CIV4BuildingInfos.xml        10 ordinary buildings, 2 World Wonders, capstone
  XML\\GameText\\Modules\\Horizons\\Horizons_JS_CIV4GameText.xml   buildings and the four texts of the 3 technologies
  techs_JS.tsv, _work\\art_JS.tsv
Prices: content\\r14\\tools\\cost_r14.py at every run (cost_col of plan\\techs_r14.tsv). Sources: _work\\notes_JS.md.
Edit here and re-run; never hand-edit the generated files. Shape after HZ\\staging\\RK\\_work\\gen_rk.py.
"""
import os, sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from emit_r14t import commerce, yields, blist, gbec, amount, specialists, report  # noqa: E402

BATCH, TITLE = 'JS', 'the Signal Box'
ROOT = os.path.dirname(HERE)

BS, ATC, VC = 'TECH_HZ_BLOCK_SIGNALLING', 'TECH_HZ_AUTOMATIC_TRAIN_CONTROL', 'TECH_HZ_VIRTUAL_COUPLING'
ORDER = [BS, ATC, VC]
ENG = 'SPECIALIST_ENGINEER'

# ====================================================================================== THE TABLE
# ---------------------------------------------------------------- technologies
TECHS = {}
TECHS[BS] = dict(
    adv='ADVISOR_ECONOMY', flavors='FLAVOR_PRODUCTION:4;FLAVOR_GOLD:4', effects='',
    quote_source='Charles Dickens, "No. 1 Branch Line. The Signal-Man", in Mugby Junction, the Christmas number of '
                 'All the Year Round, 1866; text of Project Gutenberg eBook 1289 (Three Ghost Stories), read 2026-12-05',
    pedia="The first railways kept trains apart by the clock: a train might follow another once five minutes had "
          "passed, and the driver was warned that the line ahead might not be clear. In 1842 William Fothergill Cooke "
          "proposed dividing a line into sections linked by the electric telegraph, with instruments that showed the "
          "state of each, and the railways took the idea up in the 1850s and 1860s. Under absolute block working only "
          "one train may be in a section at a time: the signalman offers it to the next box by bell code and may clear "
          "his signal only when the line is accepted as clear. In June 1856 John Saxby patented the interlocking of "
          "points and signals, so that no signal could show a route the points did not give. By 1872 the block system "
          "worked 44 percent of the lines in Britain. After eighty people died at Armagh on 12 June 1889, on a line "
          "still worked by the time interval, Parliament within two months empowered the Board of Trade to "
          "require block working, interlocking and continuous brakes on every passenger line.",
    quote='"To change that signal, to trim those lights, and to turn this iron handle now and then, was all he had to '
          'do under that head." - Charles Dickens, The Signal-Man',
    strategy="Block Signalling brings the Signal Box, the Interlocking Tower and the other buildings that keep trains "
             "apart, and the great lever frame of Severn Bridge Junction.",
    icon='A red-and-white semaphore signal arm raised on a tall post beside a single railway track. Red, white and '
         'iron grey.')
TECHS[ATC] = dict(
    adv='ADVISOR_SCIENCE', flavors='FLAVOR_SCIENCE:4;FLAVOR_PRODUCTION:4;FLAVOR_GOLD:2', effects='',
    quote_source='Karel Capek, R.U.R. (Rossum\'s Universal Robots), 1920, Act I (Domin), English version by Paul '
                 'Selver and Nigel Playfair (Doubleday, Page, 1923); text of Project Gutenberg eBook 59112, read '
                 '2026-12-05',
    pedia="A signal at danger only helps if the driver obeys it. In January 1906 the Great Western Railway laid ramps "
          "between the rails of its Henley branch that rang a bell in the cab at a clear signal and sounded a horn at "
          "a caution, though the driver still did the braking. Cab signalling brought the signal into the cab as a "
          "speed the train must keep. The Tokaido Shinkansen of 1964 ran too fast for a driver to read signals beside "
          "the track, so currents in the rails told each train the speed limit of its section, and the brakes were "
          "applied automatically if it went faster. Tokyo had run automatic operation on the Hibiya Line from 1961, "
          "and on 1 September 1968 the "
          "Victoria line in London opened with trains that drove themselves from station to station once the driver "
          "had closed the doors and pressed two start buttons. From the 1970s electronics and then computers took over "
          "both the safety and the driving, and in 1983 the light metro of Lille ran with no driver aboard.",
    quote='"All work will be done by living machines. Everybody will be free from worry and liberated from the '
          'degradation of labor." - Karel Capek, R.U.R.',
    strategy="Automatic Train Control brings the Power Signal Box, the Train Control Centre and the other "
             "buildings of a railway run by its own circuits, the VAL Metro of Lille and the Railway Signalling Works, "
             "the thread's crowning institution.",
    icon='A small driver\'s cab dial with a glowing speed needle and a green lamp, a stretch of track reflected in '
         'its glass. Green, black and steel.')
TECHS[VC] = dict(
    adv='ADVISOR_ECONOMY', flavors='FLAVOR_GOLD:5;FLAVOR_PRODUCTION:3', effects='',
    quote_source='Miguel A. Vaquero-Serrano, Francesco Borrelli and Jesus Felez, "A learning model predictive control for '
                 'virtual coupling in railroads", arXiv 2507.02383 (3 July 2025), second sentence of the abstract - an '
                 'honest epigraph from the research literature; cited by its title (no living person named in game)',
    pedia="A block system wastes track: a following train must stay a whole braking distance plus a section behind, "
          "as if the train ahead could stop dead. Moving-block signalling, mostly built to the standard for "
          "communications-based train control of 1999, lets the protected space travel with the train, but it still leaves room for a full stop. "
          "Virtual coupling is the next proposal. Trains talk to each other by radio, share their speed and braking "
          "many times a second, and follow at a relative braking distance, like the cars of one long train that is "
          "held together by no coupling at all. Convoys could split at a junction and join again on the main line, "
          "and a line could carry many more trains without new track. Railway researchers have simulated it for "
          "metros, regional lines and high-speed lines alike; the open questions are the reliability of the radio "
          "link, braking that differs from train to train, and how to prove such a system safe.",
    quote='"Virtual coupling is an emerging railroad technology that reduces the distance between trains to increase '
          'the capacity of the line." - A learning model predictive control for virtual coupling in railroads, 2025',
    strategy="Virtual Coupling brings the Convoy Control Centre, which takes over from the Train Control Centre and "
             "lets a railway city trade further.",
    icon='Three sleek trains running close nose to tail on one track, thin radio arcs linking them. Silver, blue '
         'and white.')

# ---------------------------------------------------------------- buildings
# key = Type without BUILDING_; kind REG / NW / WW; sizes = iCostSize/Count/Materials/Complexity modifiers
SPEC = []


def B(**k):
    SPEC.append(k)


SBOX, ITOWER, GANTRY, KEEPER, WORKS = (
    'BUILDING_HZ_SIGNAL_BOX', 'BUILDING_HZ_INTERLOCKING_TOWER', 'BUILDING_HZ_SEMAPHORE_GANTRY',
    'BUILDING_HZ_LEVEL_CROSSING_KEEPERS_HOUSE', 'BUILDING_HZ_SIGNAL_WORKS')
PSB, RELAY, TCC, HUMP, CONVOY = (
    'BUILDING_HZ_POWER_SIGNAL_BOX', 'BUILDING_HZ_RELAY_INTERLOCKING_ROOM', 'BUILDING_HZ_TRAIN_CONTROL_CENTRE',
    'BUILDING_HZ_MARSHALLING_YARD_TOWER', 'BUILDING_HZ_CONVOY_CONTROL_CENTRE')
# live stations a railway city has (any one; construction-only gate, PRIMER 4.1)
RAIL = ['BUILDING_RAILROAD_STATION', 'BUILDING_SUBWAY_STATION', 'BUILDING_HZ_HIGH_SPEED_RAIL_STATION',
        'BUILDING_MAGLEV_STATION']

# ------------------------------------------------------------------ Block Signalling (Industrial, cost_col 70)
B(key='HZ_SIGNAL_BOX', kind='REG', name='Signal Box', tech=BS, adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 1),
  gates=[('PrereqOrBuildings', blist(RAIL))],
  replaced_by=[PSB],  # review r14-rev-t4: no ObsoleteTech / ObsoletesToBuilding (DECISIONS_R14 26, no free hand-over)
  eff=[('YieldChanges', yields(0, 1)), ('CommerceChanges', commerce(3)), ('iTradeRouteModifier', 5)],
  props=[], flav=[('GOLD', 3), ('PRODUCTION', 2)],
  summary='+1 production, +3 gold, +5 percent trade route yield; needs a station; replaced by the Power Signal Box',
  pedia="A signal box is the small raised cabin from which a signalman works one block of the line. Inside stand a row "
        "of tall levers, a diagram of the tracks above them, and on a shelf the block instruments and their bells, "
        "linked by telegraph wire to the boxes on either side. A train is offered by a code of rings, accepted, and "
        "only then may the signal be cleared; when it has passed, the train-out-of-section bell frees the line again. "
        "The first box, built in 1843 at Bricklayers Arms junction in south London, gathered the levers of a junction "
        "under one roof. Tens of thousands followed, each with its fire, its desk and its register of trains, and "
        "for a century the boxman was the guardian of every train that passed his windows.",
  strategy="The signal box lets a railway city send more trains safely, adding gold, some production and a better "
           "yield from trade routes. The Power Signal Box replaces it.",
  icon='A small two-storey brick and timber cabin with large windows on the upper floor beside a railway line. Brick '
       'red, cream and green.',
  splash=None)

B(key='HZ_INTERLOCKING_TOWER', kind='REG', name='Interlocking Tower', tech=BS, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 2),
  gates=[('PrereqOrBuildings', blist(RAIL))],
  replaced_by=[RELAY],  # review r14-rev-t4: no ObsoleteTech / ObsoletesToBuilding (DECISIONS_R14 26)
  eff=[('YieldChanges', yields(0, 3)), ('CommerceChanges', commerce(1))],
  props=[], flav=[('PRODUCTION', 4), ('GOLD', 1)],
  summary='+3 production, +1 gold; needs a station; replaced by the Relay Interlocking Room',
  pedia="Interlocking is the rule that a signal cannot clear for a route unless every set of points along it lies the "
        "right way and is locked there. John Saxby patented a machine for it in June 1856: rods and tappets under the "
        "lever frame that make it physically impossible to pull a conflicting lever. In North America the building "
        "that housed such a frame was called an interlocking tower. By 1873 the London and North Western Railway "
        "alone worked 13,000 locking levers. Hydraulic and pneumatic machines followed in the 1880s, and in 1894 "
        "Siemens installed the first interlocking with electric point motors at Prerov in Moravia, so that one tower "
        "could command a whole station throat.",
  strategy="An interlocking tower lets a railway city work its junctions harder and adds production. The Relay "
           "Interlocking Room replaces it.",
  icon='A tall narrow wooden tower with a glazed top storey standing between diverging railway tracks. Brown, '
       'white and iron grey.',
  splash=None)

B(key='HZ_SEMAPHORE_GANTRY', kind='REG', name='Semaphore Gantry', tech=BS, adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 1),
  gates=[('PrereqOrBuildings', blist(RAIL))],
  eff=[('YieldChanges', yields(0, 0, 2)), ('CommerceChanges', commerce(1))],
  props=[], flav=[('GOLD', 3)],
  summary='+2 commerce, +1 gold; needs a station',
  pedia="The railway semaphore gave a driver an order he could read from far away: a pivoted arm that stood level for "
        "danger and dropped or rose for clear, with coloured glasses before a lamp for the night. Charles Hutton "
        "Gregory put up the first one about 1842 at New Cross on the London and Croydon Railway, and by 1870 it had "
        "beaten every other kind of signal across Britain and North America. Where many tracks ran side by side, the "
        "arms were mounted on a gantry, an iron bridge over the line with a post above each track, so that every "
        "driver saw his own signal. British arms were red with a white band for stop and yellow with a black chevron "
        "for caution, most of them four feet long.",
  strategy="A gantry of signals over a busy line adds commerce and gold to a railway city.",
  icon='A black iron bridge spanning several tracks, carrying a row of posts with red semaphore arms. Black, red '
       'and sky blue.',
  splash=None)

B(key='HZ_LEVEL_CROSSING_KEEPERS_HOUSE', kind='REG', name="Level Crossing Keeper's House", tech=BS,
  adv='ADVISOR_GROWTH', sizes=(1, 1, 1, 1),
  gates=[('PrereqOrBuildings', blist(RAIL))],
  eff=[('iHealth', 2)],
  props=[], flav=[('GROWTH', 3)],
  summary='+2 health; needs a station',
  pedia="Where a road crossed a railway on the level, the early companies built a small cottage beside the line and "
        "gave the family who lived there a pair of wide gates. When a train was due the keeper swung them across the "
        "road and stood guard until it had passed; at night a lamp hung on each gate. It was a dangerous post, and "
        "keepers and members of their families were killed when trains came with too little warning. Gated "
        "crossings kept straying cattle and wanderers off the line as well as keeping travellers off it. From the "
        "second quarter of the twentieth century barriers worked by hand or by electricity began to replace the "
        "gates, and later automatic half barriers and flashing lights made most keepers unnecessary.",
  strategy="A keeper at the crossing saves lives on the roads of a railway city and makes it healthier.",
  icon='A tiny brick cottage beside a railway crossing, a pair of white wooden gates closed across the road. Red '
       'brick, white and green.',
  splash=None)

B(key='HZ_SIGNAL_WORKS', kind='REG', name='Signal Works', tech=BS, adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 2),
  gates=[('PrereqOrBuildings', blist(RAIL))],
  eff=[('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(1, 1)), ('SpecialistCounts', specialists([(ENG, 1)]))],
  props=[('AIR_POLLUTION', 1)], flav=[('PRODUCTION', 3), ('SCIENCE', 2)],
  summary='+2 production, +1 gold, +1 research, 1 Engineer slot, air pollution 1; needs a station',
  pedia="Signalling became an industry of its own. In 1861 John Saxby left the London Brighton and South Coast "
        "Railway to make signalling apparatus at Haywards Heath, and the next year John Stinson Farmer joined him. "
        "Their works at Kilburn in London came to employ 3,000 people, and further works followed at Brussels and, "
        "from 1878, at Creil near Paris. A signal works made lever frames and their locking, signals and lamps, "
        "and the signal boxes themselves to standard designs: Saxby and Farmer's Type 5 box was built from 1876 to "
        "1898, and some still stand in service. The firm also built the first road traffic signal, in George Street "
        "in London in 1868, and much of the equipment it supplied stayed in use for most of the twentieth century.",
  strategy="A works that builds frames, signals and instruments adds production and a place for an engineer to a "
           "railway city. Two of them are needed for the Railway Signalling Works.",
  icon='A workshop bench with a half-assembled iron lever frame and a row of red-painted levers. Iron grey, red and '
       'warm wood.',
  splash=None)

B(key='HZ_SEVERN_BRIDGE_JUNCTION_SIGNAL_BOX', kind='WW', name='Severn Bridge Junction Signal Box', tech=BS,
  adv='ADVISOR_ECONOMY', sizes=(2, 0, 1, 2),
  gates=[('iPrereqPopulation', 8), ('PrereqOrBuildings', blist([SBOX, PSB]))],
  eff=[('YieldChanges', yields(0, 8)), ('CommerceChanges', commerce(6, 0, 3)), ('iTradeRoutes', 1),
       ('iTradeRouteModifier', 15), ('GlobalBuildingExtraCommerces', gbec([(SBOX, (1,))]))],
  gp=('UNIT_GREAT_ENGINEER', 2), props=[('TOURISM', 3)], flav=[('PRODUCTION', 5), ('GOLD', 4), ('CULTURE', 1)],
  summary='+8 production, +6 gold, +3 culture, +1 trade route, +15 percent trade route yield, every Signal Box +1 '
          'gold, Great Engineer points, tourism 3; needs pop 8 and a Signal Box (or Power Signal Box)',
  pedia="Five main lines of two rival companies, the Great Western and the London and North Western, converge at "
        "Shrewsbury, and just south-east of the station they meet in a tight triangle south of the River Severn. To "
        "work it the two companies jointly "
        "built Severn Bridge Junction signal box from 1902, an enlarged version of a North Western design of 1876: "
        "two storeys of red brick under a timber and glass operating floor and a roof of Welsh slate. Its frame holds "
        "180 levers in two sections. Since the 191-lever box at Spencer Street in Melbourne closed in 2011 it has "
        "been the largest mechanical signal box still at work anywhere. Two signallers still pull its levers around "
        "the clock for about 300 train movements a day, and the listed box was restored in 2020-21.",
  strategy="The largest working lever frame in the world adds production, gold, a trade route and Great Engineers, "
           "and every Signal Box you own earns more. It needs a Signal Box in the city.",
  icon='A very long, low red-brick signal box stretched along the inside of a curving railway triangle, a stone '
       'river bridge below it, its whole top floor one band of windows. Red brick, white frames and slate grey.',
  splash='Inside a long timber-floored signal box at Shrewsbury: a single row of 180 tall levers painted red, yellow, '
         'black and blue runs the whole length of the room under a track diagram, two signallers in shirtsleeves '
         'lean on levers with cloths in their hands, and through the windows trains cross a river bridge in morning '
         'light. Polished steel, red and yellow levers, warm wood and river grey.')

# ------------------------------------------------------------------ Automatic Train Control (Atomic, cost_col 84)
B(key='HZ_POWER_SIGNAL_BOX', kind='REG', name='Power Signal Box', tech=ATC, adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 2),
  gates=[('bPrereqPower', 1), ('PrereqOrBuildings', blist(RAIL))],
  eff=[('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(4)), ('iTradeRouteModifier', 10),
       ('iMaintenanceModifier', -10)],
  props=[], flav=[('GOLD', 5), ('PRODUCTION', 1)],
  summary='+2 production, +4 gold, +10 percent trade route yield, -10 percent maintenance; needs power and a station',
  pedia="Once points and signals were worked by electric motors, one building could command a whole district. The "
        "power signal box of the mid-twentieth century replaced dozens of lever cabins with a single control room: "
        "the signaller set a route by pressing a button at its entrance and another at its exit on an illuminated "
        "diagram of the tracks, and lights showed every train as it moved. The first such entrance-exit panel in "
        "Britain was installed in 1937 at Brunswick on the Cheshire Lines. In the floors below, rooms of relays did "
        "the work of the old mechanical locking, like a telephone exchange. Power working stretched the reach of one "
        "control point from a few hundred yards to several miles, and the lever cabins it closed were demolished or "
        "passed to the heritage railways.",
  strategy="A power signal box runs a whole district from one room, adding gold, trade route yield and lower "
           "upkeep. It replaces the Signal Box.",
  icon='A wide illuminated track diagram panel with rows of buttons and lines of tiny red and white lights. Dark '
       'blue, white and red.',
  splash=None)

B(key='HZ_RELAY_INTERLOCKING_ROOM', kind='REG', name='Relay Interlocking Room', tech=ATC, adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2),
  gates=[('bPrereqPower', 1), ('PrereqOrBuildings', blist(RAIL))],
  eff=[('YieldChanges', yields(0, 5)), ('CommerceChanges', commerce(0, 3))],
  props=[], flav=[('PRODUCTION', 4), ('SCIENCE', 2)],
  summary='+5 production, +3 research; needs power and a station',
  pedia="In an all-relay interlocking the safety rules of a station are built not in steel bars but in electric "
        "circuits. Thousands of relays, each a switch worked by a small electromagnet, sit in long racks and are "
        "wired into a logic that tests the state of every point, signal and track circuit before a route may be "
        "set. Before a lever or button can release anything else, the points must report back that they have really "
        "moved. The first all-relay interlocking was made in 1929, and from the 1930s such rooms replaced mechanical "
        "locking under the control panels of power signal boxes. From the late 1980s solid-state interlockings "
        "began to put the same logic into software on special control computers.",
  strategy="Racks of relays that cannot clear a wrong route add production and research to a powered railway city. "
           "It replaces the Interlocking Tower.",
  icon='A long aisle between tall grey cabinets packed with small clear-cased relays and coloured wiring. Grey, '
       'copper and amber.',
  splash=None)

B(key='HZ_TRAIN_CONTROL_CENTRE', kind='REG', name='Train Control Centre', tech=ATC, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 2),
  gates=[('bPrereqPower', 1), ('PrereqOrBuildings', blist(RAIL))],
  replaced_by=[CONVOY],
  eff=[('CommerceChanges', commerce(3, 1)), ('CommerceModifiers', commerce(10))],
  props=[], flav=[('GOLD', 5), ('SCIENCE', 1)],
  summary='+3 gold, +1 research, +10 percent gold; needs power and a station; replaced by the Convoy Control Centre',
  pedia="A train control centre runs a line whose trains drive themselves. On the Victoria line, opened in London in "
        "1968, coded currents in the rails told each train how fast it might go, and equipment on the train started, "
        "ran and stopped it at the next platform once the driver had closed the doors. When the Bay Area Rapid "
        "Transit system opened in 1972 it used complex electronic circuits and computer control for its daily "
        "running. In the control room, timetables, train positions and alarms come together on one wall of screens, "
        "and the controllers step in only when something goes wrong. With fewer stops and automatic running the Victoria "
        "line ran faster trains than the older lines of the Underground, and the same equipment kept them a safe "
        "distance apart.",
  strategy="A centre that runs a line of self-driving trains adds gold and a bonus to gold in a powered railway "
           "city. The Convoy Control Centre replaces it.",
  icon='A dim control room with a curved wall of screens showing a coloured line map and a lone controller at a '
       'desk. Dark blue, cyan and orange.',
  splash=None)

B(key='HZ_MARSHALLING_YARD_TOWER', kind='REG', name='Marshalling Yard Tower', tech=ATC, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 2),
  gates=[('bPrereqPower', 1), ('PrereqOrBuildings', blist(RAIL))],
  eff=[('YieldModifiers', yields(0, 10)), ('CommerceChanges', commerce(3))],
  props=[('AIR_POLLUTION', 1)], flav=[('PRODUCTION', 4), ('GOLD', 2)],
  summary='+10 percent production, +3 gold, air pollution 1; needs power and a station',
  pedia="Freight wagons arrive in mixed trains and must leave in new ones sorted by destination. In a hump yard a "
        "locomotive pushes a train slowly over a small artificial hill; the wagons are uncoupled at the crest and roll "
        "by gravity into the fan of sorting tracks below, each switched onto its own road. Germany built its first "
        "hump at Leipzig in 1858 and France at Saint-Etienne in 1863. In the twentieth century powered retarders "
        "gripping the wheels replaced the men who threw brake skates under them, and from the control tower above "
        "the hump an operator, later a computer, set the points and braked each cut. Such a yard can sort several "
        "thousand wagons a day.",
  strategy="A tower that sorts the freight of a whole region adds a bonus to production and some gold to a powered "
           "railway city.",
  icon='A glass-walled control tower on stilts overlooking a wide fan of railway tracks full of freight wagons. Glass '
       'blue, rust brown and grey.',
  splash=None)

B(key='HZ_VAL_METRO_OF_LILLE', kind='WW', name='VAL Metro of Lille', tech=ATC, adv='ADVISOR_ECONOMY',
  sizes=(2, 0, 2, 3),
  gates=[('bPrereqPower', 1), ('iPrereqPopulation', 10), ('PrereqOrBuildings', blist([TCC, CONVOY]))],
  eff=[('YieldChanges', yields(0, 8)), ('CommerceChanges', commerce(10, 8)), ('CommerceModifiers', commerce(15)),
       ('iHappiness', 2), ('GlobalBuildingExtraCommerces', gbec([(TCC, (2,))]))],
  gp=('UNIT_GREAT_ENGINEER', 2), props=[], flav=[('GOLD', 5), ('PRODUCTION', 3), ('SCIENCE', 2)], nuke=True,
  summary='+8 production, +10 gold, +8 research, +15 percent gold, +2 happiness, every Train Control Centre +2 '
          'gold, Great Engineer points; needs power, pop 10 and a Train Control Centre (or Convoy Control Centre)',
  pedia="In the 1970s the planners of Lille chose a new kind of light metro for their city: short rubber-tyred trains "
        "with no driver, run entirely by automatic train control, behind glass doors at every platform. The system "
        "was called VAL, for light automatic vehicle. Building began in 1978, and on 25 April 1983 the first section "
        "opened between Quatre Cantons and Republique, the first line of the VAL type anywhere; Kobe's Port Island "
        "Line had run without drivers since 1981. Line 1 was finished in 1984 and line 2, to Roubaix and Tourcoing, "
        "opened from 1989 and reached the Belgian border in 2000. Both lines have platform doors at every station, "
        "and at the busiest hours a train arrives every 66 seconds.",
  strategy="A driverless metro brings gold, research, a bonus to gold, contentment and Great Engineers, and every "
           "Train Control Centre you own earns more. It needs power and a Train Control Centre in the city.",
  icon='A short white rubber-tyred driverless train gliding into a station behind a row of glass platform doors. '
       'White, glass green and grey.',
  splash='A bright underground station in Lille in 1983: a short white two-car driverless train with a rounded front '
         'and no cab glides in behind a wall of glass platform doors, while passengers in 1980s coats wait and a '
         'red station sign glows on the curved concrete wall. White, glass green, concrete grey and red.')

B(key='HZ_CAPSTONE_SIGNAL_BOX', kind='NW', name='Railway Signalling Works', tech=ATC, adv='ADVISOR_ECONOMY',
  sizes=(1, 0, 0, 2),
  gates=[('PrereqAmountBuildings', amount([(WORKS, 2), (GANTRY, 2)])), ('bForceNoPrereqScaling', 1)],
  # capstone pass (DECISIONS_R14 23 / 25): investment counting copies = 3210 + 2 x 870 + 2 x 870 = 6690,
  # bar 1.5 x 5.24 x 6.690 = 52.6; the thread's per-copy rewards doubled, Great Engineer 2, +2 production
  eff=[('YieldChanges', yields(0, 2)),
       ('GlobalBuildingExtraCommerces', gbec([(SBOX, (2,)), (PSB, (2,)), (WORKS, (0, 2)), (RELAY, (0, 2))]))],
  gp=('UNIT_GREAT_ENGINEER', 2), props=[], flav=[('PRODUCTION', 4), ('GOLD', 3), ('SCIENCE', 2)],
  summary='capstone: every Signal Box and Power Signal Box +2 gold, every Signal Works and Relay Interlocking Room +2 '
          'research, +2 production, Great Engineer points; needs 2 Signal Works and 2 Semaphore Gantries (not scaled '
          'by map size)',
  pedia="For a century railway signals were made by a few specialist firms. Saxby and Farmer, the partnership "
        "John Saxby and John Stinson Farmer formed in 1862, grew into the largest of them, with works at Kilburn, "
        "Brussels and Creil, and from the 1860s to the 1880s it led the trade. In 1920 it was joined with the "
        "Westinghouse Brake Company and Evans O'Donnell in the Westinghouse Brake and Saxby Signal Company, whose "
        "works of about 35 acres at Chippenham in Wiltshire made brakes, signals and rectifiers for most of the "
        "twentieth century. A "
        "national signal works of this kind drew the standards of a whole railway system: the pattern of every "
        "lever, lamp and relay, the rules of every interlocking, and the engineers who carried them from the drawing "
        "office to the lineside.",
  strategy="The national signal works makes every signal box, signal works and relay room you own more valuable and "
           "brings Great Engineers. It needs two Signal Works and two Semaphore Gantries in your empire.",
  icon='A large brick factory with a tall chimney beside a railway, a giant semaphore signal standing at its gate. '
       'Brick red, iron grey and signal red.',
  splash='A vast workshop hall in Wiltshire around 1925: under a sawtooth glass roof, fitters in flat caps assemble '
         'long iron lever frames and stacks of semaphore arms painted red and yellow, a travelling crane carries a '
         'finished frame overhead, and a works locomotive waits at the open doors. Iron grey, signal red and yellow, '
         'daylight through dusty glass.')

# ------------------------------------------------------------------ Virtual Coupling (Nanotech, cost_col 106)
B(key='HZ_CONVOY_CONTROL_CENTRE', kind='REG', name='Convoy Control Centre', tech=VC, adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 2),
  gates=[('bPrereqPower', 1), ('PrereqOrBuildings', blist(RAIL))],
  eff=[('CommerceChanges', commerce(8, 3)), ('CommerceModifiers', commerce(15)), ('iTradeRoutes', 1),
       ('iTradeRouteModifier', 15)],
  props=[], flav=[('GOLD', 6), ('SCIENCE', 1)],
  summary='+8 gold, +3 research, +15 percent gold, +1 trade route, +15 percent trade route yield; needs power and a '
          'station; replaces the Train Control Centre',
  pedia="A convoy control centre would run a railway on which trains are coupled by radio, not by steel. Each train "
        "reports its position, speed and braking power to the trains around it many times a second, and the centre "
        "lets them close up to a relative braking distance, form convoys on the busy trunk and part again at the "
        "junctions without stopping. Its controllers watch the convoys as one moving map and judge when the radio "
        "link or the weather calls for wider gaps. Research groups have simulated such control for metros, regional "
        "lines and high-speed lines; no line yet runs this way, and the proof that it is safe is the hardest part "
        "of the proposal.",
  strategy="A centre that couples trains by radio lets a railway city carry far more traffic, adding gold, a bonus "
           "to gold, a trade route and better trade. It replaces the Train Control Centre.",
  icon='A large holographic map table showing three trains linked by glowing lines, controllers standing around it. '
       'Deep blue, cyan and white.',
  splash=None)

# ---------------------------------------------------------------- plan rows changed (shown by the coverage check)
PLAN_CHANGES = {}

if __name__ == '__main__':
    report(sys.modules[__name__])
