# Review of batch PA - wonders of Africa and the Near East (r11-rev-w1, 2026-11-28)

Brief: `content\r11\REVIEW_BRIEF_R11.md`. Every change went through `_work\gen_pa.py` (lines marked
`review r11-rev-w1`); no generated file was edited by hand; no Type or art id changed.

## 1. Rebuild and re-check

| check | before | after |
|---|---|---|
| `gen_pa.py` | 24 written, plan source `plan`, no PROVISIONAL / FALLBACK line | same |
| `names_r11.py --batch PA` | 0 clash(es) | 0 clash(es) |
| `validate_r11.py staging\PA` (now with city names and space caps) | ERRORS: 0 WARNINGS: 0 | ERRORS: 0 WARNINGS: 0 |
| `verify_pa.py` | VERIFY PA: ERRORS 0 WARNINGS 0 | VERIFY PA: ERRORS 0 WARNINGS 0 |

`TECH_PLAN_R11.final` does not exist yet: the plan is NOT final (see section 7).

## 2. Rulings

- **Hejaz Railway (decision 10, PA).** `iGlobalTradeRoutes` 1 = a trade route in every city. Live World Wonders
  with that tag (scan of every installed `*BuildingInfos.xml`): Petra (Ancient), Pyramid of the Magician and
  Behistun (Classical), Sultan Qaboos Grand Mosque (Medieval, TECH_EDUCATION - the author's precedent, two eras
  earlier), Bretton Woods (Atomic), Global Stock Exchange (Nanotech) and space wonders. None in the Industrial era
  (the only Industrial carrier is round 1's legacy National Wonder Interoceanic Canal Authority, which needs three
  member wonders). TRIMMED to local: +2 trade routes and +50 percent trade route yield in the city, happiness 1 -> 2.
  Value 9.0 -> 6.4 per 1,000 hammers (Industrial median 5.6; it was also just over the 1.6 x ceiling). Strategy
  text rewritten.
- **Value window (median .. ~1.6 x).** Naqsh-e Jahan Square was 7.0 = 1.72 x the Renaissance median 4.1, with no
  reason given: gold 6 -> 4, now 6.4 = 1.58 x. All other World Wonders lie between 1.0 x and 1.45 x (highest:
  Selimiye 1.44, Fasil Ghebbi 1.39, Bibliotheca Alexandrina 1.43).
- **Empire-wide effects.** Walls of Benin `iAllCityDefense` 15 (Medieval): live precedent the core Seti Pir
  (TECH_FEUDALISM, Medieval, also 15) - kept, named in the notes. No other empire-wide tag in the batch
  (`iMaintenanceModifier`, `iTradeRouteModifier`, `iForeignTradeRouteModifier`, domain modifiers are city-level).
- **Era-gateway homes** (Umayyad Mosque - Medieval Lifestyle, Selimiye - Renaissance Lifestyle, Mosque of
  Muhammad Ali - Industrial Lifestyle, Great Mosque of Touba - Atomic Lifestyle, Hassan II Mosque - Information
  Lifestyle). Kept: no clearly better thematic home of the same era. The batch's own religion-flavoured
  technology of the Medieval era (TECH_HZ_PILGRIMAGE) already holds Lalibela (one wonder per technology in a
  batch); the author's alternative for the Selimiye, TECH_HUMANISM, is not more fitting for a mosque.
- No capstone, unit or re-home in this batch; the general rules on those do not apply.

## 3. Facts (the 17 lines marked REVIEW, and the rest of every text)

Sources: helper reports `content\r11\research\factfetch\fetch_045_a34a790c4f.md` (14 Wikipedia pages) and
`fetch_058_a9b5b89e67.md` (Isfahan, Mosque of Muhammad Ali, Mimar Sinan, Kilwa Sultanate, Umayyad Mosque, Hejaz
railway; the UNESCO page of Fasil Ghebbi and the Djamaa el Djazair page could not be fetched).

