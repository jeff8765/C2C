# Batch WM - map resources (round 11 "Grandeur")

Author `r11-wm`, 2026-11-28. STATUS: complete and staged; checks at the end. Everything is written by
`_work\gen_wm.py` from ONE table, `_work\wm_table.py` (the verifier imports the same table). Nothing outside
`staging\WM` was written; the game was not started. Folder was empty at the start (no earlier attempt).

## The list

14 new map resources for Earth, revealed from the late Ancient era on (4 in the Classical era), each with ONE ordinary
building that needs it inside the city radius. None exists in the game today: registry `names_existing_r11.tsv` and a
fresh dump of the live bonus table (`_work\probe\bonuses.tsv`, 149 map resources incl. TR and BR); G65 (spice) and G66
(fibre) of `content\r8\pack_topics_r8.md` are taken up by Cardamom and Sisal (G65's saffron, nutmeg, cloves and
cochineal exist as buildings keyed on the live Spices / Dye resources; kapok, raffia and coir were left out: coir is a
coconut product, kapok and raffia would have been a third and fourth Industrial fibre).

| # | resource | Type | plot F/P/C | h / hp | chain | reveal = trade (live col, era) | thread | glyph |
|---|---|---|---|---|---|---|---|---|
| 1 | Cedar | BONUS_HZ_CEDAR | 0/2/1 | - | wood | Seafaring (31, Ancient) | RO Harbor | -75 |
| 2 | Bitumen | BONUS_HZ_BITUMEN | 0/2/1 | - | tar | Lime Mortar (25, Ancient) | RY Street | -74 |
| 3 | Cardamom | BONUS_HZ_CARDAMOM | 0/0/3 | +1 happy | plant | Spice Trade (38, Classical) | RB Bazaar | -73 |
| 4 | Shea | BONUS_HZ_SHEA | 1/0/2 | +1 health | fruit | Ancient Medicine (38, Classical) | LM Mirror | -72 |
| 5 | Alfalfa | BONUS_HZ_ALFALFA | 2/1/0 | - | farm | Horse Breeding (36, Classical) | RH Saddle | -71 |
| 6 | Cowrie Shells | BONUS_HZ_COWRIE | 0/0/3 | - | sea | Currency (35, Classical) | LE Ledger / RB | -70 |
| 7 | Herring | BONUS_HZ_HERRING | 2/0/1 | +1 health | sea | Rudder (47, Medieval) | RN Net | -69 |
| 8 | Tamarind | BONUS_HZ_TAMARIND | 1/0/2 | +1 happy | fruit | Lateen Sail (46, Medieval) | RE Feast | -68 |
| 9 | Lignum Vitae | BONUS_HZ_LIGNUM_VITAE | 0/2/1 | - | wood | Physic Gardens (60, Renaissance) | RR Gear | -67 |
| 10 | Trepang | BONUS_HZ_TREPANG | 1/0/2 | +1 health | sea | Navigation (59, Renaissance) | LA Fathom / RN | -66 |
| 11 | Eider Ducks | BONUS_HZ_EIDER | 1/0/2 | +1 happy | game | Mercantilism (61, Renaissance) | LF Frost | -65 |
| 12 | Sisal | BONUS_HZ_SISAL | 0/2/1 | - | plant | Agricultural Engineering (75, Industrial) | RO Harbor / RG | -64 |
| 13 | Carnauba Palm | BONUS_HZ_CARNAUBA | 0/1/2 | - | plant | Organic Chemistry (73, Industrial) | LB Beacon | -63 |
| 14 | Monazite Sands | BONUS_HZ_MONAZITE | 0/1/2 | - | mine | Spectroscopy (74, Industrial) | LB Beacon / LQ | -62 |

Counts by reveal era: Ancient 2, Classical 4, Medieval 2, Renaissance 3, Industrial 3 (CENSUS_R11: 0 Classical
reveals today). Columns are the validator's live columns; every reveal / trade technology is at column 25 or later
(DECISIONS_R11 3). Empire-wide effects in all: +3 health, +3 happiness, each only while the city has the resource.

