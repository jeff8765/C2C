# Batch PH - Wonders of the Solar System (round 11 "Grandeur")

Author `r11-ph`, 2026-11-28. 20 World Wonders + 4 National Wonders, Nanotech / Transhuman / Stellar, for orbital
(CISLUNAR + SOLAR_SYSTEM) and named-world cities (LUNAR, MARTIAN, VENUSIAN, TITANIC). Every item is a real
proposal or real history from the scientific / engineering literature; the generator `_work\gen_ph.py` holds every
name, number and text. All technologies are LIVE (none of round 11's draft technologies is used, so no fallback is
needed; the generator still reads `content\r11\TECH_PLAN_R11.tsv` first and prints `PROVISIONAL:` for a tech it
cannot price).

## 1. The list (written before the numbers; the generated table is `_work\table_ph.md`)

| # | Type | name | class | where | technology (live col / cost col) | one-line effect |
|---|---|---|---|---|---|---|
| 1 | BUILDING_HZ_LUNAR_LIQUID_MIRROR | The Lunar Liquid-Mirror Telescope | WW | LUNAR | TECH_LIQUID_METALS (124/100) | research, Scientist slots and points |
| 2 | BUILDING_HZ_CLOCKWORK_VENUS_ROVER | The Clockwork Venus Rover | WW | VENUSIAN | TECH_AUTOMATED_ROBOTICS (126/102) | research, production, Engineer points |
| 3 | BUILDING_HZ_DARIAN_CALENDAR | The Darian Calendar | NW | MARTIAN | TECH_PLANETARY_COLONIZATION (126/102) | culture, happiness |
| 4 | BUILDING_HZ_LUNAR_CRATER_RADIO_TELESCOPE | The Lunar Crater Radio Telescope | WW | LUNAR | TECH_DROIDS (130/106) | research, Scientist slots and points |
| 5 | BUILDING_HZ_UMBRELLA_SHIPS | The Umbrella Ships | WW | orbital | TECH_ION_BEAMS (132/107) | production, gold, +1 trade route |
| 6 | BUILDING_HZ_LUNAR_FLOAT_RAILWAY | The Lunar Float Railway | WW | LUNAR | TECH_LEVITATION (133/108) | production + production percent, gold |
| 7 | BUILDING_HZ_ELECTRIC_SAIL_FLEET | The Electric Sail Fleet | WW | orbital | TECH_ELECTROMAGNETIC_VOLTAGE (133/108) | gold, research, +1 trade route |
| 8 | BUILDING_HZ_COMMON_HERITAGE_FUND | The Common Heritage Fund | WW | orbital | TECH_LUNAR_TRADE (134/109) | gold, culture, happiness in every city, Statesman points |
| 9 | BUILDING_HZ_TITAN_MONTGOLFIERE | The Titan Montgolfiere | WW | TITANIC | TECH_WEIGHTLESS_FLIGHT (140/113) | research, culture, happiness, tourism |
| 10 | BUILDING_HZ_MARTIAN_MAGNETIC_SHIELD | The Martian Magnetic Shield | WW | MARTIAN | TECH_HZ_ARTIFICIAL_MAGNETOSPHERES (141/114) | health (+1 in every city), happiness, research |
| 11 | BUILDING_HZ_MYCELIUM_HULL | The Mycelium Hull | WW | orbital | TECH_EVOLVED_CONSTRUCTION (141/114) | production, health, happiness |
| 12 | BUILDING_HZ_FISSION_FRAGMENT_YARD | The Fission-Fragment Drive Yard | WW | orbital | TECH_ARTIFICIAL_NUCLEOSYNTHESIS (143/116) | production + percent, research, Engineer points |
| 13 | BUILDING_HZ_INTERSTELLAR_INTERCEPTOR | The Interstellar Interceptor | WW | orbital | TECH_HZ_COMET_HARVESTING (144/117) | research, Scientist slots and points |
| 14 | BUILDING_HZ_PLANETARY_PROTECTION_OFFICE | The Office of Planetary Protection | NW | orbital | TECH_HZ_HABITAT_BIOSECURITY (145/118) | health (+1 in every city), research, less disease |
| 15 | BUILDING_HZ_GRAVITY_TRACTOR | The Gravity Tractor | WW | orbital | TECH_PLANETARY_DEFENSES (146/119) | happiness in every city, research, production |
| 16 | BUILDING_HZ_PROJECT_ORION | Project Orion | WW | orbital | TECH_NUCLEAR_PULSE_PROPULSION (149/122) | production + percent, research, Engineer points |
| 17 | BUILDING_HZ_SUPER_GREENHOUSE_WORKS | The Super-Greenhouse Works | WW | MARTIAN | TECH_PLANETARY_TERRAFORMING (152/125) | health (+1 in every city), research, production |
| 18 | BUILDING_HZ_MOON_TREE_GROVE | The Moon Tree Grove | NW | orbital | TECH_HZ_LIVING_HERITAGE (152/125) | culture, happiness, health, tourism |
| 19 | BUILDING_HZ_EARTH_RING | The Earth Ring | WW | CISLUNAR | TECH_HZ_PLANETARY_SUNSHADES (153/126) | megastructure 1.25 x: happiness and health in every city, research, gold |
| 20 | BUILDING_HZ_MOON_MUSEUM | The Moon Museum | WW | orbital | TECH_CULTURAL_EVOLUTION (154/127) | culture (+0.5 per citizen), happiness, Artist points |
| 21 | BUILDING_HZ_PANSPERMIA_SAILS | The Panspermia Sails | WW | orbital | TECH_HZ_EMBRYO_COLONIZATION (155/128) | research + percent, culture, health, happiness |
| 22 | BUILDING_HZ_PHOTON_ROCKET | Saenger's Photon Rocket | WW | orbital | TECH_ANTIMATTER_ROCKETS (159/132) | production + percent, research, gold, Engineer points |
| 23 | BUILDING_HZ_PLANETARY_GAZETTEER | The Planetary Gazetteer | NW | orbital | TECH_ASTROANTHROPOLOGY (159/132) | culture, research, happiness |
| 24 | BUILDING_HZ_CIRCUMLUNAR_COLLIDER | The Circumlunar Collider | WW | LUNAR | TECH_PICOTECHNOLOGY (161/134) | research + percent, Scientist slots and points |

