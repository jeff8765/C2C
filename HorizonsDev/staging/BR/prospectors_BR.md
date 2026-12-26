# BR "Lodes": placing the 14 space resources in a RUNNING game (specification for the round's Python)

Batch BR writes no Python and no event (DECISIONS 1). This file says what the round-9 Python must do so that a game
begun before round 9 - above all the player's own game on the WorldBuilder map "SM - Snofru Large02" - receives the
resources. The decision behind it: DECISIONS_R9.md 11, Q-B. The evidence: `content\r9\BR_STAGE1.md` sections 1-2.
On a NEW map nothing of this is needed: the DLL places the resources itself (`CvMapGenerator::addBonuses`;
simulated in `_work\sim`, 12 Duel and 12 Standard Sol maps, every resource placed, no live resource changed).

## 1. Why round 7's Prospectors cannot do it

`PY\Contrib\HzTapestry.py` section 8 places "every map resource whose Type begins with `BONUS_HZ_`" once per game:
`EVENTTRIGGER_HZ_PROSPECTORS` is `bGlobal 1`, `bRecurring 0`, and its gate asks that two thirds of that set have no
copy. In a game where it has fired it never fires again; in a game where round 7's resources stand, the 14 BR
resources are less than two thirds of 31 and it does not ask. So round 9 needs **its own trigger with an explicit
list**.

Side effect to keep: in a game where round 7's question has not yet come, that question now places the BR resources
too (its set is the prefix, and its rules are the engine's). The round-9 question then finds them present and never
comes.

**Binding (review, 2026-11-15):**
* The guarantee of section 3.2 lives in the shared placement code and applies to each of the 14 BR Types WHICHEVER
  question places it: round 7's `_doProspect` calls it for every resource of its set that is in the BR list, before
  that resource's uniform copies (the same order as 3.5). No other change to round 7's behaviour.
* Two questions in one turn are avoided as follows (READ: a trigger with `iWeight -1` is fired in every turn in which
  its tests pass, `CvPlayer::doEvents` CvPlayer.cpp 22641-22647; a non-recurring trigger never again once fired,
  `isTriggerFired` 20681 / 23066; Python cannot read `isTriggerFired`, and `getEventOccured` expires). Round 9's
  `canDo` returns False in a turn in which ROUND 7's gate holds (`HzTapestry._missing()` is at least two thirds of
  `HzTapestry._newMapBonuses()`), and remembers that turn for the session. If round 7's gate still holds in a LATER
  turn, round 7's question has been asked and declined (or found no ground), and round 9 asks normally. After a
  reload the one-turn wait may happen once more; harmless. If round 7's question places everything, round 9's own gate
  is false for ever.
* Case table: game begun with round 7 installed (its 17 present): round 7 never asks again; round 9 asks once.
  Game older than round 7, round 7 not yet asked: round 7 asks; choice 1 places both sets (with the guarantee for
  the 14); choice 2 declines both, and round 9 asks its own question the next turn. Game in which round 7 was asked
  and answered: round 9 asks once.

## 2. The question

* New trigger, e.g. `EVENTTRIGGER_HZ_LODES_SURVEY` with two events (`..._1` survey, `..._2` "not now / never"),
  flags exactly as round 7's: `bGlobal 1`, `bRecurring 0`, `iWeight -1`, `iPercentGamesActive 100`, `PythonCanDo`
  on the trigger, `PythonCanDo` + `PythonCallback` on event 1, wrappers in `CvRandomEventInterface.py`.
* The set: the 14 Types below, in this order (= engine order: all have placement order 9, index order of the file).

