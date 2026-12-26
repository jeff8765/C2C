# Batch FW generator: 30 World Wonders + 6 National Wonders for the Nanotech, Transhuman and Stellar eras on Earth.
# Edit the SPEC below and re-run:  python gen.py   (writes the building XML, the GameText XML and the art request TSV)
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
FW = os.path.dirname(HERE)
HZ = os.path.dirname(os.path.dirname(FW))
R = json.load(open(os.path.join(HZ, 'tools', 'hz_refs.json'), encoding='utf-8'))
COST_BASE = dict((int(k), v) for k, v in R['cost_base'].items())

def cost(tech, kind):
    x = R['techs'][tech]['x']
    return COST_BASE[x] * (6 if kind == 'WW' else 2)

# ----------------------------------------------------------------------------------------- block helpers
def trim(vals):
    vals = list(vals)
    while vals and vals[-1] == 0:
        vals.pop()
    return vals

def commerce(g=0, r=0, c=0, e=0):
    return ('list', 'iCommerce', trim([g, r, c, e]))

def yields(f=0, p=0, c=0):
    return ('list', 'iYield', trim([f, p, c]))

def blist(tag, items):
    return ('raw', [(tag, b) for b in items])

def amounts(pairs):
    return ('raw', [('PrereqBuilding', [('BuildingType', b), ('iNumBuildingNeeded', n)]) for b, n in pairs])

def terrains(ts):
    return ('raw', [('PrereqTerrain', [('TerrainType', t), ('bPrereqTerrain', 1)]) for t in ts])

def features(fs):
    return ('raw', [('PrereqFeature', [('FeatureType', f), ('bPrereqFeature', 1)]) for f in fs])

def props(pairs):
    return ('raw', [('PropertySource', [('PropertySourceType', 'PROPERTYSOURCE_CONSTANT'), ('PropertyType', p), ('iAmountPerTurn', a)]) for p, a in pairs])

def props_all(pairs):
    return ('raw', [('Property', [('PropertyType', p), ('iPropertyValue', v)]) for p, v in pairs])

def gbec(pairs):
    return ('raw', [('BuildingExtraCommerce', [('BuildingType', b), ('CommerceChanges', commerce(*c))]) for b, c in pairs])

def gbpm(pairs):
    return ('raw', [('BuildingProductionModifier', [('BuildingType', b), ('iProductionModifier', m)]) for b, m in pairs])

def bhappy(pairs):
    return ('raw', [('BuildingHappinessChange', [('BuildingType', b), ('iHappinessChange', h)]) for b, h in pairs])

def free_spec(pairs):
    return ('raw', [('FreeSpecialistCount', [('SpecialistType', s), ('iFreeSpecialistCount', n)]) for s, n in pairs])

def spec_slots(pairs):
    return ('raw', [('SpecialistCount', [('SpecialistType', s), ('iSpecialistCount', n)]) for s, n in pairs])

def terrain_yields(pairs):
    return ('raw', [('TerrainYieldChange', [('TerrainType', t), ('YieldChanges', yields(*y))]) for t, y in pairs])

def plot_yields(pairs):
    return ('raw', [('PlotYieldChange', [('PlotType', pt), ('Yields', yields(*y))]) for pt, y in pairs])

def free_bonuses(pairs):
    return ('raw', [('ExtraFreeBonus', [('FreeBonus', b), ('iNumFreeBonuses', n)]) for b, n in pairs])

def flavors(pairs):
    return ('raw', [('Flavor', [('FlavorType', f), ('iFlavor', n)]) for f, n in pairs])

FORESTS = ['FEATURE_FOREST_YOUNG', 'FEATURE_FOREST', 'FEATURE_FOREST_ANCIENT', 'FEATURE_JUNGLE']
VOLCANOES = ['FEATURE_VOLCANO_ACTIVE', 'FEATURE_VOLCANO_DORMANT', 'FEATURE_PLATY_FUJI', 'FEATURE_PLATY_SOPKA', 'FEATURE_PLATY_KRAKATOA', 'FEATURE_PLATY_KILIMANJARO']
COLD = ['TERRAIN_TAIGA', 'TERRAIN_TUNDRA', 'TERRAIN_PERMAFROST', 'TERRAIN_ICE']
DESERTS = ['TERRAIN_DESERT', 'TERRAIN_DUNES']

# ----------------------------------------------------------------------------------------- the spec
# Each entry: key (Type without BUILDING_), kind WW/NW, name, tech, advisor, sizes (Size, Count, Materials, Complexity),
# gates [(tag, value)], effects [(tag, value)], gp (unit, rate) or None, flavors, nuke (bool), pedia, strategy,
# art icon subject, art splash subject, art notes.
SPEC = []
def W(**k):
    SPEC.append(k)

