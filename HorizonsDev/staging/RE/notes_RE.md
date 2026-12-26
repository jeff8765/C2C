# Batch RE - the Feast (round 11 "Grandeur", thread of festivals and exhibitions)

Author `r11-re`, 2026-11-28. Generator `_work\gen_re.py` (one table; every XML / tsv / json file is written from it),
checker `_work\verify_re.py`, fact check `_work\factcheck_RE.md`. Run from `HZ`:

    python staging\RE\_work\gen_re.py        prints PROVISIONAL lines for technologies the plan does not hold yet
    python staging\RE\_work\verify_re.py     quotas, prices, values, happiness range, space caps, texts, sources
    python tools\validate_r11.py staging\RE  ERRORS: 0
    python tools\names_r11.py --batch RE     0 clashes

STATUS 2026-11-28: complete and PARTLY PROVISIONAL. validate_r11 ERRORS 0 (8 warnings: three draft-only
technologies, their four unchecked prices, and the accepted BH per-citizen exception); names 0 clashes; verify_re 0
problems.

## State of the technology plan (read this first)

`TECH_PLAN_R11.tsv` (05:23, no `.final` marker) holds round-11 rows for FOUR of the seven RE technologies: New Year
Festivals (ANCIENT, x 34, cost_col 31, OR Epic Poetry, required by Calendar), Civic Festivals (CLASSICAL, x 44,
cost_col 40, OR Weather Lore, required by Tournaments), Carnival Season (MEDIEVAL, x 57, cost_col 49, OR Tournaments,
AND Mystery Plays, required by Team Sports and Herring Fishery), Pleasure Gardens (RENAISSANCE, x 75, cost_col 60, OR
Public Museums, AND Landscape Gardens, required by Impressionism and Street Lighting). World Exhibitions, Mega-Events
and Station Festivals are draft-only: PROVISIONAL cost_col 67 / 79 / 115 (middle of the live Industrial / Atomic /
Transhuman technologies). No spare row of RE (Public Holidays, Crowd Dynamics) is placed. When the plan is complete,
re-run the generator: prices follow; no text names a neighbour technology of the plan (THREAD_NOTES 3; verify_re
refuses "leads to"), so no text needs rewriting.

## What I made (T = 7 technologies)

| Type | name | kind | technology | gates | effect | price now |
|---|---|---|---|---|---|---|
| BUILDING_HZ_AKITU_HOUSE | Akitu House | REG | New Year Festivals | - | +1 happiness, +2 culture, +2 tourism | 200 |
| BUILDING_HZ_AVENUE_OF_SPHINXES | Avenue of Sphinxes | WW | New Year Festivals | pop 5, river, Akitu House | +3 culture (doubles), +2 happiness, +1 happiness on the continent, Great Prophet 2 | 1200 |
| BUILDING_HZ_THEORIC_FUND | Theoric Fund | REG | Civic Festivals | - | +1 happiness, +2 culture, -1 gold, +2 tourism | 280 |
| BUILDING_HZ_MASK_MAKERS_GUILD | Mask Makers' Guild | REG | Carnival Season | - | +1 happiness, +2 gold, +1 culture, +2 crime, +2 tourism | 380 |
| BUILDING_HZ_ABBEY_OF_MISRULE | Abbey of Misrule | REG | Carnival Season | - | +1 happiness, +2 culture, -3 crime | 380 |
| BUILDING_HZ_CAPSTONE_FEAST | Compagnie della Calza | NW capstone | Carnival Season | 2 Akitu Houses, 2 Theoric Funds, 2 Mask Makers' Guilds | every Theoric Fund +1 happiness, every Akitu House +2 culture, every Mask Makers' Guild +1 gold; +3 culture, Great Artist 2, tourism 5, Tradition of the Feast | 760 |
| BUILDING_HZ_PLEASURE_GROUND | Pleasure Ground | REG | Pleasure Gardens | - | +1 happiness, +2 gold, +2 culture, +3 tourism | 580 |
| BUILDING_HZ_VAUXHALL_GARDENS | Vauxhall Gardens | WW | Pleasure Gardens | pop 8, river, Pleasure Ground | +4 culture (doubles), +1 happiness, every Pleasure Ground +1 happiness, Great Artist 2 | 3480 |
| BUILDING_HZ_EXHIBITION_HALL | Exhibition Hall | REG | World Exhibitions | - | +1 happiness, +3 gold, +1 research, +2 culture, +5 tourism, +3 education | 770 P |
| BUILDING_HZ_ROYAL_EXHIBITION_BUILDING | Royal Exhibition Building | WW | World Exhibitions | pop 10, Exhibition Hall | +5 culture (doubles), +2 happiness, every Exhibition Hall +1 happiness, Great Merchant 3 | 4620 P |
| BUILDING_HZ_ORGANISING_COMMITTEE | Organising Committee | REG | Mega-Events | - | +1 happiness, +4 gold, +3 culture, +8 tourism | 1280 P |
| BUILDING_HZ_TOWER_OF_THE_SUN | Tower of the Sun | WW | Mega-Events | pop 12, Organising Committee | +8 culture (doubles), +3 happiness, every Organising Committee +1 happiness, Great Artist 3 | 7680 P |
| BUILDING_HZ_HABITAT_FESTIVAL_HALL | Habitat Festival Hall | REG orbital | Station Festivals | more than 100 citizens (one-time) | happiness 2 percent of population, +5 gold, +20 culture | 5905 P |
| BUILDING_HZ_MIDWINTER_WARDROOM | Midwinter Wardroom | REG orbital | Station Festivals | - | +3 happiness, +5 gold, +10 culture | 5905 P |