| building | Type | needs | technology (col, cost col) | cost | effect |
|---|---|---|---|---|---|
| Cedar Shipwrights | BUILDING_HZ_CEDAR_SHIPWRIGHTS | Cedar, coastal | Artificial Harbors (RO; plan 45, 40), fallback Ship Building | 280 | +1 production, +15 percent ship production |
| Bitumen Works | BUILDING_HZ_BITUMEN_WORKS | Bitumen | Lime Mortar (25, 25) | 153 | +2 production, +1 gold |
| Garbling House | BUILDING_HZ_GARBLING_HOUSE | Cardamom | Market Wardens (RB; plan 46, 40), fallback Spice Trade | 280 | +2 gold, +1 happiness |
| Shea Butter Press | BUILDING_HZ_SHEA_BUTTER_PRESS | Shea | Gymnasia (LM; plan 46, 40), fallback Ancient Medicine | 280 | +1 health, +2 gold |
| Alfalfa Hay Barns | BUILDING_HZ_ALFALFA_HAY_BARNS | Alfalfa | Horse Breeding (36, 34) | 225 | +1 production, +10 percent mounted unit production |
| Cowrie Exchange | BUILDING_HZ_COWRIE_EXCHANGE | Cowrie Shells | Currency (35, 33) | 216 | +2 gold, +5 percent gold |
| Herring Smokehouse | BUILDING_HZ_HERRING_SMOKEHOUSE | Herring, coastal | Herring Fishery (RN; plan 58, 49), fallback Rudder | 380 | +1 health, +2 gold |
| Tamarind Confectioners | BUILDING_HZ_TAMARIND_CONFECTIONERS | Tamarind | Carnival Season (RE; plan 57, 49), fallback Sugar Refining | 380 | +1 happiness, +2 gold, +1 culture |
| Lignum Vitae Turnery | BUILDING_HZ_LIGNUM_VITAE_TURNERY | Lignum Vitae | Pendulum Clock (62, 55) | 475 | +1 production, +5 percent production |
| Trepang Curing House | BUILDING_HZ_TREPANG_CURING_HOUSE | Trepang, coastal | Navigation (59, 53) | 440 | +1 production, +3 gold |
| Eiderdown Quilters | BUILDING_HZ_EIDERDOWN_QUILTERS | Eider Ducks | Mercantilism (61, 54) | 455 | +1 happiness, +2 gold |
| Sisal Decorticating Mill | BUILDING_HZ_SISAL_DECORTICATING_MILL | Sisal | Agricultural Engineering (75, 66) | 740 | +2 production, +1 gold, provides Rope |
| Carnauba Wax Works | BUILDING_HZ_CARNAUBA_WAX_WORKS | Carnauba Palm | Organic Chemistry (73, 64) | 680 | +3 gold, provides Wax |
| Gas Mantle Works | BUILDING_HZ_GAS_MANTLE_WORKS | Monazite Sands | Incandescent Lighting (77, 68) | 800 | +1 happiness, +1 gold, +2 research, provides Rare Earth Minerals |

All Earth only (`MAPCATEGORY_EARTH`), cost ratings 1/1/1/1, `iHurryCostModifier` 100, `iAsset` 4, `iConquestProb` 75
(the RN shape). Gate: `RawVicinityBonus` = the resource on a plot of the city radius owned by the player (continuous:
the building switches off when the resource is gone - PRIMER 4.1; it does NOT depend on the improvement hookup). No
building gives food (THREAD_NOTES 9). Prices: the house table (`hz_refs_r11_installed.json` cost_base) at the
technology's cost column, read at every generator run. Thread technologies with a live fallback: the generator takes
the thread technology when `TECH_PLAN_R11.tsv` holds it (all five are `final` in the plan today), else the fallback
(prints `FALLBACK:`). No building's technology comes before its resource's reveal (verifier V6).

## Decisions and how the recipe was applied

* Class `BONUSCLASS_MISC` on land, `BONUSCLASS_SEAFOOD` at sea, `iPlacementOrder` 9, `iConstAppearance` 100, rands 25 x 4,
  no `bNormalize`, no `bArea`, `MapCategoryTypes` EARTH (ENGINE_FACTS_R7_BONUS T1, T3, 1.6). Climate by terrain / feature
  on land (no `iMaxLatitude` on land, T2; `iMinLatitude` only on Cedar 4, Alfalfa 3, Eider 8 - harmless on other
  scripts); latitude only at sea (Cowrie and Trepang <= 3, Herring 7-11, Sol units). Sea resources list all three coast
  variants (T8); Herring also SEA / SEA_POLAR / SEA_TROPICAL (open shelf water; at generation time only COAST exists).
