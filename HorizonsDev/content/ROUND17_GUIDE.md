# Round 17 "Mosaic" - the player's guide (INSTALLED 20 December 2026)

Round 17 fills the gaps in the technology tree. Many technologies, in every era, unlocked no building worth
building, or only one. Round 17 gives each of them its own buildings and wonders. It adds buildings only:
ordinary buildings, National Wonders and World Wonders, with their texts and pictures. It adds no technology,
civic, unit, event, resource, improvement, Python, engine or map change, and it edits no file of an older round.
All numbers below are counted from the staged files (`content\r17\COUNTS_R17.md`). The catalogue page shows every
item with its picture, in the "Mosaic" tab. Smoke steps for a person are in `content\r17\SMOKE_R17.md`. In the game,
the Civilopedia has 18 "Mosaic" pages: one for the round, then the eras, each technology with its new items.

**Status: INSTALLED in the live game on 20 December 2026 at 01:50** (by the coordinator, on the bench's verdict
INSTALL; record in `content\r17\INSTALL_R17.md` section 8, decision 20 in `content\r17\DECISIONS_R17.md`). The deep
check after the install found all 8,286 pack files byte for byte as assembled; the engine is still rebuilt21. The
bench results below are from `content\r17\BENCH_R17.md` (T1-T6, nine game runs on a test stage, 2026-12-19/20).

**The two numbers for you:**
- **Turn-time cost at turn 2046: none measurable.** The wait for the AIs was 3.69 s with round 17 against 4.00 s
  without (within 0.3 s); at most about +0.5 s a turn if the governor chooses production in all 42 of your cities.
- **New buildings open at once in your game: about 74 in each city (70-87), 91 different items in all**, among them
  24 World Wonders and 6 National Wonders.

## Why: the census

The player asked for it: "some techs don't have many worthwhile buildings and wonders, we should add them!" So
every technology of the game, all 1,485, was counted against one rule (decision 1). A building COUNTS for a
technology when that technology is the last one it needs and the building is:
- **buildable**: not a marker, a trophy or a building the game adds by itself;
- **general**: no religion, corporation or civic gate;
- **worthwhile**: its value per 1,000 hammers is at least the 25th percentile of the core buildings of its class
  and era.

The floor is **2**: every technology should open at least two such buildings or wonders. 97 technologies had none
and 201 had one. The 35 technologies that found a religion are exempt, because their buildings belong to the faith.
That left **263 thin technologies**, which needed **326 new items** to reach the floor.

| era | technologies | with none | with one | thin | new items |
|---|---:|---:|---:|---:|---:|
| Prehistoric | 105 | 10 | 29 | 35 | 42 |
| Ancient | 131 | 23 | 22 | 34 | 46 |
| Classical | 104 | 17 | 11 | 18 | 25 |
| Medieval | 125 | 13 | 18 | 28 | 38 |
| Renaissance | 154 | 5 | 19 | 23 | 27 |
| Industrial | 161 | 8 | 19 | 24 | 29 |
| Atomic | 220 | 10 | 42 | 50 | 58 |
| Information | 135 | 2 | 21 | 22 | 23 |
| Nanotech | 124 | 2 | 4 | 6 | 8 |
| Transhuman | 132 | 4 | 7 | 11 | 15 |
| Stellar | 94 | 3 | 9 | 12 | 15 |
| **all** | **1,485** | **97** | **201** | **263** | **326** |

## What was added

In all, 326 buildings on 263 technologies:
- 230 ordinary buildings;
- 33 National Wonders;
- 63 World Wonders.

Each has its painted button (326). Every World Wonder and National Wonder also has its splash (96 paintings). All 263
thin technologies now reach the floor. The work came in eleven batches by era, FP to FS, plus FG, the generated guide
pages and hints.

