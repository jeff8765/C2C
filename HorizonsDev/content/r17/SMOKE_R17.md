# Round 17 "Mosaic" - smoke test for a HUMAN (r17-tools, 2026-12-19; round 17 INSTALLED 2026-12-20 01:50)

These steps are for after the live install of round 17. It was installed on 2026-12-20 at 01:50 by the coordinator,
on the bench's verdict INSTALL; the record is in `content\r17\INSTALL_R17.md` section 8. The bench checks the mechanics without looking at the screen
(`content\r17\BENCH_R17.md`, stages T1-T6). These steps cover what it cannot see: every picture, and the screens as a
person reads them.

How to use them:
- One line per step: what to do -> what to expect.
- Report a step as `M<n> ok` or `M<n> <what you saw>`.
- WorldBuilder or the Python console may be used to grant technologies or place buildings in a NEW test game. Never
  test on the player's save itself.
- Costs are the XML's `iCost`; the game scales them by speed and the other cost rules, so the city screen shows more.

Marks:
- **[bench: part, Tn]**: the bench proves this by code at stage Tn; only the look is left.
- **[eyes]**: only a person can see it.

Round 17 adds 326 buildings and nothing else, so every step is about buildings, their pictures and texts
(`content\ROUND17_GUIDE.md`, `content\r17\COUNTS_R17.md`).

## Tier 1 - ten minutes (the player's game)

- M0 [bench: part, T3] Load the player's save for the first time after the install -> the recalculation question
  should come once, because the XML changed. Answer it; it does not come again. Research, the research queue,
  buildings and civics are as before. No building is gone.
- M1 [eyes] Open the build list of the capital -> round-17 buildings of technologies you already know are offered at
  once. Each has its own painted button, not a default, blank or pink one. Expect about 74 per city (70-87;
  bench T3, turn 2046).
- M2 [eyes] Hover two of them -> the help text shows the effects, the strategy line is readable English, and there
  is no raw `TXT_KEY_`.
- M3 [eyes] Civilopedia, where the guide pages of the earlier Horizons rounds are -> 18 pages, "Mosaic 1 - The
  round" to "Mosaic 18 - Stellar". Page 1 tells the census, and each era page lists its technologies with their new
  items. Click one technology link and one building link -> each opens its own page. No `[LINK]`, `[BOLD]` or
  `[ICON_BULLET]` markup shows as text.
- M4 [eyes] Play 10 turns of the player's game -> End Turn feels the same as before. There is no popup and no
  Python error window. The bench measured no turn-time cost at turn 2046
  (within 0.3 s; bench T3).

## Tier 2 - thirty minutes (a NEW test game; grant technologies in WorldBuilder)

- M5 [eyes] Grant Language -> the Gossip Circle (iCost 10) is in the build list with its button: two heads close
  together, one whispering. Hover it -> +1 education a turn; the +1 culture is in
  the Civilopedia's stats, not in the hover (the game's help text leaves the flat yields out; bench T2 dump).
- M6 [eyes] Grant Flint Knapping -> the Flint Mines of Spiennes (World Wonder, iCost 270) is offered. Complete it in
  WorldBuilder or by a hurry -> the wonder movie shows its painted splash: green downland pitted with chalk hollows,
  and miners climbing out of a shaft. It is not a black or default picture. The city gets +6 production and +3 gold.
- M7 [eyes] Grant Chiefdom -> the Assembly of Chiefs (National Wonder) is offered. Complete it -> it also shows a
  splash, because every round-17 National Wonder has one (decision 16): chiefs seated in a wide circle under shade
  trees.
- M8 [bench: part, T2] Grant Obsidian Weapons -> the Obsidian Workshop is offered only to a city with Obsidian. A
  city without it does not offer it. The help text the bench dumped (no city) does not name Obsidian: look whether
  the hover in a city or the Civilopedia page names it, and report which.
- M9 [bench: part, T2] Grant Piracy -> the Raiders' Beach Camp is offered in a coastal city only.
- M10 [bench: part, T2] Build a Gossip Circle, then grant City Planning -> the Gossip Circle is obsolete: it is no
  longer offered, and its Civilopedia page names City Planning as its end. 51 ordinary buildings of round 17
  retire this way. No wonder retires.
- M11 [bench: part, T2] Grant Vulcanization -> the Tyre Works (iCost 710) gives +3 production and +10 percent
  production. With Rubber connected it gives another +10 percent, and the help text says so. Without Rubber it is
  still buildable: Rubber makes it better, it is not a gate.
- M12 [eyes] Grant Clockpunk -> complete the Prague Astronomical Clock -> its splash shows the Gothic town-hall tower
  with the blue, red and gold astronomical dial.
- M13 [eyes] Grant Livestock Genomics -> complete the National Animal Gene Bank -> its splash shows a white hall of
  steel liquid-nitrogen tanks, with cattle outside the window.
- M14 [bench: part, T2] Optional, only if the test game has a Moon city: grant Artificial Lunar Atmosphere -> the
  Lunar Air Commission is offered on the Moon only and never in an Earth city. Its splash is a domed council chamber
  with the lunar globe.
- M15 [eyes] Civilopedia: open one item of each era. Good picks are the Gossip Circle, Hal Saflieni Hypogeum,
  Gortyn Code, Prague Astronomical Clock, Rundetaarn, Tyre Works, Einstein Tower, Human Brain Project, Nanotechnology
  Initiative Office, Taut's Alpine Architecture and Project Dragonfly (study). Each page has its painted picture
  (wonders a large one) and a history text in full sentences. There is no raw `TXT_KEY_` and no markup showing.
- M16 [eyes] The loading screen and the hint rotation may show one of the 12 Mosaic hints ("TXT_KEY_HZ_MOSAIC_HINT_1"
  to 12). Report any hint shown as a raw key.

What the bench proves and needs no eyes:
- the load with no XML, Python or art error (T1);
- the census in the game: 326 buildings by Type, each button file, each technology, each movie define, and ten
  items read against their XML (T2);
- the player's save copy loading with nothing lost, how many new buildings open at once, and the turn time (T3);
- AI uptake in the early and the later eras (T4, T5);
- the remove proof in the live game (T6).