* Plot yields sum to 3, health / happiness at most 1 and never both (BONUS_NOTES, PRIMER 4.10).
* Art defines (`Horizons_WM_CIV4ArtDefines_Bonus.xml`): each resource has its OWN define `ART_DEF_BONUS_HZ_<KEY>`
  (T4) whose model tags (NIF, KFM, SHADERNIF, fScale, fInterfaceScale) are copied by the generator from a LIVE donor
  define (no new 3D model; the KFM is present exactly when the donor has one), button = own painted icon
  `Art/Interface/Buttons/Horizons/hz_bonus_<key>.dds`, glyph = own cell. Donors and why they read right:

| resource | donor define | why |
|---|---|---|
| Cedar | ART_DEF_BONUS_PRIME_TIMBER | a stand of tall timber trees |
| Bitumen | ART_DEF_BONUS_OIL | the live oil resource is a dark seep pool on the ground |
| Cardamom | ART_DEF_BONUS_SPICES | low leafy spice shrubs; cardamom is a shade herb of that look |
| Shea | ART_DEF_BONUS_PISTACHIO | one spreading nut tree |
| Alfalfa | ART_DEF_BONUS_FLAX | a low green field crop |
| Cowrie Shells | ART_DEF_BONUS_MUREX | shells with a wave decal |
| Herring | ART_DEF_BONUS_FISH | a moving silver shoal (animated) |
| Tamarind | ART_DEF_BONUS_FIG | a broad leafy fruit tree |
| Lignum Vitae | ART_DEF_BONUS_HZ_CORK_OAK | a gnarled low hardwood tree (round 7's installed model) |
| Trepang | ART_DEF_BONUS_CLAM | small creatures on a shallow sea floor |
| Eider Ducks | ART_DEF_BONUS_POULTRY | a cluster of nesting birds |
| Sisal | ART_DEF_BONUS_PRICKLY_PEAR | a fleshy, spiky dry-country plant, the nearest to an agave rosette |
| Carnauba Palm | ART_DEF_BONUS_COCONUT | a tall palm |
| Monazite Sands | ART_DEF_BONUS_TITANIUM_ORE | dark mineral workings; titanium ore (ilmenite) is dug from the same beach sands |

* **Reviewer (r11-rev-m1): glyphs moved to -68 ... -55 (row 14 columns 7-20) - cells -75 ... -69 hold live glyphs in
  the original font textures (validate_r11 R11-FONT). The rest of this paragraph describes the old cells.**
* Glyphs: `FontButtonIndex` -75 ... -62 = font symbol row 14, columns 0-13 (PRIMER 4.10 free range; no other live or
  staged bonus art define uses them - verifier V2). `glyphs_WM.tsv` lists cell, row, column and a fallback live index
  for each (to be used only if row 14 does not show). **Request:** the 14 glyph pictures (20 px and 16 px) are rows
  `hz_glyph_<key>` of `art_WM.tsv`; the font patch of `GameFont.tga` / `GameFont_75.tga` row 14 is the coordinator's /
  art lead's step (as rounds 7 and 9). Negative-index glyphs at the small size were never seen drawn (PRIMER 8.2).
* Improvement hookup (`zDepend_Horizons_WM_CIV4ImprovementInfos.xml`, 26 merge entries): every stage of each chain
  gets an entry with only `Type`, `BonusTypeStructs` for the new resources (`bBonusMakesValid` 1, `bBonusTrade` 1,
  yields; no `iDiscoverRand` / `iDepletionRand`) and - for the 10 improvements whose core entry has one (plantation,
  farm, mine, shaft mine, modern mine, core mine, lumbermill, treefarm, hybrid forest, hydrocarbon well) - the core
  `PropertyManipulators` block copied byte for byte by the generator (T5). Checked: every module that merges these
  improvements (TR, GX) restates the same core block, so the core block is the live one (`_work\probe\pm_scan.py`);
  round 10's layer tags survive a later sparse merge (content\r10\ENGINE_CORE2_BUILD.md 183-188). Chains (live
  upgrade links, `_work\probe\improvements.tsv`): wood = WOOD_GATHERER > LUMBERJACK > LUMBERMILL > TREEFARM >
  HYBRID_FOREST (prime timber's); tar = TAR_GATHERER > HYDROCARBON_WELL (oil's); plant = PLANT_GATHERING_CAMP >
  PLANT_PICKING_CAMP > PLANTATION > VERTICAL_FARM; fruit = FRUIT_GATHERING_CAMP > FRUIT_PICKING_CAMP > ORCHARD >
  VERTICAL_FARM; farm = SEED_CAMP > FARM > VERTICAL_FARM; game = SCAVENGING_CAMP > HUNTING_CAMP > HUNTING_PRESERVE >
  WILDLIFE_SANCTUARY (parrots'); mine = STONE_TOOLS_WORKSHOP > MINE > SHAFT_MINE > MODERN_MINE > CORE_MINE; sea =
  FISHING_BOATS. Stage yields stay below the live neighbours of each chain (prime timber 0/1/1 ... 0/9/1; spices
  0/0/1 ... 1/0/6; corn 1 ... 3/2/2; parrots 0/0/1 ... 0/0/5; lapis 0/0/1 ... 0/0/7).
* Providers: Sisal mill -> BONUS_ROPE, Carnauba works -> BONUS_WAX, Gas mantle works -> BONUS_RARE_EARTH_MINERALS (the
  live provider pattern, BONUS_NOTES; monazite WAS the world's rare-earth source until the 1960s).

## Balance: three live neighbours per resource (plot F/P/C, health / happiness; reveal era)

No live map resource is revealed in the Classical era (CENSUS_R11), so the Classical ones are compared with the
nearest eras and with resources of the same kind.

| resource | neighbours |
|---|---|
| Cedar 0/2/1 | Mica 0/2/1 (Ancient), Sulphur 0/2/1 (Ancient), Lead Ore 0/2/1 -2 health (Ancient) |
| Bitumen 0/2/1 | Sulphur 0/2/1 (Ancient), Mica 0/2/1 (Ancient), Oil 0/3 (Renaissance seep) |
| Cardamom 0/0/3 +1 happy | Spices 0/0/3 +1 happy (trade at Spice Trade), Opals 0/0/3 +1 happy (Ancient), Diamond 0/0/3 +1 happy (Ancient) |
| Shea 1/0/2 +1 health | Lemons 1/0/2 +1 health, Fig 1/1/1 +1 health, Ginseng 0/0/3 +1 health (TR) |
| Alfalfa 2/1/0 | Apple 2/1 +1 health, Coconut 2/1 +1 health, Deer 2/1 +1 health (alfalfa has no health: it is fodder) |
| Cowrie Shells 0/0/3 | Pearls 0/0/3 +1 happy, Red Coral 0/0/3 +1 happy (TR), Murex 0/0/2 +1 happy (cowries carry no happiness) |
| Herring 2/0/1 +1 health | Clam 2/0/1 +1 health, Oysters 2/0/1 +1 health (TR), Sturgeon 2/0/1 +1 health (TR) |
| Tamarind 1/0/2 +1 happy | Cocoa 1/0/2 +1 happy, Vanilla 1/0/2 +1 happy, Tea 1/0/2 +1 happy |
| Lignum Vitae 0/2/1 | Natural Gas 0/2/1 (Renaissance), Manganese 0/1/2 (Renaissance), Fossil Beds 0/1/2 (Renaissance) |
| Trepang 1/0/2 +1 health | Lobster 1/0/2 +1 health, Oysters 2/0/1 +1 health, Pearls 0/0/3 +1 happy |
| Eider Ducks 1/0/2 +1 happy | Geode 0/0/2 +1 happy (Renaissance), Parrots 0/0/3 +1 happy, Beavers 1/0/2 |
| Sisal 0/2/1 | Bauxite 0/2/1 (Industrial), Hemp 0/2/1, Cotton 0/1/2 |
| Carnauba Palm 0/1/2 | Bauxite 0/2/1 (Industrial), Manganese 0/1/2 (Renaissance), Fossil Beds 0/1/2 (Renaissance) |
| Monazite Sands 0/1/2 | Bauxite 0/2/1 (Industrial), Uranium 0/1/1 (Atomic), Manganese 0/1/2 (Renaissance) |

Buildings against live resource buildings of their era (`content\r3\showb.py`): TR's Opal Cutters (216, +3 gold +2
percent gold), Oyster Beds (192, +2 food +1 gold), Camphor Still (332, +3 gold), Mica Splitting Works (770, +5 percent
production +2 gold), Shipwright (132, +1 production +1 gold); the mounted modifier has live precedents at 20 percent on
wonders (Stables of Kikkuli, Way of the Centaur) - 10 on an ordinary building. Same size.

## Simulated copies on a new map (`_work\sim\run_sim.py`; the round-7 port of the DLL placement on emulated C2C_Sol)

The probe's live table predates round 7, so TR's 17 are appended first (their real index order), then WM's 14;
"base" = the same seeds with TR only. **Copies of every live and TR resource unchanged on every seed** (Standard 8
seeds, Giant 4 seeds). Min / median / max copies, Standard (size 3, 1,485 Earth land plots) | Giant (size 6, 2,930):

| resource | Standard | Giant | iTilesPer | eligible plots Giant |
|---|---|---|---|---|
| Cedar | 3/3/4 | 5/5.5/6 | 25 | 206 |
| Bitumen | 3/4/5 | 2/2.5/3 | 40 | 99 |
| Cardamom | 0/2/5 | 2/5/7 | 18 | 165 |
| Shea | 2/3/4 | 5/5/5 | 20 | 131 |
| Alfalfa | 2/3/3 | 4/4/5 | 190 | 991 |
| Cowrie Shells | 2/3/3 | 2/3/3 | 110 | 326 |
| Herring | 3/3/3 | 3/3/4 | 110 | 373 |
| Tamarind | 1/2.5/3 | 2/2.5/3 | 10 | 30 |
| Lignum Vitae | 0/2/4 | 2/3/5 | 14 | 134 |
| Trepang | 2/3/3 | 2/3/3 | 110 | 326 |
| Eider Ducks | 2/2/3 | 3/3.5/5 | 20 | 85 |
| Sisal | 2/2/3 | 3/3/4 | 35 | 121 |
| Carnauba Palm | 1/3/3 | 4/4.5/5 | 9 | 52 |
| Monazite Sands | 2/3/4 | 5/5/5 | 50 | 355 |

Cardamom and Lignum Vitae (jungle) vary most: the jungle belt differs from map to map; one Standard seed had no free
jungle for each. Per-area spread: `_work\sim\sim_*_check.txt` (copies spread over 1-3 land areas per resource).

## The running game: how LG places the resources (`prospect_WM.tsv`; batch LG writes the Python)

The player's game (C2C_Sol, Giant 164 x 164, Snail, More Resources ON, turn 1500; `research\SAVE_FRONTIER.md`) was
mapped before round 11: the map generator never sees WM's resources, and the engine's own trickle
(`CvPlot::doBonusDiscovery`, ENGINE_FACTS_R7_BONUS 1.7) adds a copy only now and then on worked plots once the owner
knows the reveal technology. So batch LG must place them, as round 7's Prospectors (`HzTapestry.py`) and round 9's
survey (`HzFirmament.py`) did. Why neither existing question does it: round 7's set is every `BONUS_HZ_` map resource
(17 + 14 + 14 = 45 after install) and asks only while two thirds have no copy - in the player's game (begun with rounds
7 and 9 installed) only WM's 14 are missing, so it never asks; round 9's survey has an explicit list (BR's 14). **LG
needs its own one-time question with WM's explicit list** (the 14 Types of `prospect_WM.tsv`, in that order = the engine
order: all placement order 9, index order of the file).

