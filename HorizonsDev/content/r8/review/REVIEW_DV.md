ACCEPTED (2026-11-15 09:20) - reviewer r8-rev-destiny

Batch DV, the Voyage (author r8-dv). No change was needed; the generator is unchanged (re-run once with the final
plan). `verify_dv.py`: 640 checks, all passed; `validate_r8.py`: ERRORS 0, WARNINGS 1 (the finale's `iConquestProb 0`,
deliberate; the event-only reward and halls without technology are intended); `names_r8.py --batch DV`: 0 clashes.
DV's stations 1 and 2 at plain table prices: accepted by the coordinator.

## The seedships against round 6's proven worldships (checked by the reviewer, not only by verify_dv)

* Embedded Python: each of the six `<Python>` blocks equals the live `Horizons_AX_CIV4UnitInfos.xml` block of the
  worldship in the same position after normalising only the news key, the ship's text key, the hall Type, the display
  strings and the numbers (citizens 10-18, star, light-years, years) - identical for all six. Same population guard
  (at least 100 stay), same hall grant by `changeHasBuilding`, same feast timer, same news to every civilization.
* The rest of each UnitInfo differs from AX's only in Type, three text keys, `PrereqTech`, `iCost` (lower), the art
  define, the outcome Type, the culture `Adapt` constant and `PythonName` (`HzDvDepart<Star>`, unique module names).
  Yard prerequisite, `iMaxGlobalInstances 1`, mission `MISSION_HZ_DEPART` and every flag are AX's.
* `Horizons_DV_CIV4OutcomeInfos.xml` equals AX's outcome file except for the Type names and the comment.
* Halls `BUILDING_HZ_DEPARTURE_<STAR>`: AX's form (iCost -1, no technology, no world limit, `bNeverCapture`,
  `bNukeImmune`, orbital categories) - the Type form DA's data generator collects (12 halls with AX's six).

## Hunt list

* Victory carriers: `VictoryThresholds VICTORY_HZ_VOYAGE 1` on exactly the five stations; no `VictoryPrereq`; no
  project threshold. Markers `iCost -1`, no technology, `bNeverCapture`, `bNukeImmune`, every Sol category; Help texts
  match DA's rules (Fleet: station 2 + halls of any four of the twelve ships; Landfall: 40 turns at Normal speed,
  scaled, after the Fleet marker).
* Finale: World Wonder, 150,000, hurry 10000, movie, stations 1-4 without scaling, `iConquestProb 0`; golden age, +3
  happiness, +10 percent research, +15 percent culture, four settled great specialists - worth its price where the
  victory is off. Epilogue `iWeight -1`, unpaced, grants The Long Conversation. The first-seedship event fires on any
  of the six halls (`CvCity` trigger test = any listed building, `isActiveBuilding`).
* AI: the Voyage is human-led by decision (the ships are MERCHANT-only like AX's); stations 1-2, the wonders and the
  projects have ordinary effects the AI values.

## Findings

1. NOTE - Quotations checked: Carter's Voyager message, the Mayflower Compact, Cocconi and Morrison (Nature, 1959),
   Newton's first law (Motte), Haldane's Daedalus (1923/24) - genuine and correctly attributed. Spot-checked facts
   (Voyager heliopause crossings 2012 / 2018, TAU 1987, DSOC November / December 2023, Mars-500 dates, the six stars'
   distances, Stardust 2006, Gaia 2013, the 1984 frozen-embryo birth): no error found.
2. NOTE - Project movie defines `ART_DEF_MOVIE_HZ_DV_*` with splash rows `hz_proj_dv_*` follow `art\build_art.py`;
   the R8-A1 errors seen during the review came from the validator being changed at that moment and are gone.
