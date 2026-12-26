# Batch CD - "the Seal" (administration and statecraft), round 8 "Crescendo"

Everything (names, numbers, texts, art briefs, re-homes, great people, hints) is in `_work\gen_cd.py`; the batch's own
rules are checked by `_work\verify_cd.py`. Re-run after any change (the generator reads `content\r8\TECH_PLAN_R8.tsv`,
so costs follow the plan):

    python HZ\staging\CD\_work\gen_cd.py
    python HZ\staging\CD\_work\verify_cd.py
    python HZ\content\r8\tools_wip\validate_r8.py HZ\staging\CD
    python HZ\content\r8\research\coordinator\names_r8.py --batch CD --mine CD

Final state (2026-11-15, plan of 08:44): `verify_cd: 16 buildings (NW 1, REG 10, WW 5; 2 for space cities; Envoy slots
on 3), 8 technologies, 0 problems`; validate_r8 `ERRORS: 0   WARNINGS: 0`; names_r8 `batch CD: 0 clash(es)`.

## Technologies (plan rows; texts in the GameText file)

| tech | cost col | advisor | flavours | effect |
|---|---|---|---|---|
| Census (Anc) | 31 | economy | gold 5, military 3, growth 2 | - |
| Provincial Administration (Cla) | 38 | economy | gold 4, culture 4, military 2 | - |
| Chancery (Med) | 49 | culture | culture 5, espionage 4, gold 2 | - |
| Resident Embassies (Ren) | 53 | culture | espionage 7, culture 4, gold 2 | - |
| International Organizations (Ind) | 70 | economy | gold 5, espionage 5, culture 3 | `iGlobalForeignTradeModifier:10` (postal and telegraph unions made foreign commerce cheap) |
| E-Government (Inf) | 89 | economy | gold 6, science 3, growth 2 | - |
| Commons Governance (Nan) | 109 | growth | growth 5, production 4, gold 3 | - |
| Interplanetary Federalism (Ste) | 127 | culture | culture 6, growth 4, gold 3 | - |

