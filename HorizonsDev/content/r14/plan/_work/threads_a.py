# -*- coding: utf-8 -*-
"""threads_a.py - thread sheets 1-9 (data for make_tables.py).
T(code, key, name, subject, capstone_name, capstone_what, wonders, buildings)
wonder:   name | date | tech of the thread | one phrase | cand (= row taken from research\\wonder_candidates_r14.tsv) or anchor / new
building: name | tech of the thread that unlocks it | what it does | chain (-> = obsoletes into, <- = upgrades from, - = none)"""
THREADS = []


def T(code, key, name, subject, cap, cap_what, wonders, buildings):
    THREADS.append({'code': code, 'key': key, 'name': name, 'subject': subject, 'cap': cap, 'cap_what': cap_what,
                    'wonders': [[x.strip() for x in w.split('|')] for w in wonders.strip().splitlines()],
                    'buildings': [[x.strip() for x in b.split('|')] for b in buildings.strip().splitlines()]})


T('JD', 'DEED', 'the Deed', 'Who holds which land, and how a society writes it down: the surveyed grid, the register, the notary, the cadastre, the guaranteed title.',
  'Land Registry Court', 'the registrar who guarantees title: every parcel mapped, every right entered (HM Land Registry 1862, the Grundbuch)',
  """Cadastre of Orange | AD 77 | Centuriation | the marble maps of the centuriated land of Arausio, set up in public | new
Napoleonic Cadastre | 1807 | Cadastral Survey | the parcel survey of all France, model of the continental cadastres | anchor""",
  """Boundary Stone Field | Centuriation | +food on farms of the city, small culture; fewer border quarrels (stability) | -> Parcel Map Office
Agrimensor's School | Centuriation | surveyors: +research, cheaper improvements built from the city | -> Cadastral Office
Archive of Deeds | Property Registers | +gold, -maintenance: rights on record | -> Land Registry
Tabellion's Stall | Property Registers | the public scribe of contracts: +gold, +trade | -> Notary's Office
Notary's Office | Notarial Registers | the registered act: +gold, +commerce %, less crime (fraud) | <- Tabellion's Stall
Parcel Database Centre | Land Information Systems | the cadastre on a computer, open to every office: -maintenance, +gold | <- Parcel Map Office
Cadastral Office | Cadastral Survey | parcel maps: +tax gold per population, +food from consolidated holdings | <- Agrimensor's School
Parcel Map Office | Cadastral Survey | printed plans for sale and planning: +research, cheaper buildings | <- Boundary Stone Field
Land Registry | Title Registration | guaranteed title: +gold %, +trade route yield (land as collateral) | <- Archive of Deeds
Land Consolidation Board | Land Consolidation | redrawn fields and farm roads: +food %, +hammer on farms | -""")

T('JM', 'MEASURE', 'the Measure', 'Weights, measures and the standards behind them, from the sealed bronze measure of the market to clocks that weigh height.',
  'National Standards Laboratory', 'the house of the primary standards (PTB 1887, NPL 1900, NBS 1901): every instrument in the land traceable to it',
  """Mensa Ponderaria of Pompeii | c. 20 BC | Standard Measures | the public measuring table of the forum, its cavities recut to Roman standard | new
Kibble Balance | 2019 | Quantum Standards | the watt balance that replaced the last artefact of the SI, the kilogram of 1889 | anchor""",
  """Standard Measures Shrine | Standard Measures | sealed bronze measures kept in a temple: +gold, +trade | -> Weights and Measures Office
Pulsar Timing Array | Pulsar Timescale | a clock kept by forty millisecond pulsars: +research, deep-space craft navigate by it | -
Steelyard Maker | Steelyard Balance | balances for every stall: +hammer, +gold | -> Scale Works
Public Weigher's Post | Steelyard Balance | sworn weighing at the gate: +gold from trade routes | -> Weigh House
Weigh House | Assize of Measures | the Waag: +gold %, +trade, merchants trust the city | <- Public Weigher's Post
Hallmarking Hall | Assize of Measures | hallmarks on silver and gold: +gold, +great merchant points | -
Weights and Measures Office | Assize of Measures | inspectors and stamped measures: less crime, +stability | <- Standard Measures Shrine
Scale Works | Assize of Measures | precision balances for trade and laboratory: +hammer, +research | <- Steelyard Maker
Electrical Standards Laboratory | Quantum Standards | the quantum volt and ohm: +research %, +hammer % in electronics | -
Optical Clock Network | Relativistic Geodesy | clocks linked by fibre that measure height: +research, better surveying (cheaper terraforming works) | -""")

