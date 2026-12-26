# Batch WT - living worlds (round 8 "Crescendo", family World)

STATUS 2026-11-15: complete as briefed except features (see "Not made"); review `HZ\content\r8\review\REVIEW_WT.md`
ACCEPTED WITH FIXES, its one FIX (Guided Succession's planned cost column 126) applied by re-running the generator.
`python HZ\content\r8\tools_wip\validate_r8.py HZ\staging\WT`: ERRORS 0, WARNINGS 0.
`python _work\verify_wt.py`: 0 PROBLEMS (28 research states checked).
`python HZ\content\r8\research\coordinator\names_r8.py --batch WT --mine WT`: 0 clashes.
Author: agent r8-wt. Generator `_work\gen_wt.py` (one table; never hand-edit the XML), checker `_work\verify_wt.py`,
helpers `_work\live_green.py` (live improvements on the green terrains and their AI values), `_work\names_wt.py`,
`_work\bonus_look.py`. Nothing outside `HZ\staging\WT` was written; the game was not started.

## What is in the batch

Every item needs green land: `TERRAIN_GREEN_MARS` (MARTIAN category) or `TERRAIN_GREEN_MOON` (LUNAR), which the live worker
builds BUILD_TERRAFORM_MARS (Planetary Terraforming) and BUILD_TERRAFORM_MOON (Lunar Terraforming) create plot by plot.
Yields F/P/C; the green terrains themselves give 1/0/2.

**Tile improvements** (valid ONLY on the green terrains; each has its own build; `bExtraterresial` as P2K):

| Type (IMPROVEMENT_HZ_) | name | where | tech | yields (+ rungs) | other |
|---|---|---|---|---|---|
| PIONEER_CRUST | Pioneer Soil Crust | Mars + Moon | Planetary Terraforming | 2/0/3 | health 25 percent; grows into Tundra Meadow (20 worked turns, needs Guided Succession) |
| TUNDRA_MEADOW | Tundra Meadow | Mars + Moon | Guided Succession | 10/1/5 (+1/0/1 Ecosynthesis, +2/0/1 Stellar Engine) | health 50; grows into Boreal Woodland (30, needs Ecosynthesis) |
| BOREAL_WOODLAND | Boreal Woodland | Mars + Moon | Ecosynthesis | 6/14/4 (+0/3/1 SE, +0/5/2 Kardashev) | health 100 |
| CRATER_LAKE | Crater Lake | Mars + Moon, flat | Ecosynthesis | 12/0/10 (+2/0/2 SE, +3/0/3 KA) | health 50 |
| OPEN_AIR_TOWNSHIP | Open-Air Township | Mars + Moon, flat | Adaptive Radiation | 1/2/16 (+0/0/2 Eco, +0/1/3 SE, +0/1/4 KA) | commerce line |
| FROST_HARDY_ORCHARD | Frost-Hardy Orchard | Mars + Moon | Adaptive Radiation | 9/1/10 (+1/0/1 Eco, +1/0/2 SE) | health 25 |
| OPEN_SKY_FIELDS | Open-Sky Fields | Mars, flat | Guided Succession | 19/1/4 (+4 F Eco, +5 F SE, +8 F KA) | grows into Steppe Farmstead (30, needs Adaptive Radiation) |
| STEPPE_FARMSTEAD | Steppe Farmstead | Mars, flat | Adaptive Radiation | 21/3/5 (+4 F Eco, +5 F SE, +10 F +2 C KA) | the AI's choice on flat green Mars from Adaptive Radiation on |
| REGOLITH_GARDENS | Regolith Gardens | Moon, flat | Lunar Terraforming | 11/0/4 (+3/0/1 AR, +2/0/1 Eco) | health 25 |

Builds `BUILD_HZ_<same>` (iTime 1500-6000, gold 100-500), given by merge entries to UNIT_MARTIAN_WORKER (8 Mars builds),
UNIT_LUNAR_WORKER (7 Moon builds) and UNIT_CONSTRUCTION_SHIP (all 9; it already carries colony builds on both bodies).
Art: live models (seed camp, young forest, hybrid forest, watermill, hamlet, plantation, farm, pasture) with new buttons
`hz_impr_<name>`; a `model` request for each in `art_WT.tsv`.

**Buildings** (cost = the mod's table at the tech's cost column; all `iHurryCostModifier` 10000):

| Type (BUILDING_HZ_) | name | class | tech (cost col) | body | gate (construction only) | effect |
|---|---|---|---|---|---|---|
| BIOCRUST_INOCULUM_WORKS | Biocrust Inoculum Works | REG 8755 | Planetary Terraforming (125) | Mars | green Mars in reach | +1 C per green Mars plot worked, +20 research, 1 scientist |
| TOPSOIL_COMPOSTING_YARDS | Topsoil Composting Yards | REG 8755 | Planetary Terraforming | Mars | green Mars | +1 F per green Mars plot worked, +1 health |
| POLLINATOR_APIARIES | Pollinator Apiaries | REG 9105 | Guided Succession (126) | Mars | Meadow / Fields / Farmstead / Orchard in reach | +15 F, +1 happy, free Honey |
| OPEN_AIR_PROMENADE | Open-Air Promenade | REG 9105 | Guided Succession | Mars | green Mars | +3 happy, +20 culture, tourism 5 |
| REGOLITH_SOIL_LABORATORY | Regolith Soil Laboratory | REG 9455 | Lunar Terraforming (127) | Moon | green Moon | +1 F per green Moon plot worked, +25 research, 1 scientist |
| FORTNIGHT_MIRROR_ARRAY | Fortnight Mirror Array | REG 9455 | Lunar Terraforming | Moon | green Moon | +1 F +1 C per green Moon plot worked |
| EARTHRISE_GARDENS | Earthrise Gardens | REG 9805 | Cosmic Perspective (128) | Moon | green Moon | +3 happy, +30 culture, tourism 10 |
| OPEN_SKY_GRANARY | Open-Sky Granary | REG 10555 | Adaptive Radiation (130) | Mars | Fields or Farmstead | +12 F, iFoodKept 10, free Barley |
| LOW_GRAVITY_ARBORETUM | Low-Gravity Arboretum | REG 10555 | Adaptive Radiation | Moon | Meadow / Orchard / Gardens / Woodland | +2 health, +2 happy, +20 culture, +5 research |
| MARTIAN_TIMBER_MILL | Martian Timber Mill | REG 11355 | Ecosynthesis (132) | Mars | Boreal Woodland | +1 P per green Mars plot worked, +5 percent P, 2 engineers, free Prime Timber |
| MARTIAN_FOREST_SERVICE | Martian Forest Service | REG 11355 | Ecosynthesis | Mars | Boreal Woodland | 1 free specialist per Boreal Woodland in reach, +2 health, +10 culture |
| CRATER_LAKE_HATCHERY | Crater Lake Hatchery | REG 11355 | Ecosynthesis | Mars + Moon | Crater Lake | +10 F, +2 health, free Sturgeon, 1 free specialist per Crater Lake in reach |
| SHACKLETON_RIM_GARDENS | Shackleton Rim Gardens | WW 63330 | Adaptive Radiation | Moon | green Moon + Low-Gravity Arboretum in the city | +2 F per green Moon plot worked, happiness 5 percent of pop, +50 culture, every Arboretum +10 culture, every Earthrise Gardens +10 gold, tourism 15 |
| HELLAS_LAKE_DISTRICT | Hellas Lake District | WW 68130 | Ecosynthesis | Mars | Crater Lake in reach + Hatchery in the city | +0.5 F per citizen, +1 F +1 C per green Mars plot worked, +60 culture, every Hatchery +10 gold, every Promenade +10 culture, tourism 20 |

So turning Mars green pays from the first green plot: at Planetary Terraforming two buildings reward every green plot,
at Guided Succession the Open-Sky Fields beat the domed Martian Farm, and from Ecosynthesis woodland and lakes bring
free specialists - long before the Garden finale. Batch DG (stations, institutes) is not referenced; no Type of another
round-8 batch is used.

## Engine facts used (read in `HZ\engine\c2c\Sources` unless marked)

* `PrereqOrTerrain` / `PrereqOrImprovement` on a building: an owned plot of the city's team in `plots()` (the work radius,
  the city plot included) with that terrain / improvement; construction only (`CvCity::isValidTerrainForBuildings`,
  CvCity.cpp 20190-20290). Terraforming or losing the plot later never switches a finished building off (facts file Q2).
