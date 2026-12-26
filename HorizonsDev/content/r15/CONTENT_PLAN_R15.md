# Round 15 "The Long Voyages" - content plan (DESIGN, nothing installed)

`r15-design`, 2026-12-06. Tables: `plan\ships_r15.tsv`, `plan\techs_r15.tsv`, `plan\items_r15.tsv`,
`plan\events_r15.tsv`, `BATCHES_R15.tsv`; mechanics with engine facts: `PYTHON_SPEC_R15.md`; for the player:
`HZ\content\ROUND15_GUIDE.md`. The tables are written by `plan\_work\make_tables_r15.py`; change numbers there.

**In one paragraph.** The twelve live ships keep their names, costs and Depart mission. Round 15 adds what happens
after the feast: a ledger that knows where each ship is, a real arrival, a colony that grows through four stages,
and news that crosses the distance at light speed. What comes home is information: standing research and culture
from a marker building per colony, a jump of research with each message, 54 stories. Rivals launch by a rule of
their own. Nine technologies, sixteen buildings, wonders and one project, a Voyages tab in the History screen. No
engine change, no map change, no new unit.

**Count:** 9 technologies; 8 buildings, 2 national wonders, 5 world wonders, 1 team project (16); 48 markers;
54 events; 1 tab; 2 Python files.

**A correction to the decisions file.** Its column numbers ("road starts at 160") are those of the layout before
round 14. In the live tree (generation r14, 188 columns) the interstellar road runs from Beamed Propulsion (167)
to Stellar Husbandry (185); the yard and the first two worldships come at 178, the last seedship at 185, the
last technology of the game at 188. All columns below are live columns.

---

## A. The ledger

**Record.** Per player, per departed ship: launch turn, travel turns, light delay, the stage whose news has come
home. Everything else is computed (spec section 2). *Why:* four numbers per ship cannot go stale, and a save
without them can be rebuilt from the Departure Halls.

**A ship is found, not reported.** The pulse sees a Departure Hall with no ledger entry and writes one. The same
path serves a new game, a running game (decision 2.4) and the rivals. The entry outlives the hall.

**The twelve ships** (`plan\ships_r15.tsv`; years are the ones the live texts already publish, so the ledger
must use them; cruise speed = distance / years):

| Star | Kind | ly | Years | Speed (c) | Tech (column) | Study the live text names | Arrival, Normal | Arrival, Snail |
|---|---|---|---|---|---|---|---|---|
| Lalande 21185 | seedship | 8.3 | 200 | 0.042 | Embryo Colonization (179) | Crowl, Hunt and Hein 2012 | 20 | 120 |
| Alpha Centauri | worldship | 4.37 | 250 | 0.017 | Generation Ships (178) | Goddard 1918 | 25 | 150 |
| Gliese 1061 | seedship | 12.0 | 280 | 0.043 | Interstellar Deceleration (179) | as Lalande; magnetic sail 1991 | 28 | 168 |
| Luyten's Star | seedship | 12.3 | 290 | 0.042 | Ecosynthesis (183) | as Lalande | 29 | 174 |
| Barnard's Star | worldship | 5.96 | 300 | 0.020 | Generation Ships (178) | target of Project Daedalus 1973-78 | 30 | 180 |
| Wolf 1061 | seedship | 14.1 | 340 | 0.041 | Planet Engineering (183) | as Lalande | 34 | 204 |
| Gliese 1002 | seedship | 15.8 | 380 | 0.042 | Artificial Planets (184) | as Lalande | 38 | 228 |
| Tau Ceti | worldship | 11.9 | 400 | 0.030 | Antimatter Rockets (183) | Bond and Martin 1984 | 40 | 240 |
| Epsilon Eridani | worldship | 10.5 | 420 | 0.025 | Cosmic Perspective (179) | Shepherd 1952 | 42 | 252 |
| Teegarden's Star | worldship | 12.5 | 420 | 0.030 | Astroengineering (184) | Chrysalis, Project Hyperion 2025 | 42 | 252 |
| Ross 128 | worldship | 11.0 | 440 | 0.025 | ACNP Propulsion (182) | Bernal 1929 | 44 | 264 |
| TRAPPIST-1 | seedship | 40.7 | 970 | 0.042 | Stellar Computing (185) | as Lalande | 97 | 582 |

