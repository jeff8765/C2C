# Round 14 "Cavalcade" - the player's guide (INSTALLED 2026-12-06 06:06)

Round 14 is a procession of everyday history through every era, the kind of content C2C itself is made of. It adds
more technologies, buildings, wonders and civics, and nothing else: no units, events, resources, improvements,
Python, engine or map change. All numbers below are counted from the installed files (`content\r14\COUNTS_R14.md`).
The design paper, version 0, is kept as `content\r14\ROUND14_GUIDE.v0.md`. The catalogue page shows every item with
its picture (tab "Cavalcade"). Smoke steps for a person are in `content\r14\SMOKE_R14.md`.

## The four parts

| part | what | installed |
|---|---|---|
| I. Threads | 26 subject threads, each a line of technologies woven into the main tree, with its buildings, 2 World Wonders and a capstone National Wonder | 112 technologies, 260 buildings, 52 World Wonders, 26 capstones |
| II. Infill | buildings for existing technologies that unlocked little, weighted to Atomic and Information | 124 buildings |
| III. Wonders with a date | real monuments, institutions and works, each at the technology of its date (after 1990 real proposals and studies, named as such) | 48 World Wonders |
| IV. Civics | new rungs on existing ladders, in 15 categories; no new category, none above 21 rungs | 51 civics |

In all, 112 technologies, 510 buildings (100 World Wonders, 26 capstones, 384 ordinary buildings) and 51 civics, each
with its painted button (673 icons). Every World Wonder and capstone has its splash (126 paintings).

By era (technologies / World Wonders / buildings): Classical 10 / 7 / 27, Medieval 10 / 10 / 33, Renaissance
15 / 17 / 55, Industrial 11 / 14 / 44, Atomic 34 / 27 / 129, Information 8 / 17 / 45, Nanotech 4 / 6 / 12,
Transhuman 12 / 2 / 29, Stellar 8 / 0 / 10.

## The 26 threads (technologies, the eras they run through)

| thread | techs | eras | thread | techs | eras |
|---|---:|---|---|---:|---|
| The Deed (land records) | 7 | Classical-Atomic | The Desk (offices) | 4 | Renaissance-Atomic |
| The Measure (standards) | 6 | Classical-Stellar | The Field Note (ethnography) | 4 | Industrial-Atomic |
| The Ballot (elections) | 6 | Classical-Atomic | The Lamp-bearer (nursing) | 4 | Industrial-Nanotech |
| The Tile (roofing) | 4 | Classical-Renaissance | The Signal Box (railway signalling) | 3 | Industrial-Nanotech |
| The Carillon (bells) | 4 | Medieval-Renaissance | The Blue Helmet (peacekeeping) | 3 | Atomic |
| The Instrument (instrument makers) | 5 | Medieval-Information | The Mend (conservation) | 3 | Atomic-Stellar |
| The Pass (mountain roads) | 5 | Classical-Stellar | The Index (information science) | 3 | Atomic-Information |
| The Fleece (wool) | 5 | Classical-Industrial | The Ambulance (emergency medicine, blood) | 4 | Atomic-Transhuman |
| The Type (typography) | 4 | Renaissance-Atomic | The Vault (nuclear waste) | 5 | Atomic-Stellar |
| The Proof (mathematics) | 5 | Renaissance-Transhuman | The Long Flight (space medicine) | 4 | Atomic-Stellar |
| The Tide (hydrography) | 4 | Renaissance-Atomic | The Air Harvest (food from air) | 4 | Atomic-Stellar |
| The Palette (pigments, colour) | 5 | Renaissance-Nanotech | The Second Life of Things (repair) | 3 | Atomic-Transhuman |
| | | | The Clockwork Ark (long-lived engineering) | 4 | Atomic-Stellar |
| | | | The Reef (ocean restoration) | 4 | Information-Stellar |

Each thread has 10 ordinary buildings, 2 World Wonders and a capstone. The capstone needs a set number of the
thread's buildings in your empire (for example the Land Registry Court needs 2 Notary's Offices and 2 Cadastral
Offices). It then adds gold or research to every one of those buildings you own.

## The rules that shaped it

1. **Cut-off.** Nothing of round 14 unlocks before column 40. The player's frontier was column 32, re-read on the
   save just before the install, and the earliest item stands 8 columns past it.
2. **Weave.** Every new technology has older prerequisites and at least one technology that needs it; there are no
   dead ends or side branches. 97 installed technologies now need a round-14 technology: 73 by a new prerequisite
   and 24 by an alternative path. 62 of them are core technologies and 35 come from earlier Horizons rounds. Nothing
   else in rounds 7-12 changed its prerequisites. The tree grew from 181 to 188 columns, the 7 new ones at the end.
3. **House numbers.** A World Wonder costs its era's core median; a capstone costs 1.5 times what unlocking it
   takes. Ordinary buildings are no stronger than their neighbours on the same technology. Chains of buildings
   obsolete along their thread. No gifts of food or population.
4. **Civics.** A new ladder rung is never worse than the rung before it, checked for empires of 16 and of 160 cities.
   No live civic was moved or merged.
5. **Truth.** Real things under their real names and dates. Future items are real proposals or studies. No brands,
   no living persons, no fiction.
6. **No older round's file changed.** Removing round 14 needs no change to another round.

## Known limits (from the bench, `content\r14\BENCH_R14.md`)

- **The AI rarely builds round-14 buildings.** In a 209-turn AI soak it picked them about a fifth as often as
  installed buildings of the same eras (0.8 against 4.3 percent of the buildable choices). It built no round-14 wonder
  and no capstone. The buildings work; their appeal to the AI will be looked at in a later round.
- **Three civics no AI chose:** Hazardous Waste Manifests, Race to the Moon and Detente (all available for the whole
  soak). Two AIs stepped down from Language Revitalization to the rung before.
- **The pictures in the game have not been looked at yet.** The bench may not take over the screen, so the tech
  screen, the buttons, the splashes and the Civilopedia pictures still need a person's eyes (`SMOKE_R14.md`). By
  code, all 1,476 tech cells and 1,483 arrows drew without error, and all 126 splash files exist.
- **The recalculation bug (engine, not round 14):** after "recalculate modifiers" the game counts each
  "+N from every X in your empire" bonus twice in cities after the source city. The bug predates the pack: 83 core
  buildings and about 340 installed pack buildings use this tag, and so do 63 of round 14's buildings. The
  install asks the recalculation question once. FIXED on 2026-12-06 13:20: engine `rebuilt18` is installed (no
  doubling after a recalculation; the AI now also values these "from every X" bonuses in both directions). To go
  back to the old engine: `python tools\integrate.py engine use rebuilt16`.
- Cost: about +0.7 s per late-game turn (+0.03 s measured in the player's save today), +29 MB memory and about +3 s
  load time.

## Removing round 14

    python tools\integrate.py remove JD JM JV JT JL JI JP JF JY JQ JH JO JE JN JU JS NP NM NX JR JG NF NH NL NK NR ZI ZJ ZK ZL ZM ZN ZP ZQ ZR ZS ZT ZU ZV ZW ZX
    python tools\integrate.py check --deep --dll rebuilt18

(run in `HorizonsDev`, with the game closed). This takes away 82 files, 636 art-define entries and 799 pictures. It
restores round 12's technology tree byte for byte. **A save made with round 14 will not load after the remove**:
keep a save from before round 14 if you may want to go back. The remove was proven in a sandbox copy, not on the live
game (`content\r14\INSTALL_R14.md` section 7).
