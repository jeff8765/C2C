# Batch JD - "the Deed" (round 14 thread: land records, notaries, cadastre) - notes

Author `r14-th1`, 2026-12-05. Generator `_work\gen_jd.py` (ONE table; writer `_work\emit_jd.py` holds no names,
numbers or texts), own checker `_work\verify_jd.py`, sources fetched into `_work\src\` (Wikipedia extracts, first
line = URL) by `_work\wfetch.py`; primary texts fetched into the session scratchpad (Gutenberg KJV ebook 10, Wealth
of Nations ebook 3300, Gulliver ebook 829, theoi.com Ovid Fasti II, un.org UDHR, fig.net Cadastre 2014 PDF).
Output: `Modules\Horizons\Horizons_JD_CIV4BuildingInfos.xml`, `XML\GameText\Modules\Horizons\Horizons_JD_CIV4GameText.xml`,
`techs_JD.tsv`, `_work\art_JD.tsv` (7 tech icons, 13 building icons, 3 splashes).

Checks (2026-12-05): `validate_r14.py` -> `ERRORS: 0  WARNINGS: 0`; `cost_r14.py check` -> 13 ok, 0 PRICE / WEAK;
`names_r14.py --batch JD` -> 0 clashes (all 13 names claimed for JD); `verify_jd.py` -> ERRORS 0.

## 1. The list

Technologies (plan rows, unchanged): Centuriation (46) > Property Registers (47) > Notarial Registers (62) > Cadastral
Survey (80) > Title Registration (99) > Land Consolidation (122) > Land Information Systems (125). Effects column
empty for all seven.

| Type | name | kind | tech (col) | iCost | effect | chain / gate |
|---|---|---|---|---|---|---|
| BUILDING_HZ_BOUNDARY_STONE_FIELD | Boundary Stone Field | REG | Centuriation (46) | 280 | +1 gold, +1 culture, crime -3 | -> Parcel Map Office at Cadastral Survey |
| BUILDING_HZ_AGRIMENSORS_SCHOOL | Agrimensor's School | REG | Centuriation | 280 | +1 prod, +2 research, education 2 | -> Cadastral Office at Cadastral Survey |
| BUILDING_HZ_CADASTRE_OF_ORANGE | Cadastre of Orange | WW | Centuriation | 1680 | +4 gold, +3 culture, +1 happy, -10% maint, Boundary Stone Field / Parcel Map Office +1 gold each, GP Statesman 2, tourism 2 | pop 5, Boundary Stone Field in city |
| BUILDING_HZ_ARCHIVE_OF_DEEDS | Archive of Deeds | REG | Property Registers (47) | 280 | +2 gold, -5% maint | -> Land Registry at Title Registration |
| BUILDING_HZ_TABELLIONS_STALL | Tabellion's Stall | REG | Property Registers | 280 | +2 gold, +5% trade routes, crime -2 | -> Notary's Office at Notarial Registers |
| BUILDING_HZ_NOTARYS_OFFICE | Notary's Office | REG | Notarial Registers (62) | 380 | +3 gold, +5% gold, +5% trade routes, Lawyer slot, crime -5 | end of chain (never obsolete) |
| BUILDING_HZ_CADASTRAL_OFFICE | Cadastral Office | REG | Cadastral Survey (80) | 580 | +1 prod, +4 gold, +2 research, +5% gold, -5% maint, education 2 | end of chain |
| BUILDING_HZ_PARCEL_MAP_OFFICE | Parcel Map Office | REG | Cadastral Survey | 580 | +1 prod, +1 gold, +3 research, +1 culture, education 3, crime -3 | -> Parcel Database Centre at LIS |
| BUILDING_HZ_NAPOLEONIC_CADASTRE | Napoleonic Cadastre | WW | Cadastral Survey | 3480 | +6 gold, +2 research, +10% gold, Cadastral Office +2 gold each, GP Statesman 2, education 2, nuke immune | pop 8, Cadastral Office in city |
| BUILDING_HZ_CAPSTONE_DEED | Land Registry Court | NW capstone | Cadastral Survey | 1160 | Notary's Office / Cadastral Office +1 gold, Parcel Map Office +1 research; +3 gold, +2 culture, GP Statesman 1 | 2 Notary's Office + 2 Cadastral Office, bForceNoPrereqScaling |
| BUILDING_HZ_LAND_REGISTRY | Land Registry | REG | Title Registration (99) | 870 | +6 gold, +10% gold, +10% trade routes, -5% maint | end of chain |
| BUILDING_HZ_LAND_CONSOLIDATION_BOARD | Land Consolidation Board | REG | Land Consolidation (122) | 1685 | +4 prod, +4 gold, +1 health | - |
| BUILDING_HZ_PARCEL_DATABASE_CENTRE | Parcel Database Centre | REG | Land Information Systems (125) | 1685 | +2 prod, +6 gold, +6 research, +1 culture, -10% maint, education 4, crime -3 | power |

All Earth (`MAPCATEGORY_EARTH`), all on their plan technology; no re-home (decision 12: no wonder here is dated more
than one era before its technology - Orange AD 77 on a Classical tech, the Napoleonic cadastre 1807 on a
Renaissance tech, i.e. later, not earlier).

## 2. Decisions

1. **Chains.** "obsoletes into X" = `ObsoleteTech` (X's technology) + `ObsoletesToBuilding` X + `ReplacementBuildings` X,
   the form XR wrote into the installed round-8 batches (e.g. `HZ\staging\CL` Mirror Maker's Workshop). Every successor
   is at least as good as its predecessor in every yield (a replaced building yields nothing). No `PrereqOrBuildings`
   gate names a replaced building, so no chain lists were needed. Note: `ObsoletesToBuilding` hands the successor free
   to every city that had the old building when the technology arrives (XR's behaviour, the player's stated wish).
2. **No food.** The brief forbids food gifts: the plan's "+food on farms" (Boundary Stone Field), "+food from
   consolidated holdings" (Cadastral Office) and "+food %" (Land Consolidation Board) became production, gold and
   health. "Cheaper improvements / cheaper buildings" (Agrimensor's School, Parcel Map Office) became research and
   education (`iWorkerSpeedModifier` is player-wide and would stack per city).
3. **Capstone strength.** `cost_r14.py` counts only prerequisite WONDERS in the investment (capstone_scan's
   definition), so its bar here is 1.5 x 4.07 x 1160 = 7.1 and the capstone shows 21.4. I designed to the wider
   reading used by round 11's RK review (investment = own iCost + the ordinary prerequisites, 1160 + 2 x 380 + 2 x 580
   = 3080 -> 18.8): 21.4 = 1.14 x that bar. If the coordinator wants the tool's narrow bar, the GBEC lines can be cut
   to one. Capstone prerequisites never obsolete (Notary's Office, Cadastral Office are chain ends).
4. **Empire-wide effects**: only `GlobalBuildingExtraCommerces` on the thread's own buildings in the two wonders and
   the capstone - the pattern of the installed round-11 RK wonders and capstone (Glass Hut of Benediktbeuern, Solar
   Furnace of Odeillo, School of Ceramic Engineering). Everything else is local.
5. **Wonder strength** (cost_r14 check): Orange 20.1 vs 13.4 (1.50 x), Napoleonic Cadastre see the check line in
    22.8 vs 14.2 (1.61 x; education trimmed 4 -> 2).
6. The capstone keeps the plan name "Land Registry Court" although its text tells the story of HM Land Registry (1862):
   the name is generic (no living organisation's brand), the pedia names the historical body.
7. Plan text fixes: the plan's "bibliotheke enkteseon (AD 72)" for Property Registers could not be confirmed from a
   fetched page (Land registration, Civil-law notary pages are silent) - the tech text tells the Ptolemaic agoranomoi,
   Greek registers and Roman tabelliones instead. "Bologna and Genoa" notaries: no page confirmed the Genoese register
   of Giovanni Scriba (the Rolandino page fetch returned nothing), so the text uses only the confirmed Bologna facts.

## 3. Sources (fetched 2026-12-05; `_work\src\*.txt` unless stated)

- Centuriation (tech, Boundary/Agrimensor context): en Centuriation (groma, decumanus / cardo, 20 x 20 actus = 710.40 m,
  200 jugera, jugerum = oxen day, 4th c. BC ager Sabinus, Ariminum 268 BC, Virgil / Mantua / Philippi, Jefferson grid).
- Quote Centuriation: Ovid, Fasti II [639ff], trans. J. G. Frazer, theoi.com/Text/OvidFasti2.html - verbatim "Thou dost
  set bounds to peoples and cities and vast kingdoms; without thee every field would be a root of wrangling."
- Boundary Stone Field: en Boundary marker (horos, Athenian agora, Numa's law and capital punishment, Ovid hymn);
  Terminalia on 23 February from the theoi.com Fasti page ("XII. KAL. 23rd": garlands, cakes, honey, wine, feast).
- Agrimensor's School: en Gromatici (finitores / mensores / agrimensores, Frontinus, Hyginus, Siculus Flaccus, Corpus
  Agrimensorum, rescript of Constantine and Constans 344); en Groma (surveying) (only surviving Roman survey tool).
- Cadastre of Orange: fr Cadastres d'Orange (colony 35 BC, veterans of legio II Gallica; fragment 1856, 1886, 1888;
  bank strongroom dig 1949, excavations 1949-1953, Vespasian inscription found 1951; cadastres A B C; Piganiol 1962);
  en Cadastre (AD 77, Vespasian, rent recorded per century, Legion II Gallica). NOTE: en Cadastre places that
  inscription "in Campania"; the legion named (II Gallica, Orange's founders) and the fr page (inscription found at
  Orange in 1951) place it at Orange - the text follows fr. "Scholars still work to fit the fragments back":
  fr page (Chouquer / Gonzalez Villaescusa 2022 on a fragment of plan B).
- Property Registers: en Civil-law notary (= "Tabellio" redirect: agoranomos, Greek registers, tabellio, public
  archives / fides publica); Jeremiah 32:10, 32:14 (earthen vessel) KJV, Gutenberg ebook 10.
- Notarial Registers / Notary's Office / Tabellion's Stall / Archive of Deeds: en Civil-law notary (communes and lay
  notaries, Bologna law school, last clerical notary of Bologna 1133, Innocent III 1211, notarius et tabellio,
  cursores / forenses / publici, guilds of exceptores and tabelliones, minute / protocol / engrossment, presumption of
  regularity, practice areas, NL / FR / IT / Quebec keep minutes). Quote Habakkuk 2:2 KJV, Gutenberg ebook 10.
- Cadastral Survey: it Catasto Teresiano (1718 commission of Charles VI, survey 1722-1723, in force 1760 under Maria
  Theresa); Adam Smith, Wealth of Nations V.2 (Gutenberg 3300; quote verbatim with an ellipsis for "which was begun in
  the time of Charles VI."); fr Cadastre napoleonien (cadastre-type 2 Nov 1802, law 15 Sep 1807, about 100 million
  parcels, revised by the law of 16 April 1930, modern users incl. glaciers since 1850); en Cadastre (forerunner).
- Title Registration / Land Registry: en Torrens title (Real Property Act 1858, Registrar-General and Treasurer, ship
  registration, Ulrich Huebbe and Hamburg, mirror / curtain / indemnity principles, first sale 25 August 1858, all
  colonies 1858-1875). Quote UDHR art. 17, un.org.
- Capstone: en HM Land Registry (1857 Royal Commission, Act 1862, Lord Westbury, Follett, 34 Lincoln's Inn Fields,
  15 October 1862, staff of six, 1875 Act, Brickdale report and 1897 Act, LRA 1925, 26.7 million titles March 2024);
  de Grundbuch (Koelner Schreinsbuecher from about 1130, St. Laurenz).
- Land Consolidation: en Land consolidation (Rouvres-en-Plaine 1707, law of 16 June 1824, NL 1916 3,659 -> 500 plots,
  1919 refusal, Act 1924, valuation rules); en Flurbereinigung (inheritance division, ~1950, law 1953, late-1970s
  ecology, Mosel vineyards). Quote Swift, Gulliver's Travels II.7, Gutenberg 829 (verbatim, cut with ellipses).
- Land Information Systems / Parcel Database Centre: en Canada Geographic Information System (Tomlinson 1960,
  Spartan Air Services Ottawa, 1962 meeting with Lee Pratt of the Canada Land Inventory, run to the late 1980s); en
  Land information system (uses); Cadastre 2014 (FIG, July 1998; statement 1 "complete legal situation of land,
  including public rights and restrictions"; statement 3 "'Paper and pencil - cadastre' will have gone!" - quoted
  without the inner quotation marks, which the GameText cannot carry cleanly).

## 4. Doubts / for the coordinator

- Capstone bar (decision 3): tool's narrow investment vs round 11's inclusive one.