* Building `TerrainYieldChanges` -> `CvCity::changeTerrainYieldChanges` (CvCity.cpp 5085-5094, 10705) -> added to every
  plot of that terrain whose WORKING city is this city (`CvCity::getYieldChangeAt` 10827, called from `CvPlot::calculateYield`
  8209, only for reachable plots). The AI values the tag (CvCityAI.cpp 6190).
* Building `ImprovementYieldChanges` is read but never applied: the processing loop in `CvCity::processBuilding` is
  commented out (CvCity.cpp 5130-5138), although the help text would still show it. Not used here; `verify_wt.py` refuses it.
* Improvement `iHealthPercent`: summed over the owner's plots in a city's radius (`CvCity::updateImprovementHealth` 19710);
  live values 25 (forest preserve), 50 (tree farm), 100 (hybrid forest). Improvement `iHappiness` exists too but no live
  improvement uses it - not used.
* Upgrades: only while the plot is worked (CvPlot.cpp 652) and only when `canHaveImprovement(next, team)` holds, which
  tests the next stage's PrereqTech (`doImprovementUpgrade` 863-880).
* AI / automated workers: `CvCityAI::AI_findBestImprovementForPlot` (10111-10237): every improvement with a usable build,
  valued at the plot's nature yield + improvement yield with the techs known now (10 F / 8 P / 6 C), best value wins
  (ties to the lower index), only if it beats what stands there.
