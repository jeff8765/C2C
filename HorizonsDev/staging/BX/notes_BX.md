# Batch BX - "Wonders I" (round 9 "Firmament"): 16 World Wonders of the Nanotech era for orbital cities

Generator `_work\gen_bx.py` (one table: names, numbers, texts, art); checker `_work\verify_bx.py` (reads the
generated files). Files: `Modules\Horizons\Horizons_BX_CIV4BuildingInfos.xml`,
`XML\GameText\Modules\Horizons\Horizons_BX_CIV4GameText.xml`, `art_BX.tsv` (icon + splash per wonder).

Last runs (2026-11-15 evening):
* `python _work\verify_bx.py` -> `wonders 16: structures 11, institutions 5; per-citizen commerce on 2` /
  `verify_bx: ERRORS 0  WARNINGS 0`
* `python content\r9\tools_wip\validate_r9.py staging\BX` -> `ERRORS: 0  WARNINGS: 5` (3 x R9-C2 megastructure costs,
  2 x R9-E13 GlobalBuildingExtraCommerces). Both kinds are by review: see below.

## What was made

| name | Type | kind | technology (x / cost col) | cats | cost | effect |
|---|---|---|---|---|---|---|
| The Jubilee of the Hull-Born | BUILDING_HZ_JUBILEE_OF_THE_HULL_BORN | institution | Nanotech Lifestyle (123 / 99) | both | 18630 | culture 50 + 0.5 per citizen, gold 20, +4 happy, Great Artist 2, tourism; city of 21+ |
| The Rescue Accord | BUILDING_HZ_RESCUE_ACCORD | institution | Automated Traffic (124 / 100) | both | 19470 | +3 health +2 happy, +1 health in all cities, 2 Doctors, gold 20 culture 30, less disease and fire |
| Fusion Drive Proving Ground | BUILDING_HZ_FUSION_PROVING_GROUND | structure | Fusion (124 / 100) | both | 19470 | +15 percent military production, production 30, research 30, 2 Engineers, Great Engineer 2; city of 11+ |
| Kondratyuk Station | BUILDING_HZ_KONDRATYUK_STATION | structure | Lunar Colonization (125 / 101) | cislunar | 20310 | +1 trade route, +15 percent trade route yield, gold 50 research 30, production 20 |
| The Mass-Driver Tug | BUILDING_HZ_MASS_DRIVER_TUG | structure | Mass Driver (125 / 101) | both | 20310 | production 40 +10 percent, gold 20, 2 Engineers; every Mass-Driver Catcher Station +5 gold |
| Pirquet Station | BUILDING_HZ_PIRQUET_STATION | structure | Planetary Colonization (126 / 102) | cislunar | 21150 | Cislunar / Deep Space Settlers +15 percent faster, gold 40 research 20, production 20, 2 Merchants |
| Glaser's Powersat | BUILDING_HZ_GLASERS_POWERSAT | structure | Orbital Solar Power (128 / 104) | cislunar | 34155 (mega) | production 40 +10 percent, gold 40, cleaner air; every Powersat Assembly Yard +5 gold |
| The Great Orbital Exposition | BUILDING_HZ_GREAT_ORBITAL_EXPOSITION | institution | Planetary Manufacturing (128 / 104) | both | 22830 | gold 30 + 0.5 per citizen, culture 40, +3 happy, Great Engineer 2, tourism |
| The Conjunction Relays | BUILDING_HZ_CONJUNCTION_RELAYS | structure | Interplanetary Internet (129 / 105) | both | 23850 | gold 40 research 40 espionage 20, +10 percent trade route yield, 1 Merchant |
| The Aragoscope | BUILDING_HZ_ARAGOSCOPE | structure | Amplified Wavelengths (130 / 106) | both | 24870 | research 70 +10 percent, espionage 30, 2 Scientists, Great Scientist 3, +2 sight, education |
| Oberth's Mirror | BUILDING_HZ_OBERTHS_MIRROR | structure | Photon Thermodynamics (130 / 106) | cislunar | 37255 (mega) | +4 happy +2 health here, +1 happy in all cities, gold 30 culture 40, tourism; city of 26+ |
| The L1 Sunshade | BUILDING_HZ_L1_SUNSHADE | structure | Solar Geoengineering (132 / 107) | cislunar | 38755 (mega) | +4 health +2 happy, +1 health in all cities, gold 30 culture 30, much cleaner air; city of 31+ |
| Von Braun's Wheel | BUILDING_HZ_VON_BRAUNS_WHEEL | structure | Orbital Flight (133 / 108) | both | 26910 | research 40 gold 20 culture 20, production 20, +3 happy +3 health, 2 Engineers 1 Scientist |
| The Habitat Prize | BUILDING_HZ_HABITAT_PRIZE | institution | Planetary Economics (133 / 108) | both | 26910 | gold 60 +10 percent, culture 20, +2 happy, Great Merchant 2; city of 31+ |
| The Habitat Compact | BUILDING_HZ_HABITAT_COMPACT | institution | Commons Governance (135 / 109) | both | 27930 | -15 percent maintenance, gold 30 culture 40 espionage 30, +3 happy, Great Statesman 2, less crime; city of 41+ |
| The Deep-Time Beacon | BUILDING_HZ_DEEP_TIME_BEACON | structure | Deep-Time Archives (136 / 109) | both | 27930 | culture 80 +10 percent, +2 happy, tourism |

