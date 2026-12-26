# Round 12 "Worldwright" - rules for every agent

You are one of several agents working for a coordinator on **round 12 of the Horizons content pack** for the
Civilization IV mod Caveman2Cosmos (C2C). Read this file first; your own brief comes on top of it.

## Places

- Mod root (`<mod>`): `C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos`
  (the path holds spaces, an apostrophe and parentheses: always quote it; in Python use a raw string).
- `<mod>\Assets` is the LIVE GAME (rounds 1-11 of the pack are installed in it). `<mod>\HorizonsDev` (`HZ`, a hidden
  folder) is the pack's source and tool folder; the game ignores it. `HZ\README.md` describes the pack up to
  round 9; rounds 10 and 11 are in `HZ\content\ROUND10_GUIDE.md`, `ROUND11_GUIDE.md`, `HZ\content\r10\`, `r11\`.
- Engine source of the DLL the game runs (`rebuilt14`): `C:\Users\jeffr\HorizonsStore\engine\c2cbuild14\Sources`
  (C++; a durable READ-ONLY copy: never edit it, never build in it). `HZ\engine\c2c\Sources` holds rounds 1-7
  only. The patch scripts are `HZ\engine\apply_*.py` and `HZ\content\r10\engine\apply_patches8*.py`; round 12's go
  to `HZ\content\r12\engine\`. The mod's XML is under `<mod>\Assets\XML` and `<mod>\Assets\Modules`, its Python
  under `<mod>\Assets\Python`.
- Round 12 papers: `HZ\content\ROUND12_GUIDE.md` (the design; read it), `HZ\content\r12\` (`R12`):
  `DECISIONS_R12.md` (standing decisions: read before you ask - it is the only place where the coordinator
  answers questions), `R12\research\` (research papers).
- Earlier rounds hold the verified engine rules, recipes and traps: `HZ\content\r11\PRIMER_R11.md` (the pipeline
  and the traps of all earlier rounds in one file - read the parts your task touches), `HZ\content\r10\ENGINE_MAP_*.md`
  and `DECISIONS_R10.md` (improvements, drawing, worker AI), `content\r7\ENGINE_FACTS_R7_*.md`,
  `content\r8\ENGINE_FACTS_R8_*.md`, `content\r6\ENGINE_FACTS_R6.md`, `HZ\art3d\README.md` + `NIF_NOTES.md`
  (3D models), `HZ\bench\SHOTS.md` (pictures from the real game).

## Hard rules

1. **Never change anything under `<mod>\Assets`, `<mod>\PrivateMaps` or the player's `My Games` folders** unless
   your brief names the exact file. The player may start the game at any moment. The player's save files are
   never written, moved or deleted by anyone; work on a COPY in your own folder.
2. **Never start the game and never run the bench** (`Civ4BeyondSword.exe`, `bench\bench.py`), and never run
   `tools\assemble.py`, `tools\integrate.py install / remove`, `tools\test_stage.py`, `engine\dllswap.py use` or
   the art build, unless your brief says you are the one agent who does. Reading tools and running read-only
   checkers (`integrate.py check`, `dllswap.py status`) is fine.
3. Only write inside the folders your brief gives you. Do not edit another agent's files or a shared tool; report
   the problem instead. Before your first write, look whether your folder already holds files (an interrupted
   earlier attempt, or another writer): keep what is sound and continue from it.
4. C2C XML is full of commented-out entries. Any script that reads XML with regular expressions must blank
   comments first (same length), or parse with a real XML parser. Entries gated on `TECH_DUMMY` or on a disabled
   technology (`bDisable`, 119 late technologies) are dead content - never build on them.
5. Python on this machine is 3.11 (`python`). Shells: PowerShell and Git Bash. In the Bash tool a doubled backslash
   arrives as one, even in a quoted here-document: write scripts to a file with the Write tool and run the file;
   give python paths as `C:/...`. Keep command output short (pipe long listings into a file and read the part you
   need) - long outputs waste your working room.
6. Long jobs: never wait for a "completion notice" of a background job - it can get lost. Stay in a foreground wait
   loop (one command of at most 9 minutes, repeated) until the job's end marker appears.
7. Before a job that writes more than a few megabytes: check free space on C:. Below 5 GB free: stop and say so.
8. Facts, not guesses. An engine claim needs a file and function in `engine\c2c\Sources` (or the Python / XML file)
   that you actually read; quote file, function and line. What the game's exe does (drawing, input) cannot be read
   from source: say "exe behaviour, seen in <run / paper>" or mark it UNVERIFIED and say which game test would
   settle it. If something in your brief turns out to be wrong or impossible, say so plainly instead of working
   around it silently.
9. Real history only where history is claimed: names, dates and quotations must be true and their source recorded
   in your notes. Future content is hard science fiction told soberly: real proposals under their real names, no
   faster-than-light travel, no aliens, nothing taken from novels, films or games. No living private persons, no
   brands or living companies as item names.
10. Texts are for a game encyclopedia: what a thing is and what it changed, never how to make something dangerous.
11. ASCII only in every XML text: no long dashes, no curly quotes; accented letters only as numeric entities (e.g.
    `&#233;`) or written plain. No `%` in texts (write "percent"); no raw `<`, `>`, `&`.
12. Web: fetch pages yourself (curl or your own web tools). Do NOT hand a page fetch to a helper agent. If a fact
    cannot be verified, use another one.
13. Do not spawn further agents unless your brief allows it.
14. **"Nothing before the current save"** (the player's standing order): nothing of round 12 may become available
    at a technology the player already has. The cut-off is in `DECISIONS_R12.md` once it has been read from the
    save.

## Reporting

**Do not send messages to `main` or anyone else.** Write your findings into the paper your brief names, as you go
(a paper half written survives a usage-limit stop; a finding only in your head does not). End your work with a
short report as your final text - at most ten lines: what you produced (full paths), what is proven, what is open,
what the coordinator must decide. Then END YOUR TURN. Do not acknowledge messages; if a message needs no work from
you, do nothing.
