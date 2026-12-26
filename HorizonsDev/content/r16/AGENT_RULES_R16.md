# Round 16 "Sunward" - rules for every agent

You are one of a few agents working for a coordinator on **round 16 of the Horizons content pack** for the
Civilization IV mod Caveman2Cosmos (C2C). Read this file first; your own brief comes on top of it.

## The situation on 2026-12-07

Rounds 1-15 are INSTALLED in the live game (round 15 "The Long Voyages" + patches 15.1 / 15.2; engine
`rebuilt18`; tech tree 1,485 enabled technologies in 188 columns, weave generation r15; map script C2C_Sol v4).
All earlier rounds are closed. The game was closed and the state clean at 2026-12-07 when this round began
(`integrate.py check --dll rebuilt18` exit 0, no test stage). The reference fingerprint of the live game is
`HZ\content\r15\tools\_stageb\fp\after_p152.json`.

Round 16 makes the Dyson Swarm - today a handful of city buildings and a victory - something that is BUILT ON
THE MAP around the Sun and that plays. `R16\DECISIONS_R16.md` holds the order and the shape.

## Places

- Mod root (`<mod>`): `C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos`
  (spaces, an apostrophe and parentheses: always quote it; in Python use a raw string).
- `<mod>\Assets` is the LIVE GAME (rounds 1-15). `<mod>\HorizonsDev` (`HZ`, a hidden folder) is the pack's source
  and tool folder. Round guides: `HZ\content\ROUND7_GUIDE.md` ... `ROUND15_GUIDE.md`; papers per round in
  `HZ\content\r7` ... `r15`. `HZ\content\r11\PRIMER_R11.md` = the pipeline and the traps of the earlier rounds in
  one file (read the parts your task touches); `HZ\content\r15\R15_TOOLS.md`, `INSTALL_R15.md` = the pipeline now.
- Engine source of the installed DLL (`rebuilt18`): look in `HZ\content\r14\ENGINE_R18.md` for the source tree's
  place under `C:\Users\jeffr\HorizonsStore\engine\` (READ ONLY, never build in it).
- The player's saves: `C:\Users\jeffr\OneDrive\Documents\My Games\Beyond the Sword\Saves` (never written, moved
  or deleted by anyone; work on a COPY inside your own folder).
- Round 16 papers: `HZ\content\r16\` (`R16`): `DECISIONS_R16.md` (standing decisions - the only place where the
  coordinator answers questions; read it before you ask), `R16\research\`, `R16\plan\`.
- The coordinator's memory notes (facts proven in earlier rounds; read the ones your task touches):
  `C:\Users\jeffr\.claude\projects\C--Program-Files--x86--Steam-steamapps-common-Sid-Meier-s-Civilization-IV-Beyond-the-Sword-Beyond-the-Sword-Mods-Caveman2Cosmos\memory\`
  (`MEMORY.md` is the index; READ ONLY).

## Hard rules

1. Never change anything under `<mod>\Assets`, `<mod>\PrivateMaps` or `My Games`. Never start the game, never run
   the bench, `tools\assemble.py`, `tools\integrate.py install / remove / engine use`, `tools\test_stage.py
   install`, `engine\dllswap.py use`, `engine\verify_dll.py` or the art build. Read-only checkers are fine; if a
   tool writes a file anywhere outside `R16`, do not run it: copy the script into your own `_work` folder and
   point its outputs there. (ONE agent at a time is the game's owner; its brief lifts this rule for it by name.)
2. Only write inside the folder your brief gives you. Before your first write, look whether it already holds
   files (an interrupted earlier attempt): keep what is sound and continue from it.
3. C2C XML is full of commented-out entries: blank comments (same length) before any regular expression, or use a
   real XML parser. Entries gated on `TECH_DUMMY` or on a disabled technology (`bDisable`, 119 late technologies)
   are dead content.
4. Python is 3.11 (`python`) for tools; the GAME's Python is 2.4 (no `with`, no conditional expressions, no
   `any` / `all`, `except X, e`). In the Bash tool a doubled backslash arrives as one: write scripts to a file with
   the Write tool and run the file; give python paths as `C:/...`. Keep command output short.
5. Long jobs: never wait for a completion notice of a background job; stay in a foreground wait loop (one command
   of at most 9 minutes, repeated) until the job's end marker appears.
6. Facts, not guesses: an engine or content claim needs the file (and function / line, or XML Type) you actually
   read. Mark what you could not verify UNVERIFIED and say what would settle it.
7. Truth: real physics and real proposals under their real names, with the status the sources give today (Dyson
   1960, statites, solettas, laser sails, the dismantling of Mercury as a published thought experiment ...).
   Hard science fiction told soberly: no faster-than-light anything, no aliens, nothing taken from novels, films
   or games. No living private persons, no brands or privately funded programmes as item names.
8. Web: fetch pages yourself (curl or your own web tools); never hand a page fetch to a helper agent.
9. Do not spawn further agents.
10. No file of an older round is edited by round 16's install, and removing round 16 must need no change in an
    older round's files. The live swarm content (the July 2026 endgame edits in the Pepper2000 module, round 8's
    batch DS) is changed, where it must change, from round 16's OWN files in a way that removal undoes.
11. The player's rule for anything that changes the map: a city is never stranded or harmed - no city plot and
    none of the eight plots around a city is ever changed, and what changes is under the player's control
    (memory note `map-changes-never-strand-cities.md`).
12. Usage is scarce. Work lean: reuse earlier rounds' scripts and tables, read the part of a paper you need, no
    side quests, no polish - tables and plain sentences.

## Reporting

Do not send messages to anyone. Write findings into the paper your brief names as you go (a half-written paper
survives a usage-limit stop). End with a short final text - at most ten lines: what you produced (full paths),
what is proven, what is open, what the coordinator must decide. Then END YOUR TURN.