Counts: Nanotech 8 (7 WW, 1 NW), Transhuman 8 (7 WW, 1 NW), Stellar 8 (6 WW, 2 NW). Named worlds 9 (Moon 4:
liquid mirror, crater radio telescope, float railway, collider; Mars 3: Darian Calendar, Magnetic Shield,
Super-Greenhouse Works; Venus 1; Titan 1); near-Earth only (CISLUNAR) 1, the Earth Ring; orbital (CISLUNAR +
SOLAR_SYSTEM) 14. Institutions (one third): Darian Calendar, Common Heritage Fund, Interstellar Interceptor (a
standing watch), Office of Planetary Protection, Moon Tree Grove, Moon Museum, Planetary Gazetteer; the rest are
structures and machines. Megastructure price: only the Earth Ring (1.25 x rule_WW). Per-citizen commerce: only the
Moon Museum (culture 50 hundredths). No food, no free techs / units / population, trade routes +1 on two WWs.
Every World Wonder is at or above its era's core median value per 1,000 hammers (verify_ph.py prints the values).

Design choice: the named-world wonders use their world's map category ALONE (LUNAR, MARTIAN, VENUSIAN, TITANIC)
as the brief asks ("tied to named worlds through map categories"); 30 live FutureBuildings6 entries use
MAPCATEGORY_LUNAR the same way.

## 2. Rejected candidates (already in the game or another batch) - searched with names_r11.py and a keyword sweep of
`content\r11\names_existing_r11.tsv` (scratch scripts ph_kw.py)

