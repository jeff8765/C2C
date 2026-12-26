# -*- coding: utf-8 -*-
"""threads_c.py - thread sheets 19-26 (format: threads_a.py)."""
from threads_a import T

T('NX', 'INDEX', 'the Index', 'Finding what is known: the classified shelf, the card, the inverted file, the linked record.',
  'National Bibliographic Centre', 'the union catalogue of everything a nation has printed (the national bibliographies; shared cataloguing from 1901)',
  """Index Medicus | 1879 | Decimal Classification | Billings's monthly index of the world's medical journals, kept up for 125 years | new
National Union Catalog | 1968 | Information Retrieval | 754 folio volumes: every book printed before 1956 and the libraries that hold it | new""",
  """Card Catalogue Hall | Decimal Classification | a drawer for every subject: +research in libraries | -> Online Catalogue Centre
Classified Reading Room | Decimal Classification | open shelves in subject order: +research, +education | -
Bibliographic Institute | Decimal Classification | the universal repertory on cards: +research, +culture | -> Documentation Centre
Library School | Decimal Classification | librarianship as a trained profession: cheaper libraries, +education | -
Abstracting Service | Decimal Classification | every paper in a paragraph: +research % | -> Citation Index Office
Documentation Centre | Information Retrieval | reports found by subject on request: +research, +hammer (industry informed) | <- Bibliographic Institute
Citation Index Office | Information Retrieval | follow a paper forward in time: +research %, +great scientist points | <- Abstracting Service
Online Catalogue Centre | Information Retrieval | the catalogue on a terminal: +research, -maintenance | <- Card Catalogue Hall
Linked Data Registry | Linked Data | one identifier for each thing: +research %, +commerce | -
Knowledge Graph Institute | Linked Data | collections that answer each other: +research, +culture | -""")

T('JR', 'AMBULANCE', 'the Ambulance', 'The first hour: stored blood, the trained crew, the trauma centre - and cooling the body to buy time.',
  'National Blood Service', 'voluntary donors, typed and stored blood for every hospital (the wartime transfusion services of 1938-46)',
  """Larrey's Flying Ambulances | 1797 | Blood Banking | light carriages that fetched the wounded during the battle, friend or foe by need | anchor
Royal Flying Doctor Service | 1928 | Paramedicine | a doctor by aeroplane and pedal radio for the Australian outback | new""",
  """Blood Bank | Blood Banking | typed, citrated, cold: +health, fewer deaths in war | -> Regional Transfusion Centre
Blood Donor Hall | Blood Banking | the mobile session in the town hall: +health, +happiness | -
Plasma Fractionation Plant | Blood Banking | albumin and clotting factors: +health %, +gold | -
Casualty Department | Blood Banking | the hospital door that never shuts: +health | -> Trauma Centre
Ambulance Dispatch Centre | Paramedicine | one number, the nearest crew: +health, less plague spread | -
Paramedic School | Paramedicine | treatment begins at the roadside: +health, units heal faster in the city | -
Air Rescue Base | Paramedicine | the helicopter with a doctor: +health on hills and coast, +happiness | -
Regional Transfusion Centre | Paramedicine | components for a whole province: +health in nearby cities | <- Blood Bank
Trauma Centre | Trauma Systems | a surgeon in the house at any hour: +health %, war weariness lower | <- Casualty Department
Emergency Preservation Unit | Emergency Preservation | the bleeding patient cooled to buy an hour: +health, fewer losses of great people | -""")

T('JG', 'VAULT', 'the Vault', 'What to do with the waste of the atomic age: glass, dismantling, deep rock, burning it short - and keeping watch for a hundred thousand years.',
  'Waste Management Agency', 'the public body that owns the waste and the timetable (SKB 1972, Andra 1979, Nagra 1972, Posiva 1995)',
  """Onkalo Spent-Fuel Repository | 2025 | Geological Disposal | copper canisters in 1.9-billion-year-old bedrock, 430 m under Olkiluoto | cand
Waste Isolation Pilot Plant | 1999 | Decommissioning | rooms mined in a salt bed 655 m down, with a marker plan for ten thousand years | anchor""",
  """Vitrification Plant | Vitrification | waste cast into glass logs: less pollution from nuclear plants | -
Interim Storage Hall | Vitrification | casks in rows for fifty years: nuclear plants safer, small upkeep | -> Encapsulation Plant
Hot Cell Laboratory | Vitrification | work behind a metre of lead glass: +research | -
Cooling Pond Hall | Vitrification | spent fuel under seven metres of water: fewer accidents | -
Decommissioning Works | Decommissioning | reactors cut up by remote tools: land returned, -pollution, +hammer | -
Low-Level Waste Vault | Decommissioning | concrete vaults near the surface: -unhealthiness of industry | -
Underground Rock Laboratory | Geological Disposal | a test mine in the host rock: +research, repositories cheaper | -
Encapsulation Plant | Geological Disposal | fuel welded into copper: -pollution | <- Interim Storage Hall
Transmutation Reactor | Waste Transmutation | an accelerator-driven core that burns the long-lived part: +power, -pollution % | -
Stewardship Chapter House | Rolling Stewardship | each generation hands the record to the next: +stability, +culture | -""")

