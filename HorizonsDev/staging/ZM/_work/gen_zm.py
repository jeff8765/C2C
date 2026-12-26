# -*- coding: ascii -*-
"""Generator for Horizons batch ZM (round 14 "Cavalcade", Part II infill F5 = Information): 28 ordinary Earth buildings on
existing pack technologies that had too few (plan: content/r14/plan/infill_r14.tsv rows F5).

    python gen_zm.py

ONE table (below) holds every name, number and text. It writes
  Modules/Horizons/Horizons_ZM_CIV4BuildingInfos.xml, XML/GameText/Modules/Horizons/Horizons_ZM_CIV4GameText.xml, art_ZM.tsv
Prices: content/r14/tools/cost_r14.py price('REG', tech) at every run (house rule at the tech's cost_col).
Shape: as batch ZL (gen_zl.py / emit_zl.py, the RK pattern); live neighbours per tech in _work/neigh_F5.txt.
Edit here and re-run; never hand-edit the generated files.
"""
import os, sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BATCH = 'ZM'
TITLE = 'F5 Information'
R14 = os.path.dirname(os.path.dirname(ROOT))
sys.path.insert(0, os.path.join(R14, 'tools'))
import cost_r14 as C  # noqa: E402

# plan name -> (our name, why); read by verify_zm.py
RENAMED = {
    'Hackerspace': ('Open Courseware Studio', 'too close to the live core Makerspace (BUILDING_MAKERSPACE, 3D Printing)'),
    'Arc Jet Facility': ('Ablative Shield Workshop', 'the live World Wonder Arc Jet Complex (RK) sits on the same technology'),
    'Participatory Budget Office': ('Neighbourhood Budget Forum', 'too close to the live space building Participatory '
                                    'Budget Council (BC)'),
}


def cost(e):
    p = C.price('REG', e['tech'])
    if p is None:
        raise KeyError('no price for %s' % e['tech'])
    return int(p)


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


def bonuses(items):
    return ('raw', [('Bonus', b) for b in items])


def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', 'FLAVOR_' + f), ('iFlavor', n)]) for f, n in pairs])


def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', 'PROPERTY_' + p),
                                        ('iAmountPerTurn', a)]) for p, a in pairs])


POWER = ('bPrereqPower', 1)
# live gate lists, copied from the live neighbours named in notes_ZM.md section 2
LAB_LINE = ['BUILDING_PHYSICS_LAB', 'BUILDING_LABORATORY']                                           # Crystal Growth Laboratory
BIO_LINE = ['BUILDING_BIOLOGY_LAB', 'BUILDING_LABORATORY']
ZOO_LINE = ['BUILDING_RANGER_STATION', 'BUILDING_ZOO', 'BUILDING_HZ_ZOOLOGICAL_STATION']            # Ethology Field Station
WEB_LINE = ['BUILDING_COMPUTER_NETWORK', 'BUILDING_HZ_PACKET_EXCHANGE']                             # Web Publishing House
CHIP_LINE = ['BUILDING_FACTORY_MICROCHIPS', 'BUILDING_ELECTRONICS_MANUFACTURING_DISTRICT']          # Photomask Shop
ROCKET_LINE = ['BUILDING_JET_PROPULSION_LABORATORY', 'BUILDING_ROCKET_FUEL_REFINERY']               # Heat Shield Tile Plant
FIBRES = ['BONUS_CLOTH', 'BONUS_NYLON', 'BONUS_KEVLAR']                                             # Smart Textile Laboratory

T = dict((k, 'TECH_HZ_' + k) for k in (
    'PLANETARY_QUARANTINE HYPERTEXT RARE_EARTH_PROCESSING CONSERVATION_BIOLOGY OPEN_KNOWLEDGE SMART_FABRICS '
    'MISSILE_DEFENSE GRID_STORAGE STREAMING_MEDIA DIGITAL_RIGHTS CITIZENS_ASSEMBLIES SPACE_WEATHER_FORECASTING '
    'QUANTUM_ENTANGLEMENT SOLID_STATE_LIGHTING SLUM_UPGRADING GERONTOLOGY ELECTRIC_VEHICLES THERMAL_PROTECTION '
    'EXISTENTIAL_RISK_STUDIES SUPPLY_CHAINS').split())

# ====================================================================================== THE TABLE
SPEC = []


def B(**k):
    k.setdefault('props', [])
    k.setdefault('once', [])
    k.setdefault('obs', None)
    k.setdefault('sizes', (1, 1, 1, 1))
    SPEC.append(k)


# ---------------------------------------------------------------- Planetary Quarantine (col 122)
B(key='HZ_SAMPLE_CURATION_FACILITY', name='Sample Curation Facility', tech=T['PLANETARY_QUARANTINE'],
  adv='ADVISOR_SCIENCE', sizes=(1, 1, 1, 2),
  gates=[POWER, ('PrereqOrBuildings', blist(LAB_LINE))],
  eff=[('CommerceChanges', commerce(0, 4)), ('iHealth', 1)],
  props=[('EDUCATION', 3)],
  flav=[('SCIENCE', 4), ('GROWTH', 1)],
  summary='+4 research, +1 health, education 3; needs power and a Physics Lab or Laboratory',
  pedia="Material brought back from space is precious twice over: it is irreplaceable, and it must be kept from "
        "contaminating the Earth and from being contaminated by it. A curation facility stores such samples in "
        "sealed cabinets, handles them through gloves, and cuts and lends small portions to "
        "scientists while the bulk stays untouched for future instruments. Its collections grew mission by mission: "
        "the Moon rocks of Apollo, the comet dust caught in aerogel by the Stardust capsule, which landed in Utah on "
        "15 January 2006, and grains of asteroids, such as those the Japanese Hayabusa2 probe dropped by parachute "
        "in southern Australia in December 2020.",
  strategy="Keeping and studying samples returned from space adds research and education and a little health to a "
           "powered city with a laboratory.",
  icon='A small dark grain of rock in a sealed steel cabinet with a glass front and two black glove ports. Steel, '
       'black and clean white light.')

