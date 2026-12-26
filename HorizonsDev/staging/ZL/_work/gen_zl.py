# -*- coding: ascii -*-
"""Generator for Horizons batch ZL (round 14 "Cavalcade", Part II infill F4 = Atomic): 40 ordinary Earth buildings on
existing pack technologies that had too few (plan: content/r14/plan/infill_r14.tsv rows F4).

    python gen_zl.py

ONE table (below) holds every name, number and text. It writes
  Modules/Horizons/Horizons_ZL_CIV4BuildingInfos.xml, XML/GameText/Modules/Horizons/Horizons_ZL_CIV4GameText.xml, art_ZL.tsv
Prices: content/r14/tools/cost_r14.py price('REG', tech) at every run (house rule at the tech's cost_col).
Shape: the ordinary entries of HZ/staging/RK (gen_rk.py / emit_rk.py) and the live neighbours on each technology
(_work/neigh_F4.txt, printed by _work/neigh.py). Edit here and re-run; never hand-edit the generated files.
"""
import os, sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BATCH = 'ZL'
TITLE = 'F4 Atomic'
R14 = os.path.dirname(os.path.dirname(ROOT))
sys.path.insert(0, os.path.join(R14, 'tools'))
import cost_r14 as C  # noqa: E402


def cost(e):
    p = C.price('REG', e['tech'])
    if p is None:
        raise KeyError('no price for %s' % e['tech'])
    return int(p)


# ------------------------------------------------------------------ XML value helpers (RK pattern)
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


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


def terrains(items):
    return ('raw', [('PrereqTerrain', [('TerrainType', t), ('bPrereqTerrain', 1)]) for t in items])


def domain_xp(dom, n):
    return ('raw', [('DomainFreeExperience', [('DomainType', dom), ('iExperience', n)])])


def ucombat_prod(uc, n):
    return ('raw', [('UnitCombatProdModifier', [('UnitCombatProd', uc), ('iUnitCombatProdModifier', n)])])


POWER = ('bPrereqPower', 1)
WATER = ('bWater', 1)
DRY = ('PrereqOrTerrain', terrains(['TERRAIN_DESERT', 'TERRAIN_DUNES', 'TERRAIN_SCRUB']))
# live gate lists, copied from the live neighbours named in notes_ZL.md section 2
AIRPORT_LINE = ['BUILDING_AIRPORT', 'BUILDING_COMMERCIAL_AIRPORT', 'BUILDING_AIRFIELD', 'BUILDING_MILITARY_AIRBASE',
                'BUILDING_AEROSPACE_COMPLEX']                       # Air Mail Service, Aerodrome Control Tower
HOSPITAL_LINE = ['BUILDING_HOSPITAL', 'BUILDING_MEDICAL_CLINIC', 'BUILDING_HEALTHCARE_MEGACOMPLEX']   # Burns Unit
FACTORY_LINE = ['BUILDING_FACTORY', 'BUILDING_MANUFACTURING_DISTRICT']                              # Record Pressing Plant
LAB_LINE = ['BUILDING_PHYSICS_LAB', 'BUILDING_LABORATORY']                                           # Crystal Growth Laboratory
ZOO_LINE = ['BUILDING_RANGER_STATION', 'BUILDING_ZOO', 'BUILDING_HZ_ZOOLOGICAL_STATION']            # Ethology Field Station
NET_LINE = ['BUILDING_TELEPHONE_NETWORK', 'BUILDING_COMPUTER_NETWORK']                              # Packet Exchange
MASK_LINE = ['BUILDING_HZ_PHOTOMASK_SHOP', 'BUILDING_ELECTRONICS_MANUFACTURING_DISTRICT']           # Photomask Shop -> EMD

T = dict((k, 'TECH_HZ_' + k) for k in (
    'ROCK_AND_ROLL DESERT_RECLAMATION EARTHQUAKE_ENGINEERING PLATE_TECTONICS PACKET_SWITCHING PARTICLE_PHYSICS AIRLINES '
    'DNA_SEQUENCING ETHOLOGY ATMOSPHERIC_CHEMISTRY AIR_TRAFFIC_CONTROL SOLID_STATE_PHYSICS GAS_DISCHARGE_LAMPS '
    'OFFSHORE_ENGINEERING HELIOPHYSICS PHOTOLITHOGRAPHY STRATOSPHERIC_BALLOONING COGNITIVE_SCIENCE VIDEOTAPE '
    'NATIONAL_ACCOUNTS FISHERIES_MANAGEMENT COASTAL_ENGINEERING DIAMOND_SYNTHESIS MEGA_EVENTS PLASTIC_SURGERY GAME_THEORY '
    'COMPARATIVE_PLANETOLOGY OCCUPATIONAL_SAFETY BUILDING_WITH_NATURE CONSUMER_PROTECTION ALBEDO_MODIFICATION '
    'OPINION_POLLING SOLID_PROPELLANTS FAMILY_PLANNING DIGITAL_IMAGING SOLID_STATE_LIGHTING').split())

# ====================================================================================== THE TABLE
SPEC = []
# plan rows removed for cause (reviewer r14-rev-f, 2026-12-05); verify_zl.py reports them instead of MISSING
DROPPED = {
    'Transistor Plant': 'duplicates the live core Factory (Transistors) (TECH_ELECTRONICS, col 100, same Factory gate and '
                        'the same retirement into the Electronics Manufacturing District); claim released',
}


def B(**k):
    k.setdefault('props', [])
    k.setdefault('once', [])
    k.setdefault('obs', None)
    k.setdefault('sizes', (1, 1, 1, 1))
    SPEC.append(k)


# ---------------------------------------------------------------- Rock and Roll (col 102)
B(key='HZ_REHEARSAL_ROOMS', name='Rehearsal Rooms', tech=T['ROCK_AND_ROLL'], adv='ADVISOR_CULTURE',
  gates=[POWER],
  eff=[('CommerceChanges', commerce(0, 0, 3)), ('iHappiness', 1)],
  flav=[('CULTURE', 4), ('GOLD', 1)],
  summary='+1 happiness, +3 culture; needs power',
  pedia="A band needs somewhere loud to practise, and a flat or a family home is rarely it. Rehearsal rooms are "
        "soundproofed rooms let by the hour or the month, often in old warehouses, basements and railway arches of "
        "the inner city, where amplifiers, drums and voices can be as loud as they need to be without troubling "
        "neighbours or landlords. Many also hire out backline equipment and can record a rough demo. For the "
        "musicians they are a workshop and a meeting place, where songs are written and arranged, new members tried "
        "out and a set polished before it meets an audience. Cities that lose such rooms to rising rents often "
        "find their local music scenes thinning out with them.",
  strategy="Soundproofed rooms for local bands add culture and a little happiness to a powered city.",
  icon='A small soundproofed room with foam-covered walls, a drum kit and an electric guitar leaning on an '
       'amplifier. Dark grey foam, red drum shell and warm lamp light.')

# ---------------------------------------------------------------- Desert Reclamation (col 108)
B(key='HZ_DRIP_IRRIGATION_FARM', name='Drip Irrigation Farm', tech=T['DESERT_RECLAMATION'], adv='ADVISOR_GROWTH',
  gates=[DRY],
  eff=[('YieldChanges', yields(2)), ('CommerceChanges', commerce(-1))],
  flav=[('GROWTH', 5), ('GOLD', 1)],
  summary='+2 food, -1 gold; needs desert, dunes or scrub near the city',
  pedia="Drip irrigation lets water fall a drop at a time onto the roots of each plant, through a network of pipes, "
        "tubes and small emitters, so that little is lost to evaporation or runoff. Buried clay pots served the same "
        "purpose in China as early as the first century BC, but the modern method was born in Israel: Simcha Blass "
        "and his son developed a plastic emitter, set up the first experimental system in 1959, and in "
        "1964 partnered with Kibbutz Hatzerim in the Negev to make it. In the Arava desert it was shown that "
        "vegetables could be grown this way even with saline water. Drip lines now water orchards, vineyards, "
        "greenhouses and row crops on dry land around the world.",
  strategy="Farming dry land drop by drop adds food to a city with desert, dunes or scrub around it, at a small cost "
           "in gold.",
  icon='Long rows of green seedlings in pale desert sand, each fed by a thin black hose with a single drop of water '
       'at its tip. Sand beige, black and bright green.')

