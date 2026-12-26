# Round 16 "Sunward" - the player's guide

Installed on 2026-12-08 at 08:34 (`content\r16\INSTALL_R16.md` section 10). This guide replaces the design
guide (version 0). It is written from the installed files and from what the bench saw:
- the numbers: `Assets\Python\Contrib\HzSunwardData.py`, the Horizons SW / SU / ST / MF / DY / SF files under `Assets`;
- what was seen: `content\r16\BENCH_R16.md` (runs W3-W11);
- the limits: `content\r16\INSTALL_R16.md` sections 7-8;
- the pictures: `content\r16\look\SHEET_BENCH_R16.png` and `SHEET_GAME_MODELS_R16.png`.

The bench played on a Large C2C_Sol map at Normal speed, mostly with fields laid by script under AI autoplay.
Anything nobody has yet seen in a real game is marked **not yet seen in a game**. The live check of the installed round
passed on 2026-12-08.

**Patch 16.1 "Sun Room"** was installed on 2026-12-09 at 19:29. It moves the Sun, Mercury and Venus into new columns
on the east of a Giant Sol map, makes the Sun much larger, and lets every builder see the swarm in full colour. Its
part of this guide is "Patch 16.1 - Sun Room" near the end. The older parts below are corrected where the patch
changed them. Its sources are `content\r16\grow\BENCH_161.md`, `content\r16\grow\INSTALL_161.md`,
`content\r16\grow\LAYOUT_SUNROOM.md` and the installed files (`HzSunward.py`, `HzSunwardData.py`, `HzGrow.py`,
`HzSolLayout.py`, `PrivateMaps\C2C_Sol.py`).

## The round in five lines

1. The Dyson Swarm is no longer one building. It is built on the map, field by field, on the plots around the Sun.
2. Mass Quarries on Mercury and on asteroid rocks give mass. With mass you train Collector Cohorts; each one lays one
   Collector Field on a Collector Berth near the Sun.
3. All fields together, whoever laid them, raise the swarm through five stages, from Glitter to The Swarm Entire. You
   watch it on the map.
4. Your own fields give beam points. On the new Swarm tab you split them between research, space industry, laser sails
   and the terraforming of Mars and Venus.
5. When the swarm is entire, the leading builder receives the Swarm Keystone - human or computer since update r20
   (2026-12-13). The Dyson Swarm victory now needs the Keystone and the Dyson Swarm Coordinator. In exchange, the last
   technology and the Coordinator cost much less.

There is no new technology, no faster-than-light travel and there are no aliens. Every idea in the round is a real
proposal under its real name: Dyson's swarm (1960), O'Neill's mass driver (1974), Kardashev's Type II civilization (1964),
Forward's statite, and IKAROS, the first solar sail in interplanetary space (2010).

## When it starts and what you see first

| technology | column | what it opens |
|---|---|---|
| Mercury Disassembly | 171 | Open a Mass Quarry |
| Swarm Orchestration (needs Statites) | 177 | the Collector Cohort, Lay a Collector Field, the berths, the beam |

The technology screen has 188 columns. The player's own game stands at column 32 (census, 2026-12-07), so in that game
nothing of round 16 happens for a long time.

**What you see first.**
- Before either technology: the Swarm tab says "No empire has begun to build around the Sun yet". It names the two
  technologies.
- When the **first empire anywhere** learns Swarm Orchestration, the game searches the map for the Sun and marks the
  berths. While it does this, the tab says "The stations around the Sun are still being surveyed".
  - On the bench's Large map, the berths were drawn on turns 5-7 and the survey story came on turn 8.
  - Since patch 16.1, at most 12 map pictures are drawn a turn in all (`FEATURES_PER_TURN` 12): berths, stage looks,
    quarry looks and the rivals' new fields share them. The 232 berths of the new Giant Sun took 20 turns on the bench
    (turns 16-35); about 100 berths on a smaller Sun take about 9 turns. Your own Cohorts' fields are drawn at once.
- Then every empire reads: "The stations around the Sun have been surveyed: N collector berths wait for their fields."
- From then on, faint markers stand on the free plots around the Sun: the **Collector Berths**.

**How many berths.**
- A berth is a free plot of the inner solar system within two plots of the Sun.
- A plot gets none if it holds another feature or an improvement, if it lies next to a city, or if it is an Asteroid
  plot.