T('NF', 'LONGFLIGHT', 'the Long Flight', 'Medicine for those who leave the ground: the pressure cabin, the centrifuge, the long stay, the long sleep, the hardened cell.',
  'Institute of Aerospace Medicine', 'the national school of the flight surgeon (the School of Aviation Medicine 1918, the DLR institute, Farnborough)',
  """Institute of Biomedical Problems | 1963 | Space Medicine | Moscow: the year-long bed rests, the Mars-500 isolation, every long flight since Salyut | anchor
Johnsville Centrifuge | 1950 | Aviation Medicine | a 15-metre arm and 40 g: where the first astronauts and the X-15 pilots were spun | new""",
  """Altitude Chamber | Aviation Medicine | a steel room pumped down to 12,000 m: air units train better | -
Flight Surgeon's Office | Aviation Medicine | fit to fly: +health, air units recover faster | -> Flight Medicine Clinic
Human Centrifuge | Aviation Medicine | g-tolerance and the anti-g suit: +experience for aircraft | -
Ejection Test Track | Aviation Medicine | rocket sleds and volunteers: fewer pilots lost, +research | -
Flight Medicine Clinic | Space Medicine | selection and care of crews: +health, cheaper crewed spacecraft | <- Flight Surgeon's Office
Bed Rest Facility | Space Medicine | ninety days head down: +research, +health | -
Isolation Study Module | Space Medicine | six people behind a hatch for a year: +research, stations more stable | -
Space Radiation Laboratory | Space Medicine | heavy ions on cells and circuits: +research, +health in space cities | -
Torpor Ward | Synthetic Torpor | crews cooled and slowed for the long legs: -food need of ships and outposts, +health | -
Radioresistance Clinic | Engineered Radioresistance | repair genes for those who work in the belts: +health % in space cities | -""")

T('NH', 'AIRHARVEST', 'the Air Harvest', 'Food without fields: protein from methanol and gas, from hydrogen and air, from electric current, and crops fed in the dark.',
  'Institute of Microbial Food', 'the national pilot plant and strain collection of single-cell protein (the programmes of the 1960s-70s)',
  """Pruteen Plant | 1979 | Single-Cell Protein | Billingham: the largest continuous fermenter ever built, 1,500 cubic metres, 50,000 tonnes a year | anchor
MELiSSA Pilot Plant | 2009 | Gas Fermentation | Barcelona: five linked compartments that turn a crew's waste back into air, water and food | new""",
  """Single-Cell Protein Plant | Single-Cell Protein | bacteria on methanol: +food, needs oil or gas | -> Gas-Fermentation Plant
Mycoprotein Works | Single-Cell Protein | a fungus grown in towers: +food, +health | -
Yeast Feed Factory | Single-Cell Protein | fodder yeast from paraffin and molasses: +food for herds | -
Culture Collection | Single-Cell Protein | strains kept alive and catalogued: +research | -
Gas-Fermentation Plant | Gas Fermentation | hydrogen, carbon dioxide and air: +food without farmland | <- Single-Cell Protein Plant
Hydrogen Bacteria Farm | Gas Fermentation | protein flour beside the electrolyser: +food, needs power | -
Flue Gas Feed Plant | Gas Fermentation | captured carbon made into feed: +food, -pollution | -
Electrosynthesis Cell Hall | Microbial Electrosynthesis | microbes on cathodes: +food %, +hammer (chemicals) | -
Acetate Plant | Electro-Agriculture | electrolysis to acetate, the feed of dark crops: +food, needs power | -
Dark Farm | Electro-Agriculture | crops grown without sunlight: +food % in space cities and under ice | <- Hydrogen Bacteria Farm""")

