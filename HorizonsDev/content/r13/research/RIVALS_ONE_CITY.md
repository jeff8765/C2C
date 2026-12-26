# Why the AIs stay at one city (RIVALS_ONE_CITY)

Agent `r13-rivals`, 2026-12-05. Read-only research: the game was not started; nothing outside
`research\_work_rivals\` was written. Save = the copy `research\save_copy_r13\newest.CivBeyondSwordSave` (turn 1887);
comparison copies `content\r12\research\save_copy\newest` (turn 1487) and `r11_turn1500` (turn 1500).
Engine = `C:\Users\jeffr\HorizonsStore\engine\c2cbuild15\Sources` (rebuilt15b). Scripts (all `python -I <script> ...`):
`rivals_save.py` + `summarize.py` (cities, units, civics, techs per player -> `summary*.txt`), `found_values.py` +
`fv_report.py` (per-plot owner / area / revealed / cached AI found value), `wars.py`, `settler_units.py`,
`workers.py`, `civics.py`, `tribal_path.py` (cheapest prerequisite path, costs from `save_techs_r13.tsv`).

## 0. Short answer

1. **PROVEN (XML + save): an AI cannot train ANY settler-type unit before TECH_TRIBALISM (column 13).** The start unit
   UNIT_BAND has `iMaxPlayerInstances 0` (never trainable); UNIT_TRIBE needs TECH_TRIBALISM and is limited to ONE at a
   time (`iMaxPlayerInstances 1`); UNIT_SETTLER needs TECH_SEDENTARY_LIFESTYLE (column 19). The cheapest path to
   Tribalism is 55 techs / ~19,000 beakers (Snail estimate; AI pays +6 percent, see 3). One prehistoric city of size
   2-6 makes ~10-50 beakers a turn, so the gate opens after 1,000-1,500 turns. The player went through the same gate:
   Tribalism first known at turn 840, the player's second city founded at turn 869.
2. **After Tribalism the AI still settles very little.** At turn 1487 ten of thirteen original AIs had Tribalism and
   every one of them had ONE city; in the 400 turns since, four (Celts, Siam, France, Egypt) founded 1-3 small cities
   (all after turn 1600), six founded none. Land is not the limit (table 1: 64-142 unowned land plots within 6 of
   most capitals, all on the one Earth landmass, area 16389). The engine path (section 2) has nine production
   branches ahead of the settler and, once a Tribe exists, an escort requirement; one is shown at work in the save:
   **Carthage's Tribe has sat in its own city (96,37) since turn 1607** (280 turns) although its cached city-site
   values are 22,000-30,500, far above the minimum. For the six that never build one the exact branch is NOT
   PROVEN from a save; section 5 gives the one bench run (BBAI logs) that settles it.
3. The research gap is the consequence of one small city (section 3), made worse by the game handicap: the game's
   handicap is the human's Chieftain, and every `iAI*` value of Chieftain PENALISES the AIs (research +6 percent cost,
   growth +10 percent food, units +16 percent, buildings +12 percent, unit / civic upkeep +20 percent, worker speed -20).
4. The pack is NOT guilty of the settler gate: no pack upgrade edge or superseding unit touches Band / Tribe / Settler
   (`settler_units.txt`), the pack's prehistoric civics are empty (`civics.txt`), city limits are off (option
   EXP_OVEREXPANSION_PENALTIES is not set), and pack techs add 210 of ~19,000 beakers to the Tribalism path
   (TECH_HZ_HONEY_HUNTING) and 2,190 of ~49,000 to Sedentary Lifestyle (4 techs).

## 1. Facts from the save, per AI (turn 1887; "1487" = the round 12 copy)

Research = `CvPlayer::m_aiCommerceRate[1]` / 100 (beakers a turn, x100 storage assumed). Land within 6 = land / hills
plots within 6 plots (Chebyshev) of the capital: unowned / owned by the player / other owner. Units = all the AI's
units; none of them is a worker except where named. Tech column = highest column with a known tech (census paper).

| P | civ | cities (founded) | cap pop / bldgs | techs / col | Tribalism | settle units | units (main) | research now (1487) | land within 6 | production now |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Maya | 1 | 4 / 95 | 63 / 13 | no (researching it) | - | 7 | 31 (17) | 117 / 0 / 0 | buildings |
| 2 | Inca | 1 | 8 / 180 | 95 / 18 | yes (had it at 1487) | none | 37 (10 dogs, 6 atlatl) | 64 (50) | 124 / 0 / 0 | Mask Carver |
| 3 | Netherlands | 1 | 2 / 17 | 53 / 12 | no | - | 18 clubmen / macemen | 11 (11) | 135 / 0 / 10 | 3 Stone Macemen (city defence) |
| 4 | Japan | 1 | 7 / 200 | 84 / 18 | yes (1487) | none | 26 | 60 (40) | 142 / 0 / 0 | Fire Pit |
| 5 | France | 2 (1862) | 6 / 141 | 83 / 18 | yes (1487) | none | 30, 2 Wild Harvesters | 70 (36) | 64 / 0 / 0 | Atlatl (hunter escort) |
| 6 | Jivaro | 1 | 8 / 179 | 97 / 18 | yes (1487) | none | 26 (24 obsidian axemen) | 64 (46) | 25 / **68** / 1 | Barter Post |
| 8 | Celts | 4 (1601, 1754, 1806) | 8 / 198 | 95 / 18 | yes (1487) | Tribe in production | 40 | 104 (39) | 80 / 0 / 1 | **UNIT_TRIBE** |
| 9 | Zulu | 1 | 9 / 206 | 97 / 19 | yes + Sedentary | none | 42 (22 dogs, 12 macemen) | 75 (54) | 115 / 0 / 0 | Bamboo Bridge |
| 10 | Ottomans | 1 | 6 / 165 | 75 / 16 | yes (after 1487) | none | 17, 1 Wild Harvesters | 49 (28) | 127 / 1 / 0 | 3 Wild Harvesters (workers) |
| 11 | Siam | 4 (1763, 1810, 1881) | 8 / 158 | 91 / 18 | yes (1487) | Tribe in production | 32 | 114 (44) | 110 / 0 / 3 | **UNIT_TRIBE** |
| 13 | Egypt | 2 (1880) | 8 / 202 | 95 / 18 | yes (1487) | none | 46 (26 stone axemen) | 70 (49) | 80 / 0 / 4 | Camel trainer |
| 14 | Nubia (pack) | 1 | 4 / 92 | 70 / 13 | yes (after 1487) | none | 7 | 39 (22) | 65 / 0 / 2 | Tannin Maker |
| 15 | Hungary (pack) | 1 | 7 / 178 | 91 / 18 | yes (1487) | none | **74 (64 atlatls)** | 52 (43) | 35 / **19** / 0 | 2 Atlatls (city defence) |
| 16 | Gran Colombia (pack) | 1, barbarian-born (acq. 1160) | 8 / 167 | 79 / 17 | yes | none | 40 | 52 (33) | 90 / 0 / 1 | Cobbler |
| 17 | Carthage | 3, barbarian-born (acq. 1285-1463) | 4 / 138 | 90 / 18 | yes | **Tribe parked at (96,37) since t1607** | 38 | 120 (48) | 128 / 0 / 14 | buildings |
| 18 | Tibet (pack) | 1, barbarian-born (acq. 1379) | 5 / 146 | 77 / 17 | yes | none | 21 | 51 (35) | 11 / **51** / 11 | Atlatl |
| 19 | Mongols | 1 (Holy Roman capital, acq. 1385) | 5 / 119 | 74 / 14 | yes | none | 11 | 50 (29) | 13 / **68** / 18 | Raft Landing |

Further facts:
- Every original AI capital was founded at turn 0-3 (the start Band); players 16-19 are BARBARIAN_CIV civilizations
  born from barbarian cities (no start position). Polynesia (7) and the Holy Roman Empire (12) are dead.
- No AI is at war with a living major civ except Tibet (with the player) and Tibet / Mongols with each other
  (`wars.py`: teams 1-15 are at war only with the NPC teams 40-50). City limits are 0 for every player (the option
  EXP_OVEREXPANSION_PENALTIES that makes `iCityLimit` count is off; `CvCivicInfo::getCityLimit`, CvInfos.cpp 8950).
- Workers: the AIs own almost none (no Gatherer anywhere; 1-4 Wild Harvesters in France, Ottomans, Tibet). Hunters:
  0-4 each.
- Boxed in by the player: Jivaro (68 of the land plots within 6 are the player's), Tibet and Mongols (51 / 68);
  Hungary partly (19). The other 13 have free, revealed land in their own area (`fv_report.py`: 108-381 unowned land
  plots within 10 that are 3+ plots from any city, 89-346 of them revealed to the AI).
- Barbarians: 6 barbarian cities, all north of y=52 around Carthage / Celts / Egypt ((77,42) .. (105,50)).
- Cached found values (`CvPlot::m_aiFoundValue`): INVALID (0xFFFF) on every revealed plot for every AI except
  Carthage. Not a finding about land: `CvPlayerAI::AI_doTurnUnitsPre` (CvPlayerAI.cpp 529-541) clears them every
  turn and only a moving settler recomputes them (Carthage has the only settle unit). Carthage's values:
  772 plots above 0, best 30,536 at (89,40), 31 sites within 8 of its capital above 22,000.
- Reader limits (`engine\savetools` cannot reach the packed part of `CvPlayer`): treasury (`m_iGold`), tax incomes,
  unit upkeep and the settler extra cost (`m_aUnitExtraCosts`) are NOT read for players 0-42; unit AI types are not
  in the save under a name. The AI "financial trouble" test therefore cannot be evaluated offline.

## 2. The engine's decision path to a new AI city (c2cbuild15)

**a. Which unit can found a city (XML, `Assets\XML\Units\U_Land_CIV4UnitInfos.xml`).**

| unit | tech | obsolete | limit | cost | upgrades to |
|---|---|---|---|---|---|
| UNIT_BAND (start unit) | - | TECH_TRIBALISM | `iMaxPlayerInstances 0` = never trainable | - | UNIT_TRIBE |
| UNIT_TRIBE | TECH_TRIBALISM (col 13) | TECH_SEDENTARY_LIFESTYLE | 1 at a time per player | no `iCost`: cost = settler extra cost | UNIT_SETTLER |
| UNIT_SETTLER | TECH_SEDENTARY_LIFESTYLE (col 19) | - | none | same | UNIT_COLONIST |
| UNIT_HZ_OIKISTES (pack) | TECH_HZ_DAUGHTER_COLONIES (col 34) | TECH_COLONIALISM | none | same | UNIT_COLONIST |

Cost: `CvPlayer::getBaseUnitCost100` (CvPlayer.cpp 7091-7145) = iCost (0) + 100 x `getUnitExtraCost`, which is
`getNewCityProductionValue` (24733): ADVANCED_START_CITY_COST 100 x Snail 600 percent = 600, plus the growth threshold
of size 1 (124 x 6 x prehistoric 150 percent = 1,116; x 1.10 for an AI under the Chieftain game handicap, 24777).
Computed, not read: **about 1,830 food+production for an AI Tribe or Settler, 1,716 for the player** (the save holds
1,716 for the NPC player 43, the one player the reader reaches). `bFood 1`: the city stops growing while it builds one.

**b. Production choice, `CvCityAI::AI_chooseProduction` (CvCityAI.cpp 782).** A settler is requested only in the block
at 1712-1813, after these branches, each of which ends the choice when it succeeds:
1. "really easy production": a production building done within 2 turns (1508);
2. emergency happiness (1514-1530); 3. property-control unit when a bad property is 20 percent into its range (1536);
4. **hunters: fewer than 2 and deficit over 80 percent -> hunter XP building or "no hunters at all" (1548-1557)**;
5. **workers: "no workers" / "secondary worker" (1559-1590)** - the AIs own almost none;
6. military happiness (1597-1606); 7. "min defender" (1615-1660);
8. financial trouble -> gold building (1667); 9. capital without workers / sea workers (1678-1707).

Then the settler gate (all must hold):
- `iMaxSettlers > 0` (944-976): not `bFinancialTrouble` (`CvPlayerAI::AI_isFinancialTrouble`, CvPlayerAI.cpp 3901:
  funding health below SAFE_PROFIT_MARGIN_BASE_PERCENT 25); a settle unit buildable somewhere
  (`bestBuildableUnitForAIType(UNITAI_SETTLE)`, 952) - **false for every AI before Tribalism**;
  `iMaxSettlers = min((cities+1)/2, sites in this area + water sites)` = 1 for a one-city AI.
- city sites: `AI_getNumAreaCitySites` (CvPlayerAI.cpp 25055) counts the best FOUR plots of the whole revealed map
  (`calculateCitySites`, 25014-25029) that lie in the city's area, each with `getFoundValue > AI_getMinFoundValue()`
  = 4000 / (1 + profit margin squared) (24928; doubled under a war plan).
- `iAreaBestFoundValue > iMinFoundValue` (x1.5 when danger > 3) and not losing a defensive war (1719-1721).
- `iPlotSettlerCount == 0 && iNumSettlers < iMaxSettlers` (1763): no settle unit already alive or contracted.
- Inside: "worker needed 2" first if area workers < 2/3 of need (1766-1774); then "extra quick defender" while the
  civ has at most cities+1 military units OR (at most 7 cities, at most 3 in the area and at most one city-AI
  defender on this plot) (1776-1811); only then **"settler needed" (1813)**.
- Unit pick: `CvCityAI::AI_bestUnitAI` (3808-3841) skips food-built units while `bGrowMore`; for a one-city civ
  `bGrowMore` is always false (population < average population is false), so it does not block them.

**c. After the Tribe exists, `CvUnitAI::AI_settleMove` (CvUnitAI.cpp 1959-2207).**
- Founding is inhibited in financial trouble (2015).
- A site counts only if reachable with MOVE_SAFE_TERRITORY in the same area (2039); a Tribe has no combat, so a site
  that is unreachable is NOT counted elsewhere either (2080) - if no site counts for sqrt(600) = 24 turns the
  Tribe is **scrapped** (2091-2105).
- **Escort: if the group cannot defend or its strength is at most `AI_minSettlerDefense()` = combat of the best
  buildable city defender (x2 at war; 2209-2221), the Tribe stays in the city and advertises a HIGHEST_PRIORITY
  escort contract every turn (2124-2160).** If no unit answers, it waits forever. Carthage's Tribe is that case
  (sites valued 22,000-30,500, far above any minimum; not scrapped, so a site is reachable).

**d. Why the six "Tribalism but no settler" AIs do not settle - ranked, with what proves it.**
1. *Most likely: the AI never reaches line 1813 because branches 4, 5 and 7 keep winning.* Prehistoric hunters and
   gatherers die to the 1,400 animals and barbarians outside the borders; each loss re-arms "no hunters at all",
   "no workers" or "min defender", and the 9-branch order runs before the settler on every choice. The queues fit
   (Ottomans: 3 Wild Harvesters as workers; Hungary and Netherlands: city defenders; France and Tibet: hunter
   escorts) and the AIs own almost no workers. Proof: BBAI city log (section 5, test A) shows the reasons.
2. *Financial trouble* (`iMaxSettlers = 0` and founding inhibited): cannot be read offline (packed CvPlayer part).
   Proof: the same log ("inhibited from founding due to financial difficulties", "financial difficulty resolution").
3. *Escort never comes* (Carthage, proven by state); applies to any AI that does build a Tribe.
4. Land / city sites: ruled out for 13 of 17 (free revealed land, one landmass); real for Jivaro, Tibet, Mongols and
   partly Hungary, which the player has boxed in.

## 3. The research gap

- Cheapest prerequisite path (`tribal_path.py`): **TECH_TRIBALISM 55 techs, ~19,000 beakers; TECH_SEDENTARY_LIFESTYLE
  87 techs, ~49,000** (player cost estimates; AI x1.06). Breadth through column 13 = 80 techs, ~35,700. The AIs
  research breadth (53-97 techs known, Zulu complete through 13), so they pay close to the breadth figure.
- AI research now 31-120 beakers a turn, at turn 1487 11-54 (table 1); the player makes ~3,060. The player's 26
  cities total population 274; the AIs' 1-4 cities total 2-11.
- `CvTeam::getResearchCost` (CvTeam.cpp 2653-2660) adds `iAIResearchPercent - 100` of the GAME handicap; the game
  handicap is the average human handicap (`CvGame::averageHandicaps`, CvGame.cpp 10245-10262) = **Chieftain**:
  AI research 106, growth 110 (`getGrowthThreshold`, CvPlayer.cpp 24777), train 116, construct 112, unit / civic
  upkeep 120, inflation 120, work rate -20 (`CIV4HandicapInfo.xml`). The AIs' own "Noble" setting does not enter
  these formulas.
- NO_TECH_TRADING and NO_TECH_BROKERING are on: no catch-up by trade.
- Conclusion: the gap is the consequence of one city (no second city for 1,000-1,500 turns, then too few), widened
  by the Chieftain AI penalties. It is not a separate fault. The pack's techs add about 1 percent to the Tribalism
  path.

## 4. Remedies, ranked (for a NEW game on Snail / Giant Sol unless said)

| # | remedy | kind | what it changes in a new game | risk |
|---|---|---|---|---|
| 1 | Make UNIT_TRIBE trainable from an early tech (e.g. TECH_GATHERING or TECH_NOMADISM, columns 1-2) instead of TECH_TRIBALISM; keep ObsoleteTech Sedentary; raise `iMaxPlayerInstances` 1 -> 2 | XML, 2 lines in `U_Land_CIV4UnitInfos.xml` (or a module merge entry restating the unit's tags, see the merge-loss rule) | the settler gate opens at turn ~50-200 instead of ~1,000-1,500 for AIs AND the player; every later step (research, growth) then runs on 2-5 cities | low-medium: changes C2C's prehistoric pacing for the player too; running game: only Maya / Netherlands lack Tribalism, so little effect there |
| 2 | Set HANDICAP_CHIEFTAIN's `iAI*` values to Noble's 100 (or below, e.g. research / growth / train / construct 85-90, upkeep 100, work rate 0) | XML, one handicap entry | AIs 6-20 percent cheaper on every axis; does not open the gate earlier by itself | low; affects only AIs; easy to revert; also immediate in the running game |
| 3 | Python, `onBeginPlayerTurn`: an AI with TECH_TRIBALISM (or the remedy-1 tech), fewer than N cities, no settle unit and free sites gets a Tribe plus one defender in its capital (`initUnit(..., UNITAI_SETTLE)` and `UNITAI_ESCORT`) every K turns | Python, ~40 lines | forces expansion past branches 4-9 and past the escort wait; works in the running game too | medium: may give the AI settlers it cannot use (Jivaro, Tibet: no land -> they get scrapped); watch turn time |
| 4 | Engine: for era 0 and cities < 4, evaluate the settler block (1712-1813) before branches 4-7, and in AI_settleMove let a Tribe found without escort after ~10 turns waiting when its site is inside or next to own borders | DLL patch, ~30-60 lines in CvCityAI.cpp / CvUnitAI.cpp | fixes the decision order itself; also helps later eras | medium-high: engine rebuild, parity runs, AI behaviour changes everywhere |
| 5 | Engine: in AI tech choice give TECH_TRIBALISM / SEDENTARY a large bonus while the AI has 1-2 cities and no settle unit | DLL, ~15 lines in `CvPlayerAI::AI_bestTech` | AI beelines the 55-tech path (~19,000 instead of ~35,700 beakers): gate opens ~45 percent sooner | low-medium |
| 6 | The player picks Noble (or higher) for the new game | setting | removes the AI penalties without any edit; the player's own bonuses go too | none technically |

Recommended set for the new game: **1 + 2** (XML only, both reversible), with **3** as the fallback if test B shows
AIs still idle after Tribe availability. Rule 14 is not touched: nothing new becomes buildable at a tech the
player already has except the earlier Tribe, which the player has long outgrown (Sedentary known).

## 5. Bench tests for the coordinator's bench agent

**Test A - confirm the cause (save copy, no XML change).** Copy `save_copy_r13\newest.CivBeyondSwordSave`; set BUG
options `Autolog__LogLevelCityBBAI=2`, `Autolog__LogLevelPlayerBBAI=2`, `Autolog__LogLevelUnitBBAI=2`
(`Assets\Config\Autolog.xml` keys, read by `cvInternalGlobals::refreshOptionsBUG`, CvGlobals.cpp 3019-3022) on the
bench profile; player 0 on AI autoplay, **5 turns**. Count per AI in `BBAI.log`: the reason strings of every
production choice (city level 2 prints "builds unit of AIType: X ... (reason: R)", CvCityAI.cpp 8442: "no hunters at all", "no workers", "min defender", "extra quick defender", "settler needed",
"financial difficulty resolution"), the lines "Player N ... have K City Sites, best value is V" and "begin Update City
Sites (min. value: M)", and for Carthage's Tribe "requesting defensive escort" / "inhibited from founding". The
cause is proven when the six Tribalism-but-no-settler AIs show (i) zero "settler needed" and (ii) which earlier reason
wins, or "financial" lines, or K = 0 sites.

**Test B - confirm the remedy (new game).** C2C_Sol, Giant, Snail, the player's options (section 2 of the frontier
paper), 17 AIs, prehistoric start, all seats on AI autoplay, **400 turns**, twice: baseline and with remedies 1 + 2
staged. Count per AI every 50 turns: cities, turn of the 2nd / 3rd / 5th city, turn TECH_TRIBALISM was learnt, settle
units alive and their age, research rate. Pass: median AI reaches 3+ cities by turn 400 with the remedies (baseline
expected: 1 city - no settler unit exists before Tribalism, which the baseline AIs should not reach by turn 400).
If the median AI with remedies builds Tribes but they idle (age over 30 turns) or are scrapped, add remedy 3 or 4.

## UNVERIFIED / open

- Which of branches 4/5/7, financial trouble or sites stops the six AIs: test A.
- Settler cost ~1,830 for an AI is computed from the formula, not read (packed CvPlayer part).
- Research rates assume `m_aiCommerceRate` is stored x100.
- No fresh-game prehistoric AI record exists in earlier bench papers (all AI-autoplay runs of rounds 10-12 used the
  player's save or Industrial-era starts), so "same in a new game" rests on the XML gate and the player's own turn
  840 / 869, not on a measured AI game.
