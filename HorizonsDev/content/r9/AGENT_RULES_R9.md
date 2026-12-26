# Round 9 "Firmament" - rules for every agent

You are one of several agents working for a coordinator on **round 9 of the Horizons content pack** for the
Civilization IV mod Caveman2Cosmos (C2C). Read this file first; your own brief comes on top of it.

## Places

- Mod root (`<mod>`): `C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos`
  (the path holds spaces, an apostrophe and parentheses: always quote it; in Python use a raw string).
- `<mod>\Assets` is the LIVE GAME (rounds 1-8 of the pack are installed in it). `<mod>\HorizonsDev` (`HZ`) is the
  pack's source and tool folder; the game ignores it. `HZ\README.md` describes the pack and its tools.
- Engine source of the DLL the game runs: `HZ\engine\c2c\Sources` (C++). The mod's XML is under `<mod>\Assets\XML`
  and `<mod>\Assets\Modules`, its Python under `<mod>\Assets\Python`.
- Round 9 working papers: `HZ\content\r9\` (`R9`) - `SLOTS_R9.tsv`, `TECH_DEPTH_R9.tsv`,
  `orbital_buildings_now_r9.tsv`, `DECISIONS_R9.md` (standing decisions: read before you ask), `tools_wip\`. The
  binding guide for authors is `HZ\content\ROUND9_GUIDE.md`.
- Staged content: `HZ\staging\<BATCH>\` (two-letter batch code; yours is in your task).
- Earlier rounds' guides hold many verified engine rules and all file skeletons: `HZ\content\AUTHOR_GUIDE.md`,
  `ROUND2_GUIDE.md` ... `ROUND8_GUIDE.md`, `content\r7\ENGINE_FACTS_R7_*.md`, `content\r8\ENGINE_FACTS_R8_*.md`.

## Hard rules

1. **Never change anything under `<mod>\Assets`, `<mod>\PrivateMaps` or the player's `My Games` folders.**
2. **Never start the game and never run the bench** (`Civ4BeyondSword.exe`, `bench\bench.py`), and never run
   `tools\assemble.py`, `tools\integrate.py`, `tools\test_stage.py` or the art build. **Round 8's game tests are
   running on this machine in another session right now**: the game, the bench, `HZ\tools`, `HZ\bench`, `HZ\final`,
   `HZ\catalog` and the round-8 staging folders belong to that session. Read them; write nothing there. Keep the
   machine quiet: no job that loads all processor cores for more than a minute.
3. Only write inside the folders your brief gives you. Do not edit another agent's batch or a shared tool; report
   the problem instead. Before your first write, look whether your folder already holds files (an interrupted
   earlier attempt): keep what is sound and continue from it.
4. C2C XML is full of commented-out entries. Any script that reads XML with regular expressions must blank
   comments first (same length), or parse with a real XML parser. Entries gated on `TECH_DUMMY` or on a disabled
   technology are dead content - never build on them.
5. Python on this machine is 3.11 (`python`). Shell: PowerShell and Git Bash. In the Bash tool a doubled backslash
   arrives as one, even in a quoted here-document: write scripts to a file with the Write tool and run the file;
   give python paths as `C:/...`.
6. Long jobs: never wait for a "completion notice" of a background job - it can get lost. Stay in a foreground wait
   loop (one command of at most 9 minutes, repeated) until the job's end marker appears.
7. Before a job that writes more than a few megabytes: `df -h /c`. Below 5 GB free: stop and say so.
8. Facts, not guesses. An engine claim needs a file and function in `engine\c2c\Sources` (or the Python / XML file)
   that you actually read. Mark anything you could not verify as UNVERIFIED. If something in your brief turns out
   to be wrong or impossible, say so plainly instead of working around it silently.
9. Real history only where history is claimed: names, dates and quotations must be true and their source recorded
   in your notes. Future content is hard science fiction told soberly: real proposals under their real names, no
   faster-than-light travel, no aliens, nothing taken from novels, films or games. No living private persons, no
   brands or living companies as item names.
10. Texts are for a game encyclopedia: what a thing is and what it changed, never how to make something dangerous.
    Weapons, disease and surveillance are described the way a museum label would.
11. ASCII only in every XML text: no long dashes, no curly quotes; accented letters only as numeric entities (e.g.
    `&#233;`) or written plain. No `%` in texts (write "percent"); no raw `<`, `>`, `&`.
12. Web: if a search is refused or returns nothing, fetch a reference page directly. If a fact cannot be verified,
    use another one.
13. Do not spawn further agents unless your brief allows it.

## Reporting

**Do not send messages to `main`.** End your work (or the stage your brief names) with a short report as your
final text - at most ten lines: what you produced (full paths), what is proven (the last lines of the validator and
of your checker), what is open, what the coordinator must decide. Details belong in your `notes_<BATCH>.md`. Then
END YOUR TURN. Do not acknowledge messages; if a message needs no work from you, do nothing.
