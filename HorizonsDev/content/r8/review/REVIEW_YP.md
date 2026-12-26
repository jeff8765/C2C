ACCEPTED (after fixes, 2026-11-15 00:35)

Re-check 00:35: finding 8 (Zvezda leak now in the past tense, sealed / NASA January 2026, source in the notes) and
finding 9 ("until shortly before re-entry") are in the generated text (23:38); the notes' run lines and revision-2
tables are updated (finding 12). `verify_yp.py` -> 0 errors; `names_r8.py --batch YP` -> 0 clashes;
`hz_validate.py` -> the same 12 tool-unknown errors, which the coordinator accepts (the reasoning holds: `IntExpr::read`
reads `Div` with two child expressions the way it reads `Mult`, and the live core trait file runs the same form,
finding 2). `validate_r8.py` currently crashes in the tool itself (RecursionError), not in the batch.

First verdict: ACCEPTED WITH FIXES (2026-11-14 23:40; engine side clean; two text fixes in the space buildings' pedias)

# Review of batch YP - Preparedness (reviewer `r8-rev-society`)

Read: `staging\YP\` (property XML, building XML, game text, `gen_yp.py`, `verify_yp.py`, `preparedness_block.md`,
`notes_YP.md`, `art_YP.tsv`) as staged at 23:16, i.e. WITH the coordinator's revision (penalty levels Earth-only, three
space source buildings). Engine source `HZ\engine\c2c\Sources`. Scratch: `review\_work\r8-rev-society\`
(`div_live.py`, `peers.py`).

Runs: `verify_yp.py` -> `verify_yp: 0 errors`. `validate_r8.py staging\YP` -> `ERRORS: 0 WARNINGS: 19` (7 shared pedia
key, 7 no PrereqTech, 5 no MapCategoryTypes - all intended). `hz_validate.py staging\YP` -> `ERRORS: 12` - all the old
tool not knowing round-8 things: `PROPERTY_HZ_PREPAREDNESS` unknown (x3) and the `iAmountPerTurn/Div/...` tag paths
(x9; in live XML the Div form occurs only in TraitInfos, not BuildingInfos - see finding 2). `names_r8.py --batch YP`
-> 0 clashes.

## Findings

1. NOTE - engine, `Horizons_YP_CIV4PropertyInfos.xml`: matches facts 9.2. File root `_CIV4PropertyInfos.xml` and element
   path `/Civ4PropertyInfos/PropertyInfos/PropertyInfo` = the loader (`CvXMLLoadUtilitySet.cpp` 796, before buildings).
   `bSourceDrain 1` (kept by `clearForRecalculate`, CvProperties.cpp 280-288); both global manipulators carry
   `GAMEOBJECT_CITY` (`CvPropertySource::isActive` 65-76); no propagator; text keys shaped like live
   `TXT_KEY_PROPERTY_TOURISM_*` (`%D1`). `PropertyBuildings` resolve late (CvInfos.cpp 25644), ranges are inclusive and
   do not overlap (CvCity.cpp 1538). Glyph: `FontButtonIndex 16` -> character `iSavePosition + 16`
   (CvGameTextMgr.cpp 34867-34875); `iSavePosition` comes after the religion / corporation lists PADDED to 50 + 50, so
   the six new religions and eight corporations of FA / FB / FC do not move it.
2. NOTE - the "unproven" drain form is proven. `IntExpr::read` 190-211 takes exactly two children (AttributeType, then
   the generic constant branch for `<Constant>`), `IntExprDiv::evaluate` 522-526 truncates toward zero and guards a
   zero divisor. The identical shape runs in the live core: `CIV4TraitInfos.xml` has 20 uncommented
   `Div ATTRIBUTE_POPULATION / Constant` sources in `PROPERTYSOURCE_CONSTANT` entries with `GAMEOBJECT_CITY`, e.g.
   `TRAIT_PROTECTIVE` line 1721 (crime, population / -2: a negative divisor, as YP uses). So probe P2 confirms numbers,
   it no longer has to prove the form. `verify_yp.py step()` reproduces `CvPropertySourceDecay` predict / correct
   (329-362) line for line, including the engine's sign quirk for negative values (`iDiff += iExtra / 2` shrinks the
   decay base when the drain pushes further down, so a neglected city rests at about -33.8 x drain, not -32.8 x).
3. NOTE - level buildings are granted exactly as intended. `checkPropertyBuildings` (CvCity.cpp 1520-1554, not for NPC
   players, no `AddDLLMessage`, so no message burst in 161 cities) asks `canConstruct(b, false, false, true, true)`:
   no PrereqTech passes (`CvPlayer::canConstructInternal` 6727, NO_TECH == eIgnoreTechReq), `iCost -1` is ignored under
   bIgnoreCost (6810) and keeps the player from building them by hand; map category comes from the plot's TERRAIN only
   (`CvPlot::getMapCategories` 13463-13466). The fire events cannot burn them (`CvRandomEventInterface.py` 6379 / 6416
   skip cost < 1 and nuke-immune buildings). Per-population effects are summed and sign-split as the notes say
   (CvCity.cpp 4799-4800, 8462-8468, 5912 / 5926, 21925-21942) and rebuilt on recalculation (22075-22076).
4. NOTE - old save (the player's game): property values are read through `REMAPPED_CLASS_TYPE_PROPERTIES` with
   ALLOW_MISSING (CvProperties.cpp 310-344), so the save loads and every city starts at 0 = neutral band, no level on
   turn 1. The usual "recalculate modifiers?" answer keeps the value (bSourceDrain) and rebuilds flammability from the
   level buildings' static `<Properties>`. From the first turn the drain works in every city; Earth cities below about
   150 citizens never reach a penalty, larger ones get -1 happiness after 48+ turns of neglect; space cities sink
   without any penalty and climb with their one space building (finding 6). Nothing taken away, no popups, no upkeep.
   Cost per turn: two more global manipulators type-checked against every object (the decay's own `isActive` reads
   the object's value first, a short vector lookup) - negligible beside the live ~25.
5. NOTE - revision, part 1 (penalty levels Earth-only): done in the table (`EARTH_ONLY`), the XML and all texts
   (strategy lines say "Only cities on Earth suffer it"; the shared pedia says a city in space can sink without
   penalty). Same rule as all 188 live threshold buildings.
6. NOTE - revision, part 2 (three space sources): `P2K_CIV4TerrainInfos.xml` gives every space terrain exactly one of
   CISLUNAR (`TERRAIN_ORBIT`, `TERRAIN_CISLUNAR_SPACE`), SOLAR_SYSTEM (inner / outer space, Mercury, asteroids, the
   Jovian moons) or LUNAR / MARTIAN / VENUSIAN / TITANIC - so each space city qualifies for exactly ONE of
   Lifeboat Moorings / Bulkhead Compartment Grid / District Air Reserves; none stacks. Techs live and enabled
   (Artificial Photosynthesis col 123, Weightless Flight 125, Orbital Megastructures 127); costs 5055 / 5455 / 5905 =
   `rule_REG` of those columns in `cost_levels_r8.tsv`; +2 happiness / +3 health is what the live space buildings of
   columns 121-127 give at 5000-6000 (`peers.py 121 129 space`), hurry 10000 and iAsset 4 are the space house style.
   Population / 8 against the drain of / 10 is YP's own, documented exception to the 2 / 5 / 10 rule. The Div source
   is evaluated with the CITY object wherever building sources are read (CvCityAI.cpp 14097, CvCity.cpp 22562);
   the only player-object evaluations (CvPlayerAI.cpp 10229, 27792) are unit / promotion sources, and a non-city
   object returns 0 for the attribute (`CvGameObject::getAttribute` 920-923) - no crash path.
7. NOTE - AI: `iAIWeight 40` makes `CvCity::getPropertyNeed` (CvCity.cpp 23935: `iNeed * (iAIWeight / 50)`, integer
   division) always 0, so `AI_choosePropertyControlUnit` (called at four production priorities) never fires for
   Preparedness - no hunt for control units that do not exist, no "emergency" builds. The AI still values every
   source in ordinary building choice (`buildingPropertiesValue` 14081-14139, steady state 100 x amount / 3, and
   `getGlobalSourcedProperty` 22658 includes the drain). Keep 40: with 50 every AI space city, negative but
   penalty-free, would trigger emergency property control every turn.
8. BLOCKER (false today) - `TXT_KEY_BUILDING_HZ_BULKHEAD_COMPARTMENTS_PEDIA`: "Since September 2019 air has leaked
   slowly ... the tunnel's hatch is kept shut ... when it is open the hatch to the American segment is closed" is
   present tense, but the leak has been stopped: in January 2026 NASA confirmed the PrK cracks were sealed and the
   tunnel's pressure "remains stable" (heise.de 5 January 2026, https://heise.de/-11129028, citing Ars Technica and
   NASA spokesperson Josh Finch). Rewrite in the past tense, e.g. "From September 2019 air leaked slowly through tiny
   cracks in the transfer tunnel of its Zvezda module. For years the tunnel's hatch was kept shut except when a crew
   needed to pass, and while it was open the hatch to the American segment was closed, so that a failure would stay
   sealed off in one part of the station, until the cracks were sealed; in January 2026 NASA reported that the
   tunnel was holding its pressure." Put the source in `notes_YP.md`.
9. FIX - `TXT_KEY_BUILDING_HZ_LIFEBOAT_MOORINGS_PEDIA`: the Apollo 13 crew did not live in Aquarius "until they were
   home" - they moved back into the command module Odyssey and cast Aquarius off about an hour before re-entry.
   Write "... used as a lifeboat, until shortly before re-entry." (rest of the paragraph checked: SOLAS 1914 after the
   Titanic; Soyuz MS-22 radiator hit 14 December 2022, Rubio's seat liner moved to Crew Dragon Endurance in January
   2023, Soyuz MS-23 launched uncrewed 24 February 2023 - all correct).
10. NOTE - other facts checked, all correct: vigiles set up by Augustus in AD 6, seven cohorts; Rebuilding of London
    Act passed February 1667, royal assent 8 February 1667, "brick and stone preferred" (Wikipedia, as the notes cite;
    its statute title says 1666 - "the Rebuilding Act of 1667" is still true); Sendai Framework adopted March 2015,
    four priorities as paraphrased; SOLAS 1974 subdivision rules; MOXIE first oxygen 20 April 2021, 122 grams over 16
    runs, last run August 2023. No quotations. ASCII clean, no `%` except the engine's `%D1` placeholders, no raw
    `<` `>` `&`. MOXIE's first oxygen is also told in round 7's TO texts (installed) - a different building, acceptable.
11. NOTE - for the coordinator: the glyph (cell 16, both font files) must be painted before the install. Every source
    prints as "amount, glyph, per turn" (`CvPropertySourceConstant::buildDisplayString`, CvPropertySource.cpp 180-188),
    so with an empty cell the help of every Preparedness building and of the Warden reads "5  per turn" with nothing to
    say what rises. The space buildings print the expression (citizen icon / 8) - fine.
12. NOTE - `notes_YP.md` still quotes the pre-revision runs ("ERRORS: 0 WARNINGS: 28" for hz_validate) and its
    tables / file list do not yet mention the three space buildings and the Earth-only rule; update when reporting.

## What the author must do

Findings 8 (BLOCKER) and 9 (FIX), in `gen_yp.py`'s SPACE table, regenerate, re-run `verify_yp.py`, and update the
notes (12). Everything else stands.
