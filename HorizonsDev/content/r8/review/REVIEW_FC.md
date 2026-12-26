ACCEPTED (after fixes, 2026-11-15 00:55)

Re-check 00:55 with my own `corp_upkeep.py`: HeadquarterCommerces gold now 4 / 4 / 4 (Hansa, VOC, Foundries) and 2
for the five space firms; per-city upkeep at size 340 (Noble, standard world percent) Hansa / VOC 138.8, Foundries
124.0, Shackleton 54.5, Lagrange 59.5, the three Stellar firms 51.6 - every FC firm now at or below the live ones,
the space firms at about a third. The founders' reward moved into the HQ buildings' own commerce (2-10 gold in one
city) - harmless. `verify_fc.py` uses the full formula (C6); 0 errors. Still 0 competing pairs. `hz_validate.py` the
same 48 tool-unknown errors; `names_r8.py` 0 clashes.

First verdict: ACCEPTED WITH FIXES (2026-11-15 00:30; engine and resources clean; the space firms' upkeep is the opposite of what the guide asks)

# Review of batch FC - eight corporations (reviewer `r8-rev-society`)

Read: `staging\FC\` (corporation, building, unit, art-define and Great Person merge XML, game text, `gen_fc.py`,
`verify_fc.py`, `notes_FC.md`), facts `ENGINE_FACTS_R8_FAITH.md` 4 and 6.2, DLL source, live Moonbean set.
Scratch: `review\_work\r8-rev-society\corp_upkeep.py` (upkeep of all 31 corporations, sharing check).

Runs (00:05): `verify_fc.py` -> `0 errors`. `hz_validate.py` -> `ERRORS: 48` = 40 x `CORPORATION_HZ_*` unknown (no
corporation kind in the tool) + 8 x "no iCost" on Great Person-built HQs (as all live HQs) - explained.
`validate_r8.py` crashed with a RecursionError in the tool itself. `names_r8.py --batch FC` -> 0 clashes. Text: parses, ASCII only.

## Findings

1. NOTE - resource sharing: verified independently. None of FC's 26 prereq resources is a prereq of any of the 23 live
   corporations, and no two FC firms share one (`corp_upkeep.py`: 0 competing pairs involving a new firm), so no FC
   firm ever pushes out another (`CvGame::isCompetingCorporation`). All 26 Types exist live (6 core, 20 pack) with
   enabled `TechCityTrade` technologies.
2. FIX (balance, binding) - upkeep in large cities. `CvCity::calculateCorporationMaintenanceTimes100` (CvCity.cpp
   7840-7891) charges EVERY city that has the firm `100 x sum(HeadquarterCommerces) + iMaintenance x bonus copies x
   world% / 100`, then x (17 + population) / 18 and the handicap percent. The HQ-commerce term is not scaled by world
   size and is the bigger one. `verify_fc.py` and the notes leave it out ("size 340: 11.9 gold"). Real per-city
   upkeep at Noble and standard world percent, one copy of each resource:

   | firm | HQ commerce | size 10 | size 40 | size 340 |
   |---|---:|---:|---:|---:|
   | typical live firm (HQ 4, maintenance 100) | 4 | 12-15 | 25-32 | 140-200 |
   | Shackleton Ice | 8 | 13.1 | 27.7 | **173.5** |
   | Lagrange Habitat | 10 | 16.5 | 34.8 | **218.2** |
   | Outer Volatiles / Sunward Power / Shipwrights | 12 | 18.9 | 39.9 | **249.9** |

   So the five space firms are the MOST expensive firms in the game in a 340-citizen city, while their yields (per
   resource copy, x world percent, `getCorporationYieldByCorporation` 12452-12472) stay at a few points. Guide 8.2
   asks for the opposite: "low upkeep for the space firms (upkeep grows with city size and space cities are huge)". The
   player's 1.3 billion gold absorbs it, but an AI spreading an FC firm into its own megacities pays a heavy price, and
   so does the player if a foreign executive spreads one into a player's megacity. Do: set
   `HeadquarterCommerces` gold to 2 for Shackleton, Lagrange and the three Stellar firms. That gives 52-60
   gold a turn at size 340, a third of a live firm, and about 4 gold at size 10. Keep Clean Room Foundries at 4 at most,
   like the live firms. Put the HQ's reward into the HQ building's own yields if wanted. Then correct the upkeep formula in
   `verify_fc.py` and in the notes.
3. NOTE - engine: correct. File root `_CIV4CorporationInfo.xml`, path = loader 823, TGA 23-30 contiguous after live
   0-22, tag set and order as the template; HQs = `SPECIALBUILDING_CORPORATION_HQ`, `FoundsCorporation`,
   `GlobalCorporationCommerce`, `iMaxGlobalInstances 1`, no iCost (as live); offices `SPECIALBUILDING_CORPORATION` +
   `PrereqCorporation`; executives `UNITAI_MISSIONARY`, `CorporationSpreads 40`, HQ prerequisite. Great Person merges
   (Merchant, Scientist, Great Engineer, Great Admiral) restate `FormationType`, the only merge-lost tag those four
   units have (`UNIT_GREAT_ADMIRAL` checked too). All HQ technologies are live and enabled.
4. NOTE - map categories (the coordinator's question): HQ, office and executive of the five space firms carry EARTH +
   all seven space categories. Nothing Earth-only leaks into space: corporations themselves have no map category,
   the Earth firms (Hansa, VOC, Foundries) stay EARTH in all three parts, and their executives cannot leave Earth.
   One side effect the other way: the space executives use the Emigrant Liner's movement flags (`bCanMoveAllTerrain`,
   `bCanMoveImpassable`, `bIgnoreTerrainCost`) and are also EARTH units, so on Earth they cross oceans and impassable
   peaks without a ship. The installed liner (OU, EARTH + CISLUNAR + SOLAR_SYSTEM, same flags) already does this, and
   these are pacifist units costing 1,745-3,025, so it is acceptable. Bench test S1 / S2 in the notes are the right
   checks.
5. NOTE - play: offices are weaker than the live franchise (Moonbean's coffeeshop gives +1 yield per resource and
   commerce percents; FC offices a flat yield and +5 percent per resource) - fine. FC offices carry `iConquestProb
   100` and `bNukeImmune 1` (the HQ's values); live offices have neither - harmless, optional to drop. Old save: all
   eight start unfounded; the player has every HQ technology, so Great People can found them at once - one at a time,
   no popup burst.
6. NOTE - facts checked, all right: Hansa (Kontore, Peace of Stralsund 1370, last Diet 1669, Bryggen World Heritage),
   VOC (20 March 1602, Batavia 1619, Cape 1652, Dejima, dissolution 31 December 1799, Fort Concordia 1653), Oost-Indisch
   Huis (1606, de Keyser attributed, University of Amsterdam), Whitfield 1960, the first dedicated foundry 1987 (no
   brand named), Shackleton crater, Li et al. 2018, O'Neill 1974 / 1975 / 1977, Stanford torus, Titan's nitrogen and
   pressure, Sagan and Khare 1979, Sputnik Planitia 1,400 x 1,200 km (as Wikipedia gives it), Glaser 1968 / 1973,
   Goldstone 1975, Caltech 2023, Forward's statite patent 1993, IKAROS 2010, Forward 1984, SLAC 2017. No quotations.
   The core wonder "East India Company" is the English company - a different subject, no clash.

## What the author must do

Finding 2: `HeadquarterCommerces` of the five space firms to 2 (Foundries at most 4), the upkeep formula in
`verify_fc.py` and `notes_FC.md` corrected, regenerate and re-run `verify_fc.py`.