Lunar Seed Factory (TD "Seed Factory", the NASA 1980 study), Lunar Ark (AO), Asteroid Retrieval (BI directorate,
core Captured Asteroid), Cislunar Tether Transport (TO Tether Momentum Bank), Venus Aerostat (FB4 / FB6 aerostats,
WI Aerostat Habitat), Io Flux Tube (core Jovian Magnetosphere Power Plant), Jupiter Brain (core Matrioshka /
Computronium), Antiproton Harvester (core Cislunar / Jovian Antimatter Harvester), Solar-wind power satellite
(core Cislunar Dyson-Harrop Satellite), Laser Broom (FB10 Kessler Reclamation, DF / BM debris buildings), Big Bang
Observer (core Cislunar Big Bang Observatory), Interplanetary Time Service (TC Pulsar Timing Station, BC Keepers of
the Calendar), Martian Worldhouse (BZ Small-Moon Worldhouse, core Interstellar Worldhouse), Planetary Parks
(AB Planetary Park, Cockell and Horneck), Orbital Ring (core), Selenopolis (TO), L2 Mass Catcher (FB12), Lava-tube
city (FB4 Lava Tube Habitat Warren), Wake Shield (BI), Planet Nine survey (core Planet Nine Colony), Sagan's Venus
algae (core Venus Biotic Atmosphere), Event Horizon imager (live Event Horizon Telescope), Biomining (BL), Lunetta /
orbital reflectors (round-11 Beacon thread), Titan Submarine (round-11 Fathom thread: unit and technology), Enzmann
starship (core), Ehricke's Androcell (no second source found - dropped by the fact rule).

## 3. Names searched (`python tools\names_r11.py --mine PH ...`, all "free" unless marked)

Final 24: all free (near misses only: "Seed Factory", "Radio Telescope", "Calendar", "Planetary Protection" civic of
VB, "Greenhouse", "Grove", "Museum", "Orion" great-person name). Also searched and rejected: "The Lunar Ark" (EXACT
clash, AO), "The Orbital Ring" (EXACT clash, core); the others of section 2 were free as names but taken as concepts
(keyword sweep). Final check: `python tools\names_r11.py --batch PH` (see section 6).

## 4. Sources (one line per building; every date, name and figure in the pedia texts)

- BUILDING_HZ_LUNAR_LIQUID_MIRROR: R. Angel et al., "A Cryogenic Liquid-Mirror Telescope on the Moon to Study the
  Early Universe", ApJ 680 (2008) 1582 (arXiv 0806.2241: 20-100 m, below ~100 K, zenith-pointing); E. Borra et al.,
  Nature 447 (2007), silver film on an ionic liquid; Borra's rotating-mercury mirrors from 1982.
- BUILDING_HZ_CLOCKWORK_VENUS_ROVER: NASA NIAC 2016 Phase I "Automaton Rover for Extreme Environments (AREE)", PI
  Jonathan Sauder, JPL (final report niac_2016_phasei_saunder_aree); JPL news "A Clockwork Rover for Venus" (wind
  turbine, springs, mechanical logic, radar-reflector communication, Antikythera inspiration); Venera landers' ~2 h
  surface lifetimes (Venera 13: 127 min).
- BUILDING_HZ_DARIAN_CALENDAR: Wikipedia "Darian calendar" / "Thomas Gangale" (devised 1985, first published June
  1986, named after his son Darius; 24 months of 27-28 sols; 7-sol week; months first named after Latin and
  Sanskrit zodiac names); Mars year ~668.6 sols, sol 24 h 39 min.
- BUILDING_HZ_LUNAR_CRATER_RADIO_TELESCOPE: NASA NIAC 2020 Phase I "Lunar Crater Radio Telescope (LCRT) on the
  Far-Side of the Moon", PI Saptarshi Bandyopadhyay, JPL (1 km mesh in a 3-5 km crater, wavelengths > 10 m /
  below 30 MHz blocked by the ionosphere, cosmic dark ages, DuAxel robots).
- BUILDING_HZ_UMBRELLA_SHIPS: E. Stuhlinger, 1954 IAF congress paper on electric (solar-powered) Mars ships, 1955
  nuclear-electric version; Disney "Mars and Beyond" (first aired 4 December 1957) fleet of ten umbrella ships
  (Centauri Dreams "Ernst Stuhlinger: Ion Propulsion to Mars", 2015; NASM photograph A19760044000). The congress
  place (Innsbruck) is left out of the text: one source says Vienna.