B(key='HZ_DUNE_FIXATION_STATION', name='Dune Fixation Station', tech=T['DESERT_RECLAMATION'], adv='ADVISOR_GROWTH',
  gates=[DRY],
  eff=[('YieldChanges', yields(1)), ('iHealth', 1)],
  props=[('AIR_POLLUTION', -5)],
  flav=[('GROWTH', 4)],
  summary='+1 food, +1 health, air pollution -5; needs desert, dunes or scrub near the city',
  pedia="Moving dunes bury fields, roads and railways. A dune fixation station holds them still. Its workers set "
        "fences of straw, brush or wooden slats across the sand to break the wind and trap drifting grains, then sow "
        "hardy grasses and shrubs behind them, until the surface is bound by roots and a crust of microbes. The most famous "
        "station stands at Shapotou in Ningxia, China, at the southern edge of the Tengger Desert on the banks of the "
        "Yellow River, where dunes had to be stabilised to keep sand off the Baotou-Lanzhou railway. Ground fixed "
        "there in the 1950s now grows fruit and vines.",
  strategy="Planting grids of straw and grass on moving sand adds a little food and health and keeps dust out of the "
           "air of a city near the desert.",
  icon='A sand dune crossed by rows of low straw fences with small green shrubs behind them, a railway line '
       'at its foot. Golden sand, straw yellow and green.')

# ---------------------------------------------------------------- Earthquake Engineering (col 108)
B(key='HZ_SEISMIC_RETROFIT_OFFICE', name='Seismic Retrofit Office', tech=T['EARTHQUAKE_ENGINEERING'],
  adv='ADVISOR_GROWTH',
  gates=[],
  eff=[('CommerceChanges', commerce(-2)), ('iHealth', 1)],
  once=[('FLAMMABILITY', -10)], props=[('HZ_PREPAREDNESS', 4)],
  flav=[('GROWTH', 3), ('PRODUCTION', 1)],
  summary='+1 health, -2 gold, flammability -10, preparedness 4',
  pedia="Building codes change after every great earthquake, but the buildings already standing do not change with "
        "them. A seismic retrofit office surveys a city's older stock, above all unreinforced brick and stone, and "
        "orders and checks the work that makes it safer: steel frames and new concrete walls tied into old masonry, "
        "braced chimneys and parapets, stronger joints, and for a few precious buildings base isolation, which sets "
        "the whole structure on bearings that let the ground move beneath it. Each disaster teaches a new lesson; "
        "the Northridge earthquake of 1994 showed that even welded steel frames of recent design could crack at "
        "their joints.",
  strategy="Strengthening old buildings against earthquakes makes a city healthier and better prepared for disaster, "
           "at a small cost in gold.",
  icon='An old brick building wrapped in a diagonal cross of new steel bracing, a crack in the ground at its foot. '
       'Brick red, steel grey and dust brown.')

# ---------------------------------------------------------------- Plate Tectonics (col 108)
B(key='HZ_CORE_REPOSITORY', name='Core Repository', tech=T['PLATE_TECTONICS'], adv='ADVISOR_SCIENCE',
  gates=[('PrereqOrBuildings', blist(['BUILDING_GEOLOGY_LAB', 'BUILDING_UNIVERSITY']))],
  eff=[('CommerceChanges', commerce(-2, 4))],
  props=[('EDUCATION', 3)],
  flav=[('SCIENCE', 4)],
  summary='+4 research, -2 gold, education 3; needs a Geology Lab or University',
  pedia="A drill core is a cylinder of rock or mud cut from deep below the sea floor, and once studied it is kept, "
        "split lengthwise, labelled and boxed in cold rooms so that later scientists can sample it again. The Deep Sea "
        "Drilling Project, run from 1968 to 1983 with the drilling ship Glomar Challenger, brought up cores that "
        "gave decisive support to sea-floor spreading and the theory of plate tectonics. Its cores, and those of the "
        "ocean drilling programmes that followed it, are stored in three repositories, in the United States, "
        "Germany and Japan, where researchers still come to read the history of oceans and climates in their layers.",
  strategy="Keeping the cores of deep drilling adds research and education to a city with a Geology Lab or a "
           "University.",
  icon='Long split cylinders of striped grey and brown rock lying side by side in shallow boxes on a steel shelf. '
       'Grey, ochre and cold blue light.')

# ---------------------------------------------------------------- Packet Switching (col 108)
B(key='HZ_NETWORK_OPERATIONS_CENTRE', name='Network Operations Centre', tech=T['PACKET_SWITCHING'],
  adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 2),
  gates=[POWER, ('PrereqOrBuildings', blist(NET_LINE))],
  eff=[('CommerceChanges', commerce(3, 3))],
  flav=[('GOLD', 3), ('SCIENCE', 3)],
  summary='+3 gold, +3 research; needs power and a Telephone Network or Computer Network',
  pedia="A network operations centre is the room from which a telephone, computer or satellite network is watched "
        "and kept running. Operators sit before walls of status displays showing traffic, faults and alarms across "
        "the whole system, and dispatch repairs or reroute traffic before customers notice a failure. One of the "
        "earliest was a network control centre opened in New York in 1962, with status boards showing the state of the "
        "most important long-distance switches in real time; a modernised centre replaced it in 1977. Utilities, "
        "universities and governments followed, and large organisations keep a second centre far away in case the "
        "first is lost.",
  strategy="Watching over the city's data network adds gold and research to a powered city with a telephone or "
           "computer network.",
  icon='A dark control room with a curved wall of glowing screens showing network maps, a row of operators at desks '
       'in front. Deep blue, green lines and amber alarms.')

# ---------------------------------------------------------------- Particle Physics (col 113)
B(key='HZ_CYCLOTRON_LABORATORY', name='Cyclotron Laboratory', tech=T['PARTICLE_PHYSICS'], adv='ADVISOR_SCIENCE',
  sizes=(1, 1, 1, 2),
  gates=[POWER, ('PrereqOrBuildings', blist(LAB_LINE))],
  eff=[('CommerceChanges', commerce(0, 4)), ('iHealth', 1)],
  props=[('EDUCATION', 3)],
  flav=[('SCIENCE', 4), ('GROWTH', 1)],
  summary='+4 research, +1 health, education 3; needs power and a Physics Lab or Laboratory',
  pedia="In a cyclotron, charged particles spiral outwards between the poles of a great electromagnet, gaining "
        "energy each time they cross a gap between two hollow electrodes. Ernest Lawrence conceived it at the "
        "University of California, Berkeley, in 1929; with M. Stanley Livingston he had a working machine on 2 "
        "January 1931, and he patented it in 1932. His Radiation Laboratory built ever larger cyclotrons through the "
        "1930s, and Lawrence received the Nobel Prize in Physics in 1939. Cyclotron beams soon made new isotopes, and "
        "today about 1,500 cyclotrons produce radionuclides for medicine, among them the fluorine-18 used in PET "
        "scans.",
  strategy="A laboratory around a cyclotron adds research, education and a little health from medical isotopes to a "
           "powered city with a physics laboratory.",
  icon='A squat round electromagnet with two huge copper coils and a flat vacuum chamber between its poles, wires '
       'trailing. Copper, dark iron and violet glow.')

