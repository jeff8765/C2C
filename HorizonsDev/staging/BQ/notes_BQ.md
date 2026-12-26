# Batch BQ "Wonders III" (round 9 "Firmament") - notes

21 World Wonders of the Stellar era for orbital cities (ROUND9_GUIDE 6.9). Everything is written by
`_work\gen_bq.py` (one table); `_work\verify_bq.py` checks the batch's own rules on the generated files;
`_work\table_bq.md` is the generated table. Status 2026-11-15: validator `ERRORS: 0`, checker `0 errors`.

## What was made

14 things a habitat builds, 7 institutions (two thirds / one third). One wonder per technology; 15 Stellar cost
columns used (123-135; 136 has no technology, 137 is Kardashev Ascension and its victory - left alone).

| Type | name | kind | technology (cost col) | cost | effect |
|---|---|---|---|---|---|
| BUILDING_HZ_FIFTEEN_HOUR_WEEK | The Fifteen-Hour Week | inst | Galactic Lifestyle (123) | 48630 | +6 happy, +2 health, +60 culture, +0.5 culture per citizen, +20 tourism |
| BUILDING_HZ_SNOW_LINE_AQUEDUCT | The Snow Line Aqueduct | build | Volatile Import (124) | 50430 | +5 health, +2 happy, +1 health every city, +30 prod, +80 gold, +20 culture, -30 disease |
| BUILDING_HZ_CHAMBER_OF_HULLS | The Chamber of Hulls | inst | Weighted Representation (124) | 50430 | +3 happy, +1 happy every city, +60 gold, +80 culture, 3 Great Statesman |
| BUILDING_HZ_EARTH_SHEPHERDS | The Earth Shepherds | build | Earth Restoration (125) | 65655 (1.25x) | +2 health and +1 happy every city, +30 prod, +40 research, +120 culture; needs Habitat Constellation |
| BUILDING_HZ_POLAR_STATITE | The Polar Statite | build | Statites (125) | 52530 | +40 gold, +60 research, +80 espionage, +15 percent espionage; CISLUNAR alone, gate cislunar space / orbit |
| BUILDING_HZ_ASILOMAR_COMPACT | The Asilomar Compact | inst | Replicator Safeguards (125) | 52530 | +3 health, +20 prod, +100 research, +60 espionage, +5 percent research, -20 crime; needs Replicator Containment Facility |
| BUILDING_HZ_ATOMIC_LIBRARY | The Atomic Library | build | Atomic Scale Engineering (126) | 54630 | +120 research, +80 culture, +20 esp, +10 percent culture, +40 education, 2 Great Scientist |
| BUILDING_HZ_LAST_MINE | The Last Mine | inst | Closed Economies (126) | 54630 | -10 percent maintenance, +30 prod, +120 gold, +40 culture |
| BUILDING_HZ_SOLAR_POSTAL_UNION | The Solar Postal Union | inst | Interplanetary Federalism (127) | 56730 | +1 trade route, +2 happy, +100 gold, +40 research, +20 esp |
| BUILDING_HZ_CAPITAL_HULL | The Capital Hull | build | Colony Governance (127) | 56730 | +3 happy, -15 percent maintenance, +80 gold, +60 culture, +40 esp, 3 Great Statesman; more than 150 citizens |
| BUILDING_HZ_GREAT_WHIPPLE_SHIELD | The Great Whipple Shield | build | Nanomorphic Troids (128) | 58830 | +4 health, +2 happy, +40 prod, +5 percent prod, +60 research, +40 culture, -20 disease |
| BUILDING_HZ_THOUSAND_YEAR_ENDOWMENT | The Thousand-Year Endowment | inst | Millennial Institutions (128) | 58830 | +200 gold, +20 culture, +10 percent gold |
| BUILDING_HZ_GREAT_ASSEMBLER | The Great Assembler | build | Molecular Assembly (129) | 60930 | -15 percent maintenance, +80 prod, +10 percent prod, +60 gold, 2 engineer slots |
| BUILDING_HZ_TRIBUNAL_OF_THE_COMMONS | The Tribunal of the Commons | inst | Stellar Commons (129) | 60930 | +4 happy, +1 happy every city, -10 percent maintenance, +60 gold, +80 culture, +40 esp, -30 crime, 2 Great Statesman |
| BUILDING_HZ_PSYCHE_WORKS | The Psyche Works | build | Planet Cracking (130) | 79155 (1.25x) | +100 prod, +10 percent prod, +80 gold, 4 engineer slots, 3 Great Engineer; deep space, asteroid field, Habitat Belt |
| BUILDING_HZ_FOLDED_CITY | The Folded City | build | Adaptive Architecture (131) | 65730 | +3 happy, +40 prod, +60 gold, +40 research, +120 culture, +10 percent culture, +40 tourism, 2 Great Engineer; more than 120 citizens |
| BUILDING_HZ_CAPLAN_THRUSTER | Caplan Thruster | build | Star Lifting (132) | 85155 (1.25x) | +80 prod, +80 gold, +80 research, +10 percent research, 2 Great Engineer; deep space near the Sun, Deep Space Sun Scoop |
| BUILDING_HZ_VENUS_SPIN_WORKS | The Venus Spin Works | build | Planet Engineering (132) | 85155 (1.25x) | +60 prod, +60 gold, +40 research, +80 culture, 2 Great Engineer; deep space with Venus in reach |
| BUILDING_HZ_SUPRAMUNDANE_SHELL | The Supramundane Shell | build | Artificial Planets (133) | 105755 (1.5x) | +5 happy, +5 health, +40 prod, +60 gold, +80 culture, +0.5 gold per citizen; giant planet in reach, Habitat Belt, more than 200 citizens |
| BUILDING_HZ_KUIPER_LANTERN | The Kuiper Lantern | build | Artificial Stars (134) | 91155 (1.25x) | +4 happy, +4 health, +60 prod, +60 gold, +60 culture; trans-Neptunian space or a Kuiper belt object in reach |
| BUILDING_HZ_SHKADOV_THRUSTER | Shkadov Thruster | build | Stellar Engine (135) | 113855 (1.5x) | +1 happy every city, +100 prod, +15 percent prod, +100 research, +80 culture, 3 Great Engineer; near the Sun, Sunward Habitat Shell, more than 250 citizens |

