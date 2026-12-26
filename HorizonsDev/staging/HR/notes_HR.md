# Batch HR (Renaissance) - author notes

17 entries, all rows implemented exactly as assigned (Type, English name, PrereqTech, iCost). No deviations, nothing skipped.
Validator: `ERRORS: 0   WARNINGS: 0`.

## What each one does (and the live precedent it copies)

| building | main mechanic | live precedent mirrored |
|---|---|---|
| Gutenberg's Press | free Printer's Workshop in every city; needs a Printer's Workshop in the city; obsoletes with it (Rapid Prototyping) | Library of Nineveh (free Tablet Maker, requires one, obsoletes with it) |
| Accademia del Cimento | +8 research, -10 gold, 2 scientist slots; +1 research per Weather Vanes and +2 per Weather Glass Station in all cities | Rosetta Stone / Genomic Encyclopedia (GlobalBuildingExtraCommerces), Copernicus (negative gold) |
| Montgolfier Workshop | +1 happy here, +1 happy in all cities, tourism 5, +2 XP for air units built here | Human Rights Declaration (iGlobalHappiness 1), Flight School (DOMAIN_AIR 2) |
| Van Eyck's Studio | +15 percent culture, +5 culture, +2 gold, 1 free Artist | Louvre / Hermitage / Sultan Qaboos (culture modifier 10-25), Ming Vase Workshop (free artist) |
| Mint of Potosi | +10 gold, +2 more each with Silver Ingots and Silver Wares, 2 merchant slots, crime +5; needs Silver Ore | National Mint (bonus-boosted gold, crime +5), Colossus (forge/foundry OR list) |
| The Royal Society | +20 percent great people rate, 1 free Scientist, +6 research; needs University here and 3 in the empire | Holy See Library / Independence Hall (iGreatPeopleRateModifier 15-25), Dosan Seowon (N universities) |
| The Encyclopedie | +5 percent research in ALL cities, education 20; needs Books, a printer and 4 Libraries; obsolete at Computer Networks | Porcelain Tower / Confucian School (GlobalCommerceModifiers research 5), Fort Knox |
| Manila Galleon | +2 trade routes, +50 percent foreign trade route yield, +4 gold; coastal, needs Commercial Port; obsolete at Combustion | Feitoria / East India Company, Troyes Fair, Magellan's Voyage (obsolete tech) |
| Amsterdam Bourse | +15 percent gold, 2 merchant slots, crime +5; needs Bank here and 3 in the empire | Wall Street (25 percent, 3 slots, 4 stock markets) - deliberately weaker; Stock Market (crime) |
| Turtle Ship Yards | +3 XP for sea units, free Coastal Guard I for ships built here, +1 Great General point | Venetian Arsenal, The Erechtheum (PROMOTION_COASTAL_GUARD1), Ekal Masharti (Great General point + domain XP) |
| Leeuwenhoek's Microscopes | +1 health in all cities, disease -15, +6 research, scientist + doctor slot | Hippocratic Oath / Hanging Gardens (iGlobalHealth 1), Penicillin (disease -15, doctor slots) |
| Linnaean Garden | +10 percent research, +2 health, 2 scientist slots, air pollution -5 | Almagest / Great Mosque of Desert (research modifier 10-12), Castle Garden (health 2) |
| Kew Gardens | +3 health, +3 food, tourism 8, +2 research, +4 culture; needs Arboretum | Great Zimbabwe / Baray (flat food), Botanical Gardens NW (same prerequisite, health) |
| Portsmouth Block Mills | +20 percent production, +10 percent sea unit production, 2 engineer slots, air pollution +5; coastal with shipyard; obsolete at Manufacturing | Big Ben (production 20), Venetian Arsenal (DOMAIN_SEA 10 - the only value any live building uses) |
| Uraniborg | +8 research (+3 at Heliocentrism, +3 at Physics), -20 gold, 1 free Scientist; coastal; obsolete at Radar | Copernicus' Observatory (same tech, negative gold, obsolete tech), Metric System (TechCommerceChanges), Almagest (OR list) |
| Weather Glass Station (ordinary) | +1 food, +3 research; coastal, needs Glassware; obsoletes to Meteorology Lab at Climate Models | Weather Vanes (same upgrade chain: ObsoleteTech, ObsoletesToBuilding, ReplacementBuildings) |
| Balloon Field (ordinary) | +1 happy, +1 city line of sight; obsolete at Flight | Pinball Arcade (same tech), London Eye / towers (iLineOfSight) |