# ---------------------------------------------------------------- Airlines (col 113)
B(key='HZ_AIR_FREIGHT_TERMINAL', name='Air Freight Terminal', tech=T['AIRLINES'], adv='ADVISOR_ECONOMY',
  gates=[('PrereqOrBuildings', blist(AIRPORT_LINE))],
  eff=[('iTradeRoutes', 1), ('CommerceChanges', commerce(2))],
  props=[('AIR_POLLUTION', 2)],
  flav=[('GOLD', 4)],
  summary='+1 trade route, +2 gold, air pollution 2; needs an Airport (or a later airfield or airport)',
  pedia="An air freight terminal is the warehouse of an airport: a long shed beside the apron where cargo is "
        "received, weighed, screened, cleared through customs and built up on pallets and into containers shaped to "
        "fit the curve of an aircraft's hold. Some of it flies on dedicated freighters, much of it in the bellies "
        "of passenger airliners. What goes by air is light, valuable or urgent: mail and parcels, medicines, "
        "electronics, fresh flowers and fish, spare parts for stopped machines. Cold rooms, strong rooms and pens for "
        "live animals stand beside the loading docks, and the terminal works through the night.",
  strategy="Handling cargo for the airlines adds a trade route and some gold to a city with an airport.",
  icon='A wide-bodied cargo plane with its nose door raised, a pallet of boxes rolling into it on a loader. White, '
       'orange safety yellow and grey tarmac.')

B(key='HZ_AIRLINE_CATERING_KITCHEN', name='Airline Catering Kitchen', tech=T['AIRLINES'], adv='ADVISOR_ECONOMY',
  gates=[('PrereqOrBuildings', blist(AIRPORT_LINE))],
  eff=[('YieldChanges', yields(1)), ('CommerceChanges', commerce(2))],
  flav=[('GOLD', 3), ('GROWTH', 2)],
  summary='+1 food, +2 gold; needs an Airport (or a later airfield or airport)',
  pedia="The first meals in the air were served in October 1919 by Handley Page Transport on its London to Paris "
        "route, and before long airlines were building kitchens of their own at their airports. A catering kitchen "
        "cooks for thousands of passengers a day, chills the meals, plates them on standard trays and loads them "
        "into trolleys, which ride out to each aircraft on lifting trucks shortly before departure. Menus range from a "
        "snack in economy on a short hop to many courses in first class on a long flight, with special meals for "
        "every diet and faith, and hygiene rules as strict as any hospital's.",
  strategy="Cooking for the airlines adds a little food and gold to a city with an airport.",
  icon='A lifting catering truck raising a white box of meal trolleys to the open door of an airliner. White, steel '
       'grey and sky blue.')

# ---------------------------------------------------------------- DNA Sequencing (col 113)
B(key='HZ_CLINICAL_GENETICS_CLINIC', name='Clinical Genetics Clinic', tech=T['DNA_SEQUENCING'], adv='ADVISOR_GROWTH',
  gates=[('PrereqOrBuildings', blist(HOSPITAL_LINE))],
  eff=[('iHealth', 2)],
  props=[('DISEASE', -5)],
  flav=[('GROWTH', 4), ('SCIENCE', 1)],
  summary='+2 health, disease -5; needs a Hospital, Medical Clinic or Healthcare Megacomplex',
  pedia="Medical genetics, called clinical genetics in some countries, is the branch of medicine that diagnoses and "
        "cares for people with hereditary disorders. In a genetics clinic physicians, genetic counsellors and "
        "nutritionists work beside a diagnostic laboratory. They see children with chromosomal conditions such as "
        "Down syndrome, families in which an illness seems to run, and adults who wish to know whether they carry a "
        "gene they might pass on. Counsellors explain what a test can and cannot tell, so that families can make "
        "their own choices. As sequencing grew cheaper, the laboratories moved from single genes to whole panels and "
        "genomes.",
  strategy="A clinic for inherited disease makes a city healthier. It needs a hospital or clinic in the city.",
  icon='A doctor and a family seated at a table, a large printed DNA double helix chart on the wall behind them. '
       'White, teal and soft blue.')

# ---------------------------------------------------------------- Ethology (col 113)
B(key='HZ_PRIMATE_RESEARCH_CENTRE', name='Primate Research Centre', tech=T['ETHOLOGY'], adv='ADVISOR_SCIENCE',
  gates=[('PrereqOrBuildings', blist(ZOO_LINE))],
  eff=[('CommerceChanges', commerce(0, 3, 2))],
  props=[('EDUCATION', 3)],
  flav=[('SCIENCE', 4), ('CULTURE', 2)],
  summary='+3 research, +2 culture, education 3; needs a Ranger Station, Zoo or Zoological Station',
  pedia="Apes and monkeys are the animals closest to ourselves, and their study tells us much about the evolution "
        "of human behaviour, mind and disease. Primate research centres combine field stations, where groups of "
        "monkeys or apes are watched over years in the wild or in large enclosures, with laboratories and "
        "veterinary clinics. Some are run by universities, like the Primate Research Institute of Kyoto University "
        "at Inuyama in Japan; others are national centres attached to medical schools, such as the network of "
        "national primate research centres in the United States; others again, such as one in Barbados, study and "
        "protect local monkeys.",
  strategy="A centre for the study of apes and monkeys adds research, culture and education to a city with a ranger "
           "station or zoo.",
  icon='A chimpanzee sitting on a branch looking at a researcher with a notebook in a forest clearing. Forest green, '
       'brown and khaki.')

# ---------------------------------------------------------------- Atmospheric Chemistry (col 113)
B(key='HZ_AIR_QUALITY_MONITORING_STATION', name='Air Quality Monitoring Station', tech=T['ATMOSPHERIC_CHEMISTRY'],
  adv='ADVISOR_GROWTH',
  # reviewer: the live Smog Control Board on the same tech has the same two lines (health, air pollution); the
  # monitors are made its add-on (the board reads them) instead of a parallel copy
  gates=[POWER, ('PrereqInCityBuildings', blist(['BUILDING_HZ_SMOG_CONTROL_BOARD']))],
  eff=[('iHealth', 1)],
  props=[('AIR_POLLUTION', -12)],
  flav=[('GROWTH', 4)],
  summary='+1 health, air pollution -12; needs power and a Smog Control Board',
  pedia="An air quality monitoring station is a small cabin on a street corner, a roof or a park, with inlets on "
        "its roof drawing in the city's air. Inside, instruments measure ozone, nitrogen dioxide, sulphur dioxide, "
        "carbon monoxide and the fine particles that lodge deep in the lungs, minute by minute, and send the readings "
        "to the agencies that publish warnings and enforce limits. Cheap passive samplers such as diffusion tubes "
        "fill the gaps between stations and show where a new continuous monitor is needed. Without such numbers no "
        "city can know whether its rules against smoke and exhaust are working.",
  strategy="Measuring the city's air cuts air pollution and adds a little health to a powered city with a Smog "
           "Control Board.",
  icon='A small white cabin with funnels and a short mast on its roof standing beside a busy street. White, traffic '
       'grey and hazy yellow sky.')

