# Batch FC - eight corporations (round 8 "Crescendo", family "Faith and firms", guide 8.2)

Author `r8-fc`, 2026-11-14. Everything is written by `_work\gen_fc.py` from one table; `_work\verify_fc.py` checks the
batch's rules. Nothing outside `HZ\staging\FC` was written.

## Files

| file | what |
|---|---|
| `Modules\Horizons\Horizons_FC_CIV4CorporationInfo.xml` | 8 corporations, `iTGAIndex` 23-30, tags in schema order |
| `Modules\Horizons\Horizons_FC_CIV4BuildingInfos.xml` | 8 headquarters (no `iCost`, Great Person built) + 8 offices (franchise buildings) |
| `Modules\Horizons\Horizons_FC_CIV4UnitInfos.xml` | 8 executives |
| `Modules\Horizons\Horizons_FC_CIV4ArtDefines_Unit.xml` | 8 unit art defines: live models, new buttons |
| `Modules\Horizons\zDepend_Horizons_FC_CIV4UnitInfos.xml` | Great Person merge entries (Type + `Buildings` + restated `FormationType`) = the founding route |
| `XML\GameText\Modules\Horizons\Horizons_FC_CIV4GameText.xml` | 88 text keys |
| `art_FC.tsv` | 40 rows: per corporation a button icon and a glyph, an icon per HQ, office and executive |

The loader picks the corporation file up by its suffix `civ4corporationinfo.xml` (`CvXMLLoadUtilitySetMod.cpp`
289-321, read; core call `CvXMLLoadUtilitySet.cpp` 823). Load order (read, same file): bonuses 811 -> corporations 823
-> buildings 833 -> units 842, so every reference resolves forward.

## What was made

| TGA | corporation | era / HQ technology (col) | prereq resources (trade tech) | per resource in the city | HQ | office | executive |
|---|---|---|---|---|---|---|---|
| 23 | Hanseatic League | Medieval, Guilds (47) | Fur (Skinning), Wax (Apiculture), Amber (Mining) | +1.5 gold | Hanseatic Diet Hall, size 6 | Hanseatic Kontor, 332 | Hanseatic Merchant, 105 |
| 24 | Dutch East India Company | Renaissance, Corporation (58) | Sandalwood (Monsoon Sailing), Camphor (Distillation), Betel (Naturopathy) - all round 7 | +2 gold; +1 happy | Oost-Indisch Huis, size 8 | VOC Trading Lodge, 455 | VOC Factor, 145 |
| 25 | Clean Room Foundries | Information, Flash Memory (99) | Microchips (Semiconductors), ZBLAN Optical Fiber (Amplified Wavelengths), Qubit Arrays (Quantum Computing) | +2 research, +0.5 production | ... Headquarters, size 10 | Wafer Fab, 2105 | Foundry Executive, 675 |
| 26 | Shackleton Ice Company | Nanotech, In-Situ Resources (112) | Water Ice, Sintered Regolith (round 1), Moon Rocks | +1 food, +1 production; +1 health | ... Headquarters, size 12 | Polar Ice Claim Office, 3385 | Ice Company Prospector, 1085 |
| 27 | Lagrange Habitat Company | Transhuman, Megastructure Engineering (125) | Habitat Modules, Orbital Harvest (round 3), Orbital Biologics, Cultured Meat (round 1) | +1.5 food; +1 happy, +1 health | ... Headquarters, size 12 | Habitat Outfitting Yard, 5455 | Habitat Company Agent, 1745 |
| 28 | Outer System Volatiles Company | Stellar, Fusion Spacecraft (138) | Deuterium, Tholin Polymers, Cryogenic Nitrogen (round 1) | +2 production, +1 gold | ... Headquarters, size 14 | Volatiles Bunkering Depot, 9105 | Volatiles Broker, 2915 |
| 29 | Sunward Power Company | Stellar, Statites (137) | Lifted Solar Plasma, RT Superconductors (round 1), Beamed Power (round 3) | +3 production, +1 research | ... Headquarters, size 14 | Power Beaming Exchange, 8755 | Power Company Agent, 2800 |
| 30 | Deep Space Shipwrights | Stellar, Generation Ships (139) | Lightsail Film, Deep Diamond, Microgravity Alloys (round 1) | +2 production, +1 gold | ... Headquarters, size 14 | Orbital Slipway, 9455 | Shipwrights' Agent, 3025 |