T('JV', 'BALLOT', 'the Ballot', 'How a people chooses: the lot, the tablet, the college of electors, the secret vote, the fair count and those who watch it.',
  'Hall of the Great Council', 'the chamber where a republic votes by rule (Venice, Sala del Maggior Consiglio): ballots, urns, scrutineers',
  """Kleroterion of the Athenian Agora | c. 350 BC | Sortition | the allotment machine that picked the jurors of Athens each morning | anchor
Doge's Palace | 1340 | Electoral Colleges | seat of the ducal election in ten rounds of lot and vote | cand""",
  """Allotment Court | Sortition | juries drawn by lot: +stability, less corruption | -> Electoral Office
Ostraka Pit | Sortition | the yearly vote of banishment: fewer revolts, small unhappiness | -
Voting Enclosure | Ballot Tablets | the saepta: pens and bridges for the tribes: +culture, +stability | -> Polling Station
Ballot Urn Maker | Ballot Tablets | tablets, urns, counters: +hammer, +gold | -
Electors' Chamber | Electoral Colleges | the sworn college: +great statesman points, +culture | -> Electoral Office
Conclave Hall | Electoral Colleges | locked in until they choose: shorter anarchy, +religion yield | -
Polling Station | Secret Ballot | booth and sealed box: +happiness under elected governments, less crime (bribery) | <- Voting Enclosure
Electoral Office | Secret Ballot | the register of voters: +stability, -maintenance | <- Allotment Court; <- Electors' Chamber
Counting Hall | Proportional Representation | seats by quota: +happiness with many cultures in the city | -
Election Observers' Mission | Election Observation | invited witnesses: +diplomatic standing, +stability in recently conquered cities | -""")

T('JT', 'TILE', 'the Tile', 'The roof over the city: fired tile, the timber truss, cast lead, split slate - and the trades that keep the rain out.',
  'Roofers\' Guildhall', 'tilers, slaters, plumbers and carpenters under one roof (the Compagnons couvreurs, the Worshipful Company of Tylers and Bricklayers)',
  """Basilica Ulpia | AD 112 | Roof Trusses | Trajan's hall: timber trusses of 25 m under a roof of gilded bronze tiles | new
Hospices de Beaune | 1443 | Lead Roofing | the great hall of the poor under its roof of glazed tile in four colours | new""",
  """Tile Kiln | Roof Tiles | tegulae and imbrices: +hammer, fewer fires | -> Roofing Tile Works
Tiler's Yard | Roof Tiles | roofs that last: buildings cheaper to maintain, +health (dry houses) | -> Slater's Yard
Antefix Workshop | Roof Tiles | painted terracotta along the eaves: +culture | -
Carpenter's Framing Yard | Roof Trusses | trusses cut and numbered on the ground: cheaper large buildings | -
Great Barn | Roof Trusses | the aisled tithe barn: +food stored | -
Plumbery | Lead Roofing | cast sheet, gutters, cisterns: +health, +hammer; some lead sickness | -
Spire Wrights' Lodge | Lead Roofing | leaded spires and fleches: +culture, cheaper cathedrals | -
Slate Quarry | Slate Quarrying | split slate by the million: +hammer, +gold (needs hills or peaks nearby) | -
Slater's Yard | Slate Quarrying | slate roofs for a whole quarter: fewer fires, +health | <- Tiler's Yard
Roofing Tile Works | Slate Quarrying | pressed interlocking tiles: +hammer, cheaper housing | <- Tile Kiln""")