# ---------------------------------------------------------------- Air Traffic Control (col 114)
B(key='HZ_AREA_CONTROL_CENTRE', name='Area Control Centre', tech=T['AIR_TRAFFIC_CONTROL'], adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 2),
  gates=[POWER, ('PrereqOrBuildings', blist(AIRPORT_LINE))],
  eff=[('CommerceChanges', commerce(2)), ('iTradeRouteModifier', 5),
       ('DomainFreeExperiences', domain_xp('DOMAIN_AIR', 2))],
  flav=[('GOLD', 3), ('MILITARY', 2)],
  summary='+2 gold, +5 percent trade route yield, air units trained here +2 experience; needs power and an airport',
  pedia="Between the airports, at cruising height, aircraft are guided by an area control centre, also called an "
        "en-route centre, which watches a whole flight information region on radar. Controllers sit in a large, dim "
        "operations room, each responsible for one sector of the sky, and hand flights on from sector to sector and "
        "to the next centre as they cross it. The boundaries of the regions and the rules of the work are agreed "
        "through the International Civil Aviation Organization; in the United States such a centre is called an air "
        "route traffic control center, and there are 22 of them.",
  strategy="Guiding aircraft between the airports adds gold and trade and gives air units trained here some "
           "experience. It needs power and an airport.",
  icon='A dim operations room with rows of radar screens showing green aircraft tracks, a controller with a headset '
       'in front. Dark blue, radar green and white.')

# ---------------------------------------------------------------- Solid-State Physics (col 114)
# Transistor Plant DROPPED by reviewer r14-rev-f (see DROPPED below and _work/review_ZL.md): it duplicated the live core
# Factory (Transistors) (TECH_ELECTRONICS col 100: needs a Factory, makes transistors, retires into the Electronics
# Manufacturing District at Nanoelectronics) under another name.

# ---------------------------------------------------------------- Gas-Discharge Lamps (col 114)
B(key='HZ_SODIUM_STREET_LIGHTING', name='Sodium Street Lighting', tech=T['GAS_DISCHARGE_LAMPS'],
  adv='ADVISOR_ECONOMY',
  gates=[POWER, ('PrereqOrBuildings', blist(['BUILDING_HZ_STREET_LANTERNS']))],
  eff=[('CommerceChanges', commerce(2))],
  props=[('CRIME', -8)],
  obs=(T['SOLID_STATE_LIGHTING'], 'BUILDING_HZ_LED_STREET_LIGHTING'),
  flav=[('GOLD', 2), ('GROWTH', 2)],
  summary='+2 gold, crime -8; needs power and Street Lanterns; at Solid-State Lighting it becomes LED Street '
          'Lighting',
  pedia="The low-pressure sodium lamp became practical around 1920, once a glass had been made that sodium vapour "
        "could not corrode. Lit, it glows dim red for a few minutes while the sodium metal warms, then turns a bright "
        "yellow-orange, a single colour so pure that it hides the colours of everything it lights. That made it useless indoors, "
        "but it turned electricity into light very efficiently, and so for many decades the long yellow lines "
        "of sodium lamps marked the roads, bridges and suburbs of the world's cities at night.",
  strategy="Efficient yellow street lamps cut crime and add a little gold to a powered city that already lights its "
           "streets. They give way to LED Street Lighting.",
  icon='A tall curved street lamp pouring yellow-orange light onto a wet night road. Sodium orange, black and wet '
       'grey.')

# ---------------------------------------------------------------- Offshore Engineering (col 115)
B(key='HZ_PLATFORM_FABRICATION_YARD', name='Platform Fabrication Yard', tech=T['OFFSHORE_ENGINEERING'],
  adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 2),
  gates=[WATER],
  eff=[('YieldChanges', yields(0, 4))],
  props=[('WATER_POLLUTION', 2)],
  flav=[('PRODUCTION', 5)],
  summary='+4 production, water pollution 2; coastal city',
  pedia="An offshore platform is built on land and carried to sea in pieces. In a fabrication yard on the coast, "
        "welders assemble the steel jacket, a tall lattice tower that will stand on the sea bed, and the topside "
        "modules that hold the plant, the drilling rig and the living quarters. Building as much as possible ashore "
        "keeps the costly work at sea short. Finished jackets are skidded onto barges and towed out, and very large "
        "crane vessels, several of them built in the 1970s, lift modules of up to about 14,000 tonnes into place. "
        "The yards are among the largest steel works of any coast.",
  strategy="Welding steel jackets and modules for offshore platforms adds production to a coastal city.",
  icon='A huge steel lattice tower lying on its side on a quay beside a barge, a tall crane above it. Steel grey, '
       'safety orange and sea blue.')

# ---------------------------------------------------------------- Heliophysics (col 115)
B(key='HZ_CORONAGRAPH_STATION', name='Coronagraph Station', tech=T['HELIOPHYSICS'], adv='ADVISOR_SCIENCE',
  gates=[('PrereqInCityBuildings', blist(['BUILDING_OBSERVATORY']))],
  eff=[('CommerceChanges', commerce(0, 4))],
  props=[('EDUCATION', 3)],
  flav=[('SCIENCE', 4)],
  summary='+4 research, education 3; needs an Observatory',
  pedia="The corona, the faint outer atmosphere of the Sun, was once seen only in the minutes of a total eclipse. In "
        "1931 the French astronomer Bernard Lyot of the Meudon Observatory introduced the coronagraph, a telescope "
        "that blocks the bright disc with a small occulting disc and uses carefully placed stops and baffles to trap "
        "the light scattered inside the instrument. He worked through the 1930s on long observations at the Pic du "
        "Midi Observatory high in the Pyrenees, where the thin, clean air scatters little light, and in 1938 he "
        "showed a film of the moving corona. Coronagraph stations on mountains, and later in space, now watch the "
        "Sun every day.",
  strategy="A mountain station that watches the solar corona adds research and education to a city with an "
           "Observatory.",
  icon='A small white dome on a rocky mountain peak above the clouds, a slim telescope pointing at the Sun. White, '
       'deep blue sky and gold.')

