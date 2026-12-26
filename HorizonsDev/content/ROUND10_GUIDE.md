# Horizons, round 10 "Strata" - design (version 1, 2026-11-16)

`<mod>` = `C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos`,
`HZ` = `<mod>\HorizonsDev`, `R10` = `HZ\content\r10`. Status: DESIGN. Nothing is built, staged or installed.
Version 1 = version 0 corrected by the three Stage 1 papers (`R10\ENGINE_MAP_CORE.md`, `ENGINE_MAP_AI.md`,
`ENGINE_MAP_GFX.md`) and the rulings in `R10\DECISIONS_R10.md` 11-17. Where this guide and a later decision
disagree, the decision wins. The engine programmer works from the three papers; this guide says WHAT, they say
WHERE.

## 1. The idea

Until now a tile holds one improvement. A wind turbine drives out the wheat field it stands in; a watchtower
replaces the mine it guards. **Round 10 lets a tile carry layers: one primary improvement plus up to two
complementary ones.** Farm + Wind Turbine. Fort + Watchtower. Core Mine + Wind Turbine + Solar Park.

The user asked for it on 2026-11-16 after looking at the third-party modmod "Multiple Improvements" (Nimek,
CivFanatics, 2026-10-15). That package cannot be installed over this mod (it replaces our rebuilt engine with a
DLL of a C2C two years newer, and has no source), so the feature is **re-implemented in our own engine** as
variant `rebuilt8`, with a richer rule set than the modmod's.

The user's second request, same message: **solar panels.** "They shouldn't be able to overlap with farm tiles,
but it seems like they should give a lot more than they currently give in game. If you blanketed a tile with solar
panels, you should be able to get a lot more energy than you get from wind turbines. They should be able to stack
with mines, turbines, and vertical farms, but not traditional farms."

That one sentence needs two things the modmod does not have: **two** complementary places (mine + turbine + solar
is three improvements) and a **who-may-share-with-whom rule** (solar refuses a farm, a turbine does not).

## 2. The rules of a tile

1. A tile has ONE primary improvement (as today), a route (as today), and up to
   `MAX_COMPLEMENTARY_IMPROVEMENTS` = **2** complementary improvements.
