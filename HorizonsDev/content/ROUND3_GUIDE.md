# Horizons, round 3 "Orbitals" - guide for content authors

You are adding content to **Caveman2Cosmos (C2C)**, a very large Civilization IV: Beyond the Sword mod, as part of an
add-on module called **Horizons**. Rounds 1 and 2 (242 buildings and wonders, trade goods, events, units, projects,
leaders, guide pages, about 560 painted pictures) are installed and load cleanly in the real game.

Round 3 has one subject: **orbital cities** - cities that float in space instead of standing on a planet or moon.
The player's design thesis for this mod: most of the Sun's energy never hits a planet, so by the end of the game far
more people should live in free-flying habitats than on any world, and the game needs content to match.

Read first, in this order: this file, `content\ROUND2_GUIDE.md` (paths, ground rules, art request format - all still
binding), `content\AUTHOR_GUIDE.md` (file skeletons, naming, text rules), and the three memory files named in the
round-2 guide (engine facts). `HZ` = `<mod root>\HorizonsDev`, `MOD` = the mod root (read-only for you).

## The setting

The game ends inside the Solar System (no interstellar travel; the last era is called Stellar, tech columns x123-x137;
Transhuman is x110-x122, Nanotech x99-x109). The victory is a Dyson Swarm. Cities exist on Earth, on Luna, Mars, Venus
and Titan (surface colonies) and in open space.

**What an orbital city is, in engine terms.** Every city gets buildings according to the map categories of the terrain
it stands on:

| city | founded on | category | auto-built core |
|---|---|---|---|
| cislunar habitat | `TERRAIN_CISLUNAR_SPACE` (near-Earth space) | `MAPCATEGORY_CISLUNAR` | `BUILDING_SPACE_COLONY_CISLUNAR` (x100) |
| deep-space colony | open space (`TERRAIN_INNER_SOLAR_SYSTEM`, `_OUTER_SOLAR_SYSTEM`, `_TRANSNEPTUNIAN_SPACE`) and the small bodies (Mercury, asteroids, the giants' cloud tops and moons, Kuiper objects) | `MAPCATEGORY_SOLAR_SYSTEM` | `BUILDING_SPACE_COLONY_DEEP_SPACE` (x111) |

**"Orbital building" in this round = `MapCategoryTypes` listing exactly `MAPCATEGORY_CISLUNAR` and
`MAPCATEGORY_SOLAR_SYSTEM`** (33 live buildings already do that). Luna, Mars, Venus and Titan surface colonies
(`LUNAR`, `MARTIAN`, `VENUSIAN`, `TITANIC`) are deliberately left out: they are planets, not orbits. Do not use
`MAPCATEGORY_JOVIAN` (it means all outer giants and their moons) and never create a new colony core.
A building for one zone only (near-Earth space, the inner system near the Sun, the belt, the outer dark) lists the one
category and may add a vicinity gate: `PrereqOrTerrain` tests the plots a city can work, not the city's own plot
(shape in `c2c-xml-validation-gotchas.md`); `PrereqOrFeature` does the same for features (`FEATURE_ASTEROIDS`,
`FEATURE_PLANETARY_RING`, `FEATURE_OORT_CLOUD`, `FEATURE_SEDNOID`, `FEATURE_SMALL_MOON`).

What is already there for orbital cities (do not duplicate; build on it): about 440 buildings, among them
Cislunar / Deep Space O'Neill Cylinder (x115, they also widen the city's work radius to 3), Deep Space Bishop Ring
(x124), Deep Space McKendree Cylinder (x132), Freefall Torus Habitat, Cislunar Arcology Torus, L5 Colony, Halo, The
Clarke Ring, The Grand Skyhook Terminus, The Lagrange Concord, The Free-Fall Olympiad, Energy Beam Network, Power
Beaming Relay, Cislunar Solar Array, Swarm Collector Station (x133), Swarm Computation Relay (x134), Solar Dyson
Sphere, Solar Matrioshka Brain, Dyson Swarm Coordinator (victory). Complete lists with Types, techs and terrain gates:
`HZ\content\r3\orbital_buildings_now.tsv` (every live building an orbital city can build today) and
`HZ\survey\all_building_names.txt`. To see what any live building does, run
`python "HZ\content\r3\showb.py" <TYPE or name fragment> ...` (prints its effect tags compactly; takes ~40 s).