Shared WW dressing follows Isaac Newton's College: iConquestProb 100, iHurryCostModifier 100, bTeamShare 1, bNukeImmune 1,
fVisibilityPriority 1, iAsset 10-12, one or two Flavors, great people points 2 (1 for the Great General).
The four iCost*Modifier ratings follow the core habit (size / count / materials / complexity), e.g. voyages and books are size 0.

## Things I checked in the DLL source (scratchpad dllsrc)

* `BonusCommercePercentChanges` and `TechCommerceChanges` are flat commerce in hundredths (200 = +2), not percentages.
* `PrereqInCityBuildings` needs the building ACTIVE (not replaced); obsolete prerequisites are waived. Where the natural
  prerequisite has a replacement chain I used `PrereqOrBuildings` with the successors (Printer's Workshop / Factory (Books), etc.).
* `FreeBuilding` is granted in every city that passes the location test only (coast, terrain, map category), regardless of
  the free building's own bonus or building requirements.
* `iGreatPeopleRateModifier`, `iTradeRoutes`, `iForeignTradeRouteModifier`, `YieldModifiers`, `CommerceModifiers` are local;
  `iGlobalHealth`, `iGlobalHappiness`, `GlobalCommerceModifiers`, `GlobalBuildingExtraCommerces`, `FreeBuilding` are player-wide.

## Not sure about / worth a second look

1. **Accademia del Cimento refers to another new building of this batch** (`BUILDING_HZ_WEATHER_GLASS_STATION`, in
   `GlobalBuildingExtraCommerces`). The station is defined first in the file so even a strictly sequential loader resolves it.
   If the station were ever dropped or renamed, remove that one `BuildingExtraCommerce` block.
2. **Weather theme of the Accademia.** The brief suggested "weather: food or naval". I expressed it as research drawn from the
   weather buildings of the whole empire (the historical Medici network of stations); the food sits on the Weather Glass
   Station itself. No direct food or naval effect on the wonder.
3. **Gutenberg's free Printer's Workshop** costs each city 1 health (the workshop's own penalty) and yields one Books
   resource per city. Same shape as Library of Nineveh / Tablet Maker, but stronger than a free Book Store would be.
4. **Turtle Ship Yards free promotion**: `PROMOTION_COASTAL_GUARD1` has a promotion prerequisite (Navigation I). The
   Erechtheum grants it the same way, and other core wonders grant promotions that have prerequisites on their own
   (Sentry, Shock), so I assume building-granted promotions skip that prerequisite; the unit source that would prove it
   is not in dllsrc. If they do not, ships built there simply miss the promotion and the XP still applies.
5. **Great General points** (`UNIT_GREAT_GENERAL`) on Turtle Ship Yards: three live wonders do this, but it is a rare pattern.
6. **Kew Gardens +3 local health** is above what any live World Wonder gives locally (they give 1, plus area or global health);
   ordinary gardens give 2 and the City Park 5, so I judged 3 acceptable for a wonder. Lower to 2 if it looks high.
7. **Weather Glass Station `ObsoletesToBuilding` Meteorology Lab** copies Weather Vanes exactly; like the Vanes it hands a
   coastal city a Meteorology Lab at Climate Models if it has none. Drop that one tag if that is unwanted.
8. `iLineOfSight` on Balloon Field: live tag (towers, London Eye) with the help text "Increases City Line-Of-Sight"; I could
   not see in the available source where the city sight range is consumed, so its in-game size is unverified.
9. `bWater` on the ordinary Weather Glass Station has no `iMinAreaSize` (as live ordinary coastal buildings), so a lake shore
   also qualifies. The coastal wonders use `iMinAreaSize` 10 as the core coastal wonders do.
10. Spelling in the texts is British (colour, metres, harbour); ASCII only, accents transliterated (Encyclopedie, Reveillon,
    Pilatre de Rozier, Potosi).