| era | batch | technologies | World Wonders | National Wonders | buildings | for example |
|---|---|---:|---:|---:|---:|---|
| Prehistoric | FP | 35 | 10 | 3 | 29 | Flint Mines of Spiennes (Flint Knapping), Sweet Track (Trails), Assembly of Chiefs (Chiefdom), Gossip Circle (Language), Obsidian Workshop |
| Ancient | FQ, FH | 34 | 11 | 3 | 32 | Hal Saflieni Hypogeum (Ancestor Worship), Great Orme Mines (Fire-Setting), Royal Counting Table (Abacus), Saqiyah (Gears), Ondol (Central Heating) |
| Classical | FL | 18 | 6 | 1 | 18 | Gortyn Code (Alphabet), Hippodrome of Constantinople (Athletics), Royal Stud (Mounted Archery), Fullonica, Pozzolana Pit |
| Medieval | FM | 28 | 7 | 6 | 25 | Prague Astronomical Clock (Clockpunk), Palazzo Pubblico (Charters), Magistracy of Health (Plague Medicine), Horse Mill, Bell Pit Colliery |
| Renaissance | FR | 23 | 5 | 2 | 20 | Rundetaarn (Astronomy), Waltham Abbey Powder Mills (Explosives), Proof House (Rifling), Yakhchal (Artificial Cold), Building Society |
| Industrial | FI | 24 | 6 | 2 | 21 | Bertha Benz's Drive (Combustion), Ben Nevis Observatory (Meteorology), Steam Users' Association (Thermodynamics), Tyre Works (Vulcanization), Wire Mill |
| Atomic | FT, FU | 50 | 11 | 6 | 41 | Einstein Tower (Theory of Relativity), Cu Chi Tunnels (Guerrilla Warfare), Asilomar Conference (Genetics), Missile Test Range, Smokejumper Base |
| Information | FO | 22 | 5 | 1 | 17 | Human Brain Project (Neural Networks), European Green Belt (Rewilding), Mars-500 (Analog Missions), National Animal Gene Bank, Crop Editing Station |
| Nanotech | FS | 6 | 0 | 2 | 6 | Nanotechnology Initiative Office (Nanopunk), Biological Parts Registry (Biopunk), Nanofiltration Water Works |
| Transhuman | FS | 11 | 1 | 5 | 9 | Taut's Alpine Architecture (Crystalpunk), Hibernation Research Institute (Synthetic Torpor), Martian Soil Survey, Bug Bounty Office |
| Stellar | FS | 12 | 1 | 2 | 12 | Project Dragonfly (study) (Spacepunk), Lunar Air Commission, Pulsar Clock Tower, Dry Ice Quarry |

- **Military technologies** got what stands behind their units, not more units: an armoury, a stud, a proving
  ground, a drill school. Examples: Privy Wardrobe, Destrier Stud, Proof House, Tank Proving Ground and Machine Gun
  Training Centre.
- **Space.** 20 of the 38 buildings of the space ages may stand on Earth. 18 stand only where the technology's own
  buildings go: in cislunar space (8), anywhere in the Solar System (8), on Mars (5), on the Moon (3) or on Venus (2).
- **Wonders of works and feats** stand beside the monuments, as the game already has them: a conference, an
  experiment, a survey, a book (Das Kapital, the Brihadaranyaka Upanishad). After the present day, wonders are real
  proposals or studies, named as such: Project Dragonfly (study), and Taut's Alpine Architecture, a utopian portfolio
  of drawings of 1919.

## The rules the items were held to (decision 4)

1. **Home.** Each item hangs on the thin technology it was made for, and any other technology it needs stands in an
   earlier column. Every technology got at least the number of counting items it lacked. A batch stays within its
   need plus 15 percent; in the end no technology got more than its need.
2. **Theme.** Each item is what that technology really brought, read from the technology's Civilopedia and its
   neighbours. It is never a live building under a new name: the names tool and the value tool's DOMINATED and
   NEAR-DUPLICATE flags are errors.
