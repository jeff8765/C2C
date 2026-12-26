# Review of batch BI "Foundries" (round 9) - 2026-11-15

**ACCEPTED WITH CHANGES.** Strong batch: 18 buildings make live, enabled resources; four new goods each used by
three buildings; numbers inside the caps and unchanged. Four subjects repeated live buildings or round-9 wonders and
were replaced on their own technologies; the two flammability effects were in a form that grows without limit and
now use the static form; Strategy texts now say which buildings switch off without their good; nine facts
corrected. All through `HZ\staging\BI\_work\gen_bi.py` (the hand-written `notes_BI.md` updated to match).

## Runs

| | before | after |
|---|---|---|
| `validate_r9.py staging\BI` | ERRORS 0, WARNINGS 0 | ERRORS 0, WARNINGS 0 |
| `verify_bi.py` | ERRORS 0, WARNINGS 0 | ERRORS 0, WARNINGS 0 (production 479, gold 420, research 62 - unchanged) |
| `names_r9.py --batch BI` | 0 clashes | 0 clashes |

## Changes (old -> new)

Subjects replaced (class, cost, technology, effects kept):
* Sensor Skin Printworks (Plastic Electronics) -> **Light-Foil Printworks**: the live Vacuum-Printed Circuit Loft
  (FB11, same technology) prints flexible circuitry "for hull sensors and habitat skins". New subject: printed organic
  light (Heeger/MacDiarmid/Shirakawa 1977; Tang and Van Slyke 1987); the flammability -10 now follows from cool light.
* Gossamer Mirror Loft (Gossamer Structures) -> **Gossamer Membrane Works**: the live Thin-Film Deposition Mill
  (round 8, same technology) makes the same film for sails, sunshades and mirrors, and BX's Oberth's Mirror tells
  Znamya 2. New subject: inflatable membranes (Echo 1 1960, Inflatable Antenna Experiment 1996). Still makes
  Lightsail Film.
* Solar Furnace Smelter (Mercury Disassembly) -> **Core-Iron Strip Mill**: the live Mirror Furnace Works (round 3,
  Asteroid Extraction, three cost columns earlier, both categories) is a solar furnace told with the very same Odeillo
  figures. New subject: continuous rolling of Mercury's core iron (Tytus's wide-strip mill, 1924). Still makes Iron
  Ingots, +3 percent with Fabber Kits, +10 air pollution.
* Hull-Crawler Droid Works (Droids) -> **Utility Robot Works**: the crawlers' hull inspection and patching is the live
  Robotic Maintenance Swarm and Freeflyer Droid Hangar (the latter on the same technology). Now the factory itself:
  service robots built and tested in free fall (Astrobee 2019). Still makes Service Bots.

Engine form:
* Comet Tanker Yard (+10) and the printworks (-10): flammability moved from `PropertyManipulators` /
  `PROPERTYSOURCE_CONSTANT` to the static `Properties` form (new helper `static_props` in the generator).
  Flammability is not a source-drain property and has no decay (`Assets\XML\GameInfo\CIV4PropertyInfos.xml`), so a
  constant source adds its amount every turn without limit (`CvPropertySource.cpp`
  `CvPropertySourceConstant::getSourcePredict`; `CvProperties.cpp` `clearForRecalculate` wipes non-source-drain
  values only at a recalculation): the tanker yard would have pushed its city past every fire threshold (5 ... 150)
  within 15 turns. Air pollution is source-drain with levels, so its constant sources stay.

Texts:
* Strategy of every user of a good gated by `PrereqBonuses` now says it "stops working without it" (Mass-Driver Coil
  Works, Platinum-Group Refinery, Asteroid Retrieval Directorate, Beam-Fed Smelting Hall - Carbonyl Iron; Flywheel
  Storage Ring, Heavy Frame Works - Bearings; Solar Cell Laminating Hall, Foundry Intuition Core - Wafers; Comet
  Tanker Yard - Water Ice; Planetary Disassembly Board - Fabber Kits; Solar Fuel Reserve - Lifted Solar Plasma). Comet
  Tanker Yard and Solar Fuel Reserve name the live maker of their input (Asteroid Bakeout Kilns; Coronal Plasma Siphon).