B(key='HZ_SPACECRAFT_STERILIZATION_BAY', name='Spacecraft Sterilization Bay', tech=T['PLANETARY_QUARANTINE'],
  adv='ADVISOR_SCIENCE', sizes=(1, 1, 1, 2),
  gates=[POWER],
  eff=[('CommerceChanges', commerce(0, 2)), ('iSpaceProductionModifier', 5)],
  props=[('DISEASE', -3)],
  flav=[('SCIENCE', 3), ('PRODUCTION', 2)],
  summary='+2 research, +5 percent space production, disease -3; needs power',
  pedia="A probe sent to search for life on another world must not carry life from Earth with it. Under the Outer "
        "Space Treaty of 1967 nations undertook to avoid such contamination, and the two Viking landers, launched to "
        "Mars in 1975, were each sealed in a pressurised bioshield and sterilised with dry heat for more than a day "
        "before launch. Their low counts of surviving spores became the yardstick for later Mars landers. A sterilisation "
        "bay is a clean room with ovens large enough for whole spacecraft parts, where technicians in gowns assemble "
        "hardware, swab it, count the microbes on it and bake what can stand the heat.",
  strategy="Cleaning and baking spacecraft before launch speeds the building of spacecraft and adds research to a "
           "powered city.",
  icon='A lander with folded legs inside a large open oven glowing faintly orange, technicians in white gowns '
       'beside it. White, steel and orange.')

# ---------------------------------------------------------------- Hypertext (col 122)
B(key='HZ_INTERNET_CAFE', name='Internet Cafe', tech=T['HYPERTEXT'], adv='ADVISOR_ECONOMY',
  gates=[POWER, ('PrereqOrBuildings', blist(WEB_LINE))],
  eff=[('CommerceChanges', commerce(3)), ('iHappiness', 1)],
  flav=[('GOLD', 3), ('CULTURE', 1)],
  summary='+3 gold, +1 happiness; needs power and a Computer Network or Packet Exchange',
  pedia="Before most homes had a connection, people went out to use the network. In July 1991 the SFnet Coffeehouse "
        "Network put terminals in the cafes of San Francisco, and in 1994 the artist Ivan Pope proposed a cafe with "
        "full Internet access for an event at the Institute of Contemporary Arts in London. Cyberia, one of the "
        "first commercial cybercafes, opened in London on 1 September 1994, and the idea spread round the world. "
        "Travellers wrote home by e-mail, students printed their essays and families far apart kept in touch, all "
        "for the price of a coffee and an hour at a screen.",
  strategy="Selling time on networked computers adds gold and a little happiness to a powered city with a computer "
           "network.",
  icon='A row of chunky beige computer monitors on a cafe counter with coffee cups beside the keyboards. Beige, '
       'coffee brown and screen blue.')

# ---------------------------------------------------------------- Rare Earth Processing (col 122)
B(key='HZ_PERMANENT_MAGNET_WORKS', name='Permanent Magnet Works', tech=T['RARE_EARTH_PROCESSING'],
  adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 2),
  gates=[POWER, ('Bonus', 'BONUS_RARE_EARTH_MINERALS')],
  eff=[('YieldChanges', yields(0, 4))],
  props=[('AIR_POLLUTION', 2)],
  flav=[('PRODUCTION', 5)],
  summary='+4 production, air pollution 2; needs power and Rare Earth Minerals',
  pedia="In 1984 General Motors and Sumitomo Special Metals independently found the compound of neodymium, iron "
        "and boron that makes the strongest permanent magnets sold. A magnet works melts the alloy, grinds it to a "
        "fine powder, presses it in a magnetic field so that every grain points the same way, and sinters, machines "
        "and coats the blocks against corrosion before magnetising them. The finished magnets are small and very "
        "strong; they drive cordless tools and the motors of electric vehicles, the heads of hard disk drives and the "
        "generators of some wind turbines, and they made rare earth metals a matter of trade and strategy.",
  strategy="Making neodymium magnets adds production to a powered city with rare earth minerals.",
  icon='Two shiny silver magnet blocks snapping together with steel filings standing up in spikes between them. '
       'Silver, black and red.')