- BUILDING_HZ_LUNAR_FLOAT_RAILWAY: NASA NIAC 2021 Phase I / 2024 Phase II "FLOAT - Flexible Levitation on a Track",
  PI Ethan Schaler, JPL (graphite diamagnetic layer, flex-circuit thrust, thin-film solar layer; "up to 100,000s kg
  of regolith/payload multiple km per day"); FLOAT final report CL22-0544.
- BUILDING_HZ_ELECTRIC_SAIL_FLEET: P. Janhunen, "Electric Sail for Spacecraft Propulsion", J. Propulsion and Power
  20(4) (2004) 763-764; ESTCube-1 (launched 7 May 2013) tether experiment; tethers ~20 km.
- BUILDING_HZ_COMMON_HERITAGE_FUND: Arvid Pardo, UN General Assembly speech 1 November 1967; Agreement Governing the
  Activities of States on the Moon and Other Celestial Bodies, GA res. 34/68 of 5 December 1979, in force 11 July
  1984, art. 11 (common heritage, international regime "as such exploitation is about to become feasible",
  equitable sharing); none of the major space powers is a party.
- BUILDING_HZ_TITAN_MONTGOLFIERE: J. Elliott, T. Spilker, K. Reh, "Concept for Titan Exploration Using a
  Radioisotopically Heated Montgolfiere", IEEE Aerospace Conference 2007; NASA/ESA Titan Saturn System Mission
  study 2008-2009 (montgolfiere and lake lander); Montgolfier brothers' balloon 1783.
- BUILDING_HZ_MARTIAN_MAGNETIC_SHIELD: J. L. Green et al., "A Future Mars Environment for Science and Exploration",
  Planetary Science Vision 2050 Workshop, 2017 (NTRS 20170011516); NASA Astrobiology / Universe Today / Nautilus
  reports (dipole at Mars L1, 1-2 T inflatable structure, magnetotail shelter, thicker atmosphere over time).
- BUILDING_HZ_MYCELIUM_HULL: NASA NIAC 2018 Phase I "Myco-architecture off planet: growing surface structures at
  destination", PI Lynn Rothschild, NASA Ames (shell seeded with mycelium and dried feedstock, activated on arrival,
  baked; self-repairing; melanised fungi and radiation as a possibility).
- BUILDING_HZ_FISSION_FRAGMENT_YARD: G. Chapline, "Fission fragment rocket concept", Nucl. Instr. Meth. A271 (1988)
  207; Chapline et al., "Fission fragment rockets - a potential breakthrough" (OSTI 6868318: fuel on thin fibres);
  R. Clark and R. Sheldon, dusty-plasma fission-fragment reactor, AIAA 2005; Y. Ronen, americium-242m (2000).
  Fragment speeds ~1 MeV per nucleon = ~4-5 percent of c.
- BUILDING_HZ_INTERSTELLAR_INTERCEPTOR: 1I/'Oumuamua found 19 October 2017 by Pan-STARRS1 (R. Weryk); 2I/Borisov
  found 30 August 2019 by Gennady Borisov; A. Hein et al., "Project Lyra: Sending a spacecraft to 1I/'Oumuamua",
  Acta Astronautica 161 (2019) (Initiative for Interstellar Studies, begun 2017); ESA selected Comet Interceptor
  in June 2019.
- BUILDING_HZ_PLANETARY_PROTECTION_OFFICE: COSPAR founded 1958, planetary protection policy from 1964; Outer Space
  Treaty 1967 art. IX; Viking landers dry-heat sterilised (~111 C for ~40 hours) before launch in 1975; Apollo 11,
  12, 14 crews in 21-day quarantine (Lunar Receiving Laboratory).
- BUILDING_HZ_GRAVITY_TRACTOR: E. T. Lu and S. G. Love, "Gravitational tractor for towing asteroids", Nature 438
  (10 November 2005) 177-178 (20 t spacecraft, ~200 m asteroid, canted thrusters).
- BUILDING_HZ_PROJECT_ORION: G. Dyson, Project Orion: The True Story of the Atomic Spaceship (2002); C. J. Everett
  and S. M. Ulam, Los Alamos report LAMS-1955 (1955); ARPA funding 1958, Air Force from 1960; Point Loma "Hot Rod"
  conventional-explosive flights, November 1959; Partial Test Ban Treaty 1963; ended 1965. Text says nothing on
  how the charges work (AGENT_RULES 10).
