# Batch CH - "the Shadow": intelligence, policing, security (round 8 "Crescendo")

Author `r8-ch`, 2026-11-15. Brief: `content\r8\AUTHOR_BRIEF_R8.md` (family Threads), guide sections 2, 3, 4. Scout page
`content\r8\scout\shadow.md`. Technologies: the seven CH rows of `content\r8\TECH_PLAN_R8.tsv` (round 8).

## Files

| file | what |
|---|---|
| `Modules\Horizons\Horizons_CH_CIV4BuildingInfos.xml` | 15 buildings: 9 ordinary, 4 World Wonders, 2 National Wonders (one is the capstone) |
| `XML\GameText\Modules\Horizons\Horizons_CH_CIV4GameText.xml` | 73 texts: name / pedia / quote / strategy of the 7 technologies, name / pedia / strategy of the 15 buildings |
| `techs_CH.tsv` | advisor, flavours, effects (none), quotation sources of the 7 technologies |
| `art_CH.tsv` | 28 rows: 7 tech icons, 15 building icons, 6 wonder splashes |
| `rehome_CH.tsv` | 5 re-home proposals (below) |
| `gp_names_CH.tsv`, `hints_CH.json` | 12 great-people names, 2 hints |
| `_work\gen_ch.py` | the generator (ONE table; switches `USE_PREPAREDNESS`, `USE_TRADITION`) |
| `_work\verify_ch.py` | the batch checker (reads the generated files) |
| `_work\look.py`, `_work\deps.py` | read-only helpers: print live XML entries / list every entry and Python file that names a Type |

Checks, last run 2026-11-15:
* `python content\r8\tools_wip\validate_r8.py staging\CH` -> `ERRORS: 0   WARNINGS: 0`
* `python staging\CH\_work\verify_ch.py` -> `verify_ch: 15 buildings (NW 2, REG 9, WW 4), 7 technologies, 2 space, 6 Preparedness sources, 2 Warden buildings, 5 re-homes, 0 problems`
* `python content\r8\research\coordinator\names_r8.py --batch CH` -> `batch CH: 0 clash(es)`

## What was made

Costs: the cost table at the plan's `cost_col` (x1 / NW x2 / WW x6): Spycraft col 38, Cryptanalysis 49, Secret Services
70, Modern Policing 70, Signals Intelligence 72, Space Domain Awareness 91, Post-Quantum Cryptography 109.

