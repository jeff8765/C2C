# Horizons round 6 "Atlas" - shared brief (coordinator's working paper, 2026-11-13)

User request (verbatim): "You've done great work in the mod! Let's add a lot of new content to make the mod feel even
more sweeping and expansive!" No theme was given. Theme and scope below are the coordinator's choice.

## Idea

Rounds 1-5 added buildings, wonders, events, units, quests. Round 6 widens the WORLD itself:

| code | batch | what |
|---|---|---|
| AN | Wonders of nature, Earth | about 24 new natural wonders = map features (`FEATURE_PLATY_HZ_*`) with NEW 3D models, placed on every newly generated map by the mod's existing natural-wonder script |
| AS | Wonders of the Solar System | about 18 natural wonders on the Moon, Mars, the giants and their moons, comets |
| AB | Landmark buildings | a generic line that any city near a natural wonder (old or new) can build + one special building per new wonder |
| AV | Voices of the wild | about 20 event stories that happen around natural wonders |
| AY | The Great Survey | a one-time decision event that places the new wonders in a game / scenario map that was started before the pack (needs a little Python) |
| AP | Peoples | about 12 new civilizations and 16 leaders with painted portraits and flags |
| AA | Spirit of the Age | on entering each era the player picks one of three "spirits" - an event-only building in the capital with an empire-wide effect |
| AO | Outbound | the cosmos beyond Sol without faster-than-light travel: interstellar probes and great telescopes (wonders), six named worldships that carry citizens away for good (units with a one-way action), and the reports that come back (events) |
| AG | Guide | generated guide pages "Atlas 1-n", hints, great-people names |

Numbers are targets, not promises; the first job is to prove each new mechanism in the engine.

## Where things are

- Mod root: `C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos`
  (the path contains spaces, parentheses and an apostrophe: quote it, and write scripts with the Write tool - bash
  here-documents on this machine mangle backslashes).
- `HorizonsDev\README.md` - the toolchain (staging batches, assemble, integrate, validator, painter, bench harness, engine).
- `HorizonsDev\content\AUTHOR_GUIDE.md`, `ROUND2_GUIDE.md` ... `ROUND5_GUIDE.md` - house rules of the earlier rounds.
- `HorizonsDev\engine\c2c\Sources` - the game DLL's source for the installed build (read-only reference).
- `HorizonsDev\content\r6\` - this round's working papers (facts, surveys, the guide when written).
- Python 3.11 is `python`. numpy / scipy imports can take 1-3 minutes on this machine. The game's own Python is 2.4.

## Rules for everybody

1. **Do not start the game** (no `bench.py run`, no `ab.py`, no launching Civ4) unless the coordinator has told you in
   your task that you are the bench owner. One game at a time; the harness is not re-entrant.
2. Never use `/ALTROOT`. Never touch the user's saves or `My Games` folders. Never edit anything under `Assets\Python`
   while the game is running.
3. Do not edit installed game files (`Assets\...`) unless your task says so. Content goes to `HorizonsDev\staging\<code>\`.
4. Durable tools and notes go under `HorizonsDev\`; throw-away files go to the scratchpad folder named in your task.
5. Facts must be real. Legends are told as legends. No invented quotations. Plain English, no hype.
6. Report back briefly: what you made, where it is, what you verified and how, what you could not verify.