1. **The question** (as round 9's form, `staging\BR\prospectors_BR.md` 2): a trigger (`bGlobal` 1, `bRecurring` 0,
   `iWeight` -1, `iPercentGamesActive` 100), choice 1 "send surveyors", choice 2 "not now" (the question does not come
   again). Gate: human player (or the test switch), not WorldBuilder, at least two thirds of WM's 14 have
   `CyMap().getNumBonuses(i) == 0`, at least one missing resource has ground (one scan per turn, cached). Never in a
   turn in which round 7's or round 9's own question is pending (their gates hold): one popup per turn at most.
   Recommended text: "Surveyors and traders bring word of riches no one has marked on our maps: groves, seeps, shoals
   and sands. Shall we send them out?" Help line: "N kinds of resource will be placed on the map; each stays hidden
   until its revealing technology is known." A new map never asks (the generator placed them).
2. **Where (choice 1)**: one scan with round 7's `_scanFor` on WM's list: candidates = plots where
   `pPlot.canHaveBonus(iBonus, False)` holds (terrain / feature rule, relief, coast, area size, latitude, map category -
   the rule of `prospect_WM.tsv` column `plot_rule`). **Never** a city plot, a plot that has any resource, or a plot
   with ANY improvement (any owner - unlike round 7, which used improved plots when free ones ran out: the player's
   farms and mines are never placed under), never a feature with `bNoBonus` (natural wonders: canHaveBonus refuses).
   If a resource has no plot inside its latitude limits, scan once more without them (round 7's rule; the limits are
   written for the Sol scale).