| Type | name | class | technology | cost | effect (one line) |
|---|---|---|---|---|---|
| `BUILDING_HZ_INFORMERS_OFFICE` | Informers' Office | REG | Spycraft | 261 | -1 gold, +4 espionage, -5 percent maintenance, +3 espionage defence, -5 crime; never obsolete |
| `BUILDING_HZ_ARTHASHASTRA` | The Arthashastra | WW | Spycraft | 1566 | +3 culture (doubles), +4 espionage, every Courthouse +1 gold +1 espionage, Great Spy 2; pop 5 + Informers' Office |
| `BUILDING_HZ_CIPHER_SECRETARIAT` | Cipher Secretariat | REG | Cryptanalysis | 380 | -1 gold, +2 research, +4 espionage, 1 Spy slot, +5 espionage defence; needs Paper and a Courthouse or (round 1's) Cipher Office; never obsolete |
| `BUILDING_HZ_BLACK_CHAMBER` | Black Chamber | NW | Cryptanalysis | 760 | +6 espionage, +5 percent espionage in every city, 2 Spy slots, +10 espionage defence, Great Spy 1; pop 6 + Cipher Secretariat |
| `BUILDING_HZ_SPECIAL_BRANCH_OFFICE` | Special Branch Office | REG | Secret Services | 870 | -3 gold, +6 espionage, +10 espionage defence, +2 XP law-enforcement units, -15 crime; needs Police Station / Precinct / Sheriff's Office |
| `BUILDING_HZ_CAPSTONE_SHADOW` | Secret Service Bureau | NW (capstone) | Secret Services | 1740 | every Informers' Office +2 espionage, every Cipher Secretariat +1 research +2 espionage; +10 espionage, +2 XP spies, +15 espionage defence, Great Spy 2, Preparedness 10, tradition promotion; needs 3 Informers' Offices + 2 Cipher Secretariats |
| `BUILDING_HZ_POLICE_RADIO_ROOM` | Police Radio Room | REG | Modern Policing | 870 | -2 gold, +3 espionage, +15 investigation, -20 crime, 1 Civil Warden slot, Preparedness 5; needs Radios + a police building |
| `BUILDING_HZ_THAMES_MARINE_POLICE_OFFICE` | Thames Marine Police Office | WW | Modern Policing | 5220 | +25 percent trade route yield, +2 culture (doubles), +4 espionage, -30 crime, every Harbor +1 gold, Great Detective 2; coastal, pop 8, a police building |
| `BUILDING_HZ_DIRECTION_FINDING_STATION` | Direction-Finding Station | REG | Signals Intelligence | 950 | -2 gold, +5 espionage, +5 espionage defence, +2 XP ships built here; power + Local Radio Station or Radar Station |
| `BUILDING_HZ_ROOM_40` | Room 40 | WW | Signals Intelligence | 5700 | +4 research, +10 espionage, +25 percent espionage, +10 espionage defence, every Direction-Finding Station +3 espionage, Great Spy 2; pop 8 + DF Station or Intelligence Agency |
| `BUILDING_HZ_SPACE_SURVEILLANCE_RADAR` | Space Surveillance Radar | REG | Space Domain Awareness | 2205 | +4 research, +4 espionage, +5 espionage defence, Preparedness 2; power + Radar Station |
| `BUILDING_HZ_HABITAT_APPROACH_WATCH` | Habitat Approach Watch | REG (space) | Space Domain Awareness | 2205 | +4 espionage, +10 defence, +8 espionage defence, Preparedness 2 |
| `BUILDING_HZ_SPACE_FENCE` | Space Fence | WW | Space Domain Awareness | 13230 | +12 research, +12 espionage, every Space Surveillance Radar +2 research +2 espionage, every Habitat Approach Watch +3 espionage, every Orbital Debris Sentinel Net +2 research, Great Scientist 2; pop 12, power, Space Surveillance Radar |
| `BUILDING_HZ_SECURITY_OPERATIONS_CENTER` | Security Operations Center | REG | Post-Quantum Cryptography | 4655 | -5 gold, +8 espionage, +15 espionage defence, -20 crime, 1 Civil Warden slot, Preparedness 5; power + Computer Security Office |
| `BUILDING_HZ_QUANTUM_SAFE_CONTROL_NETWORK` | Quantum-Safe Control Network | REG (space) | Post-Quantum Cryptography | 4655 | +5 percent production, +10 espionage defence, -10 crime, Preparedness 5 |

Quotas (guide 4.1, T = 7): ordinary round(9.1) = 9, every technology has one; World Wonders round(4.2) = 4; National
Wonders: the capstone plus the Black Chamber (the famous institution that is not a World Wonder: every state of note
had one). Units: none (see Decisions). Space (guide 4.4, the thread reaches Nanotech): two space buildings, the seven
space categories as round 7's space buildings list them, `iHurryCostModifier` 10000, `iConquestProb` 66, cost by the
table (R8-B13).

Calibration (read live, `_work\look.py`): Spy Hideout 200 (1 spy slot, +1 XP spies), Courthouse 225 (-10 percent
maintenance, 3 slots, -10 crime), Town Patrol 234, Spymaster's Office 368 (+10 espionage), Guardhouse 368, Police
Station 800 (+15 espionage, -40 crime, 4 Investigators), Sheriff's Office 630, Intelligence Agency 990 (-25 gold, +8
espionage, 2 Spy slots), Security Bureau 830, Radar Station 1180, Security Center 2105, Computer Security Office 2005;
NWs Spy Training Facility 850, Police Academy 1600, Homeland Security Agency 1980 (+15 percent espionage in every city);
WWs Spartan Scytale 1350, Bletchley Park 6780, Chain Home 7080, SOSUS 6780. Every CH number sits at or below these.

## The hooks of guide 3

* **Capstone** `BUILDING_HZ_CAPSTONE_SHADOW` "Secret Service Bureau" on Secret Services (x80; the thread runs x41-x135, so
  it sits 41 percent along - the middle part; the third of seven by column). Never obsolete, no replacement,
  `bNeverCapture`. `PrereqAmountBuildings`: 3 Informers' Offices + 2 Cipher Secretariats (both never obsolete, both on
  earlier technologies, so the capstone is buildable at once in any later era) - and it strengthens exactly those two
  everywhere (`GlobalBuildingExtraCommerces`). Counts scale with map size (no `bForceNoPrereqScaling`, as round 7's
  capstones). Tradition block exactly as `staging\NT\capstone_tag_NT.md`, behind `USE_TRADITION`, immediately before
  `<MapCategoryTypes>`.
