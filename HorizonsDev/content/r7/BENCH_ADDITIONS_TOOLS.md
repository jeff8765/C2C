# Round 7 - additions to the bench list from the validator / re-home tools (2026-11-14)

For `BENCH_BRIEF_R7.md`, Stage 2, step 3 ("Re-homes"). Everything here is about the 121 rows of
`content\r7\rehome_accepted.tsv`; what each row became is in the ledger `staging\TX\_work\rehome_applied.tsv`
(`type kind old_tech new_tech mode file restated verdict`) once `assemble.py` has run `rehome_apply.py apply`.

What the tools have already settled by reading the engine source and the XML (no game needed): which tags a merge
entry would lose and that the entries restate them, that no dependant waits a column or more longer than today, that
the merge files hold exactly the accepted rows (`tools\R7_TOOLS.md`, "Sparse merge entries" and "Re-home tools").
What only the game can show is below. Every scripted check prints `R7 OK` / `R7 FAIL` as usual.

## RH1 - every row arrived (script, no pictures)

For each row compare the game's value with `new_tech`:

| kind | game value (Python, exposed in `engine\c2c\Sources`) |
|---|---|
| building | `gc.getBuildingInfo(i).getPrereqAndTech()` (CyInfoInterface1.cpp 360) |
| unit | `gc.getUnitInfo(i).getPrereqAndTech()` (CyInfoInterface1.cpp 224) |
| bonus-reveal | `gc.getBonusInfo(i).getTechReveal()` (CyInfoInterface2.cpp 201) |
| bonus-trade | `gc.getBonusInfo(i).getTechCityTrade()` (CyInfoInterface2.cpp 202) |

