ACCEPTED (after fixes, 2026-11-15 09:30) - fixes applied by the reviewer through `staging\CI\_work\gen_ci.py`

# Review of batch CI "the Inn" (round 8) - reviewer r8-rev-threads-1

After the changes: `gen_ci.py` -> 15 buildings (NW 2, REG 9, WW 4), 4 re-homes; `verify_ci.py` -> 0 problems;
`validate_r8.py staging\CI` -> ERRORS 0 WARNINGS 0; `names_r8.py --batch CI` -> 0 clashes. (`hz_validate.py` alone
reports 18 errors that are all round-8 Types it cannot know: the seven plan technologies and SPECIALIST_HZ_ATHLETE.)
Scratch tools and the peer tables: `content\r8\review\_work\r8-rev-threads-1\` (peers.py, tagmax.py, peers_CI.txt).

## Findings

1. FIX (applied) - plan sync. The final plan moved Public Baths (column 31 -> 28, arrow from Leisure) and Theme
   Parks (85 -> 83, Astronautics + Animation). Regenerated: Thermopolium 200 -> 176, Aquae Sulis 1200 -> 1056, Steel
   Roller Coaster at column 83. The checker then failed three neighbour rules; the Public Baths pedia now names
   Leisure ("the bath grew into one of the great pastimes of Leisure"), the Theme Parks pedia names Animation
   (Disneyland built around the studio's characters) and Astronautics (Tomorrowland's Moon rocket in the year of
   Disney's television films with Wernher von Braun, 1955) and no longer says the park "grew out of" Urban Culture.
2. FIX (applied) - capstone per-building bonus (round-7 review finding 1: no value 2 in `GlobalBuildingExtraCommerces`).
   `BUILDING_HZ_CAPSTONE_INN`: Railway Hotel +2 gold +1 culture -> +1 gold +1 culture (a city with all three buildings
   gets 4 instead of 5; live NWs of the era pay at most +3). Summary changed.
3. FIX (applied) - commerce percent on an ordinary building (round-7 finding 2; every live ordinary building of
   columns 60-80 gives at most +1 percent). `BUILDING_HZ_CONSERVATION_LABORATORY`: culture +10 -> +2 percent, flat
   culture 2 -> 4.
4. FIX (applied) - `BUILDING_HZ_SOCIETY_OF_DILETTANTI` +15 percent culture: no live National Wonder of columns 30-80
   gives more than 6 (Movie Studio, National TV-Station); now +5 percent (flat +3 kept).
5. FIX (applied) - continuous population gates on wonders that heal or cheer (round-7 finding 9;
   `CvCity::checkBuildings`, CvCity.cpp 20623-20634, switches a building off when the city falls below
   `iPrereqPopulation`). `BUILDING_HZ_AQUAE_SULIS` (health, area health) and `BUILDING_HZ_BLACKPOOL_TOWER` (happiness,
   area happiness) now use the one-time `ConstructCondition` Greater ATTRIBUTE_POPULATION 3 / 9 (new helper
   `pop_once`), the form round 7 adopted. NOTE: Fondaco dei Tedeschi (8) and the World's Columbian Exposition (12)
   keep `iPrereqPopulation` (trade and research; losing them does not shrink the city further).
6. FIX (applied) - re-homes. `BUILDING_HAMMAM` dropped: the Islamic bath (7th century on) is the heir of the thermae,
   not the subject of an Ancient technology, and the move would put it further before its history (it waits for an
   Aqueduct anyway). Columns in the `why` texts updated (Bath House 37 -> 28, Disneyland 70 -> 83). Dependants checked
   by grep over `Assets` (XML and Python): Disneyland - one event trigger, one event and the American culture
   building's production bonus name it (nothing stranded); UNESCO Heritage Site - only the Travel Agency's production
   bonus; Bath House - the Bathing Ritual obsoletes into it, Baths of Caracalla (Sanitation 39) needs it, trait/civic
   modifiers only. All four remain proposals for the round-8 re-home tool.
7. FIX (applied) - facts: "Marcus Agrippa completed ... in 25 BC" -> "began ... in 25 BC" (the baths were begun
   then); "Pompeii had been found in 1748" -> digging "begun at Pompeii in 1748" (the site was known from 1599);
   Ferris wheel "36 cars that each held 40 people" -> "36 cars of forty seats each" (each car took up to 60).
8. NOTE - quotations checked: Seneca Ep. 56 (Gummere), Chaucer GP 28-29, Johnson in Boswell 1776, Wordsworth's
   Kendal and Windermere sonnet, Austen's Sanditon ch. 2, the 1972 Convention preamble - all as I know the texts.
   Walt Disney's "Disneyland will never be completed..." is in Wikiquote's sourced section (The Quotable Walt Disney,
   2001, Disney archivist Dave Smith): kept. Fondaco facts (1228, fire 1505, rebuilt 1508, 56 rooms, the Fontegher,
   weapons handed over, Giorgione and Titian, until 1806) confirmed on Wikipedia.
9. NOTE - subjects near live content, accepted: the Funduq (urban merchants' inn, foreign routes, Merchant slot) next
   to round 7's Caravanserai (road inn, all routes); the Lido (open-air bathing place on a coast or river, Athletes)
   next to the live Public Pool (obsolete at Weather Control); Aquae Sulis beside the Great Bath of Mohenjo-daro and
   the Baths of Caracalla (three different places).
10. NOTE - engine: tradition block before `MapCategoryTypes`, no ObsoleteTech, `bNeverCapture`, all three capstone
    prerequisites never obsolete, counts 3/2/2 scale with map size; `bWater`+`bRiver` on the Lido = coast OR river
    (CvCity.cpp 18297-18304); every `PrereqOrBuildings` list holds the replacement chain (Market/Bazaar ->
    Supermarket/Mall -> Hypermarket; fun parks -> High-Tech Cultural Enrichment); Bread and Furniture trade long
    before their columns. Athlete slots on three buildings (YS table). Theme ownership (G13, G53, G58; inns, baths,
    hotels, resorts, fairs, amusement parks) matches guide 4.2 / 4.6.

The author's `notes_CI.md` still shows the old numbers (capstone +2, Conservation Laboratory 10 percent, Dilettanti
15 percent, the Hammam row); this file is the record of the changes.
