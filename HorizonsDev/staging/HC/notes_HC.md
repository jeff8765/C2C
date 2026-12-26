# Horizons batch HC - Classical and Medieval (22 World Wonders, 4 ordinary buildings)

All 26 assigned rows are implemented exactly (Type, English name, PrereqTech, iCost). Nothing was skipped.
Validator: `ERRORS: 0   WARNINGS: 0`. The two XML files are generated from `_work/gen_hc.py` (data + self-check
that every row matches the assignment, pedia 90-160 words, strategy <= 2 sentences and no digits, ASCII).
Edit the generator and re-run it rather than hand-editing the XML.

## How the designs were calibrated

Read in full before writing: more than 30 live Classical and more than 25 live Medieval World Wonders, about 40
ordinary buildings of the surrounding tech columns, and the DLL source in `S\dllsrc` (CvCity::processBuilding, CvPlayer::processBuilding,
CvCity::canConstructInternal / isValidBuildingLocation / isValidTerrainForBuildings / checkBuildings) to confirm
what each tag does and whether it is city-local or player-wide. Every number sits at or below a live same-era
precedent; where the only precedents were stronger I went lower (Royal Road -5 global maintenance against live -10,
Domesday +3 percent gold against live +5, Scytale 20 espionage defence against live 25, Tabula +25 foreign trade
against live +50).

One clear reason per wonder, and the mechanic differs from wonder to wonder:

| wonder | the one reason | player-wide part |
|---|---|---|
| Euclid's Elements | +2 research in every Mathematics Academy / Department | GlobalBuildingExtraCommerces |
| Spartan Scytale | espionage defence and better spies in one city | none |
| Helepolis of Rhodes | +25 percent siege-unit production, siege XP | none |
| Imperial Examination Hall | +10 percent Great People rate in all cities | iGlobalGreatPeopleRateModifier |
| The Royal Road | -5 percent maintenance in all cities, +1 trade route | iGlobalMaintenanceModifier |
| Pantheon of Rome | free Engineer, culture | none |
| Sigiriya | defence + tourism for a hill city | none |
| Tower of the Winds | free Weather Vanes in every city | FreeBuilding |
| Dujiangyan | +1 food on river plots, food kept | none |
| Derinkuyu | +75 defence, +25 bombard defence, -25 percent war weariness (city) | none |
| Baths of Caracalla | +1 happiness from every Bath House | BuildingHappinessChanges |
| Domesday Book | +3 percent gold in all cities | GlobalCommerceModifiers |
| Windmills of Nashtifan | +4 food +3 production for an arid city | none |
| Book of Optics | +10 percent research, free Scientist | none |
| Lazzaretto Vecchio | -40 disease per turn, health | iGlobalHealth +1 |
| Tabula Rogeriana | +1 trade route, foreign trade, sea XP | none |
| Damascus Steel Forges | +3 XP for melee units | none |
| The Althing | -20 percent war weariness everywhere | iGlobalWarWearinessModifier, iRevIdxNational |
| Magna Carta | +1 happiness in all cities, -20 crime at home | iGlobalHappiness |
| Mont-Saint-Michel | +75 defence, culture (+10 percent), tourism, coastal | none |
| Qhapaq Nan | +25 percent worker speed, +1 trade route | iWorkerSpeedModifier |
| The Grand Canal | +2 trade routes, +3 food, river or coast | none |

`bTeamShare` is set only on the wonders that have a player-wide part, as most live wonders of that kind do.
No religion, civic, civilization or Python gates anywhere; no `<Help>`; no references to other `BUILDING_HZ_*`.

## Decisions worth knowing about

* **Royal Road**: the brief suggested cheaper distance maintenance, but `iDistanceMaintenanceModifier` has a single live
  use and the validator would reject it, so it uses `iGlobalMaintenanceModifier` (-5).
* **Grand Canal "river or coast"**: `bWater` + `bRiver` + `iMinAreaSize 10`. In CvCity::isValidBuildingLocation the two
  flags together mean river OR coast (live precedent: BUILDING_DUTCH_DIKE, Canoe Builder).
