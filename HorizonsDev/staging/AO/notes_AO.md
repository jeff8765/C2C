# Batch AO - Outbound, part 1 (round 6 "Atlas")

Six World Wonders that look and reach beyond the Solar System, and 15 one-time "the report comes back" events. Pure
XML, no Python, no units (the worldships are batch AX). Nothing existing is edited.

| file | content |
|---|---|
| `Modules\Horizons\Horizons_AO_CIV4BuildingInfos.xml` | 6 `BUILDING_HZ_*` World Wonders |
| `Modules\Horizons\Horizons_AO_CIV4EventTriggerInfos.xml` | 15 `EVENTTRIGGER_HZ_AO_*` |
| `Modules\Horizons\Horizons_AO_CIV4EventInfos.xml` | 45 `EVENT_HZ_AO_*_1..3` |
| `XML\GameText\Modules\Horizons\Horizons_AO_CIV4GameText.xml` | 93 keys |
| `art_AO.tsv` | 6 icon + 6 splash + 15 event rows |
| `_work\gen_ao.py` | single source of truth; `python gen_ao.py [--table]`; self-check of word bands and choice rules |
| `_work\verify_ao.py` | independent checker of the written files against the live mod (see its docstring) |

Validator: `python tools\hz_validate.py staging\AO` -> `ERRORS: 0   WARNINGS: 0`. `verify_ao.py` -> all checks
passed. Whole tree (`staging`): 265 errors / 186 warnings at the time of writing, none naming an AO Type, key or file
(the other round-6 batches are still being written); no Type or text-key collision with any staged batch.

## Wonders

House style of space World Wonders (FB10 / OW): `iHurryCostModifier` 10000, ratings 3/0/1/2, `iConquestProb` 100,
`iAsset` 20, `fVisibilityPriority` 1, no `bNukeImmune`, cost ending in 55 and rising with the column (OW: x117 31,755,
x124 34,255, x130 36,755). Every wonder needs its colony core in the city and a vicinity gate that puts it where the
real thing would be. No ObsoleteTech (events hang on them). Only live, non-Horizons Types are referenced (the batch
validator cannot see installed Horizons Types; a first draft gave the Sailbeam a bonus on the round-2 Lightsail
buildings and was changed for that reason).

