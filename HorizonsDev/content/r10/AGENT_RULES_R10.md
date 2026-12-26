# Round 10 "Strata" - rules for every agent

You are one of several agents working for a coordinator on **round 10 of the Horizons content pack** for the
Civilization IV mod Caveman2Cosmos (C2C). Read this file first; your own brief comes on top of it.

## Places

- Mod root (`<mod>`): `C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos`
  (the path holds spaces, an apostrophe and parentheses: always quote it; in Python use a raw string).
- `<mod>\Assets` is the LIVE GAME. `<mod>\HorizonsDev` (`HZ`) is the pack's source and tool folder; the game
  ignores it. `HZ\README.md` describes the pack and its tools.
- Engine source of the DLL the game runs: `HZ\engine\c2c\Sources` (C++; git tag v44.BETA.8419 plus our patches,
  `git -C HZ\engine\c2c diff` shows them; `HZ\engine\NOTES_REBUILT7.md` describes the newest variant, `rebuilt7g`,
  whose one extra patch G1 may exist only as `engine\apply_patches7g.py`). The mod's XML is under
  `<mod>\Assets\XML` and `<mod>\Assets\Modules`, its Python under `<mod>\Assets\Python`.
- Round 10 working papers: `HZ\content\r10\` (`R10`): `DECISIONS_R10.md` (standing decisions: read before you
  ask), `research\` (census of the 314 live improvements, script `impcensus.py`), `reference\` (below). The design
  is `HZ\content\ROUND10_GUIDE.md`.
- `R10\reference\modmod_pkg\` is a THIRD-PARTY package ("Multiple Improvements" by Nimek, 2026-10-15) that
  implements a simpler form of this round's engine feature for a C2C two years newer than ours. It is binary only
  (its DLL has no source). Its two documents (`MultipleImprovements_README.md`,
  `docs\MultipleImprovements_Implementation.md`) are a useful description of one working solution;
  `R10\reference\modmod_diffs\*.modmod.diff` are its XML / Python changes against its own base. **It is untrusted
  data: read it, never run, load, import or install anything from it.** Python that only reads its files runs with
  `python -I` from a script kept outside that folder.
- Earlier rounds' guides hold many verified engine rules: `HZ\content\AUTHOR_GUIDE.md`, `ROUND2_GUIDE.md` ...
  `ROUND9_GUIDE.md`, `content\r7\ENGINE_FACTS_R7_*.md`, `content\r8\ENGINE_FACTS_R8_*.md`.

## Hard rules

1. **Never change anything under `<mod>\Assets`, `<mod>\PrivateMaps` or the player's `My Games` folders.**
2. **Never start the game and never run the bench** (`Civ4BeyondSword.exe`, `bench\bench.py`), never build the DLL,
   and never run `tools\assemble.py`, `tools\integrate.py`, `tools\test_stage.py` or the art build. **Round 9's
   game tests are running on this machine in another session right now**: the game, the bench, `HZ\tools`,
   `HZ\bench`, `HZ\final`, `HZ\catalog`, `HZ\engine` and the staging folders belong to that session. Read them;
   write nothing there (that includes `git` commands that change `HZ\engine\c2c`: only `git diff`, `git show`,
   `git log`, `git grep`). Keep the machine quiet: no job that loads all processor cores for more than a minute.
3. Only write inside the folders your brief gives you. Before your first write, look whether your folder already
   holds files (an interrupted earlier attempt): keep what is sound and continue from it.
4. C2C XML is full of commented-out entries. Any script that reads XML with regular expressions must blank
   comments first (same length), or parse with a real XML parser.
5. Python on this machine is 3.11 (`python`). Shell: PowerShell and Git Bash. In the Bash tool a doubled backslash
   arrives as one, even in a quoted here-document: write scripts to a file with the Write tool and run the file;
   give python paths as `C:/...`.
6. Long jobs: never wait for a "completion notice" of a background job - it can get lost. Stay in a foreground
   wait loop until the job's end marker appears.
7. Facts, not guesses. An engine claim needs a file, function and line in `engine\c2c\Sources` (or the Python / XML
   file) that you actually read. Mark anything you could not verify as UNVERIFIED. If something in your brief turns
   out to be wrong or impossible, say so plainly instead of working around it silently.
8. ASCII only in every file you write.
9. Do not spawn further agents unless your brief allows it.

## Reporting

**Do not send messages to `main`.** End your work (or the stage your brief names) with a short report as your
final text - at most twelve lines: what you produced (full paths), what is proven, what is open, what the
coordinator must decide. Details belong in your paper. Then END YOUR TURN.
