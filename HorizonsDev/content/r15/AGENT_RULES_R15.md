# Round 15 "The Long Voyages" - rules for every agent

You are one of a few agents working for a coordinator on **round 15 of the Horizons content pack** for the
Civilization IV mod Caveman2Cosmos (C2C). Read this file first; your own brief comes on top of it.

## The situation on 2026-12-06 (read this twice)

Rounds 1-14 are INSTALLED in the live game (round 14 "Cavalcade" since 06:06 today; engine `rebuilt16`; tech
tree 1,476 technologies in 188 columns, weave generation r14). **Round 14 is not closed yet:** its bench agent
(`r14-bench`) owns the game and swaps the engine DLL for tests of `rebuilt17` / `rebuilt18`; its engine agent
builds in `C:\Users\jeffr\HorizonsStore\engine\c2cbuild17`. Until `HZ\content\r15\DECISIONS_R15.md` says "the
tools and the game are round 15's", every round-15 agent is READ ONLY outside `HZ\content\r15`.

## Places

- Mod root (`<mod>`): `C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos`
  (spaces, an apostrophe and parentheses: always quote it; in Python use a raw string).
- `<mod>\Assets` is the LIVE GAME (rounds 1-14). `<mod>\HorizonsDev` (`HZ`, a hidden folder) is the pack's source
  and tool folder. Round guides: `HZ\content\ROUND7_GUIDE.md` ... `ROUND14_GUIDE.md`; papers per round in
  `HZ\content\r7` ... `r14`. `HZ\content\r11\PRIMER_R11.md` = the pipeline and the traps of the earlier rounds in
  one file (read the parts your task touches); `HZ\content\r14\R14_TOOLS.md`, `INSTALL_R14.md` = the pipeline now.
- Engine source of the installed DLL (`rebuilt16`): `C:\Users\jeffr\HorizonsStore\engine\c2cbuild16\Sources`
  (READ ONLY, never build in it; never touch `c2cbuild17`).
- The player's saves: `C:\Users\jeffr\OneDrive\Documents\My Games\Beyond the Sword\Saves` (never written, moved
  or deleted by anyone; work on a COPY inside your own folder).
- Round 15 papers: `HZ\content\r15\` (`R15`): `DECISIONS_R15.md` (standing decisions - the only place where the
  coordinator answers questions; read it before you ask), `R15\research\`, `R15\plan\`.
- The coordinator's memory notes (facts proven in earlier rounds; read the ones your task touches):
  `C:\Users\jeffr\.claude\projects\C--Program-Files--x86--Steam-steamapps-common-Sid-Meier-s-Civilization-IV-Beyond-the-Sword-Beyond-the-Sword-Mods-Caveman2Cosmos\memory\`
  (`MEMORY.md` is the index; READ ONLY).

## Hard rules

1. Never change anything under `<mod>\Assets`, `<mod>\PrivateMaps` or `My Games`. Never start the game, never run
   the bench, `tools\assemble.py`, `tools\integrate.py install / remove / engine use`, `tools\test_stage.py
   install`, `engine\dllswap.py use`, `engine\verify_dll.py` or the art build. Read-only checkers are fine; if a
   tool writes a file anywhere outside `R15`, do not run it: copy the script into your own `_work` folder and
   point its outputs there.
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
7. Truth: real stars, real distances, real studies under their real names, with the status the sources give
   today (a candidate planet is called a candidate; a refuted one is not used). Hard science fiction told
   soberly: no faster-than-light travel or signalling, no aliens, nothing taken from novels, films or games. No
   living private persons, no brands or privately funded programmes as item names.
8. Web: fetch pages yourself (curl or your own web tools); never hand a page fetch to a helper agent.
9. Do not spawn further agents.
10. No file of an older round is edited by round 15's install, and removing round 15 must need no change in an
    older round's files (the tech file is re-cut by the weave tools - that is the one planned exception, as in
    every round with technologies).
11. Usage is scarce. Work lean: reuse earlier rounds' scripts and tables, read the part of a paper you need, no
    side quests, no polish - tables and plain sentences.

## Reporting

Do not send messages to anyone. Write findings into the paper your brief names as you go (a half-written paper
survives a usage-limit stop). End with a short final text - at most ten lines: what you produced (full paths),
what is proven, what is open, what the coordinator must decide. Then END YOUR TURN.