# ---------------------------------------------------------------- Photolithography (col 115)
B(key='HZ_CHIP_PACKAGING_PLANT', name='Chip Packaging Plant', tech=T['PHOTOLITHOGRAPHY'], adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 2),
  gates=[POWER, ('PrereqOrBuildings', blist(MASK_LINE))],
  eff=[('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(3))],
  props=[('AIR_POLLUTION', 1)],
  # reviewer: retires as its gate building, the live Photomask Shop, does (Nanoelectronics -> EMD)
  obs=('TECH_NANOELECTRONICS', 'BUILDING_ELECTRONICS_MANUFACTURING_DISTRICT'),
  flav=[('PRODUCTION', 3), ('GOLD', 3)],
  summary='+2 production, +3 gold, air pollution 1; needs power and a Photomask Shop; at Nanoelectronics it becomes '
          'an Electronics Manufacturing District',
  pedia="A finished chip is a sliver of silicon too small and too fragile to use by itself. A packaging plant gives "
        "it a body. Each die is cut from the wafer, fixed to a frame, and joined to the frame's leads by bonding "
        "wires thinner than a hair, then sealed: in moulded epoxy plastic for most chips, or in ceramic or metal for "
        "those that must be hermetic, strong or able to shed much heat. The package carries the pins that meet the "
        "circuit board, protects the chip from moisture and knocks, and draws off its heat. Every package is tested "
        "before it is shipped.",
  strategy="Sealing chips into their packages adds production and gold to a powered city that makes photomasks. With "
           "Nanoelectronics it gives way to an Electronics Manufacturing District.",
  icon='A black rectangular microchip with rows of silver legs on each side, a fine gold wire visible through a cut '
       'corner. Black, silver and gold.')

# ---------------------------------------------------------------- Stratospheric Ballooning (col 115)
B(key='HZ_BALLOON_LAUNCH_FACILITY', name='Balloon Launch Facility', tech=T['STRATOSPHERIC_BALLOONING'],
  adv='ADVISOR_SCIENCE',
  gates=[],
  eff=[('CommerceChanges', commerce(0, 4))],
  props=[('EDUCATION', 2)],
  flav=[('SCIENCE', 4)],
  summary='+4 research, education 2',
  pedia="Scientific balloons carry telescopes, cosmic-ray detectors and air samplers into the stratosphere, above "
        "most of the atmosphere, for hours or days at a fraction of the cost of a rocket. Crewed balloons first "
        "climbed to such heights in the 1930s, when Auguste Piccard reached more than sixteen kilometres. A launch "
        "facility is a wide, flat field with hangars and a launch vehicle that holds the payload while a thin "
        "plastic balloon, as tall as a skyscraper when it is filled, is inflated with helium at dawn in still air. "
        "Forecasts of the winds at every height predict where the flight will drift and where the payload will "
        "come down.",
  strategy="Launching scientific balloons into the stratosphere adds research and education.",
  icon='A tall, thin, pale balloon rising at dawn above a flat field, an instrument gondola hanging far below it. '
       'Pale silver, dawn pink and green field.')

# ---------------------------------------------------------------- Cognitive Science (col 115)
B(key='HZ_HUMAN_FACTORS_LABORATORY', name='Human Factors Laboratory', tech=T['COGNITIVE_SCIENCE'],
  adv='ADVISOR_SCIENCE',
  gates=[('PrereqInCityBuildings', blist(['BUILDING_UNIVERSITY']))],
  eff=[('YieldChanges', yields(0, 2)), ('iHappiness', 1)],
  props=[('EDUCATION', 2)],
  flav=[('PRODUCTION', 3), ('SCIENCE', 2)],
  summary='+2 production, +1 happiness, education 2; needs a University',
  pedia="Human factors research fits machines to the people who use them. It grew out of aviation: the First World "
        "War turned attention from the pilot to the cockpit, and in the Second World War complex aircraft, radar and "
        "weapons made new demands on their operators. In 1947 Paul Fitts and Richard Jones studied how cockpit "
        "controls should be arranged so that pilots would not confuse them, and at a meeting at the British "
        "Admiralty in 1949 the psychologist Hywel Murrell's group took up the name ergonomics. Laboratories since "
        "then have measured reach, reaction and fatigue to design control rooms, tools, cars and offices that are "
        "safer and less tiring to work in.",
  strategy="Designing machines and workplaces around people adds production and a little happiness to a city with a "
           "University.",
  icon='A seated figure at a control desk outlined with measuring lines and angles, a joystick and dials before '
       'it. White, blueprint blue and orange.')

# ---------------------------------------------------------------- Videotape (col 115)
B(key='HZ_TELEVISION_ARCHIVE', name='Television Archive', tech=T['VIDEOTAPE'], adv='ADVISOR_CULTURE',
  gates=[POWER],
  eff=[('CommerceChanges', commerce(0, 1, 3))],
  props=[('EDUCATION', 2)],
  flav=[('CULTURE', 4), ('SCIENCE', 1)],
  summary='+3 culture, +1 research, education 2; needs power',
  pedia="Early television went out live and vanished. Videotape, first released for the broadcast industry in "
        "1956, made it possible to keep programmes, but tape was expensive, and in the 1960s and 1970s especially "
        "broadcasters often recorded over old shows to reuse it; many early series survive only in part, or as copies found abroad or made "
        "privately. A television archive keeps what remains: tapes and films in cool, dry vaults, catalogues of "
        "who and what appears in them, and machines able to play formats long out of use. Before each old format "
        "decays, the archive copies it to the next.",
  strategy="Keeping the programmes of the past adds culture, education and a little research to a powered city.",
  icon='Tall shelves of black videotape cassettes in a cool vault, one reel of tape unspooling in the foreground. '
       'Black, cool blue and silver.')

# ---------------------------------------------------------------- National Accounts (col 116)
B(key='HZ_HOUSEHOLD_SURVEY_OFFICE', name='Household Survey Office', tech=T['NATIONAL_ACCOUNTS'],
  adv='ADVISOR_ECONOMY',
  gates=[],
  eff=[('CommerceChanges', commerce(2)), ('iMaintenanceModifier', -5)],
  flav=[('GOLD', 4)],
  summary='+2 gold, -5 percent maintenance',
  pedia="Censuses count everyone, but only once in a decade and with few questions. Between them, governments learn "
        "how their people live from household surveys: interviewers visit a carefully drawn sample of homes and ask "
        "about work, income and spending, health, schooling and housing. Because the sample is chosen at random, a "
        "few thousand households can stand for a whole nation, and the same questions asked year after year show "
        "how unemployment, prices and poverty change. The figures feed the national accounts, set the weights of "
        "price indices and tell ministries where schools, clinics and help are needed most.",
  strategy="Surveying how households live makes the city cheaper to run and adds a little gold.",
  icon='An interviewer with a clipboard at the open door of a small house, a bar chart rising behind them. Paper '
       'white, navy and warm brick.')

# ---------------------------------------------------------------- Fisheries Management (col 116)
B(key='HZ_FISHERY_PATROL_BASE', name='Fishery Patrol Base', tech=T['FISHERIES_MANAGEMENT'], adv='ADVISOR_MILITARY',
  gates=[WATER],
  eff=[('YieldChanges', yields(1)), ('DomainFreeExperiences', domain_xp('DOMAIN_SEA', 2))],
  props=[('WATER_POLLUTION', -3)],
  flav=[('GROWTH', 3), ('MILITARY', 2)],
  summary='+1 food, ships trained here +2 experience, water pollution -3; coastal city',
  pedia="Fishing rules mean little unless someone goes to sea to enforce them. Once states claimed exclusive economic "
        "zones far out from their coasts, their fisheries ministries needed fleets of patrol vessels and aircraft "
        "to watch them. From a fishery patrol base inspectors board trawlers to check their nets, catches and logbooks "
        "against licences and quotas, follow foreign boats suspected of fishing where they should not, and bring "
        "offenders into port. Studies have found that stocks and catches recover far better where management is "
        "timely and well enforced, so the patrols protect the fishing towns as much as the fish.",
  strategy="Patrolling the fishing grounds adds a little food, cleans the water and gives ships trained here some "
           "experience. Coastal cities only.",
  icon='A grey patrol ship with a blue stripe alongside a trawler at sea, an inspector climbing a rope ladder. Grey, '
       'navy blue and sea green.')

# ---------------------------------------------------------------- Coastal Engineering (col 116)
B(key='HZ_COASTAL_RESEARCH_STATION', name='Coastal Research Station', tech=T['COASTAL_ENGINEERING'],
  adv='ADVISOR_SCIENCE',
  gates=[WATER],
  eff=[('CommerceChanges', commerce(0, 3)), ('iHealth', 1)],
  props=[('EDUCATION', 2)],
  flav=[('SCIENCE', 4), ('GROWTH', 1)],
  summary='+3 research, +1 health, education 2; coastal city',
  pedia="Beaches move. Storms carry sand offshore and calm seas bring it back, longshore currents drift it along the "
        "coast, and every groyne, jetty and harbour wall changes the pattern. A coastal research station measures "
        "all of this over years: wave gauges and current meters in the surf, tide gauges, and repeated surveys of "
        "the beach and sea bed, often from a long pier that reaches out past the breakers. Its records let "
        "engineers predict how a shore will respond to a storm or a new structure, and design sea walls, "
        "breakwaters and beach nourishment that protect the coast instead of moving its troubles further along.",
  strategy="Measuring waves, tides and beaches adds research and education and a little health to a coastal city.",
  icon='A long research pier on stilts running out through breaking surf, instruments and a small crane at its end. '
       'Sand, sea blue and white foam.')

# ---------------------------------------------------------------- Diamond Synthesis (col 116)
B(key='HZ_INDUSTRIAL_DIAMOND_TOOL_WORKS', name='Industrial Diamond Tool Works', tech=T['DIAMOND_SYNTHESIS'],
  adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 2),
  gates=[POWER, ('PrereqOrBuildings', blist(FACTORY_LINE))],
  eff=[('YieldChanges', yields(0, 4))],
  props=[('AIR_POLLUTION', 1)],
  flav=[('PRODUCTION', 5)],
  summary='+4 production, air pollution 1; needs power and a Factory',
  pedia="Synthetic diamond was first made in a top-secret project at ASEA in Stockholm on 16 February 1953, though "
        "the result was not published at the time; at General Electric in the United States Tracy Hall achieved the "
        "first commercially successful synthesis on 16 December 1954, announced in February 1955. Made under "
        "enormous pressure and heat, the small grit was poor as a gem but ideal as an abrasive. A diamond tool works "
        "sets it in metal or resin to make saw blades that cut stone and concrete, drill bits for oil and mines, "
        "and grinding wheels and polishing pastes for metal, glass and ceramics.",
  strategy="Making diamond saws, drills and grinding wheels adds production to a powered city with a Factory.",
  icon='A circular saw blade with a rim of glittering diamond segments cutting a block of stone in a spray of dust. '
       'Steel grey, sparkling white and stone beige.')