"Per resource" = `CommercesProduced` / `YieldsProduced` in hundredths per copy of each prereq resource the city has,
times the world-size percent (`CvCity::getCorporationYieldByCorporation` / `...CommerceByCorporation`, facts 4.2).
HQ: `HeadquarterCommerces` gold 4 / 4 / 4 / 2 / 2 / 2 / 2 / 2 per city with the corporation (kept low because the
same number is charged as upkeep in every one of those cities, see below), the HQ building's own yields and gold
(Hansa +3 gold, VOC +4 gold, Foundries +4 research +2 gold, Shackleton +4 production +6 gold, Lagrange +4 food +8 gold,
the Stellar three +6 / +8 / +6 production and +10 gold), +1 point towards the first founding Great Person. Office: flat commerce or yields and +5 percent of one yield
per own resource (`BonusYieldModifiers`, the live coffeeshop pattern). All eight are permanent: no `ObsoleteTech`
(guide 3.5: nothing may take away what a player has).

Costs: office = the ordinary-building cost of the mod's table at the HQ technology's column (`cost_levels_r8.tsv`
`rule_REG` by iGridX; the live Moonbean coffeeshop, 870 at Mass Transit, follows the same rule). Executive = 0.32 x
that (the live executive's 275 against 870), rounded to 5. `iHurryCostModifier` 100 on offices (they can stand on
Earth too).

Upkeep, `CvCity::calculateCorporationMaintenanceTimes100` (CvCity.cpp 7840-7891, read by me after review
REVIEW_FC finding 2): every city with the firm pays (100 x the sum of `HeadquarterCommerces` + `iMaintenance` x copies of
prereq resources x world-size percent) x (17 + pop) / 18 x handicap percent, then civic and team modifiers. The HQ term
ignores world size and is the larger one, so the review's binding fix cut `HeadquarterCommerces` (first draft 8-12 for
the space firms meant 173-250 gold per size-340 city) and moved that reward into the HQ building's own yields.
`iMaintenance`: Hansa / VOC 100 (as all live firms), Foundries 75, Shackleton / Lagrange 25, the three Stellar firms 20.
Result (one copy of each resource, world and handicap 100, as verify_fc prints): space firms 52-60 gold at size 340
and about 4 at size 10; Hansa / VOC 139 and Foundries 124 at size 340 (live firms 140-200). verify_fc rule C6 now
fails a space firm above 70 gold at size 340 and any firm whose HQ commerces exceed the live 4.

## Resources and competition (the hard constraint)

Two corporations compete if they share any prereq resource (`CvGame::isCompetingCorporation`, facts 4.2). I read the 23
live corporations (`Assets\XML\GameInfo\CIV4CorporationInfo.xml`, the only corporation file; no module or staged batch
has another) - their prereqs are the table in `content\r8\research\r8-res-faith\corp_table.md`. FC's 26 prereq
resources share none with them and none with each other: **all eight FC firms can sit in one city together, and none
of them pushes out a live firm.** verify_fc rule C2 proves this against the live file and all staged batches.

Choice of resources: the brief asks for the pack's own goods first. 20 of the 26 are pack goods (round 1's fourteen
Sol trade goods: all 14; round 3's three power goods 3/3; round 7: Sandalwood, Camphor,
Betel). The six base-game ones are free of every live firm and are what the real company traded or made: Fur, Wax,
Amber (the Hansa's eastern goods), Microchips (a foundry's product), Moon Rocks (lunar mining). Round 7's other 14 map
resources are left free for later firms. Every resource's `TechCityTrade` is a live enabled technology (C2). Five
resources become tradable only AFTER their firm's HQ technology (marked LATER in verify_fc's output: ZBLAN fibre,
qubit arrays, sintered regolith, orbital harvest, lifted solar plasma): those firms start on their other resources and
grow as the player researches on - deliberate, each firm has at least one resource available at founding.