P = provisional price. Counts: ordinary 9 (T + 2; 2 orbital, on the latest technology), World Wonders 4 (round(7 / 2),
one per technology), capstone 1 (Carnival Season, the 3rd of 7 - the thread's Medieval middle; its three prerequisite
buildings never obsolete), units 0. By era: Ancient 2, Classical 1, Medieval 3, Renaissance 2, Industrial 2, Atomic 2,
Transhuman 2. Technology effects: New Year Festivals `iHappiness:1`, World Exhibitions `iGlobalTradeModifier:5` (2 of
7); the rest none.

World Wonder values (wonder_rebalance `value()`; verify_re): Avenue of Sphinxes 16.9 (need 14.9), Vauxhall Gardens 26.7
(14.2), Royal Exhibition Building 43.3 (26.0), Tower of the Sun 64.8 (40.2); capstone 30.2 (need 25.0 = 1.5 x Medieval
median x investment 2,480; trimmed from 35.0 after the RP ruling, DECISIONS_R11 10). The three late wonders follow one pattern ("every <thread building> +1 happiness") - a
precedent: RD's Ospedale degli Innocenti (`BuildingHappinessChanges` on its own building).

### Happiness inside the live range of each era (the brief's condition)

Live ordinary Earth buildings with happiness have a median of +1 in every era Ancient-Atomic (scan of the installed
XML, `hz_refs_r11_installed.json` techs; maxima of +2 to +3 outside special cases). Every Earth building of RE gives +1.
Neighbours quoted (column = cost_col of the live technology), also kept in the generator's `neighbours` field:

- Akitu House (31): Rhapsodes' Hall +1 happiness +2 culture, Royal Hunting Park +1 / +2 culture, Fortune Teller +1.
- Theoric Fund (40): Ballroom +1 / +2 culture, Odeon +2 / +2 culture, Theatre (39) +2, Plaza (39) +1.
- Mask Makers' Guild, Abbey of Misrule (49): Playing Card Maker +1 / +2 gold +1 culture, Organ Hall +1 / +5 culture,
  Royal Tournament +2, Fraternity House (48) +1 / +3 culture.
- Pleasure Ground (60): Agricultural Show Ground (59) +1 / +1 gold +2 culture, Pinball Arcade (59) +1, Hotel (58) +3,
  Zoo (58) +1.
- Exhibition Hall (provisional 67): Dime Museum (64) +1 / +2 gold +1 culture, Display Windows (64) +1, Golf Course,
  Velodrome (67) +1, Water Raceway (67) +4.
- Organising Committee (provisional 79): Fairgrounds +1 / +2 gold, Visitor Centre +1 / +3 gold +3 culture, Tourist
  Trap +1, Motel +2, Vacation Resort +4.

World Wonders give +2 (+3 for the Atomic Tower of the Sun) plus the thread-building line - inside what live wonders of
those eras give (Theatre of Dionysus has 20 percent happiness per citizen).

