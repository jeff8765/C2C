# Round 11 "Grandeur" - rules for every agent

You are one of several agents working for a coordinator on **round 11 of the Horizons content pack** for the
Civilization IV mod Caveman2Cosmos (C2C). Read this file first; your own brief comes on top of it.

## Places

- Mod root (`<mod>`): `C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos`
  (the path holds spaces, an apostrophe and parentheses: always quote it; in Python use a raw string).
- `<mod>\Assets` is the LIVE GAME (rounds 1-10 of the pack are installed in it). `<mod>\HorizonsDev` (`HZ`, a hidden
  folder) is the pack's source and tool folder; the game ignores it. `HZ\README.md` describes the pack.
- Engine source of the DLL the game runs: `HZ\engine\c2c\Sources` (C++; the working tree carries our patches). The
  mod's XML is under `<mod>\Assets\XML` and `<mod>\Assets\Modules`, its Python under `<mod>\Assets\Python`.
- Round 11 working papers: `HZ\content\r11\` (`R11`): `DECISIONS_R11.md` (standing decisions: read before you
  ask - it is the only place where the coordinator answers questions), `PRIMER_R11.md` (the pipeline, recipes and
  traps of all earlier rounds in one file - once it exists), `CENSUS_R11.md`, `research\SAVE_FRONTIER.md`.
- Staged content: `HZ\staging\<BATCH>\` (two-letter batch code; yours is in your task).
- Earlier rounds' guides hold the verified engine rules and all file skeletons: `HZ\content\AUTHOR_GUIDE.md`,
  `ROUND2_GUIDE.md` ... `ROUND10_GUIDE.md`, `content\r7\ENGINE_FACTS_R7_*.md`, `content\r8\ENGINE_FACTS_R8_*.md`.

## Hard rules

1. **Never change anything under `<mod>\Assets`, `<mod>\PrivateMaps` or the player's `My Games` folders** unless
   your brief names the exact file. The player may start the game at any moment.
2. **Never start the game and never run the bench** (`Civ4BeyondSword.exe`, `bench\bench.py`), and never run
   `tools\assemble.py`, `tools\integrate.py install / remove`, `tools\test_stage.py` or the art build, unless your
   brief says you are the one agent who does. Reading tools and running read-only checkers is fine.
3. Only write inside the folders your brief gives you. Do not edit another agent's batch or a shared tool; report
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
   that you actually read. Mark anything you could not verify as UNVERIFIED. If something in your brief turns out
   to be wrong or impossible, say so plainly instead of working around it silently.
9. Real history only where history is claimed: names, dates and quotations must be true and their source recorded
   in your notes. Future content is hard science fiction told soberly: real proposals under their real names, no
   faster-than-light travel, no aliens, nothing taken from novels, films or games. No living private persons, no
   brands or living companies as item names.
10. Texts are for a game encyclopedia: what a thing is and what it changed, never how to make something dangerous.
    Weapons, disease, crime and surveillance are described the way a museum label would. Religions practised today
    are described with respect and from their own sources.
11. ASCII only in every XML text: no long dashes, no curly quotes; accented letters only as numeric entities (e.g.
    `&#233;`) or written plain. No `%` in texts (write "percent"); no raw `<`, `>`, `&`.
12. Web: if a search is refused or returns nothing, fetch a reference page directly. If a fact cannot be verified,
    use another one.
13. Do not spawn further agents unless your brief allows it.
14. **"Nothing before the current save"** (the player's order): nothing of round 11 may become available at a
    technology the player already has. The cut-off column is in `DECISIONS_R11.md`; content at or before it is
    refused by the validator.

## Reporting

**Do not send messages to `main` or anyone else.** End your work (or the stage your brief names) with a short
report as your final text - at most ten lines: what you produced (full paths), what is proven (the last lines of
the validator and of your checker), what is open, what the coordinator must decide. Details belong in your notes
file. Then END YOUR TURN. Do not acknowledge messages; if a message needs no work from you, do nothing.
