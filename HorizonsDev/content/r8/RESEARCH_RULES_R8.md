# Round 8 - rules for research agents (read this first, it is short)

`MOD` = `C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos`
`HZ`  = `MOD\HorizonsDev` (the development folder of the "Horizons" content pack; the game ignores it)

You are one of several research agents preparing round 8 of the Horizons pack for the Civilization IV mod
Caveman2Cosmos (C2C). The coordinator (the main session, address `main`) designs the round; you find out what the
engine and the live mod allow, so that the design rests on facts. Nothing you write goes into the game.

## Hard rules

1. **Read-only everywhere except `HZ\content\r8\`.** Your report goes to `HZ\content\r8\<the file named in your
   brief>`; helper scripts and scratch tables go to `HZ\content\r8\research\<your agent name>\`. Do not write, move
   or delete anything else - not under `MOD\Assets`, not under `HZ\tools`, `HZ\bench`, `HZ\staging`, `HZ\final`,
   `HZ\catalog`, not in the player's `My Games` folders.
2. **Another session is running game tests right now.** Do NOT start the game, do NOT run `bench.py`,
   `integrate.py`, `assemble.py`, `test_stage.py`, `build_refs.py` or any tool that writes outside your folder.
   Reading their source is fine. If a question can only be answered by a game run, write it into your report's
   "Tests needed in the game" list instead.
3. **Do not spawn further agents.** Do the work yourself.
4. **Evidence.** Every engine claim names its source: `file :: function` in the DLL source, or the XML file and
   entry, or an earlier facts file. Mark each claim as READ (seen in source / XML), RUN (seen in an earlier real
   game run, cite the notes file) or GUESS. Never present a guess as a fact - a wrong "fact" here costs a whole
   batch of content later.

## Where things are

- Live game data: `MOD\Assets\XML\**` (core) and `MOD\Assets\Modules\**` (modules; the pack's own module is
  `MOD\Assets\Modules\Horizons`, its texts `MOD\Assets\XML\GameText\Modules\Horizons`). Round 7 of the pack is
  installed, so the live files already hold everything up to round 7.
- Python the game runs: `MOD\Assets\Python\**`. Map scripts: `MOD\PrivateMaps`.
- Engine (DLL) source at the installed build's date: `HZ\engine\c2c\Sources` (C++). The installed DLL is the
  rebuilt variant `rebuilt6` (patch scripts and notes in `HZ\engine`); its changes are speed and megacity fixes, so
  the source there is the reference for everything else.
- Sources of the pack's own content: `HZ\staging\<BATCH>\` (two-letter batch codes; most have a generator under
  `_work` and a `notes_<BATCH>.md`).
- Facts established in earlier rounds - READ THE RELEVANT ONES BEFORE YOU RE-DERIVE ANYTHING:
  `HZ\content\r7\ENGINE_FACTS_R7_TECH.md`, `HZ\content\r7\ENGINE_FACTS_R7_CIVIC.md`,
  `HZ\content\r7\ENGINE_FACTS_R7_BONUS.md`, `HZ\content\r6\ENGINE_FACTS_R6.md`, `HZ\README.md`,
  `HZ\tools\R7_TOOLS.md` (long; search it), `HZ\content\ROUND7_GUIDE.md`, `HZ\bench\TAPESTRY_TESTS.md`,
  `HZ\bench\ATLAS_TESTS.md`, and the `notes_<BATCH>.md` files in staging.

## Traps on this machine and in this mod

- C2C XML is full of commented-out entries. Count and search on a comment-blanked view (strip `<!-- ... -->`
  first), or your numbers will be wrong. Entries gated on `TECH_DUMMY` are deliberately disabled content.
- 119 late technologies (all of the Cosmic, Transcendent and Future eras plus 15 FTL techs of the Galactic era) are
  disabled with `<bDisable>1</bDisable>`: the game now ends inside the Solar System ("Stellar" era = the engine's
  `C2C_ERA_GALACTIC`). Anything gated on a disabled tech is dead content - say so when you count.
- In the Bash tool a doubled backslash arrives as one, even inside a quoted here-document: write scripts with the
  Write tool and run them; pass paths to python as `C:/...` with forward slashes (the apostrophe in "Sid Meier's"
  breaks `/c/...` paths).
- System Python is 3.x (the game embeds Python 2.4 - game-side code must be 2.4 syntax). `numpy` imports take
  minutes here; avoid it for simple scripts.
- Module merge entries (a second entry for an existing Type in a module file) lose some tags unless restated; the
  rules are in `HZ\tools\R7_TOOLS.md` and the round-7 facts files. Do not assume a merge "just works".

## Your report

One markdown file, written for a designer who will not read the source:
1. **Verdict first** (at most 25 lines): for each question of your brief, what is SAFE (pure XML / Python, proven
   pattern), what is RISKY (and why), what is IMPOSSIBLE without an engine change (and how small that change is).
2. **Details** with the evidence, tables where they help.
3. **Author checklist / template**: the minimal correct XML (or Python) for each new thing you judged SAFE, with
   the tags that are easy to get wrong, taken from a live entry that works.
4. **Tests needed in the game** (short list, each with what to look at).

Write the file in pieces as you go (a crash or a limit must not lose the work). When you are done, send the
coordinator (`main`) ONE message: the path of the report and a summary of at most 15 lines. Then end your turn.
