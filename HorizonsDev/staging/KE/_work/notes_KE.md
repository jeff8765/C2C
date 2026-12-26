# Batch KE - round 12 "Worldwright", Act I: thirty true stories of earth and water

Author r12-ke, 2026-12-01. Staged only: nothing under `Assets`, no game, no install. Plan: `content\r12\CONTENT_PLAN_R12.md`
F and `plan\stories.tsv`; rules: `AGENT_RULES_R12.md`, `DECISIONS_R12.md` 6 and 11, round 11's story batches EA EB EC.

## Files

| file | what |
|---|---|
| `Modules\Horizons\Horizons_KE_CIV4EventTriggerInfos.xml` | 30 triggers |
| `Modules\Horizons\Horizons_KE_CIV4EventInfos.xml` | 60 events (two choices per story) |
| `XML\GameText\Modules\Horizons\Horizons_KE_CIV4GameText.xml` | 120 text keys (news, popup, 2 buttons) |
| `stories_KE.tsv` | pacer rows in round 11's format `trigger era rank thread tech` (for KP) |
| `art_KE.tsv`, `_work\art_KE.tsv` | 30 `event` pictures, 256 x 256, ids `hz_ke_<name>`, path `Art/Event_Images/Horizons/hz_ke_<name>.dds`; same rows twice (round 11 keeps it at the top, the brief asked for `_work`) |
| `_work\stories_KE.tsv` | the final table: every field, effects, word counts, status against the plan, sources |
| `_work\gen_ke.py` | the one source; writes all of the above; self-check (`python gen_ke.py [--table]`) |
| `_work\factcheck_KE.md` | claim by claim, the fetched page that confirms it, and what was dropped |
| `_work\fetch_ke.py`, `find_ke.py`, `src\` | the fetches (plain text) and a sentence finder |
| `_work\fresh_ke.py`, `fresh_out.txt`, `showtext_ke.py` | is a subject told elsewhere (live game + all staging) |
| `_work\validate_out.txt`, `names_out.txt`, `table_ke.md` | last check outputs; the table below |

## Shape (as round 11's stories, with two choices)

- `EVENTTRIGGER_HZ_KE_E<nn>_<NAME>`, choices `EVENT_HZ_KE_E<nn>_<NAME>_1/_2`; `<nn>` = era of the trigger technology,
  read at run time: KT's `content\r12\plan\tech_types_KT.tsv` (wins), else the plan's `techs.tsv`; live technologies
  from the plan's `_work\tech_grid.tsv`. Not recurring, `bPickCity`, `iMinPopulation` 3 ... 12 by era, `iWeight -1`,
  `PythonCanDo hzWorldwrightStoryTurn`, exactly one AND technology (all at column 27 or later; lowest 27), obsolete at
  the era gateway two eras later. Three sea stories (1421, Back Bay, 1953) also need a coast plot.
- Two choices of two different kinds, both city effects on the picked city, from round 11's era table (ZD envelope),
  about 70 percent of it: gold 70-110 (Ancient) ... 2,400-3,500 (Information), game-speed scaled; city culture 120 ...
  2,000 (not speed-scaled); a free Engineer (= production) or a free Scientist / Priest / Merchant (= great-people
  points). Every story has at least one choice without culture, so a city near the culture ceiling still gets a
  choice and the popup can never re-fire. Never food, a property, tech, BuildingExtra*, pillage, AdditionalEvents.
- Texts: popup 96-110 words (history first, the player's city in the last sentence, named once), news 14-20 words,
  buttons at most 14 words; ASCII, no percent sign, no markup characters, no double quotes (quotations paraphrased).
- Tone: museum label. The nine disasters / removals (Marib, 1421, Johnstown, 1927, St. Francis, 1953, Kariba, Vajont,
  Aral) give the cause and the toll once, from the record; no choice makes light of them (the plan's Vajont choice
  "Trust the wall" was changed).

## Table

| n | E / rank | Technology (col; source; until) | Story | City | Choices (every non-culture choice is always available) |
|---|---|---|---|---|---|
| 1 | 01 / 0 | IRRIGATION (27; live) | The dam that did not hold | pop 3 | Engineer / gold |
| 2 | 01 / 1 | WRITING (29; live) | The law of the dike | pop 3 | culture / gold |
| 3 | 01 / 2 | IRRIGATION (27; live) | The height of the flood | pop 3 | gold / culture |
| 8 | 01 / 3 | HZ_EARTHEN_DAMS (34; KT) | When the great dam broke | pop 3 | Engineer / culture |
| 4 | 02 / 0 | GEOMETRY (37; live) | The tunnel from both ends | pop 4 | Scientist / culture |
| 5 | 02 / 1 | CANAL_SYSTEMS (41; live) | The king who cut the isthmus | pop 4 | Engineer / gold |
| 6 | 02 / 2 | HZ_DIVERSION_WEIRS (42; KT) | The spy who built a canal | pop 4 | Engineer / gold |
| 7 | 02 / 3 | CANAL_SYSTEMS (41; live) | The emperor drains a lake | pop 4 | Engineer / gold |
| 9 | 03 / 0 | ENGINEERING (48; live) | The king's ditch | pop 5 | gold / Scientist |
| 10 | 03 / 1 | CROP_ROTATION (50; live) | The water temples | pop 5 | Priest / gold |
| 11 | 03 / 2 | HZ_FLASH_LOCKS (59; KT) | The salt canal | pop 5 | gold / Merchant |
| 12 | 03 / 3 | HZ_DIKES_AND_SLUICES (52; KT) | St. Elizabeth's flood | pop 5, coast | Engineer / gold |
| 13 | 04 / 0 | HZ_CANAL_LOCKS (67; live) | The mitre gate | pop 6 | Engineer / culture |
| 14 | 04 / 1 | HZ_RIVER_HYDRAULICS (69; KT) | Confine the current | pop 6 | Engineer / culture |
| 15 | 04 / 2 | HZ_RIVER_HYDRAULICS (69; KT) | The Adventurers and the Fen Tigers | pop 6 | culture / gold |
| 16 | 04 / 3 | HZ_CANAL_LOCKS (67; live) | The seven locks of Rogny (NEW) | pop 6 | Engineer / gold |
| 17 | 04 / 4 | HZ_RIVER_REGULATION (77; KT) | The Oder moved east (NEW) | pop 6 | Engineer / culture |
| 18 | 05 / 0 | HZ_STEAM_DREDGING (81; KT) | The lake that was pumped dry | pop 8 | gold / culture |
| 19 | 05 / 1 | STEAM_POWER (79; live) | The post at Holme Fen | pop 8 | gold / culture |
| 20 | 05 / 2 | HZ_STEAM_DREDGING (81; KT) | Filling the Back Bay | pop 8, coast | culture / gold |
| 21 | 05 / 3 | HYDROELECTRICITY (85; live) | South Fork | pop 8 | culture / Engineer |
| 22 | 05 / 4 | MODERN_SANITATION (83; live) | The river that runs backward | pop 8 | Engineer / culture |
| 23 | 06 / 0 | HZ_RIVER_BASIN_PLANNING (103; KT) | The law of the river | pop 10 | gold / Scientist |
| 24 | 06 / 1 | HZ_RIVER_BASIN_PLANNING (103; KT) | Levees only | pop 10 | Engineer / gold |
| 25 | 06 / 2 | HZ_SOIL_MECHANICS (101; KT) | The dam at San Francisquito | pop 10 | Scientist / gold |
| 26 | 06 / 3 | HZ_COASTAL_ENGINEERING (116; live) | The ship in the dike | pop 10, coast | Engineer / culture |
| 27 | 06 / 4 | HZ_RIVER_BASIN_PLANNING (103; KT) | Operation Noah | pop 10 | culture / Engineer |
| 28 | 06 / 5 | MODERN_SEISMOLOGY (107; live) | The mountain above the lake | pop 10 | Scientist / gold |
| 29 | 07 / 0 | ECOLOGICAL_ENGINEERING (125; live) | The sea that left | pop 12 | culture / gold |
| 30 | 07 / 1 | HZ_REWILDING (123; live) | Room for the river | pop 12 | culture / Engineer |

Per era 4 / 4 / 4 / 5 / 5 / 6 / 2, exactly the plan's layout. Full wording, effects and the status of each story:
`_work\stories_KE.tsv` and `python _work\gen_ke.py --table`.

## Against the plan: 2 replaced, 25 corrected (2 of them refocused), 3 kept

- **Replaced (the episode is already told in the live game):** n16 Riquet's reservoir -> **The seven locks of Rogny**
  (Briare Canal, 1604-1642, first summit canal with pound locks; same technology Canal Locks); n17 the Duke's canal ->
  **The Oder moved east** (Oderbruch, 1747-1753, von Haerlem and Euler; same technology River Regulation).
- **Refocused:** n26 the 1953 flood -> the river ship De Twee Gebroeders in the Groenendijk breach (the flood itself is
  told by the live Delta Works and by the trigger technology's own text); n8 Marib -> the repairs and the last breach
  (the Quran line belongs to the round-12 wonder).
- **Corrected** details in 25 stories (each listed in the status column and in `factcheck_KE.md`), e.g. Hammurabi's
  penalty (King's text), Eupalinos' error in decimetres, Charlemagne a king in 793, 1885 for "levees only", at least
  431 at St. Francis, 200,000 evacuated in 1995. Unconfirmed details were removed, not softened.
- Kept as planned: n3 (the Nile flood), n5 (Xerxes), n7 (Fucine) - sources added only.

## Technologies

- Round-12 thread technologies used (from KT's `tech_types_KT.tsv`, present at generation): EARTHEN_DAMS 34,
  DIVERSION_WEIRS 42, DIKES_AND_SLUICES 52, FLASH_LOCKS 59, RIVER_HYDRAULICS 69, RIVER_REGULATION 77, STEAM_DREDGING
  81, SOIL_MECHANICS 101, RIVER_BASIN_PLANNING 103. They do not exist in the game yet: the validator's 13 "unknown tech"
  errors are only about that. Re-run `gen_ke.py` after KT's final placement: eras and Types follow automatically, and
  the self-check fails if a story leaves its planned era.
- **Building with Nature:** KT now puts it in the Atomic era (column 117, the plan had Information 126). Atomic would
  then hold 7 stories, one more than the pacer's 6 ranks. Story 30 therefore lists two candidates and takes the first
  in the Information era: today the live `TECH_HZ_REWILDING` (column 123, fits: depoldering and floodplains given back).
  If KT moves Building with Nature back to Information, the generator switches back by itself.
- Live technologies used: IRRIGATION 27, WRITING 29, GEOMETRY 37, CANAL_SYSTEMS 41, ENGINEERING 48, CROP_ROTATION 50,
  HZ_CANAL_LOCKS 67, STEAM_POWER 79, MODERN_SANITATION 83, HYDROELECTRICITY 85, MODERN_SEISMOLOGY 107,
  HZ_COASTAL_ENGINEERING 116, HZ_REWILDING 123, ECOLOGICAL_ENGINEERING 125 - all after the cut-off column 26.

## For batch KP (the pacer)

- Every trigger carries `<PythonCanDo>hzWorldwrightStoryTurn</PythonCanDo>`. The engine looks the name up as a function
  of `CvRandomEventInterface` (CvPlayer.cpp 21464-21466, `Cy::call<bool>(PYRandomEventModule, getPythonCanDo())`), so
  a dotted `HzWorldwright.storyTurn` would never be found. KP must add the wrapper, as round 11 did
  (`CvRandomEventInterface.py` 7248 `hzGrandeurStoryTurn` -> `HzGrandeur.storyTurn`):
  `def hzWorldwrightStoryTurn(argsList): import HzWorldwright; return HzWorldwright.storyTurn(argsList)` (with the
  same try / log-once / return False guard). Until then the validator reports 30 R11-P1-type errors (expected).
- Data: `stories_KE.tsv` (`trigger era rank thread tech`, thread = KE). Ranks 0..n-1 per era, at most 6 (Atomic has
  6), so round 11's contract fits: period 48, spacing 8.
- **Shift:** the residues mod 8 already taken are 0 (round 7), 4 (round 8), 2 (round 11 `STORY_SHIFT 2`). Proposal:
  `STORY_SHIFT = 6` for KE, so a KE story never opens on the same turn as a story of rounds 7, 8 or 11.
- Unplaced trigger -> never fires (round 11's safe failure), as `HzGrandeur.storyTurn` does.

## For other batches / the coordinator

- Round-12 wonder texts (author of `wonders.tsv` rows): avoid retelling KE's episodes in full - Zhengguo Canal: the
  spy episode (KE n6); Marib Dam: the repairs of 450 / 543 / 557 (KE n8; the Quran line is left to the wonder);
  Bedford Level: the riots and the Fen Tigers (KE n15); Rhine-Main-Danube Canal: one clause on Charlemagne is fine
  (KE n9 tells the ditch).
- Art: 30 requests in `art_KE.tsv` (scenes without text, flags or portraits; the generator refuses those words).
- Nothing blocking. Decisions taken by the author (no ruling needed unless the coordinator disagrees): the two
  replacements; Rewilding as the Information-era fallback for story 30; production = a free Engineer (events have no
  one-off production tag; `CvEventInfo::read`, CvInfos.cpp 23582 ff., lists none).

## Checks (last run, 2026-12-01)

- `python _work\gen_ke.py`: self-check OK (30 stories, 60 events, 120 keys; per era 4/4/4/5/5/6/2; all choices of two
  kinds, one free; envelopes; ASCII; words).
- `python tools\validate_r11.py staging\KE`: ERRORS 44, WARNINGS 0 - all round-only: 30 x hook
  `hzWorldwrightStoryTurn` not yet defined (KP), 13 x round-12 technologies not yet staged (KT), 1 x R11-F1 (KE is not
  in round 11's batch registry). Output in `_work\validate_out.txt`.
- `python tools\names_r11.py --exact <all 90 Types>`: all free (exit 0). Text keys and Types searched in every XML of
  the live game and of staging: none used elsewhere. The three XML files parse.