* **Civil Warden** (`SPECIALIST_HZ_WARDEN`): one slot each on the Police Radio Room and the Security Operations Center
  (public safety: the dispatch room and the cyber-incident room). Not behind a switch (the YS brief has none).
* **Preparedness** (behind `USE_PREPAREDNESS = True`, the block of `staging\YP\preparedness_block.md` section 1, one
  `PropertyManipulators` block per building, no object type): Police Radio Room 5 (medium: emergency response is its
  main purpose), Security Operations Center 5, Quantum-Safe Control Network 5 (space), Space Surveillance Radar 2 (side
  effect: warning of re-entering debris), Habitat Approach Watch 2 (space), Secret Service Bureau 10 (large, reserved by
  YP for the capstones of the five threads). Six sources, one large; two in space (YP asked Bell / Wall / Cloud / Home
  for space sources; CH gives two anyway).
* **Destiny (Filters):** the Shadow buildings a Filter trial may name: Space Surveillance Radar / Space Fence (the
  Kessler cascade), Security Operations Center / Quantum-Safe Control Network (the cryptographic break, a machine that
  will not be switched off), Police Radio Room (any crisis in a city).
* **Batch YE's missions** sit on all seven CH technologies (`staging\YE\notes_YE.md`); nothing in CH depends on them.
  Batch MD's Cyber Operative / Deep-Cover Officer need `BUILDING_INTELLIGENCE_AGENCY` (PrereqAndBuildings) - the re-home
  below makes that building earlier, never later. Batch MC's Detective Squad needs a Police Station / Precinct (unchanged).

## Technologies (`techs_CH.tsv`)

No direct effects (the whitelist has nothing that is the plain meaning of these technologies). Flavours in the range of
the live neighbours (Criminology: espionage 8; Cryptography: military 3, science 3; Satellites: science 8);
`FLAVOR_MILITARY` 3 or below everywhere.

| technology | advisor | flavours | quotation | source |
|---|---|---|---|---|
| Spycraft | MILITARY | espionage 7, military 3, gold 2 | "Thus, what enables the wise sovereign and the good general to strike and conquer, and achieve things beyond the reach of ordinary men, is foreknowledge." - Sun Tzu | The Art of War XIII.4, trans. Lionel Giles (1910), Project Gutenberg ebook 132 (verse text read there) |
| Cryptanalysis | SCIENCE | espionage 6, science 4 | "Yet it may be roundly asserted that human ingenuity cannot concoct a cipher which human ingenuity cannot resolve." - Edgar Allan Poe | "A Few Words on Secret Writing", Graham's Magazine, July 1841, pp. 33-38; text at eapoe.org/WORKS/essays/fwsw0741.htm (read there) |
| Modern Policing | MILITARY | espionage 6, growth 3, gold 2 | "The primary object of an efficient police is the prevention of crime: the next that of detection and punishment of offenders if crime is committed." - Richard Mayne | Mayne's "Primary Objects", 1829, printed in Police Orders (The Peel Web, historyhome.co.uk/peel/laworder/9points.htm). NOT the "Peelian principles", which are a later attribution |
| Secret Services | MILITARY | espionage 8, military 3 | "For upon Secrecy, Success depends in Most Enterprizes of the kind, and for want of it, they are generally defeated..." - George Washington | Washington to Col. Elias Dayton, 26 July 1777 (Founders Online 03-10-02-0415); wording as reproduced by the CIA, "Intelligence in the War of Independence" (cia.gov, read there) |
| Signals Intelligence | MILITARY | espionage 7, science 3, military 3 | "We intend to begin on the first of February unrestricted submarine warfare." - Arthur Zimmermann, as decoded in Room 40 | the decoded Zimmermann telegram, National Archives Milestone Documents (RG 59, 862.20212/69) |
| Space Domain Awareness | SCIENCE | science 6, espionage 4, military 2 | "Satellite collisions would produce orbiting fragments, each of which would increase the probability of further collisions..." - Kessler and Cour-Palais | abstract of "Collision frequency of artificial satellites: The creation of a debris belt", JGR 83 (A6), 1 June 1978 (NASA NTRS 19780057167; EarthRef ERR 26534, read there) |
| Post-Quantum Cryptography | SCIENCE | science 6, espionage 5 | "This paper considers factoring integers and finding discrete logarithms... Efficient randomized algorithms are given for these two problems on a hypothetical quantum computer." - Peter Shor | abstract of arXiv quant-ph/9508027 (expanded version of the FOCS paper, Santa Fe, November 1994), read there |

