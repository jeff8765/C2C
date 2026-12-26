ACCEPTED (after fixes, 2026-11-15 09:20) - reviewer r8-rev-destiny

Batch DC, the Concord and the General Assembly of Sol (author r8-dc). One pass under DECISIONS_R8 10: the two fixes
below were applied by the reviewer through `_work\gen_dc.py` (and the matching rule in `_work\verify_dc.py`), then
`gen_dc.py`, `verify_dc.py` (ERRORS 0, WARNINGS 0), `selftest_dc.py` (19 OK, 0 FAIL) and `validate_r8.py` (ERRORS 0,
WARNINGS 1: the finale's `iConquestProb 0`, now deliberate) were re-run. `names_r8.py --batch DC`: 0 clashes.
Generator after the review (both fixes): `review\_work\r8-rev-destiny\gen_dc.py.after_review`.

## Hunt list (the player's 3,300-turn Mastery game)

* Vote source and votes: one source `DIPLOVOTE_HZ_SOL_ASSEMBLY` (interval 5, no free specialist - DC rightly
  avoided 161 free specialists, no civic, no religion yields), created only by `BUILDING_HZ_SOL_ASSEMBLY`
  (`DiploVoteType` + `bForceTeamVoteEligible`, never obsolete, no `VictoryPrereq`). Seven votes: exactly one
  `bSecretaryGeneral` (First Speaker, 51), six Charter articles; NO `bVictory` vote anywhere - the Assembly cannot win
  or feed VICTORY_DIPLOMATIC.
* Victory carriers: `VictoryThresholds VICTORY_HZ_CONCORD 1` on exactly the five stations; no `VictoryPrereq`; no
  project threshold. Markers `iCost -1`, no technology, `bNeverCapture`, `bNukeImmune`, every Sol category; Help
  texts match DA's rules (Speaker = elected secretary of the source; Charter = Speaker + 4 of 6 articles in force;
  Open Skies = station 1, no war, open borders with at least half and at least one of the living civilizations met).
* Finale: World Wonder, 150,000, hurry 10000, movie, stations 1-4 with `bForceNoPrereqScaling`; golden age, +3
  happiness and -50 percent war weariness everywhere, +10 percent gold, +25 percent culture, three Great Statesmen -
  worth its price where the victory is off. Epilogue: `iWeight -1`, unpaced, grants The Long Peace.

## Findings

1. FIX (applied) - `BUILDING_HZ_CONCORD_FINALE` had `iConquestProb 100`: a conqueror who already held stations 1-4
   could have won the Concord by capturing the Concord of Sol, and the Epilogue (`bPickCity` + the finale) would have
   fired for the conqueror and granted The Long Peace. Now 0, as the other three finales and the Dyson Swarm
   Coordinator (a captured finale is destroyed). The validator's "World Wonder without iConquestProb 100" warning is
   accepted for that reason.
2. FIX (applied) - The three projects had `MovieDefineTag ART_DEF_MOVIE_HZ_PROJ_DC_*`. `art\build_art.py` (lines
   248-249) generates `ART_DEF_MOVIE_HZ_<NAME>` for the splash row `hz_proj_<name>` and "never ..._PROJ_<NAME>", so
   the splashes would never have been found. Now `ART_DEF_MOVIE_HZ_DC_*`; verify_dc's rule changed to match.
3. NOTE - The Charter article Common Heritage forces `CIVIC_HZ_SOL_COMMONS` on every civilization's Foreign Affairs
   category while it holds (live UN mechanism; the texts say so). It is a vote the player takes part in, as with the
   UN's forced civics - acceptable.
4. NOTE - The Assembly makes its builder vote-eligible, so a diplomacy-minded AI may switch to its DIPLOMACY strategy
   (`CvPlayerAI::AI_getDiplomacyVictoryStage` counts any eligible source) although no victory vote exists - the same
   as the UN today; harmless. The vote-source row of the victory screen will list the Assembly under the Diplomatic
   victory (cosmetic; DA_STAGE2_NOTES item 7).
5. NOTE - First Speaker at 51 percent of all votes is a real goal, and elections repeat at the next session when they
   fail; in the player's game (by far the largest population) it is reachable. Accepted as designed (notes_DC 3.3).
6. NOTE - Quotations checked: TEU Art. 14(2), "Trust, but verify" (as a Russian proverb), Kant's Second Definitive
   Article (Campbell Smith), UNCLOS Art. 136 - genuine and correctly attributed. Spot-checked dates (Connecticut
   Compromise, Penrose 1946, Lisbon, IAEA 1957, Open Skies 1992/2020/2021, CTBT 1996, Pardo 1967, UNCLOS 1982/1994,
   Hungerford 1377, UN Charter and first General Assembly, INF 1987/1991): no error found.