T('JL', 'CARILLON', 'the Carillon', 'Bells: the founder\'s pit, the clock that strikes, the ringers\' art of changes, and the tuned bells of the Low Countries.',
  'Royal Carillon School', 'where the players of the tower instrument are trained (Mechelen, Jef Denyn, 1922)',
  """Belfry of Bruges | 1240-1486 | Clock Chimes | the city's bell tower, its charter chest and its carillon | anchor
Tsar Bell | 1735 | Tuned Carillons | 202 tonnes of bronze, cast in the Kremlin and never rung | anchor""",
  """Bell Foundry | Bell Founding | the casting pit: +hammer, +culture; bronze guns come cheaper | -> Tuning Foundry
Church Bell Tower | Bell Founding | the hours and the alarm: +happiness, +defence warning (less surprise damage) | -> Chiming Tower
Curfew Bell | Bell Founding | cover the fires: fewer fires, less crime at night | -
Bellfounders' Loam Yard | Bell Founding | moulds of loam and horse dung: cheaper bells and statues | -
Chiming Tower | Clock Chimes | quarters struck on tuned bells: +gold (the working day), +culture | <- Church Bell Tower
Clock Jack House | Clock Chimes | jacquemarts that strike the hour: +happiness, +tourism | -
Ringing Chamber | Change Ringing | the band and its peal boards: +culture, +happiness | -
Ringers' Society | Change Ringing | clubs of ringers: +stability, +great artist points | -
Tuning Foundry | Tuned Carillons | bells turned on the lathe to five partials: +culture %, +hammer | <- Bell Foundry
City Carillon | Tuned Carillons | forty-seven bells and a keyboard: +culture, +happiness in all weathers | -""")

T('JI', 'INSTRUMENT', 'the Instrument', 'The makers of scientific instruments, from the brass astrolabe to the microscope that feels single atoms.',
  'Instrument Makers\' Quarter', 'a street of precision workshops (Nuremberg, Fleet Street, the Strand; later Jena and Gottingen)',
  """Regiomontanus's Workshop | 1471 | Instrument Workshops | Nuremberg: the first workshop set up to build astronomical instruments and print the tables to use them | new
Dollond Optical Shop | 1758 | Dividing Engine | the London shop of the achromatic lens, instrument maker to every observatory of Europe | anchor""",
  """Astrolabist's Workshop | Instrument Workshops | engraved brass: +research, +navigation (sea trade) | -> Precision Instrument Works
Sundial Maker | Instrument Workshops | dials for church and pocket: +gold, +culture | -
Compass Maker's Shop | Instrument Workshops | needles and cards: +trade by sea | -> Precision Instrument Works
Optician's Shop | Dividing Engine | spectacles, telescopes, the achromat: +research, +health | -
Dividing Room | Dividing Engine | circles cut by engine: +research %, cheaper observatories and survey units | -
Balance Maker | Dividing Engine | the assay and the analytical balance: +research, +gold | -
Precision Instrument Works | Dividing Engine | theodolites and sextants in series: +hammer, +research | <- Astrolabist's Workshop; <- Compass Maker's Shop
Mass Spectrometry Laboratory | Mass Spectrometry | isotopes weighed: +research, better dating and forensics | -
Chromatography Laboratory | Chromatography | mixtures taken apart: +research, +health (drug purity) | -
Probe Microscopy Suite | Scanning Probe Microscopy | atoms imaged and placed: +research % in nanotechnology | -""")

T('JP', 'PASS', 'the Pass', 'The roads over the mountains: Roman cuttings, the hospice in the snow, the carriage road, the tunnel - and at last the gravitational passes between worlds.',
  'Pass Road Administration', 'the office that keeps a mountain crossing open in every season (the Swiss pass administrations, the Corps des Ponts in the Alps)',
  """Great St Bernard Hospice | c. 1050 | Alpine Hospices | shelter at 2,469 m, open without a break for a thousand years | anchor
Semmering Railway | 1854 | Alpine Tunnels | the first mountain railway: 41 km, 16 viaducts, 14 tunnels | cand""",
  """Road Cutting Gang | Pass Roads | rock cut, galleries, retaining walls: cheaper roads on hills and peaks | -> Mountain Road Depot
Summit Shrine | Pass Roads | votive tablets to the god of the pass: +culture, +gold from travellers | -> Pass Hospice
Mansio of the Pass | Pass Roads | the posting station below the climb: +trade route yield | -> Coaching Inn of the Pass
Pass Hospice | Alpine Hospices | bed, bread and a search party: +health, +trade, units heal in the city | <- Summit Shrine
Muleteers' Guild | Alpine Hospices | pack trains under sworn carriers: +gold, +food brought in | -> Mountain Road Depot
Rescue Dog Kennel | Alpine Hospices | the dogs of the hospice: fewer losses to cold | -
Coaching Inn of the Pass | Carriage Passes | horses changed at the foot of the hairpins: +gold, +tourism | <- Mansio of the Pass
Mountain Road Depot | Carriage Passes | roadmen, snow clearing, avalanche watch: movement on peaks, +trade | <- Road Cutting Gang; <- Muleteers' Guild
Tunnel Portal Works | Alpine Tunnels | drills, ventilation, the spiral approach: +hammer, +trade route yield | -
Transfer Planning Office | Low-Energy Transfers | freight sent by the slow cheap routes between worlds: -cost of interplanetary supply | -""")