Every pedia names the live technologies the row grows from and leads to (the checker tests it): Spycraft - Siege
Warfare, Monarchy, Civil Service; Cryptanalysis - Algebra, Cryptography (Resident Embassies, a CD technology, named
too); Modern Policing - Radio, Industrial Lifestyle, Forensics; Secret Services - Foreign Policy, Guerrilla Warfare;
Signals Intelligence - Radio, Atomic Lifestyle, Decryption Machines; Space Domain Awareness - Missile Defense (CR),
Satellite Navigation, Commercial Spaceflight; Post-Quantum Cryptography - Advanced Computers, Cybersocial Integration,
Binary Legislation. The PQC pedia says plainly that the first standards date from 2024 (the scout's doubt).

Living persons quoted: Peter Shor and Donald Kessler are public scientists quoted from their published papers (rule 10
forbids living PRIVATE persons only). No living person is named as an item. The Morris worm's author is not named.

## Re-homes (`rehome_CH.tsv`)

**Tool problem (told to `main`):** `python tools\rehome_check.py <Type> TECH_HZ_SPYCRAFT` (and every other CH
technology) answers "TECH_HZ_... is not a technology of the game or of the round-7 plan / VERDICT: cannot be answered":
the tool only knows the round-7 plan. So every verdict below was made BY HAND: `_work\deps.py` lists every live and
staged XML entry (buildings, units, techs, civics, events, traits) and every `Assets\Python` file that names the Type,
with the tech columns of those dependants (frozen `content\r7\cost_columns.tsv`, plan `cost_col` for round 8). Please
re-run the tool on `rehome_CH.tsv` once it knows round 8.

| Type | from | to | columns | verdict (by hand) |
|---|---|---|---|---|
| Spy Hideout | Monarchy | Spycraft | 31 -> 38 | SAFE-LATER: only dependant Spy Safe House (PrereqInCityBuildings, Political Philosophy 52); traits name it for production only; no Python |
| Spymaster's Office | Parliaments | Spycraft | 48 -> 38 | SAFE-EARLIER: no dependants but traits; no Python; still waits for its King's Council (Parliaments 48) and Monarchy / Feudal civic |
| Intelligence Agency | Encryption Machines | Secret Services | 73 -> 70 | SAFE-EARLIER: dependants Cryptology Center 74, Digital Embassy 87, Signals Intelligence Receivers 89/90, AI Surveillance 105, Special Agent (unit) 75, MD's Cyber Operative 89 / Deep-Cover Officer 101, event Defecting Agent, civics, traits; no Python |
| Security Bureau | Psychology | Secret Services | 69 -> 70 | SAFE-LATER within one column: dependant Homeland Security Agency (3 needed, Fascism 73); civics, traits; no Python |
| Orbital Debris Sentinel Net (`BUILDING_FB8_DEBRIS_SENTINEL`) | Smart Dust | Space Domain Awareness | 113 -> 91 | SAFE-EARLIER: cislunar only (waits for a cislunar city anyway); named only by batch VB's `CIVIC_HZ_DEBRIS_MITIGATION` (production modifier); no Python. A FutureBuildings-module building (the pack's July work), not a Horizons round 1-7 one |