### Space buildings and the round-9 caps (ROUND9_GUIDE 5, by hand; verify_re checks them)

Transhuman caps: commerce 60, happiness + health 5, one percent modifier of at most 3, no food.
- Habitat Festival Hall: `iHappinessPercentPerPopulation` 2 (= +6 at 300 citizens, +9 at 450) with NO flat
  happiness, commerce 25 of 60, no percent modifier; one-time gate population > 100. This is the brief's "per-citizen
  happiness only under round 9's stated exception": BH's form (2 percent per population; live precedent the
  Weathermakers' Pavilion, BH, which adds +2 flat on top) and the ruling for RY's Habitat Planning Office
  (DECISIONS_R11 10). validate_r11 warns R9-E9 and accepts it as that exception. ONE building only (verify_re).
- Midwinter Wardroom: happiness 3 of 5, commerce 15 of 60, no percent modifier, no food (the feast is described, the
  building gives none).
Neighbours (live space Transhuman, happiness median +2, max +5): Weathermakers' Pavilion +2 and 2 percent per citizen,
Earthsong Hall +3 / +30 culture, Ganymedean Magnetic Haven +3, Brightfield Biome +2. No tourism or other property on
the space buildings (property LEVEL buildings never reach space cities, PRIMER 8.2). The earlier space festival
content of round 9 (Festival of a Thousand Hulls, Swarm Rotation Fair, Shifting Pavilions - Stellar; Procession
Concourse - Nanotech) is not duplicated: those are fairs and processions of the Stellar swarm; RE's two are the
habitat's own calendar and feast room, two eras earlier.

### Units (none)

The brief allows 0-2 and calls none acceptable. Candidates considered: a Pageant Car or Procession Bearers (no honest
unit role: a festival float is not a soldier, missionary or worker; an outcome-mission Perform action would repeat
round 4's troupes, QP, and the AI never uses outcome missions), the Warden of the Fairs (Bazaar's subject: RB has a
"Fair Convoy" unit and Market Wardens), Event Stewards (crowd stewards of the Information era - their technology,
Crowd Dynamics, is a spare that is not placed, and a police clone would need upgrade-hiding and role checks against
the live police line). Better none than a forced one.

### Re-homes (`rehome_RE.tsv`)

| Type | from | to | verdict |
|---|---|---|---|
| BUILDING_THEATRE_OF_DIONYSUS (core WW) | Drama (39) | Civic Festivals (40) | rehome_check_r11: SAFE-LATER, d = +1, nothing stranded (PROVISIONAL plan) |
| BUILDING_FESTIVAL (core REG) | Democracy (35) | Civic Festivals (40) | rehome_check_r11: SAFE-LATER, d = +5, nothing stranded (PROVISIONAL) |
| BUILDING_CRYSTAL_PALACE (core WW) | Imperialism (68) | World Exhibitions | cannot be answered yet (no column); manual SAFE-EARLIER expected (draft window Railroad 63 - Alternating Current 68) |
| BUILDING_HZ_WORLDS_COLUMBIAN_EXPOSITION (pack WW, batch CI) | Package Tours (70) | World Exhibitions | manual SAFE-EARLIER expected (World Exhibitions precedes Package Tours) |

Rejected: Carnival (Trade 25 -> Carnival Season) - RISKY, 13 stranded unit-reward and enclosure buildings, and d far
above +9 for an ordinary building; Fireworks Shop -> Pleasure Gardens - d = +9.5 (above +9) and RP already proposes it
for Fire Lances; Field of the Cloth of Gold - court pageantry belongs to the Crown (DECISIONS_R11 4); Eiffel Tower,
Atomium, Space Needle - their present technologies are thematic too (the tower is a radio mast today).

## For other batches

- Stories (EA EB EC): "The Royal Fireworks" (Vauxhall rehearsal 1749, a crowd and a traffic jam on London Bridge -
  the crowd figure is disputed, word it so); "The Feast of the Pheasant" (Lille 1454, Burgundian vows); "Carnival
  King" (misrule: happiness now, crime after); "Midwinter Greetings" (an orbital city's calendar: greetings exchanged
  between habitats). Each a once-per-civilization story with one free choice.
- Projects (JB): "Host City Bid" - a once-per-era project (World Exhibition / Expo) in one city: culture and gold for
  some turns; "Year of Festivals".