Where the space goods come from (live producers, read from all building files): every one of them has an Earth
producer (downports, terminals, factories: e.g. Alloy Downport, Harvest Downport, Rectenna Farm, Deuterium Terminal,
Plasma Receiving Station) and space producers (Polar Ice Mine, Microgravity Foundry, Coronal Plasma Siphon ...). So the
space firms work in Earth cities as well as in space cities.

## Founding - what a player has to do (Great Person merge, the proven pattern; facts 4.2 / 6.2 step 5)

The HQ is a `SPECIALBUILDING_CORPORATION_HQ` building with `FoundsCorporation`, `GlobalCorporationCommerce`,
`iMaxGlobalInstances 1` and no `iCost`; the merge entries add it to the `<Buildings>` list of Great Person units
(lists are united: `CvUnitInfo.cpp` 5116 `CopyNonDefaultsFromVector`, `CvXMLLoadUtility.h` 679-691 - read).
`CvUnit::canConstruct` (CvUnit.cpp 10015) then asks only: the unit lists the building, the city is the unit's team's,
and `CvCity::canConstruct` passes (technology, population, map category, not hosting a competing HQ). Realistic
Corporations is OFF in the player's game (facts 1.2), so this route is the live one.

| corporation | who founds it | where |
|---|---|---|
| Hanseatic League | a Great Merchant | an Earth city of size 6+, once Guilds is known |
| Dutch East India Company | a Great Merchant or a Great Admiral | an Earth city of size 8+, Corporation |
| Clean Room Foundries | a Great Scientist or a Great Engineer | an Earth city of size 10+, Flash Memory |
| Shackleton Ice Company | a Great Engineer or a Great Merchant | any city of size 12+ (Earth or space), In-Situ Resources |
| Lagrange Habitat Company | a Great Engineer or a Great Merchant | any city of size 12+, Megastructure Engineering |
| Outer System Volatiles Company | a Great Merchant or a Great Engineer | any city of size 14+, Fusion Spacecraft |
| Sunward Power Company | a Great Engineer or a Great Scientist | any city of size 14+, Statites |
| Deep Space Shipwrights | a Great Engineer or a Great Admiral | any city of size 14+, Generation Ships |

The player moves the Great Person into the city and presses its build button for the HQ (as for a live HQ). Then the
HQ city trains executives (they need the HQ in the city: `PrereqAndBuildings`), and an executive spreads the firm into
any city that has at least one of the firm's resources and enough gold (`CvUnit::canSpreadCorporation`, read: needs a
prereq bonus in the target city, and the target must not host the HQ of a competing firm). The AI does the same
(`AI_construct` for the Great Person, `UNITAI_MISSIONARY` executives).