* Comet Tanker Yard: no longer "meets comets and takes their ice" (BR's Comet Water Works and the live Whipple Ice
  Harbor do); it splits delivered water into propellant.
* Nanogenerator Weave Mill: hull-lining power removed (the live Thermogradient Hull Skin, same technology); now cloth,
  cord and tape for the empire.
* Clonal Biologics Works: "protein crystals have often come out larger" (mixed results; BL's Protein Crystal Laboratory
  tells it) -> the 2017 ISS antibody-drug crystallisation result.
* Fabber Kit Yard Strategy and the Bearings user list follow the renames.

## The trade goods

* **Every live resource made is live and not dead**: Nanotrusses, Plasma Generators, Nanogenerators, Aluminum Ingots,
  Titanium Ingots, Pharmaceuticals, Novus Chemicals, Service Bots, Claytronic Atoms, Platinum Ingots, Rocket Fuel,
  Lightsail Film (`BONUS_HZ_LIGHTSAIL_FILM`), Iron Ingots, Hydrogen, Atomically Precise Alloys, Deuterium
  (`BONUS_HZ_DEUTERIUM`), Replicators, Helium-3, Megastrong Alloys - each read from the live `*BonusInfos*.xml` with
  comments blanked; every `TechReveal` and `TechCityTrade` is an enabled technology at or before the maker's
  (`hz_refs_r9_installed.json`), so `CvCity::getNumBonuses` (CvCity.cpp 13163-13172, which returns 0 before
  `TechCityTrade`) counts them from the day the maker is built. None is obsoleted. Inputs: Water Ice is made in orbit
  by the live Asteroid Bakeout Kilns (both categories, In-Situ Resources); Lifted Solar Plasma by the Coronal Plasma
  Siphon (deep space only) - a cislunar Solar Fuel Reserve needs it through the network (game test below).
* **Plausible in orbit**: all are manufactured goods or volatiles a foundry habitat can make; Helium-3 from lifted solar
  plasma follows Criswell; nothing needs a planet's surface.
* **How a building-made resource reaches other cities** (read): `ExtraFreeBonuses` -> `CvCity::changeFreeBonus`
  (CvCity.cpp 13137-13152) -> `CvPlot::updatePlotGroupBonus` adds the city's free bonuses to its plot group
  (CvPlot.cpp ~1589-1603). Every city in the same plot group (trade network) has the good; a city alone has its own.
  So the maker's own city always gets it; other orbital cities only if the network joins them (trajectory routes) -
  the open question of decisions 14 and batch OP, for the game.