* `ImprovementFreeSpecialists`: per plot carrying the improvement assigned to the city, worked or not (OT notes, RUN in r3final).
* Unit merge entries: Builds united, FormationType restated (OT notes; memory c2c-merge-entry-losses). The three units have
  none of the other four tags a unit merge loses (checked in P2K_CIV4UnitInfos.xml).

## What AI and automated workers will do (`_work\verify_wt.py`, every downward-closed set of the late techs)

| flat green Mars, techs known | AI pick | runner-up |
|---|---|---|
| Planetary Terraforming | Martian Farm 18/1/3 = 206 (live) | Colony Solar Array 182 |
| + Guided Succession | Open-Sky Fields 19/1/4 = 222 | Martian Farm 206 (lead 16, the smallest anywhere) |
| + Adaptive Radiation | Steppe Farmstead 21/3/5 = 264 | Open-Sky Fields 222 |
| + Ecosynthesis | Steppe Farmstead 304 | Open-Sky Fields 262, Martian Farm 246 |
| + Stellar Engine | Steppe Farmstead 354 | Open-Sky Fields 312, Martian Farm 296, Solar Array 294 |
| + Kardashev Ascension | Steppe Farmstead 40/3/7 = 466 | Colony Solar Array 434 (lead 32) |

* Green Mars hills: the live Martian Farm / Colony Solar Array win in every state (Fields, Farmstead, Lake and Township
  need flat land). The live farm leads the live solar array by only 2 at Stellar Engine - a live near-tie, not ours.