# ---------------------------------------------------------------- Conservation Biology (col 122)
B(key='HZ_CAPTIVE_BREEDING_CENTRE', name='Captive Breeding Centre', tech=T['CONSERVATION_BIOLOGY'],
  adv='ADVISOR_CULTURE',
  gates=[('PrereqOrBuildings', blist(ZOO_LINE))],
  eff=[('CommerceChanges', commerce(0, 0, 2)), ('iHappiness', 1)],
  props=[('TOURISM', 2)],
  flav=[('CULTURE', 3), ('GROWTH', 2)],
  summary='+2 culture, +1 happiness, tourism 2; needs a Ranger Station, Zoo or Zoological Station',
  pedia="When a species has almost vanished from the wild, the last individuals may be brought into care and bred "
        "until there are enough to return. The Arabian oryx breeding programme begun at the Phoenix Zoo in 1962 is "
        "a famous early example, aimed from the start at release. A captive breeding centre keeps its animals in "
        "conditions as close to the wild as it can, and the breeding of each species is coordinated through "
        "international studbooks that record the birth, sex, location and ancestry of every animal, so that pairs "
        "can be chosen to keep as much genetic diversity as possible and to avoid inbreeding.",
  strategy="Breeding endangered animals for release adds culture, happiness and visitors to a city with a zoo or "
           "ranger station.",
  icon='A white antelope with long straight horns and its calf standing in a sandy enclosure behind a low fence. '
       'White, sand and pale blue sky.')

# ---------------------------------------------------------------- Open Knowledge (col 126)
B(key='HZ_OPEN_COURSEWARE_STUDIO', name='Open Courseware Studio', tech=T['OPEN_KNOWLEDGE'], adv='ADVISOR_SCIENCE',
  gates=[POWER, ('PrereqInCityBuildings', blist(['BUILDING_UNIVERSITY']))],
  eff=[('CommerceChanges', commerce(0, 3))],
  props=[('EDUCATION', 6)],
  flav=[('SCIENCE', 4), ('CULTURE', 1)],
  summary='+3 research, education 6; needs power and a University',
  pedia="OpenCourseWare is the publication of whole university courses on the Internet, free to use under an open "
        "licence: lecture notes, problem sets, examinations and often recorded lectures. The movement took off in "
        "October 2002, when the Massachusetts Institute of Technology launched MIT OpenCourseWare and Carnegie "
        "Mellon University its Open Learning Initiative, with the stated aim of enhancing human learning worldwide. "
        "Other universities followed. A courseware studio records and edits lectures, clears the rights to every "
        "picture and text, and puts the courses online, where students anywhere can follow them and teachers can "
        "reuse them in their own classes.",
  strategy="Publishing university courses free for everyone adds research and education to a powered city with a "
           "University.",
  icon='A lecture recorded by a camera on a tripod, the lecturer at a blackboard, the picture also shown on a laptop '
       'screen in front. Blackboard green, white chalk and grey.')

B(key='HZ_CITIZEN_SCIENCE_HUB', name='Citizen Science Hub', tech=T['OPEN_KNOWLEDGE'], adv='ADVISOR_SCIENCE',
  gates=[POWER, ('Bonus', 'BONUS_COMPUTERS')],
  eff=[('CommerceChanges', commerce(0, 4, 1))],
  props=[('EDUCATION', 3)],
  flav=[('SCIENCE', 4), ('CULTURE', 1)],
  summary='+4 research, +1 culture, education 3; needs power and Computers',
  pedia="Some research needs more eyes than any laboratory can pay for. Citizen science projects ask volunteers to "
        "collect or classify data, and the Internet multiplied them. When Galaxy Zoo began in 2007, its scientists "
        "hoped that 20,000 to 30,000 people would help sort 900,000 galaxies by shape; in its first round more than "
        "100,000 volunteers made over 40 million classifications in about 175 days. A citizen science hub designs "
        "such projects, trains volunteers, checks their work against experts and returns the results to them, "
        "and its data now also trains computers to recognise species.",
  strategy="Organising volunteers to help with research adds research, education and a little culture to a powered "
           "city with Computers.",
  icon='A spiral galaxy on a laptop screen with simple shape buttons beneath it, a person\'s hand on the touchpad. '
       'Deep space blue, white and violet.')

# ---------------------------------------------------------------- Smart Fabrics (col 126)
B(key='HZ_TECHNICAL_TEXTILE_MILL', name='Technical Textile Mill', tech=T['SMART_FABRICS'], adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 2),
  gates=[POWER, ('PrereqBonuses', bonuses(FIBRES))],
  eff=[('YieldChanges', yields(0, 3)), ('CommerceChanges', commerce(2))],
  props=[('AIR_POLLUTION', 2)],
  flav=[('PRODUCTION', 4), ('GOLD', 2)],
  summary='+3 production, +2 gold, air pollution 2; needs power and Cloth, Nylon or Kevlar',
  pedia="Technical textiles are fabrics made for what they do rather than how they look: strength, resistance to "
        "fire or chemicals, filtering, insulation. A technical textile mill weaves, knits and bonds them for other "
        "industries. Its products include geotextiles that reinforce embankments and drain roads, cloths that "
        "filter air and liquids, seat belts and the covers of trucks, fabrics that protect crops, protective "
        "clothing, and medical textiles from dressings to implants. Many are invisible once in use, buried in a "
        "road, hidden in a car or sewn inside a patient, but without them much of modern building, transport and medicine would not work.",
  strategy="Weaving fabrics for industry and medicine adds production and gold to a powered city with cloth, nylon "
           "or kevlar.",
  icon='A wide roll of tough black geotextile fabric unrolling across a road bed beside a roll of bright yellow '
       'webbing. Black, yellow and earth brown.')