T('NL', 'SECONDLIFE', 'the Second Life of Things', 'The city as a mine: metal from scrap, a register of what every building holds, the old dumps dug out.',
  'Secondary Materials Exchange', 'the national market for used materials, by grade and by passport',
  """Freshkills Park | 2036 | Landfill Mining | the largest dump on Earth capped, drained of its gas and made into 890 hectares of park | new
Tokyo Urban Mine Medals | 2019 | Urban Mining | five thousand Olympic medals from 79,000 tonnes of donated telephones and small devices | new""",
  """Scrap Sorting Hall | Urban Mining | magnets, eddy currents, hand picking: +hammer, -pollution | -> Materials Recovery Works
Electronics Dismantling Works | Urban Mining | gold, copper and rare earths from circuit boards: +gold, +hammer | -
Repair Cafe | Urban Mining | volunteers and a soldering iron: +happiness, -maintenance | -
Remanufacturing Plant | Urban Mining | engines and machines rebuilt to as-new: +hammer % | -
Demolition Audit Office | Urban Mining | what is in a building before it comes down: cheaper buildings in old cities | -> Material Passport Registry
Materials Recovery Works | Material Passports | sorted by composition: +hammer %, -pollution | <- Scrap Sorting Hall
Material Passport Registry | Material Passports | every beam and pane on record: cheaper buildings, +commerce | <- Demolition Audit Office
Component Bank | Material Passports | beams, facades and lifts stored for reuse: +hammer | -
Landfill Mine | Landfill Mining | the old dump excavated: +hammer, +gold, +health when it closes | -
Bioleaching Heap | Landfill Mining | microbes that eat metal out of ash and slag: +hammer, -pollution | -""")

T('NK', 'CLOCKWORKARK', 'the Clockwork Ark', 'Building things that last: failure rates designed down, faults foreseen, materials that mend, and machines meant for ten thousand years.',
  'Institute of Reliability', 'the test house where things are run until they fail, and the failure is written down',
  """Oxford Electric Bell | 1840 | Reliability Engineering | two dry piles and a clapper that has rung some ten billion times without attention | new
Future Library | 2014 | Predictive Maintenance | a forest near Oslo planted for the paper of a hundred manuscripts to be printed in 2114 | anchor""",
  """Life Test Laboratory | Reliability Engineering | a thousand parts run to failure: +hammer, -maintenance | -> Prognostics Centre
Failure Analysis Laboratory | Reliability Engineering | every broken part explained: +research, fewer accidents | -
Environmental Test Chamber | Reliability Engineering | heat, cold, vibration, vacuum: cheaper spacecraft and aircraft | -
Standards and Derating Office | Reliability Engineering | never run a part at its limit: -maintenance % | -
Prognostics Centre | Predictive Maintenance | the part is changed before it fails: -maintenance %, +hammer | <- Life Test Laboratory
Sensor Retrofit Works | Predictive Maintenance | old machines made to report on themselves: +hammer | -
Self-Healing Materials Works | Self-Healing Materials | polymers and concrete that close their own cracks: -maintenance %, buildings resist damage | -
Bridge Hospital | Self-Healing Materials | structures inspected and mended in place: +trade (roads and bridges last) | -
Millennial Workshop | Deep-Time Engineering | slow gears, dissimilar metals, no part that cannot be made by hand: +culture, +hammer | -
Long-Life Foundry | Deep-Time Engineering | components rated in centuries: -maintenance % in space cities | <- Self-Healing Materials Works""")

T('NR', 'REEF', 'the Reef', 'Mending the sea: planted corals, oysters and seagrass, corals bred for warmer water, the sea\'s chemistry restored, a frozen ark on the Moon.',
  'Marine Restoration Institute', 'the national centre of reef and shore restoration (the tropical marine laboratories and their nurseries)',
  """Harris Creek Oyster Sanctuary | 2015 | Reef Restoration | Chesapeake Bay: 142 hectares and two billion planted oysters, the largest oyster reef restoration | new
Virginia Eelgrass Meadows | 2001 | Reef Restoration | seventy million seeds sown in empty lagoons, now 3,600 hectares of meadow | new""",
  """Coral Nursery | Reef Restoration | fragments grown on frames and planted out: +food and +commerce from coast and ocean plots | -> Coral Breeding Station
Oyster Hatchery Reef | Reef Restoration | spat on shell: +food, cleaner water (+health) | -
Seagrass Seed Station | Reef Restoration | seed collected and sown: +food from coast, shore protected | -
Mangrove Planting Camp | Reef Restoration | a living sea wall: less storm and flood damage | -
Artificial Reef Yard | Reef Restoration | reef modules cast and sunk: +fishing yield | -
Coral Breeding Station | Assisted Evolution | spawn crossed for heat tolerance: reefs survive warm epochs | <- Coral Nursery
Coral Cryobank | Assisted Evolution | sperm and larvae in liquid nitrogen: +research, insurance against bleaching | -> Lunar Cell Vault
Alkalinity Works | Ocean Alkalinity Enhancement | ground lime and olivine spread at sea: -global warming, +food from ocean | -
Ocean Chemistry Fleet Base | Ocean Alkalinity Enhancement | dosing ships and their monitors: -pollution % | -
Lunar Cell Vault | Lunar Biorepository | living cells at 25 kelvin in a shadowed crater, no power needed: +culture, +research | <- Coral Cryobank""")