| wonder | claim | finding | text now |
|---|---|---|---|
| Stelae of Aksum | largest stele > 30 m, broken | CONFIRMED (Great Stele 33 m, "lying broken"); "where it fell" not stated | "lies broken on the ground" |
| | own gold / silver / bronze coins, late 3rd c. | CONFIRMED (from Endybis, c. AD 270) | kept |
| | Ezana, Christianity at court; inscriptions in the town | CONFIRMED | kept |
| Shushtar | Band-e Kaisar about 500 m | CONFIRMED | kept |
| Umayyad Mosque | begun 705 | CONTRADICTED (Wikipedia: decided / built from 706; al-Walid reigned 705-715) | "Soon after he came to the throne in 705 ... began" |
| | finished c. 715 | disputed (711 or 715) | "finished within ten years" |
| | temple of Jupiter, then the church of St John | temple -> cathedral (391) CONFIRMED; dedication to St John NOT on the page | "a Roman temple of Jupiter and then a Christian cathedral" |
| | shrine of John's head / Yahya | CONFIRMED | kept |
| | mosaics of rivers, trees, palaces, no figures | vegetal motifs, landscapes, buildings, no human or animal figures (rivers not stated) | "trees, landscapes and buildings" |
| | three minarets; oldest great mosque in daily use | CONFIRMED | kept |
| Lalibela | eleven churches, Lalibela (Zagwe, c. 1181-1221), Jerusalem, the Jordan, Bete Giyorgis a cross, Genna, 1978 | CONFIRMED (Jerusalem "recreated" / "second Jerusalem") | kept |
| Husuni Kubwa | gold of Sofala | CONFIRMED | kept |
| | copper coins | coins of the Kilwa Sultanate CONFIRMED (a copper-alloy falus in the references), "copper" not in the page text | "it struck its own coins" |
| Selimiye | 1568-1575; dome 31 m on eight piers; four minarets about 70 m (70.89); WHS 2011 | CONFIRMED | kept |
| | Sinan "about eighty" | disputed (birth 1488/1490 or 1494-1499) | "already an old man with a lifetime of buildings behind him" |
| | apprentice / journeyman / masterpiece grading | NOT FOUND (page: "His masterpiece is the Selimiye ... his most famous work is the Suleiman Mosque") | "counted as his masterpiece, while the Suleymaniye ... is his most famous" |
| | "a dome as wide as Hagia Sophia's" (not in the author's table) | not checked | removed |
| Naqsh-e Jahan | 1598, the four buildings on the four sides, WHS 1979, 560 x 160 m | CONFIRMED | kept ("more than 500 ... about 160") |
| | two storeys of shops | NOT stated (shops below, balconies above) | "Arcades of shops lined the whole square" |
| | "Isfahan is half the world" | CONFIRMED (Isfahan page; infobox "Half of the World") | kept |
| | listed as "Meidan Emam" | NOT confirmed | name dropped |
| Fasil Ghebbi | capital 1636 | NOT FOUND (infobox 1645; UNESCO page refused) | "In the seventeenth century" |
| | library, chancellery, banqueting hall, churches, baths; 900 m wall, twelve gates; WHS 1979 | CONFIRMED | kept |
| | seat until the mid-19th c.; painters and scholars | NOT FOUND (only "home of Ethiopian emperors") | "For generations Gondar remained the home of the Ethiopian emperors and the centre of their court" |
| Mosque of Muhammad Ali | begun c. 1830, finished after his death (1857); alabaster; Louis-Philippe clock (c. 1846); buried inside; died 2 August 1849 | CONFIRMED | kept |
| | architect Yusuf Bushnak | CONTRADICTED (Wikipedia: architect unknown, probably Greek or Armenian) | name removed: "Its builders gave Cairo ..." |
| Hejaz Railway | appeal 1900, Medina 1908, 1,300 km, 40 days to a few (5), never reached Mecca, Lawrence | CONFIRMED | kept |
| | "largely by Ottoman soldiers"; "gifts from India to North Africa"; southern line abandoned; stations still stand | not checked by anyone | removed / "gifts came from Muslims of many lands"; ending "blew up its tracks and ambushed its trains again and again" |
| Akosombo | "tens of thousands" resettled | CONFIRMED as about 80,000 | "About 80,000 people" |
| | "for decades supplied most of Ghana's electricity" (not in the author's table) | not checked | "a great power station at its foot" |
| Hassan II | 25,000 inside + 80,000 outside, retractable roof, laser to Mecca, 1986-1993, Pinseau | CONFIRMED | kept |
| | tallest minaret until 2019 | page says only "second tallest"; Djamaa el Djazair page 404 | "is among the tallest in the world" |
| Bibliotheca Alexandrina | 1974 Alexandria University, UNESCO, competition (1988, Snohetta), web archive | CONFIRMED (Internet Archive donated 10 billion pages) | kept |
| Noor Ouarzazate | Noor I 2016 (grid 5 February 2016), four stages, about 3,000 ha | CONFIRMED | kept |
| | 2013-2018 | end 2018 CONFIRMED, start not | "built in four stages, the last finished in 2018" |
| | 580 MW | disputed (510 MW / planned 582 MW) | "more than 500 megawatts" |
| Benin bronze casters | plaques from about the 16th c., 1897, returns since 2022 | CONFIRMED | kept |

The other texts (Meroe, Walls of Benin, Aswan Low Dam, Touba, Bosphorus Bridge, Great Man-Made River, Nizamiyya,
Tersane-i Amire, Dar al-Funun) rest on the author's second sources (`factcheck_PA.md`, all OK or CORRECTED there)
and were read again for numbers outside the table; none found. Pedia lengths after the edits: 100-141 words.

## 4. Quotations

None: wonder texts carry no technology quote or epigraph.

## 5. Text rules

ASCII, no percent sign, no markup (generator assertion + control-character scan); no era names in any text; no
"leads to"; Strategy texts without numbers. Weapons / crime: none. Living faiths: the six mosques and Lalibela
are described from neutral references with their own terms (Yahya, the Mourides, Genna). No living private
person (Hassan II d. 1999, Pinseau d. 1999). Item names that are also institutions, kept: Bibliotheca Alexandrina
(the name of the building), Dar al-Funun (the historical school; today's school in the building is a different
body), Tersane-i Amire (the historical arsenal). The Bosphorus Bridge's present official name is mentioned in the
text, not used as the item name.

## 6. Engine sense and art

Read against live neighbours: the mosques copy the Blue Mosque's pattern (ReligionType + PrereqReligion +
mosque in the city + iStateReligionHappiness); `bRiver`, `bWater` + `iMinAreaSize` 10, `PrereqOrTerrain` with
TERRAIN_DESERT / DUNES / SCRUB / HILL, `RiverPlotYieldChanges`, `DomainFreeExperiences`, `bPower` are all live tags
used many times in installed building files. No food gift beyond the core-style dam / canal food (no population
gift); no space building. Art briefs: every id has icon and splash briefs that give shape, material and setting;
the four mosques of the Ottoman tradition differ in silhouette (courtyard facade with square minaret / one dome
and four needle minarets / dome cascade on a fortress hill / tall minaret among green domes / square tower
over the waves). No change needed.

## 7. Open - re-run after the plan is final

Two items stand on round-11 technologies (prices and columns from `TECH_PLAN_R11.tsv`): Pyramids of Meroe on
TECH_HZ_MAUSOLEA (RT; cost_col 40 now) and Tersane-i Amire on TECH_HZ_ARSENAL_PRODUCTION (RG; cost_col 49 now).
When `TECH_PLAN_R11.final` exists: run `gen_pa.py` (no PROVISIONAL / FALLBACK line expected), then
`validate_r11.py staging\PA` and `verify_pa.py`; if the plan moves either technology to another era, check the
Pyramids of Meroe against that era's median again (8.5 against the Classical 8.0 now).
