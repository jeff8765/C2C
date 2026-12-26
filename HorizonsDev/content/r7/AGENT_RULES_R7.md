# Round 7 - rules for every agent

You are one of several agents working for a coordinator on **round 7 of the Horizons content pack** for the
Civilization IV mod Caveman2Cosmos (C2C). Read this file first; your own brief comes on top of it.

## Places

- Mod root (`<mod>`): `C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos`
  (the path holds spaces, an apostrophe and parentheses: always quote it; in Python use a raw string).
- `<mod>\Assets` is the LIVE GAME. `<mod>\HorizonsDev` is the pack's source and tool folder (the game ignores it).
- `<mod>\HorizonsDev\README.md` describes the pack, its tools and the test harness. Read the parts you need.
- Engine source of exactly the DLL the game runs: `<mod>\HorizonsDev\engine\c2c\Sources` (C++). The mod's Python is
  under `<mod>\Assets\Python`, its XML under `<mod>\Assets\XML` and `<mod>\Assets\Modules`.
- Round 7 working papers: `<mod>\HorizonsDev\content\r7\` (this folder). Staged content: `<mod>\HorizonsDev\staging\<BATCH>\`.
- Earlier rounds' guides with many verified engine rules: `<mod>\HorizonsDev\content\ROUND3_GUIDE.md` ... `ROUND6_GUIDE.md`,
  `content\r6\ENGINE_FACTS_R6.md`, `content\AUTHOR_GUIDE.md`.

## Hard rules

1. **Never change anything under `<mod>\Assets`, `<mod>\PrivateMaps` or the player's `My Games` folders** unless your
   brief says so in so many words. Installing is the coordinator's job (`tools\integrate.py`).
2. **Never start the game** (`Civ4BeyondSword.exe`, `bench\bench.py run`, `ab.py` ...) unless your brief names you the
   bench owner. One game at a time; two runs destroy each other and can leave the player's settings file swapped.
3. Never use `/ALTROOT`. Never edit a file under `Assets\Python` while the game runs.
4. Only write inside the folders your brief gives you. Do not edit another agent's batch; report the problem instead.
5. C2C XML is full of commented-out entries. Any script that reads XML with regular expressions must blank comments
   first (same length), or parse with a real XML parser. `<!-- ... -->` inside a comment ends the outer comment.
6. Python on this machine is 3.11 (`python`). The game itself embeds Python 2.4: code that runs IN the game must be
   2.4 syntax (no `x if c else y`, no `with`, no `any`/`all`, no `str.format`, `print` statement).
7. Shell: PowerShell and Git Bash exist. Here-documents in Bash mangle backslashes: write scripts to a file with the
   Write tool and run the file. numpy / scipy imports take 1-3 minutes here; be patient, do not kill them.
8. Long jobs: never wait for a "completion notice" of a background job - it can get lost. Start the job, then stay in
   a foreground wait loop (one command of at most 9 minutes, repeated) until its end marker or exit appears.
9. Facts, not guesses. An engine claim needs a file and line in `engine\c2c\Sources` (or the Python / XML file) that
   you actually read. Mark anything you could not verify as UNVERIFIED. If something in your brief turns out to be
   wrong or impossible, say so plainly instead of working around it silently.
10. Real history only where history is claimed: names, dates and quotations must be true. A quotation needs the
    author and work; if you are not sure it is genuine, do not use it.
11. No em-dash characters and no curly quotes in any XML text you write (the game font lacks some glyphs): use
    plain ASCII punctuation; accented letters only as numeric entities (e.g. `&#233;`).

## Reporting

End your work with a short report as your final message: what you produced (full paths), what is proven, what is
open, and anything the coordinator must decide. Put details in files, not in the message. If you are asked to work in
stages, finish the stage, report, and end your turn - the coordinator answers and you continue.