Counts: 16 World Wonders, all Nanotech; 11 structures, 5 institutions (guide 6.9: two thirds / one third). Every
technology used has `orb_wonders` 0 in TECH_DEPTH_R9; one wonder per technology; columns 123 to 136, at most two per
column. Real proposals or real events anchor 14 texts; extrapolated: the Jubilee and the Fusion Drive Proving Ground
(the Conjunction Relays rest on a real fact, the solar-conjunction blackout, but the structure is extrapolated).

Prerequisites in the city (all live, all no later than the wonder's own technology): Docking Traffic Control (Rescue
Accord), Lunar Transfer Terminal (Kondratyuk), Interplanetary Departure Gate (Pirquet), Powersat Assembly Yard
(Glaser), Spindle Workshops (Exposition), Bundle Relay Station (Relays), Ring Colleges (Aragoscope), Stanford Torus
(von Braun), Resource Rights Registry (Compact), Orbital Memory Vault (Beacon). One-time population gates
(ConstructCondition, never iPrereqPopulation): 10 / 20 / 25 / 30 / 30 / 40, all under the ~52 citizens a habitat
reaches at the end of Nanotech.

Near-Earth-only wonders (MAPCATEGORY_CISLUNAR alone): Kondratyuk Station (lunar orbit), Pirquet Station (Earth
orbit), Glaser's Powersat (geostationary), Oberth's Mirror (Earth orbit), the L1 Sunshade (Earth-Sun L1). Each
carries the vicinity gate `PrereqOrTerrain TERRAIN_CISLUNAR_SPACE` (validator rule R9-M1; the gate tests the city's
workable plots, CvCity::isValidTerrainForBuildings per the memory note c2c-xml-validation-gotchas, and every cislunar
habitat works cislunar space, so in practice the gate never bites).

## Numbers (guide 5: a World Wonder up to four times an ordinary Nanotech building)

Flat commerce at most 100 (cap 160), flat production at most 40 (cap 40: the Tug and the Powersat), happiness +
health at most 6 (cap 16), specialists at most 3 (cap 8), at most one percent modifier per wonder and none above 15
(military production, trade route yield, production, research, gold, culture, settler production; maintenance -15 on
the Compact), great-people points 2-3, property sources 10-30. No food anywhere. Per-citizen commerce on exactly two
wonders, 50 hundredths each: culture on the Jubilee, gold on the Exposition. Global effects are +1 only: health
(Rescue Accord, Sunshade), happiness (Oberth's Mirror). One +1 trade route (Kondratyuk).

Costs: rule_WW at the technology's cost_col, exactly, for 13 wonders. Three megastructures take the largest number
ending in 55 not above 1.5 x rule_WW: Glaser's Powersat (a 5-gigawatt satellite kilometres long: 34155 against
22830), Oberth's Mirror (a mirror 100-300 km across: 37255 against 24870), the L1 Sunshade (trillions of flyers:
38755 against 25890). R9-C2 asks a reviewer to confirm they are megastructures; I believe all three are.

R9-E13 (GlobalBuildingExtraCommerces, "scales with the city, by review"): the Tug gives +5 gold to every Mass-Driver
Catcher Station (FB11, Planetary Extraction) and the Powersat +5 gold to every Powersat Assembly Yard the owner has.
These scale with the NUMBER of such buildings in the empire, not with any city's size; at 20 habitats it is +100 gold
empire-wide, modest for the era. A reviewer may cut it to 3 in the table if the coordinator wants it smaller.

## Choosing the subjects: what was dropped and why

