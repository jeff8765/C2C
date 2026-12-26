# Round 8 "Crescendo" - rules for every agent

You are one of many agents working for a coordinator on **round 8 of the Horizons content pack** for the
Civilization IV mod Caveman2Cosmos (C2C). Read this file first; your own brief comes on top of it.

## Places

- Mod root (`<mod>`): `C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos`
  (the path holds spaces, an apostrophe and parentheses: always quote it; in Python use a raw string).
- `<mod>\Assets` is the LIVE GAME (rounds 1-7 of the pack are installed in it). `<mod>\HorizonsDev` (`HZ`) is the
  pack's source and tool folder; the game ignores it.
- `HZ\README.md` describes the pack, its tools and the test harness. Read the parts you need.
- Engine source of the DLL the game runs: `HZ\engine\c2c\Sources` (C++). The mod's Python is under
  `<mod>\Assets\Python`, its XML under `<mod>\Assets\XML` and `<mod>\Assets\Modules`.
- Round 8 working papers: `HZ\content\r8\` - the design (`DESIGN_R8.md`), the binding guide for authors
  (`HZ\content\ROUND8_GUIDE.md`), the engine facts (`ENGINE_FACTS_R8_*.md`), the survey of the live game
  (`SURVEY_R8.md`, `names_existing_r8.tsv`, `tech_tree_r8.tsv`, `cost_levels_r8.tsv`), the plans (`*_PLAN_R8.tsv`).
- Staged content: `HZ\staging\<BATCH>\` (two-letter batch code; yours is in your task).
- Earlier rounds' guides hold many verified engine rules and all file skeletons: `HZ\content\AUTHOR_GUIDE.md`,
  `ROUND2_GUIDE.md` ... `ROUND7_GUIDE.md`, `content\r6\ENGINE_FACTS_R6.md`, `content\r7\ENGINE_FACTS_R7_*.md`.

## Hard rules

1. **Never change anything under `<mod>\Assets`, `<mod>\PrivateMaps` or the player's `My Games` folders** unless
   your brief says so in so many words. Installing is the coordinator's job.
2. **Never start the game** (`Civ4BeyondSword.exe`, `bench\bench.py run` ...) unless your brief names you the bench
   owner. One game at a time; two runs destroy each other and can leave the player's settings file swapped.
3. Never use `/ALTROOT`. Never edit a file under `Assets\Python` while the game runs.
4. Only write inside the folders your brief gives you. Do not edit another agent's batch or a shared tool; report
   the problem instead. Before your first write, look whether your folder already holds another writer's files
   (an interrupted earlier attempt): keep what is sound and continue from it.
5. C2C XML is full of commented-out entries. Any script that reads XML with regular expressions must blank
   comments first (same length), or parse with a real XML parser. `<!-- ... -->` inside a comment ends the outer
   comment. Entries gated on `TECH_DUMMY` or on a disabled technology are dead content - never build on them.
6. Python on this machine is 3.11 (`python`). The game itself embeds Python 2.4: code that runs IN the game must be
   2.4 syntax (no `x if c else y`, no `with`, no `any` / `all`, no `str.format`, `print` statement).
7. Shell: PowerShell and Git Bash exist. In the Bash tool a doubled backslash arrives as one, even in a quoted
   here-document: write scripts to a file with the Write tool and run the file; give python paths as `C:/...`.
   numpy / scipy imports take 1-3 minutes here; be patient, do not kill them.
8. Long jobs: never wait for a "completion notice" of a background job - it can get lost. Start the job, then
   stay in a foreground wait loop (one command of at most 9 minutes, repeated) until its end marker or exit
   appears. Render jobs: at most 3 processes at a time per agent.
9. Facts, not guesses. An engine claim needs a file and function in `engine\c2c\Sources` (or the Python / XML
   file) that you actually read. Mark anything you could not verify as UNVERIFIED. If something in your brief
   turns out to be wrong or impossible, say so plainly instead of working around it silently.
10. Real history only where history is claimed: names, dates and quotations must be true. A quotation needs the
    author and work; if you are not sure it is genuine, do not use it. Future content is hard science fiction told
    soberly: real proposals under their real names, no faster-than-light travel, no aliens, nothing taken from
    novels, films or games. No living private persons, no brands as item names.
11. Texts are for a game encyclopedia: what a thing was and what it changed, never how to make something
    dangerous. Weapons, poisons, diseases, surveillance and the like are described the way a museum label would.
12. ASCII only in every XML text (the game font lacks many glyphs): no long dashes, no curly quotes; accented
    letters only as numeric entities (e.g. `&#233;`) or written plain ("Roentgen"). No `%` in texts (write
    "percent"); no raw `<`, `>`, `&`.
13. Do not spawn further agents unless your brief allows it. If it does, tell the helper to WRITE its full report
    to a file in your folder and to answer with the path and five lines.
14. Models: the coordinator sets your model. If you may spawn a helper, give it `model: "opus"` (never Fable -
    the player's Fable allowance is nearly used up).

## Reporting

End your work with a short report as your final message to the coordinator (`main`): what you produced (full
paths), what is proven (the validator's and your checker's last lines), what is open, and anything the coordinator
must decide - **at most 15 lines**; details belong in your `notes_<BATCH>.md`. If you are asked to work in stages,
finish the stage, report, and END YOUR TURN - the coordinator (or the reviewer named in your brief) answers and you
continue. A reviewer's corrections are binding like the coordinator's; if you think one is wrong, say why in one
line and ask the coordinator.