# ---------------------------------------------------------------- Mega-Events (col 117)
B(key='HZ_ATHLETES_VILLAGE', name="Athletes' Village", tech=T['MEGA_EVENTS'], adv='ADVISOR_CULTURE',
  gates=[],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(0, 0, 2))],
  props=[('TOURISM', 3)],
  flav=[('CULTURE', 3), ('GROWTH', 2)],
  summary='+1 happiness, +2 culture, tourism 3',
  pedia="For the first modern Olympic Games athletes found their own lodgings. The rules for Paris in 1924 required "
        "the organisers to house and feed them, and the accommodation built for Los Angeles in 1932, for 2,000 "
        "people west of the city, is counted as the first official Olympic Village, with its own hospital, fire "
        "station and post office. Helsinki in 1952 built the first permanent one. Since then the host city of a "
        "great games builds a whole quarter of flats, dining halls and training grounds for the competitors, and "
        "when the games are over the village becomes ordinary housing for the city.",
  strategy="Housing the athletes of a great games adds happiness, culture and visitors.",
  icon='Blocks of new flats hung with bright flags of many nations around a green courtyard with a running track. '
       'Flag colours, white and green.')

# ---------------------------------------------------------------- Plastic Surgery (col 117)
B(key='HZ_RECONSTRUCTIVE_SURGERY_UNIT', name='Reconstructive Surgery Unit', tech=T['PLASTIC_SURGERY'],
  adv='ADVISOR_GROWTH',
  gates=[('PrereqOrBuildings', blist(HOSPITAL_LINE))],
  eff=[('iHealth', 1), ('iWarWearinessModifier', -10)],
  flav=[('GROWTH', 3), ('MILITARY', 1)],
  summary='+1 health, -10 percent war weariness; needs a Hospital, Medical Clinic or Healthcare Megacomplex',
  pedia="Reconstructive surgery restores the form and use of bodies damaged by injury, burns, cancer or birth "
        "defects: faces, jaws, hands and skin. Its modern history begins with the faces broken in the trenches of "
        "the First World War. The surgeon Harold Gillies persuaded the army's chief surgeon to set up a ward for "
        "facial injuries at Aldershot, and when it overflowed a whole hospital for facial repair, the Queen's Hospital at Sidcup, opened "
        "in June 1917; there Gillies and his colleagues developed new techniques in more than 11,000 operations on "
        "over 5,000 men. A reconstructive unit today brings plastic, hand and burns surgeons together with "
        "therapists who help patients return to ordinary life.",
  strategy="Rebuilding faces and hands after injury adds health and makes a long war easier to bear. It needs a "
           "hospital or clinic in the city.",
  icon='A surgeon\'s gloved hands holding fine instruments over a sketch of a face with dotted repair lines. White, '
       'surgical green and pencil grey.')

# ---------------------------------------------------------------- Game Theory (col 117)
B(key='HZ_STRATEGIC_STUDIES_INSTITUTE', name='Strategic Studies Institute', tech=T['GAME_THEORY'],
  adv='ADVISOR_SCIENCE',
  gates=[('PrereqInCityBuildings', blist(['BUILDING_UNIVERSITY']))],
  eff=[('CommerceChanges', commerce(2, 3))],
  props=[('EDUCATION', 3)],
  flav=[('SCIENCE', 3), ('GOLD', 2), ('MILITARY', 1)],
  summary='+2 gold, +3 research, education 3; needs a University',
  pedia="After the Second World War, governments facing nuclear weapons wanted to think about conflict "
        "systematically, and institutes of strategic studies grew up beside universities and defence ministries. "
        "Economists, mathematicians, political scientists and former officers worked there side by side. Game theory "
        "gave them a language for bargaining and deterrence: the prisoner's dilemma, threats that must be credible, "
        "and the danger of a war that neither side wants. They ran war games, wrote studies of arms control and "
        "crisis management, and taught diplomats and officers to reason about an opponent who is reasoning about "
        "them in turn.",
  strategy="An institute that models conflict and bargaining adds research, education and some gold to a city with a "
           "University.",
  icon='A chessboard on a table with a printed two-by-two payoff matrix beside it and a world map on the wall. Dark '
       'wood, black and white, map blue.')

# ---------------------------------------------------------------- Comparative Planetology (col 117)
B(key='HZ_LUNAR_SAMPLE_LABORATORY', name='Lunar Sample Laboratory', tech=T['COMPARATIVE_PLANETOLOGY'],
  adv='ADVISOR_SCIENCE', sizes=(1, 1, 1, 2),
  # reviewer: the national collection itself is the live Moon Rock Lab (P2K national wonder, TECH_LUNAR_EXPLORATION
  # col 111, gives BONUS_MOON_ROCKS); this is now the city laboratory that receives samples from it (needs the bonus)
  gates=[POWER, ('Bonus', 'BONUS_MOON_ROCKS'), ('PrereqOrBuildings', blist(LAB_LINE))],
  eff=[('CommerceChanges', commerce(0, 5))],
  props=[('EDUCATION', 3)],
  flav=[('SCIENCE', 5)],
  summary='+5 research, education 3; needs power, Moon Rocks and a Physics Lab or Laboratory',
  pedia="Between 1969 and 1972 six Apollo missions brought back 382 kilograms of lunar rock, core, pebbles, sand and "
        "dust, some 2,200 samples from six landing sites. The collection is kept in Houston, since 1979 in a "
        "dedicated Lunar Sample Laboratory Facility, but it is not kept to itself. Scientists who want a piece of "
        "the Moon send a proposal, an independent panel reviews it, and each year some 40 to 50 proposals are "
        "approved and about 400 samples, most weighing less than a gram, are sent out. In laboratories far from "
        "Houston petrologists cut them into slices thin enough to see through, date them by their radioactive "
        "elements and compare them with the rocks of the Earth and with meteorites, and what is left after the "
        "research goes back to the collection.",
  strategy="Studying samples lent from the national collection of Moon rocks adds research and education to a "
           "powered city with a laboratory. It needs Moon Rocks.",
  icon='A grey Moon rock under a glass bell in a sealed glovebox, gloved hands reaching in. Grey, steel and white.')

