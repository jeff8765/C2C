# Batch JC - great companies (round 11 "Grandeur"): nine corporations

Author `r11-jc`, 2026-11-28. Everything is written by `_work\gen_jc.py` from one table; `_work\verify_jc.py` checks the
batch's rules; `_work\factcheck_JC.md` is the fact check. Nothing outside `HZ\staging\JC` was written.

**Reviewer (r11-rev-m1), 2026-11-28:** the corporation shown as "Pony Express" below is now displayed as "Russell,
Majors and Waddell" and its executive as "Express Rider" (a living courier firm trades as Pony Express); Types
unchanged. See `_work\review_JC.md`.

## 0. First finding: corporations work in the player's game

`research\SAVE_FRONTIER.md` lists the 20 game options that are ON. None concerns corporations:
`GAMEOPTION_ADVANCED_REALISTIC_CORPORATIONS` (the only corporation option in `Assets\XML\GameInfo\CIV4GameOptionInfos.xml`,
line 655, `bDefault 0`) is OFF, and the game has no "no corporations" option (ENGINE_FACTS_R8_FAITH 4.4). So the live
founding route applies, as for round 8's FC: a Great Person builds the headquarters building (`FoundsCorporation`),
executives spread the firm into cities that hold one of its resources (FAITH 4.2). Civics with `bNoCorporations` /
`bNoForeignCorporations` switch firms off for whoever adopts them - generic, as for every live firm. The 31 installed
corporations (23 core, 8 of round 8) are all unfounded in the player's Ancient-era game; the nine JC firms open from
the Medieval era on (Banking, new-grid column 55), well after the cut-off.

## 1. Files

