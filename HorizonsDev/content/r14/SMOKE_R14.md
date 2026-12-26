# Round 14 "Cavalcade" - smoke test for a HUMAN (r14-tools, 2026-12-06, after the install)

Round 14 was installed on 2026-12-06 at 06:06 (`content\r14\INSTALL_R14.md` Log). The bench checked the mechanics
without looking at the screen (`content\r14\BENCH_R14.md`, T1-T9). These steps cover what it could NOT see: every
picture, and the screens as a person reads them. No foreground picture session was allowed, so the pictures of round 14
have never been looked at in the game. One line per step: what to do -> what to expect. Report a step as `Z<n> ok` or
`Z<n> <what you saw>`. Column numbers are those of the tech screen (round 14's tree, 188 columns). WorldBuilder or the
Python console may be used to grant technologies or place buildings in a NEW test game. Never test on the player's save
itself.

Marks: **[bench: part]** - the bench proved this by code; only the look is left. **[eyes]** - only a person can see it.

## Tier 1 - ten minutes (the player's game or a new one)

- Z0 [bench: part, T4] The first load of the player's save after the install asks the recalculation question once
  (the XML changed) -> answer it; it does not come again. Research, the research queue, buildings and civics are as
  before.
- Z1 [bench: part, T5] Open the tech screen (F6) and scroll to the far right end -> 188 columns. The last seven
  (182-188) hold 6 / 9 / 6 / 5 / 2 / 0 / 1 technologies, with no two cells overlapping. The last technology,
  Kardashev Ascension, is in column 188 and can be fully seen. No cell is blank or shows a raw `TXT_KEY_` name.
- Z2 [eyes] In those columns, look at the arrows into the round-14 technologies -> each arrow ends at a cell and none
  points backwards. A long arrow may cross a cell of the same row, as 28 already did before round 14 (cosmetic).
- Z3 [eyes] Find Centuriation (column 46, the first technology of the Deed thread) -> its own painted icon (not the
  default button). Hover it -> it needs Court Ceremonial, Provincial Administration and Geography, and leads on to
  Surveying and Property Registers. It unlocks Cadastre of Orange, Agrimensor's School and Boundary Stone Field, each
  shown with its own icon in the hover.
- Z4 [eyes] Find Standard Measures, Sortition, Pass Roads and Roof Tiles (also column 46) -> four different painted
  icons. Each is linked by arrows to older technologies on its left and to at least one technology on its right (no
  dead ends).

## Tier 2 - thirty minutes (a NEW test game; grant technologies in WorldBuilder)

- Z5 [eyes] Grant Centuriation to a city's owner, then open the city screen -> Agrimensor's School and Boundary Stone
  Field are in the build list with their painted buttons, at 280 hammers each on the round-14 price table (scaled by
  game speed). Hover one -> its effects (gold, culture, research and crime) read as in the Civilopedia.
- Z6 [eyes] In the same city, hover Cadastre of Orange (World Wonder) -> its own button and help text. Complete it
  (WorldBuilder, or a hurry) -> the wonder movie plays its painted splash (the marble land plans of a Roman colony),
  not a black or default picture. The bench checked by code that all 126 splash files of round 14 exist (T7).
- Z7 [eyes] Repeat Z6 with one dated wonder of a late era, e.g. the Library of Congress (Industrial) -> its splash
  plays. Also look at its city -> no free Library appears, and the research modifier goes up by 10 % in that city
  only.
- Z8 [bench: part, T3] Hover the Land Registry Court (the Deed thread's capstone, on Cadastral Survey, column 80)
  without having built anything -> the help text names its gate: 2 Notary's Offices and 2 Cadastral Offices needed
  in the empire, with readable names (no raw text key). Build them -> the capstone becomes buildable.
- Z9 [eyes] Build the Land Registry Court -> every Notary's Office, Cadastral Office and Parcel Map Office in the
  empire shows its extra gold or research once in the city screen, not twice. The engine doubles it after a
  recalculation (known; fixed in engine rebuilt17). Do NOT answer a recalculation question during this check.
- Z10 [bench: part, T3] Grant Pass Roads -> Road Cutting Gang and Summit Shrine are offered only in a city with Hill or
  Peak terrain (the game's own rule for terrain prerequisites: on or next to the city). Their help text names the
  terrain. A flat city without hills does not offer them.
- Z11 [eyes] Open the Civics screen (F3) with a broad tech grant -> the fullest categories (Agriculture, Currency,
  Garbage, Religion, Welfare, Workforce, all at 21 rungs) still fit their columns, and each round-14 civic shows its
  painted emblem and a readable name. Look first at Foreign Affairs and Justice (6 new each) and Family (4 new:
  Married Women's Property, among others).
- Z12 [eyes] Hover Married Women's Property -> its effects read as the Civilopedia's (more great people, health,
  happiness, gold and culture, faster growth). Adopting it costs no anarchy turns (its anarchy length is 0) and Low
  Upkeep.
- Z13 [eyes] Civilopedia: open one round-14 technology, one thread building, one dated wonder, one capstone and one
  civic -> each page has its painted picture (wonders and capstones a large picture), a history text in full sentences,
  no raw `TXT_KEY_`, and no `[LINK]` or `[COLOR]` markup showing.
- Z14 [eyes] Play 10 turns of the player's game after the install -> End Turn feels the same as before. The bench
  measured +0.03 s per turn in the player's save and +0.67 s per late-game turn in an AI soak. No popup and no
  Python error window.

What the bench already proved and needs no eyes: the load with no XML / Python / art error, the census (1,476
technologies, 510 buildings, 51 civics, 26 capstone gates, 16 terrain lists), every technology reachable, the save
loading with nothing lost, the AI soak with no error and no flip-flop, and the remove proof.
