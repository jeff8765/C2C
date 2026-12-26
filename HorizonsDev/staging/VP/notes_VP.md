# Batch VP - the civic category "Purpose" (round 8 "Crescendo") - notes

Author: agent r8-vp, 2026-11-14/15. Brief: `content\r8\AUTHOR_BRIEF_R8.md` (family Civics), guide section 10, plan rows
VP of `content\r8\CIVICS_PLAN_R8.tsv` (names, Types, eras, technologies, ideas used as given).

## 1. Files

| file | what |
|---|---|
| `Modules\Horizons\Horizons_VP_CIV4CivicOptionInfos.xml` | the option `CIVICOPTION_HZ_PURPOSE` (Type + Description, nothing else - template of ENGINE_FACTS_R7_CIVIC 6 / batch TV) |
| `Modules\Horizons\Horizons_VP_CIV4CivicInfos.xml` | 14 civics, the default Endurance first |
| `XML\GameText\Modules\Horizons\Horizons_VP_CIV4GameText.xml` | 44 keys: option name "Purpose", column title `TXT_KEY_CIVICOPTION_ABBR_HZ_PURPOSE` "Purp.", name / pedia / strategy of each civic |
| `art_VP.tsv` | 14 `icon` rows `hz_civic_<name>` (button path `Art/Interface/Buttons/Horizons/hz_civic_<name>.dds`, as round 7) |
| `_work\gen_vp.py` | the generator - ONE table; everything above is written from it |
| `_work\verify_vp.py` | my checker (rules below) + the AI-rating estimate; `_work\verify_out.txt` = its last run |
| `_work\live_types.py` | copy of round 7's `staging\TI\_work\live_types.py` (reads the live Types from Assets, read-only) |
| `_work\table_VP.txt`, `_work\census.txt` | short table of the civics; `civic_census.py` dump of the live civics |

## 2. What I made

| civic | era | technology | road | upkeep / anarchy | effect lines (percent unless said) |
|---|---|---|---|---|---|
| Endurance (default) | Prehistoric | none | - | none / 0 | none at all |
| Ancestral Glory | Ancient | Ancestor Worship | - | LOW / 1 | culture +4, research -3, war weariness -15 |
| Eternal City | Classical | Construction | - | LOW / 1 | capital production +5, capital culture +5, great people +10, distance maintenance +15 |
| Holy Mission | Medieval | Theology | - | LOW / 1 | missionaries (unit combat) +20 production, +1 happy with the state religion, great people +10 in state-religion cities, gold -2, research -3 |
| Mercantile Ambition | Renaissance | Stock Brokering | - | LOW / 1 | +1 trade route, gold +5, military production -10, attitude -1 between two holders |
| Manifest Destiny | Industrial | Railroad | - | LOW / 1 | Settler / Colonist / Pioneer +20 production, city-count maintenance -15, distance maintenance -10, -1 happy |
| Workshop of the World | Industrial | Machine Tools | - | LOW / 1 | production +4, foreign trade routes +20, -1 health, air pollution +4 a turn in every city |
| Great-Power Rivalry | Atomic | Rocketry | - | LOW / 1 | research +6, espionage +3, gold -3, military production +10, attitude -1 between two holders |
| The High Frontier | Information | Commercial Spaceflight | - | LOW / 1 | six space settlers (cislunar, lunar, planetary, Martian, Venus, deep space) +20 production, maintenance -15 off the home landmass, +10 on it |
| Harvest of the Sun | Transhuman | Megastructure Engineering | Swarm | LOW / 2 | production +5; Swarm Collector, Swarm Relay, McKendree Cylinder, Solar Dyson Sphere, Solar Matrioshka Brain, Dyson Swarm Coordinator +20 production; gold -5, culture -10 |
| Beyond the Cradle | Transhuman | Beamed Propulsion (r7) | Voyage | LOW / 2 | Worldship Yard, Starshade Flotilla, Sailbeam Array, Solar Gravitational Lens Telescope +20; the six worldships +20; research +8, gold -10 |
| Biophilia | Transhuman | Gaia Ecology | Garden | LOW / 2 | +2 health, food to grow -10, workers +25, Terraformed Mars / Venus / Luna, Biosphere Restoration Agency, Rewilderness +20; production -5 |
| League of Peace | Stellar | Interplanetary Federalism (r8 plan, thread CD) | Concord | LOW / 2 | +1 trade route, gold +5, culture +5, attitude +1 between two holders, war weariness +50, military production -10 |
| Keepers of Memory | Stellar | Cultural Evolution | Chronicle | LOW / 2 | culture +10, great people +10; 10,000 Year Clock, Encyclopedia Galactica, Total History Archive, Museum of Humanity, Universal Library +20; city-count maintenance +15 |