- BUILDING_HZ_SUPER_GREENHOUSE_WORKS: J. Lovelock and M. Allaby, The Greening of Mars (1984); M. F. Gerstell, J. S.
  Francisco, Y. L. Yung, C. Boxe, E. T. Aaltonee, "Keeping Mars warm with new super greenhouse gases", PNAS 98
  (2001) 2154; M. Marinova, C. McKay, H. Hashimoto, "Radiative-convective model of warming Mars with artificial
  greenhouse gases", JGR 110 (2005) E03002.
- BUILDING_HZ_MOON_TREE_GROVE: NASA "Moon Trees" pages (NSSDC "Stuart Roosa and the Moon Tree Seeds"; NASA History
  "Living Tributes to Lunar Exploration"): 400-500 seeds of loblolly pine, sycamore, sweetgum, redwood, Douglas fir;
  Roosa a former Forest Service smokejumper; most planted 1976 for the bicentennial; many locations lost
  (Britannica "moon tree"). Apollo 14 launched 31 January 1971.
- BUILDING_HZ_EARTH_RING: J. Pearson et al., "Earth rings for planetary environment control", Acta Astronautica 58(1)
  (2006) 44-57 (shades mainly the tropics; 1.6 percent less insolation offsets 1.75 K; particle ring 6-200
  trillion dollars, controlled-spacecraft ring 125-500 billion; particle ring lights the night and endangers LEO).
- BUILDING_HZ_MOON_MUSEUM: Wikipedia "Moon Museum"; New York Times, 22 November 1969 (Forrest Myers; drawings by
  Warhol, Rauschenberg, Oldenburg, Chamberlain, Novros, Myers; Bell Labs wafer ~19 x 13 mm; claimed fixed to
  Intrepid's leg; never confirmed). Living artists are not named in the text beyond Myers (as the organiser).
- BUILDING_HZ_PANSPERMIA_SAILS: M. Mautner and G. Matloff, "Directed panspermia: a technical and ethical evaluation
  of seeding nearby solar systems", JBIS 32 (1979) 419-423; M. Mautner, "Directed panspermia. 3. Strategies and
  motivation for seeding star-forming clouds", JBIS 50 (1997) 93-102 (solar sails, deceleration by radiation
  pressure / drag, young systems to avoid harming native life). The 1979 paper itself was not opened (secondary
  sources: Wikipedia "Directed panspermia", Centauri Dreams 2010).
- BUILDING_HZ_PHOTON_ROCKET: E. Saenger, "Zur Theorie der Photonenraketen", Ingenieur-Archiv 21 (1953); gamma
  rays cannot be reflected - later beamed-core antimatter designs (charged pions, magnetic nozzle; R. Frisbee 2003).
- BUILDING_HZ_PLANETARY_GAZETTEER: IAU Working Group for Planetary System Nomenclature (1973); USGS Gazetteer of
  Planetary Nomenclature (themes: Venus women / goddesses, Mercury craters artists, musicians, painters, authors;
  Io volcanoes fire / sun / thunder deities; Mars large craters deceased scientists and writers, small craters
  towns and villages of Earth).
- BUILDING_HZ_CIRCUMLUNAR_COLLIDER: J. Beacham and F. Zimmermann, "A very high energy hadron collider on the Moon",
  arXiv 2106.02048 (June 2021), New J. Phys. 24 (2022) 023029 (~11,000 km ring, 20 T dipoles, 14 PeV, HTS magnets
  in the ~100 K lunar night, step toward a Planck-scale collider); FCC ~91 km; LHC design 14 TeV.

## 5. Checks (2026-11-28)

- `python tools\names_r11.py --batch PH`: `batch PH: 0 clash(es)`.
- `python tools\validate_r11.py staging\PH`: `ERRORS: 0  WARNINGS: 24` - all 24 are R11-WORDS "space pedia 60-110";
  the tool applies the extrapolation window to every space building, but these are real proposals, for which
  PRIMER 5 / ROUND3_GUIDE allow 90-160 (all texts are 120-143 words). Not changed.