UNVERIFIED: the cruise speeds the studies themselves give (not fetched; Bond and Martin's world ships and Chrysalis
are slower than the live years imply). The ledger shows the live years; a text author who quotes a study's own
speed fetches it.

**Years to turns.** One turn is ten years at Normal speed, scaled by the speed percent:
`turns = ceil(years x speed percent / 1000)`. All nine speeds are in `ships_r15.tsv` (Ultrafast 7 turns to Alpha
Centauri, Eternity 250). *Why ten:* the game's own calendar runs 5 to 16 years a turn in its last third at Normal
(`CIV4GameSpeedInfo.xml`), and round 8's flat Landfall timer was 40 turns; ten keeps the nearest stars at 20-30
turns. *Pace check (decision 2.6):* from Generation Ships (178) to the last technology (188) are 67 technologies;
at the calendar's own rate of about 1.25 turns a technology that is about 85 Normal turns (UNVERIFIED: an
estimate, the bench measures it). Alpha Centauri launched at once: word of landfall on turn +26, the last stage on
+61. Lalande 21185: +21 and +56. TRAPPIST-1 arrives after a normal game has ended, and the screen says so: 970
years is the honest number.

**Stages.** Landfall at arrival; Foothold about 80 colony years later; Settlement about 200; Daughter World about
350 (Normal: +8, +20, +35 turns; at least two turns apart at any speed). The same timers for both kinds; the texts
differ (a worldship empties a town; a seedship raises its first children). *Why fixed timers:* nothing the player
does at home can reach the colony, and a timer the player cannot touch needs no interface.

**Light delay.** Every message takes its distance in years: `max(1, ceil(ly x speed percent / 1000))` turns
(Normal: 1 turn from Alpha Centauri, 5 from TRAPPIST-1; Snail: 3 and 25). Every effect at home hangs on the NEWS
turn, never on the event. The screen shows both: "arrived (expected) - word due in 3 turns".

**Owner destroyed.** The ship flies on. Its entry becomes an orphan: later stages are world news, nobody gets a
marker, and one story (The Orphan Ship) lets a civilization that had met the owner keep its watch.

**Who owns a daughter world.** One ship per star world-wide stays the rule (`iMaxGlobalInstances 1`). The colony
belongs to the PLAYER whose ship it was; its markers stand in that player's capital and move with it; conquest
does not transfer them. Word of Landfall, the Voyage station, stays team-wide as round 8 made it.

**What rivals see.** Every civilization that has met the owner sees the ship in the Voyages tab (star, launch,
expected arrival, last announced stage) and gets the world news lines. Ships of unmet civilizations show as "an
unknown power". No rival gets any effect from another's colony.

## B. What comes back

Information only. No food, people, gold or units.

**Standing effects: one marker per colony, replaced at each stage** (48 buildings `BUILDING_HZ_LV_<STAR>_S1..S4`,
`iCost -1`, in the capital, effects in XML). Cumulative values per colony:

| Stage | Worldship (culture first) | Seedship (research first) |
|---|---|---|
| Landfall | capital +60 culture, +40 research; 1 great artist point | capital +40 culture, +60 research; 1 great scientist point |
| Foothold | +120 / +80; empire +1% culture | +80 / +120; empire +1% research |
| Settlement | +240 / +160; empire +2% culture, +1% research; +1 happiness in every city | +160 / +240; empire +1% culture, +2% research; +1 happiness |
| Daughter World | +400 / +250; empire +3% culture, +2% research; +1 happiness; 4 points | +250 / +400; empire +2% culture, +3% research; +1 happiness; 4 points |

*Measure:* the live Departure Hall gives +160 / +160, +2% research empire-wide, +1 happiness in every city at
once. A colony at its last stage is worth about one and a half halls, sixty turns later. A player with six
colonies ends near +15% research and culture.

*Why markers:* XML effects survive a recalculation; city values written by Python do not (`R14\BENCH_R14.md`).
The tags are the Departure Hall's own; no "+N from every X" tag (the doubling bug that waits for rebuilt17).

**Bursts: one per message.** At the news of each stage: research worth 10 / 10 / 15 / 25 percent of the cost of
the technology being researched (x 1.5 with the Long Watch Receiver). A colony's four messages are worth 0.6 of a
technology; twelve colonies about seven technologies over the whole endgame. *Why a share of the current cost:*
it is the same at every game speed and cannot overflow.