- Civics (IB / ID): "Festival Calendar" in a Society-like category (happiness, culture; anarchy 0) - the scout's idea.
- Resources (WM): Venetian masks as a crafted good (Mask Makers' Guild could make it), Panathenaic oil.
- Promotions: none needed; NA's Tradition of the Feast (+1 move for entertainers) fits.
- Crowd Dynamics (spare): if the architect places it, it carries "Event Stewards" and a Stadium Safety Office (Taylor
  Report 1990) - talk to RY (the Street) first.

## Doubts

- Capstone on Carnival Season (Medieval), the thread's 3rd technology, not the 4th: it needs buildings from three
  earlier technologies and is the natural home of the Compagnie della Calza. If the reviewer wants the 4th (Pleasure
  Gardens), the prerequisites stay and only `tech` changes (value need rises with the Renaissance price).
- Theoric Fund at -1 gold is a deliberate small cost (the fund paid citizens); the AI may value it a little lower.
- Mask Makers' Guild adds crime (+2 per turn): the masks' anonymity is in its pedia; the reviewer may drop it.
- Avenue of Sphinxes needs a river (Luxor on the Nile) and stands at 16.9 against the Ancient need of 14.9 - the
  continent-wide happiness is most of its value.
- The quotes of Pleasure Gardens (Pepys) and Station Festivals (Scott) were read only in summaries of the Wikisource
  pages (the full pages did not load): marked VERIFY in `techs_RE.tsv` for the reviewer. If either cannot be confirmed,
  replace it with an honest epigraph (the Scott alternative: none needed - the Midwinter facts stand without the quote).

## Sources

Read 2026-11-28 through a page-fetch helper (three rounds; web search was not available). "memory" = not re-read
today, listed in `_work\factcheck_RE.md` for the reviewer.

Technologies
- New Year Festivals: en.wikipedia "Akitu" (Nisan, 12 days, the high priest's slap and the king's tears as a good omen);
  livius.org "ABC 7 (Nabonidus Chronicle)" (year 9 line quoted; the king at Tema; year 17 "as in normal times");
  en.wikipedia "Opet Festival" (Karnak to Luxor, Amun-Re, Mut and Khons, 11 days under Thutmose III, 24 then 27 days
  under Ramesses III, renewal of the ka). Nowruz at the spring equinox: memory (UNESCO list).
- Civic Festivals: en.wikipedia "Panathenaic Games" (from 566 BC, amphorae of olive oil); "Dionysia" (Thespis 534 BC,
  comedy from 487/486 BC, choregoi); "Theorica" (fund for festivals and theatre seats; Eubulus c. 350 BC; footnote:
  Pericles per Plutarch, Agyrrhius per Aristotle); quote: Thucydides 2.38, Crawley translation, Fordham Ancient
  History Sourcebook. Roman ludi: memory.
- Carnival Season: it.wikipedia "Carnevale di Venezia" (Doge Vitale Falier 1094, Senate edict 1296 making the day
  before Lent a holiday); en.wikipedia "Carnival of Venice" (Great Council: crime for masked people to throw scented
  eggs; mascherari statute 10 April 1436; outlawed 1797, revived 1979); en.wikipedia "Schembartlauf" (1449-1539, banned
  1539); Bruegel 1559: memory; quote: Goethe, Italienische Reise, "Das Roemische Karneval", German text at
  projekt-gutenberg.org (my translation).
- Pleasure Gardens: en.wikipedia "Vauxhall Gardens" (before 1660, Pepys, Tyers' lease from 1728, 1749 rehearsal with a
  reported 12,000, closed 1859); "Ranelagh Gardens" (1742); "Mozart family grand tour" (Ranelagh concert arranged for
  29 June 1764); Prater 1766 and Tivoli 1843: memory; quote: Pepys 28 May 1667 (VERIFY).
- World Exhibitions: en.wikipedia "Great Exhibition" (1 May - 15 October 1851, six million visits, Paxton, surplus to
  the South Kensington museums); "Bureau International des Expositions" (convention, Paris, 22 November 1928);
  "Royal Exhibition Building" (Melbourne 1880); French exhibition of 1798, the Paris years, Eiffel Tower as entrance,
  Ferris wheel 1893: memory; quote: en.wikiquote "Albert, Prince Consort" (Mansion House 1850).
- Mega-Events: en.wikipedia "1964 Summer Olympics" (first international telecast by satellite, Syncom 3 / Relay 1;
  Shinkansen 1 October 1964); "Expo 67" (54,991,806 visits, Man and His World from Saint-Exupery's 1939 book); "Expo
  '70" (64,218,770; theme "Progress and Harmony for Mankind" - the quote); "Kumbh Mela" (four sites, the drops of
  amrita from the churning of the ocean, UNESCO 2017).
- Station Festivals: en.wikipedia "Midwinter Day" (southern solstice; Discovery 1902 "mid-winter festival" in
  imitation of Christmas; Terra Nova and later expeditions with feasts, decorations, performances; the meal the
  centrepiece; greetings among overwintering crews); PubMed 34503622 (Kanas, Gushin, Yusupova 2021: Bechtel and
  Berning proposed the third-quarter phenomenon in 1991); en.wikipedia "Mars-500" (3 June 2010 - 4 November 2011,
  Moscow, 520 days); quote: Scott's journal, Midwinter 1911 (VERIFY).

Buildings
- Akitu House: en.wikipedia "Akitu" (procession to the Akitu house); Ishtar Gate and Processional Way with glazed
  lions: memory; Sennacherib's Akitu house at Ashur with its garden: memory (VERIFY).
- Avenue of Sphinxes: en.wikipedia "Avenue of Sphinxes" (2.7 km, completed under Nectanebo I 380-362 BC, 1,057
  statues: 807 sphinxes, 250 rams; reopened 25 November 2021); en.wikipedia "Opet Festival".
- Theoric Fund: en.wikipedia "Theorica" (as above); Demosthenes on the theoric money and the war with Philip: memory
  (the Olynthiacs, 349 BC).
- Mask Makers' Guild: en.wikipedia "Carnival of Venice" (statute 10 April 1436; 1797, 1979); the bauta: memory.
- Abbey of Misrule: memory (VERIFY): Abbaye des Conards of Rouen, Mere Folle of Dijon, charivari; Scottish act of 1555
  against the Abbot of Unreason; Natalie Zemon Davis, "The Reasons of Misrule: Youth Groups and Charivaris in
  Sixteenth-Century France", Past and Present 50 (1971). The page-fetch helper could not reach these details.
- Compagnie della Calza: en.wikipedia "Compagnie della Calza" (Venice, from the mid-fifteenth century, feasts, games,
  carnival performances and plays, distinctive hose with colours and embroidered device); company names (Accesi,
  Sempiterni, Immortali) and Palladio's wooden theatre of 1565 for the Accesi: memory (VERIFY).
- Pleasure Ground: Marylebone and Cuper's Gardens: memory; Mosse's Dublin gardens: as RD's Rotunda Hospital (RD notes).
- Vauxhall Gardens: en.wikipedia "Vauxhall Gardens" (as above); Hayman's supper-box paintings, Roubiliac's Handel
  (1738), the lamps lit at once: memory.
- Exhibition Hall: general architectural history (no single claim beyond the Crystal Palace, above).
- Royal Exhibition Building: en.wikipedia "Royal Exhibition Building" (Joseph Reed, David Mitchell, 1879-80, opened 1
  October 1880, 1888 Centennial Exhibition, first Parliament 9 May 1901, World Heritage 2004, first Australian
  building so listed); dome after Florence cathedral: memory.
- Organising Committee: Expo 67 islands and the Montreal metro (1966), Tokyo's expressways: memory; Shinkansen as above.
- Tower of the Sun: en.wikipedia "Tower of the Sun" (Taro Okamoto, about 70 m, Golden Mask / Face of the Sun / Black
  Sun, lost Underground Sun, interior reopened March 2018); the Big Roof and the tree of life inside: memory.
- Habitat Festival Hall, Midwinter Wardroom: extrapolations from en.wikipedia "Midwinter Day" and the third-quarter
  literature above; said so in their texts.

## Review (r11-rev-t4, 2026-11-28, final plan)

See `_work\review_RE.md`: capstone trimmed to the own-cost capstone rule with bForceNoPrereqScaling; Vauxhall trimmed to 1.50 x; four re-homes accepted; Pepys, Scott and Albert verified; Misrule and Calza details rewritten where no page confirmed them.