* **`PrereqBonuses` is continuous** (author's reading of CvCity.cpp 20552-20585 accepted): the eleven gated users
  switch off when the good is gone; decision 14 keeps it; texts now say so.
* Space Manufacturing Facility making two live goods: allowed by decision 14; kept.

## Fact checks (claim - source read - verdict)

National Wonders:
* Space Manufacturing Facility: 1976 Ames study papers, AIAA 1977, ed. O'Neill, Progress in Astronautics and
  Aeronautics 57; separate 1977 study (NASA SP-428) - NSS / library records - true (sentence made plainer).
* Machine Stewardship Directorate: Wiener, Science 131 (1960) 1355-1358, "we had better be quite sure that the purpose
  put into the machine is the purpose which we really desire" - the paper's PDF (cs.umd.edu copy) - true; the pedia's
  paraphrase is faithful.
* Asteroid Retrieval Directorate: Keck study 2012, ~500 t, ~7 m, high lunar orbit by about 2025 - KISS final report -
  CORRECTED ("within about a decade" -> "by about 2025"); ARM proposed 2013, boulder option 2015, ended 2017 -
  Wikipedia - true.
* Planetary Disassembly Board: Dyson 1960, Jupiter's mass at twice the Earth's distance, 2-3 m thick, "comfortably
  habitable" - Fermat's Library reproduction and secondary articles - CORRECTED ("room for a population vastly greater"
  was not in the sources; the "energy and time" line is now the text's own voice, not attributed to Dyson).
* Solar Fuel Reserve: US Strategic Petroleum Reserve 1975, Gulf Coast salt caverns - Wikipedia - true; Criswell's
  chapter in Finney and Jones (eds.), Interstellar Migration and the Human Experience, 1985 - library records - true.

Ordinary buildings (the ones with the most specific claims):
* Carbonyl Refinery: Mond process 1890 (Mond, Langer, Quincke), iron also forms a carbonyl - Wikipedia "Mond process"
  - true; J. S. Lewis 1992, strong iron films by carbonyl CVD - NASA NTRS 19930017493 - true.
* Mass-Driver Coil Works: Mass Driver 1, 1976-77, O'Neill and Kolm with students, 33 g - Wikipedia "Mass driver" -
  CORRECTED ("1977 ... more than 33 times").
* Free-Fall Bearing Works / Bearings good: MLR from STS-3 1982; SRM 1960 (10 um, STS-6 1983) sold 1985, first
  commercial product made in space - NIST SP 958 and NIST history - true.
* Wake Shield Epitaxy Works: STS-60 (on the arm), STS-69 and STS-80 free-flying, GaAs/AlGaAs, wake ~2 orders weaker
  than expected - Wikipedia - true.
* Free-Fall Catalyst Works: Sacco on STS-73 (Oct 1995); zeolites 10-50 percent larger and smoother, not more perfect -
  Wikipedia, NASA NTRS / MRS papers - CORRECTED ("larger and more perfect" -> "larger and smoother").
* Clonal Biologics Works: Kohler and Milstein 1975, Nobel 1984 with Jerne - Wikipedia - true; pembrolizumab on CRS-10
  (2017), uniform ~39 um suspension vs 13/102 um on the ground - PubMed 31815178 - true (new claim).
* Solar Cell Laminating Hall: Vanguard 1, 17 March 1958, first solar-powered satellite, last heard May 1964 - Wikipedia
  - true.
* Light-Foil Printworks (new): conducting polyacetylene 1977, Nobel 2000 - Wikipedia "Conductive polymer" - true; first
  practical OLED, Tang and Van Slyke 1987 - Wikipedia "OLED" - true.
* Gossamer Membrane Works (new): Echo 1, 12 Aug 1960, ~30 m, 12.7 um Mylar - Wikipedia "Echo satellite" - true;
  Inflatable Antenna Experiment, STS-77, 19 May 1996, unexpected rotation from trapped air, reached its shape -
  Wikipedia - true.
* Core-Iron Strip Mill (new): Mercury's core radius 2,020 km, planet ~70 percent metal - Wikipedia "Mercury (planet)"
  - true; Tytus's continuous wide-strip mill at Ashland 1924 - Wikipedia "John B. Tytus" - true (the page names no
  state, so the text says "in the United States").
* Platinum-Group Refinery: Lewis valued a metallic Amun at 20 trillion dollars; Amun ~3.3 km - Wikipedia "3554 Amun" -
  CORRECTED (was "about two kilometres ... trillions").
* Isotope Sorting Works: deuterium ~1 in 6,420; found 1931 after Brickwedde distilled liquid hydrogen; Nobel 1934 -
  Wikipedia "Deuterium" - CORRECTED (the evaporation was Brickwedde's, not Urey's).
* Atom-Laid Alloy Works: Feynman, 29 Dec 1959, APS meeting at Caltech; 35 xenon atoms with an STM (Nature, 1990) -
  Wikipedia - CORRECTED ("on a nickel crystal" not in the source; wording now as the source).