# ---------------------------------------------------------------- Missile Defense (col 126)
B(key='HZ_ANTI_BALLISTIC_MISSILE_BATTERY', name='Anti-Ballistic Missile Battery', tech=T['MISSILE_DEFENSE'],
  adv='ADVISOR_MILITARY', sizes=(1, 1, 1, 2),
  # reviewer: the live Missile Warning Radar on the same tech carries the same nuke and preparedness lines; the
  # battery is made the radar's add-on (interceptors fire on its warning) instead of a parallel copy
  gates=[POWER, ('PrereqInCityBuildings', blist(['BUILDING_HZ_MISSILE_WARNING_RADAR']))],
  eff=[('CommerceChanges', commerce(-2)), ('iNukeModifier', -15)],
  props=[('HZ_PREPAREDNESS', 2)],
  flav=[('MILITARY', 4)],
  summary='-15 percent nuclear damage, -2 gold, preparedness 2; needs power and a Missile Warning Radar',
  pedia="The idea of shooting down a missile in flight is as old as the German V-2 of the Second World War. In the "
        "Cold War both superpowers built anti-ballistic missile batteries: interceptors in silos or on launchers, "
        "guided by great radars, meant to destroy incoming warheads high above their targets. Moscow was ringed by "
        "the A-35 system and later its successor, the A-135. Because such defences could encourage the other side to "
        "build more missiles to overwhelm them, the ABM Treaty of 1972 limited them. Newer systems in several "
        "countries are built against smaller attacks and tested against decoys as well as warheads.",
  strategy="Interceptor missiles reduce the damage of a nuclear attack on a powered city with a Missile Warning "
           "Radar, at a small cost in gold.",
  icon='A slim interceptor missile leaping from an open silo at night, a large flat radar face glowing behind it. '
       'Night blue, white flame and steel.')

# ---------------------------------------------------------------- Grid Storage (col 129)
B(key='HZ_GRID_CONTROL_ROOM', name='Grid Control Room', tech=T['GRID_STORAGE'], adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 2),
  gates=[POWER, ('PrereqInCityBuildings', blist(['BUILDING_POWER_LINES']))],
  eff=[('YieldModifiers', yields(0, 5))],
  flav=[('PRODUCTION', 5)],
  summary='+5 percent production; needs power and Power Lines',
  pedia="Electricity cannot simply be stored in the wires: at every moment a power grid must produce exactly what it "
        "consumes, or its frequency drifts and machines trip out. A grid control room keeps that balance. "
        "Dispatchers watch the demand of a whole region on a wall of displays, order power stations up and down, "
        "call on pumped-storage plants, batteries and other storage when demand peaks or wind and sun fall away, "
        "and isolate faults before they spread into a blackout. As more of the supply comes from variable "
        "renewables, the room's work of balancing becomes the heart of the system.",
  strategy="Balancing the power grid makes every workshop of a powered city with power lines more productive.",
  icon='A dispatcher at a curved desk before a huge wall map of power lines glowing green and red. Dark blue, green '
       'lines and red alerts.')

B(key='HZ_FLYWHEEL_STORAGE_HALL', name='Flywheel Storage Hall', tech=T['GRID_STORAGE'], adv='ADVISOR_ECONOMY',
  gates=[POWER, ('PrereqInCityBuildings', blist(['BUILDING_POWER_LINES']))],
  eff=[('YieldChanges', yields(0, 4))],
  flav=[('PRODUCTION', 4)],
  summary='+4 production; needs power and Power Lines',
  pedia="A flywheel stores energy as motion. Spun up by an electric motor when power is plentiful, it keeps turning "
        "and gives the energy back through the same machine, working as a generator, within moments of being "
        "asked. Modern units have rotors of carbon-fibre composite on magnetic bearings, spinning at 20,000 to more "
        "than 50,000 revolutions a minute inside vacuum enclosures to cut friction; grid-scale machines use far "
        "heavier, slower rotors. A storage hall lines up rows of such cylinders, buried or behind heavy walls in case "
        "a rotor fails, to steady the grid over seconds and minutes.",
  strategy="Rows of fast flywheels steady the grid and add production to a powered city with power lines.",
  icon='Rows of squat steel cylinders standing in a clean hall, one cut away to show a spinning dark rotor inside. '
       'Steel grey, black and electric blue.')

# ---------------------------------------------------------------- Streaming Media (col 129)
B(key='HZ_PODCAST_STUDIO', name='Podcast Studio', tech=T['STREAMING_MEDIA'], adv='ADVISOR_CULTURE',
  gates=[POWER],
  eff=[('CommerceChanges', commerce(0, 0, 3)), ('iHappiness', 1)],
  flav=[('CULTURE', 4)],
  summary='+3 culture, +1 happiness; needs power',
  pedia="The word podcast, from iPod and broadcast, was coined in February 2004 by the journalist Ben Hammersley in "
        "an article for The Guardian, and that September the term was taken up by the audio bloggers who made such shows. "
        "Anyone with a microphone could publish a programme that listeners subscribed to and heard whenever they "
        "liked. A podcast studio is usually small: a quiet room with soft walls, a table of microphones, headphones "
        "and a mixing desk, hired by the hour to hosts of interviews, comedy, true crime, history and news who need "
        "better sound than a bedroom can give.",
  strategy="A studio for audio shows adds culture and a little happiness to a powered city.",
  icon='Two microphones on arms facing each other across a small table, headphones lying beside them, a red on-air '
       'light above. Black, red and warm wood.')

