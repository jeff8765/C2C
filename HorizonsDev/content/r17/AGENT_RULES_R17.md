# Round 17 "Mosaic" - rules for every agent

You are one of a few agents working for a coordinator on **round 17 of the Horizons content pack** for the
Civilization IV mod Caveman2Cosmos (C2C). Read this file first; your own brief comes on top of it.

## The situation on 2026-12-19

Rounds 1-16 are INSTALLED in the live game (round 16 "Sunward" + patch 16.1, the building raise of 2026-12-13,
engine `rebuilt21`; 1,485 enabled technologies in 188 columns, weave generation r15; map script C2C_Sol v5). All
earlier rounds are closed, the game is closed, no test stage is in place.

The player asked (2026-12-19): "Can you extend the mod with a new version, some techs don't have many worthwhile
buildings and wonders, we should add them!" Round 17 gives every technology that unlocks fewer than two worthwhile,
generally buildable buildings or wonders enough new ones to reach two: about 330 buildings, National Wonders and
World Wonders on 263 technologies of every era. NOTHING ELSE: no technologies, units, civics, events, Python,
engine or map work. `R17\DECISIONS_R17.md` holds the shape and every ruling.

## Places

- Mod root (`<mod>`): `C:\Users\jeffr\Downloads\Caveman2Cosmos` (the real folder since 2026-12-11; the Steam
  `...\Mods\Caveman2Cosmos` path is a junction to it - use the Downloads path, it has no apostrophe).
- `<mod>\Assets` is the LIVE GAME. `<mod>\HorizonsDev` (`HZ`, a hidden folder) is the pack's source and tool folder.
  `HZ\content\r11\PRIMER_R11.md` = the pipeline and the traps of the earlier rounds in one file (read the parts
  your task touches). Round 14 "Cavalcade" (`HZ\content\r14`, guide `HZ\content\ROUND14_GUIDE.md`) is the model
  for this round: its Part II infill batches ZI ZJ ZK ZL ZM ZN and its dated wonders ZP-ZU, mirrored in
  `HZ\staging\<code>`.
- Round 17 papers: `HZ\content\r17\` (`R17`): `DECISIONS_R17.md` (standing decisions - the only place where the
  coordinator answers questions; read ALL of it before you start and again before you hand back),
  `BATCHES_R17.tsv`, `research\thin_techs_r17.tsv` (THE PLAN: one row per thin technology with its batch and how
  many items it needs), `research\tech_density_r17.tsv` (every live technology), `R17_TOOLS.md` (commands).
- Staging of this round: `R17\staging\<B>\` - never `HZ\staging` (the tools agent mirrors it at the end).
- Engine source of the installed DLL: `C:\Users\jeffr\HorizonsStore\engine\c2cbuild21` (READ ONLY, never build).
- The player's saves: `C:\Users\jeffr\OneDrive\Documents\My Games\Beyond the Sword\Saves` (never written, moved
  or deleted by anyone; work on a COPY inside your own folder).
- The coordinator's memory notes (facts proven in earlier rounds; read the ones your task touches; READ ONLY):
  `C:\Users\jeffr\.claude\projects\C--Program-Files--x86--Steam-steamapps-common-Sid-Meier-s-Civilization-IV-Beyond-the-Sword-Beyond-the-Sword-Mods-Caveman2Cosmos\memory\`
  (`MEMORY.md` is the index; `c2c-xml-validation-gotchas.md` is the one every author and reviewer reads).

## Hard rules

1. Never change anything under `<mod>\Assets`, `<mod>\PrivateMaps` or `My Games`. Never start the game, never run
   the bench, `tools\assemble.py`, `tools\integrate.py install / remove / engine use`, `tools\test_stage.py
   install`, `engine\dllswap.py use`, `engine\verify_dll.py` or the art build (`art\build_art.py render / pack`).
   Read-only checkers are fine; if a tool writes a file anywhere outside `R17` (or, for painters, outside the art
   folders your brief names), do not run it: copy the script into your own `_work` folder and point its outputs
   there. (ONE agent at a time is the game's owner; its brief lifts this rule for it by name.)
2. Only write inside the folder your brief gives you. Before your first write, look whether it already holds
   files (an interrupted earlier attempt, or ANOTHER writer): keep what is sound and continue from it.
3. C2C XML is full of commented-out entries: blank comments (same length) before any regular expression, or use a
   real XML parser. Entries gated on `TECH_DUMMY` or on a disabled technology (`bDisable`) are dead content.
4. Python is 3.11 (`python -B`) for tools. In the Bash tool a doubled backslash arrives as one: write scripts to a
   file with the Write tool and run the file; give python paths as `C:/...`. Keep command output short.
5. Long jobs: never wait for a completion notice of a background job; stay in a foreground wait loop (one command
   of at most 9 minutes, repeated) until the job's end marker appears.
6. Facts, not guesses: an engine or content claim needs the file (and function / line, or XML Type) you actually
   read. Mark what you could not verify UNVERIFIED and say what would settle it.
7. Truth: real history, real crafts, real science under their real names and dates. A World Wonder is a real
   monument, work or feat. No faster-than-light anything, no aliens, nothing taken from novels, films or games.
   No living private persons, no brands or living companies as item names (a public museum, library, university
   or observatory is allowed). Living faiths and peoples with respect; museum-label tone for weapons, crime,
   disease and waste.
8. Web: fetch pages yourself (curl or your own web tools, a few at a time - Wikipedia rate-limits bursts; use the
   REST summary / plain-text extract endpoints and keep the fetched text under your `_work\src`). Never hand a
   page fetch to a helper agent.
9. Do not spawn further agents.
10. No file of an older round is edited by round 17, and removing round 17 must need no change in an older round's
    files. No existing Type is renamed, removed or re-homed: a save made before round 17 must load after it.
11. Usage is scarce. Work lean: reuse earlier rounds' scripts and tables, read the part of a paper you need, no
    side quests, no polish - tables and plain sentences.

## Reporting

Do not send messages to anyone. Write findings into the paper your brief names as you go (a half-written paper
survives a usage-limit stop). End with a short final text - at most ten lines: what you produced (full paths),
what is proven, what is open, what the coordinator must decide. Then END YOUR TURN.