* **Green Moon: the live Lunar Arcology (16/15/12 = 352 from Colony Arcology, 496 at Stellar Engine) beats every
  farm-like improvement in every state, and no sober open-air field can outvalue an arcology.** So on the Moon the AI and
  automation keep arcologies; the WT Moon improvements are the player's choice (health, the Arboretum, the Hatchery and
  the Shackleton gardens need them). The Moon buildings that reward green plots (Soil Laboratory, Mirror Array, Shackleton
  Rim Gardens) pay on an arcology plot too, because a terrain yield counts whatever stands on the plot.
* The wild line (Crust -> Meadow -> Woodland), Lake, Township and Orchard never win the AI's choice on Mars; automation
  replaces them with Fields / Farmstead unless the player option "Automated Workers Leave Old Improvements" is on - as for
  every hand-placed chain of the mod (OT notes, point 3). Within the winners every lead is at least 16 points.
* **Finding for the coordinator: the AI never terraforms.** The terraform placeholder IMPROVEMENT_TERRAFORM_MARS has no
  yields, so the AI values the build at the plot's nature yield (facts file Q2) - below the Martian Farm (206) or Mine
  (94+) on every Martian terrain. AI civilizations therefore get green plots (and all of WT) only through the Garden's
  Python process if DA writes one, or not at all; the human player's automated workers do not terraform either. Two
  possible fixes, NOT made (both change live P2K content or need Python): (a) a merge entry giving the placeholder a yield
  so that the AI picks the build (the farm under it survives the terraform) - but the build's help text would then show
  that yield; (b) a per-turn AI hook in HzCrescendo that terraforms a few owned Martian plots of AI players once they know
  Planetary Terraforming. My recommendation: (b), if DA's paced greening process exists anyway.

## Decisions and doubts

* **Guided Succession** (`TECH_HZ_GUIDED_SUCCESSION`, thread DG) carries the second rung (Meadow, Fields, Apiaries,
  Promenade). `TECH_PLAN_R8.tsv` now has it (cost column 126, grid x153, OR Planetary Terraforming, required by
  Adaptive Radiation); `gen_wt.py` reads the plan row (fallback 127 only if the row disappears, with a NOTE line). If
  the architect drops or moves it, change `GS` in gen_wt.py; the ladder only needs it after Planetary Terraforming and
  before Adaptive Radiation.
* Live techs only otherwise (Planetary / Lunar Terraforming, Cosmic Perspective, Adaptive Radiation, Ecosynthesis), all
  after the green terrains exist. The DG / CG / CC technologies before Planetary Terraforming (Ecopoiesis, Planetary
  Climate Engineering, Artificial Magnetospheres, Volatile Import) cannot carry green-only content: no green plot exists
  before Planetary Terraforming.
* Buildings for Mars use `MAPCATEGORY_MARTIAN`, for the Moon `MAPCATEGORY_LUNAR` (the city plot's terrain decides,
  CvCity.cpp 18315; green terrains keep their body's category). The Hatchery lists both.
* No population gates (continuous `iPrereqPopulation` would starve a city; none needed).
* Free bonuses checked for `TechCityTrade` (all early: Honey Apiculture, Barley Gathering, Prime Timber Woodworking,
  Sturgeon Fishing).
* Coordination: r8-wi (improvements) confirmed on 2026-11-15 that no WI improvement lists either green terrain (its
  `verify_wi.py` fails if one does) and that WI has no Moon improvement; its space improvements are Regolith Brickworks
  (Martian desert / dunes / rocky), Aerostat Habitat (Venus), Replicator Mine (Mercury), Ice-Shell Borehole (Galilean and
  icy moons), Organic Dune Quarry (Titan). So the AI ladder above stands. WI's route ROUTE_HZ_HOP_NETWORK (value 3, Launch
  Arcology) can lie on green plots like the live Planetary Maglev; routes do not change the improvement choice (CvCityAI
  values the improvement with the best route for every candidate alike). WT makes no features, so nothing of WT touches
  WI's Venus / ice-moon plots.