B(key='HZ_PLANETARY_IMAGE_FACILITY', name='Planetary Image Facility', tech=T['COMPARATIVE_PLANETOLOGY'],
  adv='ADVISOR_SCIENCE',
  gates=[],
  eff=[('CommerceChanges', commerce(0, 2, 2))],
  props=[('EDUCATION', 3)],
  flav=[('SCIENCE', 3), ('CULTURE', 2)],
  summary='+2 research, +2 culture, education 3',
  pedia="Every spacecraft sent to the planets returns thousands of pictures, and they are of little use if nobody "
        "can find them. In 1977 a network of Regional Planetary Image Facilities was set up in the United States and "
        "abroad, libraries that keep the photographs, maps and digital data of solar system missions together with "
        "their documentation. Each holds images and maps of the planets and their moons taken by spacecraft. "
        "Researchers comparing the craters, volcanoes and riverbeds of different worlds come to work in them, and "
        "many are also open to the public, so that teachers and students can see the planets close up.",
  strategy="A library of spacecraft pictures of the planets adds research, culture and education.",
  icon='A light table covered with large photographs of a cratered planet and a ringed one, a magnifier lying on '
       'them. White light, rust red and gold.')

# ---------------------------------------------------------------- Occupational Safety (col 117)
B(key='HZ_MINE_RESCUE_STATION', name='Mine Rescue Station', tech=T['OCCUPATIONAL_SAFETY'], adv='ADVISOR_GROWTH',
  gates=[],
  eff=[('YieldChanges', yields(0, 1)), ('iHappiness', 1)],
  props=[('HZ_PREPAREDNESS', 3)],
  flav=[('GROWTH', 3), ('PRODUCTION', 2)],
  summary='+1 production, +1 happiness, preparedness 3',
  pedia="After a fire, explosion or flood underground, the air in a mine can kill rescuers as quickly as the "
        "disaster itself. Mine rescue teams of trained miners therefore go in wearing self-contained breathing "
        "apparatus, a technology first used after an explosion at Seaham Colliery in 1881. In 1908 the Proto "
        "apparatus was chosen in trials at the Howe Bridge Mines Rescue Station in England, and it became the "
        "standard of the rescue stations set up after the Coal Mines Act of 1911. A station keeps apparatus, "
        "stretchers and gas detectors ready day and night, and its brigades train in smoke-filled galleries for the "
        "day they are called.",
  strategy="Keeping trained rescue teams ready makes miners and their families safer and happier and adds a little "
           "production.",
  icon='A miner in a helmet with a breathing apparatus on his back and a lamp, entering a dark tunnel. Black, '
       'safety yellow and lamp white.')

# ---------------------------------------------------------------- Building with Nature (col 117)
B(key='HZ_MANGROVE_NURSERY', name='Mangrove Nursery', tech=T['BUILDING_WITH_NATURE'], adv='ADVISOR_GROWTH',
  gates=[WATER],
  eff=[('YieldChanges', yields(1)), ('iHealth', 1)],
  props=[('HZ_PREPAREDNESS', 2)],
  flav=[('GROWTH', 4)],
  summary='+1 food, +1 health, preparedness 2; coastal city',
  pedia="Mangroves are trees that grow in salt water on tropical and subtropical shores, and their tangled stilt "
        "roots break the force of waves, hold mud against erosion and shelter young fish; the "
        "Atlantic goliath grouper spends its first years among them. Where mangrove forests have been cut for ponds, "
        "farms and towns, coasts become far more exposed to storm surges. A mangrove nursery raises seedlings from "
        "the trees' floating propagules in shaded beds of mud, and planting teams set them out on restored "
        "shores where the tides and the ground have been made right for them.",
  strategy="Raising mangroves for the shore adds a little food and health and protects a coastal city from storms.",
  icon='Rows of small mangrove seedlings in black pots on a muddy shore, older trees with arching stilt roots behind. '
       'Green, mud brown and sea teal.')

B(key='HZ_OYSTER_REEF_BREAKWATER', name='Oyster Reef Breakwater', tech=T['BUILDING_WITH_NATURE'],
  adv='ADVISOR_GROWTH',
  gates=[WATER],
  eff=[('YieldChanges', yields(1))],
  props=[('WATER_POLLUTION', -6), ('HZ_PREPAREDNESS', 2)],
  flav=[('GROWTH', 4)],
  summary='+1 food, water pollution -6, preparedness 2; coastal city',
  pedia="An oyster reef is a breakwater that builds itself. Restoration teams lay lines of shell, concrete or rock "
        "just offshore, and oyster larvae settle on them and grow, adding a living layer every year. The reef breaks "
        "the waves before they reach a marsh or a beach and so slows erosion, and the oysters filter the water as "
        "they feed, clearing the estuary and sheltering young fish. On the Atlantic coast of the United States the "
        "eastern oyster is a keystone species of estuaries, and restoring its reefs has become one of the ways of "
        "protecting a shore with living material instead of concrete.",
  strategy="A living reef of oysters adds food, cleans the water and protects a coastal city from storms.",
  icon='A low ridge of grey-white oyster shells breaking a small wave just off a green marsh. Shell white, grey-green '
       'water and marsh green.')

# ---------------------------------------------------------------- Consumer Protection (col 118)
B(key='HZ_CONSUMER_ADVICE_CENTRE', name='Consumer Advice Centre', tech=T['CONSUMER_PROTECTION'],
  adv='ADVISOR_ECONOMY',
  gates=[],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(2))],
  props=[('CRIME', -3)],
  flav=[('GOLD', 3), ('GROWTH', 1)],
  summary='+1 happiness, +2 gold, crime -3',
  pedia="A consumer advice centre is a shop front where anyone can walk in with a problem: a faulty car, a "
        "builder who left a job half done, a loan they do not understand, a landlord or a utility that will not "
        "answer. Advisers explain people's rights, help write letters and fill in claims, and pass dishonest traders "
        "on to the authorities. Britain's Citizens Advice Bureaux, the first 200 of which opened on 4 September 1939, "
        "in the first days of the Second World War, became a model of free, impartial advice of this "
        "kind.",
  strategy="Free advice for buyers adds happiness and gold and makes cheating harder.",
  icon='A shop front with a large question mark sign and an adviser behind a counter handing over a leaflet. Green, '
       'white and warm wood.')

# ---------------------------------------------------------------- Albedo Modification (col 118)
B(key='HZ_COOL_ROOF_WORKS', name='Cool Roof Works', tech=T['ALBEDO_MODIFICATION'], adv='ADVISOR_GROWTH',
  gates=[POWER],
  eff=[('iHealth', 1), ('YieldChanges', yields(0, 1))],
  props=[('AIR_POLLUTION', -4)],
  flav=[('GROWTH', 3), ('PRODUCTION', 1)],
  summary='+1 health, +1 production, air pollution -4; needs power',
  pedia="A dark roof in the summer sun can become far hotter than the air, heating the rooms below and the street "
        "around it. A cool roof reflects most of that sunlight back to the sky. The best-known are simply white, "
        "but reflective coatings, membranes, tiles and shingles are made in many colours for homes, warehouses and "
        "even bus roofs. Cities that cover many roofs this way keep their buildings cooler, use less power for air "
        "conditioning and soften the heat island that makes towns hotter than the countryside; the "
        "Intergovernmental Panel on Climate Change counts the whitening of roofs among the ways of raising the "
        "Earth's albedo.",
  strategy="Making reflective roofing cools a powered city, adding health and a little production and cutting air "
           "pollution.",
  icon='A row of bright white rooftops gleaming in hard sunlight among dark ones, heat shimmer above the dark roofs. '
       'White, black and hot orange.')