| # | Type | terrain | expected copies on the player's map (Large, ws 4; engine formula, `_work\copies.py` values) |
|---|---|---|---|
| 1 | `BONUS_HZ_GEOSTATIONARY_ARC` | ORBIT | 1-2 (216 plots) |
| 2 | `BONUS_HZ_LAGRANGE_POINT` | CISLUNAR_SPACE | 1-2 (776) |
| 3 | `BONUS_HZ_MINIMOON` | CISLUNAR_SPACE | 1-2 |
| 4 | `BONUS_HZ_GRAVEYARD_ORBIT` | CISLUNAR_SPACE | 1-2 |
| 5 | `BONUS_HZ_LOW_ENERGY_CORRIDOR` | OUTER_SOLAR_SYSTEM | 2-3 (1,622) |
| 6 | `BONUS_HZ_EXTINCT_COMET` | INNER_SOLAR_SYSTEM | 1-2 (835) |
| 7 | `BONUS_HZ_CARBONACEOUS_ASTEROID` | INNER_SOLAR_SYSTEM | 1-2 |
| 8 | `BONUS_HZ_EARTH_TROJAN` | INNER_SOLAR_SYSTEM | 1-2 |
| 9 | `BONUS_HZ_TROJAN_SWARM` | OUTER_SOLAR_SYSTEM | 2-3 |
| 10 | `BONUS_HZ_CENTAUR_PLANETOID` | OUTER_SOLAR_SYSTEM | 2-3 |
| 11 | `BONUS_HZ_JUPITER_FAMILY_COMET` | OUTER_SOLAR_SYSTEM | 2-3 |
| 12 | `BONUS_HZ_SCATTERED_DISC_OBJECT` | TRANSNEPTUNIAN_SPACE | 4-5 (828) |
| 13 | `BONUS_HZ_GRAVITATIONAL_FOCUS` | TRANSNEPTUNIAN_SPACE | 2-3 |
| 14 | `BONUS_HZ_HELIOPAUSE` | TRANSNEPTUNIAN_SPACE | 3-4 |

  In all about 24-38 copies (re-derived by the review from the final T values with the engine formula: 24 / 38). The
  plot counts are those of the WorldBuilder file (`content\r8\research\r8-res-world\
  snofru_large02.tsv`); the save may differ slightly.
* Gate (`canDo`), as round 7's `_canProspect`: the player is human (or the test switch), not WorldBuilder; at least
  two thirds of the 14 have no copy (`CyMap().getNumBonuses(i) == 0`, one stored count each); at least one of the
  missing ones has ground (one scan, cached for the turn, and "no ground" cached for the session). Network game: as
  round 7 (ask without the scan).
* Text of the question: what was found (prospectors of open space report places and small bodies worth working),
  what choice 1 does ("N kinds of resource will appear, at least one of each near an existing habitat"), help line
  naming the missing resources (round 7's `getProspectHelp` pattern).

## 3. What choice 1 does

Everything runs inside the event callback with the game's synchronised random numbers (`getSorenRandNum`), as round
7 does (`_target` draws `getRandAppearance()`, which uses the map RNG - callback only).

### 3.1 One scan
Round 7's `_scanFor` with the BR list: terrain pre-filter (each resource's `TerrainBooleans`), then
`pPlot.canHaveBonus(iBonus, False)`; city plots left out; candidates split into plots without an improvement and
improved plots. All space plots are flat land in one area, `canHaveBonus` is the whole terrain test, and no BR
resource has latitude limits, so the latitude retry never triggers. Natural-wonder plots fail by `bNoBonus`.

### 3.2 The guarantee: the first copy near an orbital city (DECISIONS 11)
For each resource, in list order, **if it has no copy on the map**:
1. Orbital cities = every city of every player (alive, any civilization, barbarians included only if they own one)
   whose city plot terrain is `TERRAIN_CISLUNAR_SPACE`, `TERRAIN_INNER_SOLAR_SYSTEM`, `TERRAIN_OUTER_SOLAR_SYSTEM`,
   `TERRAIN_TRANSNEPTUNIAN_SPACE` (or `TERRAIN_ORBIT`, should a city stand there). Cities on Luna, Mars, Venus,
   Mercury, asteroid surfaces, moons and giants are not orbital cities (ROUND9_GUIDE 2 / ROUND3_GUIDE).