* Uninstall: delete the six files. A save holding a WT improvement on a plot after the files are gone was not checked
  (same situation as batch OT's improvements); improvements are not terrains, the facts file's save trap concerns terrains.

## Not made

* **Features for Venus and the ice moons.** The facts file shows that placing a feature is safe (traceless
  `setFeatureType`, FeatureChange builds such as BUILD_PLACE_ASTEROID / BUILD_YOUNG_FOREST), so they would be possible;
  I left them out because (1) the AI and automated workers never use a FeatureChange build (its placeholder is valued at the
  plot's nature yield, as the terraform build), so they would be decoration for the human player only; (2) there is no
  green Venus terrain, and a "living" feature on a Venus that the map still shows as 460-degree rock contradicts the plot
  (the only published biological proposal for Venus, Sagan's algae of 1961, was abandoned); (3) for the ice moons the
  stellar scout also found no sober published engineered-ecosystem proposal (`scout\garden_late.md`, doubts). If the
  coordinator wants them anyway, the cleanest candidate is a non-spreading Venus feature after the live Venus Sunshade
  (Birch 1991, carbon dioxide frozen out under a sunshade) - not living, so it fits batch WI better than WT.
* No spreading features (no `iGrowth`): not tested at Snail speed (facts file Q3 b).

## Tests needed in the game

| id | test | look at |
|---|---|---|
| WT-1 | a Mars test city with 10 plots set to GREEN_MARS by script; Martian worker | the 8 Mars builds are offered only on green plots; each improvement shows its yields; Crust grows into Meadow after ~20 worked turns once Guided Succession is known; Fields into Farmstead |
| WT-2 | same on the Moon with a lunar worker | 7 builds offered; Regolith Gardens only on flat green Moon |
| WT-3 | buildings in that city | each building offered only with its gate in reach; Biocrust Works / Topsoil Yards add exactly +1 C / +1 F to every worked green plot (and to none outside the city); Forest Service and Hatchery free specialists = number of woodlands / lakes in reach |
| WT-4 | automated workers for 20 turns in a Mars city with green flat plots at Adaptive Radiation | they build Steppe Farmsteads (or Fields) over Martian Farms, not the reverse; no rebuild loops |
| WT-5 | load the player's save with WT installed | no XML errors in `xml.log`; the three worker units still have all live builds (merge union) |

## Sources (every fact used in a text)

* Biological soil crusts of cold and hot deserts (Antarctic dry valleys, Colorado Plateau): standard ecology; crust
  nurseries: F. Garcia-Pichel group (Arizona State University), "microbial nursery production of high-quality biological
  soil crust biomass" (UNCCD library; PMC5244311); cyanobacteria-fragment nursery and broadcasting in a sandy desert of
  China, Land Degradation and Development 2023 (EBSCO record).
* J.-P. de Vera et al., Antarctic lichen Pleopsidium chlorophanum, 34 days in the DLR Mars Simulation Facility, Berlin:
  EGU General Assembly 2012 abstract (2012EGUGA..14.2113D); paper "Adaptation of an Antarctic lichen to Martian niche
  conditions can occur within 34 days", Planetary and Space Science (online 2013, DOI 10.1016/j.pss.2013.07.014).
* J. M. Graham, "The Biological Terraforming of Mars: Planetary Ecosynthesis as Ecological Succession on a Global Scale",
  Astrobiology 4(2): 168-195, June 2004 (SAGE / Liebert DOI 10.1089/153110704323175133); the stage sequence (algae,
  cyanobacteria, lichens, mosses -> polar desert -> tundra -> boreal forest) as summarised by later reviews (abstract itself
  not reachable).
* Ary-Mas, Taymyr, about 72 28' N, Dahurian larch (Larix gmelinii) the only tree, trees 5-7 m, growing season about 100
  days, winter minima below -35 to -45 C; "northernmost forest" (Lukunsky grove is 6 km further north): Wikipedia "Ary-Mas",
  Wondermondo.
* Perseverance landing 18 February 2021 in Jezero crater (river delta of an ancient lake); Curiosity, lake mudstones in
  Gale crater: NASA mission facts (well known; not re-fetched).
* Armstrong limit about 6.3 kPa (vapour pressure of water at 37 C), named after Harry G. Armstrong: Wikipedia "Armstrong
  limit", Guinness World Records, Stratocat.
* McKay, Toon and Kasting, "Making Mars habitable", Nature 352, 489-496 (8 August 1991); abstract (NASA NTRS 19910063790):
  "these plants could slowly transform the CO2 to produce an O2-rich atmosphere in perhaps 100,000 yrs".
* Ivan Michurin (1855-1935), Kozlov, more than 300 varieties of fruit and berry crops, Kozlov renamed Michurinsk 1932:
  Wikipedia, Britannica, Encyclopedia.com.
* Wamelink et al., "Can Plants Grow on Mars and the Moon: A Growth Experiment on Mars and Moon Soil Simulants", PLoS ONE
  9(8): e103138 (2014), Wageningen; grown 2013; tomato, wheat and cress flowered; Mars simulant slightly better than the
  control river soil: PLoS ONE abstract (DOAJ), Wageningen University record, Astrobites 2016. The Mars simulant JSC Mars-1A
  is made from Hawaiian volcanic ash (NASA Johnson; well known).
* Yakutia: 220-250 days of snow cover; Yakutian horses graze free all year, digging fodder from under the snow: University
  of Kent review (kar.kent.ac.uk/116572), Wikipedia "Yakutian horse".
* A.-L. Paul, S. M. Elardo, R. Ferl, "Plants grown in Apollo lunar regolith present stress-associated transcriptomes",
  Communications Biology, May 2022 (University of Florida; Apollo 11, 12, 17 samples; about a gram per plant; Apollo 11
  plants most stressed): NASA news, Eos, DOAJ.
* Biosphere 2 first closed mission 26 September 1991 - 26 September 1993, eight crew, pollinating insects died out, hand
  pollination: Wikipedia "Biosphere 2", Mental Floss, IFLScience.
* Mars year 687 days (almost twice Earth's): standard.
* Lunar day 29.5 Earth days: standard. Krafft Ehricke's orbiting reflectors, "Lunetta" for night lighting and "Soletta"
  (1978) for power: University of Glasgow paper (eprints.gla.ac.uk/253463), Farmers Journal.
* Lunar regolith: glassy agglutinates, nanophase metallic iron, no clay or water: standard lunar science.
* Thomas Andrew Knight, "On the direction of the radicle and germen during the vegetation of seeds", Philosophical
  Transactions 96 (1806): 99-108 - seeds on a stream-driven wheel, roots outward, shoots inward: Encyclopedia.com, Sachs
  History of Botany.
* Earthrise: Bill Anders, Apollo 8, 24 December 1968; Frank White, The Overview Effect (1987); the Earth nearly fixed in
  the near-side sky: standard.
* Gifford Pinchot, first chief of the US Forest Service (1905), studied forestry in France (Nancy); "the greatest good of
  the greatest number in the long run" (Secretary Wilson's letter of 1 February 1905, drafted by Pinchot): standard.
* Peaks of eternal light: Beer and Maedler, Der Mond (1837); Flammarion, "pics de lumiere eternelle" (Astronomie
  populaire, 1879); Shackleton rim lit most of the year; water ice in permanently shadowed polar craters (LCROSS 2009):
  Wikipedia "Peak of eternal light", Sky and Telescope, Air and Space.
* Hellas Planitia: about 2,300 km across, floor 7,152 m below datum, about 1,155 Pa at the bottom (89 percent above the
  610 Pa datum, above the triple point of water): Wikipedia "Hellas Planitia" and talk page.
* Fish hatcheries restocking the Great Lakes and rivers (char, whitefish, sturgeon): standard fisheries practice.

No quotations are used in any text.
