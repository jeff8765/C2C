# Independent fact-check of the PD Solar System guide (Horizons_PD_CIV4GameText.xml)

Delivered by the fact-check agent to the coordinator on 2026-11-10 (its hand-back to author-PD failed). Saved here verbatim
in substance. Scripts and outputs: this folder (rv*.py, o*.txt). DLL rules were read in both snapshots; they agree wherever
used. Line numbers are the at_2024_09 snapshot unless a file is named.

## PROBLEMS, most serious first

1. **Sol 01 opening, Sol 12 "Starting a game", Hint 4.** "...the game ends inside the Solar System..." / "Keep the Dyson Swarm
   victory enabled, and leave Mastery off if you want the swarm to end the game." Misleading. The stock Space Race victory is
   still live and arrives a whole era earlier: CIV4VictoryInfo.xml VICTORY_SPACE_RACE; CIV4ProjectInfo.xml
   PROJECT_APOLLO_PROGRAM and PROJECT_SS_* have VictoryPrereq VICTORY_SPACE_RACE, and the PROJECT_SS_* parts need enabled
   Transhuman techs (iGridX 118-122; Kardashev is 137). TXT_KEY_PROJECT_SS_ENGINE_PEDIA sends the ship to Alpha Centauri.
   CvGame::testVictory clears other winners only when Mastery is on. The setup advice must also say to untick Space Race
   (and Time, Cultural, Diplomatic etc.).

2. **Sol 12 (whole page) and Sol 09 last paragraph.** The geometry matches MOD\PrivateMaps\C2C_Sol.py, but that file is
   defective and S\mapfix holds two replacement candidates.
   (a) generatePlotTypes() never calls initFractal (crash at plot generation).
   (b) addRivers/addLakes are not overridden, so rivers and lakes are generated over space.
   (c) Uranus/Neptune (250/65 degrees, dist 1.24/1.26) lie off the grid.
   Both candidates (S\mapfix\fallback, S\mapfix\v2) put Uranus in the SW and Neptune in the NE corner, so "Jupiter to the
   north-west and Saturn to the south-east" and "they matter only on maps that contain them" become incomplete. Under v2
   these are false: "about a seventh of the map" (Earth radius 0.60, about 28%), "moons placed at random", "Moons are dice
   rolls... even Titan - can be missing" (fixed bearings), "places space terrain but no space features" (asteroids, rings,
   craters, small moons, Oort cloud are placed), "Venus to the south-west" (250 degrees). Re-check the page against the
   script that ships.

3. **Sol 10 "Build the Matrioshka Brain in the Dyson Sphere city"; Sol 02 "City: the one that holds the Solar Dyson Sphere".**
   Unstated limit. Sphere, Brain and Coordinator are World Wonders (iMaxGlobalInstances 1, no bNoLimit), and C2C caps World
   Wonders per city by culture level: CvCity::canConstructInternal calls isWorldWondersMaxed() (CvCity.cpp l.2137, 2715);
   CIV4CultureLevelInfo.xml iMaxWorldWonders is 1 up to Miniscule, 2 from Fledgling, 3 from Prominent, 4 at Refined.
   Following the advice (plus the Grand Unified Accelerator or Jovian Magnetosphere Power Plant recommended in Sol 11) can
   leave no slot for the Coordinator.

4. **Sol 08.** "a city in open space beside it can still use the terrain", then "Buildings: Aerostat Anchorage, Helium-3 Scoop
   Fleet, Great Red Spot Observatory, Io Sulfur Works, Europan Ocean Drill Station". All five are MapCategoryTypes JOVIAN
   only (FutureBuildings5): the city must itself stand on a body. An open-space city can never build them.

5. **Sol 08, 09, 11, 12: "inside the city's (own) borders".** The test (CvCity::isValidTerrainForBuildings, l.20175) is an owned
   plot within the city's own work area (radius 2; 3 with an iWorkableRadius building, getNumCityPlots l.19524), not
   anywhere in its cultural borders.

6. **Sol 03 "Cores also carry gold upkeep".** Space Colony - Deep Space has no CommerceChanges (no gold cost, and no research);
   the others cost 10/20/50/50/1,000.

7. **Sol 03 "The first four found their city with a special action button, 'Build a city on this plot'".** Ambiguous: there are
   four bullets but six units, and Martian and Venus Settlers use bFound. The button is "Land" (TXT_KEY_MISSION_PLANET_LAND),
   help "Build a city"; the quoted words are only the outcome's Python getDisplay string.

8. **Sol 02 "It needs several cislunar and lunar colonies".** Incomplete: also 5 Commercial Spaceports, 2 Maglev Launchers,
   3 Solar Power Satellites, an Asteroid Mine, a Cislunar Factory, a Lunar Space Port, a Lunar Assembly Plant, three
   manufactured resources and power (PrereqAmountBuildings, ConstructCondition, bPrereqPower).

9. **Small numbers.**
   - Sol 04 "between 2,200 and 2,800": four cores get 2,175.
   - Sol 04/Hint 30 "nearly four times": 3.5x (50 to 100), 3.7x (100 to 200) with FOOD_CONSUMPTION_PER_POPULATION 4 and
     _PERCENT 20.
   - Sol 09: Long-Baseline Array is also allowed by Outer Solar System space and needs a Sunward Relay Mast.

## TRUE ONLY UNDER A CONDITION THE TEXT OMITS
- Sol 07 "not on ice, desert or dunes": these have bFoundCoast 1, so a city can be founded there beside water.
- Sol 05/Hint 3 "fifty to a hundred times": the XML has one value, iHurryCostModifier 10000 = 101x, on 608 of 623 buildable
  space buildings (14 have 0; Lunar Solar Array has 1,000,000). "Fifty" holds only against Earth buildings that carry 100.
- Sol 03/Hint 1 "Every space city automatically receives": doAutobuild uses canConstruct, so the owner needs the core's
  technology.
- Sol 10 "Every ... deep-space city can host a Collector": needs an array terrain owned in the work area. Io, Ganymede,
  Callisto and Enceladus do not count; Kuiper cities need Solar Ordnance.
- Sol 12 "The other map scripts generate Earth only": true of the 25 other .py scripts; the scenario
  C2C-UEM-ByPit2015-V5.5 contains space terrain.

## COULD NOT VERIFY
- Default state of the victory tick boxes ("leave Mastery off").
- Whether resources such as Nanotubes reach cities on other bodies (plot-group rules not read).
- Whether the Brain's free technology can be spent on Kardashev Ascension.
- "not offered under Play Now" and on-screen button labels (exe behaviour).

## CORRECT
About 420 statements (a rough tally, not a logged count) plus all 189 link targets (exist, technology enabled, text
matches). This includes the percentage rule and its research exception, the cylinder scaling 2/2/3/5/7/9/11/13 (NOTE: the
installer now removes that scaling - see the coordinator's message), Collector eligibility, the food ladder, settler
requirements, the Mastery override and every compass bearing of the current script.