3. **How many**: `target` = the engine count (`HzTapestry._target`: `getRandAppearance()` + eligible * 1000 /
   (iTilesPer * (6 + 7)), times 1.25 for More Resources, / 100, at least 1) - eligible = the scan's canHaveBonus count,
   improved plots included, as the map generator counts them - minus the copies that already stand. Estimate for the
   player's map from the Giant simulation (column `target_player_map`): Cedar 9-10, Bitumen 3-4, Cardamom 10-11, Shea
   7-8, Alfalfa 6-7, Cowrie 4-5, Herring 4-5, Tamarind 4-5, Lignum Vitae 10-11, Trepang 4-5, Eider 5-6, Sisal 4-5,
   Carnauba 6-8, Monazite 8-9 (about 90 wanted; spacing and the "no improvement" rule will leave fewer, as on a new
   map - the simulated new Giant map places 45-55 in all). Leftovers are dropped.
   **Reviewer (r11-rev-m1):** those estimates used the simulation's STATIC eligible count; `canHaveBonus` refuses a
   plot that holds any resource (CvPlot.cpp 2780), so the scan on a finished map counts far fewer plots. The column
   now derives the estimate from the simulated engine count: Cedar 6-8, Bitumen 3-4, Cardamom 7-8, Shea 6-7, Alfalfa
   5-6, Cowrie 3-4, Herring 3-4, Tamarind 3-4, Lignum Vitae 8-9, Trepang 3-4, Eider 4-5, Sisal 3-4, Carnauba 5-6,
   Monazite 6-7 (about 70 wanted). LG's runtime formula is unchanged and correct.