**Why the space HQs allow Earth (decision):** every Great Person unit is `MAPCATEGORY_EARTH` only (I listed all GP
units: none has a space category) and cannot enter a space plot (`CvUnit::canEnterPlot` 5755, map category check).
A Great Person BORN in a space city could still build there (`createGreatPeople` places it without a check, and
`canConstruct` does not test the unit's category - read), but that is luck. So the five space firms' HQ, office and
executive carry EARTH + all seven space categories: the reliable founding is a Great Person in an Earth city, and the
executive then travels into space. Space executives copy the Emigrant Liner's movement (round 3, installed and run):
`bCanMoveAllTerrain`, `bCanMoveImpassable`, `bIgnoreTerrainCost`, `TERRAIN_SUN` impassable, 4 moves, shuttle model.

## Engine facts used (all read by me or taken from ENGINE_FACTS_R8_FAITH.md)

* TGA 23-30: contiguous after the live maximum 22 (verify_fc C1 reads the live file), unique, <= 49 (facts 2.1 traps).
* Glyph cells: corporation TGA t -> characters 8650 + 2t (badge) and 8651 + 2t (HQ star); TGA 23-30 = cells
  8696-8711, white placeholders today (facts 3.2). The art rows name the cells.
* `CvCity::isActiveCorporation` / `canSpreadCorporation` (read): a city needs at least one prereq resource.
* Live corporation tag order breaks the schema's sequence (iHealth after YieldsProduced, tags the schema lacks), so
  order is not enforced at load; FC follows the schema order anyway (verify_fc C1b).
* Merge losses (memory `c2c-merge-entry-losses`, UNITS facts 1): the four live GP units carry none of
  `CivilizationNames`, `ExtraHoverText`, `iAttackCombatModifier`, `iDefenseCombatModifier` (C5 reads them) and
  `FormationType` is restated.

## Validator (`hz_validate.py`) - last run: ERRORS 48, WARNINGS 20, all of one of these kinds

* 40 x `unknown identifier CORPORATION_HZ_...` (5 per corporation: the office's `PrereqCorporation`, the HQ's
  `FoundsCorporation` / `GlobalCorporationCommerce`, the executive's `PrereqCorporation` / `CorporationSpreads`): the
  tool does not read corporation files yet (new round-8 kind). The Types exist in `Horizons_FC_CIV4CorporationInfo.xml`.
* 8 x `no <iCost>` on the HQs: deliberate - every live HQ has no iCost and is built by a Great Person (facts 4.2);
  verify_fc C3 checks that each HQ is listed by a Great Person merge entry instead.
* 1 warning `file name does not match any known
  kind` for the corporation file (the loader's rule above says it loads); 16 warnings `text key not referenced` (the
  corporation keys, referenced from the corporation file the tool does not read); 3 warnings `World Wonder without
  MovieDefineTag` - the tool counts `iMaxGlobalInstances 1` HQs as World Wonders; live HQs have no movie, so no splash
  was requested.

`verify_fc.py` last line: `verify_fc: 8 corporations, 16 buildings, 8 units, 4 merge entries, 88 texts - 0 errors`.

## Sources of the facts in the texts

* Hanseatic League: Wikipedia "Hanseatic League" - Kontore London Steelyard, Bruges, Bergen Bryggen, Novgorod Peterhof;
  eastern exports beeswax, furs, timber, resin, flax, honey, grain, amber among the eastern Baltic's goods; stockfish
  from Bergen; the cog on seals; Peace of Stralsund 1370; Diets in Luebeck; last Diet 1669; Luebeck, Hamburg, Bremen
  kept the name. (The date of the first Diet is disputed - 1356 or 1358 - so the text gives none.) Bryggen World
  Heritage Site: UNESCO list (1979).
* VOC: Wikipedia "Dutch East India Company" - chartered 20 March 1602 by the States General; one of the first
  joint-stock companies, shares traded in markets that became the Amsterdam stock exchange; Batavia 1619; Cape 1652;
  Dejima 1641-, only European trade with Japan; dissolved 31 December 1799. Oost-Indisch Huis: Wikipedia - completed
  1606, most likely by Hendrick de Keyser, Amsterdam chamber offices, warehouse, auction room, Heeren XVII met there,
  later Batavian colonial government, now University of Amsterdam, meeting room reconstructed 1976. Fort Concordia,
  Kupang, 1653, for the sandalwood trade: atlasofmutualheritage.nl (Concordia fort, Timor) and Leiden publications.
  Camphor among the goods the Dutch bought at Dejima: Wikipedia "Dejima" (copper, silver, camphor, porcelain,
  lacquerware, rice). Areca nuts among the VOC's Ceylon trades beside cinnamon: Leiden dissertation on VOC Ceylon
  (scholarlypublications.universiteitleiden.nl) and secondary summaries.
* Clean Room Foundries: Wikipedia "Cleanroom" - Willis Whitfield, Sandia National Laboratories, 1960, constant highly
  filtered airflow. Wikipedia "Foundry model" - first dedicated foundry 1987 in Taiwan; a new fab exceeds 1 billion
  dollars; fabless designers. The firm itself is fictional and names no brand.
* Shackleton Ice Company: Wikipedia "Shackleton (crater)" - about 21 km, on the south pole, rim mostly sunlit, floor in
  permanent shadow, Lunar Prospector hydrogen, NASA 2006 outpost candidate. Li et al., "Direct evidence of surface
  exposed water ice in the lunar polar regions", PNAS 115 (2018) 8907-8912, Moon Mineralogy Mapper on Chandrayaan-1.
  Outer Space Treaty 1967, Article II (no national appropriation); national resource laws since 2015 (United States
  2015, Luxembourg 2017 and others) - general knowledge, stated without dates in the text. (Shackleton is also the
  round-6 natural wonder "Wonder of Nature (Shackleton Crater)"; no name clash.)
* Lagrange Habitat Company: Wikipedia "Gerard K. O'Neill" - "The Colonization of Space", Physics Today, September 1974;
  ten-week NASA Ames study June 1975; Space Studies Institute 1977. Lagrange's 1772 essay on the three-body problem
  (L4 / L5). Stanford torus (1975 study): about 1.8 km across, 10,000 residents, light brought in by mirrors - Wikipedia
  "Stanford torus".
* Outer System Volatiles: Wikipedia "Tholin" - Carl Sagan and Bishun Khare, Nature, 1979; Titan, Pluto, Triton.
  Wikipedia "Atmosphere of Titan" - about 94-98 percent nitrogen, surface pressure about 1.5 bar. Wikipedia "Sputnik Planitia" - nitrogen ice, about
  1,400 x 1,200 km, New Horizons July 2015.
* Sunward Power: Wikipedia "Space-based solar power" - Glaser November 1968, patent 1973 (rectenna), Goldstone 1975
  tens of kilowatts (30 kW over 1 mile), Caltech MAPLE / SSPD-1 March 2023. Wikipedia "Statite" - Robert L. Forward,
  US patent 5,183,225, 2 February 1993. Wikipedia "Star lifting" - term coined by David Criswell.
* Deep Space Shipwrights: Wikipedia "IKAROS" - JAXA, launched May 2010, first solar sail in interplanetary space,
  polyimide 7.5 micrometres. Forward, "Roundtrip interstellar travel using laser-pushed lightsails", J. Spacecraft and
  Rockets 21 (1984) 187-195. Kraus et al., "Formation of diamonds in laser-compressed hydrocarbons at planetary
  interior conditions", Nature Astronomy, August 2017 (SLAC LCLS; polystyrene to nanodiamonds).

No quotations are used.

## Doubts and open points

1. Titan: the text says "its surface pressure half as high again as Earth's" (1.5 bar), not density (fixed while
   writing these notes).
2. Glyphs: the 16 cells are white placeholders until painted, and per facts 3.3 ALL corporation glyphs (live too) are
   probably invisible in this exe until the DLL fix (F0 / F1) - not FC's to decide.
3. Untested in the game (tests for the bench, facts section 7): C1 found + spread + yields; C2 megacity upkeep; F2 glyphs;
   NEW: **S1** a space executive trained in an Earth HQ city really walks from Earth onto cislunar plots (the liner
   precedent says yes, but the liner has fewer categories); **S2** the AI moves its space executives into space.
4. Corporation buttons have no `_D` twin (religions need one; `CvCorporationInfo` has no disabled button - not
   checked in source, UNVERIFIED but the 23 live corporations have none either).
5. Old save: the eight start unfounded and foundable (facts 2.3 / 4.2); the player's Transhuman-era game can found the
   six later firms at once with Great People, the two early ones only once it has their technologies (it has).
