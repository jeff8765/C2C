# Batch HA notes (Ancient era: 16 World Wonders, 3 ordinary buildings)

Validator: `ERRORS: 0   WARNINGS: 0` (19 buildings, 57 text keys). All 19 rows implemented exactly as assigned
(Type, name, PrereqTech, iCost); nothing skipped.

## How the numbers were chosen
* Read all 38 live Ancient entries of `GreatWonders_CIV4BuildingInfos.xml` and about 25 ordinary buildings at tech
  columns 12-31. Every value is at or below what a live Ancient wonder already does (culture 2-6, tourism 2-5,
  great-people rate 1-2, one free specialist, defence 40 vs 50-100 live, XP 2-3, local happy/health 1-2).
* Each wonder has one job: Jericho defence, Newgrange priests, Skara Brae health, Step Pyramid engineers, Punt trade
  routes, Zea navy, Thutmose research, Gilgamesh culture, Tyrian gold, Tel Rehov food/honey, Ur happiness, Nebra
  research in star huts, Kikkuli mounted units, Kitchen empire health, Wheel free Wheelwrights, Dholavira water.
* Ordinary buildings mirror live ones: Pathfinder's Lodge = Fletcher's Hut pattern with the Carnival's recon 2 / hunter 1;
  War Galley Slip = Temple of Enki's wooden-ship XP 2 plus the usual +10 unit production; Specimen House = Stargazer's Hut
  (-1 gold, +1 research, education 2).

## Mechanics checked in the DLL source copy (`S\mapfix\c2c_src\CvCity.cpp`), and what changed because of it
* `CvCity::getNumBonuses` returns 0 until the team has the bonus's TechCityTrade. Incense trades at Calendar (x35), so a
  free Incense from Punt (x23) would have done nothing for 12 columns. Punt gives **Ivory** instead (trade tech x8, and
  ivory is in the Punt cargo lists).
* `CvCity::checkBuildings` keeps testing `Bonus`, `PrereqBonuses` and `iPrereqPopulation` after construction and switches
  the building off when they fail. So: the Kitchen Tablets have no writing-material requirement (it would have silently
  disabled a permanent wonder once tablets/scrolls/books disappear late in the game); Skara Brae (Stone), Nebra (Bronze
  Wares, same as Antikythera) and Kikkuli (Horses) do go dormant if the resource is lost - intended.
* `FreeBuilding` only tests location and obsolescence, but the free copies are then subject to the same check: a free
  Wheelwright is inactive in a city with no Wood / Prime Timber / Bamboo. Accepted as natural (the Strategy text says
  "each one that has timber").
* `GlobalBuildingExtraCommerces` is player-wide per building of that type (Cahokia / Serpent Mound pattern).
* `PrereqOrBuildings` / `PrereqInCityBuildings` are construction-only, ignore obsolete members and need an *active*
  building, so each OR list also names the buildings that replace its first member.
* `bWater` + `iMinAreaSize 10` is the Colossus / Great Lighthouse coastal gate; `PrereqOrTerrain` (Dholavira) tests owned
  tiles, as Mesa Verde does.

## Things I am not sure of
1. **Shipsheds of Zea uses `UNIT_GREAT_ADMIRAL`** as its great-person type. Valid and used twice live, but only by two
   column-60 naval academies. If an Ancient-era Great Admiral is unwanted, change it to `UNIT_GREAT_GENERAL`.
2. **Step Pyramid `PrereqBonuses` = Stone / Marble / Bricks** (copied from The Great Pyramid). Marble and Bricks trade at
   Masonry (x24), one column after the wonder (x23); Stone (x3) satisfies the OR, so the wonder is reachable on time.
3. **Tyrian Purple** requires Murex *or* Dye to build; afterwards its own two free Dye keep the requirement satisfied. The
   Murex link is the extra gold. A hard Murex requirement was rejected because the wonder would be unbuildable on a map
   without murex.
4. **Reservoirs of Dholavira** needs desert, dunes, scrub, salt flats or badland in the city's tiles. Flavourful, but a
   player with no arid land cannot build it (same situation as Petra and peaks).
5. **Permanent wonders** (no ObsoleteTech): Step Pyramid, Gilgamesh, Tel Rehov, Ur, Kitchen Tablets - about the live
   share (45 percent of Ancient wonders obsolete). Ur's +1 happiness on the continent and the Kitchen's +1 health in
   all cities therefore last all game, like The Hanging Gardens.
6. **Free Wheelwright in every city** is the strongest effect in the batch (+2 production, +2 gold per city with wood).
   It follows the live free-building pattern (Tablet Maker 118, Irrigation Canals 160, Walls 292 hammers); the wonder
   gives little else and obsoletes early, at Machinery (x39), when the Carriage Builder unlocks. That is deliberately
   *before* the Wheelwright's own obsolescence (Motorized Transportation, where it turns into a Carriage Builder), so
   the free copies are simply removed and never convert into free Carriage Builders. If it still tests too strong,
   swap `FreeBuilding` for a local yield.
7. The DLL source in the scratchpad may not be the exact build of this install; the mechanics above were read, not played.
8. ObsoleteTech choices are mine: Jericho Engineering, Newgrange Theology (as Cahokia), Skara Brae Architecture, Punt and
   Nebra Astronomy (as Colossus / Antikythera), Zea and War Galley Slip Naval Cannon, Thutmose Botany, Tyrian Chemistry,
   Kikkuli Cavalry Tactics (as Stable), Wheel Machinery (see 6), Dholavira Steam Power (when the modern Reservoir
   appears), Pathfinder's Lodge Cartography, Specimen House Biology.
9. The three ordinary buildings have no `iConquestProb` (as Fletcher's Hut and Stargazer's Hut), and their town
   requirement is the live Storage Pit / Granary / Barter Post / Trading Post list without its two modern members.
10. **Two cross-references inside this batch**: Shipsheds of Zea accepts `BUILDING_HZ_WAR_GALLEY_SLIP` and the Botanical
    Garden accepts `BUILDING_HZ_SPECIMEN_HOUSE` as one alternative in their `PrereqOrBuildings` (live buildings are
    listed beside them, so each wonder stays buildable if the ordinary building is dropped - then delete that one line).
    The three ordinary buildings come first in the file, so nothing refers forward. No other batch is referenced.

## Text
* Civilopedia entries are 144-156 words (whitespace count). Facts were checked on 2026-11-10 against the Wikipedia
  articles for Jericho, Newgrange, Skara Brae, Djoser, Punt, Hatshepsut, Gilgamesh, Tyrian purple, Tel Rehov, the Royal
  Game of Ur, the Nebra disc, Kikkuli, the Yale tablets, the Ljubljana wheel, Dholavira, the Semna Despatches, the Zea
  Harbour Project and the Karnak botanical garden, plus searches for the ship-shed inventory (372 sheds, 196 at Zea) and
  the Tel Rehov yield. Where sources disagree the text uses the cautious form ("about 30 centimetres", "over 12 metres",
  "about seven months", "between 5,100 and 5,350 years old").
* Not confirmed by those pages, written from general knowledge: thirty rowers per ship for Punt, baited baskets and the
  shell heaps of the purple works, the year-25 date of the Karnak inscription, the bird dish of the Yale tablets, the
  Medinet Habu sea battle and the dating of the ram and second oar level.
* Strategy texts quote no numbers; every wonder that obsoletes names the tech that ends it.

The XML was produced from a small generator script and then read through line by line; the script and other working
files have been removed, so later changes should be made directly in the two XML files.
