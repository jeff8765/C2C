# Round 15 "The Long Voyages" - the player's guide (INSTALLED 2026-12-06 20:43)

Until now a starship departed, the city feasted, a Departure Hall stood, and the story ended there. Round 15 tells the
rest. The ship really travels, for as long as its text always said. It arrives, a colony takes hold and grows, and it
writes home. Everything it sends travels at the speed of light and no faster. Nothing else ever comes back: no food,
no people, no gold. What a daughter world gives its mother is knowledge and a story. There is no faster-than-light
travel and there are no aliens; every star, distance and study is real.

Numbers below are counted from the assembled files (`content\r15\COUNTS_R15.md`) or measured by the test bench
(`content\r15\BENCH_R15.md`, stages U1-U10, verdict 2026-12-06 19:30; U11, the rivals in a real run, PASS). The design
paper, version 0, is
kept as `content\r15\ROUND15_GUIDE.v0.md`. Smoke steps for a person: `content\r15\SMOKE_R15.md`. The catalogue page
shows every item with its picture (tab "Long Voyages").

## What is new

| part | installed |
|---|---|
| The ledger: every departed ship is followed to its star, through four stages of its colony | Python (`HzVoyages.py`, `HzVoyagesData.py`) |
| The Voyages tab of the History screen: a chart of the near sky and a table of the ships | Python (`HzVoyagesScreen.py`) + a painted sky chart |
| Nine technologies on the road to the stars, columns 171-184 | 4 Transhuman, 5 Stellar |
| Buildings and wonders | 8 buildings, 2 National Wonders, 5 World Wonders, 1 team project |
| What comes home: one marker building per colony in your capital, replaced at each stage | 48 markers (12 stars x 4 stages) |
| Stories | 54 events: 12 "First Light", 12 "Word from", 12 "A Voice from", 4 stage stories, 14 programme stories |
| Rivals launch ships too | Python, on the computer players' own turns |

Pictures: 33 buttons, 18 event pictures, 5 wonder splashes and the sky chart (57). The eight letters the worldships
already send (round 8) stay as they are.

## How to play it

**You launch exactly as before.** The twelve ships, the Worldship Yard, the Depart mission and its price in citizens
are unchanged. One ship per star in the whole world, as before.

**The Voyages tab.** Open the History screen (Alt+Ctrl+H, or its button on the main screen) and choose the tab
**Voyages** (the fourth, left of "World"). It shows a chart of the near sky with the Sun in the middle and every known
ship as a line towards its star, and a table: when each ship left, when it should arrive, and the last stage whose
news has come home. Click a star's name in the table, or the star on the chart, to open its card; click again or
[Close] to shut it. Ships of civilizations you have not met show as "an unknown power". The tab costs nothing while it
is closed (the bench: 0.01-0.07 s to draw it, with twelve ships).

**The crossing.** One turn is ten years of flight at Normal speed, and the same share of the game at any other speed
(`turns = years x speed percent / 1000`, rounded up). Alpha Centauri is 250 years away: 25 turns at Normal, 150 at
Snail.

**News comes home at the speed of light, so the colony is always older than its news.** Every message takes its
distance in years to reach you: one turn at Normal from Alpha Centauri, five from TRAPPIST-1 (three and 25 at Snail).
Everything at home happens on the turn the NEWS arrives, never on the turn the event happened out there. The table
says so: "arrived (expected) - word due in 3 turns".

**Four stages.** *Landfall* when the ship arrives; *Foothold* about 80 years later; *Settlement* about 200 years on;
*Daughter World* about 350 years on, when people born there write in their own voice. At Normal speed that is 8, 20
and 35 turns after the arrival. Each stage puts one marker building in your capital and takes away the one before
(the bench: never two at once, values as planned for all 48). A worldship colony gives culture first, a seedship
colony research first:

| stage | worldship colony (in the capital, and empire-wide) | seedship colony |
|---|---|---|
| Landfall | +60 culture, +40 research; 1 great artist point | +40 culture, +60 research; 1 great scientist point |
| Foothold | +120 culture, +80 research; +1 percent culture | +80 culture, +120 research; +1 percent research |
| Settlement | +240 / +160; +2 percent culture, +1 percent research; +1 happiness in every city | +160 / +240; +1 percent culture, +2 percent research; +1 happiness |
| Daughter World | +400 / +250; +3 percent culture, +2 percent research; +1 happiness; 4 great artist points | +250 / +400; +2 percent culture, +3 percent research; +1 happiness; 4 great scientist points |

