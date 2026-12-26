# Scout page - `trek`, the Trek: colonisation and migration
Scout `r11-scout-state`, 2026-11-28. Rows: `scout\candidates_r11-scout-state.tsv` (domain `trek`, 10 rows).
Cut-off: decision 3 (column 24) - every row is at x33 or later. Sources and tools as on `sword.md`.

## 1. What exists
Colonisation exists twice - European overseas empire (Colonialism, x59) and the settling of space (Lunar /
Planetary Colonization, Deep Space Colonies, Generation Ships) - with nothing about PEOPLE MOVING in between: no
tech name contains migrat(ion of people), settl, refugee, diaspora, homestead, immigr, emigr, exile, frontier or
pioneer.

| era | techs of the domain (column) |
|---|---|
| Prehistoric - Ancient | Nomadism (x1), Outrigger Canoes [r8] (x14), Exploration (x23), Wayfinding [r7] (x23), Seafaring (x31) |
| Classical - Medieval | Geography [r7] (x38), Monsoon Sailing [r7] (x39), Provincial Administration [r8] (x41), Charters (x52) |
| Renaissance | Colonialism (x59), Toleration [r8] (x61), Social Contract (x62) |
| Industrial - Atomic | Screw Propeller, Railroad (x72), Imperialism (x77), International Organizations [r8] (x80), Human Rights [r7] (x93), Minority Rights (x98) |
| Information - Stellar | Space Stations (x101), Lunar Colonization (x125), Planetary Colonization (x126), Spin Gravity [r8] (x129), Civilizational Refuges [r8] (x130), Deep Space Colonies (x138), Abyss Colonization (x142), Closed Ecosystems [r8] (x144), Assisted Migration [r8] (x146; species), Worldship Societies [r8] (x152), Generation Ships [r8] (x154), Embryo Colonization [r8] (x155) |

Content already present: Ellis Island (Steam Power), The Oracle (Divination), civic Asteroid Homesteading
(Asteroid Extraction), the Sol and Habitat assemblies. Searched (names, types, pedia): coloni, migrat, settl,
refugee, asylum, diaspora, homestead, immigr, emigr, exile, frontier, pioneer, passport, Nansen, guest worker,
bracero, indenture, new town, garden city, founder population, analog/isolation.

## 2. Candidates in historical order
1. **Daughter Colonies** (Ancient x33, A) - Seafaring + Trade -> City Planning; Geography. Phoenician Gadir and
   Carthage, Greek apoikiai (Pithekoussai c. 770, Syracuse 733, Massalia c. 600 BC); grids in colonies; Miletus.
2. **Frontier Settlement** (Medieval x49, A) - Feudalism + Vassalage -> Charters. Ostsiedlung and its locators,
   Magdeburg law (Krakow 1257), Castilian cartas pueblas, Chinese tuntian.
3. **Diasporas** (Renaissance x58, A) - Banking + Renaissance Lifestyle -> Toleration; Stock Brokering.
   Sephardim after 1492, New Julfa (1605), Huguenots and the Edict of Potsdam (1685), de la Vega (1688).
4. **Settler Covenants** (Renaissance x60, B) - Colonialism + Parliaments -> Social Contract; Constitution.
   Burgesses (1619), Mayflower Compact (1620), Fundamental Orders (1639), Body of Liberties (1641).
5. **Homesteading** (Industrial x73, C) - Surveying + Railroad -> Agricultural Engineering; Barbed Wire. Land
   Ordinance (1785), Homestead Act (1862), Dominion Lands Act (1872).
6. **Mass Emigration** (Industrial x74, A) - Screw Propeller + Railroad -> Labor Unions; Jazz. 50 million
   Europeans (1815-1914), Ellis Island, the Great Migration (1916-70) that carried jazz north.
7. **New Towns** (Industrial x84, B) - Public Parks + Mass Transit -> New Urbanism. Garden city (1898,
   Letchworth 1903), New Towns Act (1946), immigrant development towns (1950s).
8. **Refugee Protection** (Atomic x88, A) - International Organizations + Humanitarian Law -> Human Rights.
   Nansen passport (1922), UNHCR (1950), Refugee Convention (1951); asylum in the Declaration (1948, art. 14).
9. **Guest Work** (Atomic x91, B) - Industrialism + International Organizations -> Gastronomy; Minority Rights.
   Braceros (1942-64), German recruitment (1955-73), Gulf labour migration.
10. **Founder Populations** (Transhuman x147, B) - Deep Space Colonies + Gene Banks -> Worldship Societies;
    Generation Ships. Minimum viable crews: Smith 2014, Marin and Beluffi 2018, Salotti 2020.
Dropped after a cross-check: **Analog Missions** (Antarctic winter-over, Biosphere 2, Mars-500) - scout
`r11-scout-science` proposes the same Type in its domain `quest`; my row is kept only in
`scout\r11-scout-state\dropped_analog_missions.txt` (its `to`: Deep Space Colonies; Worldship Societies).

## 3. The thread I would pick (8)
**Daughter Colonies - Frontier Settlement - Diasporas - Settler Covenants - Mass Emigration - Refugee Protection -
Guest Work - Founder Populations.** The human story of moving: cities found cities, lords recruit settlers,
exiles keep their networks, settlers write their own laws, millions cross oceans, the world agrees to shelter
refugees, workers are recruited by treaty, and finally the population science of settling other worlds. New
Towns is the best spare (planned cities for newcomers); Homesteading (C) shares its `to` Barbed Wire with the
Saddle's Ranching. **In space:** Founder Populations gives new orbital and moon colonies a Founders' Registry
(+growth for young colonies) and a Founder Ship that settles with extra population; Mass Emigration's Emigrant
Ship idea (move population between own cities) is exactly what a 300-citizen orbital megacity fed from Earth needs.

## 4. Besides buildings
- **Units:** a settler line the tree lacks - Oikistes (founder: city starts with a free building) -> Frontier
  Settler (+population) -> Settler Party (free assembly) -> Emigrant Ship (moves population) -> Aid Convoy -> Founder
  Ship; Guest Worker specialist that leaves unless naturalised.
- **Civics:** Society - Refuge for the Persecuted, Open Borders, Asylum; Economy - Settler Freedoms, Free Land,
  Labour Recruitment, Planned Dispersal; Government - Mother City, Self-Governing Colony.
- **Improvements / buildings:** Military Farm Colony (tuntian), Homestead (grows into a farm town), Overspill
  Estate; Diaspora Quarter (trade routes to foreign cities), Remittance Office (+gold), Refugee Camp.
- **Events / quest:** Second Generation (guest workers stay), "The Crossing" quest (move 20 population by sea).

## 5. Doubts
- **The one that matters: migration history includes forced movement** (the Atlantic slave trade, convict
  transportation, indenture, the dispossession of indigenous nations by homesteading). I left forced migration out
  as technologies; the pedia texts of Homesteading, Mass Emigration and Daughter Colonies must state the cost
  plainly and soberly, museum-label style.
- Daughter Colonies is at x33 - allowed (cut-off 24) but it competes for the late-Ancient columns with the
  Saddle's Pastoral Nomadism (also x33).
- Refugee Protection -> Human Rights and the Crown's Self-Determination -> Human Rights both feed x93; the weave
  should keep one of them as an AND.
- Founder Populations overlaps Worldship Societies' pedia (which already speaks of crews of hundreds or thousands);
  its own subject is the genetic and demographic arithmetic.