3. **Mix.** At least a quarter of each batch is wonders. A World Wonder is a real monument, work or feat from the
   technology's era. A National Wonder is an institution every nation could found once, under a name of the
   technology's age (no medieval office on an Ancient technology). No living faith's house of worship stands on a
   technology that reads as a verdict, such as Fundamentalism (decision 13).
4. **Worth.** By the value tool, an ordinary building or National Wonder lies between the median and the 75th
   percentile of the core buildings of its class and era, per 1,000 hammers. A World Wonder lies between its era's
   core median and 1.6 times it. No item is for show, net negative, dominated, a near-duplicate, short-lived or
   overpowered. Strong empire-wide effects need a live precedent of the same era. There is no free population, and
   space-only buildings give no flat food.
5. **Production.** The AI chooses its builds by production first, so every workplace carries production: works,
   mill, forge, yard, kiln, mine, plant or shop. 126 of the 230 ordinary buildings do (0.55; the rule asks for at
   least a third).
6. **General.** No religion, corporation or civic gate. A resource gate is used only where the thing cannot exist
   without the resource; one building has one (the Obsidian Workshop). A resource that makes a building better is
   preferred to a gate (the Tyre Works does better with Rubber). 23 buildings need water and 6 need a terrain or
   feature. Every batch but FS is Earth-only.
7. **Life.** An item stands at least 12 columns before it goes obsolete. 51 ordinary buildings retire where the
   mod's own building of the same craft retires. Wonders, and crafts that never retire in the live game, keep for
   ever.
8. **Price.** Costs come from the house rule through the cost tool: from 10 hammers (the Gossip Circle) to 52,530
   (the dearest Stellar item).
9. **Texts.** Each item has its own Civilopedia text, with every date, place, name and number fetched and sourced in
   the batch notes. No brands, no living persons, no fiction. Where the evidence is thin or disputed, the text says
   so.

## How it was checked

- **Tools.** For each batch: the validator (0 errors, 0 warnings for all 12 batches), the names tool (no name or
  Type already in the game), the value tool (326 items, 0 flagged) and the cost tool. The cost tool's one WEAK line,
  on Taut's Alpine Architecture, was accepted (decision 15).
- **Review.** Four reviewers read every item against the rules and the sources. Their rulings are in
  `content\r17\DECISIONS_R17.md` (8 to 18).
- **Art.** Every art define, button and splash was cross-checked against the XML, and all 422 painted masters are
  present at the right size.
- **The whole round.** `content\r17\tools\_stageb\check_round_r17.py` reported WHOLE ROUND: CLEAN on 2026-12-19
  at 22:20.
- **Install and remove, in a sandbox copy of the game.** The assembly adds 458 files and changes one, the shared
  wonder-movie define file. The install and its deep check passed. Removing the twelve batches left the copy byte
  for byte as it was before, and removing a single batch was refused (`content\r17\INSTALL_R17.md` section 5).
- **In the game:** the bench lines below (`content\r17\BENCH_R17.md`).
- **Bench T1 (load, on a test stage of the live game, 2026-12-19):** the game loads with round 17 with no error
  box, no XML, Python or art error, and no missing-type log. XML and Python to the main menu took 62 and 64 s against
  60 s without it (+2 to 4 s, one back-to-back set); a new small game 24 s against 22 s; peak memory unchanged
  (2,761-2,764 MB). The 18 Mosaic pages and the 12 hints resolve; the 600 links of the pages all point to real Types.