* **Tower of the Winds** gives `FreeBuilding BUILDING_WEATHER_VANES`, a building of its own tech - the same pattern as
  Su Song's Workshop (Waterclock) and Tumen Amugulang Palace (Fountain). Free copies skip construction prerequisites
  but are still switched off in cities without any of the metal-wares bonuses the Vanes need. No ObsoleteTech, so the
  free Vanes are never taken away early (they retire with the Vanes' own obsolescence).
* **Euclid's Elements** also lists BUILDING_MATHEMATICS_DEPARTMENT (unlocks at Statistics, replaces the Academy) in both
  its Or-prerequisite and its bonus list, so the wonder does not silently stop working where the Academy was replaced.
  It obsoletes at Abstract Mathematics.
* **Prerequisite lists follow replacement chains** (Barracks/Garrison/Military Base, Sundial/Waterclock/Townclock,
  Harbor/Port/Commercial Port, Trails/Roads/Paved Roads ...) because a replaced building no longer counts as active.
* **Resource and population gates are permanent conditions in this DLL** (CvCity::checkBuildings disables a building
  that loses its `Bonus` / all of its `PrereqBonuses` or falls below `iPrereqPopulation`). Affected: Helepolis (Iron
  Wares), Royal Road (Horse), Pantheon (Cement), Sigiriya (Bricks), Book of Optics (Glassware), Damascus Forges (Steel
  Ingots), Cipher Office (writing material); population 7 on Baths, Lazzaretto, Grand Canal. This is how the live
  wonders behave too (Silk Road needs Silk). Checked for each: the bonus is tradeable (TechCityTrade) no later than
  the building's own tech, and the two never-obsoleting wonders with a resource gate (Pantheon: Cement, Sigiriya:
  Bricks) use bonuses that stay obtainable all game (Modern Earthworks supplies both and never obsoletes).
* **Obsolescence**: military and administrative wonders obsolete (Helepolis and Ballista Range at Gunpowder, Derinkuyu
  and Damascus at Rifling, Scytale and Cipher Office at Encryption Machines, Exam Hall at Compulsory Education, Royal
  Road at Telegraph, Baths at Modern Sanitation, Domesday at Statistics, Nashtifan at Steam Power, Optics at Physics,
  Lazzaretto at Antibiotics, Tabula at Sextant, Althing at Representative Democracy, Magna Carta at Constitution,
  Qhapaq Nan and Grand Canal at Railroad). Pantheon, Sigiriya, Tower of the Winds, Dujiangyan and Mont-Saint-Michel
  never obsolete (monuments that still stand; live precedent for permanent defence: Machu Picchu +100, Alamut +25).
* **Helepolis and Derinkuyu give no culture**, and Derinkuyu no Great People points, like the live Sun Tzu's Art of War
  and Archimedes' Workshop: they are pure military wonders.
* **Ordinary buildings** each have two small effects and an ObsoleteTech; none has a ReplacementBuildings chain because
  no later live building is an obvious successor.

## Things I am not fully sure about

1. `UNIT_GREAT_STATESMAN` as GreatPeopleUnitType (Exam Hall, Althing, Magna Carta): valid and used by 4 live wonders, but
   all of those are tech column 48 or later. Lawyers (Courthouse, column 34) already generate the same Great Person,
   so it is reachable in the Classical era; if you would rather not, UNIT_MERCHANT is the safe swap for the Exam Hall.
2. `iRevIdxNational -3` on the Althing only matters with the Revolution option on; live values range -1 to -10 and I
   could not judge the scale beyond that.
3. Two never-obsoleting defence wonders (Sigiriya +50, Mont-Saint-Michel +75). In the envelope, but if the lead wants
   fewer permanent defence bonuses, give them ObsoleteTech TECH_RIFLING (costs them their culture too).
4. Tower of the Winds is the strongest effect in the batch (a free +2 food building in every city). It is precedented,
   but if it reads as too much, the simplest fix is to drop `FreeBuilding` and give it `iCoastalTradeRoutes 1` or a
   flat research bonus instead.
5. Windmills of Nashtifan can only be built with desert, dunes, scrub or barren terrain in the city radius. That is
   deliberate (it gives the wonder an identity and a gate) but it does make it unavailable to many cities.
6. Derinkuyu requires a Cellar in the city (the underground cities grew out of rock-cut storerooms) - a slightly
   unusual prerequisite, chosen over Walls.
7. The four `iCost*Modifier` ratings are descriptive only as far as I can tell (the DLL source here reads differently
   named text tags), so I set them by analogy with live wonders of the same kind.
8. History: facts were checked against reference articles on 2026-11-10. Deliberately hedged in the text because sources
   disagree: the date of the Tower of the Winds, the width of the Pantheon oculus (8.2 to 9.1 m), the length of the
   Qhapaq Nan (30,000 km per UNESCO, up to 40,000 elsewhere), whether the scytale was a true cipher, the age of the
   Nashtifan mills, and why Damascus steel-making was lost. The four ordinary buildings are generic institutions, so
   their Civilopedia entries describe the real practice behind them rather than one site.

## Scratch files

`_work\gen_hc.py` is the generator (source of truth). The other `_work\*.py` files are read-only query helpers used
during the survey; they are not needed to rebuild anything.