Flavours (AI personality): Ancestral Glory culture 3 religion 2; Eternal City culture 4 production 2; Holy Mission
religion 5; Mercantile Ambition gold 5; Manifest Destiny growth 4 military 2; Workshop production 5; Great-Power
military 3 science 3; High Frontier growth 3 science 2; Harvest production 4 science 2; Beyond the Cradle science 3
growth 2; Biophilia growth 4 culture 1; League gold 3 culture 2; Keepers culture 5. `iAIWeight`: none.

### 2.1 How each destiny civic helps its road (guide section 5.2), with LIVE things only

No round-8 Type is named anywhere (the destiny batches are written now); the checker fails on any Type that is not in
Assets today.
* **Swarm - Harvest of the Sun**: the live Dyson Swarm Coordinator needs the Solar Dyson Sphere in its city, a Solar
  Matrioshka Brain and five McKendree Cylinders (ENGINE_FACTS_R8_ENDGAME 1a); all of these, the Coordinator itself and
  the two per-colony swarm buildings (Collector 15,000, Relay 25,000 hammers) are built 20 percent faster, on top of
  +5 production everywhere. Space buildings have `iHurryCostModifier 10000`, so production is the only lever.
* **Voyage - Beyond the Cradle**: station 3 needs four Departure Halls = four departed worldships; the six round-6
  worldships (16,000-66,000 hammers) and their Worldship Yard are 20 percent faster, as are the Sailbeam Array and two
  observatory wonders of the outbound road (Starshade Flotilla, Solar Gravitational Lens Telescope). DV's six
  seedships cannot be named yet - if the coordinator wants them in the list, add them after DV is accepted.
* **Garden - Biophilia**: station 4 = three of the sixteen "Terraformed" World Wonders - Mars, Venus and Luna (the
  three of the inner system) are 20 percent faster; station 3 = green Martian plots, made by worker builds -
  workers +25; two live restoration buildings (Biosphere Restoration Agency, Rewilderness) for station 2's kind.
* **Concord - League of Peace**: the First Speaker is elected with the votes of AIs who like the candidate - two
  holders of the League like each other one point more (`iAttitudeShareMod`); trade and gold for the treasury of a
  peaceful power; war is expensive (war weariness +50), which fits Open Skies (station 4: at war with nobody). The
  Envoy specialist is round 8's (YS) and the guide (3.3) reserves it for buildings, so the civic does not name it.
* **Chronicle - Keepers of Memory**: the victory asks for three cities of legendary culture (culture +10); the five
  live memory buildings beside which DK builds (the 10,000 Year Clock and the Encyclopedia Galactica, as guide 5.6
  says, plus the Total History Archive, the Museum of Humanity and the Universal Library) are 20 percent faster;
  great people +10 for the wonders the third marker counts.

### 2.2 Choices I made and why