- **Bench T2 (census):** the engine holds 8,775 buildings, 8,449 + 326. All 326 resolve by Type; each one's
  technology, obsolescence and wonder limits are as written; every button file exists; all 96 wonder movies resolve
  to a file. Ten items given to a city changed its numbers exactly as their XML says (among them Tyre Works with and
  without Rubber, Gossip Circle going obsolete, and a Lunar National Wonder). The 18 space items are buildable only
  in a space city of their own place (and the ground ones only with that colony's base); none on Earth.

## What it changes for a running game

- **Nothing is lost.** Round 17 renames and removes no Type and changes no older building, technology or civic.
  The only existing file it changes is the shared wonder-movie define file, which gains 96 entries. A save made
  before round 17 loads with it. **Bench T3:** a copy of the player's newest save (turn 2046) loaded with round 17
  with no error. After the recalculation (about 6 s) everything was as at the load: 42 cities, 5,094 buildings,
  249 technologies, gold, civics, current research Mail and its research queue. Against the same save without
  round 17, the only difference is the stored index of a queued building in two cities' build queues (the same
  building, its number shifted by the 326 new ones).
- **New buildings of known technologies are buildable at once.** A building whose technology you already have
  appears in the build list on the first turn after loading. Prehistoric and Ancient items, 88 of the 326, are the
  ones met first. The first load after the install should ask the recalculation question once, because the XML
  changed; answer it (it took 5-6 s on the bench).
- **What opens at once in the player's game (bench T3, turn 2046):** each of the 42 cities can build 70 to 87
  round-17 items at once (median 74), 91 different items in all (batches FP 40, FQ 22, FH 22, FL 7). Per city that is about
  45-60 ordinary buildings, 6 National Wonders and 20-23 World Wonders, about 145,000-155,000 hammers together. The
  capital (437 production a turn) needs about 2.5 turns per item and 345 turns for all of them; a middle city
  600-1,700 turns; a size-1 city 6,000-9,700 turns. So the player picks, the list does not get emptied.