- Counts seen:
  - with the Sun room (patch 16.1): **232 places** on a Giant map. The player's game gets this Sun when it converts;
    see "Patch 16.1 - Sun Room" for the other sizes;
  - without the Sun room (the old square map): the bench's Large map 94 and 97 places, the player's Giant map before
    the conversion 104 places, a default Giant map 120 places.

## Laying a field, step by step

### 1. Open Mass Quarries (from Mercury Disassembly)

Send a Swarm Rigger, an Orbital Assembly Swarm or a Belt Prospector to a Mercury or Asteroid Surface plot. Choose
**Open a Mass Quarry**.

| | |
|---|---|
| price | 1,000 gold (`iCost` 1000); the worker is kept |
| where | Mercury or Asteroid Surface; not inside another civilization's borders, not where a quarry already is, not on the Caloris Basin |
| an improvement already there | stays and keeps its yield (bench: a Mercury Solar Array kept 0/44/38); no new improvement can be built there afterwards |
| yield | 1 mass a turn; Deep Quarry 2 after 15 turns; Hollowed Crust 3 after 45 turns (Normal speed) |

- At Snail speed the ages are six times longer: 90 and 270 turns. This follows the module's speed rule (the help's
  "72 at Snail" = 12 x 6). It has **not yet been seen in a game**.
- Seen on the bench: three quarries gave 3, then 6 (turn 25), then 9 a turn (turn 55). The map pictures follow a few
  turns later: Mass Quarry, then Deep Quarry, then Hollowed Crust.
- Your automated workers never open quarries. Both round-16 builds are switched off for a human's automated workers.

**The stock.**
- Mass is kept for the whole empire, up to twelve Cohorts' worth.
- At Normal speed: 12 mass a Cohort and a cap of 144. The bench reached 144 and it held.
- At Snail speed: 72 a Cohort and 864, by the same rule.
- Quarries opened early are therefore not wasted.

### 2. Train a Collector Cohort (from Swarm Orchestration)

| | |
|---|---|
| cost | 6,000 hammers (`iCost` 6000); cannot be bought with gold |
| moves | 24 |
| where | a space city with a Cislunar or Deep Space Docking Bay; Earth cities never show it |
| when | only while your empire holds mass for one more field and a berth is open |

- When both conditions hold, every space city has **Collector Feedstock**, and the Cohort can be trained.
- Without feedstock the unit stays in the list, greyed, with "Requires Collector Feedstock" in red and the explanation.
  This was seen on the bench.
- The mass is taken when the Cohort is **finished**, not when you order it.
- Order one Cohort per field of mass. The bench ordered three Cohorts in one turn with mass for two:
  - two were built;
  - the third city's order was dropped, and its 6,000 hammers were lost.
  - This is how the engine treats an order that can no longer be trained.
- The Cohort cannot capture units.

### 3. Fly to a berth and lay the field

Move the Cohort onto a berth and choose **Lay a Collector Field**.

- The Cohort is used up. The field is yours for the rest of the game.
- A field cannot be pillaged, settled or built over.
- The build is offered only on a berth. It is greyed on a berth inside another civilization's borders.
- Units crossing berths and fields pay only the terrain's movement.
- Two Cohorts on the same berth share one build progress. The second one is not used up; take it to another berth.
- A field beside a city keeps its "unfurling" picture. The round never changes a city's plot or its eight neighbours;
  the bench checked this over 61 turns.
- You may found a city on a berth: the berth is cleared and the place is gone from the count. You may not found a city on
  a field.

## The five stages

The stage is the share of all places that hold a field, laid by anyone. It is the same for every empire and it never
goes back.

| stage | share of the places | fields on the bench's 97 places | fields on the new 232-place Sun | stage factor of your beam | on the map |
|---|---|---|---|---|---|
| 1 Glitter | the first field | 1 | 1 | 1.00 | scattered bright films |
| 2 Arcs | 15% | 15 | 35 | 1.10 | arcs bowed round the Sun |
| 3 Rings | 40% | 39 | 93 | 1.25 | bands that join into rings |
| 4 The Veil | 70% | 68 | 163 | 1.40 | a lattice over the Sun |
| 5 The Swarm Entire | 90% | 88 | 209 | 1.50 | the Sun dimmed |