2. An improvement is either primary or complementary, by its XML (`<bSecondaryLayer>1</bSecondaryLayer>`, the
   modmod's tag name, kept so that its XML reads the same). A complementary improvement never sits in the primary
   place and a primary one never in a complementary place.
3. Two complementary improvements on one tile must belong to different families (a family = an upgrade / pillage
   chain: Windmill and Wind Turbine are one family). An upgrade replaces the older member in place.
4. **Land use.** Every improvement may carry land-use marks (what it does to the ground) and a list of marks it
   refuses to share a tile with (`<LandUseMarks>`, `<RefusedLandUseMarks>`; sixteen fixed mark names, decision
   14). Two improvements conflict if one carries a mark the other refuses.
   - A COMPLEMENTARY build that conflicts with anything on the tile is refused.
   - A PRIMARY build that conflicts with a complementary on the tile is allowed and destroys that complementary
     (the build's help says so in red). This is the player's way to clear a tile - the game has no "remove"
     build. The AI never does it; "leave old improvements" forbids it for automated workers.
   - Marks that matter in version 1 (who carries what: `R10\LAYERS_R10.tsv`):

   | mark | carried by | refused by |
   |---|---|---|
   | `CROPLAND` | traditional farms: Farm and its camps, Orchard, Plantation, Winery, Silk Farm, round 8's open-sky fields, farmsteads, orchards and gardens, the Martian Farm | Solar |
   | `PASTURE` | Pasture, herds, reindeer camp, tundra meadow | Solar |
   | `WOODLAND` | lumber and forest improvements | Solar |
   | `PRESERVE` | nature, forest, hunting and marine preserves, the sanctuary | Solar |
   | `SOLAR` | the solar family | (nobody yet) |

   Vertical Farm, mines, quarries, wells, workshops, factories, towns, forts carry no mark that solar refuses:
   solar stacks with all of them. Wind turbines refuse nothing: they stack with farms AND with solar.
5. A complementary improvement keeps its own terrain / feature / river / tech rules. It can be built on a tile
   that has no primary improvement at all. A build that would remove a feature (forest, swamp) which an
   improvement staying on the tile needs is refused.
6. Yields, culture, defence, health and happiness of all improvements on a tile add up. Sight range and detection
   take the best of them (two towers do not see farther than the better one). A resource is connected once,
   however many of the tile's improvements could connect it.
7. Pillage takes the newest complementary improvement first and DOWNGRADES it along its usual pillage chain, exactly
   as pillage treats any improvement today (a Stone Watchtower becomes a Wooden Watchtower, a Shelterbelt becomes
   Hedgerows); only the last step removes it. Then the other complementary one, then the primary, then the road
   (decision 36, test D5).
8. All of this sits behind the game option **Map - Multiple Improvements** (`GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS`,
   last in the option list), **default ON** in this mod. With the option off every improvement behaves as in
   round 9 - exactly: `rebuilt8` with the option off must give the same game as `rebuilt7g`.
9. Saves made before `rebuilt8` still load; in such a game the option is off and nothing is migrated. (The player
   starts a new game after the mod is done: memory `new-game-after-mod`.)
10. Improvements that act as a city, give zone of control or are goody huts are always primary. Reef beacons and
    lighthouses, terraforming and planting builds are not improvements on the map at all and stay as they are.

## 3. Solar

Live today (census `R10\research\improvements_live_2026-11-16.txt`):

| | first built | with every technology | where |
|---|---|---|---|
| Solar Panels | 0 food / 3 production / 3 commerce | 0 / 5 / 8 | flat desert, barren, scrub, dunes, salt flats |
| Wind Turbine (Modern Windmill) | 0 / 7 / 6 | 0 / 9 / 9 | fourteen terrains, hills too |
| Solar Fuel Array (round 8) | 0 / 11 / 2 | 0 / 12 / 3 | desert kinds |

So a tile blanketed with panels gives about two thirds of a tile with a few turbines on it. In the real world it
is the other way round by a wide margin: per square metre of land a wind farm delivers about 2 W, a solar park in
a cloudy country 5 to 10 W and in a desert 15 to 20 W (MacKay, "Sustainable Energy - without the hot air", 2009,
chapters 4, 6 and 25) - but the wind farm leaves the land between the towers free for crops, and the solar park
does not. That trade is exactly the user's rule, so the game gets it:

- **Wind**: weaker, complementary, shares the tile with anything - also with farms.
- **Solar**: complementary, about **twice a wind turbine when first built, rising to about three
  times** through a new upgrade ladder, refuses `CROPLAND`, `PASTURE` and `WOODLAND`; needs open ground (no
  forest or jungle feature on the tile).
- Solar terrain widens from five desert kinds to every land terrain except ice and permafrost, and hills are
  allowed (it has to reach the mines). The desert is no longer its only home but stays its best one: a desert
  tile has nothing else worth doing, so that is where solar parks without a primary will stand.

The ladder (decision 17; a worker upgrades a rung in place, like Windmill to Wind Turbine):

| rung | name | technology (tree column) | first built | with every technology |
|---|---|---|---|---|
| 1 | Solar Panels (live Type, retuned) | Solar Power (95, Atomic) | 0 / 14 / 12 | 0 / 16 / 17 |
| 2 | Photovoltaic Park | Renewable Energy (108, Information) | 0 / 22 / 18 | 0 / 24 / 21 |
| 3 | Tandem-Cell Solar Park | Plastic Electronics (127, Nanotech) | 0 / 26 / 20 | 0 / 30 / 26 |

Against the wind turbine's 0 / 9 / 9 at the end: rung 1 is 2.0 turbines when both arrive (column 95), the top rung
3.5 when it arrives (column 127: 46 against 13 energy) and 3.1 with every technology (56 against 18). Rung 3 was
cut by decision 38 (before: 0 / 30 / 24 built, 0 / 34 / 30 at the end). A late Core Mine (0 / 15 / 2) under a wind turbine and a
rung-3 solar park becomes a 0 / 54 / 37 tile. That is a deliberate lift for late Earth tiles, which trail space
tiles. The first measure (M1, decision 38) found that a late city that puts a turbine and the top solar park on
every worked land tile gains roughly four fifths in production (forests and sanctuaries refuse the park).

Also in the solar family's reach, to be settled in Stage 2 with the census: the space arrays (Pepper2000's Colony
Solar Array on lunar and Martian ground, Space Solar Array, Solar Concentrator, Mercury Solar Array; round 3's
Mirror Swarm) - the natural reading of "stack with mines" is that a Colony Solar Array becomes complementary and
shares a tile with a Lunar or Martian Mine; and the round-8 Solar Fuel Array (a chemical plant fed by its own
panels: stays primary).

## 4. What becomes complementary

The table is `R10\LAYERS_R10.tsv` (version 1): 21 live Types. Windmill and Wind Turbine; Watermill and Hydro Dam;
the three watchtowers and the Radar Tower; Radio Tower; Groundwater Well; Solar Panels; Archaeological Site;
Fossil Dig Site; Sea Mill; Tidal Harness and round 8's Tide Mill (which becomes its first rung); Aquatic Anti-Air
Defence; Pepper2000's Colony Solar Array; and - pending a megacity re-measure, decision 16 - the three open-space
collectors (Space Solar Array, Solar Concentrator, Mirror Swarm). Against the modmod: the Aquatic Forcefield stays
primary (it acts as a city) and the reef beacons and lighthouses stay what they are (features that already share
the tile with fishing boats). The fort line stays primary (a fort replaces a farm).

Where each is drawn (the "home" column): the primary keeps the centre of the tile, tall things stand in the two
back corners (power north-east, lookout and signal north-west), ground covers such as solar lie as a U-shaped band
of small pieces around the front, compact models sit beside the centre.

## 5. New content ("more is more")

The engine is the heart of the round, but a new layer wants things to put in it. Version 0 list, to be cut or
grown in Stage 2; every item is a real practice under its real name:

- Land: the solar ladder (section 3); a wind ladder rung above the Wind Turbine (airborne wind / high-altitude
  kites); rooftop and canopy solar is NOT a separate item (it is what solar over a town or a vertical farm is);
  rectenna field (receives round 3's beamed power; the mesh lets sunlight through, so it DOES share with farms);
  bee yard (apiary); irrigation works (qanat, noria, centre-pivot); hedgerows and shelterbelts; shrine / wayside chapel;
  cell and relay masts above the radio tower; pumped-storage reservoir on hills; geothermal borehole; pipeline
  pumping station; weather station; seismic station; carbon-capture array (late).
- Water: offshore wind above fishing boats; floating solar on lakes; wave-energy converters; navigation buoys;
  fish haven (artificial reef); kelp carbon farm above the round-8 sea farms.
- Space (open-space and colony tiles of rounds 3 and 9): complementary collectors, radiators, relay and tug
  depots for stations and habitats. Megacity balance applies ([[orbitals-round]]): space tiles are already rich.

Each needs a build action, a button, a 3D model that reads beside another model on the same tile, texts, and a
place in the AI's reckoning. Art is the bottleneck: the count will follow what the model pipeline can do well.

## 6. The engine (variant `rebuilt8`)

Plan (APPROVED by the user 2026-11-16: "Let's start the engine work once r9 finishes"). Order of work once round
9's session has closed:

| step | what | proof before the next step |
|---|---|---|
| E0 | probe build `rebuilt8-gfxprobe`: `rebuilt7g` + proxy plots + a debug setter, no game rules (GFX paper D) | game pictures P1-P7 on seven test tiles; if proxies fail, the fall-back of GFX paper D |
| E1 | core steps 1-4 (constants and option, improvement info, plot state and save, the one mutator) | option OFF: `verify_dll.py` identical to `rebuilt7g`; new save round-trips; an older save loads |
| E2 | core steps 5-9 (rules, effects, pillage, texts, Python) + the AI paper's B.0-B.7 + its result-identical savings | the tests listed per step in core paper F and AI paper E; plot-group and counter recount validator clean after autoplay |
| E3 | drawing joined to the real state (proxies follow the slots, revealed memory per team) | pictures with real builds; fog, paging, save / load |
| E4 | separate labelled patches: sea workers' local-plot routine, the two old bugs (decisions 11 Q5, 13 G12) | each measured on its own |
| E5 | speed: worker scenario on the player's save (option off) and a fixed-seed new game (option on) against `rebuilt7g` | not slower with the option off; the cost with the option on is reported to the user |

Core size: about 1,650 lines of C++ in nine steps (core paper F), plus the AI and drawing parts. Fixed points:

- Source: our own tree `HZ\engine\c2c\Sources` (v44.BETA.8419 + rounds 1 to 8). Nothing is taken from the
  modmod's binary; its XML / Python changes (about 200 lines) are ported by hand where they fit.
- Land-use marks are a small fixed list in the DLL (bit masks: the legality test runs in the worker AI's hot
  path), read from two new improvement tags. Names of the tags and of the marks: Stage 1 proposes.
- The AI must use the layers: workers (AI and the player's automated ones) build complementary improvements over
  an existing primary without replacing it, and city tile choice sees the summed yields. The round-3 speed fix
  (the DLL answers `canBuild` itself, tied to `CvGameUtils.canBuild`) must keep holding.
- Speed: the user's games have 100+ automated workers; `rebuilt8` must not be slower per turn than `rebuilt7g`
  in the bench's worker scenario.
- Python API for the screens (hover, city screen, WorldBuilder, Civilopedia) and for our own scenario tools.

## 7. Screens

Hover text names every improvement on the tile; the worker's build buttons say what a complementary build keeps
and what it replaces; Civilopedia pages of complementary improvements say so and list what they refuse;
WorldBuilder places and removes them; the Horizons guide gets a "Layers" page.

## 8. Batches (codes G?)

`GE` engine `rebuilt8` - `GX` re-tagging of live improvements (marks, layer flags) - `GS` solar and wind ladders -
`GL` new land complementaries - `GW` water - `GO` space - `GU` screens (Python) - `GK` guide pages - art per batch.

## 9. Stages

1. **Research: DONE 2026-11-16.** `R10\ENGINE_MAP_CORE.md` (337 sites in 162 functions classified; state, save,
   rules, effects, texts, Python; patch plan), `R10\ENGINE_MAP_AI.md` (workers, automation, city tile choice,
   speed), `R10\ENGINE_MAP_GFX.md` (proxy plots, layout, probe plan).
2. **Design version 1: this file**, `R10\LAYERS_R10.tsv`, decisions 11-17. Still open in the design: the content
   list of section 5 (sized after the probe pictures show what reads well on a tile).
3. Engine (section 6, steps E0-E5): needs the game and the bench - starts when round 9's session has closed.
4. Content, art, screens; review.
5. Install and game tests; catalogue tab.

## 10. Install and removal (2026-11-17)
INSTALLED 2026-11-17 15:15 (rounds 1-9 + XB underneath; `HZ\tools\R10_TOOLS.md` section 13): DLL `rebuilt8` (= rc3,
sha1 b1a184b308ac), the eight batches GX GW GS GL GO GE GU GK, the core changes (schema, game option, generated
plot-art file, art-define overrides, Assets Python lines, three core text lines). The option "Map - Several
Improvements per Tile" is ON by default for a new game (`bDefault 1`): nothing to tick at game setup.
Remove: `python tools\integrate.py remove GX GW GS GL GO GE GU GK` (it puts the round-9 files and the DLL rebuilt7g
back). A game that used stacked improvements only loads with rebuilt8.