- **World Wonders open at once: 24 of 63** - Kebara Cave, Sweet Track (needs a marsh), Grotte des Pigeons, Border
  Cave, Spiennes Flint Mines, Howiesons Poort, Kathu Pan, Pinnacle Point, Lepenski Vir, Shillourokambos, Heit
  el-Ghurab, Hal Saflieni Hypogeum, White Temple of Uruk, Karum of Kanesh, Great Orme Mines, Osireion, Great Temple
  of the Aten, Treasury of Atreus, Brihadaranyaka Upanishad, Royal Archives of Ebla, Jawa Dam, Hadrian's Villa,
  Gortyn Code and Pnyx. **National Wonders open: 6 of 33** (Assembly of Chiefs, Hostage Exchange, Beast Masters'
  Lodge, Artisans' Village, Royal Hawk House, Royal Counting Table). The AI capital at once queued Pnyx and Lepenski
  Vir; in 12 turns AI cities finished 10 round-17 buildings.
- **Turn time and memory (bench T3, turn 2046, 12 turns each, with / without / without / with, back to back):** the
  wait the player feels (AI civilizations, animals, barbarians, new turn) was not slower with round 17: 3.69 s
  against 4.00 s per turn (the difference is the animals, not the content). The whole autoplay turn was +0.15 s
  (+1.6 %); the AI's build choice for the player's own 42 cities took about +0.45 s, which a human player pays only
  in cities whose production the governor chooses. Memory: about +35 MB peak (3,338-3,370 MB against 3,317-3,324 MB),
  far below the game's limit. Not measured: the AI's value for each item in the capital (no getter).
- **The AIs are somewhat ahead early with round 17 (bench T4).** A new Giant Sol game at Snail, your speed and
  map, 14 AI civilizations at Monarch, played to turn 734 twice with the same seeds, without and with round 17. While
  they build the first new items (turns ~100-300) the AIs with round 17 are about 13 % BEHIND in technologies; from
  about turn 360 they are ahead, and at turn 734 they have **16 % more technologies (808 against 697; all 14 ahead,
  +2 to +17 each) and 36 % more population (53 against 39)**; cities are level (one each in both games). One seed
  pair, so the size is partly chance, but the direction was the same for all 14. Expect the AIs to be a little
  stronger in the early game. Turn time there was not higher (3.33 against 3.76 s a turn over the last 100 turns).
- **What the AIs build (uptake).** Early game (T4, Prehistoric only): 25 items became buildable, 19 were built.
  Ten ordinary items were built by all 14 civilizations (Hammerstone Quarry first, at turn 190), and six World Wonders
  were built: Spiennes Flint Mines, Howiesons Poort, Border Cave, Kebara Cave, Sweet Track, Grotte des Pigeons.
  Later eras (T5, your turn-2046 save with every technology given to every civilization, 181 turns): 33 items
  built, 108 times; most taken were Andron (15 of 17 civilizations), Millwright's Workshop (10), Mill Race (8),
  Plate Armourer's Workshop (8), Horse Mill and Muster Field (7). The AIs favour the cheap production and military
  workshops and the cheap civic houses.
- **What the AIs ignore.** Herb Lore Hut was open to all 14 AIs from turn 80 and never built in 650 turns; Gossip
  Circle and Kebara Cave waited 500 or more turns (items whose only effect is a small property gain carry too
  little AI value). No National Wonder was built in either soak (28 were open in T5). In 181 late turns the AIs
  built only 2 of the 63 World Wonders (Karum of Kanesh, Faneuil Hall) and none of the Information-era (FU) or space
  (FS) items. This is slow uptake, not a fault: every item was open where it should be, with no error. Noted for a
  later round; nothing was changed before the install.
- Round 17 is now the newest round: no batch of round 16 or older can be removed while it is in
  (patch 16.1 included).

## Known limits

- **The pictures in the game have not been looked at yet.** The bench may not take over the screen, so the buttons,
  the splashes and the Civilopedia pages still need a person's eyes (`content\r17\SMOKE_R17.md`). By code, all
  326 buttons and 96 splashes exist, and every art define resolves.
- **The help text in the game** is the engine's own, made from the XML. The bench dumped it for all 326 (no error,
  no raw text key, no empty text); it has not been read on screen. It says "May only exist on a Earth Plot." (the
  game's own words).
- **No technology was moved or re-weighted.** A thin technology now has its two items, but the rest of the tree is
  as it was. Technologies already at the floor got nothing, even where their buildings are weak.
- **Space-only items** (18 in FS) can only be built in a space city of the right place. They count towards the
  floor of their technology, but a player who never settles space will not see them.
- **The help text in the catalogue** is the game's own, from the bench's dump, with the building's flat stats from
  the XML beside it (`content\r17\catalog\CATALOG_R17.md`).
- **Owed: pictures.** No one has yet looked at a Mosaic Civilopedia page or a loading-screen hint on screen (the
  bench had no foreground session); this and the buttons and splashes are steps M1-M16 of `content\r17\SMOKE_R17.md`.
- **Not measured:** the AI's value for each round-17 item in your capital (the game has no Python getter for it).
  What was measured instead: the AI capital queued Pnyx and Lepenski Vir at once.
- **The bench's verdict: INSTALL** (T1-T6 clean: no Python, XML, missing-type or hook error in nine game runs).

## Removing round 17

    python tools\integrate.py remove FP FQ FH FL FM FR FI FT FU FO FS FG
    python tools\integrate.py check --deep --dll rebuilt21

Run these in `HorizonsDev` with the game closed. The remove takes away the 458 files of round 17: 36 module and
text files and 422 pictures. It also takes the 96 movie-define entries out of the shared art define file. The
game is then byte for byte as it was before round 17. Round 17 goes as a whole; a single batch is refused.
**A save made with round 17 will not load after the remove**, because it holds round-17 Types. Keep a save from
before round 17 if you may want to go back. The remove was proven byte for byte in a sandbox copy
(`content\r17\INSTALL_R17.md` sections 5 and 7). In the live game (bench T6), after the test stage was taken out,
the game matched its fingerprint from before round 17 (0 of 10,433 files changed), and a copy of your turn-2046 save
loaded without round 17 and played 3 turns with no error.