**A feast** at word of landfall (the happiness timer of the Depart outcome, in the capital).

## C. The stories

54 new events (`plan\events_r15.tsv`); the eight live letters of the worldships stay as they are.

| Group | Events | Trigger | Gives |
|---|---|---|---|
| First Light of <star> | 12 | the ship is past 90% of the way and the message has crossed the rest | culture / or gold for research |
| Word from <star> | 12 | the Landfall marker (news of arrival) | a feast / or great people points |
| A Voice from <star> | 12 | the Daughter World marker | culture / or research |
| Stage stories | 4 | first Foothold and first Settlement, worldship and seedship | small culture / research |
| Programme stories | 14 | see the table file | small; one golden age (three Daughter Worlds) |

Each row names the real fact it rests on and where that fact was checked. Rules for every text: the truth table
of `INTERSTELLAR_OPTIONS.md` section 4; a candidate planet stays a candidate; a story says what the colonists do
and what was known on Earth in 2026, and invents no discovery (Tau Ceti: "the ship arrives not knowing what it
will find, and the text does not say"); no life is found anywhere (The Quiet Air). Every event has one choice
that costs nothing.

## D. The screen

A fourth tab, "Voyages", in the History screen. *Possible under rule 10:* round 13 gave `HzHistory` a run-time
registry (`registerTab`, HzHistory.py 2358-2367); `HzVoyages` registers from its own file as `HzDeepTime` does, and
no older file changes. A chart of the near sky with every known ship on its way, a table of ships, a card per
colony (spec section 9). Drawn when opened; nothing runs while it is closed. The Book (the History screen's
chronicle) gets a line for each launch, landfall and daughter world through `registerFacts`.

## E. Rivals

**Proven:** nothing in the engine will ever launch for an AI. It does not train the ships (`AI_unitValue` is 0
for UNITAI_MERCHANT, CvPlayerAI.cpp 10810-10822), cannot build the yard (an orbital city of more than 120), and
never runs an outcome mission.

**Recommendation: a launch rule in Python, on the AI's own turn** (spec section 6). When an AI team has held a
ship's technology for 15 turns, the star is free, its largest city can spare the citizens and its treasury the
price (one gold per hammer of the ship; decision 20: a tenth of that, and the city keeps 3 citizens, not 25), Python creates the ship, performs what Depart does (citizens, Departure
Hall, culture, the live news) and removes it. Creating the unit is what takes the star for the whole world
(CvUnit.cpp 398, CvGame.cpp 4981-4992), exactly as for a human. From there the rival's ship is an ordinary ledger
entry: it arrives, its colony grows, its capital gets the markers.

**Consequence.** The halls are real, so `HzCrescendo` counts them: an AI with four reaches The Fleet Is Away and,
with stations 1 and 2 and the 150,000-hammer finale, can win the Voyage. *Is that right?* Yes, within limits: a
race nobody else can run is not a race, and the player sees every rival launch in the news and the tab. *What
stops a runaway:* humans first (the 15-turn lag); a 12-turn gap between one AI's launches; the price in citizens
and gold; a reserve (an AI never takes a star if a human team could then no longer reach four); at most four
ships per AI team; twelve stars in all.

**Alternatives.** (b) Cap AIs at three ships: rivals colour the sky but can never win the Voyage this way.
(c) No AI launches; the ledger is for humans only (hotseat and network games still race). (d) A project per
star that an AI city builds (`AI_projectValue`, CvCityAI.cpp 6454-6490): the engine would make the choice, but
projects have no Python gate (CvPlayer.cpp 6947-7022), so twelve new projects would need a second launch path for
humans too. Not recommended.

**UNVERIFIED, for the bench:** how large the rivals' cities and treasuries are at columns 178-185 (the numbers
above are first guesses and are constants), and that a Departure Hall given to an Earth city behaves.

## F. The Landfall rule