* **Upkeep LOW on all thirteen.** Purpose is the one category whose default is free, so the AI sets a civic's upkeep
  against nothing (`AI_civicValue` deducts 80 percent of it, `CvPlayerAI.cpp:13159`; upkeep formula
  `CvPlayer.cpp:14375-14414`). With HIGH upkeep my estimate (below) put every Industrial-to-Stellar civic 70 to 360
  points under Endurance - the AI would never leave the default. At the user's scale LOW is about 690 gold a turn
  (ENGINE_FACTS_R7_CIVIC 3), nothing to a 1.3-billion treasury. The price of each civic lies in its trade-off lines.
* **Anarchy**: 1 for the nine era civics, 2 for the five destinies (the planner's suggestion; round 7's new
  categories used 1, and 2 for Justice's two Nanotech civics). No live value exists to inherit. With 161 cities the
  per-city share of the anarchy formula (8-14 turns) dwarfs the weight anyway (`CvPlayer.cpp:9039-9098`).
* **No `iAIWeight`**: no civic's point is a property; Workshop's air pollution is a cost the AI cannot see (it makes
  the civic look a little better to the AI than it is - acceptable).
* **Early civics kept modest** (round 7's lesson F5: Palace Economy was taken in the Industrial era). I took the
  flat happiness out of Ancestral Glory (one happy face is worth about 8-11 per city to the AI where cities are at
  their cap, `CvPlayerAI.cpp:13069-13081, 14400-14440` - it would have kept every AI in Ancestral Glory for ever) and
  gave it Polybius' endurance instead: war weariness -15.
* **Ranges**: every value inside the validator's sane ranges (production lists 20, capital lines 5, late commerce
  10) - 0 warnings.
* `iStateReligionUnitProductionModifier` / `...BuildingProductionModifier` were NOT used for Holy Mission: in C2C they
  apply to EVERY unit / building of a city that has the state religion (`CvCity.cpp:3919-3923, 3953-3959`), not to
  religious ones. Missionaries get a unit-combat line (`UNITCOMBAT_MISSIONARY`, a live use exists in the Ancient era).
* The state-religion great-people line raises the rate in cities that HAVE the state religion
  (`CvCity.cpp:7187-7195`); the strategy text says so.
* Negative `iOtherAreaMaintenanceModifier` (High Frontier) has no live use (live 1..20). The arithmetic is safe:
  area modifier + city modifiers go through `getModifiedIntValue`, which divides for negative sums
  (`CvGameCoreDLL.cpp:685-696`, `CvCity.cpp:7611-7620`, `CvArea.cpp:821-828`); the home area is the capital's area
  (`CvPlayer.cpp:11499-11503`). UNVERIFIED in the game.
* Manifest Destiny keeps its name; its pedia says plainly what it cost: the Removal Act, the Cherokee dead, broken
  treaties and reservations, the Circassian expulsion, "the peoples displaced lost their land, their lives and much of
  their way of life". The checker fails if those words go missing.

### 2.3 AI rating - estimate, not a game run (`verify_vp.py`)

My arithmetic on the terms of `AI_civicValue` for made-up empires of the civic's era (round 7's model: cities,
average size); commerce weights guessed (gold, research 1; culture 0.5; espionage 0.2); happiness / health counted only
in the "at cap" column. Endurance = 6 per city. "flavour" = what a leader with flavour 5 adds.

| civic | era (cities) | delta, cities in surplus | delta, cities at cap | flat part | flavour |
|---|---|---|---|---|---|
| Ancestral Glory | Ancient (6) | -2 | -2 | 0 | +15 |
| Eternal City | Classical (8) | -2 | -2 | 3 | +20 |
| Holy Mission | Medieval (10) | -9 | +31 | 13 | +25 |
| Mercantile Ambition | Renaissance (12) | +5 | +5 | -4 | +25 |
| Manifest Destiny | Industrial (15) | +46 | -74 | 24 | +20 |
| Workshop of the World | Industrial (15) | +44 | -16 | 0 | +25 |
| Great-Power Rivalry | Atomic (18) | +28 | +28 | -4 | +15 |
| The High Frontier | Information (20) | +14 | +14 | 48 | +15 |
| Harvest of the Sun | Transhuman (24) | +28 | +28 | 48 | +20 |
| Beyond the Cradle | Transhuman (24) | +4 | +4 | 80 | +15 |
| Biophilia | Transhuman (24) | -80 | +112 | 40 | +20 |
| League of Peace | Stellar (26) | -37 | -37 | 3 | +15 |
| Keepers of Memory | Stellar (26) | -12 | -12 | 40 | +25 |