| file | what |
|---|---|
| `Modules\Horizons\Horizons_JC_CIV4CorporationInfo.xml` | 9 corporations, `iTGAIndex` 31-39, tags in schema order |
| `Modules\Horizons\Horizons_JC_CIV4BuildingInfos.xml` | 9 headquarters (`iCost -1`, Great Person built) + 9 offices (franchise buildings) |
| `Modules\Horizons\Horizons_JC_CIV4UnitInfos.xml` | 9 executives |
| `Modules\Horizons\Horizons_JC_CIV4ArtDefines_Unit.xml` | 9 unit art defines: live models (FC's three clones), new buttons |
| `Modules\Horizons\zDepend_Horizons_JC_CIV4UnitInfos.xml` | 5 Great Person merge entries (Type + `Buildings` + restated `FormationType`) = the founding route |
| `XML\GameText\Modules\Horizons\Horizons_JC_CIV4GameText.xml` | 99 text keys |
| `art_JC.tsv` | 45 rows: per corporation a button and a glyph pair, an icon per HQ, office and executive |
| `_work\items_JC.tsv` | summary (technology, cost_col, prices, resources) |

## 2. What was made

| TGA | corporation | era / HQ technology (new-grid col, cost_col) | founder | resources | per resource in the city | HQ | office (iCost) | executive (iCost) |
|---|---|---|---|---|---|---|---|---|
| 31 | Peruzzi Company | Medieval, Banking (55, 48) | Great Merchant | Wool, Grains | +1.5 gold | Peruzzi Counting House, size 6, +3 gold | Peruzzi Branch House (368) | Peruzzi Factor (120) |
| 32 | Levant Company | Renaissance, Mercantilism (66, 54) | Great Merchant | Dried Fruit, Silk Fibers, Cotton Fibers | +1.5 gold; firm +1 happy | Levant Company House, size 8, +4 gold | Levant Factory (455) | Levant Factor (145) |
| 33 | Canton Cohong | Renaissance, Economics (71, 58) | Great Merchant | Porcelain, Silver Ingots | +1.5 gold, +1 culture | Consoo Hall, size 8, +3 gold +1 culture | Hong Warehouse (535) | Hong Merchant (170) |
| 34 | R&#233;gie des Poudres | Renaissance, Chemistry (69, 56) | Great Scientist, Great General | Nitre, Charcoal | +1 production; firm +10 percent military production | Arsenal Laboratory, size 8, +3 production +1 gold +2 research | Saltpetre Refinery (495) | Commissioner of Powders (160) |
| 35 | Pony Express | Industrial, Postal Reform (RU draft, PROVISIONAL cost_col 66; fallback Railroad 80) | Great Merchant | Saddles, Paper | +1.5 gold | Patee House, size 10, +4 gold | Express Relay Station (740 prov.) | Pony Express Rider (235 prov.) |
| 36 | Atlantic Telegraph Company | Industrial, Submarine Cables (LA draft, PROVISIONAL 66; fallback Telegraph 82) | Great Engineer, Great Scientist | Copper Wires, Newspapers | +1 gold, +1 research | Valentia Cable Station, size 10, +2 gold +3 research | Cable Telegram Office (740 prov.) | Telegraph Company Agent (235 prov.) |
| 37 | Geostationary Relay Company | Atomic, Satellites (107, 81) | Great Scientist, Great Engineer | Transistors, Geostationary Arc | +1 research, +1 culture | ... Headquarters, size 12, +2 gold +4 research +2 culture | Satellite Earth Station (1410) | Relay Company Agent (450) |
| 38 | Asteroid Prospecting Company | Information, Asteroid Mining (133, 96) | Great Engineer, Great Merchant | Metallic Asteroid, Carbonaceous Asteroid, Minimoon | +2 production, +1 gold | ... Headquarters, size 12, +4 production +6 gold | Asteroid Assay Office (2745) | Asteroid Prospector (880) |
| 39 | Cycler Lines | Transhuman, Astrogation Constellation (156, 114) | Great Admiral, Great Engineer | Low-Energy Corridor, Lagrange Point | +2 gold, +1 production | ... Headquarters, size 14, +4 production +10 gold | Cycler Booking Office (5655) | Cycler Lines Agent (1810) |

Counts by era: Medieval 1, Renaissance 3, Industrial 2, Atomic 1, Information 1, Transhuman 1. All history is of
defunct bodies (the Peruzzi company failed 1343-45, the Levant Company was dissolved 1825, the Cohong abolished 1842,
the powder monopoly ended 1970-71, the Pony Express closed 1861, the Atlantic Telegraph Company was merged away in
the 1870s); the three late firms are descriptive names for common enterprises of the space literature (no brand,
no living company: the two asteroid-mining start-ups of 2012-13 are mentioned without names).

Offices: flat commerce or yields plus +5 percent of one yield on each own resource (`BonusYieldModifiers`, FC's
pattern from the live coffeeshop). HQ: `HeadquarterCommerces` gold 4 (Earth firms, as every live firm) or 2 (the two
space firms, as FC's), plus the HQ building's own yields. No `ObsoleteTech` anywhere (nothing may take away what a
player has).

**Founders - which Great Person and why.** Merchants for the trading and banking houses (Peruzzi, Levant, Cohong,
Pony Express - the express was a venture of a freight firm); a Great Scientist for the powder service run by a
chemist, with the Great General because the service supplied the army (and the corporation's effect is military
production); Great Engineer and Great Scientist for the Atlantic cable (an engineering feat whose failure in 1858 and
success in 1866 turned on electrical science) and for the satellite relays; Great Engineer and Great Merchant for
asteroid prospecting (FC's convention for its space firms); Great Admiral and Great Engineer for Cycler Lines
(navigation between worlds - FC gave its shipwrights the Admiral). `GreatPeopleUnitType` of each HQ is its first
founder. The merge entries name `UNIT_MERCHANT`, `UNIT_SCIENTIST`, `UNIT_GREAT_ENGINEER`, `UNIT_GREAT_ADMIRAL`,
`UNIT_GREAT_GENERAL`; FC already merges the first four - lists are united (`CvUnitInfo.cpp` 5116, FAITH 6.1 step 5),
so a second merge entry per unit adds to FC's list. verify_jc C5: none of the five live units carries a loss-list tag
(`CivilizationNames`, `ExtraHoverText`, `iAttack/DefenseCombatModifier`), `FormationType` is restated.

**Headquarters never built by production.** `iCost -1` is the engine's default when the tag is absent
(`CvBuildingInfo.cpp` 2119 `GetOptionalChildXmlValByName(&m_iProductionCost, L"iCost", -1)`), i.e. exactly the live
HQs' state; `CvPlayer::canConstruct` refuses a -1 building to production (CvPlayer.cpp 6810, `!bIgnoreCost`), while
`CvUnit::canConstruct` (CvUnit.cpp 10051) asks the city with `bIgnoreCost` true, so the Great Person can build it.
Written explicitly so that the validator does not report "no iCost (could never be constructed)" - see section 6.

## 3. Resources and competition (the hard constraint) - the table

Two corporations compete if they share ANY prereq resource (`CvGame::isCompetingCorporation`, FAITH 4.2). verify_jc C2
reads every corporation file (core `CIV4CorporationInfo.xml`, the installed `Horizons_FC_CIV4CorporationInfo.xml`, and
every staged batch - no other round-11 batch has one) and proves: **no JC resource is used by any other corporation,
and no two JC corporations share one.** Its last run:

```
every corporation in the game: 40, distinct prereq resources 93; resources shared by two or more corporations: 35,
of them JC resources: 0 (none)
```

| corporation | resources [TechCityTrade, new-grid column] | used by any other corporation? |
|---|---|---|
| Peruzzi Company | Wool [Animal Husbandry, 15]; Grains [Ground Stone, 5] | no (wheat is Cereal Mills' / McDowells', not Grains) |
| Levant Company | Dried Fruit [Orchards, 23]; Silk Fibers [Sericulture, 27]; Cotton Fibers [Agriculture, 20] | no (raw Silk / Cotton are other firms' - the FIBERS are separate bonuses) |
| Canton Cohong | Porcelain [Aesthetics, 42]; Silver Ingots [Metal Casting, 25] | no (Silver ore is Mining Inc's / Jewelers', not the ingots; tea is Moonbean's / Wonka's - left out) |
| R&#233;gie des Poudres | Nitre [Gunpowder, 62] (round 7 TR); Charcoal [Controlled Fire, 3] | no (Sulphur, the third ingredient, is Ultimate Soldiers' - left out on purpose) |
| Pony Express | Saddles [Animal Riding, 17]; Paper [Paper, 53] | no (Horse is MileHigh's / Adventure's - left out) |
| Atlantic Telegraph Company | Copper Wires [Electricity, 84 - LATER than the Telegraph fallback 82]; Newspapers [Assembly Line, 82] | no (Copper ore is Construction's / Mining Inc's) |
| Geostationary Relay Company | Transistors [Electronics, 100]; Geostationary Arc [Orbital Solar Power, 143 - LATER] (round 9 BR) | no |
| Asteroid Prospecting Company | Metallic Asteroid [Asteroid Belt Probes, 132]; Carbonaceous Asteroid [Asteroid Extraction, 161 - LATER]; Minimoon [In-Situ Resources, 140 - LATER] (round 9 BR) | no |
| Cycler Lines | Low-Energy Corridor [Astrogation Constellation, 156]; Lagrange Point [Mass Driver, 140] (round 9 BR) | no |

Choice: the brief asked for the pack's goods and the new threads' subjects first. Six of the 22 are pack resources
(Nitre of round 7; Geostationary Arc, Carbonaceous Asteroid, Minimoon, Low-Energy Corridor, Lagrange Point of round 9),
the rest are base-game goods no firm uses that the real company traded or made (sources in section 5). Every firm has
at least one resource tradeable when its HQ technology arrives; LATER ones make the firm grow with research (FC's
deliberate pattern). Space resources sit on space plots: the two space firms and the relay company reach them through
space cities and the trade network, as FC's space firms do.

## 4. Effects against the live neighbours (FAITH 4.1; dump of all 31 installed firms)

Per resource, in hundredths: live firms give 75-200 of a yield or 100-500 culture; Hansa (Medieval, Guilds) gold 150;
VOC (Renaissance, Corporation) gold 200 + 1 happy; Clean Room Foundries (Information) research 200 + production 50;
Shackleton Ice (Nanotech) food 100 + production 100; FC's Stellar three production 200-300 + gold / research 100.

- Peruzzi gold 150 = Hansa (same era). Levant gold 150 + 1 happy, below VOC (200 + 1 happy, same column 66).
- Cohong gold 150 + culture 100: Civilized Jewelers 100 gold + 400 culture; Fashion House 500 culture - well inside.
- R&#233;gie production 100 (Mining Inc 100; Creative Constructions 50) and `iMilitaryProductionModifier` 10: the
  only live firm with one is Ultimate Soldiers (Atomic) at 15 with 2 free XP and -2 happiness. City-local
  (`CvCity::applyCorporationModifiers`, CvCity.cpp 15086, read). Weaker and earlier, no unhappiness: a powder
  service made powder, it did not train soldiers.
- Pony Express gold 150; Atlantic Telegraph gold 100 + research 100 (Standard Ethanol research 200; MileHigh research
  50 + culture 200); Geostationary Relay research 100 + culture 100 (MileHigh, Safari 100 + 100).
- Asteroid Prospecting production 200 + gold 100 = FC's Outer Volatiles / Shipwrights (Stellar) one era earlier but
  with production lower than Sunward Power's 300; Cycler Lines gold 200 + production 100.
- Upkeep (verify_jc, one copy of each resource, world / handicap 100): Earth firms 9-10.5 gold at size 10, 119-139
  at size 340 (live firms 140-200); the two space firms (`iMaintenance` 25 / 20, HQ commerce 2) 4.1 / 3.6 at size
  10 and 54.5 / 47.6 at size 340 (FC's cap 70).

## 5. Sources of the facts in the texts

Fetched 2026-11-28 by a page-fetch helper (web search used up). W = en.wikipedia.org.

- Peruzzi Company: W "Peruzzi" (read in full) - bankers of Florence, capital from the textile business (English wool
  finished in Bruges), wholesale commodities, grain from France to central Italian cities with a monopoly, banking;
  second largest bank in Europe in the 1330s, fifteen branches from the Middle East to London, about 100 factors;
  account books 1335-1343; collapsed 1343, bankrupt 1345 with the Bardi; Edward III's loans "the traditional
  explanation", now "considered simplistic" - war with Castruccio Castracani of Lucca, France-England war, Flemish
  revolt. W "Bardi family" (Edward III's default 1345, both banks failed). The Counting House pedia describes the
  company's working generally (books, branch correspondence, loans to princes) - no further specific claim.
- Levant Company: W "Levant Company" - charter 11 September 1592 (Elizabeth I); Venice Company 1583 and Turkey
  Company 1581 merged; factories Aleppo ("central hub"), Constantinople, Alexandria, Smyrna, Iskenderun; exports
  shortcloth, kerseys, tin, lead; imports raw silk, cotton wool / yarn, currants, raisins, indigo, galls, carpets,
  drugs; 1661 charter of Charles II "Company of Merchants of England trading to the Seas of the Levant", about 300
  members; London court of governor, sub-governor and 12 assistants, deputy governors in the ports, court elected the
  consuls of Smyrna and Constantinople; ambassador's expenses paid by the company (Harborne, 1586), pensions to
  ambassador and consuls; government took the company over 1821; Dissolution of Levant Company Act 1825; a section
  "Chaplains" (the company had them - no names used).
- Canton Cohong: W "Cohong", "Thirteen Factories", "Canton System" - sole legal port 1757-1842; Cohong sanctioned
  1760 (Canton System; Thirteen Factories: 17 merchants formed it in 1760 - the Cohong page gives an earlier
  formalisation of 1738, so the text says only "sanctioned the guild in 1760"); 10-13 members typical 1811-39; from
  1745 a local merchant guaranteed each ship, crew and taxes; goods tea, silk, nankeens, chinaware; silver in, then EIC
  opium; First Opium War; Treaty of Nanking 1842 abolished the system, ceded Hong Kong, opened Shanghai, Ningbo,
  Xiamen, Fuzhou; Consoo (gongsuo) = the office of the Cohong in Thirteen Factory Street, Consoo Fund 1781, levy about
  3 percent, tea then 69 products, paid bankrupt hongs' debts and the Hoppo's demands; fortunes "among the highest
  in the Qing dynasty, and even in the world". The Hong Warehouse pedia's "black and green tea, raw and woven silk,
  nankeens, chinaware" = the 1741 cargo table on the Canton System page.
- R&#233;gie des Poudres: fr.wikipedia "Service des poudres" - "la ferme des poudres cede la place a une regie royale.
  Creee en 1775, la Regie des poudres et salpetres"; Lavoisier regisseur 1775-1792; monopoly law 13 fructidor an V
  (1797); law of 3 July 1970 ended the monopoly (SNPE 1971). W "Antoine Lavoisier" - one of four gunpowder
  commissioners 1775, replacing a private company that failed to supply munitions; more and better powder, a source
  of revenue; house and laboratory at the Arsenal 1775-1792, resigned 1792; trained E. I. du Pont; guillotined 8 May
  1794 (tax farm). Powder = saltpetre, charcoal, sulphur and saltpetre's purity: general chemistry, told as a museum
  label, no process.
- Pony Express: W "Pony Express" - founded 3 April 1860 at St. Joseph; first westbound mail at Sacramento 14 April;
  about 10 days; roughly 186-190 stations, 157 relay; 80 riders; 400+ horses; Russell, Majors and Waddell;
  headquarters Patee House, St. Joseph (infobox); postage 5 dollars per half ounce, then 2.50, by July 1861 1 dollar
  (ordinary mail 2 cents); bankrupt after 18 months. NPS "Pony Express National Historic Trail - history and
  culture" (second source): St. Joseph to Sacramento, "More than 1,800 miles in 10 days" (W: about 1,900 - the text
  says "more than 1,800"), officially terminated 26 October 1861 (the telegraph date differs: W 24 October, NPS
  "direct contact" 26 October - the text says "completed in October 1861"); NPS names the firm "Leavenworth and Pike's
  Peak Express Company" where W has "Central Overland California and Pikes Peak Express Company" - the text names
  only Russell, Majors and Waddell.
- Atlantic Telegraph Company: W "Transatlantic telegraph cable", "Atlantic Telegraph Company" - formed 1856 (October
  or 6 November - the text says 1856) by Field, Brett, Bright; Whitehouse chief electrician, Thomson aboard; 1857
  Agamemnon and Niagara failed; 1858 mid-ocean splice, Trinity Bay 4 August and Valentia 5 August, first message 16
  August, Queen Victoria's 98 words in 16 hours; destroyed after three weeks by Whitehouse's excess voltage; core of
  seven copper strands, four layers of gutta-percha; 1866 Great Eastern, Valentia to Heart's Content, 1865 cable
  recovered; Thomson's mirror galvanometer; Anglo-American Telegraph Company formed after the 1865 failure and merged
  with the ATC (1870 / 1873 - the text gives no date). The Cable Telegram Office pedia (charged by the word, high
  first prices, customers) is general history of the cable trade without figures.
- Geostationary Relay Company: W "Communications satellite", "Syncom", "Intelsat I" - Clarke, Wireless World,
  October 1945; Syncom 2 26 July 1963 first geosynchronous; Syncom 3 19 August 1964 first geostationary, Tokyo
  Olympics; one call or 16 teletype links each; Andover, Maine for the Syncom 2 TV tests; Intelsat I "Early Bird" 6
  April 1965, first commercial geosynchronous, Gemini 6 splashdown TV. Second source NASA NSSDCA 1963-031A and
  1964-047A (both launch dates, "first geosynchronous" / "first geostationary", Tokyo Olympics TV).
- Asteroid Prospecting Company: W "Asteroid mining" - C-type "high abundance of water", M-type "up to 10 times more
  metal than S-types"; Hayabusa 2010, Hayabusa2 5.4 g December 2020, OSIRIS-REx about 121.6 g, September 2023; Psyche
  13 October 2023, arrival 2029; Planetary Resources (2012) wound down, Deep Space Industries (2013) turned to
  propulsion, bought 2019. W "Temporary satellite" - 2006 RH120 July 2006 to July 2007; 2020 CD3 found 15 February
  2020. Second source NASA science.nasa.gov (OSIRIS-REx launched 8 September 2016, sample 24 September 2023, 121.6 g;
  Psyche 13 October 2023, "by August 2029").
- Cycler Lines: W "Mars cycler" - Hollister 1969 (Earth-Venus), Earth-Mars cyclers presented 1985 and confirmed at JPL,
  146-day transit; W "Low-energy transfer" - Hiten 1991, capture designed at JPL, 5 months instead of 3 days; W
  "Interplanetary Transport Network" - pathways through the Lagrange points, Genesis 2001-2003. The living proposer of
  the 1985 cycler is not named (AGENT_RULES 9).

No quotations are used.

## 6. Checks - last runs

- `python tools\names_r11.py --batch JC`: **0 clashes** (all 36 Types and names free).
- `python _work\verify_jc.py`: `verify_jc: 9 corporations, 18 buildings, 9 units, 5 merge entries, 99 texts - 0 errors`.
- `python tools\validate_r11.py staging\JC`: **ERRORS: 5  WARNINGS: 13**. All five errors are ONE tool gap:
  `iCost -1 breaks the mod cost table` on the five Earth headquarters with a placed technology (Peruzzi, Levant,
  Cohong, R&#233;gie, Geostationary Relay; Patee House and Valentia Cable Station will join them when the plan places
  their draft technologies; the two space HQs are not cost-checked). Round 8 suppressed exactly this message for
  never-built buildings (`tools\validate_r8.py` line 419, rule R8-B1), and FC's notes record the same finding ("no
  <iCost>" on its 8 HQs, accepted). The round-11 filter (`validate_r11.py` Report11) does not carry that suppression
  over. Leaving the tag out gives the other message ("no <iCost> - could never be constructed", hz_validate.py 830),
  which is false for a Great Person building; giving the HQ the table's World Wonder price would let any city found
  the firm with hammers (FAITH 4.2 (b)) - against the brief. **Tools engineer:** suppress `iCost -1 breaks the mod
  cost table` for a BuildingInfo with `FoundsCorporation` (or for every `iCost -1` building, as round 8 did).
  Warnings: R11-K1 x2 (Postal Reform, Submarine Cables not placed yet), four "iCost not checked" for the same reason,
  seven "World Wonder without MovieDefineTag" on HQs (live HQs have no splash either; round 8's `no_movie_ok`).

## 7. Doubts and open points

1. Draft technologies: Pony Express on Postal Reform (RU) and Atlantic Telegraph on Submarine Cables (LA) carry
   PROVISIONAL prices (cost_col 66 = the Industrial middle). Re-run `gen_jc.py` once the plan places them; if the
   final plan drops one, the generator switches to Railroad / Telegraph by itself and prints `FALLBACK`. Copper
   Wires (Electricity, col 84) is LATER than the Telegraph fallback (82); with Submarine Cables after 84 both resources
   are open at founding.
2. The Karimi merchants (Red Sea spice traders) were planned for the Medieval slot: no reference page could be fetched
   for them (W has no article; Britannica 403), so the Peruzzi company took the slot.
3. Glyphs: cells 8712-8729 (TGA 31-39) are white placeholders until painted; FAITH 3.3 - all corporation glyphs are
   probably invisible in this exe until the setter fix; not JC's to decide.
4. Untested in the game (bench): founding by a Great General merge (the first corporation HQ a General builds - the
   live General builds two HQs already, FAITH 4.2, so the route is proven in kind); the R&#233;gie's military
   production modifier; space executives as FC's S1 / S2.
5. Single-source facts (W only; second sources refused with 403): everything on the Levant Company, the Cohong, the
   Peruzzi, the R&#233;gie / Lavoisier, the Atlantic cable, Early Bird, Clarke's article, the Hayabusa missions, the
   minimoons, Hiten, Genesis and the cyclers - listed in `_work\factcheck_JC.md` for the reviewer.

## 8. For other batches

- Stories (EA-EC): the Pony Express rider with the news of Lincoln's inaugural address (record ride, March 1861);
  the 98-word message of 16 August 1858 and the cable's death three weeks later; the Consoo Fund paying a bankrupt
  hong's debts; Lavoisier's resignation from the powder service (1792).
- Thread RU (Courier): its Postal Reform technology is the Pony Express's home - nothing to do for RU.
- Projects (JB): none needed.
