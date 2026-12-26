ACCEPTED (r8-rev-world, 2026-11-15) - no BLOCKER, no FIX; the coordinator's rule holds, also on cases the proof did not model

# Review of batch WI (16 improvements, 3 space routes, 33 unit merges)

Reviewer: r8-rev-world. Read: `notes_WI.md` (rule, checks, AI, routes, old games), `_work\rule_wi.py`,
`_work\competitors.py`, `_work\live_index.py` (what it indexes), the last table of `_work\ai_wi_out.txt`, the staged
improvement tag census and every pedia / help. Engine read (for this and the WT review): `CvCityAI::
AI_findBestImprovementForPlot` (CvCityAI.cpp 10111-10237), `CvValueService::CalculateCityPlotValue`,
`OutputRatios::CalculateOutputValue` (static 10 / 8 / 6).

Runs (2026-11-15): `verify_wi.py` -> `PROBLEMS 0`, `AI PROBLEMS 0` (incl. the 100 jittered research orders);
`rule_wi.py` -> `RULE PROBLEMS 0`; `validate_r8.py staging\WI` -> `ERRORS: 0 WARNINGS: 3` (R8-W6, note 4);
`names_r8.py --batch WI` -> 0 clashes. My audits (`content\r8\review\_work\r8-rev-world\`):
`wi_rule_audit.py` -> `STRICT RULE PROBLEMS 0`, `wi_rule_features.py` -> `FEATURE RULE PROBLEMS 0`.

## The proof (the player's ~100 automated workers)

1. **The model matches the DLL.** The AI values every improvement it can build on the plot at 10F + 8P + 6C of
   nature yield (without a feature its build removes) + improvement yield with the rungs known; ties go to the lower
   index (live entries load first); it replaces a standing tile only for a positive gain over the plot's CURRENT yield
   - which also contains the route's own yields and the city's plot bonuses that no candidate gets, so a standing tile
   is, if anything, protected more than the proof assumes. Gold on hand gates the build (the proof's gold clause).
   Bonus plots: no WI improvement trades a bonus (0 `BonusTypeStructs`), so on a bonus plot WI is divided by 5 while a
   live tile that trades it is multiplied by 5 - never in WI's favour. No other batch names a WI improvement (no
   civic, event or building can add yield to one).
2. **The state space is the worst case.** `rule_wi.py` takes the technologies guaranteed by the WI technology plus
   every subset of its rungs, each also widened by what one live improvement needs, counts the WORST live tile that
   could stand and only builds without an ObsoleteTech as the better alternative. Any real state contains one of
   these and has at least their live options and rungs.
3. **Two gaps of the model, closed by my audits.**
   * `competitors.candidates()` admits live improvements that need irrigation (the Desert Camp) or similar - a
     "better live" option that a plain plot does not allow would make the proof too optimistic. Re-run with every
     irrigation-, river- or peak-bound improvement removed: 0 problems.
   * Features: the proof uses plain plots, but the AI values a candidate WITH a feature its build keeps and WITHOUT
     one its build removes. Features with a yield on WI terrains: kelp and sea grass (coasts), forests and peat bog
     (taiga), cactus and savanna (desert). Re-run with each of them, live tiles valued with or without the feature as
     their builds decide, standing tiles only where the feature can coexist: 0 problems (the Sea Mill keeps kelp and
     sea grass; only the Tidal Harness removes them and it is never the decisive alternative; the Modern Windmill keeps
     savanna).
4. **Margins.** The smallest are 2 value points (Shellfish Parks, Nori Farm, Kelp Farm against the Sea Mill), i.e. a
   fifth of a food. Nothing in the live game adds yield to a WI improvement, so they hold; any later change that gives
   these three a yield (a civic, an event) must re-run `rule_wi.py`.
5. **The player's game.** The last table of `ai_wi_out.txt`: with the best live tile standing on every body (Sea Mills,
   Modern Windmills, Vertical Farms, colony and Mercury arrays, Jovian arcologies), every WI improvement is worth
   less at every column from late Transhuman to Kardashev Ascension - automation keeps every live tile.

## Notes

1. **Routes upgrade live space routes** (hop 3 over maglev 2 and lunar path 1, tether 4 over orbital trajectory 1,
   depot 3 over solar trajectory 2), as railroad over road: the player's automated workers will lay them over the
   existing space routes once the Stellar technologies arrive, with 1/1/2 route yields. That is a new route tier, not
   a tear-down of an improvement; the rule concerns improvements. Values stay below the Earth routes (10, 11), so
   `getBestRoute`'s per-player cache stays on the Earth route.
2. **R8-W6 warnings** (iValue 3 / 4 equal Road / Paved Road and two disabled wormhole routes): harmless - the tie
   problem is per builder, the space builders carry no Earth road, and a player who knows these Stellar technologies
   has Earth routes worth 10 or 11 as its cached best.
3. **Old games:** rungs of already-known technologies arrive with the "recalculate modifiers" answer on load; nothing
   is taken away, no popup.
4. **History** (spot check of what a reader notices): Magna Carta 1215 and the fish-weirs of the Thames and Medway,
   the Boylston Street weir, Nendrum 787 / 619, Domesday 1086, Woodbridge 1170, Coste 1858, Drew-Baker 1949 and Uto,
   Wilcox's 1974 kelp farm, Ohthere and Alfred about 890 (600 reindeer), Weyprecht 1875 / IPY 1882-1883, Ciamician
   1912, Fujishima and Honda 1972, Nocera 2011, Landis 2003 / HAVOC 2015, the 1980 Santa Clara study, Armstrong and
   Sandberg 2013, Galileo / Cassini, the Philberths, VALKYRIE, Cassini's Titan dunes 2006, Moravec 1977, the Augustine
   committee 2009 - right. No quotations.