# ---------------------------------------------------------------- Digital Rights (col 129)
B(key='HZ_DATA_TRUST_OFFICE', name='Data Trust Office', tech=T['DIGITAL_RIGHTS'], adv='ADVISOR_ECONOMY',
  gates=[POWER],
  eff=[('CommerceChanges', commerce(3)), ('iHappiness', 1)],
  flav=[('GOLD', 3), ('GROWTH', 1)],
  summary='+3 gold, +1 happiness; needs power',
  pedia="Personal data is gathered by everyone who sells, treats or serves us, and individuals have little power to "
        "say how it is used. A data trust or data cooperative turns this round: members place their data in an "
        "institution they own and control, which keeps it in personal data stores, lets each member take a copy, "
        "and decides on their behalf, under rules they set, which researchers, doctors or firms may use it and on "
        "what terms. Its supporters see it as a counterweight to data brokers and the large companies that live on "
        "data; it can also pool records for medical research that no single member could offer.",
  strategy="Holding personal data in trust for its members adds gold and a little happiness to a powered city.",
  icon='A glowing padlock holding together a bundle of thin data cables, many small hands resting on it. Gold, deep '
       'blue and white.')

# ---------------------------------------------------------------- Citizens' Assemblies (col 133)
B(key='HZ_NEIGHBOURHOOD_BUDGET_FORUM', name='Neighbourhood Budget Forum', tech=T['CITIZENS_ASSEMBLIES'],
  adv='ADVISOR_ECONOMY',
  gates=[],
  eff=[('iHappiness', 1), ('iMaintenanceModifier', -5)],
  flav=[('GOLD', 3), ('GROWTH', 1)],
  summary='+1 happiness, -5 percent maintenance',
  pedia="In participatory budgeting the residents of a city decide how part of its budget is spent. The first full "
        "process was run in Porto Alegre in Brazil from 1989: each year neighbourhood assemblies met, listed their "
        "needs, chose delegates and voted on priorities for local works, and the city spent its investment budget "
        "accordingly. The idea spread to many cities around the world in many forms. A neighbourhood budget forum is the room where such meetings are held and the office that prepares "
        "the figures, counts the votes and reports back on what was built.",
  strategy="Letting residents allot part of the budget makes them happier and the city cheaper to run.",
  icon='A crowded community hall with residents raising coloured voting cards toward a whiteboard of projects. '
       'Warm wood, coloured cards and white.')

B(key='HZ_SORTITION_OFFICE', name='Sortition Office', tech=T['CITIZENS_ASSEMBLIES'], adv='ADVISOR_CULTURE',
  # reviewer: the live Deliberation Hall on the same tech is the room of the assemblies drawn by lot (its text says
  # so) and has the same happiness line; the office that runs the draw is made its add-on
  gates=[('PrereqInCityBuildings', blist(['BUILDING_HZ_DELIBERATION_HALL']))],
  eff=[('iHappiness', 2)],
  flav=[('CULTURE', 2), ('GROWTH', 2)],
  summary='+2 happiness; needs a Deliberation Hall',
  pedia="Sortition is the choice of officials by lot. Athenian democracy filled many offices this way, using "
        "allotment machines called kleroteria to prevent the rich from buying their way into power, and some parts "
        "of Switzerland used random selection between 1640 and 1837 against corruption. Modern citizens' "
        "assemblies revive it: invitations go out at random, often to tens of thousands of households, and from "
        "those who reply a small body is drawn that matches the population, to hear experts and recommend policy, as "
        "assemblies in British Columbia and Ontario did. A sortition office runs the draw.",
  strategy="Drawing citizens' assemblies by lot gives people a fair voice and makes a city with a Deliberation Hall "
           "happier.",
  icon='A hand drawing a single white token from a glass drum full of coloured tokens. Glass, white and many '
       'colours.')

# ---------------------------------------------------------------- Space Weather Forecasting (col 136)
B(key='HZ_MAGNETOMETER_STATION', name='Magnetometer Station', tech=T['SPACE_WEATHER_FORECASTING'],
  adv='ADVISOR_SCIENCE',
  gates=[],
  eff=[('CommerceChanges', commerce(0, 4))],
  props=[('HZ_PREPAREDNESS', 3), ('EDUCATION', 2)],
  flav=[('SCIENCE', 4)],
  summary='+4 research, preparedness 3, education 2',
  pedia="In 1833 Carl Friedrich Gauss, head of the geomagnetic observatory at Gottingen, published a method of "
        "measuring the Earth's magnetic field, and observatories have recorded it ever since. A magnetometer "
        "station keeps sensitive instruments in a quiet hut, far from iron and traffic, and sends its readings to "
        "the space weather forecasters. When a storm from the Sun strikes the Earth's magnetic field, the readings "
        "swing; in 1989 such a storm drove currents through the ground that disrupted power across most of Quebec. "
        "Warned in time, grid operators can protect their transformers.",
  strategy="Recording the Earth's magnetic field adds research and education and helps a city prepare for solar "
           "storms.",
  icon='A small wooden hut in a snowy field under green aurora curtains, a thin cable running to an instrument post. '
       'Aurora green, snow white and night blue.')