Considered and NOT proposed: Police Station (Criminology 68 -> Modern Policing 70 would strand about 40 dependants:
Detective Agency, Police Academy, 221B Baker Street, Alcatraz, City Morgue, a dozen police units ...); Police Academy
(would strand Ordinance - Neighborhood Watch, Criminology 68, which needs it in the city: RISKY); Signals Intelligence
Receivers (its AND technology Cyberwarfare and its building gates keep it at column 89-90 whatever its PrereqTech, so a
move would only move the icon); Spy Training Facility (52 -> 70, a large step later for the AI's spy training);
Homeland Security Agency (a civic-flavoured NW on Fascism); Bletchley Park (round 1, sits rightly on Early Computing);
the Cipher Office (round 1, sits rightly on Cryptography - the Cipher Secretariat builds beside it). New CH buildings do
not repeat a re-homed subject (Special Branch Office = political police, not the security service; the Habitat
Approach Watch identifies approaching craft, the Sentinel Net watches debris and FB6's Docking Traffic Control runs
docking logistics).

## Decisions

* **Capstone name and place.** "Secret Service Bureau" (1909) is the founding institution of the modern paired
  services; the brief's "institute of the craft" for intelligence. On Secret Services rather than a later technology
  so that its two never-obsolete prerequisites (Spycraft and Cryptanalysis buildings) make sense as "what earlier ages
  did by hand"; 41 percent along the thread's columns.
* **No units.** MC (Detective Squad) and MD (Cyber Operative, Deep-Cover Officer, Drone Patrol, the Spy -> Intelligencer
  edge) cover the thread's unit gaps; no CH technology brings a unit the mod lacks after those batches.
* **Space buildings** are the cheap table price (2205 / 4655) because R8-B13 binds round-8 space buildings to the table;
  their effects are modest to match.
* **Effects choice:** espionage, espionage defence, crime, maintenance (the Arthashastra's watch over officials), trade
  routes (river police), domain XP (direction finding against submarines), global building commerce on Courthouses /
  Harbors / own buildings, Great Spy / Detective / Scientist points - varied across the batch.

## Doubts

* `UNIT_GREAT_DETECTIVE` as a building's `GreatPeopleUnitType` (Thames Marine Police Office): the validator accepts it
  and the round-7 guide lists it as a live great person; I did not trace whether the AI values Detective points.
* `bWater` as the coastal gate of the Thames office: copied from round 7's Harbor Time Ball (TK), not re-read in the DLL.
* The Space Fence's `GlobalBuildingExtraCommerces` names `BUILDING_FB8_DEBRIS_SENTINEL` (FutureBuildings module): fine
  while that module is installed (it is).
* Bertillon: the plan's tech note says 1882 (the trial and his photographic post); the Modern Policing pedia says
  1883, the year the Prefecture adopted his system (first identification 16 February 1883, fr.wikipedia).
* Special Branch rename: 1886 (en.wikipedia, Special Branch (Metropolitan Police)); one slide deck says 1887.

## Sources (pedias and names; all read 2026-11-14/15 unless "memory")

Web search was refused after the session's shared budget ran out; from then on facts were checked by fetching the
reference pages named (en.wikipedia unless said otherwise). Facts that could not be confirmed were removed from the
texts (the Persian "King's Eye", the Committee of Imperial Defence subcommittee, Cumming's rank, Special Branch's
royal protection and arrests for MI5, the Arthashastra's list of five spy "institutes").

* Kadesh (two Shasu, Aleppo, two Hittite prisoners, c. May 1274 BC): Battle_of_Kadesh.
* Art of War XIII (five classes of spies, verse 4 foreknowledge): Gutenberg ebook 132.
* Arthashastra (Kautilya / Vishnugupta, 15 books, Olivelle layers 150 BCE - 300 CE, Shamasastry 1905 / 1909 / 1915;
  agents as ascetics, hermits, mendicants, cooks, merchants, doctors, astrologers, householders, women among them,
  coded language, testing the integrity of officials, watching hostile kingdoms): Arthashastra (both halves read).
* Frumentarii (grain and couriers, informers under Hadrian, Castra Peregrina on the Caelian, abolished after
  complaints of false arrests, replaced by the agentes in rebus): Frumentarii.
* al-Kindi (c. 801-873, Baghdad, House of Wisdom, the Risala on deciphering): Al-Kindi; Simonetta 1474:
  Frequency_analysis; Ibn ad-Durayhim (1312 - 1359/62, cipher book using al-Kindi's statistics): Ibn_al-Durayhim;
  Soro (Council of Ten 1506, died 1544, Clement VII sent him ciphers to test): Giovanni_Soro.
* Black chambers (French practice under Louis XIII / XIV, office under Louis XV; Vienna at seven, three hours; Britain's
  power to open letters): Cabinet_noir; British decipherers 1716-1844 and the mid-19th-century closures: search
  results (History Today, Encyclopedia.com); US "Black Chamber" in New York 1919-1929 (Yardley): Cipher_Bureau_(United_States).
* Police: La Reynie, first lieutenant general of police, March 1667: Gabriel_Nicolas_de_la_Reynie; Glasgow Police Act
  30 June 1800: City_of_Glasgow_Police; New York Municipal Police 1845: New_York_City_Police_Department; Bertillon's
  system adopted 1883: fr.wikipedia Alphonse_Bertillon; Met 1829 and Mayne's Primary Objects: historyhome.co.uk;
  Detroit 7 April 1928 and Bayonne 1933: IEEE milestones (ethw.org, search results); 999 on 30 June 1937 after the
  Wimpole Street fire: search results (999_(emergency_telephone_number)).
* Thames police (2 July 1798, Harriott and Colquhoun, West India merchants, 500,000 pounds a year lost, 122,000 saved,
  1800 Act, 1839 Thames Division, Wapping High Street): Thames_River_Police.
* Special Branch (March 1883 Special Irish Branch after Fenian bombings: Fenian_dynamite_campaign via search; renamed
  1886, non-royal VIP protection, ports, foreign subversion, trade unions, contact with MI5, merged into SO15 on 2
  October 2006): Special_Branch_(Metropolitan_Police); special branches across the Empire (e.g. Hong Kong): search.
* Secret Service Bureau (1 October 1909, joint initiative of Admiralty and War Office, Cumming's green C, MI6 name):
  Secret_Service_Bureau, Secret_Intelligence_Service; Kell (1873-1942) head of the army / home section: Vernon_Kell,
  MI5; "twenty-one spies, or suspected spies" (McKenna to the Commons, August 1914): MI5. Evidenzbureau 1850:
  Evidenzbureau; Deuxieme Bureau 8 June 1871: Deuxieme_Bureau; Okhrana 1881 and its Paris bureau: Okhrana; SOE 22
  July 1940: YE's notes; OSS 13 June 1942, arming resistance in Europe and Asia: Office_of_Strategic_Services.
* Room 40 (October / 6 November 1914, Ewing, Old Building, Magdeburg 26 August 1914, HVB, VB, DF stations 1915,
  Dogger Bank, Jutland, de Grey and Montgomery, GC&CS 1919): en.wikipedia.org/wiki/Room_40.
* Direction finding (Bellini-Tosi 1907, CRT, huff-duff, 24 percent of U-boats sunk): en.wikipedia.org/wiki/
  High-frequency_direction_finding; Lowestoft, York, Flamborough Head: the Room 40 article.
* Enigma (Rejewski joined 1 September 1932, wiring by December 1932, six bombas by November 1938):
  Marian_Rejewski; first British bombe "Victory" installed 18 March 1940, from Turing's design after the bomba: Bombe.
* AN/FPS-85 (begun October 1962, fire 5 January 1965, operational 1969, first large phased array, 200 objects,
  basketball at 22,000 nmi): en.wikipedia.org/wiki/AN/FPS-85.
* Space Fence (NRL 1958-1964, 216.98 MHz fence across the southern US, Dahlgren, 1961, Air Force 2004, closed 2013;
  S-band Kwajalein, operational 28 March 2020): en.wikipedia.org/wiki/Space_Fence and search results (globalsecurity,
  spacenews, fas.org).
* Space Track 1957, catalogue size: en.wikipedia.org/wiki/United_States_Space_Surveillance_Network; Iridium 33 /
  Kosmos 2251 (10 February 2009, 789 km, 11.7 km/s, 1,668 + 628 catalogued pieces): en.wikipedia.org/wiki/
  2009_satellite_collision.
* CERT after the Morris worm (3 November 1988, Carnegie Mellon) and CSIRTs growing into security operations centers:
  en.wikipedia.org/wiki/Computer_emergency_response_team.
* NIST PQC (2016 call, 82 algorithms from 25 countries, standards 13 August 2024): nist.gov news release of
  2024-08-13 (read there).
* Great-people dates (gp_names_CH.tsv): read for La Reynie, Soro, Cumming, Kell, Rejewski, Ibn ad-Durayhim (pages
  above); Simonetta (1410-1480), Phelippes (about 1556-1625), Rossignol (1600-1682), de Grey (1886-1951), Colquhoun
  (1745-1820), Mayne (1796-1868) from memory - notes only, not shown in the game. Every name checked against the
  game's great-person names (`names_existing_r8.tsv`; the checker does it) and the staged batches' tables.
* AN/FPS-85 "thousands of small antennas" (memory: about five thousand transmit elements); Morris worm "thousands of
  computers" (memory: about six thousand).

## Open / for the coordinator

* `rehome_check.py` cannot judge round-8 technologies (see Re-homes) - five hand verdicts wait for the tool.
* Game tests wanted with the install: the capstone's tradition reaches a spy trained in its city; the Preparedness
  sources show in the city screen; a space city can build the two space buildings.