The markers are ordinary XML effects, so a recalculation of the modifiers leaves them as they are (the bench forced
it twice at three points of a game: nothing of round 15 changed). If you move your Palace, the markers follow at the
colony's next stage or within four turns; until then they wait in the old capital, and their values stay yours.

**The bursts.** Each stage's news also brings a jump of research: 10, 10, 15 and 25 percent of the cost of the
technology you are researching at that moment (half as much again with the Long Watch Receiver). The bench measured
every payment at exactly that share. With nothing left to research the burst waits until there is.

**The feast.** Word of landfall starts a feast in your capital (the same happiness timer as the Depart's own).

**Word of Landfall** (the fourth station of the Voyage, round 8) used to come a flat forty turns after The Fleet Is
Away. Now it comes when the word of your team's first real landfall comes home (The Fleet Is Away must still stand
first). A team that already had The Fleet Is Away when round 15 came into its game keeps the old forty-turn timer.

**The stories.** Each star has three of its own: First Light as the ship nears it, Word from the star at landfall,
and A Voice from the star when it is a Daughter World. They say only what was known on Earth in 2026 (Barnard's four
small planets, the seven of TRAPPIST-1; Tau Ceti, where nobody yet knows what there is to find), and no life is
found anywhere. Eighteen more belong to the programme as a whole. Every story has one choice that costs nothing, and
each fires once per player. **A story comes one turn after its stage**: the game looks at the stories before the
ledger has placed that turn's marker, so "Word from" and the stage stories appear on the next turn. This is known and
harmless.

**The nine technologies** stand in the main tree, each needed by a technology that was already there: Mission
Autonomy (171), Delay-Tolerant Networking (172), Interstellar Dust Shielding and Local Interstellar Medium (173) before
the first ships; Atmospheric Biosignatures (182), Exocartography (183), Wait Calculation, Deep-Space Parallax and Red
Dwarf Habitability (184) while they are under way. Generation Ships, Embryo Colonization, Interstellar Deceleration,
Interstellar Laser Links, Stellar Husbandry, Planet Scanning, Jovian Terraforming and Artificial Stars each gained one
of them as a prerequisite (Stellar Husbandry two). Nothing of round 15 comes before column 171; every technology stays reachable (the bench:
1,485 of 1,485).

**The buildings and wonders.** Eight buildings give research (some also culture, production, health or espionage
defence) in their city; the Heliopause Observatory and the Parallax Baseline Station need a space city (cislunar or
solar system). Two National Wonders: the **Long Watch Receiver** (Delay-Tolerant Networking; needs a Custody Relay
Node in its city) makes every burst half as large again and gives
research, culture and great scientist points; the **Wait Calculation Bureau** (Wait Calculation) gives research,
production and great engineer points. Five World Wonders under their real names: Project Lyra, Project Hyperion
(+1 happiness in every city), the Interstellar Mapping and Acceleration Probe, the Large Interferometer for Exoplanets
and the Exo-Earth Imager; each needs one of the eight buildings in its city (Lyra the Flight Autonomy Testbed,
Hyperion the Hypervelocity Dust Range, the Probe the Heliopause Observatory, the Interferometer the Earthshine
Observatory, the Imager the Light Curve Works). The team project **Atlas of the Daughter Worlds** (Exocartography) gives +8 percent culture
and +1 happiness in every city, and from then on every star's card in the Voyages tab lists that star's planets as
known on Earth in 2026: 30 confirmed and 5 candidates (candidates in grey); Tau Ceti has none named.

## The twelve stars

Turns are counted from the launch to the turn the NEWS arrives (`plan\ships_r15.tsv`). The last stage gives, for a
worldship colony, +400 culture and +250 research in the capital, +3 percent culture and +2 percent research
empire-wide, +1 happiness in every city and 4 great artist points; for a seedship colony the same with culture and
research swapped and 4 great scientist points.