- `python tools\validate_r9.py staging\PH`: `ERRORS: 0  WARNINGS: 0`, but it applies its R9-* rules only to round-9
  codes ("batches none of BS..BQ"), so the caps were NOT checked by it. Two substitutes:
  (a) `_work\verify_ph.py` re-implements the caps of ROUND9_GUIDE 5 (flat commerce / production / happiness +
      health / specialists x4 WW, x2 NW; percent 15 local / 3 empire; maintenance; no food; per-citizen commerce;
      trade routes; forbidden tags), the prices and the era-median value: `VERIFY PH: errors 0, warnings 1` (the
      warning = the Earth Ring's megastructure price).
  (b) a probe: a renamed copy of the files staged in the scratchpad as a fake batch "BY" and run through
      validate_r9 (deleted afterwards). Result: NO R9-E* (caps), R9-C* (price), R9-S* (shape), R9-T* or R9-A*
      error. Its only findings are the expected ones: R9-M1 / R9-M2 for the 9 named-world wonders (round 9 allowed
      orbital categories only; this brief asks for named worlds), R9-M1 for the Earth Ring (CISLUNAR alone without
      a terrain gate - round 9 asked for a gate; a ring around the Earth can only be near-Earth), R9-W1 (era and
      class rules of batch BY), R9-W3 (count 18), and duplicate keys (the probe copy against PH itself).
- Fact check: `_work\factcheck_PH.md` (7 corrections; 8 rows UNVERIFIED by a second source today, all well-known).

## 6. Open points for the coordinator

- Named-world wonders use LUNAR / MARTIAN / VENUSIAN / TITANIC alone (9 of 24). Round 9's R9-M2 forbids those
  categories; round 11's validator does not know the space caps. Decide whether round 11's validator should
  accept named-world categories for PH (my reading of this brief: yes).
- The Earth Ring is CISLUNAR-only with no terrain gate (round 9 wanted a gate for one-category wonders).
- Round-11 threads that might touch PH subjects: the Fathom (Titan submarine - left to them), the Beacon (orbital
  reflectors / Lunetta - left to them), the Quest (Titan / ice moons exploration: my Titan Montgolfiere is a
  balloon, not a submarine), the Dome (telescopes: my lunar liquid mirror and crater radio telescope). Under
  DECISIONS 9 the first staged batch keeps a subject.
- Ideas for other batches: Ehricke's Androcell (if a source is found), the Laser Broom (debris ablation, Phipps /
  ORION study 1996) as a project rather than a wonder, Coordinated Lunar Time (2024) as a Tongue / Hour story,
  the Mars Ice Home (NASA Langley 2016) as an ordinary Martian building, the Lunar Gravitational-Wave Antenna
  (Harms et al. 2021) for the Quantum or Dome thread.

## 7. Reviewer (r11-rev-w2, 2026-11-28): why the Nanotech wonders stand above 1.6 x their era median

The seven Nanotech World Wonders are worth 4.67-6.78 per 1,000 hammers, 2.8-4.1 x the core Nanotech median of 1.64
(`content\balance\era_targets.tsv`). They are kept, for this reason a player would accept: the core Nanotech median
is a dip between Information (3.49) and Transhuman (5.50), made by a set of cheap flavour wonders; capping these at
1.6 x it (2.6) would make a Nanotech space wonder worth LESS per hammer than an Information-era Earth wonder. They
sit instead in the band of the pack's installed Nanotech space wonders (`content\balance\wonder_values.tsv`:
Kondratyuk Station 5.03, Aragoscope 5.24, Mass Driver Tug 5.38, Von Braun's Wheel 5.45, Canadarm 5.96, Selenopolis
6.36; the pack's own Nanotech median 4.53, core third quartile 4.05) at 1.03-1.50 x that median, and below the
Transhuman PH wonders per hammer except the two strongest (Venus Rover 6.25, Common Heritage Fund 6.78 with its
empire-wide happiness - precedents of the era: Oberth's Mirror and the Grand Skyhook Terminus, +1 each). Transhuman
(1.03-1.41 x) and Stellar (1.01-1.22 x) need no reason.