Tile improvements in open space today: Space Solar Array and Cislunar Expansion Module (cislunar space), Solar
Concentrator, Solar Trading Post, Satellite Station -> Arcology Moon (inner / outer / trans-Neptunian space), built by
`UNIT_SOLARSAIL_WORKER`, `UNIT_MAGSAIL_WORKER`, `UNIT_NANOWORKER`. Space settlers do not use `bFound`: they found
through a Python outcome mission (see `UNIT_CISLUNARSETTLER` and `UNIT_ONEILLSETTLER` in
`MOD\Assets\Modules\Pepper2000\P2K_CIV4UnitInfos.xml`).

## The new mechanic of this round: people are the resource

Orbital cities become **population-driven megacities**. The coordinator's batch **OH** (habitat hulls and districts)
carries the numbers; your content may use the same tags and may require or reward OH buildings.
All of these are read by this exact DLL (`HZ\engine\c2c\Sources\CvBuildingInfo.cpp`, `CvCity.cpp`) and are accepted by
the validator even where no live building uses them yet:

| tag | meaning (verified in the DLL source) |
|---|---|
| `<YieldPerPopChanges><iYield>F</iYield><iYield>P</iYield><iYield>C</iYield></YieldPerPopChanges>` | hundredths of food / production / commerce **per citizen** of the city (100 = +1 per population). Flat: not multiplied by percent modifiers. |
| `<CommercePerPopChanges>` four `iCommerce` (gold, research, culture, espionage) | hundredths per citizen. IS multiplied by the city's commerce modifiers. |
| `<iHappinessPercentPerPopulation>N`, `<iHealthPercentPerPopulation>N` | +N percent of the city's population as happiness / health (live values 5 to 50) |
| `<SpecialistCounts>` / `<FreeSpecialistCounts>` | specialist slots / free specialists (live, common) |
| `<LocalSpecialistYieldChanges><LocalSpecialistYieldChange><SpecialistType>..</SpecialistType><YieldChanges>` three `iYield` | extra yield per specialist of that type **in this city only** (`SPECIALIST_CITIZEN` works) |
| `<LocalSpecialistCommerceChanges><LocalSpecialistCommerceChange><SpecialistType>..<CommerceChanges>` | same for commerce |
| `<NewCityFree>` boolean expression | the building is put into every newly founded city of the owner where the expression holds and the building could be built there (map category etc.); see the 91 live uses, e.g. `<Has><GOMType>GOM_TECH</GOMType><ID>TECH_X</ID></Has>` |
| `<ImprovementFreeSpecialists>` | free specialists per improvement of a type inside the city's work radius (8 live uses) |
| `<iPrereqPopulation>N` | CONTINUOUS requirement: the finished building switches off whenever the city is below N. Never put it on anything that feeds or houses people (a city that dips under the line loses the food and collapses further). |
| `<ConstructCondition><Greater><AttributeType>ATTRIBUTE_POPULATION</AttributeType><Constant>N</Constant></Greater></ConstructCondition>` | ONE-TIME requirement: the city needs more than N population to build it; the finished building stays for good. **Use this form for "needs a big city"** (inside `<And>` together with `<Has>` terms if you need both). Accepted by the validator; no live building uses `Greater` here yet, the coordinator tests it in the game. |
| `<PrereqAmountBuildings>` | "N of building X in the empire"; N grows with world size unless `<bForceNoPrereqScaling>1` |
| `<GlobalBuildingExtraCommerces>` | +commerce on every building of a type the player owns (live: L5 Colony gives +5 gold per Cislunar O'Neill Cylinder) - this is how an effect scales with the NUMBER of orbital cities |

Scale to keep in mind: an orbital megacity is meant to hold about 50 citizens at the end of Nanotech, 130 at the end
of Transhuman, 340 late in Stellar and 450 with the capstone tech (Earth cities: 120-150; surface colonies 200-280).
So `+100` (one per citizen) of anything is +340 late in the game; a percent-per-population effect of 10 is +34.

## OH roster (coordinator's batch - you may reference these Types; they will exist)

Hull chain (each needs the one before it in the city): `BUILDING_HZ_BERNAL_SPHERE` (x104 Planetary Manufacturing),
`BUILDING_HZ_STANFORD_TORUS` (x108 Orbital Flight), `BUILDING_HZ_CYLINDER_ARCHIPELAGO` (x119 Asteroid Extraction),
`BUILDING_HZ_HABITAT_CONSTELLATION` (x124 Colony Arcology), `BUILDING_HZ_HABITAT_BELT` (x130 Planet Cracking),
`BUILDING_HZ_SUNWARD_HABITAT_SHELL` (x133 Astroengineering).
Life support chain: `BUILDING_HZ_SLAG_SHIELD_SHELL` (x103), `BUILDING_HZ_RADIATOR_VANE_ARRAY` (x106),
`BUILDING_HZ_COMET_CISTERN` (x112), `BUILDING_HZ_WILDERNESS_CYLINDER` (x124), `BUILDING_HZ_ECOPOIESIS_CORE` (x132).
Districts (per-citizen yields): work `BUILDING_HZ_SPINDLE_WORKSHOPS` (x102), `BUILDING_HZ_ZERO_G_ASSEMBLY_HALLS` (x113),
`BUILDING_HZ_SWARM_FABRICATION_COMMONS` (x129); minds `BUILDING_HZ_RING_COLLEGES` (x105),
`BUILDING_HZ_FREEFALL_INSTITUTES` (x114), `BUILDING_HZ_SWARM_ACADEMY` (x134); markets `BUILDING_HZ_RING_BAZAAR` (x102),
`BUILDING_HZ_INTER_HABITAT_EXCHANGE` (x116), `BUILDING_HZ_SWARM_BOURSE` (x126); culture
`BUILDING_HZ_SUNWARD_PROMENADE` (x110), `BUILDING_HZ_AXIAL_PARK` (x113), `BUILDING_HZ_FESTIVAL_OF_A_THOUSAND_HULLS` (x127);
civic `BUILDING_HZ_HABITAT_ASSEMBLY_HALL` (x111), `BUILDING_HZ_HULL_WARDEN_NETWORK` (x120),
`BUILDING_HZ_HABITAT_LEAGUE_CHAMBER` (x127); citizens `BUILDING_HZ_OPEN_WORKSHOPS` (x109),
`BUILDING_HZ_VOCATION_EXCHANGE` (x116), `BUILDING_HZ_POSTHUMAN_GUILDS` (x131).
All are ordinary buildings for both orbital categories. Other batches of this round: OW wonders, OP power beaming and
trade goods, OT tile improvements, OU units, OE events. Reference another batch's Types only where your brief says so.

## House rules for space content (differences from the Earth batches of rounds 1 and 2)

* `iHurryCostModifier` **10000** on every space building and space unit (space content cannot be bought with gold).
* Costs (hammers) end in 55 and follow the FutureBuildings house style: Nanotech 4,555-5,955, Transhuman 5,955-8,855,
  Stellar 10,855-15,255 for ordinary buildings; National Wonders 20,255-26,255; World Wonders 27,255-38,255, rising
  with the tech column. Megastructures may cost more where the brief says so. Ordinary buildings: the four
  `iCost*Modifier` ratings 1/1/1/1 and `<iConquestProb>66`; National Wonders `iCostCountModifier` 0 and
  `iCostMaterialsModifier` 0, `<iMaxPlayerInstances>1`, `<bNeverCapture>1`; World Wonders `<iMaxGlobalInstances>1`,
  `<iConquestProb>100`, `<iAsset>20`, `bNukeImmune` as live space wonders have it.
  Copy the shape of live space entries: `MOD\Assets\Modules\FutureBuildings\FutureBuildings10_CIV4BuildingInfos.xml`
  (wonders) and `FutureBuildings12_...` (ordinary), and the staged `HZ\staging\IG` batch.
* The validator's cost-table rule only binds Earth buildings; for an Earth building take the cost it asks for.
* Every building has `<Strategy>` text, `Flavors`, and an art request. Wonders have `MovieDefineTag` and a splash request.
* Effects stay inside the envelope of live content of the same era - look at three or four live space buildings near
  your tech column with `showb.py` before fixing numbers. Space wonders in this mod are strong (hundreds of commerce);
  ordinary FutureBuildings are modest. When unsure, be slightly weaker.
* Sol only, science not magic: real proposals and physics-respecting extrapolation (rotation for gravity, mirrors for
  light, radiators for heat, mass for shielding). No aliens, no faster-than-light, no wormholes, no names from
  novels, films or games (real engineers, studies and published concepts are fine and welcome: O'Neill, Bernal,
  Tsiolkovsky, Noordung, Cole, Dyson, Forward, Lofstrom, Aldrin, Glaser, Globus, Janhunen ...).
* Pedia text for a real proposal: who proposed it, when, what it is, why it matters - accurate, 90-160 words. For an
  extrapolated building: 60-110 words of concrete, plausible description. Never claim an imagined thing was built.
* No changes to existing files. If something needs one, describe it in your notes; the coordinator decides.

## Validate

    python "HZ\tools\hz_validate.py" "HZ\staging\<BATCH>"      (your batch)
    python "HZ\tools\hz_validate.py" "HZ\staging"              (whole tree, before you report: name clashes across batches)

`ERRORS: 0` is required. An error "unknown building BUILDING_HZ_..." for an OH Type listed above is expected until the
coordinator's batch is staged - list those in your notes instead of removing the reference.

## Learned after the review and the game runs (2026-11-12) - read before adding to this round

* The population `ConstructCondition` is asked again every turn while the building is in the queue
  (`CvCity::canContinueProduction`): the city must stay above the line until the building is finished. A finished
  building never switches off. Say "while it is being built" in texts, not "once".
* The city governor fills a megacity with Engineers (measured: 338 of 338 specialists) and never assigns a plain
  Citizen; it does not see `LocalSpecialist...` bonuses when it chooses. A bonus on `SPECIALIST_CITIZEN` is dead unless
  the player clicks, and one larger than a named specialist's is a micro-management trap. Do not use it.
* Anything that adds population without food must be capped: from 1,028 citizens the engine's food arithmetic
  overflows (see `README.md`, engine section). The liners test `foodConsumption(False, n) > getYieldRate(0)`.
* k food per citizen raises a city's food ceiling by about 2.4 k citizens at every size; a health percentage is worth
  one food per point. Size such effects accordingly (Tsiolkovsky's Greenhouse gives 5 food per citizen).
* Extra trade routes pay only in a city joined to others by trajectory routes (measured: 10 routes allowed, none in
  use in an unlinked megacity).
* A new colony core grows several citizens a turn: a starting population below about 20 is decoration.
* Display names that differ from their Types since the review: `IMPROVEMENT_HZ_HABITAT_ARCHIPELAGO` = "Habitat
  Flotilla", `BUILDING_HZ_HABITAT_ASSEMBLY_HALL` = "Habitat Council Hall".
* A tile improvement must be checked against the live ones in every research order with `staging\OT\_work\ai_paths.py`
  (AI and automated workers rebuild a tile whenever another improvement scores higher on 10 food + 8 production + 6
  commerce).