Reading: every civic is within reach of the free default, and the leader's flavours decide - cultural leaders take
Ancestral Glory / Eternal City / Keepers, religious ones Holy Mission, peaceful ones the League (its military term is
halved for a peaceful leader: `iWarmongerPercent`, `CvPlayerAI.cpp:13194, 13225`), builders Harvest. Manifest Destiny
and Biophilia swing with happiness / health: an AI with unhappy cities will not choose the frontier; one with
unhealthy cities wants Biophilia. Two traps known from round 7 remain: production-list lines are worth 0.4 per point
whether or not anything is built (`CvPlayerAI.cpp:13545-13552, 13569-13573`) - hence Beyond the Cradle's flat 80 for
worldships no AI ever builds (notes_AX) - and an Industrial civic with +4 production stays attractive later. The
bench must measure (section 5).

## 3. Screens: does a THIRD new category need another patch? - No.

Read in the live Python (round 7's patches by batch TX, `staging\TX\notes_TX_python.md` part 2):
* **Foreign Advisor, Info tab** (`Screens\Advisors\CvForeignAdvisor.py:946-955` -> `Contrib\HzTapestry.py:608-633`
  `civicColumns`): loops over EVERY category beyond the fifteen it names (`range(KNOWN_CIVIC_OPTIONS,
  iCivicOptions)`), adds a column title from `TXT_KEY_CIVICOPTION_ABBR_<Type without CIVICOPTION_>` and widens the
  row by `dx` each. A third category gets its title from `TXT_KEY_CIVICOPTION_ABBR_HZ_PURPOSE` ("Purp.", in this
  batch) with no code change. Cosmetic consequence only: the row is `23*dx + 32` = 1,688 / 1,504 / 1,320 pixels for the
  three icon sizes against a scroll panel of `xRes - 14` (`CvForeignAdvisor.py:95-103, 890-896, 911`): it now runs past
  the panel on a screen 1,440 wide (by 78 px; round 7: 14 px) and 1,280 wide (by 54 px); fine at 1,366, 1,600, 1,680,
  1,920 (the scroll panel may simply scroll; not seen in the game).
* **Civics screen**: `CvCivicsScreen.py:13` binds `CivicData` to `HzTapestry.CivicDisplay`, whose sort
  (`HzTapestry.py:551-604`) runs over every category list - generic. Purpose shows as the last (18th) category; its
  civics in tech order (Interplanetary Federalism sorts by its grid column once it exists).
* **DynamicCivNames** (`Contrib\DynamicCivNames.py:117-122`): stops at `len(prevCivics)` - generic.
* Everything else on the screens is generic by the facts file (ENGINE_FACTS_R7_CIVIC 5). Nothing for the tools
  engineer to write; I wrote nothing outside `staging\VP`.

## 4. Checks

* `python HZ\tools\hz_validate.py HZ\staging\VP`: **ERRORS 31, WARNINGS 0.** Every error is the tool not knowing round
  8, plus one false positive:
  * 28 x "civics belong to batches TV and TI only" / "not in CIVICS_PLAN_R7.tsv" (14 civics x 2) and 1 x "a civic option
    outside the civics batches (TV, TI)" - round-7 rules; the round-8 list is `CIVICS_PLAN_R8.tsv`.
  * 1 x "unknown tech TECH_HZ_INTERPLANETARY_FEDERALISM" - a round-8 technology of the plan (`TECH_PLAN_R8.tsv`, thread
    CD, Stellar, x 154), fixed by the civics plan.
  * 1 x `CIVIC_HZ_ENDURANCE`: "English name Endurance is already used by TXT_KEY_UNITHELP_ENDURANCE_TOTAL_SHORT" - that
    key is the unit-help stat label "[ICON_BULLET]Endurance: %d1_Amount" (`Units_CIV4GameText.xml:1066`, used in
    `CvGameTextMgr.cpp:2482`), not the name of anything; `names_existing_r8.tsv` and `names_r8.py` know no "Endurance".
    The name is the plan's. If the coordinator still wants a change: "Continuance" or "Perseverance" (I did not check
    them).
