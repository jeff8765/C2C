# Batch CI - "the Inn" (round 8 "Crescendo"): notes

Author `r8-ci`, 2026-11-15. Thread: hospitality and travel for pleasure (ROUND8_GUIDE 2, 4; themes G13 eating out,
G53 world's fairs, G58 hill stations). Everything is written by `_work\gen_ci.py` (one table); `_work\verify_ci.py`
checks the batch rules. Pattern: round 7's TK.

## Status

* `python content\r8\tools_wip\validate_r8.py staging\CI` -> `ERRORS: 0   WARNINGS: 0`
* `python staging\CI\_work\verify_ci.py` -> `verify_ci: 15 buildings (NW 2, REG 9, WW 4), 7 technologies, Athlete
  slots AQUAE_SULIS=1, BLACKPOOL_TOWER=1, LIDO=2, 0 problems`
* `python content\r8\research\coordinator\names_r8.py --batch CI --mine CI` -> `batch CI: 0 clash(es)`
* NOT run: `tools\rehome_check.py` - it does not know round-8 technologies ("TECH_HZ_PUBLIC_BATHS is not a
  technology of the game or of the round-7 plan / VERDICT: cannot be answered"; reported to `main` 2026-11-15). The
  five re-homes are judged by hand (below); rerun `python tools\rehome_check.py --table staging\CI\rehome_CI.tsv` once
  the tool knows TECH_PLAN_R8.tsv.

## What I made

Quotas for T = 7: ordinary round(1.3 T) = 9 (one or more per technology), World Wonders round(0.6 T) = 4, National
Wonders = capstone + one institution (Society of Dilettanti), units 0 (no technology of the thread plainly brings a
unit the mod lacks; the mod has UNIT_GUIDE, cruise ships, caravans).

| name | class | technology | effect |
|---|---|---|---|
| Thermopolium | ordinary | Public Baths | +1 food, +1 gold, +1 happy with Bread; needs a Market / Bazaar (or Supermarket, Mall, Hypermarket) |
| Aquae Sulis | World Wonder | Public Baths | +3 health, +1 health on the continent, +2 culture (doubles), 1 Athlete slot, Great Doctor 2, tourism 4; pop 4, Hypocausts |
| Funduq | ordinary | Merchant Inns | +10 percent foreign trade routes, +1 gold, 1 Merchant slot, crime -2, tourism 1; Warehouse or Modern Warehouse |
| Fondaco dei Tedeschi | World Wonder | Merchant Inns | +2 trade routes, +25 percent foreign trade routes, +3 gold, +2 culture, Great Merchant 2, tourism 3; coastal, pop 8, Funduq |
| Souvenir Workshop | ordinary | Grand Tour | +2 gold, +1 culture, 1 Artist slot, tourism 2; Hostel, Hotel or Funduq |
| Society of Dilettanti | National Wonder | Grand Tour | +3 culture, +15 percent culture, Great Artist 2, tourism 2, education 5; Souvenir Workshop |
| Railway Hotel | ordinary | Package Tours | +4 gold, +1 happy, +10 percent trade routes, tourism 2; Railroad Station, Furniture |
| Hill Station | ordinary | Package Tours | +2 health, +1 happy, +1 culture, disease -5, tourism 2; hills near the city (PrereqOrTerrain TERRAIN_HILL) |
| World's Columbian Exposition | World Wonder | Package Tours | +6 research, +8 culture (doubles), +25 percent great-people rate, Great Engineer 3, tourism 8; pop 12, Railroad Station |
| Lausanne Hotel School (`BUILDING_HZ_CAPSTONE_INN`) | National Wonder, capstone | Package Tours | every Thermopolium +1 gold, Funduq +1 gold, Railway Hotel +2 gold +1 culture; +3 culture, education 10, tourism 3, Great Merchant 1; Tradition of the Inn; needs 3 Thermopolia, 2 Funduqs, 2 Railway Hotels |
| Pleasure Pier | ordinary | Seaside Resorts | +2 happy, +3 gold, tourism 2; coastal |
| Lido | ordinary | Seaside Resorts | +1 health, +1 happy, 2 Athlete slots, tourism 1; coast or river (bWater + bRiver) |
| Blackpool Tower | World Wonder | Seaside Resorts | +4 happy, +1 happy on the continent, +6 gold, +4 culture, 1 Athlete slot, Great Artist 2, tourism 8; coastal, pop 10, Pleasure Pier |
| Steel Roller Coaster | ordinary | Theme Parks | +4 happy, +3 gold, +2 culture, tourism 2; power, Amusement Park / Water Park / Fairgrounds / High-Tech Cultural Enrichment |
| Conservation Laboratory | ordinary | World Heritage | +2 research, +2 culture, +10 percent culture, 1 Scientist slot, tourism 1; Museum |

Costs: the cost table at the plan's cost_col (31, 45, 53, 70, 70, 85, 85) x1 / x2 / x6: ordinary 200 to 1685,
National Wonders 880 and 1740, World Wonders 1200 to 5220. Technology effects (at most a third): Public Baths `iHealth:1`,
Merchant Inns `iGlobalForeignTradeModifier:5`.

Hooks: capstone carries `PROMOTION_HZ_TRADITION_INN` behind `USE_TRADITION`, placed immediately before
`MapCategoryTypes`; it never obsoletes, has no replacement, `bNeverCapture 1`; all three required buildings never
obsolete. Athlete slots (`SPECIALIST_HZ_ATHLETE`) on Lido (2), Aquae Sulis (1), Blackpool Tower (1): the bath's
exercise yards, the swimming pool, the tower circus. No Preparedness (not my thread).

### Tourism (`PROPERTY_TOURISM`)

Read in `Assets\XML\GameInfo\CIV4PropertyInfos.xml`: `bSourceDrain 1`, a city-level decay of 3 percent a turn, so a
steady source S settles at about 33 x S. Ten level buildings (`SpecialBuildings_CIV4BuildingInfos.xml`,
`BUILDING_TOURISM_LEVEL_1..10`, thresholds 10 / 25 / 50 / 100 / 250 / 500 / 750 / 1000 / 1500 / 3000, each gated on
an era's Lifestyle technology) all stay active once reached: each gives +10 gold and +10 culture (level 10: +20 / +20)
and happiness, but also crime, disease and air and water pollution (+2 to +6 each). Live feeders: ordinary buildings
give 1 to 10 (Peer to Peer Rentals 1, the Wonders of Nature 3, the pack's Visitor Centre 6), Great Wonders mostly 4 to
8 (Disneyland 15, Yellowstone 12). I kept ordinary buildings at 1-2 and wonders at 2-8 because the levels are strong;
a city with every Inn building and both seaside wonders gets about 20 a turn (level 6 at equilibrium).

## Technologies: quotations and their sources (techs_CI.tsv holds the same)

| technology | quotation | source |
|---|---|---|
| Public Baths | "Imagine what a variety of noises reverberates about my ears! I have lodgings right over a bathing establishment." - Seneca | Seneca, Epistulae Morales 56.1, trans. R. M. Gummere (Loeb), Wikisource "Moral letters to Lucilius/Letter 56" - two consecutive sentences, fetched |
| Merchant Inns | "The chambres and the stables weren wyde, and wel we weren esed atte beste." - Geoffrey Chaucer | General Prologue 28-29 (the Tabard in Southwark). Wording from the Riverside text as I know it; the Sheffield Hallam excerpt page confirmed the passage (rooms and stables spacious, comfortably housed) but quoted only lines 19-20 verbatim - CHECK the spelling against a printed text if a reviewer wants certainty |
| Grand Tour | "A man who has not been in Italy, is always conscious of an inferiority, from his not having seen what it is expected a man should see." - Samuel Johnson | Boswell, Life of Johnson, 1776 (Gutenberg 9180, Hill's ed. vol. 3); first half confirmed verbatim (Sententiae Antiquae), second half by a search summary; the exact day (11 April 1776 in my memory) UNVERIFIED and not used in the text |
| Package Tours | "Is then no nook of English ground secure from rash assault?" - William Wordsworth | sonnet "On the Projected Kendal and Windermere Railway", Rydal Mount, 12 October 1844 (Wikisource, fetched; the line break after "secure" is joined) |
| Seaside Resorts | "Sea air and sea bathing together were nearly infallible, one or the other of them being a match for every disorder of the stomach, the lungs or the blood." - Jane Austen | Sanditon (1817), ch. 2 (americanliterature.com text, fetched; manuscript has ampersands and capitals, "nearly almost infallible" in one manuscript reading) |
| Theme Parks | "Disneyland will never be completed. It will continue to grow as long as there is imagination left in the world." - Walt Disney | as quoted in Wikipedia "Theme park"; widely attributed to Walt Disney - a reviewer may prefer an epigraph from a primary document if the attribution is doubted |
| World Heritage | "Deterioration or disappearance of any item of the cultural or natural heritage constitutes a harmful impoverishment of the heritage of all the nations of the world." - World Heritage Convention | preamble of the Convention (Paris, 16 November 1972); exact wording found on the Union of International Associations encyclopedia; the UNESCO page itself refused the fetch (403) |

## Sources of the facts (all fetched 2026-11-15 unless marked)

* Tech pedias: the plan's notes; Wikipedia "Thermae" (Caracalla 216, 25 ha, rooms, hypocausts, Pompeii admission),
  "Baths of Agrippa" (25 BC, first great thermae, left to the citizens), Martial 14.163 (thelatinlibrary.com: "Redde
  pilam: sonat aes thermarum. Ludere pergis?"); "Funduq"/caravanserai (etymology, waqf, fondaco / alhondiga / fonda,
  al-Najjarin, Corral del Carbon); "Fondaco dei Tedeschi"; "Grand Tour" (Lassels 1670, bear-leader, cicerone,
  itinerary, 1840s railways); "Herculaneum" (1738, Pompeii 1748); "Thomas Cook" (485 passengers, shilling, 165,000 in
  1851, 1855, 1860s destinations, coupons 1868, circular notes 1874, Fleet Street 1865); "Seaside resort"
  (Scarborough 1720s, bathing machines by 1735, Blackpool branch line 1840s, wakes weeks, North Pier 1863);
  "Richard Russell (doctor)" (1750 / 1752, Brighton, the Prince of Wales); "Theme park", "Luna Park, Coney Island
  (1903)", "Efteling", "Matterhorn Bobsleds"; "World Heritage Site" and "Abu Simbel" (1954, 1959, 1960, 1,036 blocks,
  65 m, 50 countries, 16 November 1972, Galapagos, 1,273 sites).
* Buildings: Wikipedia "Thermopolium" (2020 Pompeii counter, eight dolia, the dog fresco and skeleton); "Roman Baths
  (Bath)" (46 C, 1,170,000 litres a day, temple AD 60-70, Mendip lead, 130 tablets 1979/80, Grand Pump Room
  1789-1799, over a million visitors); "Society of Dilettanti" (c. 1734, Walpole 1743, 1775 fund, Chandler / Pars /
  Revett, Ionian Antiquities, opera, Royal Academy, Reynolds, 60 members, British Schools); "Micromosaic" (Vatican
  studio 1576, Grand Tour snuffboxes and jewellery, peak mid-19th century); "Midland Grand Hotel"; "Hill station",
  "Shimla" (1819, 1822, 1864), "Mountain railways of India" (1881, 1903, UNESCO 1999 / 2008); "Pleasure pier" (Ryde
  1814, 22 in the 1860s, over 100 by 1914, Southend 2.1 km rebuilt 1889, 55 survive); "Lido (swimming pool)"
  (Serpentine 1930, Lansbury); "Blackpool Tower" (14 May 1894, 158 m, Maxwell and Tuke, Heenan and Froude, circus,
  Matcham 1899 / 1900, Grade I); "World's Columbian Exposition"; Rathgen: CAMEO / JAIC 1987 (Gilberg) via search
  (1 April 1888, forty years, handbook 1898, British Museum 1919); EHL: the school's history page and 2018 press
  release via search (1893, Tschumi, Hotel d'Angleterre, 15 October 1893, 27 students).
* From memory, not re-fetched (common knowledge, flagged for the reviewer): the four Hanseatic kontors (London,
  Bruges, Bergen, Novgorod); Giorgione AND Titian both painting the Fondaco (Wikipedia says "Giorgione or Titian");
  the Bath curse tablets mostly concerning theft; the Ferris wheel standing on the Midway; Canadian Pacific mountain
  hotels; the 1930s lido boom; plaster gem casts and statue copies as Grand Tour souvenirs; Murray's and Baedeker's
  guidebooks; Disneyland's "lands"; great-people life dates of Baedeker, Ritz, Escoffier, Birch, Ferris, Burnham,
  Pieck.

## Re-homes (rehome_CI.tsv) - judged by hand

The tool could not answer (it only knows round-7 technologies). Columns from `content\r7\cost_columns.tsv`; dependants
read with Grep over `Assets` (XML and Python).

| Type | from -> to | verdict (by hand) |
|---|---|---|
| BUILDING_BATH_HOUSE | Canal Systems (37) -> Public Baths (31) | SAFE-EARLIER: its Aqueduct (Canal Systems) keeps it at 37 in practice; the Baths of Caracalla (HC, Sanitation 39) need it and still come later; traits / civics only modify it; not in the Python |
| BUILDING_HAMMAM (World Wonder) | Canal Systems (37) -> Public Baths (31) | SAFE-EARLIER: still waits for an Aqueduct; nothing requires it |
| BUILDING_TRAVEL_AGENCY (National Wonder) | Tourism (79) -> Package Tours (70) | SAFE-EARLIER: Modern Offices (Civil Engineering 68) still earlier; ObsoleteTech Space Tourism stays later |
| BUILDING_DISNEYLAND (World Wonder) | Animation (70) -> Theme Parks (85) | SAFE-LATER: nothing requires it; one live event trigger (National Sports League champion) lists it and waits longer; AND tech Civil Engineering unchanged |
| BUILDING_UNESCO_HERITAGE_SITE | Globalization (77) -> World Heritage (85) | SAFE-LATER: nothing requires it; ObsoleteTech Cultural Evolution stays later |

Also worth deciding (not in the table: the tool has no project kind, and it is the pack's own round-1 content): the
pack's `PROJECT_HZ_NUBIAN_MONUMENTS_CAMPAIGN` (batch PJ, on Tourism, 79) is the founding act of World Heritage (85);
moving it would be LATER. Coordinator 2026-11-15: NO, the project stays where it is. Considered and left alone: the Amusement Park (Psychology) is the forerunner, not the theme
park; the Hotel (Economics) is not the subject of any one Inn technology.

## Decisions and doubts

* Grand Tour wonder: Herculaneum / Pompeii are archaeology (CT's list in guide 4.6), the Caffe Greco a coffeehouse
  (round 7's TH); so the Grand Tour gets an institution (Society of Dilettanti, NW) and a craft (Souvenir Workshop).
* G53 world's fairs: the Crystal Palace (Great Exhibition) and the Eiffel Tower are live, so the fair is Chicago 1893.
* Seaside Resorts gets two ordinary buildings and a wonder, Package Tours two ordinary buildings, a wonder and the
  capstone; Theme Parks and World Heritage get one ordinary building each because their famous things (Disneyland,
  the UNESCO site, the Nubian campaign) already exist and are proposed as re-homes.
* Capstone name: the coordinator decided (2026-11-15) on "Lausanne Hotel School" (the school's own name, EHL, belongs to
  a living private institution); the pedia still tells its history under its historical name.
* The capstone's PrereqAmountBuildings counts scale with map size (no bForceNoPrereqScaling, as TK).
* Hill Station: the gate is hills in the city's vicinity (PrereqOrTerrain; TERRAIN_HILL is special-cased to isHills,
  memory "c2c-xml-validation-gotchas"); no latitude limit.
* The player's Transhuman game: every gate names the late successors (markets -> hypermarkets, fun parks -> High-Tech
  Cultural Enrichment, Warehouse -> Modern Warehouse), so the whole thread is buildable there.

## Open

* rehome_check.py verdicts (tool update needed). Coordinator 2026-11-15: the five re-homes stay PROPOSALS until the
  round-8 re-home tool confirms them.
* Art: 28 rows in art_CI.tsv (7 technology icons, 15 building icons, 6 splashes).