| wonder | tech (x) | cost | where | effect |
|---|---|---|---|---|
| The Lunar Ark | Cryonics (113) | 30,255 | Luna: Space Colony - Lunar Base in the city, `TERRAIN_LUNAR_RILLE` in reach (rilles = collapsed lava tubes; 12 percent of Luna's plots) | +2 health in all cities; +1 food per citizen in its city; +6 research on every Panspecies Gene Bank and Orbital Genome Vault; +40 culture, disease -10 |
| Starshade Flotilla | Optronics (114) | 30,755 | cislunar: Space Colony - Cislunar + Cislunar Telescope in the city | +12 research on every Cislunar Telescope, Deep Space Telescope and Lunar Observatory you own; +0.5 research per citizen; +20 culture, 2 scientist slots |
| Sailbeam Array | Solar Ordnance (121) | 33,255 | deep-space colony, `TERRAIN_MERCURY` in reach (Forward's lasers orbit near Mercury) | +1 gold per citizen (beamed freight); +20 gold +10 research on every Magsail Tug Flotilla, +10 research +5 espionage on every Cislunar Beam Director Array; +30 culture |
| Project Daedalus | Nuclear Pulse Propulsion (122) | 33,755 | deep-space colony, `TERRAIN_JUPITER` in reach (its helium-3 came from Jupiter) | +1 production per citizen; 2 free Great Engineer specialists; +30 culture; +5 gold +5 research on every Helium-3 Scoop Fleet and Helium-3 Separation Plant |
| Oort Relay Chain | Fusion Spacecraft (126) | 34,755 | deep-space colony, `FEATURE_OORT_CLOUD` in reach (C2C_Sol puts it on every outermost plot) | +10 research +5 espionage in every deep-space colony you own; +0.5 research and +0.5 espionage per citizen; +30 culture, +2 sight |
| Solar Gravitational Lens Telescope | Planet Scanning (132) | 37,755 | deep-space colony, `TERRAIN_TRANSNEPTUNIAN_SPACE` in reach (550 AU and beyond) | +1.5 research per citizen and +25 percent research in the city; 2 free Great Scientist specialists; +40 culture |

Names: "Frozen Ark" (working title) became **The Lunar Ark**: the real off-planet proposal has that name (Thanga 2021),
and "The Frozen Ark" is the name of a real UK charity (2004) - a brand-like name the guide asks to avoid. "Daedalus
Starprobe" became **Project Daedalus**, the study's real name ("Daedalus" alone is a Cultures hero unit). Checked
against `names_existing_r6.tsv`: no Type or display-name clash. Existing genome content (Svalbard Global Seed Vault,
Orbital Genome Vault, Panspecies Gene Bank, Earth BioGenome Project) is built on, not duplicated: the Ark rewards
two of them.

Magnitudes (reworked after review B, AO-3): the orbital wonders carry a per-citizen share, the round-3 megacity
standard (`YieldPerPopChanges` / `CommercePerPopChanges`, hundredths per citizen; OW: Noordung's Wheel 100 research,
Droplet Curtain 100 production, Monument 150 culture). Each wonder gets a different kind, so the batch does not become
six research wonders: Daedalus +1 production, Sailbeam +1 gold, Oort Relay +0.5 research +0.5 espionage, Starshade
+0.5 research (its main reason stays the telescope network), the SGL +1.5 research on top of +25 percent (the flagship
research wonder, x132). At the guide's ~340 citizens late in Stellar that is +340 production, +340 gold, +170 / +170,
+170 and +510 research before modifiers. The Lunar Ark stands in a Luna surface colony and its main reason stays
empire-wide (+2 health everywhere = OW's Dyson Tree Grove / Coriolis Clinic); its city share is +1 food per citizen
(seed strains for the lunar farms; by ROUND3's rule of thumb about 2.4 more citizens of ceiling per food per
citizen). Flat yields are now culture only (20-40); the flat research and production of the first draft are gone.
The per-building bonuses stay (OW's Habitat Registry +6-8 per building). The SGL's +25 percent copies FB10's Halo
Orbit Observatory and Heliopause Beacon (+15).

Great people (review B, AO-1): great-person UNITS are `MAPCATEGORY_EARTH` and a space city cannot let them out, so no
space wonder has `GreatPeopleUnitType` any more. The SGL and Daedalus instead get two free GREAT specialists of their
kind (`FreeSpecialistCounts` SPECIALIST_GREAT_SCIENTIST / _ENGINEER: `CvCity::processBuilding` loops every specialist
type, `CvCity.cpp` 4759-4765; no live building uses a great specialist there yet, so watch the first one in game).

## Events

Pattern (ENGINE_FACTS D16, ROUND4/5 rules): `bPickCity 1` + `BuildingsRequired` = exactly one wonder +
`iNumBuildings 1` - the picked city is the wonder's city, so the popup, the city effects and the free great person
land there; `AndPreReqs` one later tech ("the news needs years"); not recurring; `iPercentGamesActive` 100;
**paced** (lead's decision on review B AO-2): `iWeight` -1 (tested every turn, outside the random lottery) and
`PythonCanDo` `hzAtlasStoryTurn`, batch AY's stateless pacer in HzAtlas: a report fires only on its own turn slot,
`gameTurn % 30 == (rank * 2) % 30`, rank = its position in the trigger file. The file is written in story order
(`STORY_ORDER` in gen_ao.py): Voyager at the heliopause, Pluto, the child's question, the census of worlds, K2-18 b,
Proxima, the Lunar Ark, Alpha Centauri A, the carrier wave, the overtaken Voyager, the comet census, the Bracewell
search, the heliosphere, the lens image, Barnard's Star - so reports that become possible together (as at install in
the player's late game) arrive two turns apart in that order. Every trigger keeps a choice that can always be applied
(no gold, culture, tech or anger), which a -1 trigger needs: it is only marked fired when a choice is applied. With a
-1 weight a report arrives within 30 turns of its wonder and tech both being there, so a wonder built long after the
tech brings its news almost at once; texts were checked for that: HELIOPAUSE no longer says "thirty-five years after
launch", PROXIMA_FLYBY and BARNARD_FLYBY state the mission's flight and signal times ("after some twenty-one years in
flight ... the signal took four years more", "after half a century of flight and six years more") instead of a time
since launch, and the rest have no time anchor (the downlink, the season of observing, the half-year integration are
all short). No gate was added. no
`ObsoleteTechs` (no tech percent anywhere, so the Kardashev overflow guard is not needed); three choices of three
different kinds, all free of gold; the one with anger (the sensational headline) is never the only option.
Effects only: culture burst + festival turns, a permanent research bonus on the trigger's own wonder in that city
(`BuildingExtraCommerces`, safe: the trigger requires exactly that building and fires once), permanent city
happiness, a great person, one golden age. Great persons (review B, AO-1): a great-person UNIT only where the
wonder is an Earth building - Voyager Program, Kepler and Interstellar Probe are all `MAPCATEGORY_EARTH`
(HELIOPAUSE_3, CENSUS_OF_WORLDS_3, CARRIER_WAVE_3); where the wonder stands in space - Heliopause Beacon and Daedalus
(SOLAR_SYSTEM), Starshade (CISLUNAR), Lunar Ark (LUNAR) - the choice grants a free GREAT specialist of that kind in
the city instead (HELIOSPHERE_SHAPE_3, ALPHA_CEN_A_3, SEEDS_RETURNED_3: one Great Scientist; BARNARD_FLYBY_3: two
Great Engineers). `CvCity::applyEvent` (`CvCity.cpp` 18704-18710) applies `FreeSpecialistCounts` of any specialist
type; installed precedent: round 5's SB events grant SPECIALIST_GREAT_MERCHANT. verify_ao.py now fails any unit grant
whose wonder is not Earth-only. Not used: `iTechPercent`, `Tech`, `iFood*`,
`BuildingExtraHappies/Healths`, population, follow-ups, Python. Sizes by era as OE / QA: Information-era wonders 2,000-4,000
culture, +15-25 research, +3 happy; Transhuman 6,000-8,000, +100-150, +4; Stellar 15,000-25,000, +300-400, +5-6.

| event | hangs on | tech gate (x) | why reachable | choices |
|---|---|---|---|---|
| AO_HELIOPAUSE | Voyager Program (core-P2K WW, Earth, x87) | Nanotech Lifestyle (99) | Earth wonder, no ObsoleteTech, no replacement; Voyager 1 crossed 35 years after launch | 2,500 culture + 10 festival / +20 research on the wonder / free Great Scientist |
| AO_PLUTO_DOWNLINK | New Horizons (P2K WW, Earth, x88) | Asteroid Belt Probes (95) | same; flyby 9.5 years after launch, downlink 15 months | 2,500 culture + 8 festival / +20 research / +3 happy |
| AO_CENSUS_OF_WORLDS | Kepler Space Telescope (P2K WW, Earth, x88) | Machine Learning (92) | same; Kepler planets found by neural networks | 2,500 culture + 5 festival / +20 research / free Great Scientist |
| AO_ARGUED_SIGNATURE | James Webb Space Telescope (P2K WW, Earth, x88) | Genesis Biology (98) | Earth, no ObsoleteTech; NOTE: has `ReplacementBuildings` Pollution (Blackened Skies) - in a city that heavy pollution has blackened, the wonder is inactive and the event cannot fire there | +3 happy / +25 research / 4,000 culture + 10 festival but 3 anger (the over-sold headline) |
| AO_CHILDS_QUESTION | SETI Program (core WW, Earth, x79) | Exoplanet Discovery (88) | Earth, no ObsoleteTech | +3 happy / 2,000 culture + 6 festival / +15 research |
| AO_PROXIMA_FLYBY | Breakthrough Starshot (core WW, Earth, x97) | Transhuman Lifestyle (110) | Earth, no ObsoleteTech; 21 years of flight at 0.2 c + 4.2 years of signal (text: "a quarter of a century ago") | 8,000 culture + 15 festival / +100 research / golden age |
| AO_CARRIER_WAVE | Interstellar Probe (P2K WW, Earth, needs Starport, x114) | Galactic Lifestyle (123) | Earth, no ObsoleteTech; its own pedia describes a Proxima flyby probe | +4 happy + 10 festival / +100 research / free Great Engineer |
| AO_HELIOSPHERE_SHAPE | The Heliopause Beacon (FB10 WW, deep space, x132) | Stellar Computing (134) | SOLAR_SYSTEM, no ObsoleteTech; its pedia sits it on the boundary | 20,000 culture + 15 festival / +300 research / free Great Scientist specialist |
| AO_BRACEWELL_NULL | Bracewell Probes (P2K WW, deep space, x131) | Astroanthropology (132) | SOLAR_SYSTEM, needs Deep Space Bishop Ring, no ObsoleteTech | 15,000 culture + 10 festival / +5 happy / +300 research |
| AO_SEEDS_RETURNED | The Lunar Ark (AO, x113) | Gaia Ecology (116) | new | 6,000 culture + 10 festival / +100 research / free Great Scientist specialist |
| AO_ALPHA_CEN_A | Starshade Flotilla (AO, x114) | Photonic Satellites (117) | new | 6,000 culture + 10 festival / +100 research / free Great Scientist specialist |
| AO_VOYAGER_OVERTAKEN | Sailbeam Array (AO, x121) | Galactic Lifestyle (123) | new | 8,000 culture + 15 festival / +150 research / +4 happy |
| AO_COMET_CENSUS | Oort Relay Chain (AO, x126) | Planet Scouting (130) | new | 15,000 culture + 15 festival / +300 research / +5 happy |
| AO_ANOTHER_EARTH | Solar Gravitational Lens Telescope (AO, x132) | Stellar Computing (134) | new; image reconstruction is a computing problem | 25,000 culture + 20 festival / +400 research / +6 happy |
| AO_BARNARD_FLYBY | Project Daedalus (AO, x122) | Stellar Engine (135) | new; Stellar Engine is a mandatory step to Kardashev Ascension, so every winning civilization gets there | 25,000 culture + 20 festival / +400 research / 2 free Great Engineer specialists |

Not used: the Encyclopedia Galactica (its live pedia was de-galaxied into a general archive; no honest report fits it
that another wonder does not tell better) and the ATLAST telescope.

## Hard science - what each text claims and the source

All checked against a current source (web, 2026-11-13) unless marked "from memory".

* Proxima b: confirmed 2016 (Anglada-Escude et al., Nature). Text: "confirmed in 2016", "probably" tidally locked, the
  picture cannot tell air or water. Starshot plan (2016): gram-scale chips, a fifth of light speed, ~20 years.
* Voyager 1 heliopause 25 Aug 2012 (plasma about 40 times denser, Gurnett et al. 2013), Voyager 2 5 Nov 2018.
* Voyager 2 silence 21 Jul - 4 Aug 2023, carrier caught by Canberra 1 Aug, the "interstellar shout" (NASA, CSIRO).
* New Horizons: Pluto flyby 14 Jul 2015, last flyby data on Earth Oct 2016 (from memory: 25 Oct 2016, NASA release),
  Sputnik Planitia uncratered, water-ice mountains, layered blue haze.
* Exoplanet count: NASA archive passed 6,000 confirmed on 17 Sep 2025; Kepler over 2,600; Kepler-90i found by a neural
  network (2017).
* K2-18 b: confirmed planet; methane robust; the DMS hint (Madhusudhan et al. 2023, 2025) disputed by several
  reanalyses (Schmidt et al., Taylor, Welbanks et al., Luque et al. 2025). Text: "a possible biosignature, still argued
  over"; DMS "comes almost only from living things" on Earth (it was also found in comet 67P in 2024, hence "almost").
* SETI: Project Ozma 1960; the Wow! signal 1977, never repeated. No signal claimed anywhere in the batch.
* Alpha Centauri A: JWST/MIRI candidate (Aug 2024 data, published Aug 2025, Beichman, Sanghi et al.), about Saturn mass,
  not re-detected in Feb / Apr 2025 - text calls it a candidate and has the in-game starshade confirm it (a plausible
  outcome, not a stated fact of today).
* TRAPPIST-1 e: confirmed 2017 (Gillon et al.), about 40 light-years. The lens image shows "seas and land, perhaps, or ice
  and bare rock: the colours alone cannot say" - nothing stated as found.
* Barnard's Star: Barnard b (Gonzalez Hernandez et al. 2024) and three more (Basant et al. 2025, ApJL 982 L1): four
  sub-Earth planets, periods 2.3-6.7 days, none in the habitable zone (10-42 days). The 2018 super-Earth candidate
  was refuted; van de Kamp's planets, which made it the Daedalus target, never existed.
* Bracewell 1960 (Nature); searches of Earth-Moon Lagrange points found nothing (Freitas and Valdes 1980, from memory).
  The event is an honest null result.
* Heliosphere shape: comet tail vs bubble (Dialynas et al. 2017, Cassini) vs croissant (Opher et al. 2015/2020). The
  event's map "fits none of them neatly" - no side is declared right.
* Oort cloud: Opik 1932, Oort 1950; hundreds of billions to trillions of bodies (estimates); occultation detection of a
  1.3 km Kuiper-belt object (Arimatsu et al. 2019) as the method.
* Svalbard: opened 2008, over a million samples; first withdrawal 2015 by ICARDA after leaving Aleppo.
* Lunar Ark: Jekan Thanga et al., IEEE Aerospace Conference, March 2021; 6.7 million species; lava tubes; -180 C
  seeds, -196 C animal cells; solar power.
* Starshade: Spitzer 1962 occulter idea (from memory, widely cited); Webster Cash, Nature 442 (2006) 51-53, petal-shaped
  occulter, New Worlds Observer; later NASA studies (Exo-S, Starshade Rendezvous, HabEx) of tens of metres and tens of
  thousands of kilometres.
* Daedalus: BIS 1973-1978, led by Alan Bond; 250 deuterium / helium-3 pellets a second ignited by electron beams;
  54,000 t; ~3.8 years of thrust; 12 percent of c; Barnard's Star 5.9 ly in ~50 years; 18 sub-probes; helium-3 from
  Jupiter by aerostat factories (the pellet rate, electron beams, magnetic nozzle, 54,000 t and Jupiter mining are from
  memory of the 1978 JBIS supplement and its standard summaries; the web summaries checked confirm 1973-78, Bond, 12
  percent, 50 years and 18 sub-probes).
* Sailbeam: Forward 1962 and 1984 (lasers near Mercury, ~1,000 km Fresnel lens - from memory of the 1984 J. Spacecraft
  paper); Jordin Kare, NIAC 2001 workshop and 2002 Phase I report "High-Acceleration Micro-Scale Laser Sails for
  Interstellar Propulsion"; Breakthrough Starshot 2016.
* Solar gravitational lens: focus from about 548-550 AU (Maccone); Eshleman, Science 1979 (from memory, the standard
  first reference); FOCAL (Maccone, proposed to ESA 1993); Turyshev and Toth, NIAC Phase I 2017 / II 2018 / III 2020,
  image reconstruction over months.
* Oort Relay: Voyager 1 about 160 bits per second to 70 m dishes. The relay chain itself is presented as an applied idea,
  not as a named proposal; Maccone's lens "radio bridge" is cited as the related real work.

Text checks (verify_ao.py): popup bodies 82-95 words and name the city; pedias 151-159 words; ASCII; no percent sign;
no "alien", "faster than light", "decoded", "first contact" ...; every named exoplanet is called confirmed or
candidate in the same text.

## Fact-check fixes (facts-misc, `review_parts\R6_facts_misc.md` section AO, 2026-11-13), all applied in gen_ao.py

1. AO_HELIOPAUSE: "the older Voyager" -> "the farther Voyager" (Voyager 2 launched first, 20 Aug 1977); "plasma
   instrument" -> "plasma-wave receiver" (Voyager 1's plasma science instrument failed in 1980; the plasma-wave
   instrument heard the oscillations in 2013).
2. SGL pedia: Viktor Toth is not at JPL -> "Slava Turyshev of NASA's Jet Propulsion Laboratory and the Canadian
   physicist Viktor Toth" (one phrase shortened to stay within 160 words).
3. AO_PROXIMA_FLYBY: "Twenty years ago" -> "A quarter of a century ago" (21 years of flight + 4.2 of signal).
4. AO_ANOTHER_EARTH: a months-long integration cannot show clouds moving between images -> "Pale patches blur where
   clouds would be; beneath them darker shapes stay where they are."
5. Sailbeam pedia: Mercury lasers and the 1,000 km lens are from Forward's 1984 paper; 1962 was only the first
   suggestion of laser-pushed sails.
6. AO_CARRIER_WAVE: "a few degrees" -> "two degrees".
7. **Open: Alpha Centauri A.** JWST was scheduled to re-observe the candidate in August 2026; no result was published
   at fact-check time. The texts ("candidate", not seen again in 2025) are right today. Re-check before release: a
   confirmation or a null result changes `AO_ALPHA_CEN_A_1` (and the AX Alpha Centauri pedia).

## Review B decisions (`review_parts\R6_review_B.md`, 2026-11-13), all applied in gen_ao.py

* AO-1 (major): great-person units only in Earth wonder cities; free great specialists in space cities (events and
  the SGL / Daedalus themselves). Details in the Wonders and Events sections.
* AO-3: per-citizen shares on the orbital wonders, flat research and production dropped, Daedalus strategy now
  "production that grows with every citizen" instead of "strong production"; all six strategy lines rewritten.
* AO-4: the Alpha Centauri A texts no longer state as present fact that the real 2024 candidate is confirmed: the
  body tells that Webb first glimpsed a candidate in August 2024 and that it was hard to see again, then "Our shades
  have now caught it twice ... Our astronomers call it confirmed"; the world news says "the starshades have seen the
  candidate giant of Alpha Centauri A again, twice, and their astronomers now call it confirmed". True whatever the
  August 2026 JWST observation shows.
* AO-5: accepted (JWST event dies where Blackened Skies replaces the telescope).
* AO-2: superseded by the lead's pacing decision - all 15 reports are `iWeight` -1 + `PythonCanDo hzAtlasStoryTurn`,
  written in story order (see Events). verify_ao.py requires both. AY's core patch now defines `hzAtlasStoryTurn`;
  `hz_validate staging\AO` is clean again (0 / 0).

## Things I am not sure about

1. **JWST replacement (review B, AO-5: accepted by the lead).** `BUILDING_JAMES_WEBB_SPACE_TELESCOPE` lists
   `ReplacementBuildings` Pollution (Blackened Skies); in such a city the event cannot fire. Kept on Webb.
2. **Gate reachability on the real map.** Mercury and Jupiter vicinity assumes a deep-space colony can be founded on or
   next to those bodies (the colony-core rules of ROUND3_GUIDE say the giants' cloud tops, moons and Mercury are
   deep-space colonies). The Oort gate needs a colony at the map rim (every outermost plot carries the feature). Not
   tested in the game.
3. **Magnitudes against the player's real game** (3.25M research a turn): now carried by per-citizen shares (review B,
   AO-3), per-building bonuses, +25 percent, health in every city and great specialists. Free GREAT specialists from a
   building (SGL, Daedalus) have no live precedent: the engine path is generic, but look at the first one in game.
4. **Pacer dependency.** The reports need batch AY's `hzAtlasStoryTurn` (name and behaviour confirmed final by
   author-AY, 2026-11-13: stateless, `gameTurn % 30 == (rank * 2) % 30` for `EVENTTRIGGER_HZ_AO_*`, rank = file order;
   an error inside it, or an unimportable HzAtlas, returns True and is logged once; on False the DLL deletes the
   trigger data at once, `CvPlayer.cpp` 21320 / 21341, so no leak). Only if the wrapper itself were missing from
   CvRandomEventInterface.py would the exe's call return False and no report fire. AO must ship with AY's core patch
   (`staging\AY\_work\apply_core_patch_ay.py`, which defines the wrapper; staged 2026-11-13). With it staged,
   `hz_validate staging\AO` is `ERRORS: 0   WARNINGS: 0`.
5. **From-memory facts** listed above (Daedalus engineering details, Forward's lens size, Eshleman 1979, Spitzer
   1962, Freitas and Valdes 1980, NH last-data date) - widely published, but not re-read today.
6. Sailbeam's tech Solar Ordnance is a weapons tech; chosen on purpose (same lasers), and the pedia says so.

## Core-file changes needed

None by AO itself; the pacer `hzAtlasStoryTurn` comes with batch AY's CvRandomEventInterface.py patch.