The plan moved while I wrote (arrow sources of Census, Provincial Administration, Chancery, Resident Embassies; Provincial
Administration's cost column 36 -> 38). Per DECISIONS_R8 rule 6 no pedia names its prerequisite technologies any more
(`verify_cd.py` fails if one does); each pedia names the live technology it leads to (Military Training, Paved Roads,
Political Philosophy, Enlightenment, Globalization, Digitization, Artificial Photosynthesis, Cosmic Perspective) - those
sentences are historical claims that stay true wherever the arrows go.

## Buildings

Costs: the house table at each technology's cost_col (x1 / x2 / x6), space buildings too (R8-B13). Earth buildings
`iHurryCostModifier` 100, the two space buildings 10000 (all seven Sol categories, as round 7's TJ `SOL_WIDE`).

| name | class | tech | cost | effect | gates |
|---|---|---|---|---|---|
| Khipu House | REG | Census | 200 | +1 production, +1 gold, -5 percent maintenance | Town Hall / City Council / Metropolitan Administration |
| Palermo Stone | WW | Census | 1200 | +2 percent gold in all cities, +2 culture (doubles), Statesman 2, tourism 2 | pop 4, Khipu House |
| Governor's Residence | REG | Provincial Administration | 261 | -10 percent maintenance, +1 culture, rev index -5 | Courthouse |
| Post House | REG | Provincial Administration | 261 | +10 percent trade route yield, +2 espionage; obsolete with Telegraph | Roads or Paved Roads; Horse, Camel or Donkey |
| Persepolis Fortification Archive | WW | Provincial Administration | 1566 | every Post House +1 gold, +3 culture (doubles), education 5, Statesman 2 | pop 4, Post House |
| Muniment Room | REG | Chancery | 380 | +2 culture, +1 espionage, crime -10, education 2 | Scrolls, Paper or Books |
| Archive of the Crown of Aragon | WW | Chancery | 2280 | -20 percent anarchy (player: `CvPlayer.cpp` 7514), +4 culture (doubles), +3 espionage, education 10, Statesman 2 | pop 6, Muniment Room |
| Legation | REG | Resident Embassies | 440 | 2 Envoy slots, +2 espionage, +1 culture | Paper or Books |
| Audience Hall | REG | Resident Embassies | 440 | +3 culture, +1 happiness, tourism 2 | Palace, Forbidden Palace or Governor's Residence |
| Diplomatic Academy of Vienna (`BUILDING_HZ_CAPSTONE_SEAL`) | NW capstone | Resident Embassies | 880 | every Legation +1 culture +1 espionage, every Governor's Residence +1 gold +1 culture; +3 culture, education 10, Statesman 2; `PROMOTION_HZ_TRADITION_SEAL` (block before MapCategoryTypes, `USE_TRADITION = True`) | 3 Legations + 2 Governor's Residences in the empire (neither obsoletes) |
| Conference Hall | REG | International Organizations | 870 | 1 Envoy slot, +3 culture, +10 percent foreign trade route yield, tourism 2 | Legation or Audience Hall |
| Pavillon de Breteuil | WW | International Organizations | 5220 | +3 percent production in all cities, +5 research, +2 culture (doubles), education 10, Great Scientist 2 | pop 8, Conference Hall |
| Citizen Service Center | REG | E-Government | 2005 | -10 percent maintenance, +3 gold, crime -5 | Computers, power |
| Estonian Data Embassy | WW | E-Government | 12030 | -10 percent maintenance in all cities (player), +6 espionage, espionage defence 20 here, Statesman 2 | pop 10, Citizen Service Center, power |
| Resource Rights Registry | REG, space | Commons Governance | 4655 | +5 percent production, +4 gold, +1 happiness, crime -10 | - |
| Federal Delegation | REG, space | Interplanetary Federalism | 9455 | 2 Envoy slots, +2 happiness, -15 percent maintenance, +5 culture, rev index -10 | - |

Quotas (guide 4.1, T = 8): 10 / 5 / 1, met exactly; every technology unlocks an ordinary building; no unit (no seal
technology plainly brings one the AI could use; the mod's diplomat units are in an unloaded WIP module). Envoy slots on
three buildings (Legation 2, Conference Hall 1, Federal Delegation 2). No Preparedness (not one of the five threads).
Envelope: compared with Taxperson, Seal Maker, Treaty Archive, Citizen Registry (Ancient/Classical), Courthouse, Merit Roll
Office, Officium, Chancellor's Office, Steward's Office, Assize Court (Classical/Medieval), Consular Office, Post Office,
Tax Office (Renaissance), Time Service Office (Industrial), Data Protection Office, Launch Licensing Office, Digital
Offices (Information), Orbital Arbitration Court, Colony Ombudsman Office, Habitat League Chamber (space); wonders with
Ctesibius, Treaty of Kadesh, Royal Road, Imperial Examination Hall, Domesday Book, Westminster Hall, Greenwich,
Project Cybersyn and the global-yield wonders Haber-Bosch / Dinorwig. Where unsure I stayed at or below the comparison.

Design decisions:
* Capstone on Resident Embassies (4th of 8): a school of diplomats crowns statecraft and feeds the Concord's School of
  Interplanetary Envoys (batch DC already names it in its pedia). It must not sit later than Commons Governance (the
  station's technology) - the checker enforces it. Display name kept: an academy and public body of long standing
  (DECISIONS rule 2); its pedia covers the 1754 Oriental Academy.
* "Public Service Hall" (a living Georgian agency's name) was renamed **Citizen Service Center** (rule 2); its pedia
  still uses Georgia's halls as the example.
* Overlaps handled: batch ZF tells Macartney's embassy (Resident Embassies story) - the Audience Hall pedia uses the
  Magnaura, the presentation of credentials, the 1768 duel and the Vienna ranking of 1815 instead; ZF's Toerbel story
  is not told here. Batch DC's Habitat Legation pedia uses the "last legations" facts - my Legation pedia stops at 1893.
* "Estonian Data Embassy" and not "Data Embassy": the live NW "Digital Embassy" (an intelligence building) is too close.
  "X-Road" was not used as a name: it is a registered trademark of Estonia's RIA (Wikipedia, X-Road).
* Post House obsolete with the Telegraph (relay couriers ended with it, as the Royal Road WW does); its road gate lists
  Roads and Paved Roads because Roads is replaced by Paved Roads.
* Not built (owned elsewhere or live): Peace Palace (TJ), Royal Road and Domesday Book (HC), National Census, National
  Archives, National Courier System, United Nations, Behistun Inscription (live core WW), Ambassador's House.

## Re-home proposals (rehome_CD.tsv)

`tools\rehome_check.py` only knows the round-7 plan; I ran it unchanged with `HZ_R7_DIR` pointing at a scratch copy of
`content\r7` whose `TECH_PLAN_R7.tsv` and `weave\columns.tsv` were the round-8 files (08:44) - read-only, the tool's
model cache does not depend on the plan.

| type | old -> new | verdict |
|---|---|---|
| BUILDING_CHANCELLORS_OFFICE | Parliaments col 48 -> Chancery col 49 | SAFE-LATER, nothing stranded (still needs King's Council and Monarchy/Feudal) |
| BUILDING_DIGITAL_VOTING | Direct Merchandising col 93 -> E-Government col 89 | SAFE-EARLIER (still waits for Blockchain Authentication, 90.5) |

Considered and not proposed: National Census -> Census (SAFE-EARLIER, but it is the modern national census and waits for
a Post Office, column 55: a Renaissance building on an Ancient technology); Ambassador's House -> Resident Embassies
(SAFE-LATER but 18.5 columns later and the end of the Negotiator's Hut chain); Digital Embassy (an intelligence NW);
Colony Governance's Sol Assembly / Sol Administration Uplink / Habitat League Chamber / Tether Commons (the Concord's
ground, batch DC).

## Quotations (all read at the source given)

* Census - Luke 2:1, King James Version: "And it came to pass in those days, that there went out a decree from Caesar
  Augustus, that all the world should be taxed." (kingjamesbibleonline.org, Luke 2:1).
* Provincial Administration - Herodotus 8.98, trans. A. D. Godley (1920): "These are stopped neither by snow nor rain nor
  heat nor darkness from accomplishing their appointed course with all speed." (Perseus, text 1999.01.0126).
* Chancery - Latin proverb: "Verba volant, scripta manent: spoken words fly away, written ones remain." (Wikipedia,
  "Verba volant, scripta manent", translation as given there; citing Wood, Dictionary of Quotations, 1893).
* Resident Embassies - Sir Henry Wotton: "An ambassador is an honest man sent to lie abroad for the commonwealth."
  (Reliquiae Wottonianae, 1651; written in Fleckamore's album, 1604 - Wikiquote, "Henry Wotton", sourced entry).
* International Organizations - Treaty of Bern (9 October 1874), Art. 1, US translation (Bevans): "The countries between
  which the present treaty is concluded shall form, under the title of General Postal Union, a single postal
  territory..." (Wikisource, "Treaty of Bern").
* E-Government - Norbert Wiener, The Human Use of Human Beings (1950), pp. 17-18: "To live effectively is to live with
  adequate information." (Wikiquote, "Norbert Wiener").
* Commons Governance - Elinor Ostrom, Nobel lecture, AER 100 (2010), pp. 435-436: "...a core goal of public policy should
  be to facilitate the development of institutions that bring out the best in humans." (nobelprize.org PDF, read).
* Interplanetary Federalism - James Madison, Federalist No. 14 (30 November 1787): "...the natural limit of a republic is
  that distance from the centre which will barely allow the representatives to meet as often as may be necessary for
  the administration of public affairs." (Avalon Project text, read).

## Sources of the facts (English Wikipedia unless noted, read 2026-11-15)

Census (Egypt cattle count every two years in the Old Kingdom; Han census AD 2: 57,671,400 people, 12,366,470
households; Roman census every five years, Servius Tullius tradition), Cattle count (years named after the count; Palermo
Stone: every second year), Hukou system (Shang Yang's baojia groups, 4th century BC), Quipu (Wari, Inca, decimal knots,
census, mita, "infants to old blind men over 80", Spanish officials relied on khipu for tribute disputes, many destroyed),
Palermo Stone (43.5 cm, c. 2450 BC, Fifth Dynasty, to Neferirkare, Nile heights, taxation; bought 1859 by Guidano; given
19 October 1877; Cairo and London fragments), Tiglath-Pileser III (745-727 BC, annexation, centralization), Satrap
(viceroys in the king's name; Darius fixed organization and tribute), Chapar Khaneh (stations a day's ride apart,
Susa-Sardis in about nine days vs about ninety on foot), Herodotus 8.98 (torch race), Cursus publicus (Augustus;
messages, officials, taxes; mutationes and mansiones; late-antique costs on the provincials), Commandery (China) (36
commanderies, two-tier), Roman province (Sicily, quaestor then praetors, 241/227 BC), Praetorium (governor's residence),
Persepolis Administrative Archives (1933-34, Oriental Institute, north-east corner of the terrace, doorways bricked up,
509-493 BC = years 13-28 of Darius I, Elamite over 15,000, Aramaic under 1,000, commodities and recipients, loan 1935),
Chancery (medieval office) (cancelli; English chancery, Great Seal, Charter Rolls 1199, Patent 1201, Close 1204; papal
Chancery of Apostolic Briefs), Charter roll (fee book under Hubert Walter), Zhongshu Sheng (drafting edicts from Cao Wei),
Niccolo Machiavelli (second chancery 1498-1512), Muniment (munimentum; Exchequer chest; Dunster Castle, Luttrell),
Archive of the Crown of Aragon (1318, James II, Liber feudorum maior, over a thousand documents from the 9th century,
new building in the 1990s), Diplomacy (Milan's representative in France 1455, refusal to host; credentials ceremony from
Italy), Relazione, Alberico Gentili (1584 Mendoza consultation, De legationibus 1585), YS notes (Tranchedini, Bodleian /
Duranti), Legation, Diplomatic rank (1815 Vienna ranks, 1818 ministers resident, the 1768 duel, precedence by date of
credentials), Magnaura (receptions of ambassadors, Throne of Solomon automata), Diplomatic Academy of Vienna + German
Wikipedia "Diplomatische Akademie Wien" (1 January 1754 Maria Theresa, Consular Academy, 1920-38, closed after the
Anschluss, refounded 1 June 1964 by Kreisky, first students 11 January 1965 in the Theresianum, seal), International
Telecommunication Union (Paris, 1 March - 17 May 1865, 20 states, first permanent international organization), Universal
Postal Union (Treaty of Bern 9 October 1874, 21 countries, flat rate, von Stephan, renamed 1878), Metre Convention (20 May
1875, 17 states, BIPM, 1889 prototypes), Permanent Court of Arbitration (1899), Pavillon de Breteuil (Gobert, 1672,
Trianon de Saint-Cloud, 1870 damage, BIPM since 1875, kilogram standard until 20 May 2019), X-Road (RIA, 2001,
distributed design, trademark), E-Estonia, Estonian identity card (28 January 2002), Electronic voting in Estonia (2005
municipal, first legally binding national internet elections), Aadhaar (1.383 billion holders, October 2024), Public
Service Hall (2011, up to 400 services, the three service areas, most demanded services), Data embassy (2007
cyberattacks, MoU 14 November 2016, agreement 20 June 2017, ratified 2018, list of registers), Tragedy of the commons
(Hardin 1968, Science), Elinor Ostrom (Governing the Commons 1990, cases, eight design principles incl. monitoring and
graduated sanctions, Nobel 2009 first woman), Artemis Accords (13 October 2020; extraction not in itself appropriation;
safety zones), Registration Convention (adopted 1974, in force 1976, orbits reported), Charles Cockell (three edited
volumes 2015-2016 on liberty, dissent, governance; no names of living persons in the texts), Federalist No. 14 (Avalon).
Great people: the Wikipedia articles of each (dates in gp_names_CD.tsv).

## Doubts and notes for the coordinator

* Census: the plan's name "Census" is near the live event title "The Census" (batch EE) - a different kind; names_r8
  lists it as fixed by the plan, nothing to do in this batch.
* The scout's title "The Institutions of Extraterrestrial Liberty, 2022" is wrong (the 2022 book is "Interplanetary
  Liberty"); the pedia names neither.
* Not separately verified (kept general or physics): light time Earth-Mars about 3 to 22 minutes and Saturn over an hour
  (from orbital distances); Swiss cantons and the United States as federations; "the Oriental Academy taught the
  languages of the East for the Habsburg service" (from its name, Akademie fuer Orientalische Sprachen); that Georgia's
  first hall opened in 2011 (the agency was formed in 2011 - the text says "created its agency in 2011").
* Balance: Palermo Stone's +2 percent gold empire-wide is Ancient-early; Domesday Book (Medieval) gives +3. Pavillon de
  Breteuil's +3 percent production everywhere is below Dinorwig's 5 (Information).
