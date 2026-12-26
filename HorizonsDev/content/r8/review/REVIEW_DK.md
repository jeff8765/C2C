ACCEPTED (after fixes, 2026-11-15 09:20) - reviewer r8-rev-destiny

Batch DK, the Chronicle (author r8-dk). One pass under DECISIONS_R8 10: the fixes below were applied by the reviewer
through `_work\gen_dk.py`, then `gen_dk.py`, `verify_dk.py` (1361 checks, 0 failures) and `validate_r8.py` (ERRORS 0,
WARNINGS 1: the finale's `iConquestProb 0`, deliberate, as the Dyson Swarm Coordinator) were re-run.
`tools\hz_validate.py` alone: 27 errors, all of them round-8 Types it does not know (plan technologies,
`VICTORY_HZ_CHRONICLE`). `names_r8.py --batch DK`: 0 clashes. Generator before the review:
`review\_work\r8-rev-destiny\gen_dk.py.before_review`.

## Hunt list (the player's 3,300-turn Mastery game)

* Victory carriers: `VictoryThresholds VICTORY_HZ_CHRONICLE 1` on exactly the four stations (Hall, Crafts, Wonders,
  finale); no `VictoryPrereq` anywhere; no project threshold. With DA's three Monumental cities the victory has five
  conditions - nothing can be won early. Caution kept in notes_DK 8: never install DA without DK.
* Markers: `iCost -1`, no technology, `bNeverCapture`, `bNukeImmune`, every Sol map category, no instance limit (out
  of the Mastery wonder count); Help texts state DA's exact rules (20 of 39 capstones; 30 World Wonders with two from
  each of nine eras; "checked every fifth turn", "placed again if the capital is lost").
* Finale: World Wonder, 150,000, hurry 10000, movie, `PrereqAmountBuildings` stations 1-3 with
  `bForceNoPrereqScaling`, population above 40, `iConquestProb 0`; worth its price where the victory is off (golden
  age, +3 happiness everywhere, +25 percent Great People, +5/+10/+25 percent gold/research/culture).
* Epilogue: `iWeight -1`, not recurring, `iPercentGamesActive 100`, `bPickCity` + the finale, unpaced, every choice
  grants A Possession for All Time (event-only, strong, no `iTechPercent`) - the one popup of the finale turn.
* AI: the Hall and the finale have real effects; the projects carry ordinary effects only.

## Findings

1. FIX (applied) - `BUILDING_HZ_FUTURE_GENERATIONS_OFFICE` "Office for Future Generations" told the subject of the LIVE
   pack National Wonder `BUILDING_HZ_FUTURE_GENERATIONS` "Commissioner for Future Generations" (batch FW: Israel
   2001-06, Hungary 2008, Wales 2015) and clashed by display name with a building staged by DF (validate_r8 R8-G7).
   Re-subjected: now `BUILDING_HZ_LONG_BUILD_LODGE` "Lodge of the Long Build" - the cathedral works that keep one
   building for centuries (Veneranda Fabbrica del Duomo di Milano, created 1387 by Gian Galeazzo Visconti, still
   maintaining the cathedral; the European Bauhuetten, UNESCO Register of Good Safeguarding Practices 2020 - both
   fetched: en.wikipedia.org/wiki/Veneranda_Fabbrica_del_Duomo_di_Milano, ich.unesco.org element 01558). Effects,
   map categories, cost and its role for the Halberstadt Organ unchanged; every reference (Organ prerequisite and
   bonus, concept page, technology strategy, art row `hz_long_build_lodge` with a new icon brief) follows from the
   table. DF was told to drop its own copy of the subject. (notes_DK.md still names the old building in its tables.)
2. NOTE (passed to DA) - Crafts and Wonders are both tested on DA's fifth-turn rhythm, so a civilization that already
   qualifies (the player's game) gets both markers - and two chronicle popups - on one turn. DA_STAGE2_NOTES item 6
   asks DA to grant at most one marker per team per turn.
3. NOTE - Project movie defines `ART_DEF_MOVIE_HZ_DK_*` with splash rows `hz_proj_dk_*` are the art tool's convention
   (`art\build_art.py`: "never ..._PROJ_<NAME>"); the R8-A1 errors seen during the review came from the validator being
   changed at that moment and are gone.
4. NOTE - Quotations checked: WIPP marker message (SAND92-1382), UNESCO 2003 Convention Art. 2.1, Burke (Reflections,
   1790), Browne (Hydriotaphia ch. V), Thucydides 1.22 in Crawley's translation - all genuine and correctly attributed.
   Spot-checked facts (Hokule'a 1975/1976 and Mau Piailug, PVS 1973, ASLSP dates 2001/2003/2640 and the 1361 organ,
   Kohanga reo 1982, Punana Leo 1983/84, Ise 690/2013, Kongo Gumi 578-2006, Franklin's codicil, Gerasimov, Crypt of
   Civilization 1940/8113, Otlet 1895, LOCKSS 1999, Arecibo 1974): no error found.