Shape for all: `iMaxGlobalInstances` 1, `iConquestProb` 100, `iAsset` 20, `bNukeImmune` 1, ratings 2/0/1/3 (as DS's
World Wonders), `iHurryCostModifier` 10000, `MovieDefineTag`, `ConstructSound`, no food, no `iPrereqPopulation`
(big-city needs are the one-time `ConstructCondition` Greater ATTRIBUTE_POPULATION). Per-citizen commerce: two
wonders, 50 each (Fifteen-Hour Week culture, Supramundane Shell gold). Megastructures (cost above rule_WW, rounded
down to end in 55): Earth Shepherds, Psyche Works, Caplan Thruster, Venus Spin Works, Kuiper Lantern 1.25x;
Supramundane Shell, Shkadov Thruster 1.5x.

Slot moves: none (wonder batches have no slots; technologies chosen from TECH_DEPTH_R9).

Technologies that already had an orbital wonder (R9-W4 warnings, accepted): Statites (Statite Power Constellation -
a sunward power swarm; the Polar Statite is Forward's original near-Earth relay, a different thing), Colony
Governance (Monument to the First Billion), Planet Engineering (Jovian Magnetosphere Power Plant), Artificial Stars
(Solar Core Probe). No zero-wonder technology was left with an honest subject not already taken by the live game,
BX, BY or a slot batch (see "Dropped").

## Sources (every historical claim)

* Shkadov: L. M. Shkadov, "Possibility of controlling solar system motion in the galaxy", 38th Congress of the IAF,
  Brighton 1987; speeds (20 m/s after 1 Myr, 20 km/s after 1 Gyr, half the output reflected) and Badescu-Cathcart
  "Class A" (JBIS 53, 2000): en.wikipedia.org/wiki/Stellar_engine.
* Caplan: M. E. Caplan, "Stellar engines: Design considerations for maximizing acceleration", Acta Astronautica 165
  (2019) 96-104, Illinois State University; about 200 km/s after 5 Myr: same Wikipedia page. My description of the
  machine (gathers the wind, part burned and fired as a jet, part used to hold station, gravity tows the Sun) is a
  simplification of that page.
* Supramundane: P. Birch, "Supramundane Planets", JBIS 44 (1991) 169-182 (ADS 1991JBIS...44..169B; BIS shop
  abstract; Wikipedia "Paul Birch (writer)"); orbital rings: Birch, JBIS 1982. "More surface than a hundred Earths"
  over Jupiter is MY arithmetic (1 g at about 1.59 Jupiter radii -> about 300 Earth areas), not a quotation.
* Earth Shepherds: D. G. Korycansky, G. Laughlin, F. C. Adams, "Astronomical engineering: a strategy for modifying
  planetary orbits", Astrophysics and Space Science 275 (2001) 349-366 (arXiv astro-ph/0102126): ~1e9 years, one
  encounter per ~6,000 years for a 1e22 g body, KBO or main-belt object, energy recovered at Jupiter.
* Polar Statite: US patent 5,183,225 "Statite: Spacecraft That Utilizes Light Pressure and Method of Use", issued
  2 Feb 1993 to Robert L. Forward and a co-inventor; McInnes independently ("halo orbit"): en.wikipedia.org/wiki/Statite.
* Asilomar: February 1975, Asilomar State Beach, about 140 participants, Paul Berg; containment matched to risk, some
  experiments forbidden: en.wikipedia.org/wiki/Asilomar_Conference_on_Recombinant_DNA. "Depend on a supply it cannot
  find in the wild" follows the Foresight guidelines named in the live Replicator Safeguards tech pedia.
* Atomic Library: Eigler and Schweizer, Nature 344 (1990) 524-526, 35 xenon atoms, 1989, IBM Almaden, San Jose
  (en.wikipedia.org/wiki/IBM_(atoms)); Kalff et al., "A kilobyte rewritable atomic memory", Nature Nanotechnology 11
  (2016) 926-930, TU Delft, chlorine on copper, about three orders of magnitude denser than hard disks (TU Delft
  repository; ScienceDaily 18 Jul 2016).
* Last Mine: Kellingley Colliery, North Yorkshire, first coal April 1965, closed 18 Dec 2015, last deep coal mine in
  Britain, 450 miners redundant: en.wikipedia.org/wiki/Kellingley_Colliery.
* Postal Union: Treaty of Bern 9 Oct 1874, 21 countries, General Postal Union, von Stephan's congress, flat rate,
  equal treatment, each keeps its postage, renamed 1878: en.wikipedia.org/wiki/Universal_Postal_Union.
* Capital Hull: Residence Act signed 16 July 1790, district of at most ten miles square on the Potomac, outside any
  state, Congress's jurisdiction, Philadelphia temporary capital: en.wikipedia.org/wiki/Residence_Act.
* Great Whipple Shield: Fred Whipple, "Meteorites and Space Travel" (1947); bumper shatters the particle; Stardust;
  ISS over 100 configurations; designed for debris up to 1 cm: en.wikipedia.org/wiki/Whipple_shield.
* Endowment: Franklin's codicil of 1789, 1,000 pounds each, loans to young married tradesmen, 100 + 100 years,
  projection of about 4,061,000 pounds for Boston, about 4.5 and 2 million dollars near 1990: mentalfloss.com
  "200-year-old gift from Benjamin Franklin to Boston and Philadelphia" and the search summary of several pages
  (codicil date June 1789 differs between sources, so the text says only 1789).
* Great Assembler: Feynman, "There's Plenty of Room at the Bottom", 29 Dec 1959, APS meeting at Caltech; prizes of
  1,000 dollars; McLellan motor (1/64-inch cube) 1960; Tom Newman, Stanford, 1985, A Tale of Two Cities reduced
  1/25,000: en.wikipedia.org/wiki/There%27s_Plenty_of_Room_at_the_Bottom.
* Tribunal of the Commons: Water Tribunal of the Plain of Valencia - Thursdays at noon at the Apostles' Door of the
  Cathedral, UNESCO intangible heritage 2009 (visitvalencia.com, comunitatvalenciana.com); syndics of the eight canals,
  oral proceedings in Valencian, no lawyers, immediate ruling, no appeal (tribunaldelasaguas.org/en/operation). "A
  thousand years" is given as tradition ("by tradition"): sources differ on its age.
* Psyche Works: 16 Psyche, de Gasparis, Naples, 17 Mar 1852, about 222 km, metal-rich, core hypothesis doubted since
  2020, NASA Psyche launched 13 Oct 2023, arrival 2029: en.wikipedia.org/wiki/16_Psyche.
* Folded City: Koryo Miura, Miura fold opens in one motion, Space Flyer Unit 2D Array deployed from a Miura fold,
  Japanese satellite solar panels (en.wikipedia.org/wiki/Miura_fold); SFU launched 18 Mar 1995, retrieved by STS-72
  in January 1996 (en.wikipedia.org/wiki/Space_Flyer_Unit).
* Venus Spin Works: P. Birch, "How to Spin a Planet", JBIS 46 (1993) 311-313 (BIS shop abstract: Venus one retrograde
  turn in 243 days, spin-up by off-centre impacts of ice moons or asteroids, 24 hours not easily reached). Birch's
  earlier Venus sunshade: the 1991 Venus paper in the same JBIS issue as Supramundane Planets (BIS abstract) and the
  live Venus Sunshade pedia.
* Kuiper Lantern: NIF, 5 Dec 2022, 3.15 MJ from 2.05 MJ of laser energy, Livermore
  (en.wikipedia.org/wiki/National_Ignition_Facility); 1/1600 of Earth's sunlight at 40 AU is the inverse-square law.
* Snow Line Aqueduct: water frost line at about 2.7 AU when the planetesimals formed, dry inner and icy outer
  asteroids (en.wikipedia.org/wiki/Frost_line_(astrophysics)).
* Fifteen-Hour Week: Keynes, "Economic Possibilities for our Grandchildren", The Nation and Athenaeum, 1930; three-hour
  shifts or a fifteen-hour week in a hundred years; hours did not fall as productivity rose (NPR 13 Aug 2015,
  openculture.com, scroll.in).
* Chamber of Hulls: Connecticut Compromise, 16 July 1787, 5-4 vote of the states, Roger Sherman; House by population,
  Senate equal: en.wikipedia.org/wiki/Connecticut_Compromise.

## Name checks

Every name passed `names_r9.py --mine BQ` (all "free"). The live building `BUILDING_INTERSTELLAR_SHKADOV_THRUSTER`
"Interstellar Shkadov Thruster" (Pepper2000, TECH_STELLAR_ENGINE) is not an exact clash and is unreachable in Sol
(MAPCATEGORY_PLASMA / MILKY_WAY only); the coordinator may still prefer another name for mine.

## Dropped (taken by others while I wrote, or already in the game)

* Hypertelescope - staged by BY (same Type) after my first name search; KEO - staged by BX; Solar Exhibition (1851) -
  BX's Great Orbital Exposition tells the same story. Replaced by the Great Whipple Shield, the Tribunal of the
  Commons and the Folded City.
* Grand Tour liner and antimatter packet line - BE (Office of the Planetary Tour, Express Liner Berth, Cycler Packet
  Office) and BY (Grand Tour Liner); Barycentric Time Office - BY (and BC's Keepers of the Calendar); Big Bang
  Observer - BS's Gravitational-Wave Triangle; gravity tractor - live Spaceguard (and BY); self-replicating seed
  factory - live Seed Factory (TD); Venus sunshade - live (TD); hall of languages - live Language Nest, BC's
  Translation Commons; posthuman rights - BC's Equal Standing Commission; pleasure gardens - BG's Planetoid Pleasance.
* Ehricke's "Androcell": I could not verify the source; not used.

## Doubts / for the coordinator

* BE's Office of the Planetary Tour dates Flandro's discovery to 1965; Wikipedia ("Grand Tour program") says 1964.
* Polar Statite: CISLUNAR alone with a gate on TERRAIN_CISLUNAR_SPACE / TERRAIN_ORBIT (always met by a cislunar
  habitat) - the gate exists only to satisfy R9-M1's "one category alone needs a gate".
* Venus Spin Works: the gate tests the Venus terrains; on the Sol map Venus is a disc of TERRAIN_VENUS /
  _LOWLANDS / _HIGHLANDS in the inner system (C2C_Sol.py VENUS_MIX), so a deep-space city beside it can build it. Not
  tested in a game.
* Capital Hull at Colony Governance (one wonder already there) because Interplanetary Federalism carries the Postal
  Union.
* Effects are modest by design (guide 5); the round-9 sum test (R9-E15) is for the reviewer.

## For a later round

* Nothing needed beyond buildings.