121 rows, 121 `R7 OK`. A row that still shows `old_tech` means its merge entry was not read (file name, load order)
or, for a Type of the pack, that the marked line did not reach `final\`.

## RH2 - nothing else of a merged entry changed (script)

95 rows are merge entries on Types of the mod itself (82 buildings, 3 units, 5 bonuses with 10 rows). By the source a
sparse entry keeps every other tag, and the few it would lose are restated. Check the ones Python can read:

* the 8 buildings whose great-person type is restated - `getGreatPeopleUnitType()` (CyInfoInterface1.cpp 408) must be
  the unit the core XML names, not -1: El Camino de Santiago (UNIT_PROPHET), Rock n Roll (UNIT_ARTIST), Red Cross
  (UNIT_DOCTOR), Central Bank (UNIT_MERCHANT), Plato's Academy, CERN Accelerator, Pleistocene Park and Svalbard
  Global Seed Vault (UNIT_SCIENTIST). A -1 here is exactly the loss the restating prevents;
* for a sample of ten merged buildings (take the six that restate `iDCMAirbombMission`: Supermarket, Opera House,
  Skyscraper, Fertilizer Plant, Factory (Rubber), Smelter (Aluminum), and four others): cost, button, obsolete
  technology, required buildings and the yield / commerce / happiness numbers of the city screen equal the round-6
  values (dump the same fields from a round-6 stage or read them from the core XML);
* the 5 bonuses: `getBonusClassType()`, `getArtDefineTag()`, `getHealth()`, `getHappiness()`, `getYieldChange(0..2)`,
  `getPlacementOrder()`, `isMapBonus()` as in the core XML; for bauxite ore also `isTerrain()` of
  TERRAIN_LUNAR_HIGHLAND and TERRAIN_LUNAR_DOME still true (Pepper2000's own merge entry on the same bonus must
  survive ours) and its glyph in the resource bar.

Not readable from Python, so by sight only (RH3) or not at all: a unit's formation type and a building's
`iDCMAirbombMission` (no getter is exposed).

## RH3 - ONE LOOK at one re-homed core unit: formation and buttons (picture, if the session allows)

Three core units are moved by merge entries: `UNIT_OUTRIGGER`, `UNIT_CARRACK_MERCHANT` (core, formation
FORMATION_TYPE_MACHINE) and `UNIT_CAPTURED_COMET` (Pepper2000, FORMATION_TYPE_DEFAULT). The unit reader loses
`FormationType` in a merge unless the entry restates it as `FORMATION_TYPE_DEFAULT`, which makes the engine take over
the live value (CvUnitInfo.cpp 4362, 5854). The pack's own 32 unit merge entries of rounds 2-6 (great-people names,
the builds of the space workers) restate it the same way and have run in the game; new here is that the entry also
sets `PrereqTech`, and that two of the units are ships with the MACHINE formation. This look confirms it:

1. place an Outrigger (or a Carrack Merchant) beside a ship that was NOT re-homed (a Galley or a Caravel) on open
   water, default zoom and close: the re-homed ship sits and turns in its plot like its neighbour - one hull, centred,
   not a row or a wedge of hulls, not sunk or offset;
2. the same unit in a city's build list at its NEW technology (and absent one technology earlier): button picture
   present, the hover text names the new technology; its pedia page shows the new technology under "Requires";
3. move it one plot and let it fight once (animation plays, no pink or missing model, `resmgr.log` names no failed load).

One picture of step 1 is enough for the player's record; `PythonErr.log` empty after step 2.
The four units of the pack itself (Dhow, Touring Band, the two worldships) are edited in their own XML and need no
look for the merge's sake.

## RH4 - the bonus rows in play (script)

The Forge thread moved bauxite ore, aluminum ingots, aluminum wares (to Aluminum Smelting, column 72 -> 65),
vulcanized rubber (to Vulcanization, same column) and claytronic atoms (to Programmable Matter). The engine asks
`TechCityTrade` whenever a city "has" a bonus (CvCity.cpp 13160-13169) and `TechReveal` whenever a plot shows a map
resource (CvPlot.cpp 7136-7146). So, for a player who owns `TECH_HZ_ALUMINUM_SMELTING` and its prerequisites but NOT
`TECH_INDUSTRIALISM`:

* a bauxite plot answers `plot.getBonusType(team)` = bauxite (CvPythonPlotLoader.cpp 102), and -1 for a player
  without the new technology;
* a city with a connected mine on it: `city.hasBonus(BONUS_BAUXITE_ORE)` (CvPythonCityLoader.cpp 309); then Mine
  (Bauxite) -> Smelter (Aluminum) -> the city has aluminum ingots -> Smith (Aluminum) -> aluminum wares: each
  `city.canConstruct(b, False, False, False)` in turn, each bonus counted;
* the same chain is closed for a player who has Industrialism but not Aluminum Smelting (the old technology no longer
  opens it - that is the intended move, not a fault).

## RH5 - the rows that were RISKY alone (script)

Two rows strand a dependant when judged alone and nothing when judged with the rest of the table, because the
dependant moves to the same technology: Svalbard Global Seed Vault with `BUILDING_HZ_LEGACY_CONSERVATION` (both at
Conservation Biology), the Worldship Yard with the two worldships (all at Generation Ships). With that one
technology and the other requirements: all `canConstruct` / `canTrain`; without it: none.
Two units wait half a column more than today, by design: Food Caravan and Supply Caravan need the Caravan Post,
which now arrives with Caravan Trade in the inserted column right after their own technology. Not a fault; just
confirm they cannot be trained before the Caravan Post exists and can afterwards.

## RH6 - an old save (on a COPY of the player's save, with step 7 of the brief)

35 buildings and 3 units now need a LATER technology than before (`python tools\rehome_apply.py check` lists them as
SAFE-LATER or RISKY), and the owner of an old save may not have it until "The Old Books" grants it. By the source
`CvCity::checkBuildings` (CvCity.cpp 20430-20570) never asks for a building's technology, so copies that already
stand should stay and stay active - UNVERIFIED in the game, this is its test. Count, before the first end of turn
and ten turns later, the cities of the human that have each re-homed building and those where it is active
(`city.hasBuilding(b)`, `city.isActiveBuilding(b)`; CvPythonCityLoader.cpp 338-339): equal to the round-6 baseline
of the same save. A building that vanished or went inactive is a content fault of its row (owner: the thread in the
table's `batch` column), and the row should then move back.
