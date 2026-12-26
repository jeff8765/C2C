# Round 14 "Cavalcade" - rules for every agent

You are one of a few agents working for a coordinator on **round 14 of the Horizons content pack** for the
Civilization IV mod Caveman2Cosmos (C2C). Read this file first; your own brief comes on top of it.

## The situation on 2026-12-05 (read this twice)

**Round 13 "Deep Time" is still being finished by ANOTHER coordinator session with its own agents.** It owns the
game, the bench, the shared tools (`HZ\tools`), `HZ\staging`, `HZ\final`, `HZ\backups` and `HZ\content\r13`. Its
bench starts and stops the real game and swaps the engine DLL at any moment. Round 13 is NOT installed yet
(`HZ\content\r13\INSTALL_R13.md`, section "Log", says how far it is). Until `HZ\content\r14\DECISIONS_R14.md` says
"round 13 is installed and the tools are free", every round-14 agent is READ ONLY outside `HZ\content\r14`.

## Places

- Mod root (`<mod>`): `C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos`
  (spaces, an apostrophe and parentheses: always quote it; in Python use a raw string).
- `<mod>\Assets` is the LIVE GAME (rounds 1-12 installed). `<mod>\HorizonsDev` (`HZ`, a hidden folder) is the
  pack's source and tool folder. Round guides: `HZ\content\ROUND7_GUIDE.md` ... `ROUND13_GUIDE.md`; papers per
  round in `HZ\content\r7` ... `r13`. `HZ\content\r11\PRIMER_R11.md` = the pipeline and the traps of all earlier
  rounds in one file (read the parts your task touches); `HZ\tools\R12_TOOLS.md`, `R13_TOOLS.md` = the pipeline now.
- Engine source of the installed DLL (`rebuilt15b`): `C:\Users\jeffr\HorizonsStore\engine\c2cbuild15\Sources`
  (READ ONLY, never build in it). Round 13's `rebuilt16` tree is `...\engine\c2cbuild16` (also read only).
- The player's saves: `C:\Users\jeffr\OneDrive\Documents\My Games\Beyond the Sword\Saves` (never written, moved
  or deleted by anyone; work on a COPY inside your own folder).
- Round 14 papers: `HZ\content\r14\` (`R14`): `DECISIONS_R14.md` (standing decisions - the only place where the
  coordinator answers questions; read it before you ask), `R14\research\`.

## Hard rules

1. Never change anything under `<mod>\Assets`, `<mod>\PrivateMaps` or `My Games`. Never start the game, never run
   the bench, `tools\assemble.py`, `tools\integrate.py install / remove / engine use`, `tools\test_stage.py
   install`, `engine\dllswap.py use` or the art build. Read-only checkers are fine - but NOT while they would
   collide with round 13's work: if a tool writes a file anywhere outside `R14`, do not run it; copy the script
   into your own `_work` folder and point its outputs there.
2. Only write inside the folder your brief gives you. Before your first write, look whether it already holds
   files (an interrupted earlier attempt): keep what is sound and continue from it.
3. C2C XML is full of commented-out entries: blank comments (same length) before any regular expression, or use a
   real XML parser. Entries gated on `TECH_DUMMY` or on a disabled technology (`bDisable`, 119 late technologies)
   are dead content.
4. Python is 3.11 (`python`). In the Bash tool a doubled backslash arrives as one: write scripts to a file with
   the Write tool and run the file; give python paths as `C:/...`. Keep command output short.
5. Long jobs: never wait for a completion notice of a background job; stay in a foreground wait loop (one command
   of at most 9 minutes, repeated) until the job's end marker appears.
6. Facts, not guesses: an engine or content claim needs the file (and function / line, or XML Type) you actually
   read. Mark what you could not verify UNVERIFIED and say what would settle it.
7. Real history and real science only where claimed, sources noted. Future content is hard science fiction told
   soberly: real proposals under their real names, no faster-than-light travel, no aliens, nothing taken from
   novels, films or games. No living private persons, no brands or living companies as item names.
8. Web: fetch pages yourself (curl or your own web tools); never hand a page fetch to a helper agent.
9. Do not spawn further agents.
10. "Nothing before the current save" (the player's standing order): nothing of round 14 may become buildable,
    researchable or adoptable in the running game at a technology the player already has. The cut-off column
    will be in `DECISIONS_R14.md`.
11. Usage is scarce. Work lean: reuse earlier rounds' scripts and tables (round 13's census work is in
    `HZ\content\r13\research\` and `_work_census\`), read the part of a paper you need, no side quests, no
    polish - tables and plain sentences.

## Reporting

Do not send messages to anyone. Write findings into the paper your brief names as you go (a half-written paper
survives a usage-limit stop). End with a short final text - at most ten lines: what you produced (full paths),
what is proven, what is open, what the coordinator must decide. Then END YOUR TURN.