| star | ship | light years | years of flight | technology (column) | citizens | landfall news, Normal | Daughter World news, Normal | landfall news, Snail | Daughter World news, Snail |
|---|---|---:|---:|---|---:|---:|---:|---:|---:|
| Alpha Centauri | worldship | 4.37 | 250 | Generation Ships (178) | 20 | 26 | 61 | 153 | 363 |
| Barnard's Star | worldship | 5.96 | 300 | Generation Ships (178) | 24 | 31 | 66 | 184 | 394 |
| Epsilon Eridani | worldship | 10.5 | 420 | Cosmic Perspective (179) | 28 | 44 | 79 | 259 | 469 |
| Ross 128 | worldship | 11.0 | 440 | ACNP Propulsion (182) | 32 | 46 | 81 | 271 | 481 |
| Tau Ceti | worldship | 11.9 | 400 | Antimatter Rockets (183) | 36 | 42 | 77 | 248 | 458 |
| Teegarden's Star | worldship | 12.5 | 420 | Astroengineering (184) | 40 | 44 | 79 | 260 | 470 |
| Lalande 21185 | seedship | 8.3 | 200 | Embryo Colonization (179) | 10 | 21 | 56 | 125 | 335 |
| Gliese 1061 | seedship | 12.0 | 280 | Interstellar Deceleration (179) | 12 | 30 | 65 | 176 | 386 |
| Luyten's Star | seedship | 12.3 | 290 | Ecosynthesis (183) | 12 | 31 | 66 | 182 | 392 |
| Wolf 1061 | seedship | 14.1 | 340 | Planet Engineering (183) | 14 | 36 | 71 | 213 | 423 |
| Gliese 1002 | seedship | 15.8 | 380 | Artificial Planets (184) | 16 | 40 | 75 | 238 | 448 |
| TRAPPIST-1 | seedship | 40.7 | 970 | Stellar Computing (185) | 18 | 102 | 137 | 607 | 817 |

TRAPPIST-1 will most likely arrive after your game has ended: 970 years is the honest number. The bench checked the
news turns of four ships to the turn at Ultrafast; all nine speeds are computed by the same rule and checked
offline for all twelve ships.

## Rivals

Computer players now launch ships too, and **a rival may win the Voyage** (four ships away, as for you). The AI never
builds the ships itself; the pack launches for it, on its own turn, every fourth turn, when all of this holds:

- its team has held the ship's technology for 15 turns at Normal (scaled by speed: 90 at Snail) - you get the first
  chance;
- the star is free; its own last launch was at least 12 turns ago (scaled); its team has fewer than four ships;
- **the reserve:** it never takes a star if a human team could then no longer reach four ships;
- no human plays on its team; no city of yours has that ship in its build queue (the bench: while one did, no rival
  took that star in 56 turns);
- its largest city has the ship's citizens plus **AI_POP_MARGIN** (3) - that city loses the citizens as you would;
- its treasury holds **AI_GOLD_PERCENT** (10) percent of the ship's production cost in gold, which it pays.

Both numbers are plain constants at the top of `Assets\Python\Contrib\HzVoyagesData.py` (decision 20; the first
design had 25 citizens and the full price, and with those no rival launched in 95 turns of a game built from your
save). A rival's launch is news only to the players who have met it (or share its team; since patch 15.1 - before, the
line went to every player and named the civilization); its ship is in your Voyages tab, as "an unknown power" if you
have not met its owner. Its colony
grows and pays it exactly as yours pay you; nothing of it reaches you.

**Known limit (decision 20.1):** the values come from a census of rivals that were GIVEN the technologies in a copy of
your save: there, with these values, 1 to 5 of 17 computer players could afford the cheapest seedship 60 to 80 turns
after holding its technology (computed from the census; worldships stay out of their reach unless they grow). A rival
that reaches column 178 by itself will have bigger cities and launch sooner. In a real run from a copy of your save
(U11: technologies to column 180 given to every team, no other help, only the 15-turn wait shortened for the test)
two rivals launched by the rule: seedships from cities of 13 and 14 citizens, paying 7,920 and 9,240 gold. Both
cities were left at 3 citizens, grew back to 7 and 5 within about ten Snail turns and then grew no further in the
36-45 turns that were left (why was not found).

## In a game that is already running

The round finds the Departure Halls already standing and writes each ship's log from the turn its hall was raised. A
ship that should have arrived by now has arrived: you get ONE message for all that was missed and the research it
earned; the markers go straight to the stage reached (the bench: right launch turns, one catch-up message, then every
later stage on its planned turn). Stories of the skipped stages do not fire. A computer player's existing hall is
logged the same way. Nothing you own is taken away.

**The first load** of a save made before round 15 asks the recalculation question once; answer it. The bench loaded a
copy of your save this way: every city, building, technology, civic, the current research and the queue were the
same before and after, and the Voyages tab opened (empty: nobody in that game has Generation Ships yet).