# ======================================================================================= NANOTECH
W(key='HZ_DESTINATION_EARTH', kind='WW', name='Destination Earth', tech='TECH_UBIQUITOUS_COMPUTING', adv='ADVISOR_SCIENCE', sizes=(0, 0, 0, 2),
  gates=[('iPrereqPopulation', 10), ('bPrereqPower', 1),
         ('PrereqInCityBuildings', blist('BuildingType', ['BUILDING_CLIMATE_SATELLITE'])),
         ('PrereqAmountBuildings', amounts([('BUILDING_WEATHER_STATION', 3)]))],
  eff=[('CommerceChanges', commerce(0, 10)),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_WEATHER_STATION', (0, 2)), ('BUILDING_CLIMATE_SATELLITE', (0, 2))]))],
  gp=('UNIT_SCIENTIST', 2), flav=[('FLAVOR_SCIENCE', 10), ('FLAVOR_GROWTH', 2)], nuke=True,
  pedia="Destination Earth is a European Union programme, launched in 2022 and run by the European Space Agency, the European Centre for Medium-Range Weather Forecasts and EUMETSAT, to build a 'digital twin' of the planet: a model of the atmosphere, oceans, ice and land detailed enough to answer what-if questions. Its first two twins simulate weather extremes such as floods, heatwaves and storms a few kilometres at a time, and the climate decades ahead, so that a city can test a new sea wall or a farmer a new crop before spending money. The models run on the European supercomputers LUMI in Finland, Leonardo in Italy and MareNostrum 5 in Spain and feed on satellite and ground observations. The aim is a full replica of the Earth system by about 2030; the obstacles are the flood of data and the computing power that kilometre-scale simulation of the whole globe demands.",
  strat="Every Weather Station and Climate Satellite you own starts to yield research, and the twin itself adds research and Great Scientist points. Build it once several of your cities already watch the sky.",
  icon="A glowing wireframe globe made of fine blue grid lines and data points, half of it rendered as a realistic blue-and-white Earth, hovering above a dark server rack.",
  splash="A vast dim supercomputer hall with rows of black server cabinets and blue status lights; above the aisle floats a huge holographic Earth with swirling cloud bands, storm spirals and coloured temperature layers, and a few engineers stand looking up at it.",
  notes="Cool blues and cyan on near-black; clean modern technical look, soft glow from the hologram.")

W(key='HZ_BERING_STRAIT_CROSSING', kind='WW', name='Bering Strait Crossing', tech='TECH_AUTOMATED_TRAFFIC', adv='ADVISOR_ECONOMY', sizes=(3, 0, 2, 2),
  gates=[('bWater', 1), ('iMinAreaSize', 10), ('PrereqOrTerrain', terrains(COLD)),
         ('PrereqOrBuildings', blist('BuildingType', ['BUILDING_MAGLEV_RAILS', 'BUILDING_VACTRAIN_TERMINAL', 'BUILDING_GRAVITY_TRAIN']))],
  eff=[('CommerceChanges', commerce(5)), ('iTradeRoutes', 2), ('iForeignTradeRouteModifier', 50)],
  gp=None, flav=[('FLAVOR_GOLD', 10), ('FLAVOR_GROWTH', 2)], nuke=False,
  pedia="At its narrowest the Bering Strait is about 82 kilometres wide, with the two Diomede Islands, one Russian and one American, standing in the middle less than four kilometres apart. A fixed link across it would join the railways of Asia and North America. In 1890 the former governor of Colorado, William Gilpin, imagined a 'Cosmopolitan Railway' around the world by way of the strait; Joseph Strauss, later chief engineer of the Golden Gate Bridge, sketched a bridge across it as a student, and in the early 1900s Tsarist Russia studied a rail tunnel. The idea has returned many times since, most recently as Russian plans for a tunnel and as the 'Intercontinental Peace Bridge'. The strait itself is the easy part: sea ice, permafrost, storms and more than a thousand kilometres of empty land without any railway on either side are what have kept every scheme on paper.",
  strat="A coastal city in the cold north with a fast rail station gains extra trade routes, and its trade with foreign cities becomes far more valuable.",
  icon="A long low bridge on concrete piers crossing a grey icy sea toward a small rocky island, a sleek train on its deck.",
  splash="A modern rail bridge and tunnel portal stretching across a pale icy strait between two snowy, treeless coasts, with the flat-topped Diomede islands in the middle; a streamlined train crosses on the bridge under a low midnight sun, ice floes drifting below.",
  notes="Steel grey, ice white and pale gold arctic light; wide panoramic composition.")

W(key='HZ_ROBOCUP_2050', kind='WW', name='RoboCup 2050', tech='TECH_AUTOMATED_ROBOTICS', adv='ADVISOR_SCIENCE', sizes=(2, 0, 1, 2),
  gates=[('iPrereqPopulation', 10), ('bPrereqPower', 1),
         ('PrereqInCityBuildings', blist('BuildingType', ['BUILDING_MAJOR_LEAGUE_STADIUM']))],
  eff=[('iHappiness', 3), ('FreeSpecialistCounts', free_spec([('SPECIALIST_ENGINEER', 2)])),
       ('PropertyManipulators', props([('PROPERTY_TOURISM', 5)]))],
  gp=('UNIT_GREAT_ENGINEER', 3), flav=[('FLAVOR_SCIENCE', 6), ('FLAVOR_PRODUCTION', 6), ('FLAVOR_CULTURE', 2)], nuke=False,
  pedia="RoboCup is an international robotics competition first held at Nagoya in 1997. Its founders, among them the Japanese researchers Hiroaki Kitano, Minoru Asada and Yasuo Kuniyoshi, chose football as a test because a match needs vision, balance, planning and teamwork all at once, in real time, against an opponent. They also set the competition a deadline: by the middle of the twenty-first century a team of fully autonomous humanoid robots should beat the reigning human World Cup champions in a match played under FIFA rules. Each year thousands of students and researchers bring robots to leagues for small wheeled machines, standard humanoids and full-size walkers, alongside rescue and household challenges. Today's humanoids still fall over, lose the ball and play slowly; the engineering needed to close that gap, in legs, hands, sensors and onboard intelligence, is exactly what the founders hoped the goal would force into being.",
  strat="The city becomes a forge of Great Engineers, with free engineers of its own, and the robot matches draw visitors and lift the mood. Build it where you already have a major stadium.",
  icon="A small white humanoid robot in mid-kick striking a black-and-white football.",
  splash="A floodlit football stadium at night, packed with spectators; on the green pitch a team of white humanoid robots with glowing visors plays against human footballers in red shirts, one robot leaping to head the ball toward the goal.",
  notes="Bright pitch green, white floodlights, crowd in soft focus; energetic sports-photo feeling.")

W(key='HZ_MOHOLE', kind='WW', name='Mohole to the Mantle', tech='TECH_ACOUSTOPHORESIS', adv='ADVISOR_ECONOMY', sizes=(3, 0, 2, 2),
  gates=[('bWater', 1), ('iMinAreaSize', 10), ('bPrereqPower', 1),
         ('PrereqInCityBuildings', blist('BuildingType', ['BUILDING_ACOUSTIC_DRILLING']))],
  eff=[('YieldChanges', yields(0, 15)), ('ExtraFreeBonuses', free_bonuses([('BONUS_NICKEL_ORE', 1), ('BONUS_CHROMITE_ORE', 1)]))],
  gp=('UNIT_GREAT_ENGINEER', 2), flav=[('FLAVOR_PRODUCTION', 10), ('FLAVOR_SCIENCE', 2)], nuke=False,
  pedia="Beneath every continent and ocean lies the Mohorovicic discontinuity, the boundary between the crust and the mantle, named after the Croatian seismologist who detected it in 1909. No one has ever drilled through it. In 1957 a group of American scientists, among them Walter Munk and Harry Hess, proposed Project Mohole: since the crust under the deep ocean is only six or seven kilometres thick, a drill lowered from a ship might reach the mantle. In 1961 the converted barge CUSS I bored 183 metres into the sea floor off Guadalupe Island in water 3,600 metres deep, but costs rose and Congress cancelled the project in 1966. The Soviet Kola Superdeep Borehole on land stopped at 12,262 metres in 1989 when the rock grew too hot to drill. Japan's drilling ship Chikyu was built partly to try again; heat, pressure and the sheer length of drill string remain the obstacles.",
  strat="A coastal city with acoustic drilling gains production and Great Engineer points, and the mantle rock it brings up supplies your empire with nickel and chromite ore.",
  icon="A tall drilling derrick on a ship's deck with a long drill string vanishing down into dark water.",
  splash="A large white drilling ship with a towering derrick floating on a calm deep-blue ocean at dawn; a cut-away view below the waterline shows the drill string descending through dark water, layered sea-floor rock and pale crust into a glowing orange mantle far below.",
  notes="Deep ocean blue above, warm orange glow at the bottom; clear scientific cut-away diagram feeling.")

W(key='HZ_GIGATON_AIR_CAPTURE', kind='WW', name='Gigaton Air Capture', tech='TECH_NOVUS_CHEMISTRY', adv='ADVISOR_GROWTH', sizes=(3, 0, 2, 2),
  gates=[('iPrereqPopulation', 10), ('bPrereqPower', 1),
         ('PrereqInCityBuildings', blist('BuildingType', ['BUILDING_CHEMICALS_DISTRICT']))],
  eff=[('iHealth', 4),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_CARBON_EXCHANGE', (3,)), ('BUILDING_ECOSYSTEM_SERVICES_MARKET', (3,))])),
       ('PropertyManipulators', props([('PROPERTY_AIR_POLLUTION', -100)]))],
  gp=None, flav=[('FLAVOR_GROWTH', 8), ('FLAVOR_GOLD', 4)], nuke=False,
  pedia="Direct air capture means pulling carbon dioxide straight out of the open air. The physicist Klaus Lackner argued in 1999 that it could be done with chemical sorbents and later designed 'artificial trees' to do it. The first commercial plants are small: Climeworks' Orca in Iceland, opened in 2021, was built to capture about 4,000 tonnes a year, and its larger neighbour Mammoth, opened in 2024, about 36,000. Fans draw air over filters that bind the gas, heat releases it, and the Carbfix process pumps it into basalt, where it turns to stone within a few years. Climate scenarios that hold warming down call for removing billions of tonnes every year by mid-century, the output of hundreds of thousands of plants like Orca. The obstacles are energy and price: each tonne still costs several hundred dollars, and the machines are only worthwhile when powered by clean electricity.",
  strat="Scrubs the polluted air of its own city and keeps it healthy, while every carbon market in your empire earns more gold.",
  icon="A wall of large grey fan units in a boxy steel frame, with faint blue airflow lines being drawn into it.",
  splash="A long row of container-sized air collectors with big circular fans stretching across a volcanic Icelandic plain, steam rising from a geothermal plant behind them and snow-capped hills on the horizon under a pale overcast sky.",
  notes="Muted greys, moss green and white steam; clean industrial look, soft northern light.")

W(key='HZ_WARDENCLYFFE', kind='WW', name='Wardenclyffe World System', tech='TECH_WIRELESS_ELECTRICITY', adv='ADVISOR_ECONOMY', sizes=(2, 0, 2, 2),
  gates=[('PrereqOrBuildings', blist('BuildingType', ['BUILDING_WIRELESS_GRID', 'BUILDING_EMP_GRID', 'BUILDING_SUPERCONDUCTING_GRID']))],
  eff=[('YieldChanges', yields(0, 15)),
       ('GlobalBuildingProductionModifiers', gbpm([('BUILDING_WIRELESS_GRID', 10), ('BUILDING_EMP_GRID', 10), ('BUILDING_SUPERCONDUCTING_GRID', 10)]))],
  gp=('UNIT_GREAT_ENGINEER', 2), flav=[('FLAVOR_PRODUCTION', 10), ('FLAVOR_SCIENCE', 2)], nuke=False,
  pedia="In 1901 Nikola Tesla began building a laboratory and a 57-metre tower crowned by a great dome at Wardenclyffe on Long Island, with 150,000 dollars from the banker J. P. Morgan. The tower was the first station of what Tesla called his 'World System': it was to send telephone messages, news and pictures across the Atlantic without wires and, Tesla believed, eventually to deliver electric power to any point on Earth. Morgan withdrew his support, Marconi sent the first transatlantic radio signal with far simpler equipment, and the unfinished tower was demolished in 1917. Wireless power has since proved real at short range: in 2007 a team at MIT lit a 60-watt bulb two metres away using magnetic resonance, and microwave beams have carried tens of kilowatts across more than a kilometre. Sending power over long distances without heavy losses remains unsolved.",
  strat="Adds production to its city and speeds the construction of wireless and superconducting grids in all your cities. Build it in a city that already runs on a modern grid.",
  icon="A tall wooden lattice tower topped by a large mushroom-shaped metal dome, small sparks crackling around the dome.",
  splash="Tesla's tower on a flat grassy plain at dusk: an octagonal timber lattice tower with a huge hemispherical copper dome, a brick laboratory building beside it, and arcs of pale blue electricity reaching from the dome into a violet sky.",
  notes="Dusky violet and copper tones with electric blue highlights; early-1900s photographic mood, slightly heroic.")

W(key='HZ_QUANTUM_INTERNET', kind='WW', name='Quantum Internet', tech='TECH_QUANTUM_COMPUTING', adv='ADVISOR_SCIENCE', sizes=(0, 0, 0, 2),
  gates=[('bPrereqPower', 1), ('PrereqInCityBuildings', blist('BuildingType', ['BUILDING_QUANTUM_LAB'])),
         ('PrereqAmountBuildings', amounts([('BUILDING_CLOUD_SERVER', 4)]))],
  eff=[('CommerceChanges', commerce(0, 10, 0, 10)), ('iEspionageDefense', 30),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_CLOUD_SERVER', (0, 0, 0, 2))]))],
  gp=None, flav=[('FLAVOR_ESPIONAGE', 8), ('FLAVOR_SCIENCE', 6)], nuke=True,
  pedia="A quantum internet would link computers by sending single photons whose quantum states cannot be copied or read without disturbing them. The first use is unbreakable key exchange, proposed by Charles Bennett and Gilles Brassard in 1984: any eavesdropper leaves a trace. China's Micius satellite, launched in 2016, distributed entangled photons to ground stations 1,200 kilometres apart, and in 2021 physicists at Delft linked three quantum processors into the first small network able to pass entanglement along. In 2018 Stephanie Wehner, David Elkouss and Ronald Hanson set out the stages from such prototypes to a full network of quantum computers. The same law that makes the signals secure also makes the network hard to build: a quantum state cannot be amplified, so long links need quantum repeaters with memories that hold delicate states far longer than any device can yet manage.",
  strat="Its city becomes very hard to spy on and gains research and espionage, and every Cloud Server in your empire adds espionage points of its own.",
  icon="Two glowing points of light joined by a thin wavy beam of entangled light, with a padlock symbol at the centre.",
  splash="A clean optical laboratory at night: on a black optical table, lasers trace fine red and green beams through lenses into a fibre bundle; through a large window a ground-station telescope dome points at a satellite crossing the starry sky, a faint beam linking it to the ground.",
  notes="Dark lab with saturated laser colours; precise, cool and quiet.")

W(key='HZ_ROSETTA_PROJECT', kind='WW', name='Rosetta Project', tech='TECH_UNIVERSAL_TRANSLATOR', adv='ADVISOR_CULTURE', sizes=(1, 0, 1, 2),
  gates=[('iPrereqPopulation', 10), ('PrereqInCityBuildings', blist('BuildingType', ['BUILDING_UNIVERSAL_TRANSLATION_EXCHANGE']))],
  eff=[('CommerceChanges', commerce(0, 0, 12)), ('CommerceChangeDoubleTimes', commerce(0, 0, 1000)),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_UNIVERSAL_TRANSLATION_EXCHANGE', (0, 0, 3))])),
       ('PropertyManipulators', props([('PROPERTY_EDUCATION', 20)]))],
  gp=None, flav=[('FLAVOR_CULTURE', 10), ('FLAVOR_SCIENCE', 2)], nuke=True,
  pedia="Of the roughly 7,000 languages spoken today, linguists expect about half to fall silent within this century, many without ever having been written down. The Rosetta Project of the Long Now Foundation, the San Francisco group founded in 1996 to encourage thinking on a ten-thousand-year scale, set out to build a lasting record of all of them. Following the example of the Rosetta Stone, it gathers the same texts and word lists in as many languages as possible, together with descriptions, grammars and recordings, so that any one language could be decoded from the others. Its best-known product is the Rosetta Disk, a nickel disk about seven centimetres across on which more than 13,000 pages covering some 1,500 languages are etched so small that they must be read with a microscope; a prototype flew on the European Rosetta comet probe launched in 2004. Speakers, not archives, are what keep a language alive.",
  strat="A great source of culture that also educates its city, and every Universal Translation Exchange in your empire yields culture.",
  icon="A small round nickel disk with a ring of tiny engraved words spiralling into the centre and the word 'languages' repeated in many scripts.",
  splash="A quiet museum vault with a single pedestal under a soft spotlight holding a polished nickel disk etched with a spiral of tiny text in many scripts; behind it, a glass wall of floor-to-ceiling shelves with recordings and books, and a girl and an old woman reading together.",
  notes="Warm museum light, silver disk, deep wood and paper tones; calm and reverent.")

W(key='HZ_HUNDRED_DAYS_MISSION', kind='WW', name='100 Days Mission', tech='TECH_CYBERIMMUNOLOGY', adv='ADVISOR_GROWTH', sizes=(2, 0, 1, 2),
  gates=[('iPrereqPopulation', 10), ('bPrereqPower', 1),
         ('PrereqInCityBuildings', blist('BuildingType', ['BUILDING_LABORATORY'])),
         ('PrereqOrBuildings', blist('BuildingType', ['BUILDING_HOSPITAL', 'BUILDING_HEALTHCARE_MEGACOMPLEX']))],
  eff=[('iGlobalHealth', 2), ('PropertyManipulators', props([('PROPERTY_DISEASE', -50)]))],
  gp=('UNIT_DOCTOR', 2), flav=[('FLAVOR_GROWTH', 10), ('FLAVOR_SCIENCE', 3)], nuke=True,
  pedia="When the genetic sequence of the new coronavirus was published on 11 January 2020, it took 326 days until the first vaccine was authorised, on 2 December, a record that still left millions dead. In June 2021 the Group of Seven leading economies, meeting at Carbis Bay, adopted the 100 Days Mission, championed by the Coalition for Epidemic Preparedness Innovations, an international vaccine fund founded after the West African Ebola epidemic: to have safe and effective vaccines, tests and treatments ready within a hundred days of any new pandemic threat being identified. Meeting it would need prototype vaccines already tested against every family of viruses known to infect people, clinical trial networks on standby, manufacturing spread across every continent and rapid sharing of samples and data. Most of that does not yet exist, and the political will tends to fade between outbreaks.",
  strat="Raises health in every one of your cities and drives disease out of its own, while training Great Doctors. Build it before your cities grow large enough for epidemics to matter.",
  icon="A vaccine vial and syringe in front of a stylised virus particle, with a circular countdown dial around them.",
  splash="A bright automated vaccine factory: robotic arms filling long lines of small glass vials on conveyor belts, scientists in white suits watching screens of protein structures, and through a glass wall cargo aircraft being loaded on a runway at sunrise.",
  notes="Clinical whites and pale blues with a warm sunrise accent; hopeful, efficient mood.")

W(key='HZ_OCEAN_CLEANUP', kind='WW', name='The Ocean Cleanup', tech='TECH_DESIGNER_MICROBIOLOGY', adv='ADVISOR_GROWTH', sizes=(2, 0, 1, 2),
  gates=[('bWater', 1), ('iMinAreaSize', 10),
         ('PrereqOrBuildings', blist('BuildingType', ['BUILDING_COMMERCIAL_PORT', 'BUILDING_INTERNATIONAL_PORT', 'BUILDING_OCEAN_ADMINISTRATION']))],
  eff=[('PlotYieldChanges', plot_yields([('PLOT_OCEAN', (2,))])), ('PropertyManipulators', props([('PROPERTY_WATER_POLLUTION', -100)]))],
  gp=None, flav=[('FLAVOR_GROWTH', 10), ('FLAVOR_GOLD', 2)], nuke=False,
  pedia="The Ocean Cleanup is a Dutch foundation set up in 2013 by Boyan Slat, then eighteen, after he had dived in Greece and found more plastic bags than fish. Its systems are long floating barriers, towed slowly by ships, that gather plastic carried by the currents into a funnel where it can be lifted out. The first one, launched in 2018, broke apart; later versions have removed hundreds of tonnes from the Great Pacific Garbage Patch, a region of the North Pacific between Hawaii and California where floating debris collects. Since 2019 the foundation has also anchored solar-powered 'Interceptors' in polluted rivers to stop plastic before it reaches the sea. Biology may finish the job: in 2016 Japanese researchers found a bacterium, Ideonella sakaiensis, that digests PET plastic, and its enzymes have since been engineered to work faster. Microplastics, too small to net, remain the hardest problem.",
  strat="The city's own sea tiles yield much more food as the fisheries recover, and its waters are cleaned. Build it in a port city that works many sea tiles.",
  icon="A long curved floating barrier on blue water collecting a cluster of plastic debris into its U-shaped bend.",
  splash="Two ships towing an enormous U-shaped floating barrier across a sunlit Pacific swell; inside the curve a mass of coloured plastic debris is being lifted out in a net, seabirds circling above and clear turquoise water outside the barrier.",
  notes="Bright ocean blues, orange barrier, scattered colourful plastic; optimistic documentary-photo style.")

W(key='HZ_CIVILIAN_CLIMATE_CORPS', kind='NW', name='Civilian Climate Corps', tech='TECH_ENVIRONMENTAL_ECONOMICS', adv='ADVISOR_GROWTH', sizes=(1, 0, 0, 1),
  gates=[('PrereqInCityBuildings', blist('BuildingType', ['BUILDING_ECOSYSTEM_SERVICES_MARKET']))],
  eff=[('CommerceChanges', commerce(0, 0, 5)), ('iWorkerSpeedModifier', 25),
       ('PropertyManipulators', props([('PROPERTY_AIR_POLLUTION', -25)]))],
  gp=None, flav=[('FLAVOR_GROWTH', 8), ('FLAVOR_PRODUCTION', 4)], nuke=False,
  pedia="Between 1933 and 1942 the Civilian Conservation Corps, a New Deal programme, gave work to about three million unemployed young Americans. Living in camps run with the help of the army, they planted some three billion trees, built trails, firebreaks and park buildings, and fought soil erosion across the country. In 2021 a new 'Civilian Climate Corps' was proposed on the same model: young people paid to restore wetlands and forests, thin fire-prone woodland, insulate homes and help towns prepare for floods and heat. A smaller American Climate Corps was launched in 2023, and several countries and cities run similar schemes. Supporters see a way to give the young both skills and a stake in the work of adapting to a warmer world; critics doubt that short-term jobs can be organised well enough to do lasting good.",
  strat="Your workers build improvements faster everywhere, and the corps cleans the air of its home city. A National Wonder.",
  icon="A young worker in a green uniform planting a tree seedling with a shovel, a row of saplings behind.",
  splash="A hillside in morning light where a crew of young people in green work shirts and helmets plants long rows of saplings on burnt ground; a restored wetland and a small town lie in the valley below, and a canvas camp with a flag stands at the edge of the forest.",
  notes="Earthy greens and browns, warm morning sun; poster-like optimism of a 1930s public works mural updated to today.")

W(key='HZ_CITIZENS_ASSEMBLY', kind='NW', name="National Citizens' Assembly", tech='TECH_CYBERSOCIAL_INTEGRATION', adv='ADVISOR_CULTURE', sizes=(1, 0, 0, 1),
  gates=[('PrereqInCityBuildings', blist('BuildingType', ['BUILDING_COURTHOUSE']))],
  eff=[('CommerceChanges', commerce(0, 0, 5)), ('iHappiness', 3), ('iAnarchyModifier', -25),
       ('PropertyManipulators', props([('PROPERTY_CRIME', -20)]))],
  gp=None, flav=[('FLAVOR_CULTURE', 6), ('FLAVOR_GROWTH', 4)], nuke=False,
  pedia="A citizens' assembly is a body of ordinary people chosen by lot, as officials were in ancient Athens, and asked to study a question and recommend an answer. Members are drawn to match the population by age, sex, region and background; they hear experts and campaigners, deliberate in small groups and vote. British Columbia used one in 2004 to propose a new electoral system. Ireland's Citizens' Assembly of 2016 to 2018, 99 randomly selected citizens with a judge in the chair, recommended changing the constitution on abortion, which voters then approved in a referendum. In France, 150 citizens of the Convention for the Climate drew up 149 proposals in 2020. Supporters say such assemblies reach decisions elected politicians fear to take; the open question is how much power to give them, since governments have often adopted only the recommendations they already liked.",
  strat="Changes of government and religion cause less anarchy, and the assembly calms and civilises its home city. A National Wonder.",
  icon="A round table of seated people of many ages raising hands, seen from above, with a small ballot urn in the centre.",
  splash="A bright modern hall arranged in a wide circle of tables, where a hundred ordinary citizens of every age and background listen to a speaker, some taking notes, others raising hands; big windows show a city square and a national flag outside.",
  notes="Natural daylight, warm wood and light stone; inclusive, civic and calm.")

# ======================================================================================= TRANSHUMAN
W(key='HZ_SAHARA_FOREST_PROJECT', kind='WW', name='Sahara Forest Project', tech='TECH_ARTIFICIAL_PHOTOSYNTHESIS', adv='ADVISOR_GROWTH', sizes=(2, 0, 1, 2),
  gates=[('bWater', 1), ('iMinAreaSize', 10), ('bPrereqPower', 1), ('PrereqOrTerrain', terrains(DESERTS))],
  eff=[('YieldChanges', yields(5)), ('iHealth', 3),
       ('TerrainYieldChanges', terrain_yields([('TERRAIN_DESERT', (2, 0, 1)), ('TERRAIN_DUNES', (2,))]))],
  gp=None, flav=[('FLAVOR_GROWTH', 10)], nuke=False,
  pedia="The Sahara Forest Project, founded in Norway in 2009, combines three technologies to grow food where there is sun and sea water but no fresh water. Seawater greenhouses, invented by the British engineer Charlie Paton in the 1990s, trickle sea water over evaporator pads so that the air inside stays cool and humid and fresh water condenses out; concentrated solar power supplies electricity and heat; and the salty leftovers feed algae ponds and salt works. Outside the greenhouses, the moist exhaust air lets hedges and crops grow on bare desert. A pilot plant in Qatar opened in 2012, and a larger launch station near Aqaba in Jordan in 2017. The designers hope to restore vegetation to coastal deserts on a large scale; the obstacles are the high cost of the installations and the vast scale at which they would have to be built to matter.",
  strat="Turns the desert around a coastal city into farmland: desert and dune tiles worked by the city yield much more food, and the greenhouses keep the city healthy.",
  icon="A row of low greenhouses with wet cardboard-like evaporator walls on golden sand, a strip of green plants beside them and blue sea behind.",
  splash="A coastal desert at noon: long low greenhouses with honeycomb evaporator walls, curved solar mirrors focusing light onto a tower, shallow green algae ponds and rows of crops spreading across the sand toward a turquoise sea, with bare dunes beyond.",
  notes="Golden sand, strong green and turquoise; bright midday light with heat haze.")

W(key='HZ_FUTURE_CIRCULAR_COLLIDER', kind='WW', name='Future Circular Collider', tech='TECH_UNIFICATION_PHYSICS', adv='ADVISOR_SCIENCE', sizes=(3, 0, 2, 2),
  gates=[('iPrereqPopulation', 13), ('bPrereqPower', 1),
         ('PrereqInCityBuildings', blist('BuildingType', ['BUILDING_UNIFIED_FIELD_INSTITUTE']))],
  eff=[('CommerceChanges', commerce(0, 15)), ('CommerceModifiers', commerce(0, 15))],
  gp=('UNIT_SCIENTIST', 3), flav=[('FLAVOR_SCIENCE', 10)], nuke=False,
  pedia="The Future Circular Collider is the proposed successor to CERN's Large Hadron Collider near Geneva. It would sit in a new tunnel about 91 kilometres around, more than three times the length of the LHC's, running under the countryside of France and Switzerland and beneath the end of Lake Geneva. In a first stage it would collide electrons and positrons to measure the Higgs boson and other particles with unprecedented precision; decades later the same tunnel would hold a proton collider reaching energies six to seven times those of the LHC, in search of whatever lies beyond the Standard Model of particle physics. A feasibility study was completed in 2025, and the CERN Council is expected to decide around 2028. Its supporters argue that no other machine could answer the open questions of physics; its critics point to a cost of many billions of euros and no guarantee of new discoveries.",
  strat="A powerful boost to its city's research, both flat and multiplied, together with a strong stream of Great Scientists. Build it in your leading science city.",
  icon="A huge circle of light drawn across a map of green hills and a lake, with a small cross-section of a tunnel and beam pipe in the corner.",
  splash="A long curving underground tunnel lit by white strip lights, a blue cylindrical magnet line receding into the distance and two technicians on a small electric cart; an inset view above shows the green countryside near Geneva with a faint circle traced around the lake and the Alps behind.",
  notes="Cool white and CERN blue underground, soft green countryside above; clean engineering photograph look.")

W(key='HZ_EARTH_BIOGENOME_PROJECT', kind='WW', name='Earth BioGenome Project', tech='TECH_QUADRUPLE_HELIX', adv='ADVISOR_SCIENCE', sizes=(1, 0, 1, 2),
  gates=[('bPrereqPower', 1), ('PrereqInCityBuildings', blist('BuildingType', ['BUILDING_PANSPECIES_GENE_BANK'])),
         ('PrereqAmountBuildings', amounts([('BUILDING_ANIMAL_PRESERVE', 2)]))],
  eff=[('CommerceChanges', commerce(0, 10)), ('iHealth', 3),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_ZOO', (0, 2)), ('BUILDING_ANIMAL_PRESERVE', (0, 3))]))],
  gp=('UNIT_SCIENTIST', 2), flav=[('FLAVOR_SCIENCE', 8), ('FLAVOR_GROWTH', 4)], nuke=True,
  pedia="The Earth BioGenome Project, launched in 2018, aims to read the complete genetic code of every named species of plant, animal, fungus and other complex life, some 1.8 million in all. Its founders, led by the American geneticist Harris Lewin, compared it to the Human Genome Project, which took thirteen years and billions of dollars to sequence a single species; cheap, fast sequencing now makes the larger task conceivable. National efforts feed into it, such as Britain's Darwin Tree of Life, which is sequencing the roughly 70,000 species of Britain and Ireland, and the Vertebrate Genomes Project. Samples come from zoos, botanical gardens, museum collections and frozen biobanks. The genomes are meant to help protect endangered species, trace evolution and find new medicines and crops. The greatest obstacle is collecting properly preserved tissue from species that live in remote places or are rarely seen at all.",
  strat="Every Zoo and Animal Preserve in your empire yields research as its animals are sequenced, and the project adds research, health and Great Scientists to its city.",
  icon="A DNA double helix twisting around a leaf, a feather and a fish silhouette.",
  splash="A long cryogenic biobank hall with rows of steel tanks venting white mist, a researcher in a lab coat holding up a sample tube; a glass wall behind shows a lush botanical garden and an animal enclosure with a giraffe, and a giant display of colourful genome bands runs along the ceiling.",
  notes="Frosty silver and white inside, rich greens outside; clean, hopeful science look.")

W(key='HZ_MANHATTAN_DOME', kind='WW', name='Manhattan Dome', tech='TECH_SYNERGETICS', adv='ADVISOR_GROWTH', sizes=(3, 0, 3, 2),
  gates=[('iPrereqPopulation', 20), ('bPrereqPower', 1),
         ('PrereqInCityBuildings', blist('BuildingType', ['BUILDING_GEODESIC_DOME']))],
  eff=[('iHealth', 5), ('iHappiness', 4), ('iMaintenanceModifier', -20),
       ('PropertyManipulators', props([('PROPERTY_AIR_POLLUTION', -50)]))],
  gp=None, flav=[('FLAVOR_GROWTH', 8), ('FLAVOR_GOLD', 4)], nuke=False,
  pedia="In 1960 the American designer Buckminster Fuller, who had patented the geodesic dome in 1954, proposed covering the middle of Manhattan with a transparent dome two miles across. Drawn with his partner Shoji Sadao, the hemisphere would have spanned roughly from the East River to the Hudson and risen a mile high at its centre, built from a lattice of light triangles that grows stronger as it grows larger. Fuller argued that the dome would pay for itself in about ten years through what the city would save on snow clearing, heating and cooling, and that it would keep out polluted air and rain while letting in the light. His geodesic pavilion for the United States at the Montreal Expo of 1967 showed the principle at a smaller scale. No city has tried anything near the size of his Manhattan scheme, whose weight of glazing, ventilation and fire safety alone would be formidable.",
  strat="A great city under a dome is healthier, happier and cheaper to run, and its air stays clean. Build it over your largest metropolis.",
  icon="A huge transparent geodesic dome of triangular panels covering a cluster of skyscrapers.",
  splash="An aerial view at golden hour of a dense island of skyscrapers covered by a vast shimmering geodesic dome of triangular glass panels, rivers on both sides, boats below and clear sky inside the dome while grey rain clouds drift outside it.",
  notes="Golden-hour light glinting on glass, blue rivers, mid-century futurist optimism.")

W(key='HZ_PROJECT_CYBERSYN', kind='WW', name='Project Cybersyn', tech='TECH_SOCIAL_CALCULUS', adv='ADVISOR_ECONOMY', sizes=(1, 0, 1, 2),
  gates=[('iPrereqPopulation', 13), ('bPrereqPower', 1),
         ('PrereqInCityBuildings', blist('BuildingType', ['BUILDING_ARTIFICIAL_INTELLIGENCE_CORE']))],
  eff=[('CommerceChanges', commerce(10)), ('iGlobalMaintenanceModifier', -10)],
  gp=('UNIT_GREAT_STATESMAN', 1), flav=[('FLAVOR_GOLD', 10), ('FLAVOR_PRODUCTION', 3)], nuke=False,
  pedia="Project Cybersyn was an attempt to run a national economy in real time. In 1971 the Chilean government of Salvador Allende invited the British cybernetician Stafford Beer to help manage the many factories it had nationalised. Working with the engineer Fernando Flores, Beer's team linked factories to Santiago through a network of about five hundred telex machines; each day they reported production figures, which a single mainframe computer analysed to warn of problems before they grew. Decisions were to be taken in an operations room of futuristic white swivel chairs facing screens of charts. During a truckers' strike in October 1972 the network helped the government keep food and fuel moving. The project ended with the military coup of September 1973, and the operations room was never fully used. Its ideas, a feedback network of the whole economy, return wherever planners today speak of digital twins and real-time data.",
  strat="Real-time management of the economy lowers the upkeep of every city in your empire. Build it in a city that already houses an Artificial Intelligence Core.",
  icon="A white fibreglass swivel chair with control buttons in its armrest facing a wall of glowing charts.",
  splash="A hexagonal 1970s operations room with seven white swivel chairs arranged in a circle, walls of backlit screens showing factory flow charts and graphs, a red alarm light glowing, and through a slit window the Andes over a city.",
  notes="Retro-futurist 1970s palette: white, orange, brown and warm screen glow.")

W(key='HZ_C4_RICE_PROJECT', kind='WW', name='C4 Rice Project', tech='TECH_BOTANICAL_ALCHEMY', adv='ADVISOR_GROWTH', sizes=(1, 0, 1, 2),
  gates=[('iPrereqPopulation', 7), ('Bonus', 'BONUS_RICE'),
         ('PrereqInCityBuildings', blist('BuildingType', ['BUILDING_BIOLOGY_LAB']))],
  eff=[('YieldChanges', yields(6)), ('iGlobalPopulationChange', 1)],
  gp=('UNIT_SCIENTIST', 2), flav=[('FLAVOR_GROWTH', 10), ('FLAVOR_SCIENCE', 3)], nuke=True,
  pedia="Rice feeds about half of humanity, but like wheat it uses an older, less efficient form of photosynthesis, called C3, in which the enzyme that captures carbon dioxide often grabs oxygen by mistake and wastes energy. Maize, sugar cane and some grasses evolved a more efficient C4 pathway, which concentrates carbon dioxide around the enzyme in special rings of cells. In 2008 the International Rice Research Institute in the Philippines gathered scientists from several countries into the C4 Rice Consortium to rebuild rice as a C4 plant. Success, they estimated, could raise yields by up to half while using less water and fertiliser. The work is slow because the trait depends on many genes and on leaf anatomy as well as chemistry; after more than a decade the researchers have assembled parts of the pathway in rice, but not the whole of it.",
  strat="When finished, every one of your cities gains population at once, and its own city grows faster on richer harvests. It requires rice.",
  icon="A single heavy golden rice panicle bending over, its leaves showing a faint pattern of green cell rings.",
  splash="Terraced rice paddies in a misty green valley at sunrise, farmers in conical hats among unusually tall and heavy golden stalks; at the edge of the terraces stands a modern glass research greenhouse with scientists examining plants.",
  notes="Lush greens and gold, soft morning mist; pastoral but with a scientific accent.")

W(key='HZ_ENCLOSURE_DAM', kind='WW', name='Northern European Enclosure Dam', tech='TECH_ABYSS_COLONIZATION', adv='ADVISOR_GROWTH', sizes=(3, 0, 3, 2),
  gates=[('bWater', 1), ('iMinAreaSize', 10), ('bPrereqPower', 1),
         ('PrereqOrBuildings', blist('BuildingType', ['BUILDING_ADVANCED_FLOODWALL', 'BUILDING_OCEAN_ADMINISTRATION']))],
  eff=[('YieldChanges', yields(0, 10)),
       ('BuildingHappinessChanges', bhappy([('BUILDING_ADVANCED_FLOODWALL', 2), ('BUILDING_OCEAN_ADMINISTRATION', 2)]))],
  gp=('UNIT_GREAT_ENGINEER', 2), flav=[('FLAVOR_GROWTH', 6), ('FLAVOR_PRODUCTION', 6)], nuke=False,
  pedia="In 2020 the oceanographers Sjoerd Groeskamp of the Royal Netherlands Institute for Sea Research and Joakim Kjellsson of the GEOMAR institute in Kiel calculated what it would take to shield northern Europe from rising seas with a single structure. Their Northern European Enclosure Dam would close the North Sea with two barriers: one of about 475 kilometres from northern Scotland to western Norway, in water up to some 320 metres deep, and one of about 160 kilometres between Brittany and Cornwall. Behind them, pumps would carry the rivers' outflow into the Atlantic, protecting some 25 million people. They put the cost at 250 to 550 billion euros, comparable to decades of separate coastal defences. The authors published the idea mainly as a warning of the scale of the problem: the dam would end the North Sea's tides and fisheries as they are today.",
  strat="Every floodwall and ocean administration in your empire makes its city happier, safe behind the dam, and the dam's works add production to their home city. It needs a coastal city with modern floodwalls.",
  icon="A long straight sea dam with pump stations cutting across a grey sea, calm water on one side and waves on the other.",
  splash="An immense dam stretching to the horizon across the open North Sea between cliffs, giant pumping stations at intervals, stormy Atlantic waves breaking on the seaward side while the inner sea lies calm, a container ship passing through a great lock.",
  notes="Steel and concrete greys, dark green-grey sea, dramatic storm light breaking through clouds.")

W(key='HZ_HALF_EARTH', kind='WW', name='Half-Earth', tech='TECH_GAIA_ECOLOGY', adv='ADVISOR_GROWTH', sizes=(1, 0, 1, 2),
  gates=[('PrereqOrFeature', features(FORESTS)), ('PrereqInCityBuildings', blist('BuildingType', ['BUILDING_REWILDERNESS']))],
  eff=[('CommerceChanges', commerce(0, 0, 10)), ('iAreaHappiness', 2),
       ('PropertyManipulators', props([('PROPERTY_TOURISM', 10)]))],
  gp=None, flav=[('FLAVOR_GROWTH', 8), ('FLAVOR_CULTURE', 4)], nuke=True,
  pedia="In his book Half-Earth, published in 2016, the American biologist Edward O. Wilson proposed setting aside half of the planet's land and sea as protected nature. Drawing on the theory of island biogeography he had developed in the 1960s, he estimated that this would save about 85 percent of the species alive today, while scattered small reserves would go on losing them. Half-Earth does not mean emptying half the world of people: Wilson pictured large connected landscapes where people live lightly, many of them the lands of indigenous peoples. At the time about 15 percent of the land was protected. In 2022 the nations meeting in Montreal adopted a first step, the goal of protecting 30 percent of land and sea by 2030. The obstacles are the competing demands of farming, mining and growing cities, and the money to manage reserves well.",
  strat="Every city on the same continent becomes happier, and the wild lands draw visitors and inspire culture. It needs forest or jungle near the city and a rewilding programme.",
  icon="A globe split down the middle, one half city lights and fields, the other half deep green forest with a bird in flight.",
  splash="A sweeping view from a forested ridge over a vast unbroken green wilderness of rivers, wetlands and forest stretching to distant mountains; at the edge of the valley a small town with green roofs and a wildlife bridge over a road, herds of deer and a flock of cranes in the evening light.",
  notes="Deep layered greens and warm golden evening light; majestic nature-documentary feeling.")

W(key='HZ_TATLINS_TOWER', kind='WW', name="Tatlin's Tower", tech='TECH_ANIMAMATERIALS', adv='ADVISOR_CULTURE', sizes=(3, 0, 2, 2),
  gates=[('iPrereqPopulation', 13), ('bPrereqPower', 1),
         ('PrereqInCityBuildings', blist('BuildingType', ['BUILDING_HIGH_TECH_CULTURAL_ENRICHMENT']))],
  eff=[('CommerceChanges', commerce(0, 0, 20, 10)), ('CommerceChangeDoubleTimes', commerce(0, 0, 1000)), ('iHappiness', 2),
       ('PropertyManipulators', props([('PROPERTY_TOURISM', 5)]))],
  gp=('UNIT_ARTIST', 3), flav=[('FLAVOR_CULTURE', 10), ('FLAVOR_ESPIONAGE', 2)], nuke=False,
  pedia="In 1919 and 1920 the Russian artist Vladimir Tatlin designed a Monument to the Third International that was meant to be both the headquarters of a world revolution and the symbol of a new machine age. Two leaning spirals of iron lattice, about 400 metres high, would have wound around three glass halls stacked one above another, each turning at its own pace: a cube for lectures and congresses rotating once a year, a pyramid for the executive once a month, and a cylinder for information and the press once a day, broadcasting news by radio and projecting slogans onto the clouds. A large model was shown in Petrograd in 1920, but the iron did not exist in a country exhausted by civil war, and engineers doubted the structure could stand. It became the most famous unbuilt building of the twentieth century and has been reconstructed in models many times.",
  strat="A great monument of moving architecture that pours out culture and some espionage, gains culture faster over time and draws Great Artists. Build it in a cultured city.",
  icon="A leaning double spiral iron lattice tower with glass shapes inside, against a red sky.",
  splash="A colossal leaning double helix of dark red iron lattice rising above a river city, inside it a glass cube, a glass pyramid and a glass cylinder stacked and slowly turning, searchlights projecting words onto low clouds at dusk, crowds and trams far below.",
  notes="Constructivist palette: rust red, black, cream and steel grey; bold diagonal composition.")

W(key='HZ_PLANETARY_WEATHER_SERVICE', kind='WW', name='Planetary Weather Service', tech='TECH_WEATHER_CONTROL', adv='ADVISOR_GROWTH', sizes=(2, 0, 1, 2),
  gates=[('bPrereqPower', 1), ('PrereqInCityBuildings', blist('BuildingType', ['BUILDING_WEATHER_STATION'])),
         ('PrereqOrBuildings', blist('BuildingType', ['BUILDING_INDUCED_RAIN', 'BUILDING_OZONE_GENERATOR']))],
  eff=[('YieldChanges', yields(10)),
       ('PropertiesAllCities', props_all([('PROPERTY_FLAMMABILITY', -20)]))],
  gp=None, flav=[('FLAVOR_GROWTH', 8), ('FLAVOR_SCIENCE', 2)], nuke=True,
  pedia="Since 1963 the World Weather Watch of the World Meteorological Organization has linked the national weather services of almost every country, sharing observations so that each can forecast; it is one of the oldest working examples of planetary cooperation. Changing the weather is another matter. Between 1962 and 1983 the American Project Stormfury seeded hurricanes with silver iodide in the hope of weakening them, with results that could never be separated from the storms' natural changes. China today runs the largest cloud-seeding programme in the world, and the United Arab Emirates seed clouds to coax rain over the desert. Bolder ideas, such as brightening low ocean clouds with salt spray, a proposal of the British physicist John Latham, would act on the climate itself. The obstacles are proof that any of it works, the chaotic nature of weather and who decides: a storm steered from one country lands in another.",
  strat="Fires break out less often in every one of your cities, and the service's rainmaking feeds its own city. Build it after your weather stations and rain-making plants are in place.",
  icon="A globe with swirling cloud bands and a small hurricane spiral, a satellite and a weather balloon beside it.",
  splash="A vast round control hall with a central globe showing live cloud systems and a hurricane being tracked, meteorologists at curved consoles; through a panoramic window a fleet of white aircraft and sailing ships with tall spray towers moves beneath towering clouds over the ocean.",
  notes="Sky blues and storm greys with white cloud highlights; calm, competent, slightly awe-struck mood.")

W(key='HZ_BASIC_INCOME_TRUST', kind='NW', name='Basic Income Trust', tech='TECH_TRANSHUMAN_LIFESTYLE', adv='ADVISOR_ECONOMY', sizes=(1, 0, 0, 1),
  gates=[('iPrereqPopulation', 10)],
  eff=[('CommerceChanges', commerce(-25)), ('iGlobalHappiness', 1), ('PropertyManipulators', props([('PROPERTY_CRIME', -30)]))],
  gp=None, flav=[('FLAVOR_GROWTH', 6), ('FLAVOR_GOLD', 4)], nuke=False,
  pedia="A universal basic income is a regular payment made to every citizen as of right, with no conditions attached. Thomas Paine proposed a version in 1797, a national fund, paid for out of the value of land, from which every person would receive a lump sum on coming of age. The longest-running example is the Alaska Permanent Fund, set up in 1976 to invest the state's oil revenue, which since 1982 has paid every resident a yearly dividend. Finland gave 2,000 unemployed people 560 euros a month without conditions in 2017 and 2018; they reported better well-being and found work about as often as others. A charity has paid villagers in Kenya a basic income for twelve years in a long-term study. Supporters see a floor beneath everyone in an age of automation; critics worry about the cost and about what it would do to work.",
  strat="Every one of your cities becomes happier, and crime falls in the trust's home city, at a steady cost in gold. A National Wonder.",
  icon="A simple open hand receiving a single gold coin, with a circle of small human figures around it.",
  splash="A modern public square on a sunny day: people of all ages tap cards at a simple stone pillar engraved with a national emblem, while children play by a fountain, an old man feeds birds and a young woman sketches; a sober glass-and-stone trust building stands behind.",
  notes="Warm sunlight, light stone and green trees; calm everyday contentment.")

W(key='HZ_LIFELONG_LEARNING', kind='NW', name='Lifelong Learning Endowment', tech='TECH_KNOWLEDGE_MERCANTILISM', adv='ADVISOR_SCIENCE', sizes=(1, 0, 0, 1),
  gates=[('PrereqInCityBuildings', blist('BuildingType', ['BUILDING_TRANSDISCIPLINARY_UNIVERSITY']))],
  eff=[('CommerceChanges', commerce(0, 10)), ('iGreatPeopleRateModifier', 25),
       ('PropertyManipulators', props([('PROPERTY_EDUCATION', 40)]))],
  gp=None, flav=[('FLAVOR_SCIENCE', 8), ('FLAVOR_CULTURE', 3)], nuke=False,
  pedia="The idea that education should last a whole life, not end with youth, has a long history. In nineteenth-century Denmark the pastor and poet N. F. S. Grundtvig inspired the folk high schools, the first opened at Rodding in 1844: residential colleges without exams where farmers and workers of any age came to study history, poetry and citizenship. In 1972 a UNESCO commission chaired by the former French prime minister Edgar Faure made lifelong education a goal for every nation in its report Learning to Be. Singapore's SkillsFuture programme, begun in 2015, gives every adult citizen credits to spend on courses of their choice, topped up through life. As machines take over more kinds of work, governments increasingly speak of a right to retrain at any age; the obstacles are cost, time away from work and persuading adults to return to learning.",
  strat="Educates its city strongly and greatly speeds the birth of Great People there. A National Wonder.",
  icon="An open book whose pages turn into a staircase climbed by figures from child to elderly.",
  splash="A sunlit modern college built around an old timber-framed farmhouse, where people of every age sit in a garden classroom, an old man and a teenager sharing a tablet, students in a glass workshop building a robot, and a library tower behind.",
  notes="Warm natural wood, green lawns and soft afternoon light; welcoming and humane.")

# ======================================================================================= STELLAR
W(key='HZ_BROADACRE_CITY', kind='WW', name='Broadacre City', tech='TECH_GALACTIC_LIFESTYLE', adv='ADVISOR_GROWTH', sizes=(3, 0, 2, 2),
  gates=[('PrereqOrTerrain', terrains(['TERRAIN_GRASSLAND', 'TERRAIN_PLAINS'])),
         ('PrereqInCityBuildings', blist('BuildingType', ['BUILDING_POST_SCARCITY_COMMONS']))],
  eff=[('YieldChanges', yields(10)), ('iHappinessPercentPerPopulation', 10), ('iHealthPercentPerPopulation', 20)],
  gp=None, flav=[('FLAVOR_GROWTH', 10)], nuke=False,
  pedia="Frank Lloyd Wright, the most famous American architect of his time, despised the crowded industrial city. In his 1932 book The Disappearing City he proposed its opposite, Broadacre City: every family would own at least an acre of land, living in its own house among gardens, small farms, workshops and parks, with factories, schools and markets scattered across the countryside and linked by highways and, Wright imagined, personal flying machines. In 1935 he showed a large model of a four-square-mile section at the Rockefeller Center in New York. Critics then and since have called the plan a blueprint for suburban sprawl that would consume the land and depend on the car, and Wright never found a client for it. In a world whose heavy work has moved off the planet, his dream of a spacious, green and self-reliant way of life takes on a different meaning.",
  strat="A spread-out garden city whose people stay healthy and content however large it grows, with extra food from its gardens. Build it on open grassland or plains.",
  icon="A neat green grid of small houses, gardens and trees seen from above, with a single sleek aircraft overhead.",
  splash="A sunny landscape of rolling green plains divided into a vast checkerboard of one-acre plots, each with a low modern house with deep eaves, orchards and vegetable gardens; tree-lined roads, a few small workshops and a school, and teardrop-shaped personal aircraft gliding over the fields.",
  notes="Prairie style: warm earth tones, horizontal lines, bright greens; Wright drawing-board optimism.")

W(key='HZ_ANTARCTIC_WORLD_PARK', kind='WW', name='Antarctic World Park', tech='TECH_ASTROECOLOGY', adv='ADVISOR_CULTURE', sizes=(2, 0, 1, 2),
  gates=[('PrereqOrTerrain', terrains(['TERRAIN_ICE']))],
  eff=[('CommerceChanges', commerce(0, 10, 15)), ('iGlobalHappiness', 2), ('PropertyManipulators', props([('PROPERTY_TOURISM', 20)]))],
  gp=None, flav=[('FLAVOR_CULTURE', 8), ('FLAVOR_GROWTH', 4)], nuke=True,
  pedia="The Antarctic Treaty, signed in Washington in 1959 by the twelve nations then working on the continent, set Antarctica aside for peace and science and froze all territorial claims. In the 1980s, as governments negotiated rules that would have allowed mining, environmental groups led by Greenpeace campaigned for a 'World Park Antarctica' instead, and Greenpeace kept its own base at Cape Evans from 1987 to 1992 to watch over the stations. The campaign succeeded: the Protocol on Environmental Protection, signed in Madrid in 1991, designated Antarctica 'a natural reserve, devoted to peace and science' and banned all mineral resource activities. Today about 30 countries run research stations there, and more than 100,000 tourists visit each season. The ban on mining can be reviewed from 2048, and warming seas and growing tourism threaten the ice and wildlife the park exists to protect.",
  strat="A continent kept wild for peace and science raises happiness in every one of your cities, yields research and culture and draws visitors from across the system. It must be built near the polar ice.",
  icon="An emperor penguin standing on blue-white ice with a small striped research station flag behind it.",
  splash="A dazzling Antarctic bay under a clear sky: blue icebergs, emperor penguins and seals on the ice, a small bright-red research station with wind turbines on a rocky point, and a single white expedition ship anchored in calm dark water beneath snow-covered mountains.",
  notes="Brilliant white and ice blue with small red accents; crisp, pristine polar light.")

W(key='HZ_TRANSAQUA', kind='WW', name='Transaqua', tech='TECH_PLANETARY_TERRAFORMING', adv='ADVISOR_GROWTH', sizes=(3, 0, 3, 2),
  gates=[('bWater', 1), ('bRiver', 1), ('bPrereqPower', 1), ('PrereqOrTerrain', terrains(['TERRAIN_DESERT', 'TERRAIN_DUNES', 'TERRAIN_SCRUB']))],
  eff=[('YieldChanges', yields(20)), ('RiverPlotYieldChanges', yields(2)), ('iAreaHealth', 2)],
  gp=None, flav=[('FLAVOR_GROWTH', 10), ('FLAVOR_GOLD', 2)], nuke=False,
  pedia="Lake Chad, on the southern edge of the Sahara, is often said to have lost about nine-tenths of its surface since the 1960s through drought and irrigation, leaving millions of farmers, herders and fishermen in four countries short of water. In the late 1970s the Italian engineering firm Bonifica, under Marcello Vichi, proposed a remedy called Transaqua: a navigable canal some 2,400 kilometres long running along the high ground of central Africa, collecting part of the water of the Congo's northern tributaries and carrying it by gravity into the Chari river and on to the lake, about 100 billion cubic metres a year. Besides refilling the lake, the canal would generate hydroelectric power and open a waterway across the region. The plan was revived at an international conference in Abuja in 2018. Its cost, its effects on the Congo basin and the politics of several nations stand in the way.",
  strat="A river or coastal city on the edge of the desert gains a great deal of food, its river tiles yield more, and the restored lake makes every city on the continent healthier.",
  icon="A broad canal carrying blue water across a dry orange landscape toward a green lakeshore.",
  splash="A wide straight canal cutting across the dry savanna of central Africa toward a vast restored lake, its shores green with fields and papyrus; fishing boats on the water, a hydroelectric weir on the canal, flamingos at the shallows and the dunes of the Sahel fading into heat haze.",
  notes="Ochre and orange earth against rich blue water and fresh green; late-afternoon warm light.")

W(key='HZ_MUNDANEUM', kind='WW', name='Mundaneum', tech='TECH_CULTURAL_EVOLUTION', adv='ADVISOR_CULTURE', sizes=(2, 0, 1, 2),
  gates=[('iPrereqPopulation', 13), ('PrereqInCityBuildings', blist('BuildingType', ['BUILDING_MUSEUM', 'BUILDING_MEMETIC_CONSERVATORY']))],
  eff=[('CommerceChanges', commerce(0, 0, 20)),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_MUSEUM', (0, 0, 4)), ('BUILDING_UNIVERSAL_LIBRARY', (0, 4))])),
       ('PropertyManipulators', props([('PROPERTY_EDUCATION', 50)]))],
  gp=None, flav=[('FLAVOR_CULTURE', 10), ('FLAVOR_SCIENCE', 4)], nuke=False,
  pedia="In 1895 two Belgian lawyers, Paul Otlet and Henri La Fontaine, set out to record every fact ever published. Their Universal Bibliographic Repertory grew to more than twelve million index cards, classified by a decimal system Otlet devised, and in 1920 they gathered it, with a museum of world knowledge, into the Palais Mondial in Brussels, later named the Mundaneum, where anyone could send a question by post and receive copies of the relevant cards. La Fontaine received the Nobel Peace Prize in 1913; Otlet imagined people one day consulting the whole of knowledge from screens at home. In 1929 the architect Le Corbusier designed a 'World City' for them near Geneva, crowned by a spiral museum of human history. It was never built, the collections were later evicted and damaged, and what survives is now kept in Mons. Historians often call the Mundaneum a paper search engine conceived decades before the computer.",
  strat="Every Museum in your empire yields more culture and every Universal Library more research, and the Mundaneum strongly educates its own city.",
  icon="A stepped spiral ziggurat museum building above a fan of index cards.",
  splash="Le Corbusier's World Museum realised as a vast white stepped spiral pyramid on a green hillside above Lake Geneva, glass galleries winding up its ramp; in the foreground an open reading hall with endless wooden card-index cabinets and readers at long tables under skylights.",
  notes="Modernist white and pale stone, warm wood, lake blue and Alpine backdrop; serene, monumental.")

W(key='HZ_OVERVIEW_INSTITUTE', kind='WW', name='The Overview Institute', tech='TECH_PLANET_SCOUTING', adv='ADVISOR_CULTURE', sizes=(1, 0, 1, 2),
  gates=[('PrereqInCityBuildings', blist('BuildingType', ['BUILDING_STARPORT']))],
  eff=[('CommerceChanges', commerce(0, 0, 15)), ('iHappiness', 4), ('iGlobalWarWearinessModifier', -25)],
  gp=None, flav=[('FLAVOR_CULTURE', 8), ('FLAVOR_GROWTH', 3)], nuke=False,
  pedia="Many astronauts have described the same experience on seeing the Earth from space: a sudden sense of the planet as a single, fragile whole, without visible borders, set against black emptiness. The American writer Frank White interviewed them and in 1987 named it the overview effect. Its best-known images are the Earthrise photograph taken by Bill Anders from Apollo 8 on 24 December 1968, which helped inspire the first Earth Day, and the 'Pale Blue Dot', taken by Voyager 1 from beyond Neptune's orbit in 1990 at the suggestion of Carl Sagan. In 2008 White, the designer David Beaver and others founded the Overview Institute to study the effect and to bring its lesson to people who will never fly, through art, education and immersive simulation. Only about seven hundred people have yet been to space; whether the effect would survive a mass audience is unknown.",
  strat="A perspective shared from orbit makes your people more patient with long wars, and lifts culture and happiness in its city. Build it at a starport.",
  icon="A small blue Earth seen over the curved grey horizon of the Moon.",
  splash="A quiet circular observation lounge in a starport tower at night, its whole ceiling a dome window; visitors of all ages lie on benches gazing up at a giant projection of the Earth rising over the lunar horizon, while a real launch vehicle stands lit on the pad outside.",
  notes="Deep space black, Earth blue and white, soft interior glow; contemplative and moving.")

W(key='HZ_CALDERA_COOLING_WELLS', kind='WW', name='Caldera Cooling Wells', tech='TECH_PLANET_CRACKING', adv='ADVISOR_ECONOMY', sizes=(3, 0, 2, 3),
  gates=[('PrereqOrFeature', features(VOLCANOES)), ('PrereqInCityBuildings', blist('BuildingType', ['BUILDING_DEEP_CRUST_FOUNDRY']))],
  eff=[('YieldChanges', yields(0, 25)), ('bPower', 1)],
  gp=('UNIT_GREAT_ENGINEER', 2), flav=[('FLAVOR_PRODUCTION', 10), ('FLAVOR_GROWTH', 2)], nuke=False,
  pedia="Yellowstone has erupted catastrophically three times, about 2.1 million, 1.3 million and 640,000 years ago, and its magma chamber still lies a few kilometres beneath the park. In 2017 Brian Wilcox, an engineer at NASA's Jet Propulsion Laboratory, described a way to defuse it: drill about ten kilometres down into the hot water around the chamber, from outside the caldera so as not to weaken its roof, and pump water through to carry the heat away. Removing heat about a third faster than it rises from below would, over many thousands of years, let the magma cool too far to erupt, and the hot water would drive geothermal power stations on the way. In Iceland, the Deep Drilling Project struck magma by accident at Krafla in 2009 and produced the hottest steam ever tapped from a well. The cost would be billions, and drilling near a supervolcano carries its own risk.",
  strat="Turns the heat beneath a volcano into a great source of production and powers its city. Build it near a volcano.",
  icon="A cluster of wellheads and steam plumes on the rim of a broad volcanic caldera, a glowing magma chamber sketched beneath.",
  splash="A wide volcanic caldera at dawn with hot springs and geysers steaming among pine forest; on its outer rim a line of sleek geothermal power stations and drilling towers, insulated pipelines snaking down the slope, while a cut-away below the ground shows deep wells reaching toward a dull red magma chamber.",
  notes="Steam whites, sulphur yellows, pine greens and a deep red glow below; dramatic but controlled.")

W(key='HZ_NEWTONS_CENOTAPH', kind='WW', name="Newton's Cenotaph", tech='TECH_GRAVITY_CONTROL', adv='ADVISOR_SCIENCE', sizes=(3, 0, 2, 2),
  gates=[('iPrereqPopulation', 13), ('PrereqInCityBuildings', blist('BuildingType', ['BUILDING_UNIVERSITY']))],
  eff=[('CommerceChanges', commerce(0, 0, 20)), ('CommerceChangeDoubleTimes', commerce(0, 0, 1000)), ('iGlobalGreatPeopleRateModifier', 15)],
  gp=('UNIT_SCIENTIST', 4), flav=[('FLAVOR_SCIENCE', 8), ('FLAVOR_CULTURE', 6)], nuke=False,
  pedia="In 1784 the French architect Etienne-Louis Boullee drew a monument to Isaac Newton, who had died in 1727, as a hollow sphere about 150 metres high set into a circular base ringed with cypress trees. The only object inside was to be Newton's sarcophagus, tiny at the bottom of the vast space. By day, sunlight entering through small holes pierced in the shell would make the vault appear as a night sky full of stars; by night a great glowing sphere hanging at the centre would stand for the Sun. Boullee, who taught architecture and built little, meant the design to make visitors feel the scale of the universe that Newton's laws had explained. Nothing of the size could have been built in his time, and the drawings remained among the most admired unbuilt designs in the history of architecture, an image of how science and art might honour each other.",
  strat="A shrine to science that speeds the birth of Great People in all your cities, draws Great Scientists and produces culture that grows over time.",
  icon="A huge plain stone sphere half-sunk in a stepped circular base ringed with dark cypress trees.",
  splash="An immense pale stone sphere rising from a stepped circular terrace planted with rows of dark cypresses, tiny figures walking at its base; a cut-away of the interior shows a dark vault pierced with points of daylight like stars above a small sarcophagus.",
  notes="Neoclassical drawing style: soft greys, ochre stone, deep blue interior with star points; vast scale, solemn.")

W(key='HZ_RODEN_CRATER', kind='WW', name='Roden Crater', tech='TECH_PLANET_SCANNING', adv='ADVISOR_CULTURE', sizes=(2, 0, 1, 2),
  gates=[('PrereqOrTerrain', terrains(['TERRAIN_PEAK']))],
  eff=[('CommerceChanges', commerce(0, 0, 25)), ('CommerceModifiers', commerce(0, 0, 20)),
       ('PropertyManipulators', props([('PROPERTY_TOURISM', 10)]))],
  gp=('UNIT_ARTIST', 3), flav=[('FLAVOR_CULTURE', 10)], nuke=False,
  pedia="Roden Crater is an extinct volcanic cinder cone on the edge of the Painted Desert in northern Arizona, about 400,000 years old. In 1979 the American artist James Turrell, known for works made of light and space, acquired it and began turning it into a single enormous work of art: a naked-eye observatory. Tunnels and chambers cut into the cone are aligned with the movements of the Sun and Moon, among them a tunnel more than 300 metres long that frames the Moon at the furthest point of its 18.6-year cycle, and the crater bowl itself is shaped so that the sky seems to come down to meet the visitor like a dome. Work has continued for more than four decades, and several spaces are finished, but the crater is not yet open to the public. Turrell has said that he wants people to feel the light of the sky physically present.",
  strat="A work of land art that multiplies its city's culture, draws Great Artists and attracts visitors. Build it near a mountain peak.",
  icon="A red cinder cone in the desert with a perfect circle of evening sky framed in its crater.",
  splash="A smooth reddish volcanic cone in a wide painted desert at dusk, a long bronze-lined tunnel cutting into its flank; inside the crater bowl a few visitors lie on the ground looking up at a deep violet sky that seems to curve down like a dome, the first stars appearing.",
  notes="Rust reds, desert pinks and deep violet sky; minimal, meditative composition with soft gradients.")

W(key='HZ_SPACEGUARD', kind='WW', name='Spaceguard', tech='TECH_WEAPONIZED_GRAVITY_FIELDS', adv='ADVISOR_MILITARY', sizes=(2, 0, 2, 2),
  gates=[('bPrereqPower', 1), ('PrereqInCityBuildings', blist('BuildingType', ['BUILDING_PLANETARY_DEFENSE_COMMAND']))],
  eff=[('CommerceChanges', commerce(0, 10)), ('iAllCityDefense', 25)],
  gp=None, flav=[('FLAVOR_MILITARY', 8), ('FLAVOR_SCIENCE', 4)], nuke=True,
  pedia="Finding a dangerous asteroid is only half of planetary defence; the other half is moving it. A small push given years before a predicted impact shifts the asteroid's arrival by thousands of kilometres, so the simplest tool is the kinetic impactor, a spacecraft that simply rams it. NASA's DART probe tested the idea on 26 September 2022, striking Dimorphos, a moonlet about 150 metres across that circles the larger asteroid Didymos. Telescopes on Earth then measured the result: the moonlet's orbit had shortened by 32 minutes, far more than the blow alone could explain, because the rubble blasted off its surface pushed back like a rocket exhaust. Europe's Hera probe, launched in 2024, was sent to examine the crater and weigh the moonlet. For objects that must be moved more gently, the astronauts Edward Lu and Stanley Love proposed in 2005 a 'gravity tractor', a heavy spacecraft hovering beside an asteroid that tugs it aside with its own gravity.",
  strat="Ready to push dangerous asteroids aside, it strengthens the defences of every one of your cities and yields research, turning the watch kept by the Spaceguard Survey into a shield. Build it in the city that holds your planetary defence command.",
  icon="A shield-shaped outline around the Earth with a small asteroid being nudged off course by a spacecraft.",
  splash="A night sky over a mountain-top observatory with large survey telescopes; on a giant display above the control room a small grey asteroid is shown being deflected by a spacecraft hovering beside it, its orbit line bending safely away from a blue Earth.",
  notes="Deep night blues and silver, a warm amber display glow; calm vigilance rather than combat.")

W(key='HZ_GARDEN_EARTH', kind='WW', name='Garden Earth', tech='TECH_ORBITAL_ENGINEERING', adv='ADVISOR_GROWTH', sizes=(2, 0, 2, 2),
  gates=[('bPrereqPower', 1), ('PrereqInCityBuildings', blist('BuildingType', ['BUILDING_ORBITAL_LOGISTICS_EXCHANGE'])),
         ('PrereqAmountBuildings', amounts([('BUILDING_MEGASTRUCTURE_ASSEMBLY_YARDS', 2)]))],
  eff=[('CommerceChanges', commerce(10, 0, 15)),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_STATE_PARK', (2, 0, 2)), ('BUILDING_REWILDERNESS', (2, 0, 2))])),
       ('PropertyManipulators', props([('PROPERTY_AIR_POLLUTION', -100), ('PROPERTY_WATER_POLLUTION', -100), ('PROPERTY_TOURISM', 20)]))],
  gp=None, flav=[('FLAVOR_CULTURE', 8), ('FLAVOR_GOLD', 6), ('FLAVOR_GROWTH', 4)], nuke=False,
  pedia="In 1974 the Princeton physicist Gerard K. O'Neill published 'The Colonization of Space', followed in 1976 by his book The High Frontier. He argued that humanity's growth need not exhaust the Earth: large rotating habitats could be built in space from lunar and asteroid materials, solar power satellites could beam clean energy to the ground, and heavy industry could gradually move into orbit, where energy and raw materials are abundant and pollution does no harm. Relieved of mining, smelting and power stations, the Earth could recover and be kept as a garden, a place of homes, farms, wilderness and history. NASA studied his habitats in the summer of 1975, and his ideas inspired a generation of space engineers. Fifty years later the launch costs he assumed have only begun to fall, and no factory works in orbit at any scale; moving industry off the planet remains a project for future generations.",
  strat="With heavy industry moved into orbit the home world becomes a garden: every State Park and Rewilderness in your empire earns gold and culture from visitors, and the wonder's own city draws tourists and has its air and water cleaned. Build it once your orbital logistics are in place.",
  icon="A green Earth seen from orbit with a ring of distant industrial stations and a single flower in the foreground.",
  splash="A view from a high garden terrace over a serene green landscape of forests, farms and a historic town by a river; in the clear blue sky above, faint but visible, a chain of orbital factories and a slender space elevator rise beyond the clouds.",
  notes="Fresh greens and sky blues with a soft silver glint of orbit; peaceful, pastoral future.")

W(key='HZ_FUTURE_GENERATIONS', kind='NW', name='Commissioner for Future Generations', tech='TECH_GERONTOCRACY', adv='ADVISOR_CULTURE', sizes=(1, 0, 0, 1),
  gates=[('PrereqInCityBuildings', blist('BuildingType', ['BUILDING_CENTENARIAN_SENATE']))],
  eff=[('CommerceChanges', commerce(0, 0, 20)), ('iHappiness', 3), ('iRevIdxNational', -10)],
  gp=('UNIT_GREAT_STATESMAN', 2), flav=[('FLAVOR_CULTURE', 6), ('FLAVOR_GROWTH', 4)], nuke=False,
  pedia="People not yet born cannot vote, yet nearly every decision made today will shape their world. A few states have created an office to speak for them. Israel's parliament had a Commission for Future Generations from 2001 to 2006, and Hungary has had an ombudsman for future generations since 2008. The Welsh Well-being of Future Generations Act of 2015 obliged public bodies in Wales to consider the long-term effects of their decisions and created a Future Generations Commissioner to hold them to it; the first, Sophie Howe, served from 2016 to 2023. In 2024 the United Nations adopted a Declaration on Future Generations at its Summit of the Future. Such offices usually have the power to advise and to embarrass rather than to forbid, and the hard question remains how to weigh the needs of distant descendants against those of the living.",
  strat="A guardian of the long term that makes your nation more stable, produces culture and happiness in its city and occasionally a Great Statesman. A National Wonder.",
  icon="An old hand and a child's hand holding a sapling together.",
  splash="A calm council chamber of pale wood and green plants where an elderly commissioner and a group of children sit together at a round table before a wall-sized window, beyond which stretch restored forests and a city of gardens; a slender hourglass stands on the table.",
  notes="Soft daylight, pale wood and living greens; gentle, dignified and hopeful.")

W(key='HZ_EARTH_HERITAGE_REGISTER', kind='NW', name='Earth Heritage Register', tech='TECH_ASTROANTHROPOLOGY', adv='ADVISOR_CULTURE', sizes=(1, 0, 0, 1),
  gates=[('PrereqInCityBuildings', blist('BuildingType', ['BUILDING_MUSEUM_OF_HUMANITY']))],
  eff=[('CommerceChanges', commerce(10, 0, 10)),
       ('GlobalBuildingExtraCommerces', gbec([('BUILDING_HIGH_TECH_CULTURAL_ENRICHMENT', (0, 0, 3))])),
       ('PropertyManipulators', props([('PROPERTY_TOURISM', 15)]))],
  gp=None, flav=[('FLAVOR_CULTURE', 10), ('FLAVOR_GOLD', 2)], nuke=False,
  pedia="In 1965 a White House conference in Washington called for a 'World Heritage Trust' to protect the world's finest natural areas and historic sites for all humanity. UNESCO took the idea up in the World Heritage Convention, adopted in Paris on 16 November 1972, under which nations agree that some places belong to all humanity and promise to protect those on their own soil. The first twelve sites, among them the Galapagos Islands, Yellowstone and Aachen Cathedral, were listed in 1978; today there are more than 1,200 in over 160 countries, with a separate list for those in danger. Listing brings prestige, tourists and sometimes funds, but also crowds, and the convention cannot stop a government that chooses to build: when Dresden bridged its listed Elbe valley, the site was struck from the list in 2009. For a civilization spread across the Solar System, the register of the home world's heritage becomes the record of where everyone came from.",
  strat="Every High-Tech Cultural Enrichment in your empire yields extra culture, and the register draws visitors, gold and culture to its home city. A National Wonder.",
  icon="A circle and square interlocked emblem engraved on a stone plaque beside a tiny temple facade.",
  splash="A great hall of the register with a long stone wall carved with the names and images of heritage sites; through tall windows the rebuilt temples of Abu Simbel sit above a blue lake, and visitors in light clothing study a glowing map of the world dotted with sites.",
  notes="Sandstone gold, lake blue and soft museum light; timeless and respectful.")

# ----------------------------------------------------------------------------------------- emit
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

EFFECT_ORDER = ['YieldChanges', 'CommerceChanges', 'CommerceChangeDoubleTimes', 'CommerceModifiers', 'iHealth', 'iHappiness',
                'iHappinessPercentPerPopulation', 'iHealthPercentPerPopulation', 'iAreaHealth', 'iAreaHappiness', 'iGlobalHealth',
                'iGlobalHappiness', 'iMaintenanceModifier', 'iGlobalMaintenanceModifier', 'iAnarchyModifier', 'iRevIdxNational',
                'iGlobalWarWearinessModifier', 'iWorkerSpeedModifier', 'iTradeRoutes', 'iForeignTradeRouteModifier', 'iEspionageDefense',
                'iAllCityDefense', 'iGreatPeopleRateModifier', 'iGlobalGreatPeopleRateModifier', 'iGlobalPopulationChange', 'bPower',
                'TerrainYieldChanges', 'PlotYieldChanges', 'RiverPlotYieldChanges', 'GlobalSeaPlotYieldChanges', 'ExtraFreeBonuses', 'BuildingHappinessChanges',
                'GlobalBuildingExtraCommerces', 'GlobalBuildingProductionModifiers', 'SpecialistCounts', 'FreeSpecialistCounts']

def building_xml(e):
    t = 'BUILDING_' + e['key']
    out = []
    out.append('\t\t<BuildingInfo>')
    L = [('Type', t)]
    L.append(('iMaxGlobalInstances', 1) if e['kind'] == 'WW' else ('iMaxPlayerInstances', 1))
    L.append(('MapCategoryTypes', [('MapCategoryType', 'MAPCATEGORY_EARTH')]))
    L += [('Description', 'TXT_KEY_' + t), ('Civilopedia', 'TXT_KEY_' + t + '_PEDIA'), ('Strategy', 'TXT_KEY_' + t + '_STRATEGY'),
          ('Advisor', e['adv']), ('ArtDefineTag', 'ART_DEF_' + t), ('MovieDefineTag', 'ART_DEF_MOVIE_' + e['key']),
          ('fVisibilityPriority', 1), ('PrereqTech', e['tech'])]
    L += e['gates']
    s = e['sizes']
    L += [('iCost', cost(e['tech'], e['kind'])), ('iCostSizeModifier', s[0]), ('iCostCountModifier', s[1]),
          ('iCostMaterialsModifier', s[2]), ('iCostComplexityModifier', s[3]), ('iHurryCostModifier', 100)]
    eff = dict(e['eff'])
    props_block = eff.pop('PropertyManipulators', None)
    allc = eff.pop('PropertiesAllCities', None)
    for k in EFFECT_ORDER:
        if k in eff:
            L.append((k, eff.pop(k)))
    if eff:
        raise SystemExit('%s: effect tags not in EFFECT_ORDER: %s' % (t, list(eff)))
    if allc:
        L.append(('PropertiesAllCities', allc))
    if e['gp']:
        L += [('GreatPeopleUnitType', e['gp'][0]), ('iGreatPeopleRateChange', e['gp'][1])]
    L.append(('iAsset', 10))
    L.append(('Flavors', flavors(e['flav'])))
    if e['kind'] == 'WW':
        L.append(('iConquestProb', 100))
    else:
        L.append(('bNeverCapture', 1))
    if e['nuke']:
        L.append(('bNukeImmune', 1))
    if props_block:
        L.append(('PropertyManipulators', props_block))
    for tag, v in L:
        emit_value(out, 3, tag, v)
    out.append('\t\t</BuildingInfo>')
    return out

def words(s):
    return len(s.split())

def main():
    problems = []
    keys = set()
    for e in SPEC:
        if e['key'] in keys:
            problems.append('duplicate key ' + e['key'])
        keys.add(e['key'])
        for f in ('pedia', 'strat', 'name', 'icon', 'splash', 'notes'):
            s = e[f]
            if any(ord(ch) > 126 for ch in s) or any(ch in s for ch in '%<>&'):
                problems.append('%s %s: bad character' % (e['key'], f))
        n = words(e['pedia'])
        if not 90 <= n <= 160:
            problems.append('%s pedia %d words' % (e['key'], n))
        if re.search(r'\d', e['strat']):
            problems.append('%s strategy has a digit' % e['key'])
        if e['strat'].count('. ') + 1 > 2:
            problems.append('%s strategy has more than two sentences' % e['key'])
    ww = [e for e in SPEC if e['kind'] == 'WW']
    nw = [e for e in SPEC if e['kind'] == 'NW']
    print('entries %d (WW %d, NW %d)' % (len(SPEC), len(ww), len(nw)))
    for e in SPEC:
        x = R['techs'][e['tech']]
        print('  %-2s x%-3d %-34s %-36s %6d  pedia %3d w' % (e['kind'], x['x'], e['key'], e['tech'], cost(e['tech'], e['kind']), words(e['pedia'])))
    if problems:
        print('PROBLEMS:')
        for p in problems:
            print('  ' + p)

    xml = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<!-- Horizons module, batch FW: 30 World Wonders and 6 National Wonders for Earth in the Nanotech, Transhuman and Stellar eras -->',
           '<Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">',
           '\t<BuildingInfos>']
    for e in SPEC:
        xml += building_xml(e)
    xml += ['\t</BuildingInfos>', '</Civ4BuildingInfos>', '']
    p = os.path.join(FW, 'Modules', 'Horizons', 'Horizons_FW_CIV4BuildingInfos.xml')
    open(p, 'w', encoding='ascii', newline='\n').write('\n'.join(xml))

    txt = ["<?xml version='1.0' encoding='UTF-8'?>",
           '<Civ4GameText xmlns="http://www.firaxis.com" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="http://www.firaxis.com ../../../Schema/Civ4Gametext.xsd">']
    for e in SPEC:
        t = 'TXT_KEY_BUILDING_' + e['key']
        for k, v in ((t, e['name']), (t + '_PEDIA', e['pedia']), (t + '_STRATEGY', e['strat'])):
            txt += ['\t<TEXT>', '\t\t<Tag>%s</Tag>' % k, '\t\t<English>%s</English>' % esc(v), '\t</TEXT>']
    txt += ['</Civ4GameText>', '']
    p = os.path.join(FW, 'XML', 'GameText', 'Modules', 'Horizons', 'Horizons_FW_CIV4GameText.xml')
    open(p, 'w', encoding='ascii', newline='\n').write('\n'.join(txt))

    art = ['id\tkind\ttitle\tsubject\tnotes']
    for e in SPEC:
        i = e['key'].lower()
        art.append('\t'.join([i, 'icon', e['name'], e['icon'], e['notes']]))
        art.append('\t'.join([i, 'splash', e['name'], e['splash'], e['notes']]))
    open(os.path.join(FW, 'art_requests_FW.tsv'), 'w', encoding='ascii', newline='\n').write('\n'.join(art) + '\n')
    print('written')

if __name__ == '__main__':
    main()