- **Your map.** The tab lists the exact numbers for your map ("Fields for each stage: ..."). Both columns above were
  seen on the bench.
- **The news.** Every empire is told when a stage is reached: "The swarm around the Sun has reached a new stage: ...".
  A story with a picture comes with each stage.
- **The pictures.** The picture of a new stage spreads over several turns.
  - Stages 1-3 were done one turn after the news.
  - Stage 4 took 3 turns.
  - At 12 pictures a turn, the veils of stages 4 and 5 cover the old 109-plot Sun in about 9 turns each. The new
    577-plot Sun takes about 48 turns per veil, drawn from the rim inward (see "Patch 16.1 - Sun Room").
- **The time lapse on the bench** (the old Sun, 97 places, before patch 16.1). This was a script laying fields as fast as
  it could, not a real pace:

| stage | news on turn | picture done on turn | beam points (all fields the player's) |
|---|---|---|---|
| 1 | 9 | 10 | 1 |
| 2 | 11 | 12 | 16 |
| 3 | 13 | 14 | 48 |
| 4 | 15 | 18 | 95 |
| 5 | 41 | 44 | 132 |

**Beam points** follow your SHARE of the places (patch 16.1): your fields x the stage's factor x 104 / the number of
places, rounded down, at most 255. Your first field always gives at least 1 point. An entire swarm sends 156 points on
any map; on a 104-place Sun this is the old rule exactly (one field, one point at Glitter). On the new 232-place Sun the
bench counted:

| your fields | stage | beam points |
|---|---|---|
| 29 | 2 Arcs | 14 |
| 87 | 3 Rings | 48 |
| 157 | 4 The Veil | 98 |
| 214 | 5 The Swarm Entire | 143 |
| all 232 | 5 The Swarm Entire | 156 |

The time lapse above was measured before the patch, on 97 places, so its points are the old rule's. A real game's
pace at Giant / Snail has **not yet been seen in a game**. Mass, not hammers, sets the pace: more quarries, earlier.

## The beam and its dial

Open the History screen (Alt+Ctrl+H), tab **Swarm**. Under "The beam" the dial splits your points in eighths between
four uses.

- At the start, everything goes to research.
- [+] moves one eighth to that use. It takes the eighth from the largest other use.
- [-] gives one eighth back to research; on research itself, it gives the eighth to industry.
- Turning the dial is free, and the effect changes at once.
- Real mouse clicks on all eight buttons worked on the bench. A dim button does nothing.

| use | per beam point on it | seen on the bench (stage 4, 95 points, 8/8 on that use) |
|---|---|---|
| Research | +600 research in the capital; +1% research in every city per 4 points | capital research 91 -> 34,348 (57,000 flat from the beam); capital research modifier 37% -> 60% |
| Space industry | per 4 points: +80 hammers and +1% production in every space city | a space city's production 355 -> 2,207; modifier 99% -> 122%; back to 361 when the dial left industry |
| Laser sails | each of your round-15 flights gains 1% of a turn every turn per point; at most 60% of a turn a turn; never more than 40% off a flight | a 29-turn flight to Luyten's Star landed on turn 47 instead of 50 (sails on part of the way); in another run with sails at 8/8, a 29-turn voyage became 21 turns |
| Mirrors and shades | per 8 points, +5% on round 12's Sol stages M1, M2, V1, V2 | Venus's cooling crust (V1) ran at 155% and finished in 6 turns instead of about 10 |

- **The tab tells you what you get.** It shows your yield line by line. At stage 5 with 132 points, the research line
  read "+79,200 research in the capital, +33% in every city".
- **The beam lives in the capital.** The beam is carried by marker buildings in your capital, plus rectenna markers in
  your space cities for industry.
  - A forced recalculation changed nothing on the bench.
  - When the Palace moved, all markers followed at the next turn.
- **Mirrors are slow to show.** Round 12 reads its multipliers only every 10 turns, so the mirror effect can come up to
  ten turns late.
- **The round-12 cap.** While round 16 runs in a game, round 12's cap on those multipliers is 400%. Round 16 "runs" once
  a Sun has been found and the gate technology is known.
- **The older buildings stay.** The Solar Dyson Sphere, the Collectors, the Relays and the Matrioshka Brain keep what they
  gave before. The beam comes on top.

## The Swarm tab

The tab is the leftmost of the History screen's five tabs: Swarm, Voyages, World, Book, Ledger.

**The left side: a chart of the Sun, north up.**
- The Sun is a yellow disc, striped from The Veil on.
- A coloured square is a field in its builder's colour. A light-grey square belongs to an empire you have not met, or
  to one that has fallen.
- A grey dot is an open berth.
- A white frame is a city.
- A dark cross is a place that is not free.

**The right side, from the top:**
- the stage and the fields needed for each stage;
- "N collector fields of M places; K berths open";
- a forecast from the last 20 turns;
- the Keystone line;
- your mass ("Stock ... a turn. Quarries: new, deep, hollowed. Enough for N Cohorts");
- the dial;
- "Empires at the Sun" with each empire's fields, share and beam. An empire you have not met shows as "unknown powers".

**Seen on the bench.**
- Sizes: 1920 x 1080, 1366 x 768 and 1024 x 768.
- Every box fit, nothing was cut, and the title stayed clear of the tabs.
- The tab opened in 26-79 ms and drew in 18-40 ms.

## The Keystone and the Dyson victory

**Who gets the Keystone.**
- When the swarm reaches The Swarm Entire, the **Swarm Keystone** goes to the capital of the civilization with the most
  fields, **human or computer** (update r20, 2026-12-13, the player's wish "they should be able to win the Swarm
  keystone as well"; before it only a human could). A tie goes to whoever laid the earlier first field.
- That civilization needs at least 25% of the places. Once no berth is open, the largest share is enough.
- It is given once and never taken away.
- On the bench it went to the human on turn 42, with 88 of 97 places.
- In a game against rivals, the human held 34 fields (35%) and got it.
- Everybody else is told who set it, or "an unknown power".

**The victory.** The Dyson Swarm victory needs the **Dyson Swarm Coordinator and the Swarm Keystone**.
- The bench checked the victory rule's countdown: the Coordinator alone does not win, the Keystone alone does not win,
  both win.
- To make room for the swarm's work, two costs went down:

| | before | now |
|---|---|---|
| Kardashev Ascension (the last technology) | 6,000,000 | 650,000 |
| Dyson Swarm Coordinator | 160,000 | 80,000 |

- **The Coordinator's own rules are unchanged.** It is still built only in a solar-system city, with the Dyson Swarm
  victory switched on, and with its prerequisite buildings. Round 16 changes only its cost.
- **A computer player's Coordinator (update r20).** No computer player founds the space cities the Coordinator needs
  (a solar-system city of 100 citizens, a Solar Dyson Sphere, a Matrioshka Brain, five McKendree Cylinders). A computer
  player that holds the Keystone and knows the Coordinator's technology, while nobody has a Coordinator, the victory is
  switched on and none of its own cities could build one, pays three times the Coordinator's cost in gold (240,000 at
  Normal speed, at most a fifth of its treasury a turn) and then raises it in its capital. Everybody hears of it.

**Special cases.**

| case | what happens | seen? |
|---|---|---|
| a Mastery game (the player's game is one) | C2C does not end a Mastery game on one victory; round 8's Epilogue "The Kept Sun" waits for the Coordinator AND the Keystone | bench: the Epilogue fired only with both |
| a normal game, both buildings | the game ends: "... has won a Dyson Swarm Victory!!!" | bench, run e10 (random events off) |
| random events switched off | no berths and no swarm; the Coordinator brings the Keystone with it, with the message "No collector fields can be laid around a Sun in this game: our Dyson Swarm Coordinator carries the Swarm Keystone by itself." The tab shows a notice | bench |
| a map without a Sun (e.g. Pangaea) | the round sleeps, with no error; the Coordinator brings the Keystone | bench |
| a Coordinator that stood before the swarm began | its owner gets the Keystone at once, with 0 fields ("Our Dyson Swarm Coordinator stood before the swarm was laid out ...") | bench |

## Rivals

A computer player does not open quarries or train Cohorts. Since update r20 (2026-12-13) it works the swarm the way
a player does, with mass and a price for each field, and it can win the Keystone and the Dyson victory.

**Mass (update r20).** From Mercury Disassembly on, each computer player opens a hidden ("virtual") quarry every 8
turns at Normal speed, up to 8, and pays the quarry's gold for each (1,000 at Normal). They age and yield like yours
(1, then 2 after 15 turns, then 3 after 45 turns) into the same capped stock. Nothing is drawn on the map.

| rule | Normal speed | Snail speed (by the speed rule) |
|---|---|---|
| waits after Swarm Orchestration | 15 turns | 90 turns |
| then a purchase turn every (r20: was 6) | 3 turns | 18 turns |
| fields per purchase turn (r20: up to twice patch 16.1's) | up to 2 x (the places / 104, rounded, at least 1), as far as mass and gold reach | the same |
| price of one field (r20: mass added, gold raised) | one field's mass (12) and 1,500 gold (a quarter of the Cohort's 6,000) | 72 mass and 9,000 gold |
| one rival holds at most (r20: was 15%) | 50% of the places | the same |
| all rivals together hold at most (r20: was 45%) | no limit: the Swarm Entire needs 90%, so a swarm the computers build alone can finish | the same |

The numbers are constants at the top of `Assets\Python\Contrib\HzSunwardData.py` (section "rivals").

**Seen on the bench (update r20, 2026-12-13, waits shortened for the bench only).** On a Standard C2C_Sol map (184
places) eight computer players opened their virtual quarries, filled the Sun by turn 47 and the leader received the
Keystone; it paid 240,000 gold for the Coordinator and, in a game without Mastery, won the Dyson Swarm victory (turn
51-52). In a Mastery game (as the player's) no victory ends the game, for a computer player as for you. A real-pace
game and a race against a human have not been seen yet.

- **Seen on the bench.** Nine rivals took 43 of 97 places within 25 turns after the wait. A human who started later
  still had 54 places, reached stage 5 and received the Keystone. On the new 232-place Sun, three rivals bought 2
  fields each on turns 35, 41 and 47, every 6 turns, each field paid; none reached its cap.
- **Rivals help you too.** Their fields count for the stage, so they raise what your own fields give. They also take
  places you might want.
- **The news.** Each rival field is announced: "Rome has unfurled a collector field at the Sun." (the line was corrected
  after the bench).
- **Where rivals stop (before update r20).** Until 2026-12-13 computer players bought fields with gold alone, at most
  15% each and 45% together, and never received the Keystone, so the AI never won by the swarm. Update r20 changed
  this (above); what its bench saw is in `engine\NOTES_REBUILT20.md` (section Bench).

## What changed for a game that is already running

- **Patch 16.1 changes the map once.** A Giant Sol game made before the patch grows east on its first load after the
  install; see "Patch 16.1 - Sun Room". Apart from that:
- **Nothing until someone knows Swarm Orchestration**, apart from the two lower costs above and the new victory rule.
  - The bench played the player's own save (column 32) for ten turns with and without the round. Round 16 made zero
    calls, and the game was identical.
  - The turn time difference was +0.9% (noise). Memory was 1,617 MB against 1,610 MB.
- **The round-12 cap of 400%** applies only while round 16 runs in that game, never merely because it is installed.
- **Mirror Swarms** already near the Sun keep their plots. A plot with an improvement gets no berth.
  - This follows from the code.
  - It has **not yet been seen in a game** with real Mirror Swarms (the bench could not place one).
- **An owned Coordinator.** An empire that already owns an active Coordinator when the swarm begins receives the Keystone
  at once.

## Known limits

- **Fog of war (eased by patch 16.1).** Once you hold at least one field, you see the Sun and the plots within 3 of
  it in full colour, with no unit there. This needs the patch's engine, `rebuilt19b`.
  - Before your first field you still see the Sun as you last saw it, under the fog: a dull olive Sun and grey
    fields. Send a unit there to see it in full colour.
  - The sight has one side effect, first contact; see "Patch 16.1 - Sun Room".
  - Without the patch's engine (after the way back), the old fog returns, with no error.
- **Removing the round breaks saves.** A save in which a round-16 story has fired cannot be loaded after round 16 is
  removed ("Unreadable Save Game ... missing class EVENTTRIGGER_HZ_SW_FIRST_FIELD").
  - The same is true of a save holding any round-16 building, unit or map feature.
  - Saves made before the install load normally.
- **Random events must be on.** The swarm grows through the event engine. With random events off there is no swarm,
  and the Coordinator carries the Keystone. The Cohort's help and the berth's Civilopedia page say so.
- **Multiplayer.** The map pictures are written by each machine on its own and can drift apart between machines. The
  round is made for a single player.
- **The AI does not quarry and does not train Cohorts** (since update r20 it works with virtual quarries and bought
  fields instead, and can win - see Rivals).
  - Under AI autoplay of your own seat (a test tool), the bench saw no quarry, no Cohort and no field in 51 turns.
  - Under autoplay, the switch that keeps automated workers away from the two builds does not hold.
- **Stage pictures spread over turns.** At 12 pictures a turn, a stage's look comes about 1-9 turns after its news on
  the old Sun. On the new 577-plot Sun, the fields of a stage are restyled over up to about 20 turns, and each veil takes
  about 48 turns.
- **Picture limits.**
  - On the old Sun the ring's outline is octagonal, and small square veil tabs show at the Sun's four stepped corners.
    The new, rounder Sun has not been judged by a person.
  - The quarry cuts look faceted and grey; the Hollowed Crust overhangs a small rock.
  - The berths are faint.
- **Minor:**
  - Fallout or smog on a field plot hides its picture until it goes (the field still counts).
  - Two Cohorts on one berth share one build progress.
  - A damaged record that is rebuilt loses the fields' owners. This was seen only after the bench emptied a record by
    hand.

## Patch 16.1 - Sun Room

### What it is

On the old Sol map the Sun was small: about a hundred places for swarm fields on a Giant map. Patch 16.1 gives the
swarm a larger Sun.
- **Your running game** (a Giant C2C_Sol game, 164 x 164 plots) grows east by 24 columns to 188 x 164 the first time
  you load it after the install.
- In the new columns stand a larger Sun (577 plots, **232 places** for fields), Mercury straight south of it and
  Venus south-west of it.
- The old Sun, Mercury and Venus become plain inner-system space. Earth and everything on it are not touched.
- **New games** get the same corner through a map option, "Sun room", which is on by default.
- **A new engine, `rebuilt19b`,** makes the growth possible and lets every empire that holds swarm fields see the Sun
  and its ring in full colour.

### The first load of your game

When you load your game for the first time after the install:
- The usual "recalculate modifiers?" question may come first. The bench saw it on the converting load and answered
  No. The conversion does not wait for the answer.
- The map grows to 188 x 164 while the save is read. Then the new corner is laid out once, and a message says: "Sun
  Room: the map has grown east - the new, larger Sun stands there with Mercury and Venus beside it." The message fades
  after a few seconds, and nobody has yet seen it on screen.
- The minimap shows the whole wider map. Like any space you have not explored, the new columns stay black until one of
  your units has seen them.

**What the conversion moves.**
- Mercury grows from 29 to 61 plots. Its old plots are copied across with their features, and the Caloris Basin
  moves with them. Mercury now stands straight south of the new Sun.
- Venus keeps its 69 plots and Maxwell Montes, now south-west of the Sun.
- The old Sun (109 plots), the old Mercury and the old Venus become plain inner-system space.
- The new columns get the outer bands, the asteroid belt, Kuiper-belt objects, the Oort cloud in the corners and 14
  new space resources. All 3,936 new plots are workable and yield like the old side's.
- Deep Time's climate record, Earthworks' record and round 16's own record are moved to the new plot numbers. The
  bench's copy of your game held none of them. On a test game with a running climate, works and 20 swarm fields, every entry kept its
  place, and the next ten turns of climate changes hit the same 131 plots as in the unconverted game.
- The bench checked on a copy of your game that nothing else changed: the same 59 cities, the same 2,142 units and the
  same 24 players. No painted plot is owned, improved, under a unit, a city or next to a city; the nearest city is 19
  plots away. The 86 queued production orders with a delivery plot kept their target.

**Which games convert.** Only a game that meets all four conditions:
- it uses the C2C_Sol map;
- it is exactly 164 x 164 plots (Giant);
- it was made before the "Sun room" option existed;
- it is loaded with the patch's engine.

Any other game loads as before. A converted game never grows twice.

### Your old saves are the way back

- **No save file is changed** by the install. The conversion happens in memory. Only a save you make afterwards is 188
  columns wide.
- **Your saves from before the first load are the way back.** They stay exactly as they are.
- **A game played on 16.1 should stay on 16.1.** A converted save still loads without the patch, but then:
  - nothing in the game knows the moved records any more. Deep Time would aim its climate changes at different plots;
  - a swarm on the new Sun would be over-counted: the old beam rule counts fields, not shares. 214 fields at stage 5
    give 255 points instead of 143.
- To leave the patch, go back to a save from before the conversion.

### When the new Sun is NOT laid out

If round 16 has already begun in a game when it converts, the old Sun is kept. "Begun" means that the swarm's record
holds any field or any Mass Quarry. The map still grows by its 24 columns, but nothing is painted there. The message
says: "Sun Room: this game's Dyson swarm has already begun around the old Sun, so the new Sun was NOT laid out. The map
keeps its extra columns unpainted."
- The bench saw this on a test game with 20 fields. The fields kept working, and Deep Time and Earthworks were moved
  correctly.
- Your own game is far from the swarm technologies (column 32 of 188), so it will get the new Sun.

Two rarer messages can come instead:
- "some records of this game could not be moved to the wider map": nothing is painted, and the game tries again at the
  next load;
- "plots next to units, cities or borders were left": those plots are painted at a later load.

Neither happened on the bench's copy of your game.

### The new Sun in numbers

| | old Sun (your game before the patch) | new Sun (Giant, Sun room) |
|---|---|---|
| Sun plots | 109 | 577 (radius 13.5, centre at column 169, row 70) |
| places for fields | 104 | 232 (112 in the first ring, 120 in the second) |
| fields for stages 1-5 | 1 / 16 / 42 / 73 / 94 (by rule) | 1 / 35 / 93 / 163 / 209 (seen) |
| Mercury | 29 plots | 61 plots |
| Venus | 69 plots | 69 plots |
| map | 164 x 164 = 26,896 plots | 188 x 164 = 30,832 plots |

The Cohort's cost, the mass per field and the stage percentages did not change. So the whole swarm is a larger work:
209 Cohorts to reach The Swarm Entire instead of 94. The larger Mercury gives room for twice the quarries. The
designers' estimate, for a strong empire alone with 20 quarries, is 45 turns at Normal or 266 at Snail from Swarm
Orchestration to stage 5. That is an estimate and **not yet seen in a game**.

### The beam by share

- Your beam points now follow your share of the places, not your number of fields. An entire swarm sends 156 points
  on every map, so the rewards measured on the old Sun keep their size.
- **The first field gives 1 point,** so it switches the beam on at once, even on the large Sun. By the share alone, a
  field on the 232-place Sun is worth less than half a point at Glitter.
- The examples are in "The five stages" above: 29 fields at Arcs give 14 points, 214 at The Swarm Entire give 143.
- The Civilopedia's concept page explains the same rule ("less around a larger Sun").

### Rivals on the large Sun

A computer rival buys **2 fields** on each purchase turn on the 232-place Sun: the places divided by 104, rounded, at
least 1. It pays 600 gold at Normal speed for each field. The wait (15 turns at Normal) and the period between
purchases (6 turns) did not change, and neither did the caps (15% for one rival, 45% for all). On the bench three
rivals bought 2 fields each on turns 35, 41 and 47.

### The veil from the rim

- The map has at most 12 pictures a turn for all of round 16, rivals' fields included. Your own Cohorts' fields are
  drawn at once.
- At stages 4 and 5 the veil is laid over the Sun from the rim inward, so the edge darkens first and the centre last.
- On the 577-plot Sun one veil takes about 48 turns to close. The bench saw the first rings at the rim, for both veils;
  the fully closed veil is **not yet seen in a game**.
- At Snail speed the stages themselves take longer, so the veil should keep closer pace with them. That is arithmetic.

### Seeing the swarm through the fog

- With the patch's engine, every empire that holds at least one field sees the Sun and the plots within 3 of it in
  full colour, with no unit there. On the new Sun these are 937 plots.
- The sight is given again after each load.
- On the bench the Sun stood in full colour while the rest of space lay grey under the fog. It looked the same as
  with a unit beside it.
- Empires without fields see nothing new.

**Side effect: first contact.** If another empire's border grows over a plot you see this way, you meet that empire,
even with no unit or border of your own nearby. This is how any scout meets a neighbour, and it is accepted as it is.
- The bench saw the contact happen when it founded a test city beside the ring.
- What the meeting looks like on screen (the first-contact greeting) is **not yet seen in a game**.
- It can happen late in a game, when the borders of colonies on Mercury or Venus reach the Sun's surroundings. Those
  colonies stand about 4 plots beyond the sighted plots.

### New games: the "Sun room" option

The C2C_Sol map has a third option, "Sun room":
- **On** (the default) adds columns on the east: 5 cells of 4 plots up to Large, 6 from Huge. The larger Sun,
  Mercury and Venus stand in them.
- **Off** gives the old square map.

| size | grid with the Sun room | Sun plots | places (by the layout rule) | played on the bench |
|---|---|---|---|---|
| Standard | 144 x 124 | 349 | 184 | yes, 10 turns |
| Large | 160 x 140 | 421 | 200 | no (played only with the option Off: 140 x 140) |
| Giant | 188 x 164 | 577 | 232 | yes, 10 turns, then the swarm to stage 5 |
| Gigantic | 200 x 176 | 665 | 248 | yes, 10 turns (the widest grid) |

- Every new game the bench started was laid out by the rule, plot for plot. Each started with an empty error log, and
  all starting places were on Earth.
- The places for Standard and Gigantic come from the layout rule. The bench counted them only on Giant.
- Memory at the widest map (Gigantic) peaked at 3,149 MB of the game's 4 GB.
- The other sizes (Duel to Small, Huge) follow the same rule. Of them only a Duel test game (108 x 88) was started.

### What it costs

- **Turn time:** about **+11% processor time per turn** on your converted game. The bench measured 11.56 s against
  10.44 s, over 20 turns each. The map has 14.6% more plots.
- **Memory:** your converted game used 15-30 MB more at its peak.
- **Loading:** a converted game loads as fast as before (38.8 s against 37.1 s on the bench).
- **The engine itself** without the patch's files is not slower than the old one.
- **With the Sun on screen**, three turns each way at a busy PC showed no difference. A real measurement on a quiet PC
  is still owed.
- **The swarm's own work on the large Sun** (measured on a busy PC): a few to 66 ms a turn. The first search for the
  Sun took 6 turns (126 ms on its last), and a turn on which the bench laid 70 fields at once took 207 ms.

### Known limits of the patch

- **No engine log of the conversion.** The engine is meant to write `HorizonsGrow.log`, but with the game's logging
  switched off it writes nothing. A conversion shows itself in other ways:
  - the map is 188 columns wide;
  - the patch's own record in the game says "done" (or "refused" with its reason);
  - its lines are in `PythonDbg.log`;
  - your save from before the conversion is still there.
- **An old error flood that is not this patch's.** Reloading a C2C_Sol game saved on turn 0 fills `PythonErr.log` with
  "unidentifiable C++ exception" lines from the unit buttons (`isActionRecommended`). The bench found the same without
  the patch, on the old engine and the old map script, so it is an older fault. Games past turn 0, including yours,
  never showed it.
- **Checked by reading only:** start distances and river crossings on the new plots (the strip is space and has no
  rivers), and Ctrl+Shift+R with the sight flags.
- **The west after the move** is an empty band of inner-system space where the Sun, Mercury and Venus stood. Nothing
  new is put there.

## Removing round 16 or patch 16.1

All commands run from the `HorizonsDev` folder, with the game closed.

**Taking out patch 16.1 only.** The engine goes first, then the files:

    python -B tools\integrate.py engine use rebuilt18
    python -B tools\integrate.py remove SL SM
    python -B tools\integrate.py check --dll rebuilt18

- `remove SL SM` refuses while the patch's engine is in use. That is why the engine goes first.
- These two steps were proven three times on a copy of the game. Afterwards the game is the pre-patch game byte for
  byte: the old map script and the old Sunward rules are back.
- A game played on the patch should not come along; see "Your old saves are the way back".

**Taking out the whole round.** Round 16 cannot be removed while patch 16.1 is installed. So take out the patch first
(above), then:

    python -B tools\integrate.py remove SW SU ST MF DY SF
    python -B tools\integrate.py check --deep --dll rebuilt18

The two removals were each proven on their own. The sequence of both together has not been run end to end.

- Round 16 goes as one unit. It must be removed before any round-15 batch.
- The removal deletes the round's files, the three Python modules, the models and pictures, and the hooks into older
  rounds.
- Afterwards, the Dyson Swarm victory is round 8's again: the Coordinator alone. The two costs return to their old
  values.
- **Read "Known limits" first.** A game played with round 16 usually cannot be continued after the removal.