T('JF', 'FLEECE', 'the Fleece', 'Wool and the wool trade: the flock on the drove road, the staple, the comb and the loom, the merino and the mill.',
  'Wool Exchange', 'where the clip of a nation is sold by sample (Bradford 1867, Sydney, Melbourne)',
  """Honrado Concejo de la Mesta | 1273 | Wool Staple | the council of the sheep owners of Castile and its royal drove roads | anchor
Piece Hall of Halifax | 1779 | Merino Breeding | 315 rooms round a court, built for the sale of cloth pieces | new""",
  """Drove Road Station | Transhumance | pens and wells on the sheep walk: +food, +commerce from pastures (needs sheep) | -> Shearing Shed
Sheepcote | Transhumance | the winter fold: +food, +health of herds | -
Shearing Shed | Transhumance | the clip of the year: +hammer, +gold with sheep | <- Drove Road Station
Staple Hall | Wool Staple | the one lawful market: +gold %, +trade routes | -> Wool Warehouse
Woolmen's Hall | Wool Staple | merchants of the staple: +great merchant points, +culture | -
Combing Shop | Worsted Weaving | long wool combed by hand: +hammer, +gold | -> Worsted Mill
Cloth Hall | Worsted Weaving | sealed cloths sold by the piece: +gold, +culture | -
Stud Flock Farm | Merino Breeding | rams of the fine fleece: +commerce from sheep, +food | -
Wool Warehouse | Merino Breeding | bales classed and stored: +gold, +trade | <- Staple Hall
Worsted Mill | Machine Combing | combs, frames and looms under one roof: +hammer %, +gold; pollution | <- Combing Shop""")

T('JY', 'TYPE', 'the Type', 'Letters as manufacture: the punch, the matrix and the foundry, the casting machine, type on film, type as code.',
  'National Printing Office', 'the state press with its own punches and exotic founts (Imprimerie nationale, the Government Printing Office)',
  """Imprimerie Royale | 1640 | Punchcutting | Richelieu's press in the Louvre and its romain du roi | anchor
Shakespeare First Folio | 1623 | Punchcutting | thirty-six plays set by hand in Jaggard's shop | cand""",
  """Punchcutter's Bench | Punchcutting | letters cut in steel: +culture, +research | -> Type Design Studio
Type Foundry | Punchcutting | founts cast and sold by weight: +hammer, +gold, cheaper printing buildings | -> Matrix Works
Specimen Room | Punchcutting | the printed specimen sheet: +culture, +trade | -
Jobbing Printer | Punchcutting | bills, forms and tickets: +gold, +commerce | -> Composing Room
Stereotype Foundry | Hot Metal Typesetting | whole pages cast as plates: cheaper books, +research | -
Composing Room | Hot Metal Typesetting | a row of casting machines: +hammer, +culture (the daily paper) | <- Jobbing Printer
Matrix Works | Hot Metal Typesetting | matrices by the million: +hammer, +gold | <- Type Foundry
Filmsetting Bureau | Phototypesetting | type on film: +commerce %, cheaper publishing | -> Font Foundry
Type Design Studio | Phototypesetting | faces drawn for the new machines: +culture, +great artist points | <- Punchcutter's Bench
Font Foundry | Digital Typography | outlines for every script: +culture %, +commerce | <- Filmsetting Bureau""")