**A save made with round 15 needs round 15.** Without it the game refuses the save ("Unreadable Save Game! ... missing
class EVENTTRIGGER_HZ_LP_SILENCE") and writes nothing into it; with round 15 back the same save loads and the ledger is
whole (the bench, U9). Keep a save from before round 15 if you may want to go back.

## Known limits (from the bench, `content\r15\BENCH_R15.md`)

- **Random events must be on.** The ledger runs on an event trigger, as the destinies of rounds 8, 11 and 13 do: with
  random events switched off nothing moves.
- **Cost:** no measurable cost in your save (11.78 s per turn with round 15 against 12.12 s without, memory equal; the
  PC was busy in all four runs alike). With twelve ships and eighteen players the ledger takes 3.2 ms a turn on average
  (at most 10 ms with the stories). A turn with a launch or with several stages at once can take 54-165 ms once.
- **Stories one turn after their stage** (above). **Markers after a Palace move** wait up to four turns in the old
  capital (above).
- A Departure Hall put in by WorldBuilder without its ship leaves the star "free" for the rivals' rule.
- **Not yet looked at by a person** (the bench may not take over the screen): the Voyages tab with 0, 1 and 12 ships
  (chart, star labels, colours, the table at 1024 x 768); a star's card with the Atlas (grey candidate lines; whether a
  card longer than its box scrolls - by the text estimate none is); a real mouse click on a row and on a star label;
  the 57 pictures and the 5 wonder movies in the game; the messages and story popups as you see them. See
  `content\r15\SMOKE_R15.md`.
- **The four rival stories** (A Rival Sail, The Star Is Taken, The Orphan Ship, The Last Ship) fired once for each
  player their rules name and for nobody else (U11), with the first choice's gifts as written. The computer players
  always took the first choice, so the SECOND choice of each is still to be clicked by a person.
- Not tested: Word of Landfall for a computer team by the new rule (its first landfall news lay 100+ turns ahead in
  every bench game).

## Patch 15.1 (installed 2026-12-06 23:06)

Seven faults from the first look at the screens (decision 24 of `content\r15\DECISIONS_R15.md`), fixed in Python and
pictures only: no Type added or removed, saves load as before.

- **History screen:** the title no longer runs into the leftmost of the four tabs at 1024 x 768; it is centred when
  there is room, else set at the left, else cut with "..." (round 12's `HzHistory.py`).
- **World tab:** the "Real history: ..." line wraps inside the left column (round 13's `HzDeepTime.py`).
- **Voyages tab:** with the Atlas, a star label with its planet count is only placed right beside its star (else the
  plain name stays); table cells are cut only where the text really is too wide, at every screen size; a dark player
  colour (Rome's purple) is lightened for the owner's name, and its line and dot take the nearest colour that shows on
  the dark chart.
- **Rival news:** a rival's departure line goes only to the players who have met it (see Rivals).
- **Eight civic buttons** of the August civics round that showed magenta squares: Autonomous Swarms, Emulated Labor,
  Habitat Autarky, Ecosynthetic Farming, Ascendancy, Adapted Lineages, Total Archive and Closed Loop. They are not part
  of the Horizons pack (the civics are the mod's own) and stay when a round is removed; to take them out:
  `python tools\civic_buttons_p151.py --undo`.

Patch 15.2 (2026-12-07): at 1920 x 1080 and on other wide screens the chart's caption gets up to four rows
in the room under the chart instead of two rows and a scroll bar.

Not yet seen on the screen after the fix: a second short look at 1024 x 768 and 1920 x 1080 is owed
(`content\r15\SMOKE_R15.md`, X1-X7).

## Removing round 15

    python tools\integrate.py remove LV LO LT LH LW LK LS LP
    python tools\integrate.py check --deep --dll rebuilt18

(run in `HorizonsDev`, with the game closed). Round 15 goes as one unit: a single batch is refused. **If round 14 is
to go too, remove round 15 FIRST**: its technologies are woven into round 14's tree, and the remove puts round 14's
tree back byte for byte. The ledger's record stays in a save unread; Word of Landfall goes back to round 8's
forty-turn timer; the markers, technologies, buildings and stories leave with the round. **A save made with round 15
will not load after the remove.** The remove was proven in a sandbox copy and by the bench's test stage (four times
in and out; afterwards the core technology file byte for byte as before and every game file unchanged by size and
date), not yet on the installed game.
