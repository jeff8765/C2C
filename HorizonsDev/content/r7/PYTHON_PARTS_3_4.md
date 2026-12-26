# Batch TX Python - parts 3 and 4 (added by the coordinator, 2026-11-14)

To do after Parts 1 and 2 of your brief; same rules, same files (`HzTapestry.py`, wrappers in your marked block of
`CvRandomEventInterface.py`, offline tests in python24.dll, notes, `BENCH_TESTS_TX.md`).

## Part 3 - story pacer `hzTapestryStoryTurn`

Needed soon: three event authors name it as `PythonCanDo` of 57 story triggers. Read `storyTurn` and `_stories` in
`Assets\Python\Contrib\HzAtlas.py` (round 6) for the pattern: stateless, deterministic, built once per session from
the XML alone, True on any error. Rule for round 7 (also in `HorizonsDev\content\ROUND7_GUIDE.md`, section
"Stories"): story triggers are named `EVENTTRIGGER_HZ_Z<letter>_E<nn>_<NAME>` (batches ZA, ZB, ZC; `<nn>` = two-digit
era number 00-10 of the technology the story needs). The stories of one era share a cycle: with n = number of story
triggers of that era (all three batches together, counted by trigger index order) and r = the trigger's rank among
them, the story may fire only when `game turn % (8 * n) == 8 * r`. Any trigger without that name pattern: True.
Offline tests: slots are unique within an era, every story gets a slot in every cycle, a session with zero
stories, a malformed Type.

## Part 4 - "The Prospectors": new map resources for a game that began before round 7

Batch TR adds 17 map resources `BONUS_HZ_*` (author `r7-res`, `HorizonsDev\staging\TR`). Read
`HorizonsDev\content\r7\ENGINE_FACTS_R7_BONUS.md` Recommendations (c) - it specifies this event - and sections 1.2,
1.7 and 7. A one-time event exactly on the pattern of round 6's Great Survey (`HzAtlas.py`: `_canDoSurvey`,
`doSurvey`, the help text):

* global trigger `EVENTTRIGGER_HZ_PROSPECTORS`, `iWeight` -1, not recurring, human player only; `PythonCanDo` true
  when MOST of the `BONUS_HZ_*` MAP resources (identify a map resource the way the engine report says) have no copy
  on the map (`CyMap().getNumBonuses(i) == 0` for at least two thirds of them - on a new map the generator has
  placed them, so the event never fires there);
* choice 1 "Send out the prospectors": for each such resource with no copy place the number the DLL's own formula
  would (the report gives it and says which inputs Python can read), on plots that `canHaveBonus` accepts and that
  carry no resource, never a city plot, unimproved plots first, respecting the resource's unique range, random
  through the game's synchronized random number, and only where the bonus's own map category allows (the player's
  old game is on a space map with Earth, Moon and Mars: never put an Earth resource on another body); report "N
  deposits of M resources were found" and list them in the help text;
* choice 2 "The maps are full enough": nothing.

The resource list must be taken from the live infos by the Type prefix `BONUS_HZ_` restricted to map resources, so
the code does not depend on the final names. Cost: one pass over all plots (the player's map has 21,600) with a
cheap terrain pre-filter per resource, as the report describes; say what the bench owner should time.

Write Part 3 first and tell the coordinator in one line when the wrapper name and behaviour are fixed; then Part 4.
Update `BENCH_TESTS_TX.md` with the tests for both.