B(key='HZ_MARINE_CLOUD_BRIGHTENING_TRIAL', name='Marine Cloud Brightening Trial', tech=T['ALBEDO_MODIFICATION'],
  adv='ADVISOR_SCIENCE',
  gates=[WATER],
  eff=[('CommerceChanges', commerce(0, 4))],
  props=[('EDUCATION', 2)],
  flav=[('SCIENCE', 4)],
  summary='+4 research, education 2; coastal city',
  pedia="Clouds with more and smaller droplets reflect more sunlight. In 1990 the physicist John Latham suggested "
        "that spraying a very fine mist of sea water into low marine clouds would add salt particles for droplets "
        "to form on, brightening the clouds and cooling the sea below; he and Stephen Salter later proposed a fleet "
        "of unmanned ships to do it. Field tests began in the 2020s on the Great Barrier Reef in Australia, as part "
        "of a programme looking for ways to shade the corals in hot summers. A trial base keeps the spray nozzles, "
        "boats, drones and instruments that measure what the plume does to the clouds.",
  strategy="Testing sea-spray cloud brightening off the coast adds research and education to a coastal city.",
  icon='A small boat on a blue sea spraying a fine white mist upwards from a nozzle toward low clouds. Sea blue, '
       'white mist and grey cloud.')

# ---------------------------------------------------------------- Opinion Polling (col 119)
B(key='HZ_EXIT_POLL_CENTRE', name='Exit Poll Centre', tech=T['OPINION_POLLING'], adv='ADVISOR_ECONOMY',
  # reviewer: the live Polling Institute on the same tech has the same lines (happiness, gold) and more; the exit
  # poll centre is made its add-on instead of a weaker parallel copy
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_POLLING_INSTITUTE']))],
  eff=[('iHappiness', 1), ('CommerceChanges', commerce(2))],
  flav=[('GOLD', 2), ('CULTURE', 2)],
  summary='+1 happiness, +2 gold; needs a Polling Institute',
  pedia="An exit poll asks voters, as they leave the polling station, how they have just voted. Because it records "
        "what people did rather than what they intend to do, it gives the first reliable picture of a result as "
        "soon as the polls close, and shows which groups voted for whom. Polls of this kind are mentioned as early "
        "as the 1940s in Denver, Colorado; the Dutch sociologist Marcel van Dam claimed to have run the first in the "
        "Dutch election of 15 February 1967, while others credit the American pollster Warren Mitofsky. An exit poll "
        "centre trains interviewers, chooses the sample of polling places and gathers the answers on election night.",
  strategy="Polling voters as they leave the booth adds a little happiness and gold to a city with a Polling "
           "Institute.",
  icon='A voter stepping out of a polling station door, an interviewer holding out a clipboard and a ballot-shaped '
       'card. Blue, white and red.')

# ---------------------------------------------------------------- Solid Propellants (col 119)
B(key='HZ_ROCKET_TEST_STAND', name='Rocket Test Stand', tech=T['SOLID_PROPELLANTS'], adv='ADVISOR_MILITARY',
  sizes=(1, 1, 1, 2),
  gates=[POWER],
  eff=[('CommerceChanges', commerce(0, 2)), ('iSpaceProductionModifier', 5),
       ('UnitCombatProdModifiers', ucombat_prod('UNITCOMBAT_MISSILE', 10))],
  once=[('FLAMMABILITY', 10)], props=[('AIR_POLLUTION', 2)],
  flav=[('MILITARY', 3), ('SCIENCE', 2)],
  summary='+2 research, +5 percent space production, +10 percent production of missiles, flammability 10, air '
          'pollution 2; needs power',
  pedia="A rocket motor is fired many times on the ground before one ever flies. On a test stand the motor is "
        "clamped horizontally or vertically to a massive frame of steel and concrete, and its exhaust is led into a "
        "flame trench, cooled and quietened by a deluge of water. Instruments record thrust, pressure, temperature "
        "and vibration through the whole burn, and cameras watch for any flaw. Because a motor can explode, stands are "
        "built far from towns, behind thick blast walls or earth banks, and the operators watch from bunkers.",
  strategy="Static firing of rocket motors speeds the building of missiles and spacecraft and adds a little "
           "research to a powered city.",
  icon='A long rocket motor clamped horizontally on a concrete stand, firing a huge plume of flame and white smoke. '
       'Concrete grey, flame orange and white.')

# ---------------------------------------------------------------- Family Planning (col 119)
B(key='HZ_ASSISTED_CONCEPTION_UNIT', name='Assisted Conception Unit', tech=T['FAMILY_PLANNING'],
  adv='ADVISOR_GROWTH',
  gates=[('PrereqOrBuildings', blist(HOSPITAL_LINE))],
  eff=[('iHealth', 1), ('iHappiness', 1)],
  # reviewer: the live core Fertility Clinic (TECH_GENETIC_BIOCHEMISTRY, col 125) is the same service; this unit is
  # its early form and switches off once the city builds one (no free grant: the clinic has its own gates)
  repl=['BUILDING_FERTILITY_CLINIC'],
  flav=[('GROWTH', 4)],
  summary='+1 health, +1 happiness; needs a Hospital, Medical Clinic or Healthcare Megacomplex; gives way to a '
          'Fertility Clinic',
  pedia="In July 1978 the first child conceived by in vitro fertilisation was born in England. The method joins egg "
        "and sperm in a laboratory dish, and the procedure had been carried out at a cottage hospital in "
        "Royton, Oldham. Robert Edwards, a member of the team that "
        "developed it, received the Nobel Prize in Physiology or Medicine in 2010. An assisted conception unit "
        "brings together the specialists, nurses, embryologists and counsellors who treat couples and individuals "
        "struggling to have children, with a laboratory where eggs are fertilised and embryos grown for a few days "
        "before transfer. By 2023 an estimated twelve million children had been born worldwide through IVF and "
        "related techniques.",
  strategy="Treating infertility adds health and happiness. It needs a hospital or clinic in the city and gives way "
           "to a Fertility Clinic.",
  icon='A laboratory dish under a microscope with a fine glass pipette touching a single round cell. Pale pink, '
       'clear glass and white.')

# ---------------------------------------------------------------- Digital Imaging (col 119)
B(key='HZ_IMAGE_PROCESSING_LABORATORY', name='Image Processing Laboratory', tech=T['DIGITAL_IMAGING'],
  adv='ADVISOR_SCIENCE', sizes=(1, 1, 1, 2),
  gates=[POWER, ('Bonus', 'BONUS_COMPUTERS')],
  eff=[('CommerceChanges', commerce(0, 5))],
  props=[('EDUCATION', 3)],
  flav=[('SCIENCE', 5)],
  summary='+5 research, education 3; needs power and Computers',
  pedia="Digital image processing grew up in the 1960s at a handful of laboratories, among them Bell Laboratories, "
        "the Massachusetts Institute of Technology and the Jet Propulsion Laboratory. Its first great success came "
        "at JPL with the thousands of pictures of the Moon sent back by Ranger 7 in 1964: computers corrected their "
        "geometry, removed noise and adjusted their tones, and later processing of many more lunar photographs gave "
        "maps and mosaics that helped prepare the landings. The same methods went on to sharpen medical scans, "
        "satellite images of the Earth and every digital photograph.",
  strategy="Processing digital images adds research and education to a powered city with Computers.",
  icon='A grainy grey picture of the Moon on a monitor beside a sharpened version of it, a reel of computer tape '
       'between them. Grey, black and screen green.')


# ====================================================================================== WRITE
def main():
    sys.path.insert(0, HERE)
    import emit_zl as X
    entries, art = X.write_all(sys.modules[__name__])
    print('written: %d buildings, %d text entries, %d art rows' % (len(SPEC), len(entries), len(art) - 1))
    for e in SPEC:
        print('  %-40s %-34s %6d  %s' % (e['key'], e['tech'][8:], cost(e), e['summary']))


if __name__ == '__main__':
    sys.modules.setdefault('gen_zl', sys.modules[__name__])
    main()