# ---------------------------------------------------------------- Quantum Entanglement (col 136)
B(key='HZ_QUANTUM_KEY_DISTRIBUTION_LINK', name='Quantum Key Distribution Link', tech=T['QUANTUM_ENTANGLEMENT'],
  adv='ADVISOR_ECONOMY', sizes=(1, 1, 1, 2),
  gates=[POWER, ('Bonus', 'BONUS_COMPUTERS')],
  eff=[('CommerceChanges', commerce(3)), ('iEspionageDefense', 10)],
  flav=[('GOLD', 3), ('ESPIONAGE', 3)],
  summary='+3 gold, +10 espionage defence; needs power and Computers',
  pedia="Quantum key distribution lets two parties share a secret key for encryption with security guaranteed by "
        "physics. The first protocol, BB84, was invented in 1984 by Charles Bennett and Gilles Brassard. Single "
        "photons, or entangled pairs of them, are sent along an optical fibre or through the air; because measuring a "
        "quantum state disturbs it, anyone listening in introduces errors that the two ends can detect, and if the "
        "errors stay below a threshold the key they distil is secure. A link needs special light sources and "
        "single-photon detectors at each end.",
  strategy="Keys exchanged by quantum light make the city's secrets safer from spies and add some gold. It needs "
           "power and Computers.",
  icon='Two small boxes joined by a glowing fibre cable with a pair of linked light dots travelling along it. '
       'Black, violet and white.')

# ---------------------------------------------------------------- Solid-State Lighting (col 136)
B(key='HZ_LED_FOUNDRY', name='LED Foundry', tech=T['SOLID_STATE_LIGHTING'], adv='ADVISOR_ECONOMY',
  sizes=(1, 1, 1, 2),
  gates=[POWER, ('PrereqOrBuildings', blist(CHIP_LINE))],
  eff=[('YieldChanges', yields(0, 4)), ('CommerceChanges', commerce(1))],
  props=[('AIR_POLLUTION', 1)],
  flav=[('PRODUCTION', 4), ('GOLD', 1)],
  summary='+4 production, +1 gold, air pollution 1; needs power and a Factory (Microchips) or an Electronics '
          'Manufacturing District',
  pedia="Light-emitting diodes became practical components in 1962 but glowed only in infrared and red until "
        "Shuji Nakamura, building on the work of Isamu Akasaki and Hiroshi Amano, made the first bright blue LEDs "
        "from gallium nitride in Japan in 1993; the three shared the Nobel Prize in Physics in 2014. Blue light "
        "partly turned yellow by a phosphor coating gives white, and LEDs began to replace bulbs and street lamps "
        "everywhere. An LED foundry grows thin crystal layers on wafers in hot reactors, patterns and cuts them into "
        "tiny chips, and coats and packages them.",
  strategy="Growing LED chips adds production and a little gold to a powered city that makes microchips.",
  icon='A round wafer covered in a grid of tiny chips, one of them glowing brilliant blue-white. Silver, blue-white '
       'and black.')

# ---------------------------------------------------------------- Slum Upgrading (col 137)
B(key='HZ_COMMUNITY_WATER_KIOSK', name='Community Water Kiosk', tech=T['SLUM_UPGRADING'], adv='ADVISOR_GROWTH',
  gates=[],
  eff=[('iHealth', 2)],
  props=[('DISEASE', -5)],
  flav=[('GROWTH', 4)],
  summary='+2 health, disease -5',
  pedia="Where pipes do not reach every house, clean water is sold by the bucket. A water kiosk is a small booth "
        "on the mains, usually with four taps on the outside and an attendant inside, who sells tap water by the "
        "container at a set price; where the supply is intermittent it keeps a storage tank. Kiosks of this kind "
        "serve informal settlements in Cameroon, Haiti, Kenya, Malawi, Mongolia, Tanzania, Zambia and other "
        "countries. Run by a utility, a community group or a small trader, a well-kept kiosk saves families long "
        "walks to unsafe wells and cuts the waterborne diseases that strike crowded districts.",
  strategy="Selling clean water in crowded districts adds health and fights disease.",
  icon='A small blue-painted booth with four taps on its front and yellow jerrycans lined up beneath them. Blue, '
       'yellow and dusty red earth.')

B(key='HZ_SELF_HELP_HOUSING_OFFICE', name='Self-Help Housing Office', tech=T['SLUM_UPGRADING'], adv='ADVISOR_GROWTH',
  gates=[],
  eff=[('iHappiness', 1), ('YieldChanges', yields(0, 2))],
  props=[('CRIME', -5)],
  flav=[('GROWTH', 3), ('PRODUCTION', 2)],
  summary='+1 happiness, +2 production, crime -5',
  pedia="Cities growing faster than anyone can build for them have a choice: bulldoze the shacks their newcomers "
        "put up, or help them build better. A self-help housing office takes the second road before the shacks go "
        "up. On open land at the edge of the city it lays out new plots already served with water, drains, paths "
        "and lighting, allots them to incoming families, and supports them as they build their own homes over "
        "years, room by room, with loans for materials, standard plans and technical advice. What begins as a "
        "field of marked plots and taps grows into a settled district of the city.",
  strategy="Helping families build their own homes on serviced plots adds happiness and production and reduces "
           "crime.",
  icon='A half-built concrete block house with a family laying bricks, a numbered plot marker and a water tap in '
       'front. Grey block, red brick and sky blue.')

