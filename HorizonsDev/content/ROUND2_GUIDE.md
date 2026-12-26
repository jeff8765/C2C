# Horizons, round 2 — guide for content authors

You are adding content to **Caveman2Cosmos (C2C)**, a very large Civilization IV: Beyond the Sword mod, as part of an
add-on module called **Horizons**. Round 1 (206 buildings and wonders, 14 trade goods, 35 events, 8 units, guide pages)
is installed and loads cleanly in the game. Round 2 widens the pack "across eras and aspects of the game".

## Paths

| what | where |
|---|---|
| mod root (`MOD`) - **read-only for you** | `C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos` |
| toolchain root (`HZ`) | `MOD\HorizonsDev` |
| your output folder | `HZ\staging\<BATCH>\` (create it; write nothing outside it except where your brief says so) |
| validator | `python "HZ\tools\hz_validate.py" "HZ\staging\<BATCH>"` and, before you report, the whole tree: `python "HZ\tools\hz_validate.py" "HZ\staging"` |
| round-1 guide (file skeletons, naming, text rules - still binding) | `HZ\content\AUTHOR_GUIDE.md` (where it says `S\...` read `HZ\...`) |
| what the review changed in round 1 and why (read the last section) | `HZ\staging\REVIEW_LOG.md` |
| round-1 content to imitate | `HZ\staging\<HP HA HC HR HI HT HN HL IG RS EV UN PD>\` |
| survey of the mod (all buildings, names, techs, per-era statistics) | `HZ\survey\` (`buildings_all.tsv`, `all_building_names.txt`, `summary.txt`, `tech_coverage.tsv`) |
| the game's DLL source for this exact build (v44.BETA.8419) - the final authority on what a tag does | `HZ\engine\c2c\Sources\` (`CvInfos.cpp`, `CvBuildingInfo.cpp`, `CvUnitInfo.cpp`, `CvPlayer.cpp`, `CvCity.cpp`, `CvXMLLoadUtility*.cpp` ...) |
| hard-won facts about this mod's engine | `C:\Users\jeffr\.claude\projects\C--Program-Files--x86--Steam-steamapps-common-Sid-Meier-s-Civilization-IV-Beyond-the-Sword-Beyond-the-Sword-Mods-Caveman2Cosmos\memory\` : `horizons-pack.md` ("Engine facts"), `c2c-xml-validation-gotchas.md`, `c2c-event-authoring-gotchas.md` |

Core XML lives under `MOD\Assets\XML\` (large files: search them, do not read them whole; they are full of
commented-out entries - never copy from inside `<!-- -->`). Game text is under `MOD\Assets\XML\GameText\`.

## Ground rules

* **Do not launch the game, Steam or any other GUI program, and do not touch anything under `Documents\My Games`.**
  The coordinator runs the in-game load tests after integration. Your work still has to be right by construction:
  copy the shape of content that is live in the mod and pass the validator with `ERRORS: 0`.
* Do not edit files under `MOD\Assets`. If your content needs a change to an existing core file (for example adding a
  leader to an existing civilization), describe the exact change in your notes file; the installer applies it with a
  backup.
* File names: `HZ\staging\<BATCH>\Modules\Horizons\Horizons_<BATCH>_<suffix>.xml` where `<suffix>` is the same suffix the
  core file of that kind uses (`CIV4BuildingInfos.xml`, `CIV4EventInfos.xml`, `CIV4EventTriggerInfos.xml`,
  `CIV4UnitInfos.xml`, `CIV4LeaderHeadInfos.xml`, `CIV4CivilizationInfos.xml`, `CIV4ProjectInfo.xml`,
  `CIV4ArtDefines_Unit.xml` ...). The game loads module files by that suffix. Text goes to
  `HZ\staging\<BATCH>\XML\GameText\Modules\Horizons\Horizons_<BATCH>_CIV4GameText.xml`.
* Every new `Type` carries `_HZ_` after its class prefix (`BUILDING_HZ_`, `UNIT_HZ_`, `EVENT_HZ_`, `EVENTTRIGGER_HZ_`,
  `LEADER_HZ_`, `CIVILIZATION_HZ_`, `PROJECT_HZ_` ...). English names must not collide with any existing name, including
  round 1 (`HZ\tools\hz_names.json`, `HZ\survey\all_building_names.txt`).
* ASCII only in every file. No `%` in text (write "percent"). No `<`, `>`, `&` in text.
* Only tags and nesting that live content of the same kind already uses (the validator enforces "used at least twice").
  A tag you have not seen explained by the DLL source or by two live examples is a tag you do not use.
* Stay inside the envelope of same-era live content. When unsure, be slightly weaker.
* Art: **you do not paint.** Buildings, wonders, units and projects reference art defines that the art step generates
  (see the round-1 guide for the naming). List what has to be painted in
  `HZ\staging\<BATCH>\art_requests_<BATCH>.tsv` with the columns
  `id<TAB>kind<TAB>title<TAB>subject<TAB>notes` where `kind` is one of `icon` (64x64 button), `splash` (720x480 wonder /
  project screen), `event` (256x256 event picture), `portrait` (352x452 leader picture), `flag` (civilization flag
  emblem), `id` is the lower-case Type without its class prefix (e.g. `hz_newgrange`), `subject` is two or three
  sentences telling a painter what to show (the real thing: shape, materials, setting, time of day), and `notes` gives
  palette or style hints. Be concrete: the painter has never heard of your subject.
* Machine quirks: starting processes is slow (prefer Grep / Read over shell loops, batch your work); Bash here-documents
  mangle backslashes, so put any script that contains backslashes or regular expressions in a file with the Write tool
  and run the file; Windows console output needs `PYTHONIOENCODING=utf-8` for non-ASCII; do not `cd` and stay there.

## What to hand back

`HZ\staging\<BATCH>\notes_<BATCH>.md` (design decisions, anything uncertain, any core-file change the installer must
make), the art request file, and a compact final message: file paths, the validator's summary lines for your batch and
for the whole tree, a table of what you made (name, kind, era or tech, one-line effect), and an honest list of what you
are not sure about. Say plainly if something was skipped or does not validate.