* Megastrong Drawing Mill: Artsutanov, Komsomolskaya Pravda 31 July 1960, tether from an orbiting satellite to the
  equator - Wikipedia "Space elevator" - CORRECTED ("Leningrad" and "geostationary" not on the page; dropped).
* Fusion Torch Works: Daedalus 1973-78, BIS, D/He-3 pellets ignited by electron beams - Wikipedia - true.
* Fabber Kit Yard: 1980 NASA/ASEE summer study at Santa Clara (CP-2255, Freitas and Gilbreath), 100-ton seed - NSS
  scan / Freitas and Zachary 1981 - true; von Neumann lectures 1948-49 and RepRap (Bath, 2005) - Wikipedia
  "Self-replicating machine" - true.
* Utility Robot Works: Astrobee on the ISS from April 2019, fans, routine tasks - Wikipedia "Astrobee (robot)" - true.
* The cautious figures the author flagged: Odeillo (Wikipedia: operating since 1969, 63 heliostats, 48 m high overall,
  up to 3,500 C - the author's "1970, reflector 54 metres, above 3,000" did not match) and Znamya - both left the batch
  with their building; protein crystals - replaced (above).

Not re-checked: Nanotruss Spinning Loft (Meza/Greer 2014), Nanogenerator Weave Mill (Wang and Song 2006), Vacuum Arc
Furnace (VAR), Flywheel Storage Ring, Comet Tanker Yard (RS-25 LH2/LOX), Volatile Cracking Plant (ammonia carrier),
Replicator Fabrication Deck (Drexler 1986), Free-Fall Catom Works (Toffoli-Margolus 1991, claytronics).

## For the coordinator

1. **Validator gap** (also in REVIEW_BM): a `PROPERTYSOURCE_CONSTANT` on `PROPERTY_FLAMMABILITY` grows without limit;
   the validator should reject it. BL and BX each still carry one; two live FutureBuildings do too.
2. **Live text**: the round-3 Mirror Furnace Works gives Odeillo as "opened in 1970 ... reflector fifty-four metres
   high"; Wikipedia says operating since 1969 and 48 m high overall (54 m is quoted elsewhere for the mirror; not
   settled here). A later round may check it.
3. Overlaps left as plainly different angles: Wake Shield Epitaxy Works (wafers) vs live Vacuum Lithography Hall
   (chips), Megastrong Drawing Mill (cables) vs live Freefall Alloy Megaworks (bulk metal), Asteroid Retrieval
   Directorate (planning office) vs live NEO Reclamation Dock, Free-Fall Catom Works vs the Earth-only Catom Foundry.

## To be seen in the game

* Whether a good made in one orbital city appears in another orbital city joined by trajectory routes (plot group),
  and in Earth cities - decision 14's open question; a cislunar Solar Fuel Reserve depends on it.
* The eleven gated users switching off (and back on) when their good is lost and regained.
* Comet Tanker Yard: city flammability rises by exactly 10 once (static), not every turn.
* Helium-3 x2 from the Solar Fuel Reserve counted as two.

## Follow-up (2026-11-15, decisions 21 and 22)

* Heavy Frame Works keeps `iMilitaryProductionModifier` 3: its subject is walking war machines, and the modifier
  reaches exactly the walking military units of space (the four space infantry kinds, the Swarm Guardian among them -
  r9-rev-f's reading in REVIEW_BX). Pedia: "hulls of the largest tugs" and "launch cradles" removed; Strategy and
  summary now say "the space infantry and Swarm Guardians, not warships".
* Decision 22: the same per-turn flammability form was fixed in BL (Cool Flame Combustion Laboratory) and BX (The
  Rescue Accord) - see the follow-up sections of REVIEW_BL.md and REVIEW_BX.md.
* Runs: `verify_bi.py` ERRORS 0, WARNINGS 0; `validate_r9.py staging\BI` ERRORS: 0 WARNINGS: 0.