# ---------------------------------------------------------------- Gerontology (col 137)
B(key='HZ_ADULT_DAY_CENTRE', name='Adult Day Centre', tech=T['GERONTOLOGY'], adv='ADVISOR_GROWTH',
  gates=[],
  eff=[('iHealth', 1), ('iHappiness', 1)],
  flav=[('GROWTH', 4)],
  summary='+1 health, +1 happiness',
  pedia="An adult day centre looks after older or disabled people during the day and sends them home in the "
        "evening. Its guests come for company, meals, exercise, games and outings, for help with medicines and "
        "personal care, and in some centres for therapy or nursing; many centres also provide transport. For the "
        "families who care for them it is respite: the hours in which they can work, rest or run their own lives, "
        "and the support groups many centres run help them carry a burden that grows heavier as illnesses such as "
        "dementia advance.",
  strategy="Day care for older people adds health and happiness.",
  icon='Older people around a bright table playing a board game with a carer, a garden window behind them. Warm '
       'yellow, soft green and white.')

# ---------------------------------------------------------------- Electric Vehicles (col 137)
B(key='HZ_CHARGING_HUB', name='Charging Hub', tech=T['ELECTRIC_VEHICLES'], adv='ADVISOR_ECONOMY',
  # reviewer: the live core Electric Vehicle Recharging Station (TECH_FUEL_CELLS col 121) is the city's charging
  # point; the hub of fast chargers is made its add-on and retires as it does (Teleportation -> Wireless EV Charging)
  gates=[POWER, ('PrereqInCityBuildings', blist(['BUILDING_ELECTRIC_VEHICLE_RECHARGING_STATION']))],
  eff=[('CommerceChanges', commerce(2))],
  props=[('AIR_POLLUTION', -6)],
  obs=('TECH_TELEPORTATION', 'BUILDING_WIRELESS_EV_CHARGING'),
  flav=[('GOLD', 3), ('GROWTH', 1)],
  summary='+2 gold, air pollution -6; needs power and an Electric Vehicle Recharging Station; gives way to Wireless '
          'EV Charging',
  pedia="An electric car can be charged slowly from an ordinary socket or a single charging post, but long journeys "
        "and busy drivers need more. A charging hub gathers many charging points in one place, beside a motorway, "
        "a shopping centre or a depot. Its slower points supply alternating current, which the car's own onboard "
        "charger converts for the battery; its fast chargers deliver direct current straight to the battery, "
        "filling it in a fraction of the time. A large hub needs its own connection to the grid, sometimes with "
        "batteries or solar panels of its own, and a cafe for drivers who wait.",
  strategy="A hub of fast chargers cleans the air and adds a little gold to a powered city that already charges "
           "electric cars.",
  icon='A row of tall charging posts with cables plugged into small cars under a canopy of solar panels. White, '
       'green and dark grey.')

B(key='HZ_BATTERY_SWAP_STATION', name='Battery Swap Station', tech=T['ELECTRIC_VEHICLES'], adv='ADVISOR_ECONOMY',
  gates=[POWER, ('Bonus', 'BONUS_ELECTROLYTIC_CELLS')],
  eff=[('CommerceChanges', commerce(3))],
  props=[('AIR_POLLUTION', -3)],
  flav=[('GOLD', 3)],
  summary='+3 gold, air pollution -3; needs power and Electrolytic Cells',
  pedia="Instead of waiting for a battery to charge, a driver can exchange it for a full one. The idea is old: an "
        "exchangeable battery service was proposed as early as 1896, and between 1910 and 1924 the Hartford Electric "
        "Light Company in the United States offered one for electric trucks. Swap stations returned with modern "
        "electric vehicles. For cars, an automated station lifts out the flat pack from below and fits a charged one "
        "in a few minutes; for scooters and mopeds, riders simply pull a battery from a cabinet on the pavement and "
        "push in the empty one.",
  strategy="Exchanging flat batteries for full ones adds gold and cleans the air of a powered city with "
           "electrolytic cells.",
  icon='A small car raised on a platform while a robot cart slides a flat battery pack out from underneath. Silver, '
       'electric green and dark grey.')

# ---------------------------------------------------------------- Thermal Protection Systems (col 137)
B(key='HZ_ABLATIVE_SHIELD_WORKSHOP', name='Ablative Shield Workshop', tech=T['THERMAL_PROTECTION'],
  adv='ADVISOR_SCIENCE', sizes=(1, 1, 1, 2),
  gates=[('PrereqOrBuildings', blist(ROCKET_LINE))],
  eff=[('YieldChanges', yields(0, 2)), ('CommerceChanges', commerce(0, 2)), ('iSpaceProductionModifier', 5)],
  flav=[('SCIENCE', 3), ('PRODUCTION', 3)],
  summary='+2 production, +2 research, +5 percent space production; needs a Jet Propulsion Laboratory or Rocket '
          'Fuel Refinery',
  pedia="An ablative heat shield protects a returning capsule by burning away. The material for the Apollo command "
        "module, made by the Avco company and later known as AVCOAT 5026-39, was an epoxy resin with special "
        "additives filled into a honeycomb matrix of fibreglass and phenolic resin built directly onto the shield. "
        "During entry its surface chars and erodes, carrying the heat away with it. A reformulated version was "
        "chosen for the Orion capsule. An ablative shield workshop lays up the honeycomb, fills it, cures and "
        "machines the shield to shape, and tests samples of every batch.",
  strategy="Making ablative heat shields speeds the building of spacecraft and adds production and research to a "
           "city with a rocket laboratory or fuel refinery.",
  icon='A large round capsule heat shield made of a honeycomb of small cells, a technician filling one cell with a '
       'gun. Tan, grey and white.')