2. An orbital city is eligible for this resource when its work radius (`plotCity(x, y, i)` for
   `i < city.getNumCityPlots()`, i.e. 21 plots, 37 with the O'Neill radius) holds at least one candidate plot of
   3.1 that is still free (no resource placed meanwhile, not a city).
3. Pick one eligible city at random (`getSorenRandNum(len)`); within its radius pick at random among, in this order
   of preference: (a) unimproved candidate plots owned by the city's owner, (b) other unimproved candidate plots,
   (c) improved candidate plots owned by the owner, (d) other improved ones. Decision 11 fixes "unimproved first,
   improved only if the radius has no other"; the ownership order inside each group is my addition: the resource's
   building needs the plot OWNED by the city's owner (`CvCity::hasRawVicinityBonus`), so (a) makes the round visible
   at once. **Inside each group, plots without a feature first** (review): `canHaveBonus` accepts open-space plots
   that carry FEATURE_ASTEROIDS, OORT_CLOUD, PLANETARY_RING, SMALL_MOON or SEDNOID (none of them `bNoBonus`), where
   the resource model would sit inside the feature's model and our improvement would replace a Jovian Lunar Base or
   Paraterraformed Asteroid (the x5 rule). A plot with a feature is taken only when its group has no other.
   Never a city plot (the chosen city's own plot included): the candidates of 3.1 already leave cities out.
4. Place it (`setBonusType`), record it, and close its own spacing range around it (round 7's `_block`) so that the
   uniform copies of 3.3 keep the engine's distance from it. No class range: all BR resources are `BONUSCLASS_MISC`.
5. If no orbital city is eligible (a game without habitats, or none near that terrain - e.g. no city reaches the
   orbit ring), the resource gets no guaranteed copy; it is placed uniformly by 3.3 like the others.

### 3.3 The remaining copies: engine-uniform, round 7's rules
`target = _target(iBonus, eligible, worldSize)` (= `calculateNumBonusesToAdd`), minus the copies that already stand
(the engine's own discovery may have put some there, the guarantee copy counts too); then round 7's `_placeBonus`:
unimproved plots first in random order, improved ones only when those run out, own spacing range on the one space
area, no clusters (no BR resource has a group range). Nothing else changes.

### 3.4 Report
Round 7's `_reportProspect`: one summary line; then one line per resource found that the player's team can see (its
reveal technology known), pointing at the guaranteed copy if the team has revealed that plot, else at any revealed
copy, else without coordinates. In the player's late game every reveal technology is likely known (the latest is
Planet Scouting, cost column 130).

Texts (new keys, English; review): the question `TXT_KEY_EVENTTRIGGER_HZ_LODES_SURVEY` "Survey craft working the
open space between the planets report places and small bodies worth claiming: stable points, captured rocks,
crossings of the low-energy paths, icy wanderers. Shall the habitats send prospectors?"; choice 1
`TXT_KEY_EVENT_HZ_LODES_SURVEY_1` "Send the prospectors."; its help `..._1_HELP` "%d1 kinds of resource will appear
in open space, the first of each near an existing habitat where there is room:" followed by the names (round 7's
`getProspectHelp` pattern), or `..._1_HELP_NONE` "Open space on this map holds no place for them."; choice 2
`TXT_KEY_EVENT_HZ_LODES_SURVEY_2` "Not now." (help: "The question will not come again."). Report lines: summary
`TXT_KEY_HZ_LODES_DONE` "Prospectors in open space report %d1 finds of %d2 kinds."; nothing placed
`TXT_KEY_HZ_LODES_NONE` "The prospectors found nothing new in open space."; per resource `TXT_KEY_HZ_LODES_FOUND`
"%s1: %d2 found" and, for the guaranteed copy, `TXT_KEY_HZ_LODES_NEAR` "%s1 found near %s2" (the city's name; the
message points at the plot). No `%` sign in the English beyond the engine's own `%d1` / `%s1` placeholders.
In a network game the report goes only to the player who chose, as round 7.

### 3.5 Order of work inside the callback (review)
One scan (3.1). Then for each of the 14 in list order: (1) the guarantee (3.2) if it has no copy; (2) its uniform
copies (3.3); (3) its report entry. The plots taken in (1) and (2) leave the candidate lists before the next resource
is placed (round 7's `bonusAt`). No other random draw than those named in 3.2 and 3.3, all through
`getSorenRandNum` / `getRandAppearance` inside the callback.

## 4. What follows in the game (inference, to be seen in test BR-G7)
* A copy placed on an improved plot keeps the improvement; the AI and automated workers replace it with the BR
  improvement soon (on a resource plot the trading improvement counts x5, anything else /5 -
  `CvValueService::CalculateCityPlotValue`). The parity rule makes that replacement no loss (`_work\verify_br.py` C4).
* The resources' buildings become buildable in the guaranteed cities from the city's next turn, not in the turn of
  the placement (review, READ): `CvCity::hasRawVicinityBonus` answers from a per-city cache that `setBonusType` does
  not clear; `CvCity::doVicinityBonus` clears it every city turn (CvCity.cpp 20921-20988, 21068-21079). The Python
  need not do anything about it; the test must look one turn later.
* From then on the engine's own trickle (`CvPlot::doBonusDiscovery`, CvPlot.cpp 687-799) adds copies on worked space
  plots (review, READ): every WORKED plot without a resource rolls each turn for up to 15 map resources whose reveal
  technology the owner has and that `canHaveBonus` allows, odds 1 in `40000 x speed% / 100 x 10 x (copies + 1) /
  (25 x (worldsize + 4))` - on the player's Large map at 100 percent speed 1 in 2,000 x (copies + 1). A cislunar plot
  rolls for three BR resources, an outer one for four. Before round 9 almost no open-space plot could receive any
  resource (only asteroid / Oort feature plots), so this trickle is NEW to the player's habitats: with about 1,000
  worked cislunar plots a resource would gain roughly one copy every 2 x (copies + 1) turns at 100 percent speed
  (slower game speeds scale the odds, not the copies per era), i.e. about ten copies of each cislunar kind after a
  hundred turns. Each lands on a worked plot, usually under a habitat or array that workers then replace with ours
  (parity, so no loss). Nothing in XML can damp it (the odds are fixed for worked plots); measure it in BR-G7.
* Connection to the trade network needs a trajectory route on the resource plot (BR_STAGE1.md 7); without it the
  resource still gives its plot yield and its building.
* Saves: `setBonusType` is the engine's own path; a save made afterwards keeps the resources (per-bonus arrays are
  remapped by name). Removing round 9 strips them from the plots (warning lines, no crash; round 7 G8).

## 5. Tests (owner: the round's game tests)
| id | test | pass |
|---|---|---|
| P1 | player's save, turn 1 after install | the question comes once, to the human, never to an AI; not in WorldBuilder |
| P2 | choice 1 | every resource with ground placed; each with an eligible orbital city has one copy inside such a city's radius, preferably unimproved and owned; totals within the table above; `prospectLog`-style log line with counts and seconds |
| P3 | timing | one whole-map scan plus the city radii; round 7 measured 0.31 s for 17 resources over 21,600 plots - expect the same order |
| P4 | a game where round 7's question is pending | round 7's question comes alone; choice 1 places both sets, with one copy of each BR resource near an orbital city; round 9's never comes. Choice 2: round 9's comes the next turn |
| P5 | save / reload after placement | same resources on the same plots |
| P6 | the turn after placement | each guaranteed city offers the resource's building (not necessarily in the placement turn) |
| P7 | autoplay 50 turns of the player's save after P2 | copies per BR resource logged every 10 turns (`CyMap().getNumBonuses`); the trickle of section 4 measured against the estimate; no habitat torn down outside resource plots |
