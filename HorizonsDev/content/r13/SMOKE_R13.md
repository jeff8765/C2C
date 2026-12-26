# Round 13 "Deep Time" - smoke test for a HUMAN (tools agent, 2026-12-05 evening; marked 2026-12-06 after the install)

What a person at the PC should look at now that Acts I + II and engine `rebuilt16` are installed (2026-12-06,
`content\r13\INSTALL_R13.md` Log). The bench proved the mechanics without eyes (`content\r13\BENCH_R13.md`); these
steps are what it could NOT see - above all every picture (decision 25: no foreground picture session was agreed).
One line per step: what to do -> what to expect. Report a step as `D<n> ok` or `D<n> <what you saw>`. Numbers are for
Snail speed (the player's) unless a step says otherwise.

Each step carries a mark (2026-12-06):
- **[bench: shown]** - the bench saw it in the game (run named; Stage C ran on the staged files, which are installed
  byte for byte - V1 check --deep); a person need not repeat it, but may.
- **[bench: part]** - the bench saw the mechanics; the look or one part is left for eyes (what is left is named).
- **[eyes]** - nothing but a person can see it.
The bench's own smoke on the installed game (BENCH_R13.md "Stage D", its steps called BD1-BD5 here to keep them apart
from these) was running when this was marked: BD1 (load of the player's newest save, clean, every name in full) DONE;
BD3 (the player's save, 10 turns: the question once, Living, 0 plots changed, the L3 forecast) DONE; BD2 (a new game
at the player's setup, 40 turns + save / load) running.

- D0 [bench: shown, BD3b] The first load of the player's save after the install asks the recalculation question once
  (MODIFIER_RECALCULATION - the XML changed, as after earlier rounds) -> answer it; it does not come again.

## Tier 1 - five minutes (a new Ice Age game)

- D1 [eyes] Custom game, map "C2C_Sol": the options -> a second option "World age" with "Ice Age (the world thaws as history advances)" (default) and "Holocene (today's Earth)". (The bench cannot open the setup screen; it used the default.)
- D2 [bench: part - the look] Start with Ice Age (a Small Earth is quickest) and look at the far north / south -> a broad ice sheet (bench C0 at the player's setup: 20.8-42.2 % of Earth's land under ice, depending on the seed; the game's own map 22.8 %), then permafrost and tundra belts reaching further toward the equator than usual; rows of sea ice on polar water; rivers may still run across the ice (known).
- D3 [eyes] Look along the coasts -> pale, flat "Shelf Plain" land where shallow sea would be; seams to grassland / plains / coast / tundra draw cleanly (never pictured - the main OWED look).
- D4 [bench: part - the hover itself] Hover a Shelf Plain plot -> "Shelf Plain", +1 food, +1 commerce, Movement Cost: 1, "Cannot build cities here". (The help text was read through Python in Stage B, before decision 27's yields.)
- D5 [bench: shown, C2a] Put a Tribe / settler on Shelf Plain -> no Found City; next to it on normal land -> founding works.
- D6 [bench: shown, C0] Your capital -> not on shelf, ice or permafrost; at most a few shelf plots around it; on an Ice Age map at least 12 of the 24 plots of its rings 1-2 are warm land (worst start seen 13; an AI that walks a plot or two before founding can end lower).
- D7 [bench: part - the painting] Turn 2 or 3 -> the question "The world's climate is not fixed ..." with Living / Gentle / Still and its painting (an ice margin above green land); after the choice the message "The world's climate in this game: <answer>." (C5a: asked once, the message; C8d / BD1: the three answers in full.)
- D8 [eyes] Alt+Ctrl+H, the World tab -> "This world began in an Ice Age.", "Now: The Glacial Maximum", the real model line, "This game's climate: <answer>".
- D9 [eyes] Alt+Ctrl+F before any forecast -> the message "No change of the land is forecast."
- D10 [bench: part - the look] Civilopedia, Concepts -> "Deep Time - the Ice Age and the thaw" and "Deep Time - the long seasons"; their links open Shelf Plain and the wonders; Shelf Plain's button is the painted sandy plain. (C7e: both pages open, no raw text key; C8d / BD1: both titles in full.)
- D11 [bench: part - the button] After Gathering -> Ohalo II in the capital's build list with its painted button (an Ice Age wonder; it never appears in a Holocene game). (C7b: buildable in 18 of 18 Ice Age cities; C7i: 0 in the player's game.)

## Tier 2 - thirty minutes

- D12 [bench: shown, C0 / C2+] Reach a technology of column 6 (or give one in WorldBuilder) -> "Forecast: The First Warmth will begin in 24 turns." with a sentence on how many plots within reach of your cities the sea will take ("The shore next to a city is kept ..."; "1 plot" in the singular).
- D13 [eyes] Alt+Ctrl+F after the forecast -> coloured boxes on the plots that will change (blue drowns, white freezes, green thaws or greens, yellow dries) and the key message; again -> off.
- D14 [bench: shown, C2+ / C8a] When the state begins -> "The First Warmth has begun: ..."; a few plots change every turn, no turn hangs; End Turn about 1-2 s slower while it runs; units on a drowning plot are moved (to the nearest legal plot, a message when over 6 plots), never lost.
- D15 [bench: shown, C3 / C2+] A city beside Shelf Plain -> its eight neighbours never become water in any state (0 drownings next to a city); Shelf Plain further out may drown into coast.
- D16 [eyes - OWED, never seen in a game] A city founded on a small island that the shelf joins to the mainland (decision 30) -> the begin message says "a land road to <city> is kept"; a line of held plots (own overlay colour) stays land to the mainland and ends as Plains. Needs a map with a shelf 3+ plots wide around a small island (not the player's very low sea).
- D17 [eyes] The World tab during a change -> "Changing now: <state> - N of M plots", and the forecast line.
- D18 [bench: part - the picture] A story of the thaw (Ice Age game) -> popup with its painting and choices; small, local rewards; it comes even to a one-pop city (decision 37). (C7h: the popup fires; C8b2: 68 of 68 story turns fired.)
- D19 [eyes - OWED] A Holocene game -> no Shelf Plain anywhere (also not beside capitals: decision 27's fix), no Ice Age wonders, the question still comes (it governs Act II). Not re-run in the game after decision 27.
- D20 [bench: shown, C5a / C7i and BD3 on the installed game] The player's running game (load the newest save) -> the question once, 2 turns after loading; no Ice Age content; when any civilization learns a column-33 technology: "Forecast: The Bronze Age Crisis will begin in 24 turns." (no sea sentence). [eyes] for the World tab "Now: <epoch> (since ...)".
- D21 [bench: shown, C5a] Worked land holds: during a drying epoch (L3) watch an improved plot at a desert margin -> it does not change; an unimproved neighbour may (478 plots changed, 0 improved).
- D22 [eyes] Megafauna (Ice Age game, a few dozen turns) -> Woolly Rhinoceros and Irish Elk on unowned cold land and on Shelf Plain in the northern mid / high latitudes (engine latitude 6-12 of 14); Diprotodon in the southern subtropics / mid-latitudes (-6 to -2), not near the equator.

## Tier 3 - a long game

- D23 [bench: part - the look] The whole thaw (T1-T5) -> at the end no Shelf Plain left: shore that stayed dry beside cities is Plains, drowned shelf is coast, some with fish, clams or crabs; the deserts green during T3-T5. (C2+: Shelf Plain left 0, kept without a reason 0.)
- D24 [bench: shown, C3 / C2+] Turn time through the thaw -> pulse turns about +1-2 s; the last turn of T1 / T3 / T4 once about +2-10 s (the area rebuild); never a hang.
- D25 [eyes] A player who lost at least 6 owned shelf plots -> the national wonder Cantre'r Gwaelod becomes buildable (with Oral Tradition).
- D26 [eyes] Epoch wonders -> each appears in the build list from its epoch on and stays (e.g. Via Claudia Augusta from The Roman Optimum); Northern Vineyard / Frost Fair only while their epoch lasts - unfinished work stops when it ends.
- D27 [eyes] A volcanic winter (Thera, Samalas, Tambora) -> a brief cold bite at the ice margin that eases again (decision 26: it stays partial).
- D28 [bench: part] Under Living / Gentle -> the core's unannounced global-warming event never fires; under Still -> it may, as before. (C5s: Still answered, 0 plots changed, no forecast; the event itself not seen either way.)
- D29 [bench: shown] Memory in a long Giant Sol game -> the bench peaked at 3,324 MB virtual (R2, the player's save); the exe stops near 3,846 MB.
- D30 [bench: shown, R2] Rivals (engine rebuilt16 is installed) -> AIs with 1-3 cities found more cities in the early eras (27 new AI cities in 150 turns against 6); nothing changes for the human seat. Known: Netherlands, Tibet, Mongolia and Maya still stay at one city.
- D31 [eyes] Anything odd on the map near the end of the thaw (the bench saw 5 plots it could not explain: rocky / jagged terrain or a coast-type water) -> note where.

## The final list for a person (paste block)

```
Round 13 smoke (installed 2026-12-06; engine rebuilt16) - steps a PERSON must do (the bench showed the rest):
D0 first load of the player's save: the recalculation question once (expected, bench BD3b)
T1 (new Ice Age game, C2C_Sol): D1 World age option on the setup screen | D2 ice sheet / sea ice look | D3 Shelf Plain
   look + seams | D4 Shelf Plain hover (+1F +1C, Cannot build cities) | D7 question painting | D8 World tab (Alt+Ctrl+H)
   | D9 Alt+Ctrl+F "No change of the land is forecast." | D10 guide pages + Shelf Plain button as drawn | D11 Ohalo II button
T2: D13 forecast overlay colours | D16 land road ("a land road to <city> is kept", held plots) - NEVER seen in a game,
   needs a wide shelf around a small island | D17 World tab "Changing now: N of M" | D18 story popup picture | D19 Holocene
   game: no Shelf Plain, no Ice Age wonders (not re-run after decision 27) | D20 World tab "Now: <epoch>" in the player's
   game | D22 megafauna latitudes (rhino / elk 6-12 north, Diprotodon -6..-2)
T3: D23 thaw end look (Plains / coast / fish, greening) | D25 Cantre'r Gwaelod after 6 drowned plots | D26 epoch
   wonders stay, Vineyard / Frost Fair only in their epoch | D27 volcanic winter bites and eases | D28 core global
   warming never under Living / Gentle | D31 odd plots at the end of the thaw
Bench-shown (repeat only if curious): D5 D6 D12 D14 D15 D21 D24 D29 D30; in part: D2 D4 D7 D10 D11 D18 D23 D28.
```