* `python _work\verify_vp.py`: **"VP verify: OK"** (one NOTE: League of Peace's technology is a round-8 plan
  technology). It checks the plan (Types, names, technologies, eras, order), the new-category rules (one tech-less
  civic, first, with no effect / upkeep / anarchy), whitelist and do-not-use lists, ranges, every named Type LIVE, of
  the right kind, on an enabled technology and never obsolete, texts (keys, ASCII, no raw % < > &, pedia 90-150 words,
  strategy 1-3 sentences without digits), display names against `names_existing_r8.tsv`, the art rows, the Manifest
  Destiny condition, and that each civic has a line the AI sees.
* `content\r8\research\coordinator\names_r8.py --mine VP --exact` on all 15 Type = name pairs: all "free" (only the
  plan's own reservations).

## 5. What the game must show (for the bench owner)

As round 7's G0-G8 (ENGINE_FACTS_R7_CIVIC (d)) for an 18th category: G0 load, `getNumCivicOptionInfos()` = 18 with
Purpose last; G1 every player incl. NPCs holds Endurance in a new game; G2 the user's save loads, everyone gets
Endurance, recalculation popup yes / no gives equal totals; G3 adopt each Purpose civic by script and back: totals
return (the High Frontier's negative other-area maintenance included); G4 Foreign Advisor header shows "Purp." over
the 18th column; G5 AI: which Purpose civics AIs adopt on a fresh game and on the save, and how often they switch
(against a baseline without VP) - the table in 2.3 is only my arithmetic; G7 removal test once an AI has adopted one.

## 6. Doubts and things for the coordinator

1. **Endurance** vs the unit-help label (section 4) - I kept the plan's name.
2. **League of Peace sits on a round-8 technology** (Interplanetary Federalism, CD). If CD's technology moves or is
   renamed, change one cell of the table. The Concord's own technology "Perpetual Peace" (DC) will also tell Kant's
   story; my pedia keeps to the foedus pacificum and the second definitive article - DC's author should know.
3. **Seedships**: Beyond the Cradle can name DV's six seedships only after DV exists (they are round-8 Types).
4. AI flat value from production lists (section 2.3): Beyond the Cradle's six worldship lines give the AI 48 points for
   units it never builds. If the bench shows the AI over-choosing it, drop the unit lines to 10.
5. Aside (not my batch): a LIVE National Wonder "The Sol Assembly" (`BUILDING_SOL_ASSEMBLY`, FutureBuildings,
   Colony Governance) exists; `names_r8.py "Sol Assembly"` reports the clash, so DC will see it.

## 7. Sources (every date, name, number and quotation in the texts)

Fetched 2026-11-14/15. "WP" = English Wikipedia article of that title.

* **Endurance**: Hesiod, Works and Days, tr. H. G. Evelyn-White (theoi.com/Text/HesiodWorksDays.html): l. 381 "work with
  work upon work", l. 383 harvest when the Pleiades rise, plough when they set, l. 663 sailing fifty days after the
  solstice; date about 700 BC (WP "Works and Days"). Sahlins, "original affluent society", Man the Hunter symposium
  1966, three to five hours a day of food production (WP "Original affluent society").
* **Ancestral Glory**: late Shang oracle bones, Anyang / Yinxu, c. 1250-1046 BC (Zhou conquest 1046/1045), turtle
  plastrons and ox scapulae, carved question, heat, cracks; topics incl. harvest, war, birth, an ancestor causing the
  king's toothache (WP "Oracle bone"). Polybius 6.53-54 (LacusCurtius, Paton tr.): masks of ancestors worn at
  funerals; 54.3 "young men are thus inspired to endure every suffering for public welfare" (paraphrased). Wax images:
  Pliny NH 35.6 via Dasen 2010 and Penn Museum Expedition 56.3 (search results). Mos maiorum (WP).
* **Eternal City**: Persepolis begun about 518 BC (WP "Persepolis": stairway c. 519, earliest remains 515);
  Fortification tablets 509-493 BC record food rations of workers, Treasury tablets 492-457 BC silver paid to workers
  and artisans (WP "Persepolis Administrative Archives"). Suetonius, Augustus 28.3 (LacusCurtius): "found it built of
  brick and left it in marble". Tibullus 2.5.23 "Romulus aeternae nondum formaverat urbis moenia" (dewiki "Tibull";
  heurist "Judaism and Rome" entry; Tibullus died c. 19 BC) - I wrote "in his reign the poet Tibullus called it the
  eternal city", NOT "first" (that claim rests on one commentary I could not read). Tang Chang'an: more than one
  hundred walled wards, 800,000 to 1,000,000 inside the walls, "million-man city" around 750 (WP "Chang'an").
* **Holy Mission**: Ashoka's Major Rock Edict XIII - victory of Dhamma to the Greek kings and the south "as far as
  Ceylon" (WP "Major Rock Edicts"); Mahinda by the Dipavamsa / Mahavamsa (WP "Mahinda (Buddhist monk)"). Columba,
  Iona c. 563 (WP "Columba"); Columbanus left Bangor c. 590, Bobbio 614 (WP "Columbanus"). Cyril and Methodius, Moravia
  863 at Rastislav's request, Glagolitic, Gospels and liturgy (WP "Saints Cyril and Methodius"). Islam in Sumatra and
  Java with traders and Sufi teachers (WP "Spread of Islam in Indonesia").
* **Mercantile Ambition**: four Venetian-Genoese wars 1256-1381 (WP "Venetian-Genoese wars"); VOC charter 1602,
  exchange building opened 1611 (WP "Amsterdam Stock Exchange" - it does NOT call the VOC the first listed company, so
  I did not); Dutch merchant fleet the largest in Europe, Navigation Act 1651, war 1652-1654, three Anglo-Dutch wars
  in the 17th century 1652-1674, naval (WP "First Anglo-Dutch War").
* **Manifest Destiny**: O'Sullivan, "Annexation", United States Magazine and Democratic Review, July-August 1845:
  "our manifest destiny to overspread the continent allotted by Providence" (WP "Manifest destiny", WP "John L.
  O'Sullivan"); first transcontinental railroad 10 May 1869 (WP); Treaty of Aigun 28 May 1858, Amur (WP); Tashkent
  1865 (WP "Russian conquest of Central Asia"); Indian Removal Act 1830, about 4,000 (4,000-8,000) Cherokee dead on the
  removal (WP "Trail of Tears" - I wrote "thousands"); Russo-Circassian War ended May / June 1864, expulsion of most
  Circassians, deaths in the hundreds of thousands at the least (WP "Russo-Circassian War", "Circassian genocide" -
  their figures run to 1-1.5 million; I wrote "hundreds of thousands died").
* **Workshop of the World**: Great Exhibition 1 May - 15 October 1851, Crystal Palace by Joseph Paxton, 6,039,722
  visits (WP); "perhaps two thirds of the world's coal, perhaps half its iron ... about half of such cotton cloth as was
  produced on a commercial scale" (victorianweb.org/victorian/economics/eh1.html); Engels, The Condition of the Working
  Class in England, Leipzig 1845, Manchester (WP); cholera 1848-49 52,000 dead in England and Wales (WP "1846-1860
  cholera pandemic"); China the largest manufacturer in 2010, ending the US's 110-year lead (IHS Global Insight, March
  2011, reported by MercoPress / IndustryWeek; UN data likewise).
* **Great-Power Rivalry**: Cold War 1947-1991 (WP "Cold War"); Sputnik 4 October 1957, NASA Act 29 July 1958, NDEA
  less than a year after Sputnik (WP "Sputnik crisis"); Apollo 11 July 1969; stockpiles: US peak 31,149 (1965-66),
  USSR 39,197 (1985-86) (WP "Historical nuclear weapons stockpiles..."); Cuban Missile Crisis October 1962.
* **The High Frontier**: "The Colonization of Space", Physics Today, September 1974; Ames summer studies June 1975,
  1976, 1977; mass driver proposed 1974; lunar material for colonies and solar power satellites; O'Neill died 1992
  (WP "Gerard K. O'Neill"). The book's year differs (WP article on O'Neill 1977, WP article on the book 1976): I gave
  no year. The question "is the surface of a planet really the right place..." is O'Neill's framing in the 1974
  article (paraphrased, not quoted).
* **Harvest of the Sun**: Dyson, "Search for Artificial Stellar Sources of Infra-Red Radiation", Science 1960; later
  "a solid shell or ring surrounding a star is mechanically impossible", "a loose collection or swarm" (WP "Dyson
  sphere"); Kardashev 1964, Types I-III (WP "Kardashev scale"). Earth's share of sunlight: my arithmetic, cross-section
  pi x 6,371 km squared over the 1 AU sphere 4 pi x 149.6 million km squared = 4.5e-10, about one part in 2.2 billion.
* **Beyond the Cradle**: Tsiolkovsky, letter of 1911 (ESA "Konstantin Tsiolkovsky"; Tsiolkovsky museum dates a letter
  to B. N. Vorobyov 19 August 1911); Russian "Planeta est' kolybel' razuma, no nel'zya vechno zhit' v kolybeli" also
  printed in his 1911-1912 article in Vestnik vozdukhoplavaniya (quotepark citation) - translated literally ("a planet
  is the cradle of reason"). Project Daedalus, British Interplanetary Society 1973-1978, uncrewed, Barnard's Star 5.9
  ly, 12 percent of c, about 50 years (WP). Nearest star 4.2 ly.
* **Biophilia**: Fromm, The Heart of Man (1964): "attracted to all that is alive and vital"; Wilson, Biophilia (1984):
  "innate tendency to focus on life and lifelike processes" (WP "Biophilia hypothesis"); window study: Science 224
  (1984) 420-421, 23 + 23 patients, shorter stays, fewer strong analgesics (PubMed 6143402) - author not named in the
  text (the rule on living private persons; I could not confirm whether he is living).
* **League of Peace**: Peace of Basel 5 April 1795 (WP); Zum ewigen Frieden 1795, preliminary and definitive
  articles, second definitive article "The law of nations shall be founded on a federation of free states", rejection
  of world government (WP "Perpetual Peace: A Philosophical Sketch"); foedus pacificum vs pactum pacis, one war vs all
  wars (secondary summaries, search results: openbookpublishers "ch1-4", federalists.eu); League of Nations 1920,
  United Nations 1945.
* **Keepers of Memory**: Library of Alexandria, aim of all knowledge, Galen's report of books taken from ships, copied,
  originals kept (WP "Library of Alexandria"; WP names Ptolemy II, other accounts Ptolemy III - I named neither);
  World Heritage Convention adopted 16 November 1972 (WP); Memory of the World 1992, register first inscriptions 1997
  (WP "Memory of the World Programme"); Voyager Golden Record 1977, gold-plated copper, sounds and 116 pictures (WP) -
  no durability figure (WP gives none).
