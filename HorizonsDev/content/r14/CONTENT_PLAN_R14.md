# Round 14 "Cavalcade" - Part I content plan: 26 threads, 112 technologies (agent r14-plan, 2026-12-05)

Tables (the plan; this paper only explains them):
`plan\techs_r14.tsv` (112 technologies: Type, cell, prerequisites, weave edge) - `plan\threads_r14.tsv` (26 threads) -
`plan\thread_buildings_r14.tsv` (260 ordinary buildings, 52 World Wonders, 26 capstones, each with its technology and
cost column) - `plan\wonders_taken_by_threads.tsv` (the 52 thread wonders) - `BATCHES_R14.tsv` (the registry).
Rebuild: `plan\_work\r14_rows.py` + `threads_a/b/c.py` -> `wv\r12x\weave\techweave.py build | layout | check` ->
`python make_tables.py plan`.

## Summary

**Counts.** 26 threads (none of the guide's 26 was swapped), 112 technologies, 260 ordinary buildings, 52 World
Wonders, 26 capstone National Wonders. Earliest technology: live column 46 (the cut-off is 40).

| era | new techs | in new columns | in free cells | arrow takeovers |
|---|---|---|---|---|
| Classical | 10 | 5 | 5 | 0 |
| Medieval | 10 | 6 | 3 | 1 |
| Renaissance | 15 | 8 | 6 | 1 |
| Industrial | 11 | 9 | 0 | 2 |
| Atomic | 34 | 22 | 4 | 8 |
| Information | 8 | 0 | 0 | 8 |
| Nanotech | 4 | 0 | 0 | 4 |
| Transhuman | 12 | 0 | 12 | 0 |
| Stellar | 8 | 0 | 8 | 0 |
| all | 112 | 50 | 38 | 24 |

Weave edges into the existing tree: 38 core technologies and 35 installed pack technologies get one further AND prerequisite; 24 existing arrows now run through a new technology. 20 of the 112 are required only by a later technology of round 14 (their thread carries them into the tree).

**New columns: 7, all at era ends** (the tree grows from 181 to 188 columns; every arrow of round 14 spans 1 or 2
columns):

| new column | after live column | era | techs | cost / cost_col |
|---|---|---|---|---|
| 47 | 46 (Classical end) | Classical | 5 | 1022 / 40 |
| 62 | 60 (Medieval end) | Medieval | 6 | 2191 / 49 |
| 80 | 77 (Renaissance end) | Renaissance | 8 | 4874 / 60 |
| 99 | 95 (Industrial end) | Industrial | 9 | 9057 / 70 |
| 124, 125, 126 | 119 (Atomic end) | Atomic | 9 + 9 + 4 | 19118 / 19160 / 19203, cost_col 85 |

**What moved.** No live technology changes its row, its era or its place relative to its neighbours. Live columns
47-60 shift by 1, 61-77 by 2, 78-95 by 3, 96-119 by 4, 120-181 by 7 (`x_new` in the tables is the column AFTER the
weave; `col_live` is today's column, "46+1" = the first new column after live 46). The existing technologies that
get one further AND are in column `required_by` of the table (form c = core, n = pack). 24 existing arrows now run
through a new technology (A -> B becomes A -> new -> B; only core-to-core arrows, never a gateway's): Alpine Hospices (Invention -> Mountaineering), Tide Tables (Navigation ->
Heliocentrism), Ethnography (Criminology -> Psychology), Colorimetry (Impressionism -> Expressionism), Participant
Observation (Dada -> Surrealism), Mass Spectrometry (Physical Chemistry -> Biological Warfare), Echo Sounding (Sonar ->
Radar), Reliability Engineering (Semiconductors -> Personal Computers), Aviation Medicine (Supersonic Flight -> Modern
Warfare), Chromatography (Molecular Biology -> Genetics), Space Medicine (Satellites -> Astronautics), Automatic Train
Control (Microprocessor -> Robotics), Scanning Probe Microscopy (Gene Manipulation -> Nanotechnology), Proof Assistants
(Chaos Theory -> Superstring Theory), Linked Data (Genetic Biochemistry -> Bioinformatics), Digital Heritage (Virtual
Reality -> 3D Printing), Colour Management (Wearable Computers -> Organic Photonics), Reef Restoration (Megacities ->
Marine Architecture), Predictive Maintenance (Asteroid Mining -> Jovian Exploration), Quantum Standards (Micromechanics
-> Graphene Alloys), Care Robotics (Gene Jurisprudence -> Rapid Recuperation), Virtual Coupling (Supersonic Rails ->
Skyroads), Structural Colour (Amplified Wavelengths -> Quantum Computing), Self-Healing Materials (Superstrong Alloys ->
Ion Beams).

**The finding that shaped the plan: the Information and Nanotech eras take no new column and have no clean cell.**
Their closing gateways (Nanotech Lifestyle, Transhuman Lifestyle) are fed by three and six arrows from two columns
back; any column inserted at those era ends puts occupied cells of columns 137 / 151 under those arrows (checked with
the weave tool: 7 crossings, also for a pair of columns). Inside both eras every free cell lies under an arrow. So a
new technology there can only take over an existing core arrow: 8 such cells fit a thread in Information, 4 in
Nanotech. Consequences, all open to the coordinator's ruling (section "Decisions wanted"):

- Nanotech gets 4 technologies, not the 8 the brief asks per era; Information gets exactly 8 and no more.
- The weight went to the Atomic end instead: three columns (22 technologies) for what is dated 1950-1990.
- 112 technologies, not 120. Dropped for want of a cell: Gauge Blocks, Base Tunnels, Moving-Block Signalling, Solar
  Roofing, Remanufacturing, Design for Disassembly, Conservation Science (Remanufacturing lives on as a building).
- Six technologies sit an era later than their real date, in clean Transhuman cells: Geological Disposal, Gas
  Fermentation, Material Passports, Landfill Mining, Assisted Evolution, Ocean Alkalinity Enhancement. Four sit at the
  Atomic end although older: Decimal Classification (1876), Proportional Representation (1855-99), Blood Banking
  (1914-37), Land Consolidation. Their wonders and buildings are priced by that later column.
- Thread lengths: 7 (Deed) to 3 (Signal Box, Blue Helmet, Mend, Index, Second Life of Things). The Tile and the
  Carillon have 4 and end in the Renaissance; they have no far-future leg.

**Checks.** Weave checker (my copy of `content\r12\weave` in `plan\_work\wv\r12x`, the round-14 rows fed in as further
rows of the newest generation, new era-end columns allowed): **0 violations** - every technology reachable, no cycle, no
leaf, one technology per cell, no arrow through an occupied cell (0 crossings), 0 new tangles, no existing technology
above 4 AND icons, no AND already implied, every era's gateway still a necessary ancestor, nothing optional made
mandatory, rounds 7-11 rows unchanged. `make_tables.py`: 0 problems (cut-off, cells, Types, every building and wonder on
a technology of its own thread, chains inside the thread). `tools\names_r14.py --exact` over the 112 technologies and
338 buildings (Type and display name): 450 free, 0 clashes (live game, round 13's staging, round-14 staging and claims
when this plan was written, 2026-12-05 late evening). No prerequisite or dependent is a `bGlobal` or disabled technology (scan of the 1,484 TechInfos, read
only). No thread wonder is a row of `plan\wonders_r14.tsv`. NOT checked: dates and facts of the wonders against a
fetched page (every date here is UNVERIFIED until its author fetches one - DECISIONS_R14 10); effects are phrases, not
numbers.

## Decisions wanted (my recommendation first)

1. **Nanotech 4 / Information 8.** Accept (recommended: the two eras are the fullest of the tree - 124 and 135
   technologies after round 12 - and Parts II-IV put their weight there). The alternative is a tool ruling for the
   weave of round 14: allow the takeover of arrows that touch a pack technology (today only core-to-core); that
   would open about 10 more cells in columns 120-151 and bring back the seven dropped technologies.
2. **Seven new columns, three of them at the Atomic end** (tree 188, under the limit of 190). Fewer columns = fewer
   technologies; there is no other room before column 120.
3. **Late homes** (the ten technologies named above): accept, or drop the six Transhuman ones' real-world wonders to
   earlier technologies of the same thread (Onkalo and Freshkills Park are the two concerned).
4. **Weave generation.** The plan is proven as extra rows of generation r12 in a private copy. Stage B must cut a real
   generation r14 from `plan\techs_r14.tsv` (R14_TOOLS section B); `r14_rows.py` already has the tool's row form.
5. **Art and spare codes**: GA (art), ZH ZY ZO (spare) are reserved in `BATCHES_R14.tsv`; Parts II-IV keep decision
   10's codes. The capstone Type of a thread follows from its title (`BUILDING_HZ_CAPSTONE_<WORD>`, column `word`).

## The threads

Per thread: the technologies in order (era, column after the weave, row; live column), then for each its arrow, its
further ANDs after pruning, who will require it, and why; the capstone; the two World Wonders; ten ordinary buildings
(name - unlocking technology - what it does - chain). The capstone's technology is the one of the thread's seventh
ordinary building (six are then on offer).

### JD  the Deed

Who holds which land, and how a society writes it down: the surveyed grid, the register, the notary, the cadastre, the guaranteed title.

**Technologies (7).** Centuriation (Classical, column 46 row 7; live 46) > Property Registers (Classical, column 47 row 7; live 46+1) > Notarial Registers (Medieval, column 62 row 11; live 60+1) > Cadastral Survey (Renaissance, column 80 row 19; live 77+1) > Title Registration (Industrial, column 99 row 7; live 95+1) > Land Consolidation (Atomic, column 122 row 19; live 118) > Land Information Systems (Atomic, column 125 row 15; live 119+2)

| technology | arrow from | further ANDs | who will require it | why |
|---|---|---|---|---|
| Centuriation | Court Ceremonial | Provincial Administration; Geography | Surveying gets it as a further AND; Property Registers (round 14) requires it | the Roman land grid is the school of the surveyor |
| Property Registers | Centuriation | - | Feudalism gets it as a further AND | the Egyptian bibliotheke enkteseon (AD 72): tenure needs a record of who holds what |
| Notarial Registers | Dentistry | Charters | Jurisprudence gets it as a further AND | the notaries of Bologna and Genoa: the written, registered act |
| Cadastral Survey | Document Copying | Geodesy | Boulevard Planning (installed pack technology) gets it as a further AND; Title Registration (round 14) requires it | the parcel map of a whole country (Milan 1718-60, France 1807): expropriation needs it |
| Title Registration | Free Ports | Cadastral Survey | Applied Economics gets it as a further AND | the Torrens title (South Australia, 1858): land as secure collateral |
| Land Consolidation | Occupational Safety | Green Revolution | Precision Agriculture (installed pack technology) gets it as a further AND; Land Information Systems (round 14) requires it | scattered strips redrawn into workable fields (Flurbereinigung, ruilverkaveling, remembrement) |
| Land Information Systems | Satellite Altimetry | Land Consolidation | E-Government (installed pack technology) gets it as a further AND; Urban Mining (round 14) requires it | the digital cadastre and the parcel database (1970s-80s) |

**Capstone National Wonder.** Land Registry Court (`BUILDING_HZ_CAPSTONE_DEED`, at Cadastral Survey): the registrar who guarantees title: every parcel mapped, every right entered (HM Land Registry 1862, the Grundbuch).

**World Wonders.**

- Cadastre of Orange (AD 77; Centuriation): the marble maps of the centuriated land of Arausio, set up in public. [new in this plan]
- Napoleonic Cadastre (1807; Cadastral Survey): the parcel survey of all France, model of the continental cadastres. [theme anchor (research\theme_candidates_r14.tsv)]

**Ordinary buildings.**

1. Boundary Stone Field - Centuriation - +food on farms of the city, small culture; fewer border quarrels (stability) - obsoletes into Parcel Map Office
2. Agrimensor's School - Centuriation - surveyors: +research, cheaper improvements built from the city - obsoletes into Cadastral Office
3. Archive of Deeds - Property Registers - +gold, -maintenance: rights on record - obsoletes into Land Registry
4. Tabellion's Stall - Property Registers - the public scribe of contracts: +gold, +trade - obsoletes into Notary's Office
5. Notary's Office - Notarial Registers - the registered act: +gold, +commerce %, less crime (fraud) - upgrades from Tabellion's Stall
6. Parcel Database Centre - Land Information Systems - the cadastre on a computer, open to every office: -maintenance, +gold - upgrades from Parcel Map Office
7. Cadastral Office - Cadastral Survey - parcel maps: +tax gold per population, +food from consolidated holdings - upgrades from Agrimensor's School
8. Parcel Map Office - Cadastral Survey - printed plans for sale and planning: +research, cheaper buildings - upgrades from Boundary Stone Field
9. Land Registry - Title Registration - guaranteed title: +gold %, +trade route yield (land as collateral) - upgrades from Archive of Deeds
10. Land Consolidation Board - Land Consolidation - redrawn fields and farm roads: +food %, +hammer on farms

### JM  the Measure

Weights, measures and the standards behind them, from the sealed bronze measure of the market to clocks that weigh height.

**Technologies (6).** Standard Measures (Classical, column 46 row 1; live 46) > Steelyard Balance (Classical, column 47 row 13; live 46+1) > Assize of Measures (Medieval, column 62 row 1; live 60+1) > Quantum Standards (Information, column 141 row 9; live 134) > Relativistic Geodesy (Transhuman, column 171 row 15; live 164) > Pulsar Timescale (Stellar, column 183 row 17; live 176)

| technology | arrow from | further ANDs | who will require it | why |
|---|---|---|---|---|
| Standard Measures | Lexicography | - | Guilds gets it as a further AND; Steelyard Balance (round 14) requires it | one script, one measure (Qin, 221 BC); guild quality marks rest on legal measures |
| Steelyard Balance | Market Wardens | Standard Measures | Alchemy gets it as a further AND | the statera of the market wardens; assaying needs the balance |
| Assize of Measures | Price Theory | - | Scientific Method gets it as a further AND | sworn measures and inspected weights (Assize of Bread and Ale, 1266): measurement one can trust |
| Quantum Standards | Micromechanics | - | Graphene Alloys: its arrow from Micromechanics now runs through it | the Josephson volt and the quantum Hall ohm (1990), the SI on fixed constants (2019); graphene is the working resistance standard |
| Relativistic Geodesy | Orbital Reflectors | - | Geosculpting gets it as a further AND | heights measured by the rate of optical clocks (Bjerhammar, 1985; first field tests 2018) |
| Pulsar Timescale | Hypertelescopes | - | Stellar Computing gets it as a further AND | a timescale kept by millisecond pulsars (proposed 1991, demonstrated 2012): one clock for a whole system |

**Capstone National Wonder.** National Standards Laboratory (`BUILDING_HZ_CAPSTONE_MEASURE`, at Assize of Measures): the house of the primary standards (PTB 1887, NPL 1900, NBS 1901): every instrument in the land traceable to it.

**World Wonders.**

- Mensa Ponderaria of Pompeii (c. 20 BC; Standard Measures): the public measuring table of the forum, its cavities recut to Roman standard. [new in this plan]
- Kibble Balance (2019; Quantum Standards): the watt balance that replaced the last artefact of the SI, the kilogram of 1889. [theme anchor (research\theme_candidates_r14.tsv)]

**Ordinary buildings.**

1. Standard Measures Shrine - Standard Measures - sealed bronze measures kept in a temple: +gold, +trade - obsoletes into Weights and Measures Office
2. Pulsar Timing Array - Pulsar Timescale - a clock kept by forty millisecond pulsars: +research, deep-space craft navigate by it
3. Steelyard Maker - Steelyard Balance - balances for every stall: +hammer, +gold - obsoletes into Scale Works
4. Public Weigher's Post - Steelyard Balance - sworn weighing at the gate: +gold from trade routes - obsoletes into Weigh House
5. Weigh House - Assize of Measures - the Waag: +gold %, +trade, merchants trust the city - upgrades from Public Weigher's Post
6. Hallmarking Hall - Assize of Measures - hallmarks on silver and gold: +gold, +great merchant points
7. Weights and Measures Office - Assize of Measures - inspectors and stamped measures: less crime, +stability - upgrades from Standard Measures Shrine
8. Scale Works - Assize of Measures - precision balances for trade and laboratory: +hammer, +research - upgrades from Steelyard Maker
9. Electrical Standards Laboratory - Quantum Standards - the quantum volt and ohm: +research %, +hammer % in electronics
10. Optical Clock Network - Relativistic Geodesy - clocks linked by fibre that measure height: +research, better surveying (cheaper terraforming works)

### JV  the Ballot

How a people chooses: the lot, the tablet, the college of electors, the secret vote, the fair count and those who watch it.

**Technologies (6).** Sortition (Classical, column 46 row 3; live 46) > Ballot Tablets (Classical, column 47 row 3; live 46+1) > Electoral Colleges (Medieval, column 62 row 13; live 60+1) > Secret Ballot (Industrial, column 99 row 11; live 95+1) > Proportional Representation (Atomic, column 122 row 11; live 118) > Election Observation (Atomic, column 126 row 13; live 119+3)

| technology | arrow from | further ANDs | who will require it | why |
|---|---|---|---|---|
| Sortition | Puppetry | Democracy | Civil Service gets it as a further AND; Ballot Tablets (round 14) requires it | offices filled by lot (the kleroterion) come before offices filled by examination |
| Ballot Tablets | Sortition | Citizenship | Electoral Colleges (round 14) requires it | the Roman ballot laws (leges tabellariae, 139-107 BC); required by Electoral Colleges |
| Electoral Colleges | Obstetrics | Ballot Tablets; Parliaments | Social Contract gets it as a further AND | the Venetian ducal election (1268), the conclave (1274), the Golden Bull (1356) |
| Secret Ballot | Documentary Film | Political Parties | Human Rights (installed pack technology) gets it as a further AND | the Australian ballot (1856): the secret vote later written into the Universal Declaration (art. 21) |
| Proportional Representation | Game Theory | - | Election Observation (round 14) requires it | list systems and the single transferable vote (Belgium 1899, Ireland 1921); the theory of social choice |
| Election Observation | Cross-Cultural Survey | Proportional Representation | Citizens' Assemblies (installed pack technology) gets it as a further AND | international observers and independent election commissions (Namibia 1989, Nicaragua 1990) |

**Capstone National Wonder.** Hall of the Great Council (`BUILDING_HZ_CAPSTONE_BALLOT`, at Secret Ballot): the chamber where a republic votes by rule (Venice, Sala del Maggior Consiglio): ballots, urns, scrutineers.

**World Wonders.**

- Kleroterion of the Athenian Agora (c. 350 BC; Sortition): the allotment machine that picked the jurors of Athens each morning. [theme anchor (research\theme_candidates_r14.tsv)]
- Doge's Palace (1340; Electoral Colleges): seat of the ducal election in ten rounds of lot and vote. [research\wonder_candidates_r14.tsv]

**Ordinary buildings.**

1. Allotment Court - Sortition - juries drawn by lot: +stability, less corruption - obsoletes into Electoral Office
2. Ostraka Pit - Sortition - the yearly vote of banishment: fewer revolts, small unhappiness
3. Voting Enclosure - Ballot Tablets - the saepta: pens and bridges for the tribes: +culture, +stability - obsoletes into Polling Station
4. Ballot Urn Maker - Ballot Tablets - tablets, urns, counters: +hammer, +gold
5. Electors' Chamber - Electoral Colleges - the sworn college: +great statesman points, +culture - obsoletes into Electoral Office
6. Conclave Hall - Electoral Colleges - locked in until they choose: shorter anarchy, +religion yield
7. Polling Station - Secret Ballot - booth and sealed box: +happiness under elected governments, less crime (bribery) - upgrades from Voting Enclosure
8. Electoral Office - Secret Ballot - the register of voters: +stability, -maintenance - upgrades from Allotment Court; upgrades from Electors' Chamber
9. Counting Hall - Proportional Representation - seats by quota: +happiness with many cultures in the city
10. Election Observers' Mission - Election Observation - invited witnesses: +diplomatic standing, +stability in recently conquered cities

### JT  the Tile

The roof over the city: fired tile, the timber truss, cast lead, split slate - and the trades that keep the rain out.

**Technologies (4).** Roof Tiles (Classical, column 46 row 19; live 46) > Roof Trusses (Classical, column 47 row 19; live 46+1) > Lead Roofing (Medieval, column 61 row 15; live 60) > Slate Quarrying (Renaissance, column 79 row 15; live 77)

| technology | arrow from | further ANDs | who will require it | why |
|---|---|---|---|---|
| Roof Tiles | Catoptrics | Mosaic Working | Roof Trusses (round 14) requires it | fired tegulae and imbrices; required by Roof Trusses |
| Roof Trusses | Roof Tiles | - | Architecture gets it as a further AND | the tie-beam truss spans the basilica; great roofs come before great architecture |
| Lead Roofing | Flash Locks | Mine Drainage | Water Closets (installed pack technology) gets it as a further AND; Slate Quarrying (round 14) requires it | cast lead sheet on cathedral roofs; the plumber, his pipes and cisterns |
| Slate Quarrying | Garden Cemeteries | Lead Roofing; Explosives | Suburbia (installed pack technology) gets it as a further AND; Carriage Passes (round 14) requires it | Welsh and Angevin slate: the roof of the terraced suburb |

**Capstone National Wonder.** Roofers' Guildhall (`BUILDING_HZ_CAPSTONE_TILE`, at Lead Roofing): tilers, slaters, plumbers and carpenters under one roof (the Compagnons couvreurs, the Worshipful Company of Tylers and Bricklayers).

**World Wonders.**

- Basilica Ulpia (AD 112; Roof Trusses): Trajan's hall: timber trusses of 25 m under a roof of gilded bronze tiles. [new in this plan]
- Hospices de Beaune (1443; Lead Roofing): the great hall of the poor under its roof of glazed tile in four colours. [new in this plan]

**Ordinary buildings.**

1. Tile Kiln - Roof Tiles - tegulae and imbrices: +hammer, fewer fires - obsoletes into Roofing Tile Works
2. Tiler's Yard - Roof Tiles - roofs that last: buildings cheaper to maintain, +health (dry houses) - obsoletes into Slater's Yard
3. Antefix Workshop - Roof Tiles - painted terracotta along the eaves: +culture
4. Carpenter's Framing Yard - Roof Trusses - trusses cut and numbered on the ground: cheaper large buildings
5. Great Barn - Roof Trusses - the aisled tithe barn: +food stored
6. Plumbery - Lead Roofing - cast sheet, gutters, cisterns: +health, +hammer; some lead sickness
7. Spire Wrights' Lodge - Lead Roofing - leaded spires and fleches: +culture, cheaper cathedrals
8. Slate Quarry - Slate Quarrying - split slate by the million: +hammer, +gold (needs hills or peaks nearby)
9. Slater's Yard - Slate Quarrying - slate roofs for a whole quarter: fewer fires, +health - upgrades from Tiler's Yard
10. Roofing Tile Works - Slate Quarrying - pressed interlocking tiles: +hammer, cheaper housing - upgrades from Tile Kiln

### JL  the Carillon

Bells: the founder's pit, the clock that strikes, the ringers' art of changes, and the tuned bells of the Low Countries.

**Technologies (4).** Bell Founding (Medieval, column 61 row 17; live 60) > Clock Chimes (Medieval, column 62 row 17; live 60+1) > Change Ringing (Renaissance, column 79 row 11; live 77) > Tuned Carillons (Renaissance, column 80 row 11; live 77+1)

| technology | arrow from | further ANDs | who will require it | why |
|---|---|---|---|---|
| Bell Founding | Diving Bell | Blast Furnace | Gunpowder gets it as a further AND; Clock Chimes (round 14) requires it | the bell founders cast the first cannon |
| Clock Chimes | Bell Founding | Clockworks | Pendulum Clock (installed pack technology) gets it as a further AND | the striking and chiming turret clock |
| Change Ringing | Mutual Aid | - | Tuned Carillons (round 14) requires it | ringing societies and the permutations of the bells (Stedman, 1668); required by Tuned Carillons |
| Tuned Carillons | Change Ringing | - | National Symbols (installed pack technology) gets it as a further AND | the Hemony brothers tune bells on the lathe (Zutphen, 1644); the bell as the voice of a nation |

**Capstone National Wonder.** Royal Carillon School (`BUILDING_HZ_CAPSTONE_CARILLON`, at Change Ringing): where the players of the tower instrument are trained (Mechelen, Jef Denyn, 1922).

**World Wonders.**

- Belfry of Bruges (1240-1486; Clock Chimes): the city's bell tower, its charter chest and its carillon. [theme anchor (research\theme_candidates_r14.tsv)]
- Tsar Bell (1735; Tuned Carillons): 202 tonnes of bronze, cast in the Kremlin and never rung. [theme anchor (research\theme_candidates_r14.tsv)]

**Ordinary buildings.**

1. Bell Foundry - Bell Founding - the casting pit: +hammer, +culture; bronze guns come cheaper - obsoletes into Tuning Foundry
2. Church Bell Tower - Bell Founding - the hours and the alarm: +happiness, +defence warning (less surprise damage) - obsoletes into Chiming Tower
3. Curfew Bell - Bell Founding - cover the fires: fewer fires, less crime at night
4. Bellfounders' Loam Yard - Bell Founding - moulds of loam and horse dung: cheaper bells and statues
5. Chiming Tower - Clock Chimes - quarters struck on tuned bells: +gold (the working day), +culture - upgrades from Church Bell Tower
6. Clock Jack House - Clock Chimes - jacquemarts that strike the hour: +happiness, +tourism
7. Ringing Chamber - Change Ringing - the band and its peal boards: +culture, +happiness
8. Ringers' Society - Change Ringing - clubs of ringers: +stability, +great artist points
9. Tuning Foundry - Tuned Carillons - bells turned on the lathe to five partials: +culture %, +hammer - upgrades from Bell Foundry
10. City Carillon - Tuned Carillons - forty-seven bells and a keyboard: +culture, +happiness in all weathers

### JI  the Instrument

The makers of scientific instruments, from the brass astrolabe to the microscope that feels single atoms.

**Technologies (5).** Instrument Workshops (Medieval, column 61 row 19; live 60) > Dividing Engine (Renaissance, column 80 row 17; live 77+1) > Mass Spectrometry (Atomic, column 106 row 13; live 102) > Chromatography (Atomic, column 112 row 7; live 108) > Scanning Probe Microscopy (Information, column 129 row 3; live 122)

| technology | arrow from | further ANDs | who will require it | why |
|---|---|---|---|---|
| Instrument Workshops | Gem Cutting | Naked-Eye Observatories; Clockworks | Astrolabe gets it as a further AND | brass astrolabes, quadrants and sundials need a trade that makes them |
| Dividing Engine | Lighthouse Optics | - | Machine Tools gets it as a further AND | Ramsden's circular dividing engine (1773): graduation by machine, precision that can be copied |
| Mass Spectrometry | Physical Chemistry | Electronics | Biological Warfare: its arrow from Physical Chemistry now runs through it; Radiometric Dating (installed pack technology) gets it as a further AND | Aston's mass spectrograph (1919): isotopes weighed; trace analysis of agents; the tool of dating |
| Chromatography | Molecular Biology | - | Genetics: its arrow from Molecular Biology now runs through it; DNA Sequencing (installed pack technology) gets it as a further AND | partition and paper chromatography (Martin and Synge, 1941-44): Chargaff's base ratios, Sanger's sequences |
| Scanning Probe Microscopy | Gene Manipulation | Electron Microscopy | Nanotechnology: its arrow from Gene Manipulation now runs through it | the scanning tunnelling microscope (1981) and the atomic force microscope (1986): atoms seen and moved one by one |

**Capstone National Wonder.** Instrument Makers' Quarter (`BUILDING_HZ_CAPSTONE_INSTRUMENT`, at Dividing Engine): a street of precision workshops (Nuremberg, Fleet Street, the Strand; later Jena and Gottingen).

**World Wonders.**

- Regiomontanus's Workshop (1471; Instrument Workshops): Nuremberg: the first workshop set up to build astronomical instruments and print the tables to use them. [new in this plan]
- Dollond Optical Shop (1758; Dividing Engine): the London shop of the achromatic lens, instrument maker to every observatory of Europe. [theme anchor (research\theme_candidates_r14.tsv)]

**Ordinary buildings.**

1. Astrolabist's Workshop - Instrument Workshops - engraved brass: +research, +navigation (sea trade) - obsoletes into Precision Instrument Works
2. Sundial Maker - Instrument Workshops - dials for church and pocket: +gold, +culture
3. Compass Maker's Shop - Instrument Workshops - needles and cards: +trade by sea - obsoletes into Precision Instrument Works
4. Optician's Shop - Dividing Engine - spectacles, telescopes, the achromat: +research, +health
5. Dividing Room - Dividing Engine - circles cut by engine: +research %, cheaper observatories and survey units
6. Balance Maker - Dividing Engine - the assay and the analytical balance: +research, +gold
7. Precision Instrument Works - Dividing Engine - theodolites and sextants in series: +hammer, +research - upgrades from Astrolabist's Workshop; upgrades from Compass Maker's Shop
8. Mass Spectrometry Laboratory - Mass Spectrometry - isotopes weighed: +research, better dating and forensics
9. Chromatography Laboratory - Chromatography - mixtures taken apart: +research, +health (drug purity)
10. Probe Microscopy Suite - Scanning Probe Microscopy - atoms imaged and placed: +research % in nanotechnology

### JP  the Pass

The roads over the mountains: Roman cuttings, the hospice in the snow, the carriage road, the tunnel - and at last the gravitational passes between worlds.

**Technologies (5).** Pass Roads (Classical, column 46 row 11; live 46) > Alpine Hospices (Medieval, column 55 row 5; live 54) > Carriage Passes (Renaissance, column 80 row 15; live 77+1) > Alpine Tunnels (Industrial, column 99 row 15; live 95+1) > Low-Energy Transfers (Stellar, column 179 row 17; live 172)

| technology | arrow from | further ANDs | who will require it | why |
|---|---|---|---|---|
| Pass Roads | Artificial Harbors | Paved Roads | Engineering gets it as a further AND; Transhumance (round 14) requires it | Roman roads over the Alpine passes (Via Claudia Augusta, AD 46): cuttings, galleries, hairpins |
| Alpine Hospices | Invention | Monasticism; Infirmaries | Mountaineering: its arrow from Invention now runs through it | Great St Bernard (c. 1050): shelter and rescue on the pass come before climbing for its own sake |
| Carriage Passes | Slate Quarrying | Turnpike Roads | Package Tours (installed pack technology) gets it as a further AND; Alpine Tunnels (round 14) requires it | engineered pass roads for wheels (Brenner 1772, Col de Tende 1788, Simplon 1805) |
| Alpine Tunnels | Gas Liquefaction | Carriage Passes; Railroad | Highway Systems gets it as a further AND | Mont Cenis (1871) and Gotthard (1882): compressed-air drills and dynamite |
| Low-Energy Transfers | Atmospheric Freeze-Out | - | Orbital Engineering gets it as a further AND | the passes of the Solar System: the Interplanetary Transport Network through the Lagrange points (Lo and Ross, 1990s) |

**Capstone National Wonder.** Pass Road Administration (`BUILDING_HZ_CAPSTONE_PASS`, at Carriage Passes): the office that keeps a mountain crossing open in every season (the Swiss pass administrations, the Corps des Ponts in the Alps).

**World Wonders.**

- Great St Bernard Hospice (c. 1050; Alpine Hospices): shelter at 2,469 m, open without a break for a thousand years. [theme anchor (research\theme_candidates_r14.tsv)]
- Semmering Railway (1854; Alpine Tunnels): the first mountain railway: 41 km, 16 viaducts, 14 tunnels. [research\wonder_candidates_r14.tsv]

**Ordinary buildings.**

1. Road Cutting Gang - Pass Roads - rock cut, galleries, retaining walls: cheaper roads on hills and peaks - obsoletes into Mountain Road Depot
2. Summit Shrine - Pass Roads - votive tablets to the god of the pass: +culture, +gold from travellers - obsoletes into Pass Hospice
3. Mansio of the Pass - Pass Roads - the posting station below the climb: +trade route yield - obsoletes into Coaching Inn of the Pass
4. Pass Hospice - Alpine Hospices - bed, bread and a search party: +health, +trade, units heal in the city - upgrades from Summit Shrine
5. Muleteers' Guild - Alpine Hospices - pack trains under sworn carriers: +gold, +food brought in - obsoletes into Mountain Road Depot
6. Rescue Dog Kennel - Alpine Hospices - the dogs of the hospice: fewer losses to cold
7. Coaching Inn of the Pass - Carriage Passes - horses changed at the foot of the hairpins: +gold, +tourism - upgrades from Mansio of the Pass
8. Mountain Road Depot - Carriage Passes - roadmen, snow clearing, avalanche watch: movement on peaks, +trade - upgrades from Road Cutting Gang; upgrades from Muleteers' Guild
9. Tunnel Portal Works - Alpine Tunnels - drills, ventilation, the spiral approach: +hammer, +trade route yield
10. Transfer Planning Office - Low-Energy Transfers - freight sent by the slow cheap routes between worlds: -cost of interplanetary supply

### JF  the Fleece

Wool and the wool trade: the flock on the drove road, the staple, the comb and the loom, the merino and the mill.

**Technologies (5).** Transhumance (Classical, column 47 row 11; live 46+1) > Worsted Weaving (Medieval, column 62 row 3; live 60+1) > Wool Staple (Medieval, column 62 row 5; live 60+1) > Merino Breeding (Renaissance, column 79 row 1; live 77) > Machine Combing (Industrial, column 99 row 13; live 95+1)

| technology | arrow from | further ANDs | who will require it | why |
|---|---|---|---|---|
| Transhumance | Pass Roads | - | Crop Rotation gets it as a further AND; Worsted Weaving (round 14) requires it; Wool Staple (round 14) requires it | drove roads (calles, tratturi) and the seasonal flock on the fallow |
| Worsted Weaving | Putting-Out System | Transhumance | Merino Breeding (round 14) requires it | combed long wool (Worstead, Norfolk); required by Merino Breeding and Machine Combing |
| Wool Staple | Diasporas | Transhumance | Double-Entry Bookkeeping (installed pack technology) gets it as a further AND; Merino Breeding (round 14) requires it | the compulsory wool market (Staple of Calais, 1363); the wool merchants of Florence and Prato kept the first double-entry books |
| Merino Breeding | Veterinary Schools | Worsted Weaving; Wool Staple | Ranching (installed pack technology) gets it as a further AND; Colour Theory (round 14) requires it; Machine Combing (round 14) requires it | the Spanish flock leaves Spain (Saxony 1765, Rambouillet 1786, New South Wales 1797) |
| Machine Combing | Mendelian Inheritance | Merino Breeding | Synthetic Fibers (installed pack technology) gets it as a further AND | Heilmann's and Lister's combs (1845-51) and the worsted mill; staple spinning carries over to man-made fibre |

**Capstone National Wonder.** Wool Exchange (`BUILDING_HZ_CAPSTONE_FLEECE`, at Worsted Weaving): where the clip of a nation is sold by sample (Bradford 1867, Sydney, Melbourne).

**World Wonders.**

- Honrado Concejo de la Mesta (1273; Wool Staple): the council of the sheep owners of Castile and its royal drove roads. [theme anchor (research\theme_candidates_r14.tsv)]
- Piece Hall of Halifax (1779; Merino Breeding): 315 rooms round a court, built for the sale of cloth pieces. [new in this plan]

**Ordinary buildings.**

1. Drove Road Station - Transhumance - pens and wells on the sheep walk: +food, +commerce from pastures (needs sheep) - obsoletes into Shearing Shed
2. Sheepcote - Transhumance - the winter fold: +food, +health of herds
3. Shearing Shed - Transhumance - the clip of the year: +hammer, +gold with sheep - upgrades from Drove Road Station
4. Staple Hall - Wool Staple - the one lawful market: +gold %, +trade routes - obsoletes into Wool Warehouse
5. Woolmen's Hall - Wool Staple - merchants of the staple: +great merchant points, +culture
6. Combing Shop - Worsted Weaving - long wool combed by hand: +hammer, +gold - obsoletes into Worsted Mill
7. Cloth Hall - Worsted Weaving - sealed cloths sold by the piece: +gold, +culture
8. Stud Flock Farm - Merino Breeding - rams of the fine fleece: +commerce from sheep, +food
9. Wool Warehouse - Merino Breeding - bales classed and stored: +gold, +trade - upgrades from Staple Hall
10. Worsted Mill - Machine Combing - combs, frames and looms under one roof: +hammer %, +gold; pollution - upgrades from Combing Shop

### JY  the Type

Letters as manufacture: the punch, the matrix and the foundry, the casting machine, type on film, type as code.

**Technologies (4).** Punchcutting (Renaissance, column 78 row 19; live 76) > Hot Metal Typesetting (Industrial, column 99 row 19; live 95+1) > Phototypesetting (Atomic, column 124 row 1; live 119+1) > Digital Typography (Atomic, column 125 row 1; live 119+2)

| technology | arrow from | further ANDs | who will require it | why |
|---|---|---|---|---|
| Punchcutting | Decipherment | - | Journalism gets it as a further AND; Document Copying (round 14) requires it | steel punches, matrices and cast type (Griffo, Garamond, Caslon): type in quantity for the press |
| Hot Metal Typesetting | Perennial Irrigation | Typewriter | Propaganda gets it as a further AND | line-casting and single-type casting machines (1886-87): the mass daily paper |
| Phototypesetting | Digital Imaging | Photolithography | Digital Typography (round 14) requires it | type set on film (Lumitype, 1949); required by Digital Typography |
| Digital Typography | Phototypesetting | - | Hypertext (installed pack technology) gets it as a further AND | outline fonts and page description (1977-85): every writer a typesetter |

**Capstone National Wonder.** National Printing Office (`BUILDING_HZ_CAPSTONE_TYPE`, at Hot Metal Typesetting): the state press with its own punches and exotic founts (Imprimerie nationale, the Government Printing Office).

**World Wonders.**

- Imprimerie Royale (1640; Punchcutting): Richelieu's press in the Louvre and its romain du roi. [theme anchor (research\theme_candidates_r14.tsv)]
- Shakespeare First Folio (1623; Punchcutting): thirty-six plays set by hand in Jaggard's shop. [research\wonder_candidates_r14.tsv]

**Ordinary buildings.**

1. Punchcutter's Bench - Punchcutting - letters cut in steel: +culture, +research - obsoletes into Type Design Studio
2. Type Foundry - Punchcutting - founts cast and sold by weight: +hammer, +gold, cheaper printing buildings - obsoletes into Matrix Works
3. Specimen Room - Punchcutting - the printed specimen sheet: +culture, +trade
4. Jobbing Printer - Punchcutting - bills, forms and tickets: +gold, +commerce - obsoletes into Composing Room
5. Stereotype Foundry - Hot Metal Typesetting - whole pages cast as plates: cheaper books, +research
6. Composing Room - Hot Metal Typesetting - a row of casting machines: +hammer, +culture (the daily paper) - upgrades from Jobbing Printer
7. Matrix Works - Hot Metal Typesetting - matrices by the million: +hammer, +gold - upgrades from Type Foundry
8. Filmsetting Bureau - Phototypesetting - type on film: +commerce %, cheaper publishing - obsoletes into Font Foundry
9. Type Design Studio - Phototypesetting - faces drawn for the new machines: +culture, +great artist points - upgrades from Punchcutter's Bench
10. Font Foundry - Digital Typography - outlines for every script: +culture %, +commerce - upgrades from Filmsetting Bureau

### JQ  the Proof

Pure mathematics as an institution: the symbol, the theory of numbers, the set, the proof a machine can check, the proof a machine can find.

**Technologies (5).** Symbolic Algebra (Renaissance, column 79 row 7; live 77) > Number Theory (Renaissance, column 80 row 7; live 77+1) > Set Theory (Industrial, column 99 row 3; live 95+1) > Proof Assistants (Information, column 130 row 17; live 123) > Automated Mathematics (Transhuman, column 170 row 17; live 163)

| technology | arrow from | further ANDs | who will require it | why |
|---|---|---|---|---|
| Symbolic Algebra | Plate Glass | - | Mechanical Computation (installed pack technology) gets it as a further AND; Number Theory (round 14) requires it | letters for unknowns and constants (Viete, 1591): formulas a machine can be built to work |
| Number Theory | Symbolic Algebra | Calculus | Set Theory (round 14) requires it | Fermat, Euler, Legendre, Gauss; two centuries later the arithmetic of primes guards secrets |
| Set Theory | Statistical Mechanics | Number Theory | Abstract Mathematics gets it as a further AND | Cantor (1874) and Dedekind: the ground the abstract mathematics of 1900 stands on |
| Proof Assistants | Chaos Theory | Artificial Intelligence | Superstring Theory: its arrow from Chaos Theory now runs through it | Automath (1967), LCF, Coq (1989); computer-assisted proofs settled Feigenbaum's and Lorenz's questions; mathematics too large to check by hand |
| Automated Mathematics | Self-Repairing Machines | - | Replicator Safeguards (installed pack technology) gets it as a further AND | machines that find and check proofs (autoformalisation, a research programme of the 2020s): safeguards proven, not tested |

**Capstone National Wonder.** Mathematical Research Institute (`BUILDING_HZ_CAPSTONE_PROOF`, at Set Theory): a house where mathematicians do nothing but mathematics (Mittag-Leffler 1916, Gottingen 1929, Oberwolfach 1944, IHES 1958).

**World Wonders.**

- Disquisitiones Arithmeticae (1801; Number Theory): Gauss at twenty-four: congruences, quadratic reciprocity, the 17-gon. [new in this plan]
- Institute for Advanced Study (1930; Set Theory): Princeton's house without students or laboratories: Einstein, Godel, von Neumann, Weyl. [new in this plan]

**Ordinary buildings.**

1. Reckoning School - Symbolic Algebra - the Rechenmeister and the abacus master: +research, +gold (commercial arithmetic) - obsoletes into Mathematical Seminar
2. Cossist's Study - Symbolic Algebra - the art of the unknown thing: +research, +great scientist points
3. Problem Challenge Board - Symbolic Algebra - public challenges between mathematicians: +culture, +research
4. Mathematical Tripos Hall - Number Theory - the competitive examination: +research %, +education - obsoletes into Mathematical Seminar
5. Academy Prize Committee - Number Theory - prize questions set by the academies: +great scientist points
6. Mathematical Seminar - Set Theory - the research seminar of the university: +research %, +education - upgrades from Reckoning School; upgrades from Mathematical Tripos Hall
7. Mathematical Society - Set Theory - journals and meetings: +research in every city with a university
8. Foundations Seminar - Set Theory - logic and the axioms: +research, +philosophy (culture)
9. Formal Proof Library - Proof Assistants - theorems checked line by line: +research, fewer software failures (+hammer % in computing)
10. Theorem Foundry - Automated Mathematics - machines that conjecture and prove: +research %, +great scientist points - upgrades from Formal Proof Library

### JH  the Tide

Knowing the sea's level and its floor: the tide table, the chart office, the echo, the radar altimeter in orbit.

**Technologies (4).** Tide Tables (Renaissance, column 67 row 11; live 65) > Hydrographic Survey (Renaissance, column 80 row 3; live 77+1) > Echo Sounding (Atomic, column 106 row 17; live 102) > Satellite Altimetry (Atomic, column 124 row 15; live 119+1)

| technology | arrow from | further ANDs | who will require it | why |
|---|---|---|---|---|
| Tide Tables | Navigation | - | Heliocentrism: its arrow from Navigation now runs through it | printed tide almanacs (Brouscon, 1540s); Galileo argued the motion of the Earth from the tides |
| Hydrographic Survey | River Regulation | Marine Chronometer | Oceanography (installed pack technology) gets it as a further AND; Echo Sounding (round 14) requires it | the chart offices (Depot des cartes 1720, Hydrographic Office 1795) and the sounding lead |
| Echo Sounding | Sonar | Hydrographic Survey | Radar: its arrow from Sonar now runs through it; Deep Sea Exploration gets it as a further AND | the Fathometer and the Meteor expedition (1925-27): ranging by timed echo, at sea before in the air |
| Satellite Altimetry | Solid Propellants | - | Satellite Navigation (installed pack technology) gets it as a further AND; Land Information Systems (round 14) requires it | Seasat (1978), Geosat, TOPEX/Poseidon: tides, the geoid and the sea floor measured from orbit; precise orbits for navigation |

**Capstone National Wonder.** Hydrographic Office (`BUILDING_HZ_CAPSTONE_TIDE`, at Hydrographic Survey): the national chart maker and its tide tables (Depot des cartes et plans 1720, the Admiralty Hydrographic Office 1795).

**World Wonders.**

- Kelvin Tide-Predicting Machine (1872; Hydrographic Survey): ten pulleys and a pen: a year of tides for any port in four hours. [theme anchor (research\theme_candidates_r14.tsv)]
- TOPEX/Poseidon (1992; Satellite Altimetry): the radar altimeter that mapped the level of every ocean to three centimetres, every ten days for thirteen years. [new in this plan]

**Ordinary buildings.**

1. Tide Almanac Printer - Tide Tables - the pilot's table of high water: +trade by sea, fewer ships lost - obsoletes into Tidal Institute
2. Harbour Tide Pole - Tide Tables - the marked staff and the watchman: +gold in a port - obsoletes into Harbour Datum Office
3. Bar Pilots' Lookout - Tide Tables - sworn pilots wait for the tide over the bar: +trade route yield by sea
4. Chart Depot - Hydrographic Survey - surveys engraved and sold: +research, +naval experience
5. Survey Sloop Yard - Hydrographic Survey - small ships with lead and sextant: cheaper exploration ships
6. Harbour Datum Office - Hydrographic Survey - the self-recording gauge and the chart datum: +research, +flood warning - upgrades from Harbour Tide Pole
7. Tidal Institute - Hydrographic Survey - harmonic constants for every port: +trade by sea %, +research - upgrades from Tide Almanac Printer
8. Echo Sounding Survey Base - Echo Sounding - the sea floor in profile: +research, +fishing yield, cable and pipeline work cheaper
9. Storm Surge Warning Centre - Echo Sounding - tide plus weather: less flood damage on the coast
10. Altimetry Data Centre - Satellite Altimetry - sea level from orbit: +research %, +food from ocean plots

### JO  the Palette

Colour as craft and as science: the colourman, the theory, the made pigment, the measured colour, colour from structure.

**Technologies (5).** Colour Theory (Renaissance, column 80 row 1; live 77+1) > Synthetic Pigments (Renaissance, column 80 row 5; live 77+1) > Colorimetry (Industrial, column 90 row 19; live 87) > Colour Management (Information, column 136 row 15; live 129) > Structural Colour (Nanotech, column 153 row 9; live 146)

| technology | arrow from | further ANDs | who will require it | why |
|---|---|---|---|---|
| Colour Theory | Merino Breeding | - | Synthetic Dyes (installed pack technology) gets it as a further AND; Colorimetry (round 14) requires it | Newton's spectrum, Le Blon's three colours, Chevreul's law of contrast at the Gobelins dye works |
| Synthetic Pigments | Factory System | - | Impressionism gets it as a further AND | Prussian blue (1706), Scheele's green, cobalt blue (1802): the palette that plein-air painting needs |
| Colorimetry | Impressionism | Colour Theory; Spectroscopy | Expressionism: its arrow from Impressionism now runs through it | Maxwell's colour triangle (1860), Rood's Modern Chromatics (1879), Munsell (1905); colour television needs measured colour |
| Colour Management | Wearable Computers | - | Organic Photonics: its arrow from Wearable Computers now runs through it | device profiles (ICC, 1993): the same colour on every screen and press; emissive displays are built to them |
| Structural Colour | Amplified Wavelengths | - | Quantum Computing: its arrow from Amplified Wavelengths now runs through it | colour from structure, not from dye (photonic crystals and films): the cavities of photonic computing |

**Capstone National Wonder.** National Colour Laboratory (`BUILDING_HZ_CAPSTONE_PALETTE`, at Colorimetry): where colour is defined and kept (the CIE of 1931, the national colour reference collections).

**World Wonders.**

- Theory of Colours (1810; Colour Theory): Goethe's Farbenlehre: 1,400 pages on how colour is seen. [theme anchor (research\theme_candidates_r14.tsv)]
- Munsell Color System (1905; Colorimetry): hue, value and chroma: the first atlas of colour built on measured steps. [new in this plan]

**Ordinary buildings.**

1. Colourman's Shop - Colour Theory - ground pigments and bladders of paint: +culture, +gold - obsoletes into Artists' Colour Works
2. Dyers' Colour Academy - Colour Theory - contrast and harmony taught to weavers and dyers: +gold from cloth, +culture
3. Prism Cabinet - Colour Theory - the spectrum shown to the public: +research, +education
4. Prussian Blue Works - Synthetic Pigments - the first made blue: +hammer, +gold - obsoletes into Pigment Works
5. Artists' Colour Works - Synthetic Pigments - tube colours for painters: +culture %, +great artist points - upgrades from Colourman's Shop
6. Pigment Works - Synthetic Pigments - chrome yellow, viridian, zinc white by the tonne: +hammer, +gold; pollution - upgrades from Prussian Blue Works
7. Colour Standards Office - Colorimetry - atlases, charts and matched swatches: +commerce %, +trade
8. Colorimetry Laboratory - Colorimetry - the standard observer: +research, better printing and screens (+culture)
9. Colour Proofing House - Colour Management - the proof that matches the press: +commerce, +culture
10. Photonic Pigment Plant - Structural Colour - colour that never fades and holds no dye: +hammer, +health (less pollution) - upgrades from Pigment Works

### JE  the Desk

The office: copied letters, filed papers, managed clerks - and the office that needs no building.

**Technologies (4).** Document Copying (Renaissance, column 79 row 19; live 77) > Vertical Filing (Industrial, column 99 row 1; live 95+1) > Office Management (Atomic, column 124 row 17; live 119+1) > Telework (Atomic, column 125 row 17; live 119+2)

| technology | arrow from | further ANDs | who will require it | why |
|---|---|---|---|---|
| Document Copying | Punchcutting | Stock Brokering | Typewriter (installed pack technology) gets it as a further AND; Cadastral Survey (round 14) requires it | the letter-copying press (Watt, 1780) and the copy book |
| Vertical Filing | Scientific Management | Typewriter | Logistics gets it as a further AND | the filing cabinet (1893-98) and the card index: paperwork that scales |
| Office Management | Mechanism Design | - | Telework (round 14) requires it | Leffingwell (1917), the typing pool, the office landscape (1958); required by Telework |
| Telework | Office Management | - | Virtual Society gets it as a further AND | the telecommuting studies of 1973: the office leaves the building |

**Capstone National Wonder.** Central Records Office (`BUILDING_HZ_CAPSTONE_DESK`, at Office Management): the registry of a state or a great firm: every paper numbered, filed and found again.

**World Wonders.**

- Somerset House (1776; Document Copying): the first great purpose-built block of public offices: Navy Board, Stamp Office, Tax Office. [new in this plan]
- Larkin Administration Building (1906; Vertical Filing): Wright's office of 1,800 clerks under one roof-lit court: built-in files, air conditioning. [theme anchor (research\theme_candidates_r14.tsv)]

**Ordinary buildings.**

1. Scrivener's Office - Document Copying - high desks, fair copies and ledgers: +gold, +trade - obsoletes into Clerical Office
2. Copying Room - Document Copying - every letter pressed into the copy book: -maintenance, less fraud - obsoletes into Duplicating Room
3. Stationer's Shop - Document Copying - paper, ink, ruled books: +gold, +commerce
4. Clerical Office - Vertical Filing - rows of desks and typewriters: +gold %, +commerce - upgrades from Scrivener's Office
5. Filing Registry - Vertical Filing - cabinets and card indexes: -maintenance, +research - obsoletes into Records Centre
6. Duplicating Room - Vertical Filing - stencil and carbon: cheaper administration buildings - upgrades from Copying Room
7. Stenographers' Bureau - Office Management - dictation in, clean copy out: +commerce, +happiness (work for women)
8. Office Tower - Office Management - the managed open floor: +gold %, +commerce %; needs power - upgrades from Clerical Office
9. Records Centre - Office Management - retention schedules and microfilm: -maintenance % - upgrades from Filing Registry
10. Telework Hub - Telework - desks by the hour near home: +commerce, -traffic unhealthiness

### JN  the Field Note

The study of peoples: the collection, the long stay in the village, the comparative file, and the return of what was taken.

**Technologies (4).** Ethnography (Industrial, column 89 row 1; live 86) > Participant Observation (Atomic, column 106 row 3; live 102) > Cultural Repatriation (Atomic, column 125 row 5; live 119+2) > Cross-Cultural Survey (Atomic, column 125 row 13; live 119+2)

| technology | arrow from | further ANDs | who will require it | why |
|---|---|---|---|---|
| Ethnography | Criminology | Folklore Studies | Psychology: its arrow from Criminology now runs through it | the description of peoples (ethnological societies, 1839-43); Wundt's psychology of peoples builds on it |
| Participant Observation | Dada | - | Surrealism: its arrow from Dada now runs through it; Cross-Cultural Survey (round 14) requires it | fieldwork by living among people (Malinowski, 1915-18); the Paris surrealists and ethnographers shared a journal and a museum |
| Cultural Repatriation | Monument Protection | Minority Rights | Digitization gets it as a further AND | the return of collections and remains (first laws 1989-90): research with consent, copies in place of trophies |
| Cross-Cultural Survey | Information Retrieval | Participant Observation | Computational Sociology gets it as a further AND; Election Observation (round 14) requires it | the Human Relations Area Files (Yale, 1949): cultures indexed, coded and compared |

**Capstone National Wonder.** Institute of Ethnology (`BUILDING_HZ_CAPSTONE_FIELD_NOTE`, at Cross-Cultural Survey): the research house of the science of peoples (Institut d'Ethnologie, Paris 1925; the Bureau of American Ethnology 1879).

**World Wonders.**

- Pitt Rivers Museum (1884; Ethnography): twenty thousand objects arranged by what they do, not where they come from. [theme anchor (research\theme_candidates_r14.tsv)]
- Musee de l'Homme (1937; Participant Observation): Rivet's museum-laboratory of humankind on the Trocadero. [theme anchor (research\theme_candidates_r14.tsv)]

**Ordinary buildings.**

1. Ethnographic Museum - Ethnography - the peoples of the world in cases: +culture, +research - obsoletes into Museum of World Cultures
2. Ethnological Society - Ethnography - papers, questionnaires, Notes and Queries: +research, +great scientist points
3. Expedition Outfitter - Ethnography - crates, cameras and trade goods: cheaper explorers and expeditions
4. Field Station - Participant Observation - a house in the village for two years: +research, +relations with minor peoples
5. Phonogram Archive - Participant Observation - songs and speech on wax cylinders: +culture, +research
6. Department of Anthropology - Participant Observation - the taught discipline: +research %, +education
7. Area Files Centre - Cross-Cultural Survey - every culture coded on cards: +research %, +diplomacy
8. Ethnographic Film Unit - Cross-Cultural Survey - daily life filmed and kept: +culture, +education
9. Museum of World Cultures - Cultural Repatriation - collections shown with their owners' consent: +culture %, +happiness of minorities - upgrades from Ethnographic Museum
10. Community Heritage Centre - Cultural Repatriation - returned things at home: +culture, +stability in cities of foreign culture

### JU  the Lamp-bearer

Nursing: the trained nurse, the nurse who comes to the door, the ward that never sleeps, the care of the dying, the machine that helps to lift.

**Technologies (4).** Trained Nursing (Industrial, column 99 row 17; live 95+1) > Intensive Care (Atomic, column 124 row 11; live 119+1) > Palliative Care (Atomic, column 125 row 11; live 119+2) > Care Robotics (Nanotech, column 149 row 19; live 142)

| technology | arrow from | further ANDs | who will require it | why |
|---|---|---|---|---|
| Trained Nursing | Child Protection | - | Modern Health Care gets it as a further AND | Kaiserswerth (1836), the Nightingale school (1860), district nursing (Liverpool, 1859) |
| Intensive Care | Saturation Diving | Blood Banking | Trauma Systems (round 14) requires it; Palliative Care (round 14) requires it | the Copenhagen polio epidemic (1952) and the first intensive care unit (Ibsen, 1953); required by Palliative Care |
| Palliative Care | Intensive Care | Bioethics | Gerontology (installed pack technology) gets it as a further AND; Care Robotics (round 14) requires it | St Christopher's Hospice (Saunders, 1967): care when cure is over |
| Care Robotics | Gene Jurisprudence | Palliative Care; Automated Robotics | Rapid Recuperation: its arrow from Gene Jurisprudence now runs through it | lifting, fetching and rehabilitation machines for the old and the sick (research since the 2000s) |

**Capstone National Wonder.** College of Nursing (`BUILDING_HZ_CAPSTONE_LAMP_BEARER`, at Intensive Care): the body that trains, examines and registers the profession (the Royal College of Nursing 1916, state registration 1919).

**World Wonders.**

- Scutari Barrack Hospital (1854; Trained Nursing): where the death rate fell from 42 to 2 in a hundred, and a profession began. [research\wonder_candidates_r14.tsv]
- St Christopher's Hospice (1967; Palliative Care): the first modern hospice: pain control, research and teaching in one house. [new in this plan]

**Ordinary buildings.**

1. Nursing School - Trained Nursing - probationers on the wards: +health, hospitals work better - obsoletes into Faculty of Nursing
2. Deaconess House - Trained Nursing - the motherhouse of nursing sisters: +health, +religion yield
3. Nurses' Home - Trained Nursing - board and lodging by the hospital: +health, cheaper hospitals
4. District Nurses' Station - Trained Nursing - the nurse on her round: +health in a large city, less disease - obsoletes into Community Health Centre
5. School Nurse's Room - Trained Nursing - inspection and first care: +health, +education
6. Intensive Care Ward - Intensive Care - one nurse to one bed: +health, fewer deaths from plague and war
7. Community Health Centre - Intensive Care - clinic, visiting nurses, midwives: +health % - upgrades from District Nurses' Station
8. Faculty of Nursing - Intensive Care - nursing as a degree: +health, +research - upgrades from Nursing School
9. Hospice - Palliative Care - a good death: +happiness, +stability
10. Assisted Living Wing - Care Robotics - lifting and fetching machines beside the nurse: +health, +happiness of the old

### JS  the Signal Box

Keeping trains apart: the block, the interlocked lever frame, the cab signal, the convoy held together by radio.

**Technologies (3).** Block Signalling (Industrial, column 99 row 5; live 95+1) > Automatic Train Control (Atomic, column 115 row 17; live 111) > Virtual Coupling (Nanotech, column 153 row 3; live 146)

| technology | arrow from | further ANDs | who will require it | why |
|---|---|---|---|---|
| Block Signalling | Arc Lighting | Telegraph | Traffic Control (installed pack technology) gets it as a further AND; Automatic Train Control (round 14) requires it | one train in a section, signals interlocked with the points (Saxby, 1856; absolute block, 1870s) |
| Automatic Train Control | Microprocessor | Block Signalling | Robotics: its arrow from Microprocessor now runs through it; High-Speed Rail (installed pack technology) gets it as a further AND | cab signalling and automatic operation (Shinkansen ATC 1964, Victoria line 1968): the first public robot is a train |
| Virtual Coupling | Supersonic Rails | - | Skyroads: its arrow from Supersonic Rails now runs through it | trains that run as radio-linked convoys at relative braking distance (European research, 2010s-20s): the proposal |

**Capstone National Wonder.** Railway Signalling Works (`BUILDING_HZ_CAPSTONE_SIGNAL_BOX`, at Automatic Train Control): the national maker of frames, relays and train control (the works of Saxby and Farmer 1863 and their successors).

**World Wonders.**

- Severn Bridge Junction Signal Box (1903; Block Signalling): Shrewsbury: 180 levers, the largest mechanical box still at work. [new in this plan]
- VAL Metro of Lille (1983; Automatic Train Control): the first metro without drivers: trains a minute apart, run by the track itself. [new in this plan]

**Ordinary buildings.**

1. Signal Box - Block Signalling - levers, bells and the block instrument: +trade on railways, fewer accidents - obsoletes into Power Signal Box
2. Interlocking Tower - Block Signalling - no signal clears against a set of points: +hammer, railways carry more - obsoletes into Relay Interlocking Room
3. Semaphore Gantry - Block Signalling - arms and lamps over the tracks: +commerce
4. Level Crossing Keeper's House - Block Signalling - gates across the road: +health (fewer deaths), small gold cost
5. Signal Works - Block Signalling - frames and instruments built: +hammer, cheaper stations
6. Power Signal Box - Automatic Train Control - a panel for a hundred kilometres: +trade %, -maintenance - upgrades from Signal Box
7. Relay Interlocking Room - Automatic Train Control - logic in racks of relays: +hammer, +commerce - upgrades from Interlocking Tower
8. Train Control Centre - Automatic Train Control - automatic operation of a whole line: +commerce %, faster rail movement
9. Marshalling Yard Tower - Automatic Train Control - the hump and the retarders: +hammer %, +trade
10. Convoy Control Centre - Virtual Coupling - trains coupled by radio: railway capacity doubled, +trade route yield - upgrades from Train Control Centre

### NP  the Blue Helmet

Keeping a peace that others made: the observer on the line, the force between the armies, the rebuilding after, the clearing of the mines.

**Technologies (3).** Peacekeeping (Atomic, column 124 row 7; live 119+1) > Peacebuilding (Atomic, column 125 row 7; live 119+2) > Humanitarian Demining (Atomic, column 126 row 7; live 119+3)

| technology | arrow from | further ANDs | who will require it | why |
|---|---|---|---|---|
| Peacekeeping | Opinion Polling | Human Rights | Peacebuilding (round 14) requires it | truce observers (UNTSO, 1948) and the first armed force between armies (UNEF, 1956); required by Humanitarian Demining and Peacebuilding |
| Peacebuilding | Peacekeeping | - | Humanitarian Demining (round 14) requires it | An Agenda for Peace (1992) and its forerunners (Namibia, 1989): disarmament, courts and schools after the ceasefire; required by Humanitarian Demining |
| Humanitarian Demining | Peacebuilding | Robotics | Military Robotics gets it as a further AND | mine action after 1988 (Afghanistan, Cambodia, Mozambique): clearance to a civilian standard |

**Capstone National Wonder.** Peacekeeping Training Centre (`BUILDING_HZ_CAPSTONE_BLUE_HELMET`, at Peacebuilding): where soldiers learn not to fight (the Pearson Centre 1994, the Kofi Annan Centre 2004).

**World Wonders.**

- UNTSO Observer Mission (1948; Peacekeeping): the first observers, still at their posts. [theme anchor (research\theme_candidates_r14.tsv)]
- UNTAG Namibia Mission (1989; Peacebuilding): eight thousand soldiers, police and election staff who saw a country from war to its first vote in one year. [new in this plan]

**Ordinary buildings.**

1. Truce Observers' Post - Peacekeeping - white vehicles on the armistice line: fewer border incidents, +diplomacy - obsoletes into Monitoring Centre
2. Peacekeepers' Barracks - Peacekeeping - a contingent ready to go: +diplomatic standing, small upkeep
3. Mixed Armistice Commission - Peacekeeping - both sides at one table: war weariness falls faster
4. Buffer Zone Headquarters - Peacekeeping - the line between the armies: +stability in border cities
5. Disarmament Depot - Peacebuilding - weapons handed in and cut up: less crime, less rebellion
6. Transitional Administration Office - Peacebuilding - courts, police and schools restarted: conquered cities settle faster
7. Truth Commission - Peacebuilding - the record of what was done: +stability, +culture
8. Monitoring Centre - Peacebuilding - cameras, sensors and patrols report together: +espionage defence, +diplomacy - upgrades from Truce Observers' Post
9. Demining Centre - Humanitarian Demining - fields returned to the plough: +food, pillaged plots recover
10. Mine Detection Kennel - Humanitarian Demining - dogs and rats that smell explosive: cheaper clearance, +health

### NM  the Mend

Keeping what earlier ages built: the protected monument, the measured record, and the first sites beyond Earth.

**Technologies (3).** Monument Protection (Atomic, column 124 row 5; live 119+1) > Digital Heritage (Information, column 133 row 9; live 126) > Off-World Heritage (Stellar, column 178 row 19; live 171)

| technology | arrow from | further ANDs | who will require it | why |
|---|---|---|---|---|
| Monument Protection | Underwater Habitats | - | Cultural Repatriation (round 14) requires it; Digital Heritage (round 14) requires it | monument law and the charters of Athens (1931) and Venice (1964), the raising of the Vasa (1961); required by Digital Heritage |
| Digital Heritage | Virtual Reality | Monument Protection | 3D Printing: its arrow from Virtual Reality now runs through it | laser scanning and photogrammetry of monuments (1990s): the measured copy, on screen and in the hand |
| Off-World Heritage | Colony Dialects | - | Ancestral Reconstruction (installed pack technology) gets it as a further AND | protection of the first landing sites and tracks (proposals since 2011; heritage clauses of 2020) |

**Capstone National Wonder.** Monuments Commission (`BUILDING_HZ_CAPSTONE_MEND`, at Digital Heritage): the inventory and guardianship of a nation's monuments (Commission des monuments historiques 1837, the Royal Commissions of 1908).

**World Wonders.**

- Skansen (1891; Monument Protection): Hazelius's open-air museum: 150 farmsteads and workshops moved to a hill in Stockholm. [theme anchor (research\theme_candidates_r14.tsv)]
- Warsaw Old Town Reconstruction (1953; Monument Protection): a destroyed city rebuilt from paintings, measured drawings and memory. [theme anchor (research\theme_candidates_r14.tsv)]

**Ordinary buildings.**

1. Monuments Office - Monument Protection - the list and the inspector: +culture from old buildings - obsoletes into Heritage Agency
2. Restoration Workshop - Monument Protection - stone, timber and fresco repaired in kind: +culture, wonders keep their culture when obsolete
3. Open-Air Museum - Monument Protection - farmsteads saved and lived in: +culture, +tourism
4. Antiquities Guard Post - Monument Protection - wardens against looting: less crime, +culture
5. Building Archive - Monument Protection - measured drawings of every monument: +research, cheaper rebuilding after war - obsoletes into Heritage Data Centre
6. Heritage Agency - Digital Heritage - grants, lists and planning power: +culture % - upgrades from Monuments Office
7. Heritage Data Centre - Digital Heritage - point clouds of every monument: +research, +culture - upgrades from Building Archive
8. Replica Gallery - Digital Heritage - exact copies to touch: +culture, +tourism
9. Underwater Heritage Station - Digital Heritage - wrecks surveyed and left in place: +culture in coastal cities
10. Landing Site Reserve - Off-World Heritage - the first tracks under a no-go rule: +culture %, +tourism in space cities

### NX  the Index

Finding what is known: the classified shelf, the card, the inverted file, the linked record.

**Technologies (3).** Decimal Classification (Atomic, column 123 row 13; live 119) > Information Retrieval (Atomic, column 124 row 13; live 119+1) > Linked Data (Information, column 133 row 1; live 126)

| technology | arrow from | further ANDs | who will require it | why |
|---|---|---|---|---|
| Decimal Classification | Laser Machining | - | Information Retrieval (round 14) requires it | Dewey (1876), the Universal Decimal Classification (1905), the card catalogue; required by Information Retrieval (layout arrow) |
| Information Retrieval | Decimal Classification | - | Knowledge Management gets it as a further AND; Cross-Cultural Survey (round 14) requires it; Linked Data (round 14) requires it | Mooers (1950), the Cranfield tests, the inverted index, the citation index (1964) |
| Linked Data | Genetic Biochemistry | Information Retrieval; Hypertext | Bioinformatics: its arrow from Genetic Biochemistry now runs through it | shared identifiers and ontologies (the Gene Ontology, 1998; the semantic web, 2001): databases that answer each other |

**Capstone National Wonder.** National Bibliographic Centre (`BUILDING_HZ_CAPSTONE_INDEX`, at Information Retrieval): the union catalogue of everything a nation has printed (the national bibliographies; shared cataloguing from 1901).

**World Wonders.**

- Index Medicus (1879; Decimal Classification): Billings's monthly index of the world's medical journals, kept up for 125 years. [new in this plan]
- National Union Catalog (1968; Information Retrieval): 754 folio volumes: every book printed before 1956 and the libraries that hold it. [new in this plan]

**Ordinary buildings.**

1. Card Catalogue Hall - Decimal Classification - a drawer for every subject: +research in libraries - obsoletes into Online Catalogue Centre
2. Classified Reading Room - Decimal Classification - open shelves in subject order: +research, +education
3. Bibliographic Institute - Decimal Classification - the universal repertory on cards: +research, +culture - obsoletes into Documentation Centre
4. Library School - Decimal Classification - librarianship as a trained profession: cheaper libraries, +education
5. Abstracting Service - Decimal Classification - every paper in a paragraph: +research % - obsoletes into Citation Index Office
6. Documentation Centre - Information Retrieval - reports found by subject on request: +research, +hammer (industry informed) - upgrades from Bibliographic Institute
7. Citation Index Office - Information Retrieval - follow a paper forward in time: +research %, +great scientist points - upgrades from Abstracting Service
8. Online Catalogue Centre - Information Retrieval - the catalogue on a terminal: +research, -maintenance - upgrades from Card Catalogue Hall
9. Linked Data Registry - Linked Data - one identifier for each thing: +research %, +commerce
10. Knowledge Graph Institute - Linked Data - collections that answer each other: +research, +culture

### JR  the Ambulance

The first hour: stored blood, the trained crew, the trauma centre - and cooling the body to buy time.

**Technologies (4).** Blood Banking (Atomic, column 122 row 5; live 118) > Paramedicine (Atomic, column 124 row 3; live 119+1) > Trauma Systems (Atomic, column 125 row 3; live 119+2) > Emergency Preservation (Transhuman, column 170 row 9; live 163)

| technology | arrow from | further ANDs | who will require it | why |
|---|---|---|---|---|
| Blood Banking | Plastic Surgery | Organ Transplantation | Paramedicine (round 14) requires it; Intensive Care (round 14) requires it | blood groups (1901), citrate (1914), the blood bank (Leningrad 1932, Chicago 1937), plasma fractionation |
| Paramedicine | Welfare State | Blood Banking | Trauma Systems (round 14) requires it | mobile coronary care (Belfast, 1966), trained ambulance crews, air rescue; required by Trauma Systems |
| Trauma Systems | Paramedicine | Intensive Care | Medical Imaging (installed pack technology) gets it as a further AND | the trauma centre, the golden hour, triage by protocol (1966-76) |
| Emergency Preservation | Molecular Scanning | - | Synthetic Torpor (round 14) requires it | emergency preservation and resuscitation: the bleeding patient cooled to 10 C to buy an hour (trials from 2014); required by Synthetic Torpor |

**Capstone National Wonder.** National Blood Service (`BUILDING_HZ_CAPSTONE_AMBULANCE`, at Paramedicine): voluntary donors, typed and stored blood for every hospital (the wartime transfusion services of 1938-46).

**World Wonders.**

- Larrey's Flying Ambulances (1797; Blood Banking): light carriages that fetched the wounded during the battle, friend or foe by need. [theme anchor (research\theme_candidates_r14.tsv)]
- Royal Flying Doctor Service (1928; Paramedicine): a doctor by aeroplane and pedal radio for the Australian outback. [new in this plan]

**Ordinary buildings.**

1. Blood Bank - Blood Banking - typed, citrated, cold: +health, fewer deaths in war - obsoletes into Regional Transfusion Centre
2. Blood Donor Hall - Blood Banking - the mobile session in the town hall: +health, +happiness
3. Plasma Fractionation Plant - Blood Banking - albumin and clotting factors: +health %, +gold
4. Casualty Department - Blood Banking - the hospital door that never shuts: +health - obsoletes into Trauma Centre
5. Ambulance Dispatch Centre - Paramedicine - one number, the nearest crew: +health, less plague spread
6. Paramedic School - Paramedicine - treatment begins at the roadside: +health, units heal faster in the city
7. Air Rescue Base - Paramedicine - the helicopter with a doctor: +health on hills and coast, +happiness
8. Regional Transfusion Centre - Paramedicine - components for a whole province: +health in nearby cities - upgrades from Blood Bank
9. Trauma Centre - Trauma Systems - a surgeon in the house at any hour: +health %, war weariness lower - upgrades from Casualty Department
10. Emergency Preservation Unit - Emergency Preservation - the bleeding patient cooled to buy an hour: +health, fewer losses of great people

### JG  the Vault

What to do with the waste of the atomic age: glass, dismantling, deep rock, burning it short - and keeping watch for a hundred thousand years.

**Technologies (5).** Vitrification (Atomic, column 125 row 19; live 119+2) > Decommissioning (Atomic, column 126 row 19; live 119+3) > Geological Disposal (Transhuman, column 170 row 11; live 163) > Waste Transmutation (Transhuman, column 173 row 3; live 166) > Rolling Stewardship (Stellar, column 179 row 15; live 172)

| technology | arrow from | further ANDs | who will require it | why |
|---|---|---|---|---|
| Vitrification | Single-Cell Protein | Nuclear Power; Technical Ceramics | Decommissioning (round 14) requires it | high-level waste cast into glass (Marcoule, 1978); required by Decommissioning (layout arrow) |
| Decommissioning | Vitrification | - | Renewable Energy gets it as a further AND | reactors taken apart (Shippingport, 1989): the full life of a nuclear plant |
| Geological Disposal | Gossamer Structures | Subterranean Exploration | Waste Transmutation (round 14) requires it | WIPP (1999), Onkalo (2025): waste sealed in rock for 100,000 years; required by Waste Transmutation and Rolling Stewardship (layout arrow) |
| Waste Transmutation | Nuclear Pulse Propulsion | Geological Disposal | Antimatter Production gets it as a further AND; Rolling Stewardship (round 14) requires it | partitioning and transmutation in accelerator-driven systems (a proposal since the 1990s): long-lived waste burnt short |
| Rolling Stewardship | Interplanetary Federalism | Waste Transmutation; Deep-Time Semiotics | Existential Security (installed pack technology) gets it as a further AND | custody handed from generation to generation instead of forgetting (the proposal of the 1990s) |

**Capstone National Wonder.** Waste Management Agency (`BUILDING_HZ_CAPSTONE_VAULT`, at Geological Disposal): the public body that owns the waste and the timetable (SKB 1972, Andra 1979, Nagra 1972, Posiva 1995).

**World Wonders.**

- Onkalo Spent-Fuel Repository (2025; Geological Disposal): copper canisters in 1.9-billion-year-old bedrock, 430 m under Olkiluoto. [research\wonder_candidates_r14.tsv]
- Waste Isolation Pilot Plant (1999; Decommissioning): rooms mined in a salt bed 655 m down, with a marker plan for ten thousand years. [theme anchor (research\theme_candidates_r14.tsv)]

**Ordinary buildings.**

1. Vitrification Plant - Vitrification - waste cast into glass logs: less pollution from nuclear plants
2. Interim Storage Hall - Vitrification - casks in rows for fifty years: nuclear plants safer, small upkeep - obsoletes into Encapsulation Plant
3. Hot Cell Laboratory - Vitrification - work behind a metre of lead glass: +research
4. Cooling Pond Hall - Vitrification - spent fuel under seven metres of water: fewer accidents
5. Decommissioning Works - Decommissioning - reactors cut up by remote tools: land returned, -pollution, +hammer
6. Low-Level Waste Vault - Decommissioning - concrete vaults near the surface: -unhealthiness of industry
7. Underground Rock Laboratory - Geological Disposal - a test mine in the host rock: +research, repositories cheaper
8. Encapsulation Plant - Geological Disposal - fuel welded into copper: -pollution - upgrades from Interim Storage Hall
9. Transmutation Reactor - Waste Transmutation - an accelerator-driven core that burns the long-lived part: +power, -pollution %
10. Stewardship Chapter House - Rolling Stewardship - each generation hands the record to the next: +stability, +culture

### NF  the Long Flight

Medicine for those who leave the ground: the pressure cabin, the centrifuge, the long stay, the long sleep, the hardened cell.

**Technologies (4).** Aviation Medicine (Atomic, column 111 row 9; live 107) > Space Medicine (Atomic, column 112 row 11; live 108) > Synthetic Torpor (Transhuman, column 171 row 11; live 164) > Engineered Radioresistance (Stellar, column 183 row 19; live 176)

| technology | arrow from | further ANDs | who will require it | why |
|---|---|---|---|---|
| Aviation Medicine | Supersonic Flight | Modern Health Care | Modern Warfare: its arrow from Supersonic Flight now runs through it; Space Medicine (round 14) requires it | pressure suits, g-suits, ejection and decompression: the pilot as the limiting part |
| Space Medicine | Satellites | Aviation Medicine | Astronautics: its arrow from Satellites now runs through it | Strughold's department (1949), the animal flights, the Moscow Institute of Biomedical Problems (1963) |
| Synthetic Torpor | Emergency Preservation | - | Generation Ships (installed pack technology) gets it as a further AND; Engineered Radioresistance (round 14) requires it | induced hibernation for long voyages (NASA NIAC torpor habitat study, 2014; ESA, 2019-): a real proposal |
| Engineered Radioresistance | Posthumanism | Synthetic Torpor | Artificial Stars gets it as a further AND | human cells protected by borrowed repair genes (the tardigrade Dsup protein, 2016; proposals of 2018) |

**Capstone National Wonder.** Institute of Aerospace Medicine (`BUILDING_HZ_CAPSTONE_LONG_FLIGHT`, at Space Medicine): the national school of the flight surgeon (the School of Aviation Medicine 1918, the DLR institute, Farnborough).

**World Wonders.**

- Institute of Biomedical Problems (1963; Space Medicine): Moscow: the year-long bed rests, the Mars-500 isolation, every long flight since Salyut. [theme anchor (research\theme_candidates_r14.tsv)]
- Johnsville Centrifuge (1950; Aviation Medicine): a 15-metre arm and 40 g: where the first astronauts and the X-15 pilots were spun. [new in this plan]

**Ordinary buildings.**

1. Altitude Chamber - Aviation Medicine - a steel room pumped down to 12,000 m: air units train better
2. Flight Surgeon's Office - Aviation Medicine - fit to fly: +health, air units recover faster - obsoletes into Flight Medicine Clinic
3. Human Centrifuge - Aviation Medicine - g-tolerance and the anti-g suit: +experience for aircraft
4. Ejection Test Track - Aviation Medicine - rocket sleds and volunteers: fewer pilots lost, +research
5. Flight Medicine Clinic - Space Medicine - selection and care of crews: +health, cheaper crewed spacecraft - upgrades from Flight Surgeon's Office
6. Bed Rest Facility - Space Medicine - ninety days head down: +research, +health
7. Isolation Study Module - Space Medicine - six people behind a hatch for a year: +research, stations more stable
8. Space Radiation Laboratory - Space Medicine - heavy ions on cells and circuits: +research, +health in space cities
9. Torpor Ward - Synthetic Torpor - crews cooled and slowed for the long legs: -food need of ships and outposts, +health
10. Radioresistance Clinic - Engineered Radioresistance - repair genes for those who work in the belts: +health % in space cities

### NH  the Air Harvest

Food without fields: protein from methanol and gas, from hydrogen and air, from electric current, and crops fed in the dark.

**Technologies (4).** Single-Cell Protein (Atomic, column 124 row 19; live 119+1) > Gas Fermentation (Transhuman, column 170 row 19; live 163) > Microbial Electrosynthesis (Transhuman, column 171 row 19; live 164) > Electro-Agriculture (Stellar, column 179 row 19; live 172)

| technology | arrow from | further ANDs | who will require it | why |
|---|---|---|---|---|
| Single-Cell Protein | Family Planning | Molecular Biology | Cellular Agriculture (installed pack technology) gets it as a further AND; Vitrification (round 14) requires it | protein grown on methanol and gas (the Pruteen plant, 1979); mycoprotein; the first food without a field |
| Gas Fermentation | Solid-State Greenhouse | - | Microbial Electrosynthesis (round 14) requires it | hydrogen-oxidising bacteria fed on hydrogen and carbon dioxide (NASA studies, 1960s; pilot plants, 2020s); required by Microbial Electrosynthesis |
| Microbial Electrosynthesis | Gas Fermentation | - | Habitat Aquaculture (installed pack technology) gets it as a further AND; Landfill Mining (round 14) requires it; Electro-Agriculture (round 14) requires it | microbes fed with electrons at a cathode (Nevin and Lovley, 2010): feed and food from current |
| Electro-Agriculture | Atmospheric Freeze-Out | Microbial Electrosynthesis; Interplanetary Power Beaming | Artificial Planets gets it as a further AND | crops fed in the dark on acetate made by electrolysis (proposals of 2022-24): farming without sunlight |

**Capstone National Wonder.** Institute of Microbial Food (`BUILDING_HZ_CAPSTONE_AIR_HARVEST`, at Gas Fermentation): the national pilot plant and strain collection of single-cell protein (the programmes of the 1960s-70s).

**World Wonders.**

- Pruteen Plant (1979; Single-Cell Protein): Billingham: the largest continuous fermenter ever built, 1,500 cubic metres, 50,000 tonnes a year. [theme anchor (research\theme_candidates_r14.tsv)]
- MELiSSA Pilot Plant (2009; Gas Fermentation): Barcelona: five linked compartments that turn a crew's waste back into air, water and food. [new in this plan]

**Ordinary buildings.**

1. Single-Cell Protein Plant - Single-Cell Protein - bacteria on methanol: +food, needs oil or gas - obsoletes into Gas-Fermentation Plant
2. Mycoprotein Works - Single-Cell Protein - a fungus grown in towers: +food, +health
3. Yeast Feed Factory - Single-Cell Protein - fodder yeast from paraffin and molasses: +food for herds
4. Culture Collection - Single-Cell Protein - strains kept alive and catalogued: +research
5. Gas-Fermentation Plant - Gas Fermentation - hydrogen, carbon dioxide and air: +food without farmland - upgrades from Single-Cell Protein Plant
6. Hydrogen Bacteria Farm - Gas Fermentation - protein flour beside the electrolyser: +food, needs power
7. Flue Gas Feed Plant - Gas Fermentation - captured carbon made into feed: +food, -pollution
8. Electrosynthesis Cell Hall - Microbial Electrosynthesis - microbes on cathodes: +food %, +hammer (chemicals)
9. Acetate Plant - Electro-Agriculture - electrolysis to acetate, the feed of dark crops: +food, needs power
10. Dark Farm - Electro-Agriculture - crops grown without sunlight: +food % in space cities and under ice - upgrades from Hydrogen Bacteria Farm

### NL  the Second Life of Things

The city as a mine: metal from scrap, a register of what every building holds, the old dumps dug out.

**Technologies (3).** Urban Mining (Atomic, column 126 row 15; live 119+3) > Material Passports (Transhuman, column 171 row 1; live 164) > Landfill Mining (Transhuman, column 172 row 19; live 165)

| technology | arrow from | further ANDs | who will require it | why |
|---|---|---|---|---|
| Urban Mining | Land Information Systems | - | Rare Earth Processing (installed pack technology) gets it as a further AND | the city as an ore body (Nanjo, 1988): metals from scrap electronics and old buildings |
| Material Passports | Natural Capital Accounts | - | Landfill Mining (round 14) requires it | every building a register of its materials (Buildings as Material Banks, 2015-19); required by Landfill Mining |
| Landfill Mining | Microbial Electrosynthesis | Material Passports | Earth Restoration (installed pack technology) gets it as a further AND | enhanced landfill mining (a European proposal of 2008-): the dumps of the industrial age leached, dug out and closed |

**Capstone National Wonder.** Secondary Materials Exchange (`BUILDING_HZ_CAPSTONE_SECOND_LIFE_OF_THINGS`, at Material Passports): the national market for used materials, by grade and by passport.

**World Wonders.**

- Freshkills Park (2036; Landfill Mining): the largest dump on Earth capped, drained of its gas and made into 890 hectares of park. [new in this plan]
- Tokyo Urban Mine Medals (2019; Urban Mining): five thousand Olympic medals from 79,000 tonnes of donated telephones and small devices. [new in this plan]

**Ordinary buildings.**

1. Scrap Sorting Hall - Urban Mining - magnets, eddy currents, hand picking: +hammer, -pollution - obsoletes into Materials Recovery Works
2. Electronics Dismantling Works - Urban Mining - gold, copper and rare earths from circuit boards: +gold, +hammer
3. Repair Cafe - Urban Mining - volunteers and a soldering iron: +happiness, -maintenance
4. Remanufacturing Plant - Urban Mining - engines and machines rebuilt to as-new: +hammer %
5. Demolition Audit Office - Urban Mining - what is in a building before it comes down: cheaper buildings in old cities - obsoletes into Material Passport Registry
6. Materials Recovery Works - Material Passports - sorted by composition: +hammer %, -pollution - upgrades from Scrap Sorting Hall
7. Material Passport Registry - Material Passports - every beam and pane on record: cheaper buildings, +commerce - upgrades from Demolition Audit Office
8. Component Bank - Material Passports - beams, facades and lifts stored for reuse: +hammer
9. Landfill Mine - Landfill Mining - the old dump excavated: +hammer, +gold, +health when it closes
10. Bioleaching Heap - Landfill Mining - microbes that eat metal out of ash and slag: +hammer, -pollution

### NK  the Clockwork Ark

Building things that last: failure rates designed down, faults foreseen, materials that mend, and machines meant for ten thousand years.

**Technologies (4).** Reliability Engineering (Atomic, column 110 row 19; live 106) > Predictive Maintenance (Information, column 141 row 5; live 134) > Self-Healing Materials (Nanotech, column 153 row 13; live 146) > Deep-Time Engineering (Stellar, column 180 row 1; live 173)

| technology | arrow from | further ANDs | who will require it | why |
|---|---|---|---|---|
| Reliability Engineering | Semiconductors | - | Personal Computers: its arrow from Semiconductors now runs through it; Space Stations gets it as a further AND | the AGREE report (1957): failure rates designed down; machines for homes and for orbit must not need a mechanic |
| Predictive Maintenance | Asteroid Mining | Machine Learning | Jovian Exploration: its arrow from Asteroid Mining now runs through it | condition monitoring and prognostics (1990s-2010s): a probe that must work ten years unattended |
| Self-Healing Materials | Superstrong Alloys | - | Ion Beams: its arrow from Superstrong Alloys now runs through it | microcapsule polymers (2001), self-healing concrete (2006), metals that mend radiation damage |
| Deep-Time Engineering | Nanomorphic Troids | Millennial Institutions | Stellar Husbandry (installed pack technology) gets it as a further AND | machines designed for ten thousand years (the principles of the Clock of the Long Now; fifty-year probe studies): sober extrapolation |

**Capstone National Wonder.** Institute of Reliability (`BUILDING_HZ_CAPSTONE_CLOCKWORK_ARK`, at Self-Healing Materials): the test house where things are run until they fail, and the failure is written down.

**World Wonders.**

- Oxford Electric Bell (1840; Reliability Engineering): two dry piles and a clapper that has rung some ten billion times without attention. [new in this plan]
- Future Library (2014; Predictive Maintenance): a forest near Oslo planted for the paper of a hundred manuscripts to be printed in 2114. [theme anchor (research\theme_candidates_r14.tsv)]

**Ordinary buildings.**

1. Life Test Laboratory - Reliability Engineering - a thousand parts run to failure: +hammer, -maintenance - obsoletes into Prognostics Centre
2. Failure Analysis Laboratory - Reliability Engineering - every broken part explained: +research, fewer accidents
3. Environmental Test Chamber - Reliability Engineering - heat, cold, vibration, vacuum: cheaper spacecraft and aircraft
4. Standards and Derating Office - Reliability Engineering - never run a part at its limit: -maintenance %
5. Prognostics Centre - Predictive Maintenance - the part is changed before it fails: -maintenance %, +hammer - upgrades from Life Test Laboratory
6. Sensor Retrofit Works - Predictive Maintenance - old machines made to report on themselves: +hammer
7. Self-Healing Materials Works - Self-Healing Materials - polymers and concrete that close their own cracks: -maintenance %, buildings resist damage
8. Bridge Hospital - Self-Healing Materials - structures inspected and mended in place: +trade (roads and bridges last)
9. Millennial Workshop - Deep-Time Engineering - slow gears, dissimilar metals, no part that cannot be made by hand: +culture, +hammer
10. Long-Life Foundry - Deep-Time Engineering - components rated in centuries: -maintenance % in space cities - upgrades from Self-Healing Materials Works

### NR  the Reef

Mending the sea: planted corals, oysters and seagrass, corals bred for warmer water, the sea's chemistry restored, a frozen ark on the Moon.

**Technologies (4).** Reef Restoration (Information, column 140 row 7; live 133) > Ocean Alkalinity Enhancement (Transhuman, column 166 row 11; live 159) > Assisted Evolution (Transhuman, column 173 row 15; live 166) > Lunar Biorepository (Stellar, column 181 row 19; live 174)

| technology | arrow from | further ANDs | who will require it | why |
|---|---|---|---|---|
| Reef Restoration | Megacities | - | Marine Architecture: its arrow from Megacities now runs through it | coral gardening (Rinkevich, 1995), reef balls, seagrass and mangrove planting: building with living shorelines |
| Ocean Alkalinity Enhancement | Gaia Ecology | - | Planetary Climate Engineering (installed pack technology) gets it as a further AND | ground silicate and lime added to the sea (Kheshgi, 1995): a real proposal, here carried out |
| Assisted Evolution | Gene Drives | - | Adaptive Radiation gets it as a further AND; Lunar Biorepository (round 14) requires it | selective breeding and conditioning of corals for warmer seas (van Oppen and Gates, 2015) |
| Lunar Biorepository | Perpetual Peace | Assisted Evolution | Jovian Terraforming gets it as a further AND | a passive cryogenic store of living cells in a permanently shadowed lunar crater (the proposal of 2024) |

**Capstone National Wonder.** Marine Restoration Institute (`BUILDING_HZ_CAPSTONE_REEF`, at Assisted Evolution): the national centre of reef and shore restoration (the tropical marine laboratories and their nurseries).

**World Wonders.**

- Harris Creek Oyster Sanctuary (2015; Reef Restoration): Chesapeake Bay: 142 hectares and two billion planted oysters, the largest oyster reef restoration. [new in this plan]
- Virginia Eelgrass Meadows (2001; Reef Restoration): seventy million seeds sown in empty lagoons, now 3,600 hectares of meadow. [new in this plan]

**Ordinary buildings.**

1. Coral Nursery - Reef Restoration - fragments grown on frames and planted out: +food and +commerce from coast and ocean plots - obsoletes into Coral Breeding Station
2. Oyster Hatchery Reef - Reef Restoration - spat on shell: +food, cleaner water (+health)
3. Seagrass Seed Station - Reef Restoration - seed collected and sown: +food from coast, shore protected
4. Mangrove Planting Camp - Reef Restoration - a living sea wall: less storm and flood damage
5. Artificial Reef Yard - Reef Restoration - reef modules cast and sunk: +fishing yield
6. Coral Breeding Station - Assisted Evolution - spawn crossed for heat tolerance: reefs survive warm epochs - upgrades from Coral Nursery
7. Coral Cryobank - Assisted Evolution - sperm and larvae in liquid nitrogen: +research, insurance against bleaching - obsoletes into Lunar Cell Vault
8. Alkalinity Works - Ocean Alkalinity Enhancement - ground lime and olivine spread at sea: -global warming, +food from ocean
9. Ocean Chemistry Fleet Base - Ocean Alkalinity Enhancement - dosing ships and their monitors: -pollution %
10. Lunar Cell Vault - Lunar Biorepository - living cells at 25 kelvin in a shadowed crater, no power needed: +culture, +research - upgrades from Coral Cryobank


## Notes for authors (by reference; nothing is restated here)

- Rules and write folders: `content\r14\AGENT_RULES_R14.md`, `AUTHOR_BRIEF_R14.md`, `DECISIONS_R14.md` (8: staging
  under `content\r14\staging\<code>`; 10: thread wonders win).
- Toolchain, recipes, traps: `content\r11\PRIMER_R11.md` (3 the weave, 4 recipes per kind, 5 naming and text) and
  `content\r14\R14_TOOLS.md` (names, validator, costs; the thread model batch is `HZ\staging\RK`).
- Your rows: `plan\techs_r14.tsv` (thread = your code; write the prerequisites exactly as columns `or` / `and`; the
  `required_by` column is the weave's work, not yours), `plan\thread_buildings_r14.tsv`, your section above.
- Prices: `tools\cost_r14.py` with the `cost_col` of the table. World Wonder strength: `HZ\tools\wonder_rebalance.py`
  (era median). Capstone: `HZ\tools\capstone_plan.py` (1.5 x the unlock investment), form of round 11
  (`PrereqAmountBuildings`, `bForceNoPrereqScaling`).
- Chains: "obsoletes into / upgrades from" in the sheets are inside the thread; where a live building is the natural
  ancestor (Mansio, Artificial Reef, Tide Gauge Station, Sound Archive, Counting House, Cryobank, Landfill), the author
  may chain to it by `HZ\content\r11\PRIMER_R11.md` 4 and says so in the notes.
- The effect phrases are intent, not numbers; a building may change its effect, never its name's truth. Names and dates
  are UNVERIFIED until you have fetched a page; a name that fails goes back to the coordinator, with a replacement.
- Form of a content plan section for your own notes: `content\r12\CONTENT_PLAN_R12.md`.
