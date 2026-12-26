ACCEPTED (after fixes, 2026-11-15) - finding 1 fixed by r8-wt and re-checked

(First verdict: ACCEPTED WITH FIXES (r8-rev-world, 2026-11-15) - no BLOCKER, 1 FIX (re-run the generator for the planned cost column), notes.)

# Review of batch WT (living worlds: 9 improvements, 12 buildings, 2 World Wonders, 3 unit merges)

Reviewer: r8-rev-world. Read: `notes_WT.md`, `_work\gen_wt.py`, `_work\verify_wt.py`, `_work\live_green.py` (run), all
six staged files, every text; ENGINE_FACTS_R8_WORLD Q2, Q4, templates 3.2 and 3.8; ENGINE_FACTS_R8_UNITS 3.2.
Engine read: `CvCityAI::AI_findBestImprovementForPlot` (CvCityAI.cpp 10111-10237) with `CvValueService::
CalculateCityPlotValue` and `OutputRatios::CalculateOutputValue` (static 10 / 8 / 6), the city's call (CvCityAI.cpp
7950). My scripts (`content\r8\review\_work\r8-rev-world\`): `wt_units.py` (every live definition of the three merged
units), `wt_terrain_bld.py` (buildings with terrain yields on space terrains), `wt_space_peers.py` (live Martian /
Lunar buildings of columns 118-137).

Runs (2026-11-15): `validate_r8.py staging\WT` -> `ERRORS: 0 WARNINGS: 2` (finding 1); `verify_wt.py` -> `0 PROBLEMS`
(28 research states); `names_r8.py --batch WT` -> 0 clashes.

## The coordinator's three points

* **AI values of the improvements: right.** The DLL values a candidate as 10 food + 8 production + 6 commerce of
  (nature yield + improvement yield with the techs known now, best route), keeps the highest (ties to the lower index)
  and builds only if it beats what stands there; the weights are the static ones, not the city's ratios
  (`OutputRatios::CalculateOutputValue`). The nature yield is the same for every candidate on a plot, so
  `verify_wt.py`'s ranking holds whatever the plot. On flat green Mars Open-Sky Fields lead the Martian Farm by 16 at
  Guided Succession, the Steppe Farmstead leads from Adaptive Radiation on (smallest lead 20); on hills and on the Moon
  the live farm / solar array / Lunar Arcology keep winning - stated in the notes, and the only near-tie (farm vs
  solar array on hills, lead 2) is live. Bonus plots: WT improvements trade no bonus, so the AI keeps a bonus-trading
  improvement there (the x5 / /5 rule) - correct behaviour. The wild line, lake, township and orchard are the
  player's hand-placed choices, as OT's chains are.
* **Yields per green plot against live space buildings: in line.** No live building gives a terrain yield on any
  space terrain (`wt_terrain_bld.py` finds only WT's). Measured as a whole city: a Mars city with some 30-40 worked
  green plots gets +30-40 food from the Topsoil Composting Yards (8,755 at column 125) where the live flat food
  buildings of the same columns give +50 (Sunlight Bureau, 9,105), +15 (Martian Farm building, Ecopoiesis Bureau),
  +12 (Colony Provision Depot); the Biocrust Works' +1 commerce per plot + 20 research sits beside the Polesitter
  Relay (20 gold, 15 culture) and the Biotic Sea (60 gold). The improvements stay close to the live ones they must beat
  (improvement yields at Kardashev Ascension: Steppe Farmstead 40/3/7 against the Martian Farm's 35/1/3 and the
  Colony Solar Array's 0/31/31). The two World
  Wonders' per-citizen effects use the right units (`YieldPerPopChanges` 50 = 0.5 food per citizen, hundredths;
  `iHappinessPercentPerPopulation` 5 = 5 percent of the population; memory `c2c-megacity-engine-facts`) and stay below
  the live Martian Arcology / Starport class. `iHurryCostModifier` 10000 is the convention of every live Mars / Moon
  building (P2K, FutureBuildings, Horizons TD / OP checked).
* **The merges: right.** The three units (`UNIT_MARTIAN_WORKER`, `UNIT_LUNAR_WORKER`, `UNIT_CONSTRUCTION_SHIP`; live
  definitions in Pepper2000 and P2K_Multimaps_Test) carry, of the merge-loss tags, only `FormationType`
  (`FORMATION_TYPE_DEFAULT`), which the entries restate; Builds are united. File name and shape follow OT's
  `zDepend_Horizons_OT_CIV4UnitInfos.xml` (run in round 3). No other Horizons merge touches these three units.

## Findings

1. **FIX - cost.** Guided Succession is now in `TECH_PLAN_R8.tsv` with cost column 126 (OR-prerequisite Planetary
   Terraforming, required by Adaptive Radiation - the ladder holds). The generator still used its provisional 127:
   Pollinator Apiaries and Open-Air Promenade cost 9,455 where the rule gives 9,105 (validate_r8 R8-B13). Re-run
   `gen_wt.py` (and confirm it reads the plan row).
2. **NOTE - engine.** Improvements: green terrains only (`TerrainMakesValids`), `bExtraterresial` as P2K, upgrades
   gated by the next stage's tech and advancing only while worked, one build each with `iTime` below 10000, pillage
   steps down the line. Buildings: construction-only gates (`PrereqOrTerrain`, `PrereqOrImprovement`, city buildings),
   the right map categories (Mars / Moon by the city plot's terrain), no population gate, free bonuses whose
   `TechCityTrade` is early, `ImprovementFreeSpecialists` as OT. No Type of another round-8 batch is used; WI confirms
   none of its improvements touch the green terrains.
3. **NOTE - the AI never terraforms** (the coordinator's decision: the Garden road is human-led). Consequence worth
   knowing: AI civilizations will never build any WT building, since every one needs a green plot.
4. **NOTE - history and science checked** (from the notes' sources and my own knowledge): de Vera et al. 2012 (34
   days, DLR Berlin, Pleopsidium chlorophanum), Graham 2004 (Astrobiology), Ary-Mas (Taymyr, about 72 N, Dahurian
   larch), Perseverance 18 February 2021 in Jezero, Curiosity's Gale lake mudstones, the Armstrong limit 6.3 kPa,
   McKay / Toon / Kasting 1991 (100,000 years), Michurin and Michurinsk 1932, Wamelink et al. (PLoS ONE 2014; Hawaiian
   ash simulant), Paul / Elardo / Ferl May 2022 (Apollo 11, 12, 17), Biosphere 2 (1991-1993, eight crew, pollinators
   lost), Ehricke's Lunetta and Soletta, Earthrise 24 December 1968, Frank White 1987, Knight 1806, Pinchot 1905, Beer
   and Maedler 1837 / Flammarion, Hellas (about 2,300 km, 7,152 m, about 1,155 Pa) - right. Future content is sober
   and names its real sources; no quotation (Pinchot's rule is paraphrased, not quoted); ASCII, no forbidden
   characters.
5. **NOTE - uninstall.** A save that holds a WT improvement after the files are removed was not checked (the notes say
   so); same situation as OT. Worth one line on the install checklist with the unit tombstone item.

## What the author must do

Finding 1: re-run `gen_wt.py`, `verify_wt.py`, `validate_r8.py` (expect 0 / 0), `names_r8.py --batch WT`; tell me
(`r8-rev-world`).

## Re-check (2026-11-15)

`gen_wt.py` now reads Guided Succession from the plan (column 126): Pollinator Apiaries and Open-Air Promenade cost
9,105 in the staged file; `validate_r8.py staging\WT` -> `ERRORS: 0 WARNINGS: 0`. Finding 1 closed.