Seeds already in the game (checked in `orbital_buildings_now_r9.tsv` and `names_existing_r9.tsv`): Noordung's Wheel,
Kalpana One, Island One, The Aldrin Cyclers, Bubbleworld, Orbital Ring (Stellar WW: so Birch's ring was dropped), the
L1 Dipole Shield project (DG: Green's Mars shield dropped), The Winter Soletta, Fortnight Mirror Array and Sunlight
Bureau (Ehricke's lunetta / soletta dropped; Oberth's own Earth mirror is not a building anywhere, only mentioned in
texts), Seed Factory and Universal Constructor (TD: the 1980 NASA self-replicating factory dropped), The Overview
Institute.

Round-9 batches that staged a subject first (names search and the validator's cross-batch check):
* BC staged Keepers of the Calendar, Habitat Census Bureau and the Commons Broadcasting Trust: my first plans for a
  common calendar, a census of hulls and an all-hulls broadcast were dropped.
* BY staged Pearson's Lunar Elevator, The Hypertelescope, The Astrochicken Hatchery and The Lost Crews Memorial while I
  was writing; mine (same Types for the first two) were removed and replaced by Kondratyuk Station, The Conjunction
  Relays, Oberth's Mirror and The Habitat Prize. BQ has also staged a BUILDING_HZ_HYPERTELESCOPE: BY and BQ clash with
  each other there, not with BX.
* KEO: BX staged BUILDING_HZ_KEO at 19:54, BQ the same Type at 19:57. I yielded it to BQ and replaced it with The
  Deep-Time Beacon (LAGEOS anchor); BQ meanwhile dropped KEO as well (r9-bq's message). KEO is now in no batch. It
  could return to BX on Deep-Time Archives in place of the Beacon (the old text and sources are above under
  "Sources": Wikipedia "KEO" - conceived 1994 by Jean-Marc Philippe, 50,000 years, 1,800 km, launch never made,
  project closed July 2025, Philippe died 12 November 2008); I kept the Beacon to avoid churn.
* Resolved: BQ's "The Solar Exhibition" (same 1851 anchor as BX's Great Orbital Exposition) was removed by BQ; the
  Exposition stays in BX.
* The Conjunction Relays are near BS's Interplanetary Tracking Network and BL's Interplanetary Network Testbed in
  theme (communication), but neither is about the conjunction blackout; judged distinct.
* "Telescopes belong to BS" (decision 5) is about BS's ordinary buildings and National Wonders; the brief gives the
  first great telescopes to the wonder batches. BX has one: the Aragoscope.

## Sources of every historical claim

* Rescue Agreement: opened for signature 22 April 1968, in force 3 December 1968, obligations as written -
  https://en.wikipedia.org/wiki/Rescue_Agreement
* Kondratyuk: real name Aleksandr Shargei, born 1897 in Poltava, name assumed 1921, notebooks during WWI service,
  1929 book printed at his own cost in Novosibirsk (2,000 copies, 72 pages, much typesetting himself), lunar orbit
  rendezvous later used by Apollo, died 1942 - https://en.wikipedia.org/wiki/Yuri_Kondratyuk and
  https://en.wikipedia.org/wiki/The_Conquest_of_Interplanetary_Spaces (the claim that Houbolt took the idea from him
  is disputed, Linda Hall Library; the text does NOT make it).
* Mass-driver tug: O'Leary, Gaffey, Ross, Salkeld, "Retrieval of Asteroidal Materials", NASA Ames summer study of
  1977 (NASA SP-428, 1979): mass driver exhaust about 8 km/s, test case asteroid 1977 HB, fragment ~100 m, ~10^6 t,
  ~532,000 t delivered to high Earth orbit, mission of 1974 days, conclusion "competitive with ... lunar materials" -
  https://settlement.nss.org/spaceres/IV-2.html . O'Leary (1940-2011) chosen as a NASA scientist-astronaut in August 1967 (group 6),
  resigned April 1968 - https://en.wikipedia.org/wiki/Brian_O%27Leary ,
  https://www.nasa.gov/feature/55-years-ago-nasa-selects-11-scientist-astronauts
* Pirquet: 1880-1966; 1928-29 work in Die Rakete and in Ley's 1928 essay collection; three stations (near-Earth
  observation; ~200-minute orbit as the departure and assembly point; a third on an elliptical orbit between them);
  ships too big to launch whole from the ground - https://en.wikipedia.org/wiki/Guido_von_Pirquet ,
  https://www.nmspacemuseum.org/?p=708 , https://www.lindahall.org/about/news/scientist-of-the-day/guido-von-pirquet/ ,
  https://www.fplib.org/partners/mwade/chrono/19281.htm
* Glaser: Science, 22 November 1968, "Power from the Sun: Its Future"; Arthur D. Little; patent 3,781,647 (1973);
  Apollo 11 retroreflector project manager; died 2014 - https://en.wikipedia.org/wiki/Peter_Glaser . DOE/NASA
  reference system (1978-79): 5 GW, geostationary, 2.45 GHz, 1 km antenna, ~10 km rectenna, baseline two 5-GW
  satellites a year for 30 years - https://en.wikipedia.org/wiki/Space-based_solar_power and the search summary of
  DOE/ER-0023 (https://ntrs.nasa.gov/api/citations/19790013367/downloads/19790013367.pdf).
* Great Exhibition: opened 1 May 1851 in the Crystal Palace, Hyde Park, closed October 1851, about six million visits
  - common knowledge, confirmed by BQ's independently written text (1 May - 15 October 1851, six million visits).
* Conjunction blackout: Mars solar conjunction about every 26 months, about two weeks without commanding - common
  knowledge of NASA mission practice, not re-checked at a source this session.
* Aragoscope: NASA NIAC Phase I 2014, Webster Cash, University of Colorado; disc up to about half a mile, telescope
  tens to hundreds of miles behind; resolution of a lens the size of the disc -
  https://www.nasa.gov/wp-content/uploads/2017/03/2014_phase_i_webster_cash_the_aragoscope.pdf ,
  https://www.colorado.edu/today/2015/01/23/new-space-telescope-concept-could-image-objects-far-higher-resolution-hubble .
  Arago spot 1818: common history of optics (Fresnel's memoir, Arago's observation).
* Oberth's mirror: 1923 Die Rakete zu den Planetenraumen, expanded in Wege zur Raumschiffahrt 1929; 100-300 km;
  lighting, frost protection, warming northern lands, warned of weapon use. Znamya 2: 20 m mirror, spot ~5 km, full
  moon brightness - https://en.wikipedia.org/wiki/Space_mirror_(geoengineering) ; date 4 February 1993 also in the live
  pedia of TECH_HZ_PLANETARY_SUNSHADES.
* L1 sunshade: Roger Angel, PNAS 2006, block 1.8 percent of sunlight, cloud of small flyers at L1, about 25 years, a
  few trillion dollars, electromagnetic launchers, "no substitute for renewable energy"; flyers about two feet
  across, about a gram - https://pmc.ncbi.nlm.nih.gov/articles/PMC1859907 ,
  https://www.sciencedaily.com/releases/2006/11/061104090409.htm ; "trillions" from the 16 trillion of secondary
  sources (Wikipedia "Space sunshade").
* Von Braun wheel: Collier's series "Man Will Conquer Space Soon!" 1952 (first issue 22 March 1952), von Braun, Ley,
  Bonestell; 76 m, three decks, 3 rpm, one third g, crew 80, ~1,730 km; staging point for Mars -
  https://en.wikipedia.org/wiki/Von_Braun_wheel . V-2 and Saturn V: common knowledge.
* Orteig Prize: 25,000 dollars offered 1919 by Raymond Orteig; Lindbergh 20-21 May 1927, about 33.5 hours; several
  men died trying - common knowledge; "rivals spent many times the purse" is the usual account (about 400,000
  dollars in total) and NOT re-checked at a source this session: a reviewer may cut that clause.
* Mayflower Compact: 11 November 1620, 41 men, "civil body politic", "just and equal laws ... for the general good of
  the colony" (paraphrased, no quotation marks); Outer Space Treaty 1967 - common knowledge.
* LAGEOS: launched 4 May 1976; 60 cm, 426 reflectors; ~5,900 km; ~8.4 million years; Sagan's plaque with continents
  268 million years ago, now and 8.4 million years ahead, numbers in binary - https://en.wikipedia.org/wiki/LAGEOS

Living people named in pedia texts (as proposers, which the rules allow): Roger Angel, Webster Cash. No display name
carries a living person's name; the eponyms Kondratyuk, Pirquet, Glaser, Oberth and von Braun are dead.

## Doubts

* The Fusion Drive Proving Ground's +15 percent military production: whether space ships count as military units in
  this mod was not checked in the DLL; if not, the modifier still works for every military unit the city builds.
* Pirquet Station speeds UNIT_ONEILLSETTLER (Transhuman, Deep Space Colonies) as well as the Nanotech Cislunar
  Settler; the reference to a later unit is harmless (validator silent).
* The Jubilee sits on Nanotech Lifestyle (column 123), before the first habitat can have 21 citizens; it simply waits
  until a habitat grows.
* No art defines, no splash movies: art is painted after round 8 closes (decision 9); `art_BX.tsv` holds the 32 rows.

## For a later round

Nothing that needs a technology, event or unit.