Replace it, from round 15's own file. `HzCrescendo` looks its rules up in a dictionary at pulse time
(HzCrescendo.py 483-493, 636); `HzVoyages` puts its own function under `"landfall"` at start, on load and on its
first pulse, and keeps the old one. New rule: Word of Landfall when the word of the team's first real arrival is
in (The Fleet Is Away still has to stand first: that gate is round 8's own). A team that already had The Fleet Is
Away when round 15 became active keeps the flat 40-turn timer; a marker already owned is never taken. Remove
round 15 and the dictionary is the file's again: nothing to undo (spec section 7).

*Effect on pace:* Landfall no longer waits 40 turns after the fourth hall but for the first ship. A player who
sends Lalande 21185 or Alpha Centauri first and the fourth ship twenty turns later has Word of Landfall almost at
once after The Fleet Is Away. See question 2.

## G. Technologies: nine

**The 36 live interstellar technologies and their live columns** (`R14\research\live_interstellar.tsv`):
Space Telescopes 119; Overview Imagery 122; Exoplanet Discovery 130; Adaptive Optics 139; Asteroid Belt Probes
139; Jovian Exploration 142; Exo-Earth Imaging 156; In-Space Assembly 157; Pulsar Navigation 160; Kuiper Belt
Exploration 161; Astrogation Constellation 163; Artificial Life 164; Deep-Time Semiotics 164; Orbital
Megastructures 164; Artificial Nucleosynthesis 165; Comet Harvesting 166; Beamed Propulsion 167; Directed-Energy
Deflection 167; Gossamer Structures 169; Interstellar Precursors 169; Self-Replicating Machines 170; Founder
Populations 173; Replicator Safeguards 176; Spacepunk 176; Worldship Societies 176; Interstellar Laser Links 177;
Colony Governance 178; Cultural Evolution 178; Generation Ships 178; Embryo Colonization 179; Interstellar
Deceleration 179; Gravitational Lensing 180; Gravity Control 182; Hypertelescopes 182; Ecosynthesis 183; Stellar
Husbandry 185.

**The nine** (`plan\techs_r15.tsv` has Types, costs, anchors and, per row, why the subject is not among the 36):

| Technology | Cell | Arrow from | Also needs | Existing technology that now needs it | Real anchor |
|---|---|---|---|---|---|
| Mission Autonomy | 171 / 17 | Automated Mathematics | - | Embryo Colonization (179) | Remote Agent, Deep Space 1, 1999 |
| Delay-Tolerant Networking | 172 / 17 | Mission Autonomy | - | Interstellar Laser Links (177) | Bundle Protocol, RFC 4838 / 5050, 2007 |
| Local Interstellar Medium | 173 / 17 | Delay-Tolerant Networking | Interstellar Precursors, Heliophysics | Interstellar Deceleration (179) | IBEX 2009, Voyager 1 2012, IMAP 2025 |
| Interstellar Dust Shielding | 173 / 7 | Nanotroids (layout arrow) | Nuclear Pulse Propulsion | Generation Ships (178) | Daedalus erosion shield, 1978 |
| Atmospheric Biosignatures | 182 / 19 | Lunar Biorepository (layout arrow) | Exo-Earth Imaging, Gravitational Lensing | Planet Scanning (183) | Lovelock 1965; Sagan and others 1993 |
| Exocartography | 183 / 11 | Planet Cracking (layout arrow) | Hypertelescopes | Jovian Terraforming (184) | HD 189733 b map 2007; EPOXI 2009 |
| Wait Calculation | 184 / 3 | Antimatter Rockets | Generation Ships | Stellar Husbandry (185) | Kennedy, JBIS 2006 |
| Deep-Space Parallax | 184 / 17 | Pulsar Timescale | Interstellar Laser Links | Artificial Stars (185) | New Horizons, April 2020 |
| Red Dwarf Habitability | 184 / 19 | Engineered Radioresistance | Planet Scanning | Stellar Husbandry (185) | Joshi and others 1997; Proxima flare 2016 |

Costs by the column's rule: 93,709 (171), 102,440 (172), 111,986 (173), 159,944 (182), 166,029 (183), 172,549 (184).

**Weave check, proven on a copy** (`plan\_work\wv\r14x`, a copy of `R14\weave`; nothing under `HZ\final` or
`R14` was written). The copy first reproduced the installed plan byte for byte (652 technologies, 0 violations).
With the nine rows added (`weave\r15_rows.py`): `techweave.py build` 661 technologies, 0 problems, rounds 7, 8
and 11 identical to their frozen plan "in every field but x_new and the amended AND lists"; `layout`; `check`
**0 violations** (`plan\_work\check_r15_dryrun.txt`): no cycle, no dead end, no cell clash, no arrow through a
cell, no tangle, no arrow over 3 columns, no optional technology made mandatory. No live technology moves (0 of
1,596 cells). Of the 652 older rows, five change and only by an appended AND: Generation Ships, Embryo
Colonization, Interstellar Laser Links, Interstellar Deceleration, Stellar Husbandry (two). Three core
technologies gain one AND each: Planet Scanning, Jovian Terraforming, Artificial Stars. No column is added: the
tree stays at 188.

*Three arrows are layout arrows* (the true sources sit where an arrow would cross a cell; the checker refused
Planet Scouting -> Exocartography, Hypertelescopes -> Exocartography and Nuclear Pulse Propulsion -> Dust
Shielding). The real prerequisite is in the AND list each time. Round 14 did the same.

*Room:* two clean cells are left before the ships (173 / 19) and among the late columns (184 / 13); columns 186
and 187 are nearly empty but only Kardashev Ascension (188) could depend on a technology there, and it already
has four ANDs. A tenth or eleventh technology is possible; more would need the tools to open a column.

*For the tools agent:* the real weave is a generation r15 with round 14 frozen (as `make_weave_r14.py` built
r14 on r12); there the slots are the live columns themselves. `r15_rows.py` in the copy uses the older numbering
(live column minus 7) only because the copy is still generation r14.

## H. Buildings, wonders, projects: sixteen, and the 48 markers

`plan\items_r15.tsv`. Every name and Type checked against the live game (37,732 names, 43,583 Types;
`plan\_work\names_r15.py check`: 0 clashes for technologies, items and events).

| Kind | Item | Technology | Anchor |
|---|---|---|---|
| building | Flight Autonomy Testbed | Mission Autonomy | Remote Agent Experiment 1999 |
| building | Custody Relay Node | Delay-Tolerant Networking | Bundle Protocol custody transfer |
| building | Hypervelocity Dust Range | Interstellar Dust Shielding | dust accelerators, Heidelberg and Boulder |
| building | Heliopause Observatory | Local Interstellar Medium | Voyager 1 and 2 beyond the heliopause |
| building | Earthshine Observatory | Atmospheric Biosignatures | Earth's spectrum in earthshine, 2002 |
| building | Light Curve Works | Exocartography | EPOXI 2008-09 |
| building | Parallax Baseline Station | Deep-Space Parallax | New Horizons 2020 |
| building | Terminator Climate Laboratory | Red Dwarf Habitability | Joshi and others 1997; THAI 2020-22 |
| national wonder | Long Watch Receiver | Delay-Tolerant Networking | arraying for Voyager 2 at Neptune, 1989; bursts x 1.5 |
| national wonder | Wait Calculation Bureau | Wait Calculation | Kennedy 2006 |
| world wonder | Project Lyra | Mission Autonomy | study of missions to 1I/'Oumuamua and 2I/Borisov, 2017- |
| world wonder | Project Hyperion | Interstellar Dust Shielding | generation-ship design competition, 2024-25 |
| world wonder | Interstellar Mapping and Acceleration Probe | Local Interstellar Medium | NASA IMAP, launched 24 September 2025 |
| world wonder | Large Interferometer for Exoplanets | Atmospheric Biosignatures | the LIFE proposal, 2017- |
| world wonder | Exo-Earth Imager | Exocartography | Labeyrie's 1999 proposal |
| team project | Atlas of the Daughter Worlds | Exocartography | sober extrapolation; adds planets to the tab |

Costs by the house rules (`ROUND14_GUIDE.md`): a world wonder costs its era's core median; buildings by the
FutureBuildings style. No capstone: the programme's crown is the Daughter World markers, and they cannot be
bought. Wonder facts marked in the table must be fetched by the author before the text is written (LIFE's status,
the Exo-Earth Imager's numbers, IMAP's instruments).

## I. Batches

`BATCHES_R15.tsv`. All nine codes are free in the registries of rounds 11-14, in `pack_batches_r14.tsv`, among the
module's file codes and in `HZ\staging` (NC stays reserved).

| Code | Kind | Holds | Model | People |
|---|---|---|---|---|
| LV | Python | ledger, pulse, rivals, Landfall rule, story rules | HzGrandeur / LG; HzCrescendo._keep | 2 authors, 1 reviewer |
| LO | Python | the Voyages tab | HzDeepTime.worldPage | 1 author |
| LT | thread | 9 technologies; weave generation r15 | round 14 threads | tools agent + 1 author |
| LH | XML | 8 buildings, 2 national wonders | a round-14 thread batch | 1 author |
| LW | XML | 5 world wonders, 1 project | round 14 wonders; round 8 projects | the LH author |
| LK | XML, generated | 48 markers | Departure Halls (AX), Voyage markers (round 8) | tools agent |
| LS | events | 36 star stories | AX letters | 2 authors, 1 reviewer |
| LP | events | 18 stage and programme stories | AX letters, round 5 sagas | 1 author |
| LI | pictures | about 33 buttons, 5 wonder pictures, up to 18 event pictures, 1 chart plate | round 14 | 1-2 painters |

With one bench agent and the integrator: twelve to thirteen agents, in two waves (LV, LT, LK first; then the rest).

## J. Risks and tests

**The bench must prove**

1. *The running game:* a save with Departure Halls and no ledger: entries seeded with the right launch turns, an
   overdue ship caught up in one pulse with one message, a team that already had The Fleet Is Away keeps its timer.
2. *Time lapse:* a scenario that launches all twelve and runs to the last stage at Ultrafast: every news turn
   equals `ships_r15.tsv`; markers replaced, never doubled; values unchanged by a forced recalculation; the capital
   moved in between.
3. *Rivals:* an AI game from column 178 on: do rivals launch at all (city size, gold), how many by column 188,
   can a human always still reach four; a human building a ship the AI takes (is the production refunded:
   UNVERIFIED); a hall in an Earth city; an AI at The Fleet Is Away.
4. *Landfall:* the hook after load and after a Python reload; with round 15's file removed the old rule answers.
5. *Removal and return:* remove round 15 from a game with colonies, play, install again.
6. *Cost:* under 20 ms a turn for all players with twelve ships in ledgers (spec section 11); events off.
7. *The weave:* generation r15 emitted and verified by the tools (`techweave.py verify`), the 0-violation dry run
   repeated on the real generation.

**Only a person's eyes can judge:** the chart and table at the player's resolution; whether 25 turns to Alpha
Centauri feels like waiting or like forgetting; whether rival launches read as a race or as noise; the tone of
the 54 stories.

**Risks.** (1) Rivals never qualify, or all qualify at once: the constants are guesses until the bench has
measured an AI's late game. (2) Landfall comes much earlier than before for a player who launches a near ship
first (question 2). (3) With events off nothing runs (as rounds 8, 11, 13). (4) The pace estimate of 85 Normal
turns from column 178 to the end is an estimate; if the real endgame is shorter, lower `YEARS_PER_TURN`'s
divisor (one constant) rather than the stage years. (5) A ship that is built but never departs holds its star for
ever: live behaviour, unchanged, now visible in the tab.

---

## Questions for the coordinator

1. **May a rival win the Voyage?** The rule lets an AI team reach four ships and so The Fleet Is Away.
   *Recommendation:* yes (cap 4, humans first, reserve). Alternative: cap 3, rivals never win it by this road.
   The plan stands on "yes"; the cap is one constant.
2. **Landfall with no minimum wait?** With real arrivals, Word of Landfall can follow The Fleet Is Away at once.
   *Recommendation:* accept it; the wait has been served, only earlier. Alternative: also require 10 turns x
   speed after The Fleet Is Away (one line in the rule).
3. **Project Lyra as a wonder name.** It is a study of the same institute as Project Hyperion, which rule 7
   allows by name. *Recommendation:* allow it on the same terms (the project, no person); if not, the slot
   becomes "Comet Interceptor" (ESA, approved, launch planned 2029).
4. **Nine technologies, or eleven?** Two clean cells remain (173 / 19, 184 / 13) without a subject strong enough
   to claim them. *Recommendation:* nine.
5. **Rivals' price.** Same citizens as a human pays, plus gold for the hammers. *Recommendation:* keep the
   citizens (the ship carries people whoever sends it) and let the bench set the gold.
