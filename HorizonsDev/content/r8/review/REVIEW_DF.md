ACCEPTED (after fixes, 2026-11-15) - reviewer r8-rev-destiny

Batch DF, the Great Filters (author r8-df). One pass under DECISIONS_R8 10: the fixes below were made by the reviewer
through `_work\gen_df.py` (script `review\_work\r8-rev-destiny\fix_df.py`, generator before the review saved beside
it); then `gen_df.py`, `verify_df.py` (0 errors, 0 warnings) and `validate_r8.py` (ERRORS 0, WARNINGS 0) were re-run.

## The close look (the player's 161-city Transhuman game)

* Opt-in: the offer (`iWeight -1`, the capital, `PythonCanDo hzFilterOffer`) is a choice; "Leave the future to chance"
  (humans only, `hzFilterCanDecline`) grants the DECLINED marker, and DA's warning hook requires ACCEPTED - a declined
  offer means no warning, no trial, no lesson, ever. The AI always accepts (the decline choice is not possible for it).
* Every trial picks the capital (`bPickCity` + Palace) and every one of its three choices has `bPickCity 1`, so no
  effect reaches another city; "ready" and "whatever it takes" grant the lesson; "endure" is always applicable (no
  condition, nothing `canApplyEvent` refuses). Prices 2,000-12,000 gold x speed (greyed when unaffordable).
* Pacing is DA's (one crisis at a time; warning 25 turns after the previous trial; trial 10 turns after its warning;
  crises two ages behind skipped): in the player's game at most eight crises, two popups each, far apart.
* Lessons and markers: `iCost -1`, no technology, `bNeverCapture`, `bNukeImmune`, every Sol category, no threshold;
  their effects are small player-wide bonuses (at most +1 health / happiness / trade route, +2 to +5 percent).
  The Long Vigil needs CAPSTONE_WALL + CAPSTONE_BELL (count 1, no scaling).

## Findings

1. FIX (applied) - Seven "endure" choices drained Preparedness through `<Properties>` (-200 / -300). That change is not
   one-time: `CvCity::recalculateModifiers` replays every event that occurred in a city (CvCity.cpp 22364-22371) and
   `applyEvent` adds the event's properties without the `adjustModifiersOnly` guard (18791) while `m_Properties` is not
   cleared (22200) - every recalculation (each install or patch of the player's 3,300-turn game) would drain the
   capital again, as `iFood` does. The drains are removed; endure is hurry anger only (1-3 units in the capital,
   temporary, scaled by game speed). (Batch YP's `preparedness_block.md` section 4 still recommends this event block
   as "one-time": no other staged batch uses it; noted for the coordinator.)
2. FIX (applied) - The asteroid's endure had `iMaxPillage 4`: an event pillage DESTROYS 0-3 improvements around the
   capital (`setImprovementType(NO_IMPROVEMENT)`, CvCity.cpp 18646-18672) - a permanent loss in the player's most
   developed city. Now hurry anger 2 like the other crises. `gen_df.py`'s `event_xml` now refuses any drain or pillage.
3. NOTE - Quotations checked: Einstein's telegram of 24 May 1946, Outer Space Treaty Art. IX, I. J. Good (1965),
   Kessler and Cour-Palais (1978 abstract), Drexler (Engines of Creation ch. 11), Bostrom (2013 abstract) - genuine
   and correctly attributed. Spot-checked facts (hotline 1963, Cuban crisis dates, Arkhipov, SARS 2003, COVID-19 2020,
   Kosmos 1408, RemoveDEBRIS, BWC 1972/1975, Tunguska 1908, Apophis 2004/2029, Chelyabinsk, Soyuz 11, Spektr 1997,
   Apollo 1, Biosphere 2 oxygen): no error found.
4. NOTE - DF's former "Office for Future Generations" is now the Red Team Office (RAND, Ipcha Mistabra): no clash with
   DK or the live FW wonder.