4. **Spacing and spread**: own range `(iUniqueRange + 6) // 2` = 5 on land, 4 at sea (More Resources halves it), same
   area only (`HzTapestry._block`); no class range (MISC / SEAFOOD = 0); no clusters (no group range). **Per
   continent**: first ONE copy on each land area (sea resources: water body) of at least 100 plots that has ground for
   the resource, the area with the most ground first, until the target is used; then the rest uniformly at random over
   all candidates (round 7's `_placeBonus`). This keeps a resource from landing on one continent only when the target
   is small (the simulated new maps put each resource on 1-3 areas).
5. **First-copy guarantee for the human player, where honest** (as round 9's guarantee, but for the human's land and
   at the reveal moment): on the first turn on which the human player's team knows the resource's `TechReveal`, if no
   copy of it stands on a plot owned by the human inside the work radius of one of his cities
   (`city.getCityIndexPlot(i)` for `i < city.getNumCityPlots()`), and such a plot exists that passes rule 2 (for a sea
   resource: a water plot of a coastal city's radius), place ONE extra copy there: unworked plots first, then worked
   ones; inside each group plots without a feature first; random among equals (`getSorenRandNum`). The own range is
   not applied to this one copy (the engine's own `doBonusDiscovery` places without it), but it may not touch another
   copy of the same resource. If the human's land has no such ground, nothing is placed (honest: no forest on the
   steppe). Once per resource per game (needs one saved bit per resource - a non-recurring trigger per resource, which
   the engine records as fired, or LG's own storage); one interface message per placement ("Surveyors report <name>
   near <city>", pointing at the plot), no popup, so a late game that learns several reveal technologies at once gets
   a few messages, never a wall of popups. In the player's game the human knows none of the 14 reveal technologies
   today (cut-off column 24; the earliest is Lime Mortar, column 25).
6. **Report** (round 7's `_reportProspect`): one summary line after choice 1; per resource a line only if the human's
   team already knows its reveal technology (none today).
7. **Interplay**: in a game where round 7's Prospectors have NOT been asked (older than round 7), their set (the
   `BONUS_HZ_` prefix) now includes WM's 14 and would place them under improvements too. Recommended: LG excludes WM's
   Types from `HzTapestry._newMapBonuses()` (a PATCH_PAYLOAD, as round 9 patched round 7), so WM's resources come only
   through WM's own rules; alternative: as BR's binding, apply rule 2's "no improvement" and rule 5 inside round 7's
   placement for WM's Types. The player's current game is not affected either way.
8. **What follows**: the resources stay hidden until their reveal technology; plot yields, improvement validity and
   the buildings' `RawVicinityBonus` work from then on. A building can be built from the city's next turn after a
   placement (the vicinity cache, BR spec 4). The engine's trickle continues to add copies on worked plots.

Tests for the bench owner (ENGINE_FACTS_R7_BONUS (d)): G1 load (no box, `xml.log` clean, `getChar()` of the new
bonuses), G2 glyphs in row 14 at both font sizes, G3 new Sol maps (counts inside the table above, none off Earth),
G4 pictures of the donor models on our plots, G5 merges (`isImprovementBonusTrade`, the farm / mine / plantation /
lumbermill pollution unchanged, a plantation on Cardamom upgrades), G6 a `RawVicinityBonus` building switches off the
turn after `setBonusType(-1)`, G7 the player's save with LG's question.

## Checks (last runs)

* `python tools\names_r11.py --batch WM`: **batch WM: 0 clash(es)**.
* `python tools\validate_r11.py staging\WM`: **ERRORS: 76** - all 76 are ONE tool gap: `hz_validate.check_bonus` judges
  every bonus as a manufactured one ("<iConstAppearance> is a map-placement tag; manufactured bonuses must not have
  any", 5-6 per resource). Round 9 exempted batch BR in `validate_r9.Report9._keep`; `validate_r11.Report11._keep`
  lacks the same for WM. Suggested line for the tools engineer: return None when the file's batch is in the "map"
  group of BATCHES_R11.tsv (WM), the entry starts with `BONUS_` and the message ends "manufactured bonuses must not
  have any". Everything else is clean: part B (layers) ERRORS 0, part C ERRORS 0; R11-CUT exemptions X5 for the 26
  merge entries (they only link new Types); the 7 C2 warnings of part B concern other batches' improvements.
* `python _work\verify_wm.py`: **WM VERIFY: ERRORS 0, WARNINGS 0** (V1-V9 in its header).

## Sources

Fact checks by direct page fetch on 2026-11-28 (`_work\factcheck_raw.md`, `_work\factcheck_raw2.md`; summary and what
was corrected: `_work\factcheck_WM.md`). Resource texts:
* Cedar: Wikipedia "Cedrus libani" (range, 1,300-3,000 m), "Khufu ship" (mainly Lebanon cedar, c. 2500 BC); Byblos
  trade, Gilgamesh / Humbaba, 1 Kings 5 (Hiram and Solomon): standard references.
* Bitumen: Wikipedia "Bitumen" (mortar, waterproofing, Palus Asphaltites, Mohenjo-daro Great Bath, Herodotus on
  Babylon's walls), "Hit, Iraq" (Is; bitumen wells used for Babylon), "Pitch Lake" (Raleigh 1595); Genesis 11:3.
* Cardamom: Wikipedia "Cardamom" (third most expensive spice, producers 2022, Oscar Majus Kloeffer before WWI).
* Shea: Wikipedia "Vitellaria" (Senegal to Sudan / South Sudan, first fruit at 10-15 years), "Shea butter" (Saouga,
  14th century; uses), "Vitellaria paradoxa" (parkii after Mungo Park).
* Alfalfa: Wikipedia "Alfalfa" (Pliny, c. 490 BC, Median grass, Spanish from Arabic), "Ferghana horse" (lucerne seed
  brought back to China after the Han expedition).
* Cowrie Shells: Wikipedia "Monetaria moneta", "Shell money" (Maldives main source, China, West Africa, 30 billion to
  the Bight of Benin 1500-1875, the shell radical), "History of the Maldives" (cowries for rice).
* Herring: Wikipedia "Atlantic herring", "Scania Market" (cornerstone of the Hanseatic League's wealth), "Herring buss"
  (gibbing, salting, barrelling at sea; Dutch Golden Age).
* Tamarind: Wikipedia "Tamarind" (tropical Africa, tamr hindi, 16th-century introduction to Mexico, candies, timber).
* Lignum Vitae: Wikipedia "Lignum vitae" (densest traded wood, sheaves, mallets, lawn bowls, bearings, CITES II),
  "Guaiacum" (syphilis), "Ulrich von Hutten" (1519).
* Trepang: Wikipedia "Makassan contact with Australia" (from about 1720, Flinders 1803, licences stopped 1906, last
  1907, boiled / dried / smoked, Yolngu).
* Eider Ducks: Wikipedia "Common eider" (down taken after the ducklings leave), "Vega Archipelago" (2004, eider houses).
* Sisal: Wikipedia "Sisal" (southern Mexico, port of Sisal, Brazil first, Tanzania second, twine and rope),
  "Agave sisalana" (Hindorf, from Florida to Africa).
* Carnauba Palm: Wikipedia "Carnauba wax" (among the hardest natural waxes, polishes, sweets), "Copernicia prunifera"
  (states, "tree of life", candles).
* Monazite Sands: Wikipedia "Monazite" (rare earths and thorium, placer sands, Welsbach and Brazil in the 1880s, Indian
  and Brazilian dominance before WWII, bastnasite in the 1960s, radioactivity).
Building texts:
* Cedar Shipwrights: Wikipedia "Sneferu" (Palermo Stone: 40 ships with timber; boats of cedar), "Khufu ship"; Ezekiel
  27:5.
* Bitumen Works: as Bitumen; Genesis 11:3.
* Garbling House: Wiktionary "garble" (Medieval Latin garbellare from Arabic gharbala, to sift; the obsolete sense of
  sifting spices); Wikipedia "Worshipful Company of Grocers" (purity of spices).
* Shea Butter Press: Wikipedia "Shea butter" (extraction; women selling shea butter in Ghana); the traditional process
  (drying, cracking, roasting, pounding, kneading, boiling) - general literature, flagged for the reviewer.
* Alfalfa Hay Barns: Wikipedia "Ferghana horse", "Alfalfa".
* Cowrie Exchange: Wikipedia "Shell money" (no dated claims in the text).
* Herring Smokehouse: Wikipedia "Kipper" (Thomas Nashe 1599 on the discovery near Yarmouth; John Woodger of Seahouses,
  1843 legend), "Great Yarmouth" (herring, smokeries).
* Tamarind Confectioners: Wikipedia "Tamarind" (Mexican candies, 16th-century introduction).
* Lignum Vitae Turnery: Wikipedia "Lignum vitae" (Harrison, self-lubricating), "Portsmouth Block Mills" (machines from
  January 1803, Brunel, Maudslay, sheaves of lignum vitae).
* Trepang Curing House: Wikipedia "Makassan contact with Australia".
* Eiderdown Quilters: Wikipedia "Common eider", "Vega Archipelago" (cleaning process: general).
* Sisal Decorticating Mill: Wikipedia "Sisal" (decortication, twine, rope).
* Carnauba Wax Works: Wikipedia "Carnauba wax", "Copernicia prunifera" (candles).
* Gas Mantle Works: Wikipedia "Gas mantle" (Welsbach, 1891, 99 percent thoria / 1 percent ceria, sold from 1892,
  street lighting into the early 1900s), "Monazite".

## Open / for the coordinator

1. The validator gap above (76 errors of one kind) - a tools change, not a content one.
2. Font row 14 cells -75 ... -62 must be painted into both core font textures (art lead / install engineer; T9).
3. LG's Python per the section above; decision for the coordinator: a question (rounds 7 / 9 form, recommended) or a
   silent placement; and point 7 (exclude WM's Types from round 7's set).
4. Five buildings sit on round-11 thread technologies (all `final` in the plan); if the plan drops one, the generator
   falls back to the live technology by itself.

## For other batches

* RN: Herring is a natural input of the Herring Packing House (`PrereqBonuses` could list `BONUS_HZ_HERRING`, and
  Trepang / Cowrie Shells the seafood lists) - RN's call; WM changes no other batch's building.
* JC (corporations): a "great company" built on WM goods would be honest history - a herring company, a spice company
  (cardamom), a sisal company - using WM's resources as inputs (two corporations sharing a resource exclude each other).
* WN (improvements): an eider-house (Vega) or a sisal decorticating yard as a complementary improvement on WM's plots.
* Ideas left out (could be a later batch): kapok, raffia (G66), nutmeg / cloves as map resources (G65; they exist as
  buildings on live Spices), alum, cryolite, carnauba's cousin babassu.
