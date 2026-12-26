# Round 10 "Strata" - content plan (agent r10-design, 2026-11-16)

`<mod>` = the mod root, `HZ` = `<mod>\HorizonsDev`, `R10` = `HZ\content\r10`. Design only: no game XML written, nothing
under `<mod>\Assets` touched, no game, bench or build started. The table of every new or changed improvement Type is
`R10\CONTENT_R10.tsv` (78 rows, 37 columns, written by `R10\research\design\make_content_tsv.py`, which also prints
every sum quoted here: `research\design\arithmetic_out.txt`). Where this paper and the table differ, the table wins.

Live facts were read today from the installed game with `research\design\imp_full.py` (`show`, `totals`, `builds`,
`tags`; outputs `show_key.txt`, `totals_all.txt`) and `propmanip.py`; tree columns from `research\techcols.py`
(`techcols_all.txt`, 1,259 technologies). "LIVE" = read in those files; "DESIGN" = my number; "UNVERIFIED" = not read.
`X\CIV4ImprovementInfos.xml` = `<mod>\Assets\XML\Terrain\`, `X\CIV4BuildInfos.xml` = `<mod>\Assets\XML\Units\`,
`S\` = `HZ\engine\c2c\Sources\`.

## 0. What is in the round

| batch | what | Types |
|---|---|---|
| GS | solar ladder (1 live Type retuned + 2 new rungs), Airborne Wind Station, Colony Solar Array (re-tag) | 3 new, 1 retuned, 1 re-tagged |
| GL | land complementaries | 13 new |
| GW | water complementaries | 5 new |
| GO | space complementaries (+ a build for the live Listening Node) | 2 new |
| GX | re-tagging: the 21 Types of `LAYERS_R10.tsv` + this paper's diff (section 8) | 49 diff rows, 4 art-only rows |
| GU / GK | texts, screens, guide pages, two Python ports (section 9) | - |

New complementary Types of sections 5-7: **20** (13 + 5 + 2; asked for 18 to 24), plus the three of GS. New 3D models:
**30** (section 7; the limit). Eras of the 23 new Types: Ancient 3, Classical 1, Medieval 2, Renaissance 2, Industrial 2,
Atomic 3, Information 6, Nanotech 4 - a new game meets its first complementary improvements (watchtower, Apiary,
Wayside Shrine, Terraces) before column 30, not at the Windmill (48).

## 1. Engine rules the content is built on (all read in the source today)

1. **Where an improvement may stand** (`S\CvPlot.cpp` 2874-3065, `canHaveImprovement`): it must be made valid by ONE of
   terrain list / `bHillsMakesValid` / `bFreshWaterMakesValid` / `bRiverSideMakesValid` / feature list / resource; then
   `bRequiresFlatlands`, `bRequiresFeature`, `bRequiresIrrigation`, `bNoFreshWater`, `bRequiresRiverSide`,
   `PrereqNatureYields` can only take away. There is no "requires hills": hills-only = `bHillsMakesValid 1` and NO
   terrain list (the live Windmill and Core Mine, `X\CIV4ImprovementInfos.xml` 8686, 4745). A feature never blocks an
   improvement; it is the BUILD that removes it (`FeatureStructs`, `bRemove`).
2. **A complementary build that clears a feature its PRIMARY needs destroys that primary.** A finished build places
   its improvement and then removes the feature (`S\CvPlot.cpp` 9847-9886); `setFeatureType` removes a primary that
   requires the vanished feature (7065-7072; harmless in rebuilt7g, where the new improvement IS the primary). The
   layer guard of decision 11 Q4
   (`isLayerRequiredFeatureRemoved`, `R10\engine\apply_patches8core2.py` 507-534) looks at complementary places only.
   Live builds that do it: `BUILD_WINDMILL`, `BUILD_MODERN_WINDMILL` (9 features, among them forest, jungle, bamboo,
   peat bog: `X\CIV4BuildInfos.xml` 4974, 4880) beside Lumberjack / Lumbermill / Tree Farm / Hybrid Forest / Forest
   Preserve / Jungle Camp / Peat Cutter. **Open question 2.** Until it is answered every NEW build of this plan
   removes no feature, except where the table says so (solar, Terraces, pivot, rectenna).
3. **Irrigation**: a carrier (`bCarriesIrrigation`) is a LINK, not a source: it is irrigated only if it has fresh
   water itself or an irrigated neighbour (`S\CvPlot.cpp` 1822-1859, 6138-6170). The live Farm REQUIRES irrigation
   (`bRequiresIrrigation`, 3776 ff.). Today only Farm, Vertical Farm and Groundwater Well carry, so a town, a mine or
   a hill cuts a chain. A complementary carrier can sit on that tile: this is the play of Qanat and Terraces.
4. **Culture**: every turn an improvement with `iCulture` adds that much plot culture for the tile's OWNER on all
   plots within `iCultureRange` (`S\CvPlot.cpp` 3958-3975, called for every owned improved plot 10682-10685; core2
   does it for each layer). An unowned plot goes to the player with the most culture on it (4740-4745), so a culture
   improvement at the border moves the border. Live users: the town line (40, range 2), Radio Tower (30, range 1).
5. **Sight**: `iVisibilityChange` is added to the sight of a UNIT standing on the tile (`S\CvUnit.cpp` 11988-11999); an
   empty tower sees nothing. Best layer counts (decision 13 G2).
6. **Spacing**: `iUniqueRange` N refuses the build if any layer of a plot within N holds a member of the same upgrade
   line (`S\CvPlot.cpp` 3318-3329 + core2's "every layer of the neighbours").
7. **Resource discovery**: each turn a worked tile rolls 1 in `iDiscoverRand` (times game speed, times
   10 x (copies on the map + 1) / (25 x (world size + 4))) per listed resource (`S\CvPlot.cpp` 687-760); live values
   250 to 10,000, Hydrocarbon Well 2,500 for oil. The best odds of the tile's layers count. A tile that has a
   resource finds no other.
8. **A build can ask for a resource**: `PrereqBonusTypes` = a NEIGHBOURING plot must belong to a trade network of
   the builder that has it (`S\CvPlot.cpp` 3293-3299). Live users: Geoglyph, Machu Picchu (`X\CIV4BuildInfos.xml`
   5413-5423). Checked at build time only.
9. **Health**: `iHealthPercent` of every improvement on the city's own plots is summed, 100 = one health
   (`S\CvCity.cpp` 19716-19740); **pollution**: `PropertyManipulators` with a plot source `RELATION_NEAR` distance 1,
   the one form all 29 live uses have (`propmanip.py`: Hybrid Forest air -5, Manufacturing Complex air +10, Kelp Farm
   water -4).
10. **Families** = union over upgrade, pillage and alternative-upgrade edges between complementary Types
    (`R10\ENGINE_CORE1_BUILD.md` 59-61). A family member can only be replaced UPWARD along upgrade edges; a
    complementary upgrade happens by itself on a worked tile once the target's technology is known and the target
    is legal there (own rules, no land-use conflict), else it waits.
11. **Tags not used by any live improvement and therefore NOT used here**: `iHappiness`, `bCanMoveSeaUnits`,
    `bNotOnAnyBonus`, `bNational`, `bGlobal`, `BonusChange` (`imp_full.py tags`: 61 tags in use over 301 Types).
12. **Merge entries**: a sparse merge of a live improvement drops its `PropertyManipulators` and cannot set a flag
    back to 0 (`S\CvImprovementInfo.cpp` 1004: an entry's default value takes the old one). So the retuned Solar
    Panels are a full `bForceOverwrite` entry; all other live Types get sparse entries from
    `R10\engine\core2\make_layer_merge.py`, which restates the blocks.
13. Worker AI value of a tile = 10 food + 8 production + 6 commerce (memory `c2c-megacity-engine-facts`, not re-read
    today); a complementary candidate is valued by what it ADDS (`R10\ENGINE_AI_BUILD.md` B.0). "value" below is that sum.

## 2. Homes

A plot is 180 wide; one plot-art unit is about 15 (`R10\ENGINE_PROBE_RUN.md`). Proven in the game: the back corners
NE (4,4) and NW (-4,4). Used by the drawing generator without a picture yet: the back middle square (0,4) - the
table's "C" - and the front middle square (0,-4), "BAND". This plan needs two more positions of the same kind:

| home | translate | for | state |
|---|---|---|---|
| NE | 4,4 | tall power things | proven |
| NW | -4,4 | tall lookout / signal things | proven |
| CN | 0,4 | compact, back middle (= today's "C") | in the generator, no picture yet |
| CW | -4,0 | compact and LOW (at most 30 high), west of the centre | **new: one table line in `make_layer_lsystem.py`, no engine change** |
| CE | 4,0 | compact and LOW, east of the centre | **new, as CW** |
| BAND | -4,-4 / 0,-4 / 4,-4 | three low ground pieces along the front row (never one plate) | generator draws one block today |

Open question 1 asks for CW / CE; the fallback is in section 12. Every family and its home:

| home | families (members) |
|---|---|
| NE | wind (Windmill, Wind Turbine); seawind (Sea Mill, Offshore Wind Farm); relay (Laser Relay Station, space) |
| NW | lookout (3 watchtowers, Radar Tower); radio (Radio Tower: peaks only); airwind (Airborne Wind Station); broadcast (Broadcast Mast); inn (Wayside Inn); Aquatic Anti-Air Defence; lookout_space (Listening Node) |
| CN | waterpower (Watermill, Hydro Dam); tide (Tide Mill, Tidal Harness); dig, dig2; shrine (Wayside Shrine) |
| CW | well (Groundwater Well - moved from C); qanat; pivot (Centre-Pivot Irrigation); buoy (Navigation Buoy) |
| CE | apiary; prospect (Seismic Survey Station, Pumpjack); capture (Carbon-Capture Array); reef (Artificial Reef); depot (Propellant Depot) |
| BAND | solar (3 rungs); solar_colony; the three space collectors; rectenna; hedge (Hedgerows, Shelterbelt); terraces; solar_float; wave |

**Pairs I expect to be common, all on different homes:** Wind Turbine + any solar rung (NE / BAND: the standard late
pair); Windmill + Terraces (NE / BAND: the terraced hill); Watermill + Apiary, + Hedgerows, + Wayside Inn (CN / CE /
BAND / NW); Qanat + Apiary (CW / CE); Hedgerows or Shelterbelt + Apiary (BAND / CE); Wind Turbine + Centre Pivot
(NE / CW); solar + Pumpjack (BAND / CE); solar + Airborne Wind on lush, marsh and muddy ground where no turbine may
stand (BAND / NW); Wind Turbine + Airborne Wind on cropland (NE / NW); Rectenna + Wind Turbine (BAND / NE); Centre
Pivot + Rectenna (CW / BAND); solar + Carbon Capture (BAND / CE); Fishing Boats + Sea Mill + Artificial Reef or Buoy
or Tide Mill (NE / CE / CW / CN); habitat + collector + Propellant Depot or Laser Relay (BAND / CE / NE).

**The BAND never collides, by land use, not by luck:** solar refuses Hedgerows (WOODLAND) and Terraces (CROPLAND);
the Rectenna refuses SOLAR and WOODLAND and is flat-only while Terraces are hills-only; Terraces refuse WOODLAND;
Floating Solar is lakes-only, the Wave Converter open-water-only; the three space collectors refuse each other.

**Legal pairs that share a home (all uncommon; accepted):** watchtower + Broadcast Mast on a border hill (NW; only a
human builds watchtowers, decision 11 Q8); watchtower or Wayside Inn + Airborne Wind (NW); Watermill + Wayside
Shrine (CN; shrines stand at least 3 tiles apart); Apiary + Seismic Survey Station or Pumpjack (CE); Qanat + Centre
Pivot, Qanat + Groundwater Well (CW; pointless, both only carry water).

## 3. The solar ladder, final (batch GS)

### 3.1 The three rungs

Totals as decision 17 and guide section 3 fix them; the split per technology is mine.

| | Solar Panels (LIVE Type, retuned) | Photovoltaic Park | Tandem-Cell Solar Park |
|---|---|---|---|
| Type | `IMPROVEMENT_SOLAR_PANELS` | `IMPROVEMENT_HZ_PHOTOVOLTAIC_PARK` | `IMPROVEMENT_HZ_TANDEM_SOLAR_PARK` |
| technology (column, era) | Solar Power (95, Atomic) | Renewable Energy (108, Information) | Plastic Electronics (127, Nanotech) |
| when built | 0 / 14 / 12 (LIVE 0 / 3 / 3) | 0 / 22 / 18 | 0 / 30 / 24 |
| per technology | the six LIVE lines, unchanged: Fuel Cells (106) 0/0/1, Nanotechnology (108) 0/0/1, Rapid Prototyping (115) 0/0/1, Micromechanics (118) 0/0/1, Wireless Electricity (129) 0/1/0, Environmental Economics (132) 0/1/1 | Grid Storage (114) 0/1/1, Wireless Electricity (129) 0/1/0, Environmental Economics (132) 0/0/1, Weather Control (146) 0/0/1 | Wireless Electricity (129) 0/1/2, Environmental Economics (132) 0/1/2, Weather Control (146) 0/2/2 |
| with every technology | 0 / 16 / 17 | 0 / 24 / 21 | 0 / 34 / 30 |
| upgrade edge | -> Photovoltaic Park, `iUpgradeTime` 20 | -> Tandem park, 30; pillage -> Solar Panels | pillage -> Photovoltaic Park |
| build | `BUILD_SOLAR_PANELS` (LIVE), `iTime` 1200 (LIVE 800), `iCost` 40 (LIVE 30) | `BUILD_HZ_PHOTOVOLTAIC_PARK`, 1600 / 90 | `BUILD_HZ_TANDEM_SOLAR_PARK`, 2200 / 200 |
| who builds | the 7 LIVE units: Industrial Worker, Modern Worker, Clones, Android Worker, Steampunk Worker, Forty-Niner, Robotic Work Crew | the 4 units that carry the Vertical Farm build: Modern Worker, Clones, Android Worker, Robotic Work Crew | the same 4 |

LIVE reference builds: Solar Panels 800 / 30 (`X\CIV4BuildInfos.xml` 5084), Wind Turbine 1000 / 30 (4880), Vertical
Farm 1000 / 50, Core Mine 1600 / 300, Solar Fuel Array 2500 / 250. A blanket is more work than a few towers, so rung 1
costs 1.2 Wind Turbines of worker time and the full ladder built by hand 5 (1200 + 1600 + 2200 against 1000).

**Upgrade AND builds, both** (the Windmill's pattern: edge with `iUpgradeTime` 15 plus `BUILD_MODERN_WINDMILL`). The
edges make the three one family (a tile never holds two rungs; a worker's build over a lower rung "replaces, same
family"); a worked tile climbs by itself in 20 and 30 turns once the next technology is known; an unworked tile
(solar out in the desert, beyond the worked rings) never climbs, there the worker builds the next rung over the old
one at its full build time. Neither path alone is enough: without builds, parks outside the worked rings stay rung 1
for ever; without edges there is no family and a tile could hold two rungs.

**Lithium-Ion Batteries (107)** of decision 17's list carries no line: it lies one column before rung 2, and rung 1's
total is fixed at the six live lines. Open question 5.

**Terrain and features.** `TerrainMakesValids`: the 15 land terrains GRASSLAND LUSH PLAINS BARREN ROCKY BADLAND JAGGED
DESERT SCRUB DUNES SALT_FLATS TAIGA TUNDRA MARSH MUDDY (LIVE: five); not ICE, not PERMAFROST; `bRequiresFlatlands`
1 -> 0 so hills count through their terrain; peaks never (not a peak improvement). Forest and jungle: the builds
carry the LIVE `FeatureStructs` of `BUILD_SOLAR_PANELS`, which remove 32 features (every forest kind, jungle,
bamboo, savanna, swamp, peat bog, tall grass, cactus, rock forms): building solar on a wooded tile clears it first
(300 to 800 more work per the live lines) and is refused when a complementary that stays needs the feature. The
player option "workers leave forests" keeps automated workers from doing it, as today.

**Land use.** Carries `SOLAR`; refuses `CROPLAND PASTURE WOODLAND PRESERVE` (decisions 5, 15) and - new -
`WATER_SURFACE` (so that no array lies on the Crater Lake or on salt pans). What that means on the map:

| beside | result |
|---|---|
| mines, quarries, wells, workshops, factories, Geothermal Factory, Solar Fuel Array | shares |
| Wind Turbine, Windmill, Airborne Wind, watchtowers, Qanat, Groundwater Well, Watermill, Hydro Dam, Pumpjack, Seismic Survey, Carbon Capture, Wayside Shrine, Wayside Inn, Apiary | shares (other family, no mark it refuses) |
| Vertical Farm | shares (no mark) - the user's rule |
| Cottage ... Suburbs | shares: this IS rooftop solar. No separate rooftop Type and no rooftop model in this round (open question 10) |
| the fort line | shares (a base with a solar field is ordinary); forts carry no mark in version 1 |
| Farm and its camps, Orchard, Plantation, Winery, Silk Farm, Desert / Wetlands Camp (added), Pasture, herds, the lumber line, preserves, Geoglyph / Moai / Machu Picchu (added) | REFUSED |
| Terraces, Centre Pivot (CROPLAND), Hedgerows, Shelterbelt (WOODLAND) | REFUSED - the player's way to keep a tile green |
| Rectenna Field | REFUSED by the rectenna (it refuses SOLAR): a tile is panels or mesh |

A Farm upgrades to a Vertical Farm by itself (LIVE edge, `iUpgradeTime` 10, 3776 ff.), so cropland that is worked
frees itself for solar from Vertical Farming (129) on; between Solar Power (95) and then the user's rule is fully
felt. A primary BUILD of a Farm on a tile with solar destroys the solar (decision 13 G1, red line in the help).

### 3.2 The Colony Solar Array (Moon, Mars, Venus ground)

`IMPROVEMENT_COLONY_SOLAR_ARRAY` (LIVE, `Modules\Pepper2000\P2K_CIV4ImprovementInfos.xml` 3835): complementary, home
BAND, family `solar_colony`, carries `SOLAR`, refuses `CROPLAND PASTURE WOODLAND PRESERVE WATER_SURFACE`. **Yields,
build and builders stay LIVE**: 0 / 5 / 5 when built; Environmental Economics (132) 0/1/1, Planetary Economics (133)
0/1/1, Solar Ordnance (148) 0/6/6, Stellar Engine (162) 0/8/8, Kardashev Ascension (164) 0/10/10 = 0 / 31 / 31 with
every technology; `BUILD_COLONY_SOLAR_ARRAY` 1000 / 300 by Construction Ship, Martian Worker, Venus Worker, Lunar
Worker; its 16 terrains. No ladder: its three late lines do the climbing. No upgrade edge to or from the Earth
ladder (different workers, different ground). Shares with Lunar Mine, Martian Mine, Venus Surface Mine, the colony
habitats, Hydroponics, Manufactory, Extraction Facility, Lunar Arcology, Regolith Brickworks, Aerostat Habitat;
refused beside Martian Farm, Open-Sky Fields, Steppe Farmstead, Frost-Hardy Orchard, Regolith Gardens, Tundra
Meadow, Pioneer Crust (mark added), Boreal Woodland, Crater Lake (mark added). On those the Rectenna Field is the
energy layer (its terrain list includes the Moon and Mars).

What it does to a colony tile (every technology): today a tile is array (0/31/31) OR Hydroponics (35/0/2) OR Lunar
Mine (0/10/2); after, Hydroponics + array = 35/31/33, Lunar Mine + array = 0/41/33. Its late lines were tuned as a
whole tile's use; measure M4 (section 6).

### 3.3 The arithmetic (`arithmetic_out.txt`)

**The user's sentence.** Energy = production + commerce (decision 7).

| tree column | best solar | Wind Turbine | ratio |
|---|---|---|---|
| 95 (both arrive) | 0/14/12 = 26 | 0/7/6 = 13 | 2.00 |
| 108 (Photovoltaic Park) | 0/22/18 = 40 | 13 | 3.08 |
| 127 (Tandem park) | 0/30/24 = 54 | 13 | 4.15 |
| 132 | 0/32/28 = 60 | 0/8/7 = 15 | 4.00 |
| 146 (every technology) | 0/34/30 = 64 | 0/9/9 = 18 | 3.56 |

"A lot more than a wind turbine": holds at every column; twice at the start and about three and a half times at the
end, as decision 6 says. LIVE today the ratio is 0.46 at column 95 (6 against 13) and 0.72 at the end (13 against 18).

**The stack against the best live late tiles** (improvement alone, every technology, no resource, no route):

| tile | F / P / C | energy | worker value |
|---|---|---|---|
| LIVE Vertical Farm | 21 / 1 / 12 | 13 | 290 |
| LIVE Core Mine on coal (best mine on a resource) | 0 / 22 / 2 | 24 | 188 |
| LIVE Modern Mine on coal | 0 / 20 / 1 | 21 | 166 |
| LIVE Suburbs (top of the town line) | 1 / 6 / 16 | 22 | 154 |
| LIVE Hybrid Forest | 2 / 12 / 6 | 18 | 152 |
| LIVE Farm, irrigated, on rice (late traditional farm) | 14 / 0 / 2 | 2 | 152 |
| LIVE Core Mine | 0 / 15 / 2 | 17 | 132 |
| Tandem park alone | 0 / 34 / 30 | 64 | 452 |
| Wind Turbine + Tandem park (what the two complementary places add) | 0 / 43 / 39 | 82 | 578 |
| **Core Mine + Wind Turbine + Tandem park** (the guide's tile) | 0 / 58 / 41 | 99 | 710 |
| Suburbs + Wind Turbine + Tandem park | 1 / 49 / 55 | 104 | 732 |
| **Vertical Farm + Wind Turbine + Tandem park** | 21 / 44 / 51 | 95 | 868 |
| Vertical Farm + Centre Pivot + Rectenna (the food-leaning stack) | 26 / 21 / 29 | 50 | 602 |
| Farm (irrigated) + Wind Turbine + Airborne Wind | 11 / 17 / 19 | 36 | 360 |
| Hybrid Forest + Airborne Wind + Apiary | 4 / 20 / 15 | 35 | 290 |

What I found:

1. **Mine + turbine + solar does not make the other late tiles pointless - it is not even the best one.** The same
   0 / 43 / 39 lands on every primary that takes both, so the order among them stays as it is today: Vertical Farm
   stack 868, Suburbs stack 732, mine stack 710. Flat fertile land still wants a Vertical Farm, hills a mine.
2. **But the two complementary places become the tile.** 82 energy beside a primary worth 13 to 24: the primary is
   12 to 23 percent of its tile. Which primary to build matters much less than whether the tile takes turbine and
   solar at all. That is the price of "a lot more" on a layer that stacks, and it is what makes the land-use marks the
   real decision of the round.
3. **Tiles that refuse solar fall far behind, woodland farthest.** A Hybrid Forest takes neither solar (WOODLAND) nor,
   in practice, a turbine (its build clears the forest, rule 1.2): 152 against 710 to 868. Traditional farms and
   pastures escape by upgrading to Vertical Farms; forests and preserves do not. Without help every late forest is
   worth clearing. This plan gives green tiles their own layers - Airborne Wind (stands in a clearing, removes no
   feature), Apiary, Hedgerows / Shelterbelt, Rectenna over cropland - which lift a forest tile to 290 and a
   pivot-and-mesh farm tile to 602. That narrows the gap and does not close it; the health (+1 per Hybrid Forest,
   LIVE `iHealthPercent` 100) and the air-pollution sink (-5) are what a forest is kept for. I think that is the
   right tension and propose no number change for it.
4. **City scale - the number nobody has yet.** Tile yields are multiplied by the city's percent modifiers; flat
   building yields are not (memory `space-production-gap`, caveat of 2026-11-10). A late Earth city that blankets 24
   land tiles gains 24 x 43 = 1,032 base production and 24 x 39 = 936 base commerce. With the +980 percent production
   modifier of the August model (UNVERIFIED in the game) that is about 11,000 production per city - as much as the
   whole 340-citizen test megacity makes (10,388, `bench\r9tools\runs\mega_report.md`). The guide calls the lift
   "deliberate ... for late Earth tiles, which trail space tiles": true per TILE (Space Solar Array 21/31/31, Capture
   Rig 2/46/42), but per CITY Earth already leads space in production, and this widens the lead.
5. **Verdict on decisions 6 and 17: the numbers are consistent with the user's sentence and I do not ask to change
   them now.** I ask for measure M1 (section 6) before the install and name the correction in advance, so that it is
   not improvised: if a blanketed late Earth city gains more than half again in production, cut only the top rung to
   0 / 26 / 20 when built and 0 / 30 / 26 with every technology (Wireless Electricity 0/1/2, Environmental Economics
   0/1/2, Weather Control 0/2/2 unchanged; 56 energy, 3.1 turbines) and leave rungs 1 and 2 alone. Whatever M1 says,
   the user should be told the measured city figure, as round 9 did with research and gold.
6. **A side effect outside solar:** the same layer rule makes the Watermill (2/3/1, column 43) and the Windmill
   (2/1/3, column 48) additive from the Classical era: a riverside farm keeps its farm and gains the mill. That is
   the feature working, and an early lift of about half a tile's yield on river and hill tiles (open question 8).

### 3.4 Solar Fuel Array (decision 24)

Carries SOLAR and INDUSTRY and refuses SOLAR (no rung shares its tile); 0/11/2 -> **0/36/18** when built, Weather Control 0/1/1 -> 0/2/2 (0/38/20 with every technology), all else live.
With a Wind Turbine it makes 69 against 75 for no primary + Tandem park + turbine at column 138 (**92.0 percent**) and 76 against 82 at 146 (**92.7 percent**).

## 4. Wind: no rung on the turbine's ladder; the Airborne Wind Station beside it (batch GS)

A rung above the Wind Turbine does **not** earn its place: decision 6 keeps the turbine's numbers, a stronger top
rung would pull the solar ratio from 3.6 down to about 2.5, and an automatic upgrade is no decision. What earns a
place is wind for ground that can be neither covered nor cleared:

`IMPROVEMENT_HZ_AIRBORNE_WIND`, **Airborne Wind Station**, own family `airwind` (NOT an upgrade of the turbine; both
may stand on one tile), home NW. Technology Autonomous Vehicles (116, Information: a tethered wing is flown by an
autopilot). 0 / 6 / 5 when built; Wireless Electricity (129) 0/1/1, Weather Control (146) 0/1/2; 0 / 8 / 8 with
every technology - always a little under the turbine (13 -> 18 energy against its 11 -> 16), so it never replaces
one. All 17 land terrains, hills too, **also lush, marsh and muddy ground, where no Wind Turbine may stand** (the
turbine's LIVE list has 14 terrains, `X\CIV4ImprovementInfos.xml` 8607-8664). Its build removes no feature: it is
the one energy layer a forest improvement can have. Carries `AIRSPACE`, refuses nothing; the Rectenna Field and the
Broadcast Mast refuse `AIRSPACE`. `BUILD_HZ_AIRBORNE_WIND` 1200 / 60, the 4 Vertical-Farm units. Where it is used:
Hybrid Forest tiles; Vertical Farms on lush / marsh / muddy ground (with solar); cropland before 129 (Farm + turbine
+ airborne = 11 / 17 / 19). AI: adds 78; the turbine (92) and solar (184) go first, so it lands where those cannot.

## 5. New complementary improvements

Every Type: `bSecondaryLayer 1`; full row in `CONTENT_R10.tsv` (terrain lists, tags, builders, model, pedia line). "+T
(col) y" = `TechYieldChanges`. Builder sets are named by a live build so that the writer copies a real list: F27 = the
27 units that carry `BUILD_FARM`; M23 = `BUILD_WATERMILL`; T7 = `BUILD_MODERN_WINDMILL`; V4 = `BUILD_VERTICAL_FARM`;
B5 = `BUILD_HZ_TIDE_MILL`; B2 = `BUILD_SEA_MILL`; C4 = `BUILD_COLONY_SOLAR_ARRAY`; S3 = `BUILD_HZ_HABITAT_OUTPOST`.
Builds are given to units by `zDepend_Horizons_<batch>_CIV4UnitInfos.xml` merge entries (`Type`, `Builds`,
`FormationType FORMATION_TYPE_DEFAULT` restated: round 3's proven shape).

### 5.1 Land (batch GL, 13 Types)

| # | Type (`IMPROVEMENT_HZ_`) / name | technology (col, era) | home / family | built -> every tech | where | carries / refuses | other effects (live tag) | build time / cost, units |
|---|---|---|---|---|---|---|---|---|
| L1 | `APIARY` Apiary | Apiculture (22, Ancient) | CE / apiary | 1/0/0 -> 2/0/1 (+Selective Breeding (67) 0/0/1, +Agricultural Engineering (75) 1/0/0) | 7 fertile terrains or a forest / savanna / jungle / bamboo / tall-grass feature; `PrereqNatureYields` food 1 | - / MINING INDUSTRY | `iUniqueRange` 1 | 200 / 3, F27 |
| L2 | `WAYSIDE_SHRINE` Wayside Shrine | Ceremony (25, Ancient) | CN / shrine | 0/0/0 -> 0/0/4 (+Priesthood (27) 0/0/1, +Pilgrimage (48) 0/0/1, +Tourism (94) 0/0/2) | any land, hills too | - / MINING INDUSTRY | `iCulture` 3, `iCultureRange` 1; `iUniqueRange` 2 | 300 / 5, F27 |
| L3 | `TERRACES` Terraces | Terrace Farming (28, Ancient) | BAND / terraces | 1/0/0 -> 3/0/0 (+Agricultural Tools (49) 1/0/0, +Agricultural Engineering (75) 1/0/0); `IrrigatedYieldChange` 1/0/0 | hills only | CROPLAND / MINING INDUSTRY WOODLAND PRESERVE | `bCarriesIrrigation` 1 | 700 / 10, F27; removes what `BUILD_FARM` removes |
| L4 | `QANAT` Qanat | Qanats (38, Classical) | CW / qanat | 0/0/0 | 9 dry terrains, and any hills | WATERWORKS / - | `bCarriesIrrigation` 1 | 600 / 10, F27 |
| L5 | `HEDGEROWS` Hedgerows | Crop Rotation (48, Medieval) | BAND / hedge | 1/0/0 -> 1/0/1 (+Selective Breeding (67) 0/0/1) | 7 fertile terrains, hills too | WOODLAND / MINING INDUSTRY SETTLEMENT | `iDefenseModifier` 10; `iHealthPercent` 25; upgrade -> Shelterbelt, 25 | 500 / 8, F27 |
| L6 | `SHELTERBELT` Shelterbelt | Silviculture (62, Renaissance) | BAND / hedge | 1/1/0 -> 2/1/1 (+Ecology (95) 1/0/0, +Ecological Engineering (110) 0/0/1) | as Hedgerows | WOODLAND / **WIND** MINING INDUSTRY SETTLEMENT | `iDefenseModifier` 15; `iHealthPercent` 50; air pollution -3 (`PropertyManipulators`); pillage -> Hedgerows | 900 / 20, F27 |
| L7 | `WAYSIDE_INN` Wayside Inn | Merchant Inns (50, Medieval) | NW / inn | 0/0/1 -> 0/0/4 (+Turnpike Roads (57), +Package Tours (81), +Tourism (94): 0/0/1 each); `RouteYieldChanges` Road 0/0/1, Paved Road and railways 0/0/2, Highway and later 0/0/3 | any land, hills too | - / MINING INDUSTRY PRESERVE | `iUniqueRange` 2 | 500 / 20, M23 |
| L8 | `PUMPJACK` Pumpjack | Oil Drilling (81, Industrial) | CE / prospect | 0/1/1 -> 0/2/2 (+Petrochemicals (82) 0/0/1, +Modern Seismology (96) 0/1/0), +0/2/2 from the resource | ONLY on Oil or Natural Gas (`bBonusMakesValid`, `bBonusTrade`, `iDepletionRand` 1000 as the live well) | INDUSTRY / PRESERVE WATER_SURFACE | water pollution +2 | 800 / 40, T7 |
| L9 | `BROADCAST_MAST` Broadcast Mast | Television (90, Atomic) | NW / broadcast | 0/0/2 -> 0/0/4 (+Mass Media (92), +Communication Networks (108): 0/0/1 each) | hills only | - / AIRSPACE | `iCulture` 40, `iCultureRange` 2; `iUniqueRange` 3 | 800 / 60, T7 |
| L10 | `CENTRE_PIVOT` Centre-Pivot Irrigation | Green Revolution (93, Atomic) | CW / pivot | 3/0/0 -> 5/0/1 (+Gene Manipulation (106) 1/0/0, +Precision Agriculture (114) 1/0/1) | flat PLAINS SCRUB GRASSLAND DESERT BARREN; `bRequiresIrrigation`; `bNoFreshWater` | CROPLAND WATERWORKS / WOODLAND MINING INDUSTRY SETTLEMENT PRESERVE | `bCarriesIrrigation` 1; water pollution +1 | 1000 / 40, T7; removes what `BUILD_FARM` removes |
| L11 | `SEISMIC_SURVEY` Seismic Survey Station | Modern Seismology (96, Atomic) | CE / prospect | 0/0/1 -> 0/1/2 (+Plate Tectonics (97) 0/0/1, +Nanomining (142) 0/1/0) | any land, hills too | - / PRESERVE | `iDiscoverRand`: Oil 300, Natural Gas 300, Coal 600, Geothermal Energy 600; `iUniqueRange` 2; upgrade -> Pumpjack, 5 | 600 / 30, T7 |
| L12 | `RECTENNA_FIELD` Rectenna Field | Orbital Solar Power (128, Nanotech) | BAND / rectenna | 0/14/10 -> 0/20/16 (+Wireless Electricity (129) 0/2/2, +Interplanetary Power Beaming (152) 0/4/4) | flat; any Earth land and the 13 lunar / Martian terrains | - / SOLAR WOODLAND SETTLEMENT AIRSPACE PRESERVE | build needs `BONUS_HZ_BEAMED_POWER` (`PrereqBonusTypes`) | 2000 / 250, V4 + C4 |
| L13 | `CARBON_CAPTURE` Carbon-Capture Array | Carbon Capture (131, Nanotech) | CE / capture | 0/-2/2 -> 0/-1/5 (+Environmental Economics (132) 0/0/2, +Planetary Climate Engineering (147) 0/1/1) | any land, hills too | INDUSTRY / PRESERVE | air pollution -12; `iHealthPercent` 50 | 1800 / 300, V4 |

The decision each one gives the player, and the AI's reading:

- **L1 Apiary.** No two side by side, so at most every fourth tile: which green tiles, and which other layer gives
  way (it stands with farm, orchard, pasture, forest improvements, even solar; not with mines or industry). AI: adds
  10, a cheap filler on worked green tiles. Fine.
- **L2 Wayside Shrine.** The first border tool: 3 culture a turn onto the ring around it claims unowned ground
  (rule 1.4) long before a town does; one per 5 x 5 block. AI: worth nothing until Priesthood and the AI does not
  value plot culture (`S\CvCityAI.cpp` 7814 is commented out), so it builds it late and rarely. It does not matter:
  the AI's borders grow from its cities as today.
- **L3 Terraces.** A hill is a mine OR a terraced hill: Terraces refuse MINING, feed the city (up to 4 food
  irrigated), carry water across the ridge so that farms beyond it can be built (rule 1.3), and, much later, keep
  solar off the hill (CROPLAND). The classic early tile is hill pasture or bare hill + Terraces + Windmill. AI: on
  a bare hill the Mine adds more (32 against 10), so the AI terraces only where it wants food; once terraced it never
  mines that hill (decision 11 Q2). Acceptable; watch it in the AI test (how many hills end terraced).
- **L4 Qanat.** No yield at all: it is a link. It carries irrigation through dry ground and hills AND through tiles
  whose primary does not carry (a town, a mine, a plantation). AI: built by its irrigation routine only
  (`R10\ENGINE_AI_BUILD.md` B.4), which is exactly right.
- **L5 / L6 Hedgerows -> Shelterbelt.** The "keep it green" layer of farmland: food, health, a defence bonus
  (bocage) and from the Shelterbelt on an air-pollution sink - against energy: both carry WOODLAND (solar and the
  rectenna refuse the tile) and the Shelterbelt refuses WIND, so its upgrade waits while a windmill or turbine
  stands there, and no turbine can be added afterwards. AI: adds 10 to 34; it will hedge free green tiles early and
  thereby keep solar off them later, because it never removes a complementary. That makes AI land greener and
  weaker than a human's. To watch in the AI test; the lever is the Hedgerows' food (0 instead of 1 makes the AI skip it).
- **L7 Wayside Inn.** Pays by the road under it: 1 commerce off the road, up to 7 on a highway with every
  technology; one per 5 x 5 block. It rewards routing roads through worked tiles and upgrading them. AI: filler on
  road tiles.
- **L8 Pumpjack.** Connects oil or gas WITHOUT replacing the primary: the farm, town or solar park over an oil field
  stays (rule 6 of the guide: a resource is connected once, by any layer). Weaker than the primary Hydrocarbon Well
  (LIVE 0/7/6 + 0/2/2), which stays the choice on bare ground. AI: its resource routine adds exactly such providers
  (`ENGINE_AI_BUILD.md` B.1.6).
- **L9 Broadcast Mast.** Culture 40 at range 2 from a hill, one per 7 x 7 block: the late border tool. Refuses
  AIRSPACE (no kites round a guyed mast). AI: rarely builds it; no matter.
- **L10 Centre-Pivot Irrigation.** Food for energy: +5 food and an irrigation link, but it marks the tile CROPLAND, so
  solar is refused there - also beside a Vertical Farm, which alone would take solar. Needs an irrigated neighbour and
  NO river or lake beside the tile: the far end of a chain, and bare desert (5/0/1 from sand, no primary needed).
  AI: adds 30 to 56 and will be built on dry farm tiles; from Solar Power on the AI's free tiles get solar first
  (184), so the AI ends with pivots mainly where solar was refused anyway.
- **L11 Seismic Survey Station.** A bet: a worked tile with a station can strike oil or gas (300) or coal /
  geothermal (600) on ITSELF - live odds for oil are 2,500 under a Hydrocarbon Well and 5,000 under a Tar Gatherer.
  One strike per tile (rule 1.7); on oil or gas the station turns into a Pumpjack by itself in 5 turns. Not within 2
  tiles of another station or Pumpjack. AI: adds 6, built as filler, so AIs find oil too. Odds are the tuning
  lever (Snail multiplies them by its hammer-cost percent).
- **L12 Rectenna Field.** The energy layer of land that refuses solar - cropland, pasture, pivot circles, green Mars -
  for an empire that makes Beamed Power in orbit (round 3's transmitters) and has it on the tile's network when the
  field is built. 0/20/16 at the end: less than half a Tandem park, which is the point: the crop stays. AI: adds 172
  once the resource is connected, so AIs with orbital transmitters use it.
- **L13 Carbon-Capture Array.** Buys clean air with production: -12 air pollution on its tile and neighbours (a
  Manufacturing Complex makes +10) and half a health, for 2 production less and a little commerce. AI: adds -4, the AI
  never builds it; it changes nothing against today.

### 5.2 Water (batch GW, 5 Types)

All `bWaterImprovement 1`. LIVE water complementaries for comparison: Sea Mill 0/0/4 -> 0/0/8 (14 water terrains),
Tide Mill 0/1/0 -> 0/2/0 and Tidal Harness -2/3/2 -> -2/5/4 (coast).

| # | Type / name | technology (col, era) | home / family | built -> every tech | where | carries / refuses | other effects | build, units |
|---|---|---|---|---|---|---|---|---|
| W1 | `NAVIGATION_BUOY` Navigation Buoy | Navigation (59, Renaissance) | CW / buoy | 0/0/1 -> 0/0/3 (+Coast Guard (88), +Satellite Navigation (106): 0/0/1 each) | coast, deep coast, sea (9 terrains), lake shore | - / - | `iVisibilityChange` 1; `iUniqueRange` 2 | 300 / 10, B5 |
| W2 | `ARTIFICIAL_REEF` Artificial Reef | Marine Biology (71, Industrial) | CE / reef | 1/0/0 -> 2/0/0 (+Aquaculture (106) 1/0/0) | the 3 coast terrains, lake shore | SEABED / SEABED | `iDiscoverRand` 800 for each of the ten sea resources of Fishing Boats; water pollution -2 | 600 / 20, B5 |
| W3 | `OFFSHORE_WIND_FARM` Offshore Wind Farm | Renewable Energy (108, Information) | NE / seawind | 0/8/8 -> 0/10/11 (+Wireless Electricity (129) 0/1/1, +Weather Control (146) 0/1/2) | coast, deep coast, sea (9 terrains) | WIND_SEA / - | upgrade target of the LIVE Sea Mill (edge added by GX, 20); pillage -> Sea Mill | 1600 / 120, B2 |
| W4 | `FLOATING_SOLAR` Floating Solar | Ecological Engineering (110, Information) | BAND / solar_float | 0/12/10 -> 0/18/16 (+Grid Storage (114) 0/1/1, +Plastic Electronics (127) 0/3/3, +Wireless Electricity (129) 0/1/1, +Environmental Economics (132) 0/1/1) | LAKE, LAKE_SHORE | SOLAR WATER_SURFACE / WATER_SURFACE PRESERVE | - | 1800 / 100, B2 |
| W5 | `WAVE_CONVERTER` Wave-Energy Converter | Marine Architecture (119, Information) | BAND / wave | 0/4/3 -> 0/6/5 (+Wireless Electricity (129), +Weather Control (146): 0/1/1 each) | ocean, deep sea, trench (9 terrains) | - / - | - | 1500 / 100, B2 |

- **W1 Navigation Buoy**: the water's watchtower (a ship on the tile sees one tile farther) with a little commerce;
  spaced 3 apart. A small early layer for fishing tiles. AI: filler.
- **W2 Artificial Reef**: grows food and, worked, can bring a sea resource onto its tile (rule 1.7); a water-pollution
  sink. Refuses SEABED, which GX gives to Offshore Platform, Extraction Facility and Submerged Town. AI: filler.
- **W3 Offshore Wind Farm**: honest label - it is a ladder rung, the sea's counterpart of the solar ladder, and the
  first production a water tile can make (Sea Mill: commerce only). The rule it adds: shelf only. On deep sea the
  Sea Mill stays a Sea Mill (an upgrade target must be legal on the tile). 21 energy at the end against the land
  turbine's 18: water tiles have no solar and stay far behind land (boats + farm + harness about 3/15/20).
- **W4 Floating Solar**: a lake is fish OR panels - it carries and refuses WATER_SURFACE, and Fishing Boats carry it
  (`LAYERS_R10.tsv`). 34 energy at the end, between rungs 1 and 2 of the land ladder. Own family, no edge to the
  land ladder. AI: adds 156 on a lake without boats; on a lake with boats the build is refused.
- **W5 Wave-Energy Converter**: plain yield, earned by place: the only energy improvement of open ocean, deep sea and
  trench, where today nothing but the Submerged Town can be built. AI: its only build out there.

### 5.3 Space (batch GO, 2 Types + 1 live Type)

Megacity caution (memories `orbitals-round`, `firmament-round`): space tiles are rich, so the new layers are small and
pay for position, not for standing there.

| # | Type / name | technology (col, era) | home / family | built -> every tech | where | effects | build, units |
|---|---|---|---|---|---|---|---|
| O1 | `PROPELLANT_DEPOT` Propellant Depot | Reusable Launchers (121, Information) | CE / depot | 0/1/1 -> 0/3/4 (+Cycler Orbits (139) 0/1/1, +Colony Arcology (151) 0/1/2); `RouteYieldChanges`: Orbital / Solar Trajectory, Hop Network 0/2/2, Tether Relay 0/2/3, Depot Lane 0/3/3 | the 4 open-space terrains | `iUniqueRange` 1 | 2500 / 400, S3 |
| O2 | `LASER_RELAY` Laser Relay Station | Interplanetary Internet (129, Nanotech) | NE / relay | 0/0/3 -> 0/0/6 (+Interstellar Laser Links (153) 0/0/3) | the 4 open-space terrains | `iCulture` 30, `iCultureRange` 2; `iUniqueRange` 2 | 3000 / 500, S3 |
| - | `IMPROVEMENT_LISTENING_NODE` (LIVE, Pepper2000) | Planetary Defenses (146) | NW / lookout_space | none | cislunar space, orbit | LIVE: defence 10, sight +5, see-from 4, unique range 2 | LIVE `BUILD_LISTENING_NODE` 1000 / 200 - **no unit carries it today**; GO gives it to S3 |

- **O1 Propellant Depot**: pays on a tile that carries a trajectory route (up to 0/6/7), almost nothing off it.
  The round-3 megacity test found an orbital city without routes to be a trade network of one; this is a reason to
  lay them. At most one tile in four.
- **O2 Laser Relay Station**: the space border tool. In round 9's AI game 45 of 48 open-space resources lay outside
  all borders (memory `firmament-round`); a relay on an owned edge tile puts culture two tiles out and pulls them in.
- **Listening Node**: dead content today (a build without a builder). As a complementary lookout it gives a habitat
  tile its watchtower. Military, so the AI skips it (decision 11 Q8). Open question 9.

## 6. Space collectors and the measures (decision 16)

**Which collectors sit beside habitats.** Space Solar Array (cislunar), Solar Concentrator (inner, outer,
trans-Neptunian), Mirror Swarm (inner): complementary, home BAND, as `LAYERS_R10.tsv`. New in this plan: each
**carries and refuses `SPACE_COLLECTOR`**, so a tile holds ONE collector (without it an inner-system habitat tile
takes swarm + concentrator: 0/54/32 beside the habitat). The Mercury Solar Array stays primary (beside the Replicator
Mine it would make a 0/102/48 tile) and round 9's Geostationary Platform, a power satellite, carries the mark so no
second collector joins it. The second complementary place of a habitat tile is for Propellant Depot, Laser Relay or
Listening Node.

Per worked tile, all technologies but Kardashev Ascension (LIVE lines, `show_key.txt`): Space Solar Array 13/23/23,
Habitat Flotilla 19/3/17, both 32/26/40; Mirror Swarm 0/29/14, flotilla + swarm 19/32/31. The round-3 megacity worked
17 tiles at 340 citizens (memory `orbitals-round`): arrays only 221/391/391, flotillas only 323/51/289, stacked
544/442/680 base.

**What to run** (`bench\scenarios\orbitals_eras.py` city, late Stellar, every live building, round 9 installed), three
set-ups of the SAME city's worked open-space tiles:
- `S_A` every worked tile holds only the collector; `S_H` only the Habitat Flotilla; `S_AH` flotilla + collector.

**What to read**: `CyCity.getYieldRate` for production and for commerce, and the food ceiling (citizens), in each.

**M2, the gate of decision 16 (cislunar megacity)**: for production and for commerce compare `S_AH` with the BETTER of
`S_A` and `S_H` - the best the player can have today with one improvement per tile. **More than +25 percent in either:
the three collectors go back to primary.** My forecast from the tile sums: against arrays-only the stack adds 51 base
production and 289 base commerce on 17 tiles and about 220 food (one to two citizens at 340, where a citizen eats
about 140). Even with a tenfold percent modifier on both that is about 500 production and 2,900 commerce against the
measured 10,388 production and 88,206 research + 34,291 gold: 5 and 2 percent. Forecast: PASS, stay complementary.
Report `S_AH` against `S_H` too (a player who protected habitats gains 391 base production, times the city's modifier):
it is information, not the gate, because the same player could have laid arrays on those tiles today.
**M3 (deep-space megacity, inner system)**: the same with the Mirror Swarm; same threshold.
**M2b**: with one Propellant Depot per four worked tiles on a route and one Laser Relay: must stay under +3 percent.

**M4, Colony Solar Array (not a gate in decision 16; my request)**: a Luna city at late Stellar, worked ground tiles
with (a) the best single improvement per tile by worker value, (b) the same primaries plus the array wherever legal.
If production or commerce rises by more than 25 percent, halve the array's three late lines (0/3/3, 0/4/4, 0/5/5 ->
0/17/17 with every technology) instead of making it primary again - decision 2's "stack with mines" should survive.

**M1, Earth (section 3.3 finding 4)**: a late Earth city of the bench's late save, every technology, (a) as it stands,
(b) Wind Turbine + Tandem park on every worked land tile that takes them. Read production and commerce. **More than
+50 percent production: apply the prepared cut of the top rung** (section 3.3 item 5). Either way report the figure.

## 7. The model list (30 new models, five groups; one model maker per group)

Rules for all (memories `c2c-3d-model-pipeline`, `atlas-round`): kit `HZ\art3d`, static NIF 20.0.0.4, built in
world units, `fScale 1.0`, origin = the model's own centre at ground level (the plot-art production moves it to its
home); **no plate, no flat base, no straight-edged opaque part at ground level**; anything that touches the ground
ends below it or in a soft blended skirt; tops of ground parts at most 2 above the origin; 150 to 900 triangles, one
128 or 256 texture; judged in a real game picture beside a mine, a farm and a town before it is called done. BAND
models are THREE separate small pieces (SW, S, SE), each following the ground on its own - never one 180-wide sheet.
None is animated (the kit writes static models); the only animated models are live ones.

**Group A - solar ground (5).** Pieces must leave 10 units free toward the centre square (the mine's heaps).
| id | Type | what it is | pieces, size | must not be |
|---|---|---|---|---|
| A1 | Solar Panels | fixed-tilt rows of blue panels on low frames | 3 x (50 x 40, 8 high) | a blue slab; rows need gaps and posts |
| A2 | Photovoltaic Park | single-axis tracker rows, turned 30 degrees, one inverter hut | 3 x (55 x 42, 10 high) | the same look as A1 |
| A3 | Tandem-Cell Solar Park | dense dark violet bifacial rows, two battery blocks | 3 x (58 x 44, 12 high) | so dense that no ground shows between rows |
| A4 | Colony Solar Array | A1's geometry, dust-grey frames, gold foil, on pads | 3 x (50 x 40, 8 high) | Earth-blue on regolith |
| A5 | Rectenna Field | see-through dipole mesh on thin posts (alpha-cutout) | 3 x (55 x 42, 14 high) | opaque; the crop must show through |

**Group B - space (5).** Float at z 20 to 45, read on black beside the Starbase model (habitats); round 9's rules for
lines and glows (`HZ\content\r9\MODELS_R9.md`).
| id | Type | what it is | size |
|---|---|---|---|
| B1 | Space Solar Array | two blanket wings on a centre truss, blue-gold | 70 x 24 |
| B2 | Solar Concentrator | faceted mirror dish with a receiver on three struts | 44 x 44 |
| B3 | Mirror Swarm | loose sheet of about forty small glinting mirrors round a dark receiver | 70 x 30 |
| B4 | Propellant Depot | four white tanks behind a sunshade cone, docking boom | 34 x 20 |
| B5 | Laser Relay Station | truss, two gimballed telescopes, radiator fin | 26 x 18 |

**Group C - water works (6).**
| id | Type | what it is | size | must not be |
|---|---|---|---|---|
| C1 | Watermill (also Tide Mill at 0.9) | mill house, undershot wheel, short stone leat sinking at both ends | 32 x 28, 24 high | the live model's ground plate |
| C2 | Hydro Dam | curved concrete wall, powerhouse at its foot, one pylon | 46 x 20, 26 high | a water plate behind the wall; wider than 60 |
| C3 | Tidal Harness | short barrage wall with three turbine housings and a gantry | 44 x 14, 10 high | half the plot, as the live one |
| C4 | Navigation Buoy | red can buoy, topmark, bell cage | 10 x 10, 16 high | smaller than 10: it vanishes at game zoom |
| C5 | Floating Solar | panel rafts on pontoons with a walkway | 3 x (50 x 36, 5 high) | one raft |
| C6 | Wave-Energy Converter | three red hinged tube "snakes" head to the swell | 3 x (60 x 6, 4 high) | pipes on the seabed |

**Group D - field and farm (6).**
| id | Type | what it is | size | must not be |
|---|---|---|---|---|
| D1 | Apiary | six straw skeps on a bench under a lean-to (era art: white box hives from Industrial) | 24 x 16, 12 high | dark specks: pale straw on a pale patch |
| D2 | Terraces | three curved dry-stone retaining walls stepping down, ends sunk | 3 x (55 x 10, 6 high) | flat steps or plates; walls only |
| D3 | Hedgerows | three low hedge lines, a gate, two standard trees | 3 x (55 x 8, 10 high) | a green box: an irregular top |
| D4 | Shelterbelt | three staggered rows of tall poplars over the hedge line | 3 x (55 x 12, 40 high) | a wall of green |
| D5 | Centre-Pivot Irrigation | pump house and a 60-long truss on four wheeled towers | 64 x 10, 12 high | a crop-circle disc on the ground |
| D6 | Qanat | a line of five ring-shaped spoil mounds ending in a stone outlet and channel | 50 x 14, 6 high | craters with hard rims |

**Group E - survey, digs and works (8).**
| id | Type | what it is | size |
|---|---|---|---|
| E1 | Archaeological Site | stepped trench cut below ground, spoil heap, sieve frame, awning | 30 x 26, 10 high |
| E2 | Fossil Dig Site | E1's pit with plaster-jacketed bones and a tripod hoist | 30 x 26, 16 high |
| E3 | Wayside Shrine | small roofed stone shrine, offering step, marker post | 18 x 18, 22 high |
| E4 | Wayside Inn | two-storey inn, yard gate, hanging sign | 28 x 24, 24 high |
| E5 | Pumpjack | A-frame, walking beam half raised, horsehead, small tank | 26 x 12, 20 high |
| E6 | Seismic Survey Station | recording cabin, vibrator truck, a line of geophone stakes | 30 x 16, 12 high |
| E7 | Carbon-Capture Array | wall of twelve fan boxes on a pipe rack, two sorbent columns | 34 x 12, 18 high |
| E8 | Airborne Wind Station | winch hut, taut tether (one camera-facing ribbon), rigid kite wing at z 140 | hut 22 x 22; wing span 30 |

**Live models reused (no new art):** Broadcast Mast = `Art/terrain/Improvements/RadioTower/RadioTower.nif` at 1.8 (the
Radio Tower's art define uses 1.5; the model is authored off-centre, the production needs the same translate);
Offshore Wind Farm = `Art/Structures/Improvements/WindMill/windmill_mod.nif` at 1.0 (Sea Mill 0.75; animated, turns
on worked tiles); Artificial Reef = `Art/terrain/features/coral/coral.nif` at 0.25 (the Coral Reef feature 0.45);
Listening Node = its live `Radar.nif` at 0.45; Groundwater Well = its live `OilWell.nif` at 0.8 with a translate to CW.

Count: 5 + 5 + 6 + 6 + 8 = **30**. To stay there I cut content, not model quality: section 11.

## 8. Re-tagging review (batch GX): diff to `LAYERS_R10.tsv`, not applied

Read again against the live XML, rounds 3, 8 and 9 included. The 21 complementary Types stand, with these changes:

| Type | change | why |
|---|---|---|
| WINDMILL, MODERN_WINDMILL | carries WIND | the Shelterbelt refuses it; nothing else changes (they still refuse nothing) |
| GROUNDWATER_WELL | home C -> CW | so that CN is free for the mills; never needed beside Qanat / pivot |
| SEA_MILL | + `ImprovementUpgrade` HZ_OFFSHORE_WIND_FARM, `iUpgradeTime` 20 | section 5.2 |
| HZ_TIDE_MILL | + `ImprovementUpgrade` TIDAL_HARNESS, `iUpgradeTime` 20 | the table's planned edge. Checked: the harness is legal on both mill terrains (COAST, COAST_POLAR); its technology is Ecology (95); the upgrade costs the tile 2 food (0/2/0 -> -2/5/4, worker value +28), acceptable beside Fishing Boats |
| TIDAL_HARNESS | + `ImprovementPillage` HZ_TIDE_MILL | closes the family |
| SPACE_SOLAR_ARRAY, SOLAR_CONCENTRATOR, HZ_MIRROR_SWARM | + refuses SPACE_COLLECTOR | one collector per tile (section 6) |
| **LISTENING_NODE** (Pepper2000) | NEW row: complementary, NW, family lookout_space | a watchtower of space: military, no acts-as-city, no zone of control (LIVE, `P2K_CIV4ImprovementInfos.xml` 3958) |
| HZ_GEOSTATIONARY_PLATFORM (round 9), MERCURY_SOLAR_ARRAY | primary; carries SPACE_COLLECTOR | they are their tile's collector |
| HZ_SOLAR_FUEL_ARRAY | primary; carries INDUSTRY; **no SOLAR mark** | with a SOLAR refusal it would be dead content beside the new ladder (open question 4) |
| WORKSHOP, FACTORY, MANUFACTURING_COMPLEX, GEOTHERMAL_FACTORY, HYDROCARBON_WELL, TAR_GATHERER, HZ_REGOLITH_BRICKWORKS, COLONY_MANUFACTORY | carries INDUSTRY | Apiary, shrine, inn, hedges, Terraces, pivot refuse it |
| PEAT_CUTTER, SALT_GATHERER, STONE_TOOLS_WORKSHOP, LUNAR_MINE, LUNAR_MINING_OUTPOST, MARTIAN_MINE, VENUS_SURFACE_MINE, ASTEROID_MINE, COLONY_EXTRACTION_FACILITY, HZ_REPLICATOR_MINE, HZ_ICE_BOREHOLE, HZ_DUNE_QUARRY | carries MINING | the mine rule of the table, applied to rounds 8 and Pepper2000 too; now refused by Terraces, Apiary, hedges, pivot |
| DESERT_CAMP, WETLANDS_CAMP | carries CROPLAND | plants gathered from open ground, like Mushroom Gatherer and Thatch Cutter already in the table |
| HZ_PIONEER_CRUST (round 8) | carries PASTURE | living ground cover; unmarked, an array may be laid on it and its growth into Tundra Meadow (PASTURE) then waits for ever |
| GEOGLYPH, MOAI, MACHU_PICCHU | carries PRESERVE | heritage ground: no solar on a geoglyph |
| HZ_CRATER_LAKE (round 8), HZ_SALT_PANS | carries WATER_SURFACE | the solar family now refuses it |
| OFFSHORE_PLATFORM, EXTRACTION_FACILITY | carries SEABED INDUSTRY | the Artificial Reef refuses SEABED |
| SUBMERGED_TOWN | carries SEABED SETTLEMENT | as above |
| COLONY_HABITAT_SMALL / MEDIUM / LARGE / HUGE, LUNAR_ARCOLOGY | carries SETTLEMENT | the Rectenna Field refuses it |
| WATERMILL, HYDRO_DAM, ARCHEOLOGICAL_SITE, FOSSIL_DIG_SITE | home "C" = CN; new models C1, C2, E1, E2 | art only |

Looked at and left as the table has them: every watchtower and the Radar Tower; the **Radio Tower** - it is valid
on peaks ONLY (`bPeakImprovement`, `bPeakMakesValid`, no terrain list: `X\CIV4ImprovementInfos.xml` 8729-8755), so it
only ever shares with Mountain Mine and Machu Picchu and its home never collides; the Aquatic Anti-Air Defence; the
Aquatic Forcefield, forts, bases, goody huts, beacons and lighthouses (primary or outside, decisions 13 G3, G4); the
11 round-9 per-resource improvements (primary; they take complementaries like any primary: a Capture Rig with a Space
Solar Array is a very rich tile, covered by measure M2 because such tiles are one or two per city); HZ_POLAR_STATION,
HZ_SEAL_CAMP, the round-8 farm / meadow / woodland marks; Hunting Camp and Scavenging Camp (unmarked: they grow into
the Hunting Preserve and the herd line, which are marked, long before Solar Power; a camp that survived until then
could take solar and would then never become a preserve - accepted). The fort line gets no MILITARY mark: nothing
refuses it in this plan.

**Not a mark, but found on the way:** rule 1.2 (wind builds clear the forest under a lumber primary) and the
Listening Node without a builder.

## 9. Texts and screens (batches GU, GK)

Keys the DLL already asks for (`R10\engine\core1\xml\Horizons_GE_CIV4GameText.xml`, `core2\xml\Horizons_GL_CIV4GameText.xml`,
29 first drafts) with my wording, then the texts that are still missing. `%s1`... = the engine's arguments.

| key | first wording |
|---|---|
| `TXT_KEY_GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS` | Map - Several Improvements per Tile |
| `..._HELP` | A tile holds one main improvement - a farm, a mine, a town - and up to two complementary ones beside it, such as a windmill, a watchtower or solar panels. Everything on the tile adds up. Some refuse to share: solar panels cannot stand on cropland, pasture or woodland. With the option off every improvement replaces what stands on the tile. |
| `TXT_KEY_STRATA_PLOT_COMPLEMENTARY` (tile hover) | %s1 (beside) |
| `TXT_KEY_STRATA_HELP_COMPLEMENTARY` (pedia, improvement help) | Complementary: stands beside the tile's main improvement. A tile holds two complementary improvements of different families. |
| `TXT_KEY_STRATA_HELP_COMPLEMENTARY_OPTION_OFF` | Complementary in games with Several Improvements per Tile; in this game it is the tile's only improvement. |
| `TXT_KEY_STRATA_HELP_LAND_USE` | Uses the land as: %s1 |
| `TXT_KEY_STRATA_HELP_REFUSES` | Cannot share a tile with: %s1 |
| `TXT_KEY_STRATA_ACTION_KEEPS` (build help) | Keeps the %s1 |
| `TXT_KEY_STRATA_ACTION_REPLACES` | Replaces the %s1 (same family) |
| `TXT_KEY_STRATA_ACTION_DOWNGRADE` (red, refusal 2) | Not built: the %s1 here is the better of the two |
| `TXT_KEY_STRATA_ACTION_NO_ROOM` (red, refusal 3) | Not built: this tile already has two complementary improvements |
| `TXT_KEY_STRATA_ACTION_LAND_USE` (red, refusal 4) | Not built: cannot share a tile with the %s1 |
| `TXT_KEY_STRATA_ACTION_FEATURE_NEEDED` (red, decision 11 Q4) | Not built: it would clear the %s2 that the %s1 needs |
| `TXT_KEY_LANDUSE_*` (16) | cropland; pasture; woodland; nature preserve; solar field; wind turbines; offshore wind; waterworks; mining; industry; settlement; military works; open water; seabed; airspace; space collector |

Missing (new keys; names are proposals):

| key | where | first wording |
|---|---|---|
| `TXT_KEY_STRATA_ACTION_DESTROYS` | build help, red (decision 13 G1). The core-2 paper names the line; its text file has no key for it - check which key the DLL asks for | Will destroy the %s1: it cannot share a tile with a %s2 |
| `TXT_KEY_STRATA_UPGRADE_WAITS` | tile hover, under the improvement's upgrade line (decision 22 D2; the DLL does not print it yet, `R10\ENGINE_AI_BUILD.md` section 4) | Will not grow into %s1 while the %s2 stands here (they cannot share a tile). |
| `TXT_KEY_STRATA_UPGRADE_WAITS_COMPLEMENTARY` | the same for a complementary whose target conflicts (Hedgerows under a Windmill) | The %s1 will not become a %s2 while the %s3 stands here. |
| `TXT_KEY_PLAYER_OPTION_WORKERS_LEAVE_OLD_IMPS_HELP` (LIVE key, `X\..\GameInfo\CIV4PlayerOptionInfos.xml` 79; decision 11 Q3) - a Horizons override of the text | player options | Automated workers never replace an improvement. They may still add a complementary improvement to a free place beside it, but they will not swap one for a better one of its family (a Windmill stays until it grows into a Wind Turbine by itself). |
| `TXT_KEY_STRATA_PILLAGE_TARGET` | pillage button help | Pillaging takes the newest complementary improvement first: the %s1. |
| `TXT_KEY_STRATA_MSG_DESTROYED` | event log, when a primary build destroyed a layer | The %s1 near %s2 was cleared to make room for the %s3. |
| `TXT_KEY_STRATA_RECOMMEND_ADD` | worker button recommendation (not layer-aware yet, `ENGINE_AI_BUILD.md` section 4) | Recommended: adds to the %s1 |
| `TXT_KEY_CONCEPT_HZ_SHARING_A_TILE` + `_PEDIA` | Civilopedia concept page **"Sharing a tile"** | A tile has room for one main improvement and two complementary ones. [NEWLINE][NEWLINE][BOLD]Main improvements[\BOLD] use the tile: farms, mines, towns, forts. A new one replaces the old. [NEWLINE][BOLD]Complementary improvements[\BOLD] stand beside it: mills, towers, wells, solar panels. Build one on any tile it suits, improved or not. Two fit, if they are of different families; a better one of the same family replaces the older in place. [NEWLINE][NEWLINE][BOLD]Land use.[\BOLD] Some neighbours do not get along. Solar panels need the ground itself and refuse cropland, pasture and woodland; a shelterbelt refuses wind turbines. A worker will not build a complementary improvement where it is refused. If you build a main improvement that a complementary one refuses, the complementary one is destroyed - the build's help says so in red. That is also how you clear one; pillaging takes the newest first. [NEWLINE][NEWLINE]Yields, health, culture and defence of everything on the tile add up. Sight takes the best. A resource is connected once, by whichever improvement can. An improvement that would grow into something its neighbour refuses waits. |
| `TXT_KEY_WB_STRATA_LAYER_1` / `_2` | WorldBuilder | Complementary improvement 1 / 2 |
| per new Type: `TXT_KEY_IMPROVEMENT_HZ_*`, `_PEDIA`, `TXT_KEY_BUILD_HZ_*` (23 x 3) | names as in the table; pedia first lines in `CONTENT_R10.tsv` column `pedia`; build names "Build a/an <name>" |
| changed live texts | `TXT_KEY_IMPROVEMENT_SOLAR_PANEL_PEDIA` gains one paragraph on the ladder and on what it refuses; nothing renamed |
| hints (6) | 1 A windmill no longer replaces the farm it stands in: complementary improvements share the tile. 2 Solar panels refuse cropland, pasture and woodland - and give far more than a wind turbine. 3 A Qanat or Terraces carry irrigation where a farm cannot stand. 4 A Pumpjack connects oil without removing the farm above it. 5 Hedgerows keep a tile green: solar will not be built beside them. 6 Pillaging your own tile removes its newest complementary improvement. |

**GK**: guide pages "Strata 1-6", generated from the XML like round 9's `gen_bk.py` (1 the idea and the option; 2 the
"who shares with whom" table - every complementary Type against the 16 marks; 3 energy: the solar ladder, wind,
airborne wind, rectenna; 4 field and water works; 5 sea; 6 space). Python ports owed (not DLL work):
`CvGameUtils.doPillageGold` must read `CyPlot.getPillageImprovementType()` (a Python error on every pillage of a tile
with only complementary layers until then, `ENGINE_AI_BUILD.md` section 4) and the WorldBuilder save lines for the two
places (`ENGINE_CORE2_BUILD.md` step 9).

## 10. Notes for the writers

- **GX** runs `R10\engine\core2\make_layer_merge.py` on the table + section 8's diff; edges on live Types (Sea Mill,
  Tide Mill, Tidal Harness) are sparse merge entries with the `PropertyManipulators` restated (rule 1.12).
- **GS**: `IMPROVEMENT_SOLAR_PANELS` and `BUILD_SOLAR_PANELS` as full `bForceOverwrite` entries (every live tag
  restated; changed: yields, terrain list, `bRequiresFlatlands` 0, `iPillageGold`, the upgrade edge, the three layer
  tags; build `iTime`, `iCost`). The two new rungs copy the live build's `FeatureStructs` block.
- Yields in the table are `YieldChanges` food / production / commerce; nothing uses river-side yields.
  `iAdvancedStartCost` -1 for all new Types (complementary Types cost -1 there anyway, decision 13 G10).
- Every new build: `EntityEvent ENTITY_EVENT_BUILD`, `bKill 0`, no `ObsoleteTech` (complementaries stay buildable
  so that a pillaged one can be rebuilt; the ladder's higher rung is simply preferred).
- Build time is multiplied by the build percent of the era the game started in (memory
  `c2c-megacity-engine-facts`); the numbers here are plain `iTime`.
- The validator needs four new checks: (1) a complementary's upgrade / pillage target is complementary; (2) no
  two families with the same home can legally and commonly meet - print the list of legal same-home pairs and
  compare it with section 2; (3) every refused or carried mark is one of the 16; (4) a new build removes a feature
  only where the table says so.
- AI test additions (`R10\engine\ai\strata_ai_tests.py`, mode `usage`): count per AI the tiles with Terraces,
  Hedgerows / Shelterbelt, Centre Pivot (the three that keep solar or mines off a tile for good) and the share of
  worked tiles that hold turbine + solar at the end.

## 11. What I cut, and why

From guide section 5: rooftop / canopy solar (it is solar beside a town; no Type); agrivoltaics (the user's rule
forbids solar over crops); a wind rung on the turbine's own ladder (section 4); noria (a Watermill by another name);
pumped-storage reservoir, geothermal borehole, radiator array, weather station (each came out as plain yield with a
terrain note once written down - a carrier on hills duplicates the Qanat, the others give no decision); cell and
relay masts above the Radio Tower (it is a peaks-only Type; the Broadcast Mast on hills does the job); pipeline
pumping station (became the Pumpjack: the real effect is resource access); seismic station (became the survey
station that finds resources); kelp carbon farm (the Artificial Reef is the sea's pollution sink; round 8's Kelp
Farm exists); eco-lodge and a colony berm (cut for the model limit: 32 models -> 30). Nothing was cut in quality:
every new Type has its own model or a live model that IS the thing (a mast, a turbine, a reef).

## 12. Open questions for the coordinator (my recommendation first)

1. **Two more homes, CW and CE** (compact low models west and east of the centre; one table line each in the
   plot-art generator, no engine change, unproven until a picture). YES. Without them the six CW / CE families fall
   back to CN, where Apiary + Watermill and Apiary + Qanat would be common overlaps; then cut the Apiary to the BAND
   (and let it refuse SOLAR) and accept Pumpjack / survey overlaps as rare.
2. **Engine: a complementary build must not clear a feature the PRIMARY needs** (rule 1.2; today a Windmill built on
   a Lumberjack hill removes the forest and with it the Lumberjack). Extend the decision-11-Q4 guard to the primary
   for builds of complementary Types only - that path does not exist with the option off, so parity holds. If not:
   the wind family must refuse WOODLAND and PRESERVE, which bends decision 6 ("wind refuses nothing").
3. **Solar numbers stand; measure M1 before the install and tell the user the city figure.** Prepared correction if a
   blanketed late Earth city gains more than half again in production: top rung 0/26/20 -> 0/30/26 (section 3.3).
4. **Solar Fuel Array (round 8) beside the ladder**: let it share (no SOLAR mark) - desert then has a primary worth
   building under the park (0/55/42 stacked). A refusal would be more honest physics and dead content.
5. **Lithium-Ion Batteries (107) carries no solar line** (it precedes rung 2 by one column). Accept, or give rung 1
   +0/0/1 there (0/16/18 at the end).
6. **Colony Solar Array**: keep its live numbers, run measure M4, halve its three late lines if a Luna city gains
   more than a quarter.
7. **Space collectors**: add "one collector per tile" (carry and refuse SPACE_COLLECTOR) and judge decision 16 on
   `S_AH` against the better of `S_A` / `S_H` (section 6). Forecast: they stay complementary.
8. **Watermill and Windmill become additive from columns 43 / 48** (riverside farm + 2/3/1, hill + 2/1/3). Accept:
   it is the feature the user asked for; say it in the guide page.
9. **Listening Node**: tag it complementary and give its build to the three space workers (it has no builder
   today). YES - or leave it out of the round entirely; do not tag it without the build.
10. **No rooftop solar variant in round 10**: it needs an alternate placement chosen by the neighbour, which the
    drawing code does not have (`R10\ENGINE_GFX_BUILD.md` section 4, last point). Judge solar beside a town on the E3
    pictures first.