# ---------------------------------------------------------------- Existential Risk Studies (col 137)
B(key='HZ_PANDEMIC_PREPAREDNESS_OFFICE', name='Pandemic Preparedness Office', tech=T['EXISTENTIAL_RISK_STUDIES'],
  adv='ADVISOR_GROWTH',
  gates=[],
  eff=[('iHealth', 1)],
  props=[('DISEASE', -10), ('HZ_PREPAREDNESS', 3)],
  flav=[('GROWTH', 4)],
  summary='+1 health, disease -10, preparedness 3',
  pedia="A new disease can cross the world in the time it takes to fly, and a public health system that waits for "
        "it to arrive is already too late. A pandemic preparedness office plans ahead: it keeps stockpiles of masks, "
        "medicines and equipment, writes and rehearses plans with hospitals and emergency services, and supports "
        "the active surveillance that detects new cases early so that outbreaks can be stopped quickly. It also "
        "works on the supply routes for vaccines and tests, including those that must reach places with weak health "
        "systems and no reliable refrigeration.",
  strategy="Planning for the next pandemic fights disease and makes a city better prepared.",
  icon='Shelves of boxed masks and vials in a warehouse, a world map with marked outbreaks on the wall. White, '
       'medical blue and red markers.')

B(key='HZ_MAXIMUM_CONTAINMENT_LABORATORY', name='Maximum Containment Laboratory',
  tech=T['EXISTENTIAL_RISK_STUDIES'], adv='ADVISOR_SCIENCE', sizes=(1, 1, 1, 2),
  gates=[POWER, ('PrereqOrBuildings', blist(BIO_LINE))],
  eff=[('CommerceChanges', commerce(0, 4))],
  props=[('DISEASE', -5), ('EDUCATION', 3)],
  flav=[('SCIENCE', 4), ('GROWTH', 1)],
  summary='+4 research, disease -5, education 3; needs power and a Biology Lab or Laboratory',
  pedia="The most dangerous pathogens, for which there may be no vaccine or cure, are studied only at biosafety "
        "level 4, the highest of the four levels of containment. Such a laboratory is a building within a building: "
        "special airflow systems, several containment rooms and sealed containers keep the agents in, staff work in "
        "positive-pressure suits fed with clean air, so that any leak blows outward, and what leaves is sterilised "
        "in the laboratory itself. In these rooms scientists develop tests, vaccines and treatments for diseases that could become "
        "the next pandemic.",
  strategy="A sealed laboratory for the most dangerous germs adds research and education and fights disease in a "
           "powered city with a biology laboratory.",
  icon='A scientist in a blue full-body pressure suit with an air hose, working at a sealed cabinet behind thick '
       'glass. Blue suit, yellow hose and white.')

# ---------------------------------------------------------------- Supply Chains (col 137)
B(key='HZ_FREIGHT_FORWARDERS_OFFICE', name="Freight Forwarder's Office", tech=T['SUPPLY_CHAINS'],
  adv='ADVISOR_ECONOMY',
  gates=[],
  eff=[('iTradeRoutes', 1), ('CommerceChanges', commerce(2))],
  flav=[('GOLD', 4)],
  summary='+1 trade route, +2 gold',
  pedia="A freight forwarder rarely moves goods itself. It arranges their journey for others: books space on ships, "
        "aircraft, trains and trucks, combines small consignments into full containers, negotiates rates, tracks the "
        "shipment and prepares the invoices, export declarations, bills of lading and customs papers that every "
        "border demands. The trade began, it is said, with innkeepers in London in the early nineteenth century who "
        "held and sent on the belongings of their guests. Today forwarders, many of them also offering warehousing, "
        "cargo insurance and customs brokerage, tie together the long supply chains on which manufactured goods travel.",
  strategy="Arranging shipments for others adds a trade route and some gold.",
  icon='A desk covered in shipping papers and stamps before a window onto stacked coloured containers and a crane. '
       'Paper white, container red and blue.')

B(key='HZ_PARCEL_LOCKER_BANK', name='Parcel Locker Bank', tech=T['SUPPLY_CHAINS'], adv='ADVISOR_ECONOMY',
  gates=[POWER],
  eff=[('CommerceChanges', commerce(2)), ('iHappiness', 1)],
  flav=[('GOLD', 3), ('GROWTH', 1)],
  summary='+2 gold, +1 happiness; needs power',
  pedia="Deliveries fail when nobody is home. A parcel locker bank is a wall of small steel doors in a station, "
        "a supermarket or a street, where couriers leave parcels at any hour and customers collect them with a code "
        "sent to their telephone. The first automated electronic parcel lockers were built by a German postal "
        "service with an Austrian maker of security hardware, and went into a pilot service in Dortmund and Mainz "
        "in late 2001. Lockers spread with online shopping, and large online retailers now run networks of their "
        "own, saving couriers wasted trips and customers missed deliveries.",
  strategy="Automated lockers for parcels add gold and a little happiness to a powered city.",
  icon='A wall of yellow and grey locker doors with one small door open and a parcel inside, a keypad screen in the '
       'middle. Yellow, grey and black.')


# ====================================================================================== WRITE
def main():
    sys.path.insert(0, HERE)
    import emit_zm as X
    entries, art = X.write_all(sys.modules[__name__])
    print('written: %d buildings, %d text entries, %d art rows' % (len(SPEC), len(entries), len(art) - 1))
    for e in SPEC:
        print('  %-40s %-34s %6d  %s' % (e['key'], e['tech'][8:], cost(e), e['summary']))


if __name__ == '__main__':
    sys.modules.setdefault('gen_zm', sys.modules[__name__])
    main()
