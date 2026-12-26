# Round 7 "Tapestry" - independent balance and consistency review of the buildings and wonders

Reviewer: independent agent, 2026-11-14. Read-only: no batch file was changed. Scope: the 308 `BuildingInfo` entries staged in
TL TH TN TC TK TQ TM TS TJ TP TA TF TG TW TU TB TE TO TD TR (201 ordinary, 88 World Wonders, 19 National Wonders), measured
against the live game as `survey\c2c_model.py` loads it today (5,936 buildings; 4,039 buildable, tech-gated, non-special
ones used as comparables; rounds 1-6 count as live). Scripts and tables: `HZ\content\r7\review\` (see the end).

Columns are the plan's `cost_col` (house cost table); "live" = live buildings whose PrereqTech has that era / column.
Flags in the tables come from scripts; every finding below was then read by hand in `dump_all.txt` / `dump_wonders.txt`.

## (a) The round as a whole - era table

Ordinary buildings: sum over EVERY new ordinary building of the era (what one city gets if it builds all of them) / the
same sum over every live ordinary building of that era. E = Earth, S = space. Bold = new is at least a quarter of live
(or live has none) and at least 2 in size. Properties are per turn (crime, disease, air pollution: negative is good).

| era | n | food | prod | gold | res | cult | prod% | gold% | res% | happy | health | GPP | routes | slots | crime | disease | educ | airpol |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Pre E | 2/375 | 0/175 | 0/129 | 1/216 | 0/33 | 1/270 | 0/10 | 0/1 | 0/1 | 0/165 | 0/65 | 0/108 | 0/55 | 0/3 | 0/-42 | 0/-38 | 0/31 | 0/4 |
| Anc E | 23/376 | 6/196 | 5/54 | 14/328 | 3/26 | 11/172 | 0/25 | 0/3 |  | 1/63 | 4/51 | 1/1 | 0/2 | 0/32 | **-13/-19** | -10/-45 | 6/57 | 3/-24 |
| Cla E | 14/170 | 0/76 | 0/35 | 11/109 | **8/24** | 7/77 | 0/25 | **15/2** | 0/2 | 2/54 | 3/26 | 1/4 | 0/6 | 1/33 | 0/-50 | -5/-44 | 17/98 | 0/-32 |
| Med E | 23/101 | 2/25 | **6/24** | **24/19** | 7/44 | 8/49 | 5/75 | 0/-4 | 0/-4 | **5/-8** | 1/-12 | 0/1 | 0/6 | **9/21** | -25/-142 | **-58/4** | **25/100** | **8/5** |
| Ren E | 32/137 | 2/30 | **8/21** | **28/69** | 21/278 | 12/238 | 10/55 | 1/7 | 0/3 | 6/54 | -2/7 | 2/4 | **2/2** | **8/30** | -2/-117 | -15/-65 | **54/156** | **13/22** |
| Ind E | 36/226 | 1/123 | 14/196 | 16/424 | 35/149 | 13/268 | **30/110** | **7/-6** | **5/3** | 2/89 | **6/19** | 1/3 | 0/9 | 11/58 | -14/-141 | **-110/-172** | **77/240** | 10/110 |
| Ato E | 22/309 | 7/196 | 4/229 | 2/150 | 41/208 | 11/211 | 10/140 | 0/7 | **5/-8** | 6/117 | 4/-34 | 0/1 | **3/11** | **14/48** | -27/48 | -4/-132 | 34/147 | 15/185 |
| Inf E | 17/218 | 4/181 | 16/625 | 20/578 | 22/285 | 12/237 | 10/135 | 0/6 | 0/1 | 3/62 | 5/55 | 1/3 |  | 2/49 | -5/-146 | -15/-168 | 18/162 | -5/-228 |
| Inf S | 1/0 |  |  | 5/0 |  |  |  |  |  | 1/0 |  |  |  |  | -20/0 |  |  |  |
| Nan E | 7/219 | 0/793 | 3/799 | -39/1148 | 34/654 | 0/535 | 0/300 | 0/18 | 0/9 | 1/221 | 5/234 | 0/3 | 0/8 | 2/52 | 0/-178 | -25/-250 | 19/350 | -60/-325 |
| Nan S | 10/218 | 8/418 | 58/1808 | 50/6753 | 27/6652 | 0/345 | 0/1250 | 0/80 | 0/60 | 2/62 | 7/120 | 0/6 | 1/33 | 2/55 | 0/-95 | -15/-129 | 0/27 | 0/-48 |
| Tra E | 1/144 | 0/86 | 30/883 | 5/518 | 5/710 | 0/502 | 0/305 | 0/4 | 0/-14 | 0/127 | 0/153 | 0/1 | 0/5 | 0/65 | 0/-850 | 0/-582 | 0/399 | 3/-648 |
| Tra S | 6/276 | 0/1319 | 55/4037 | 30/12679 | 65/10513 | 0/980 | 10/1375 | 0/35 | 0/120 | 0/134 | 5/167 | 0/10 | 1/20 | 3/75 | 0/-210 | 0/-135 | 0/38 | -40/-82 |
| Ste S | 7/231 | 110/11585 | 0/7478 | 60/14398 | 60/11979 | 15/1889 | 0/1940 | 0/40 | 20/180 | 2/128 | 3/49 | 0/10 | 3/23 | 10/104 | 0/-360 | 0/-50 | 15/100 | 0/-85 |

World Wonders: new WW / live WW (+ new National Wonders), same sums.

| era | n | food | prod | gold | res | cult | prod% | gold% | res% | happy | health | GPP | routes | slots | crime | disease | educ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Anc E | 13/56 | 0/2 | 0/8 | **9/13** | **3/6** | 35/218 |  |  | 0/27 | 0/9 | **3/6** | 22/94 | **4/3** | 2/17 | 0/-10 | **-10/0** | **18/52** |
| Cla E | 7/68 | 0/6 | 0/5 | 3/-20 | 9/72 | 21/282 | 0/25 | 0/39 | 0/70 | 0/32 | 2/12 | 14/121 | **2/4** | 0/42 | **-15/0** | 0/-100 | **43/107** |
| Med E | 10/56+1 | 0/7+3 | 0/3 | **10/0+4** | 11/51 | 41/261+2 | 0/45 | 0/22 | 0/117 | 0/7 | 0/3 | 20/112+2 | **3/9** | **6/24+2** | **-20/-40** | **-50/-40** | **45/123** |
| Ren E | 18/59+9 | 0/3 | **7/0** | 14/-60+6 | **31/114+19** | 55/223+19 | **10/20** | 0/40 | **10/22** | 0/14 | **3/5** | **38/101+15** | **3/4** | 4/47+5 | 0/10 | **-15/-20** | 43/221+68 |
| Ind E | 16/57+6 |  | **10/25** | **7/18** | **57/42+8** | 40/248+17 | 0/65 | **25/17** | **25/25** | 2/10 | 0/-3 | **31/109+7** | 0/3 | **8/21+7** | 0/-175 | **-50/-40** | **92/38+36** |
| Ato E | 12/97+1 |  | 0/28 | **28/-41** | 20/370+6 | 44/391 | 0/25 | 0/186 | **40/0** | 0/45 | **4/-3** | 27/157+2 | **2/4** | 10/56+2 | 0/50 | -5/0 | **62/73+10** |
| Inf E | 4/60 | 0/11 | **6/14** | **10/-30** | 20/760 | 10/128 |  |  |  | 1/4 | -2/4 | 9/39 | 0/1 | 1/15 | 0/-25 |  | **30/86** |
| Nan S | 2/9 | **15/0** | **40/50** | 50/4115 |  | **40/150** |  | 0/25 |  | **2/3** | 0/2 | **2/0** | 1/4 |  |  | 0/-15 |  |
| Tra S | 4/32 | **60/75** | 60/530 | 0/4220 | 0/2640 | 130/630 |  | 0/25 | 0/15 | 0/6 | 0/4 | **6/7** | 0/3 | 0/8 | 0/-10 | 0/-10 |  |
| Ste S | 2/54 | 60/4770 | 0/1058 | 0/4180 | 0/79525 | 70/950 |  |  | 0/40 | **2/0** | **4/3** | 0/4 | 0/2 | 0/2 | 0/-20 | 0/-10 |  |
| Nan/Ste E | National Wonders only: Nan +25 res +10 cult; Ste +30 res +15 cult (the TO / TD capstones stand on Earth) | | | | | | | | | | | | | | | | |

Reading. Across the board the round adds 6 to 15 percent to what the live ordinary buildings of an era give: modest.
Where it adds more than a quarter, and who carries it:
- **Classical gold% 15 vs 2**: Opal Cutters +10, Citizen Registry +5 (finding 2).
- **Medieval gold 24 vs 19** (thinly spread: Clothier's House 3, Rum Distillery 3, Hawala Office 3, Finery Forge 3,
  Camphor Still 3, ten more at -2 to +2) and **disease -58 vs +4** (Lazar House -30, Infirmary -20; finding 6).
- **Renaissance trade routes 2 vs 2** (Consular Office, Canal Basin; finding 5), production 8 vs 21 (Coke Ovens,
  Ropewalk, Engine House: flat, fine).
- **Industrial production% 30 vs 110** plus Substation's powered +10 (Factory Time Clock 15, Dynamo Works 10, Mica 5;
  finding 3); **disease -110 vs -172** (Isolation Hospital -40, Vaccination Station -30, Board of Health -20).
- **Industrial wonders' research 57 vs 42**: seven research wonders in eight columns (Radium Institute 12, Humboldt 10,
  Difference Engine 8, Pasteur 8, Monaco 8, Greenwich 6, Greenford 5) plus Royal Institution +15% and Difference Engine
  +10%. Each is inside the live envelope; together the Industrial era gains a research-wonder cluster. No change proposed,
  but the coordinator should know it.
- Atomic wonders' research% 40 vs 0 in the era sum (Berkeley 20, Teddington 10, Cologne 10) - live has Edison's Workshop
  +25 at c68 and Leonardo's +25, so this is within the envelope.
- Global per-building commerce (not in the tables): see finding 1.

## (b) Findings, ranked by how much they matter in play

**1. The capstone National Wonders are 2 to 5 times the live National Wonder pattern.** Live Earth NWs up to column 100
pay at most +3 per city through `GlobalBuildingExtraCommerces` (National Census +3 gold, Time Zones +3 gold,
Kunstkammer +2 research). The round-7 capstones pay, in a city that has all their target buildings:
`BUILDING_HZ_FREIBERG_MINING_ACADEMY` +14 research (7 types x 2, c59), `BUILDING_HZ_ROYAL_EXCHANGE` +11 gold (c51),
`BUILDING_HZ_LES_HALLES` +11 gold (c49), `BUILDING_HZ_INNS_OF_COURT` +9 (c55), `BUILDING_HZ_INSTITUT_DE_FRANCE` +8 (c57),
`BUILDING_HZ_ROYAL_AGRICULTURAL_COLLEGE` +8 (c65), `BUILDING_HZ_INSTITUTION_OF_ELECTRICAL_ENGINEERS` +8 (c68),
`BUILDING_HZ_TRINITY_HOUSE` +7, `BUILDING_HZ_STATIONERS_HALL` +7; the others 3-6. The Purse buildings available by c55 already give the Royal Exchange
+7 gold per city: with 20 cities about +140 gold in the Renaissance for an 820-hammer building.
Proposal: in these nine NWs set every `CommerceChanges` value of 2 inside `GlobalBuildingExtraCommerces` to 1
(Freiberg 14 -> 7, Royal Exchange 11 -> 7, Les Halles 11 -> 8, Inns of Court 9 -> 6, RAC 8 -> 5, IEE 8 -> 5,
Institut 8 -> 7, Trinity House 7 -> 4, Stationers' Hall 7 -> 5). Keep the rest; the pattern (a thread's buildings pay
more everywhere) is right, the size is not.

**2. Commerce percent modifiers on ordinary Earth buildings, a style the live game no longer uses.** Every live ordinary
Earth building gives at most +1% commerce (Bank +1, Stock Market +1, Trading Post +1; the single +2 is Blockchain at c93).
Round 7 adds, never obsolete: `BUILDING_HZ_OPAL_CUTTERS` gold +10% (c33), `BUILDING_HZ_ULTRAMARINE_GRINDER` culture +10%
(c51), `BUILDING_HZ_CITIZEN_REGISTRY` gold +5% (c38), `BUILDING_HZ_TIME_SERVICE_OFFICE` gold +5% (c68),
`BUILDING_HZ_RESEARCH_SEMINAR` research +5% (c62), `BUILDING_HZ_RADIO_TIME_STATION` research +5% (c79),
`BUILDING_HZ_DISPLAY_WINDOWS` gold +2% (c64). Classical ordinary gold% becomes 15 against 2 for the whole live era.
Proposal: `CommerceModifiers` value -> 1 in all seven, and add +2 of the same commerce to `CommerceChanges` where the
building has no flat commerce of that kind (Opal Cutters gold 1 -> 3, Ultramarine Grinder culture 0 -> 2, Research
Seminar research +2, Radio Time Station research +2).

**3. Never-obsolete production percent stacked on the Forge -> Foundry -> Factory line.**
`BUILDING_HZ_FACTORY_TIME_CLOCK` +15% production (needs a Factory; as large as a Forge, cost 800),
`BUILDING_HZ_DYNAMO_WORKS` +10% production plus +3 flat plus +2 with Electricity, `BUILDING_HZ_SUBSTATION`
`PowerYieldModifiers` +10% production +5% commerce in every powered city; with Coke Ovens / Water-Blown Furnace /
Mica / Radio Time Station / Inland Dry Port +5% each, an Industrial-Atomic city gains about +60% production that never
obsoletes (live Industrial ordinary total: 110). Proposal: Factory Time Clock `YieldModifiers` P 15 -> 5;
Dynamo Works P% 10 -> 5; Substation `PowerYieldModifiers` [0,10,5] -> [0,5,0].

**4. `BUILDING_HZ_ADAMS_POWER_PLANT` hands every city on the continent a free Substation** (`FreeAreaBuilding`): +10%
production +5% commerce in each powered city, +1 gold +1 research in each through the IEE capstone, and it fills IEE's
own "2 Substations" requirement for free. Only three live buildings use `FreeAreaBuilding` (Grand Central Station,
Three Gorges Dam, Maginot Line), all with one-city-style benefits. Proposal: replace `FreeAreaBuilding` HZ_SUBSTATION by
`GlobalBuildingProductionModifiers` HZ_SUBSTATION 100 (Substations build twice as fast everywhere); if the free building
stays, at least apply finding 3 to the Substation.

**5. Renaissance ordinary trade routes double.** `BUILDING_HZ_CONSULAR_OFFICE` (+1, c55) and `BUILDING_HZ_CANAL_BASIN`
(+1, c55) give +2 trade routes per city; all live Renaissance ordinary buildings together give 2, and live Earth ordinary
`iTradeRoutes` otherwise starts in the Atomic era. Proposal: Consular Office `iTradeRoutes` 1 -> 0 (keep its +10%
foreign trade); Canal Basin keeps its route (a canal is trade).

**6. Disease cuts: Medieval lazar house at Renaissance strength, Industrial stack at 64% of the live era.**
`BUILDING_HZ_LAZAR_HOUSE` -30 disease/turn at c45 equals the live Surgeon's Office at c58 (live c46 Doctor's Office: -20);
with `BUILDING_HZ_INFIRMARY` -20 the Medieval round adds -58 where every live Medieval ordinary building nets +4.
Industrial: `BUILDING_HZ_ISOLATION_HOSPITAL` -40, `BUILDING_HZ_VACCINATION_STATION` -30, `BUILDING_HZ_BOARD_OF_HEALTH` -20
(-110 vs live era -172), on top of the wonders Mansuri Bimaristan -50 and Pasteur Institute -50.
Proposal: Lazar House -30 -> -15; Isolation Hospital -40 -> -25; Vaccination Station -30 -> -20.

**7. Doubles with live or re-homed content (the guide: "when you re-home a thing, do NOT also create a new building for
the same subject").**
- `BUILDING_HZ_DIAGNOSTIC_IMAGING_CENTER` (TM, Medical Imaging) is the live MRI Lab, which TM itself re-homes to Medical
  Imaging: same profile (health 1-2, -10 gold +5 research, a Doctor, disease -10/-15, power, Computers, needs a Hospital).
  Proposal: `PrereqInCityBuildings` [MRI_LAB] instead of the Hospital Or-list, and `iHealth` 2 -> 1, so it reads as the
  MRI Lab's extension; or drop it (the re-homed MRI Lab already gives the technology its unlock).
- `BUILDING_HZ_AMMONIA_SYNTHESIS_PLANT` (TF, Nitrogen Fixation) is the Haber-Bosch process, whose wonder
  `BUILDING_HZ_HABER_BOSCH_WORKS` TF re-homes to the same technology, and it yields FERTILIZERS like the live Fertilizer
  Plant (re-homed to Mineral Fertilizers) and TR's Guano Depot. Proposal: remove its `ExtraFreeBonuses` FERTILIZERS; keep
  gold and military production (ammonia -> nitrates -> explosives is its own reason).
- `BUILDING_HZ_HACKERSPACE` (TU, c90) is the live Makerspace (c91). Proposal: re-theme the subject (keep the numbers) or
  re-home Makerspace to Open Knowledge and drop Hackerspace.
- `BUILDING_HZ_ROPEWALK` (TQ) makes ROPE, which the live Roper (from c5, obsolete only at Rapid Prototyping) and
  Factory (Rope) already supply. Proposal: remove its `ExtraFreeBonuses` ROPE.
- `BUILDING_HZ_INTERNATIONAL_RICE_RESEARCH_INSTITUTE` gives `iGlobalPopulationChange` +1, exactly what the live
  `BUILDING_HZ_C4_RICE_PROJECT` (round 1) gives for IRRI's own C4 rice programme. Proposal: replace
  `iGlobalPopulationChange` 1 by `iGlobalHealth` 1.
- Same-subject pairs on one technology, lower priority: `BUILDING_HZ_WATER_MASTERS_CLOCK` + re-homed Waterclock (Water
  Clocks); `BUILDING_HZ_CARAVANSERAI` (+10% routes) + re-homed Caravan Post (+12% routes) (Caravan Trade);
  `BUILDING_HZ_SEED_BANK` + re-homed Svalbard Global Seed Vault; `BUILDING_HZ_DIRECT_AIR_CAPTURE_PLANT` + re-homed Gigaton
  Air Capture; `BUILDING_HZ_DISCOTHEQUE` = a live Night Club and `BUILDING_HZ_SWING_BALLROOM` next to Dance Hall / Ballroom
  (a nightlife city stacks +6 happiness). Proposal for the last two: `iHappiness` 2 -> 1 each; the others: accept, or
  require the re-homed building in the city (`PrereqInCityBuildings`) so each reads as its extension.

**8. Weak wonders.** By a crude common score (flat yields, commerce, modifiers at an era base, happiness, health, GPP,
routes, free specialists) the median new WW sits at the 57th percentile of live WWs within 3 columns - fine. At the
bottom, after reading each by hand (effects the score misses, such as Medici's +50% foreign trade, IRRI's +1 population,
Ribeira's naval production, were counted):
`BUILDING_HZ_PALAZZO_SAN_GIORGIO` (11th percentile): -5% maintenance everywhere + 3 culture for 2,460 hammers, the same
-5% the live Royal Road gives at c33 - proposal `iGlobalMaintenanceModifier` -5 -> -10.
`BUILDING_HZ_HOLKHAM_HALL` (18th): only +50% build speed for two thread buildings + 4 culture - proposal add
`YieldChanges` food +3 (the improved herd) and `iHealth` +1.
`BUILDING_HZ_ETHER_DOME` (23rd): proposal add `iHealth` +2 to its own city. No World Wonder is weaker than an ordinary
building of its own thread once the uncounted effects are read.

**9. Continuous population gate on wonders that feed or heal** (ROUND3 rule: "never put iPrereqPopulation on anything
that feeds or houses people"): `BUILDING_HZ_IFUGAO_RICE_TERRACES` (food per hill, pop 3), `BUILDING_HZ_QANAT_OF_GONABAD`
(food, health, food kept; pop 4), `BUILDING_HZ_CLOACA_MAXIMA` (health + area health; pop 5), `BUILDING_HZ_GROOTE_SCHUUR_HOSPITAL`
(health 4; pop 7), `BUILDING_HZ_MANSURI_BIMARISTAN` (global health switches off when the host city dips; pop 7).
Proposal: replace `iPrereqPopulation N` by `ConstructCondition` `<Greater><AttributeType>ATTRIBUTE_POPULATION</AttributeType><Constant>N-1</Constant></Greater>`
(the form TH, TB and TO already use).

**10. `BUILDING_HZ_ROPEWALK` puts flammability in as a per-turn source** (`PropertyManipulators` FLAMMABILITY +3 every
turn), where every live Earth building gives flammability as a static `<Properties>` value (Forge 10, Foundry 20,
Factory 5) and the only two live per-turn flammability sources are negative space buildings. Effect size UNVERIFIED (I
did not trace the property decay). Proposal: move it to `<Properties><Property>PROPERTY_FLAMMABILITY 3`.

**11. `BUILDING_HZ_LINNEAN_SOCIETY` (TB capstone) needs one Root-Cutter's Garden and one Herbarium** (1 and 1 on every
map size), where every other Earth capstone asks 2-3 + 1-2. Proposal: `iNumBuildingNeeded` 3 and 2.

**12. Small text/consistency items.** WITHDRAWN when applying (see "Applied"): the Universal Constructor's "a moon, a
planet or an asteroid" is correct - asteroid surfaces carry MAPCATEGORY_JOVIAN (`TERRAIN_ASTEROID_SURFACE` in
`Assets\Modules\Pepper2000\P2K_CIV4TerrainInfos.xml`: SOLAR_SYSTEM + JOVIAN), and the Seed Factory lists JOVIAN. Five space buildings are priced above the house table (Pulsar Timing Station 6,155 vs 5,055,
Radiation Repair Ward 5,255 vs 4,145, Orbital Arbitration Court 4,555 vs 2,505, Bundle Relay Station 5,055 vs 3,975,
Powersat Assembly Yard 4,755 vs 3,805): allowed (ROUND3: the table binds Earth buildings), but the Orbital Arbitration
Court is 1.8x - check it is meant.

## (c) The usual balance breakers - complete lists (one line each; "ok" = judged fine)

Free buildings
- `EDWIN_SMITH_PAPYRUS` (WW c27) FreeBuilding Iatreion in every city (Iatreion: +1 health, -5 disease; obsolete at Anesthesia) - ok, strong for c27 but self-limiting.
- `UNIVERSAL_CONSTRUCTOR` (WW c121) FreeBuilding Seed Factory in planet/moon colonies - ok.
- `ADAMS_POWER_PLANT` (WW c68) FreeAreaBuilding Substation - finding 4.

Free bonuses (`ExtraFreeBonuses`; live WWs go up to 6)
- WW: Jingdezhen Porcelain 3; Bayan Obo Rare Earth Minerals 4; Kolossi Sugar 2; Greenford Dye 2; Chincha Fertilizers 2;
  Sar-i Sang Lapis 2; Tranquillity Helium-3 2; Whipple Water Ice 2 + Organic Volatiles 1; Statite Power Constellation
  Beamed Power 3 - ok.
- Ordinary (producers, 1 each): Polyester Plant Cloth; Precision Fermentation Milk; Calculating Machine Works
  Calculators; Ropewalk Rope (finding 7); Ammonia Synthesis Fertilizers (finding 7); Catom Foundry Claytronic Atoms;
  Electroplating Silver Wares; Battery Cell Plant Electrolytic Cells; Battery Recycling Lithium; Sabatier Rocket Fuel;
  Asteroid Bakeout Water Ice; Cometary Nitrogen Still Fertilizers; Attar Distillery Perfume; Guano Depot Fertilizers - ok.

Free specialists
- `FreeSpecialistCounts` (all WW): Croix-Rousse 2 Artists; Difference Engine 1 Engineer; Pasteur 1 Scientist; Radium
  Institute 2 Scientists; Groote Schuur 2 Doctors; Preservation Hall 2 Artists; Sun Studio 2 Celebrities; Rothamsted 2
  Scientists; St Catherine's 1 Scientist + 1 Priest; Jixia 1 Scientist; Nalanda 2 Scientists; Beagle 1 Scientist - ok.
- `iFreeSpecialist`: Personhood Tribunal (REG c106) 2 - ok (live Town Hall 2, City Council 3, Metropolitan Administration 4).

Free promotions / experience
- Chart House (REG c52) free NAVIGATION1 for ships - ok.
- Sea XP: Canoe House 1, Wayfinders' Lodge 2, Harbor Time Ball 2, Prize Court 2, Ribeira das Naus 2, Trinity House 2,
  Casa de Contratacion 3 - ok (a coastal city stacking all five ordinary ones gets 7 XP; acceptable).
- Recon 3 (Royal Geographical Society), Mounted 2 (Farrier) - ok.

Extra trade routes (`iTradeRoutes`)
- WW: Ypres Cloth Hall 2, Monte Testaccio 2 (live Chichen Itza 2 at the same column), Tabula Peutingeriana 1, Berenike 1,
  Port of Rotterdam 2, Sultan Han 1, Canal du Midi 2, Iron Bridge 1, Nalanda 1, Tranquillity 1, Sar-i Sang 1 - ok;
  the Ancient-Classical window gains 5 routes from 4 wonders against 7 from live wonders of c15-40.
- REG Earth: Consular Office 1 (finding 5), Canal Basin 1, Container Terminal 1, Inland Dry Port 1, Packet Exchange 1 - ok
  except Consular Office. Space: Despun Docking Hub 1, Beamrider Terminal 1, Space Fountain 2, Polesitter Relay 1 - ok
  (live FB space buildings give 2).
- `iCoastalTradeRoutes`: Trinity House 1 - ok.

Maintenance modifiers
- REG: Actuary's Office -5, Trigonometrical Survey Office -8, Counting House -5, Typing Pool -5, Tablet Archive -5,
  Orbital Arbitration Court -5, Polesitter Relay -15 (space; live space -10 to -25) - ok.
- Global: Palazzo San Giorgio -5 (finding 8, too weak rather than too strong).

Other global / empire-wide effects
- `iGlobalPopulationChange`: IRRI +1 (finding 7). `iGlobalHealth`: Mansuri 1, Whipple 2, Vernadsky 2. `iAreaHealth`:
  Cloaca Maxima 1. `GlobalCommerceModifiers`: Tripitaka culture +3, ARPANET research +5 (live Silicon Valley +5).
  `GlobalYieldModifiers`: Dinorwig production +5 (live Haber-Bosch food +5). `iGlobalWarWearinessModifier`: Kadesh -15,
  Chappe -25. `iAnarchyModifier` Munster -25; `iEnemyWarWearinessModifier` Peace Palace +25. `GlobalBuildingProductionModifiers`:
  Home Insurance, Holkham, IRRI, Dudley Castle, Venus Sunshade (+25 to +50% on named buildings) - all ok.
- Empire-wide effects on ORDINARY buildings: none.
- Great-people rate modifiers: Sun Studio +25%, Jixia +15% (WW), Generation School +20% (REG, space; live Habitat League
  Chamber +25) - ok.

Per-citizen tags (all on space buildings, all inside the live range)
- Vernadsky Biosphere food 1.5/citizen (live Tsiolkovsky's Greenhouse 5); Statite Power Constellation production 1.5
  (live Topopolis 1.5, Zero-G Assembly Halls 3); Statite Daylight Array food 0.5; Cometary Nitrogen Still food 0.4;
  Enceladus Abyssal Observatory research 0.5 (live Ring Colleges 1); Spin Nursery health 3% of population - ok.

## (d) Checked and found sound

1. Costs: every Earth building equals the house table at its most advanced required technology (the five with an AND
   tech - Jingdezhen, Piccadilly Lights, Alumina Refinery, Rubber Goods Works, Tabula - are priced at the AND tech's column).
2. Obsolescence: no building obsoletes at or before its own technology; no obsolete tech is unknown or disabled; every
   `PrereqInCity` / `PrereqOr` / `PrereqAmount` name exists, none names another round-7 batch; obsolete prerequisites are
   waived by the engine (CvCity.cpp:2896, 2924), so no requirement becomes impossible; the harbour Or-lists include Port
   and Commercial Port.
3. Resources: every `Bonus` / `PrereqBonuses` / `RawVicinityBonus` is usable by its building's column (manufactured goods
   counted from their auto-built providers); the only later ones are bauxite (Alumina Refinery, which also requires
   Industrialism) and sandalwood (raw vicinity needs no trade technology, CvCity.cpp:20944-20961).
4. Every one of the 141 thread technologies unlocks at least one staged building (ten unlock exactly one building and
   no re-home); every
   capstone has a never-obsolete prerequisite and its counts are 1 on Duel and 1-5 on Huge (TO/TD force no scaling, 2-3).
5. Strategy texts: all 88 WW and 19 NW texts read against their XML; they promise nothing the XML lacks except item 12
   (BuildingHappinessChanges is empire-wide as the texts say: CvPlayer.cpp:7593-7595).

## Files

`HZ\content\r7\review\`: `buildings_r7.tsv` (the table: batch, Type, name, class, tech, era, cost_col, x_new, cost,
house cost, effects, requirements, obsolete), `era_table.tsv` / `era_table.md` / `era_compact.txt` (point 1),
`outliers.txt` (every effect vs the strongest live comparable of its class within 2+ columns), `checks.txt` (costs,
obsolescence, requirement chains, bonuses, unlocks, capstone counts, balance breakers, wonder scores), `doubles.txt` and
`subjects.txt` (name and subject searches), `dump_all.txt` / `dump_wonders.txt` (compact dumps with strategy texts).
Scripts: `r7load.py` (loader, live cache `live_cache.json`), `analyze.py`, `checks.py`, `era_compact.py`, `era_md.py`,
`dump.py`, `doubles.py`, `subjects.py`, `showlive.py`, `keyscan.py`, `tagscan.py`, `carriers.py`, `census.py`.
Rerun: `python analyze.py; python checks.py; python era_md.py` (delete `live_cache.json` after any install).

## Applied (2026-11-14, coordinator's decisions)

All through the generators' tables (`staging\<B>\_work\gen_<b>.py`, TR `tr_table.py`), then generator, verify and
`tools\hz_validate.py` re-run; texts that state an effect, hints and notes changed with the numbers. Snapshot of every
touched file before the first edit: `review\apply\before\<B>\`; the edit scripts: `review\apply\edit_*.py`; logs:
`review\apply\log_before.txt`, `log_after.txt`. No cost, Type or art row changed except the Preprint Server's.

| batch | change | tools at the end |
|---|---|---|
| TG | Freiberg Mining Academy: +2 -> +1 research on its 7 buildings (per city 14 -> 7) | verify 0 FAIL; validate 0 / 0 |
| TP | Royal Exchange +2s -> +1 (11 -> 7); Display Windows 2% -> 1% gold + 2 gold; Palazzo San Giorgio maintenance -5 -> -10 (text: "by a tenth") | 0 problems; 0 / 0 |
| TH | Les Halles: Cold Store, Frozen Food Plant, Precision Fermentation +2 -> +1 (11 -> 8) | 0 problems; 0 / 0 |
| TJ | Inns of Court 2s -> 1 (9 -> 6); Citizen Registry 5% -> 1% gold + 2 gold; Consular Office: trade route removed, foreign trade +10 -> +15% (live ordinary: Commercial Port 15 at c49, Customs Office 20 at c58), text changed | 0 / 0; 0 / 0 |
| TU | Institut de France Philosophical Society +2 -> +1 (8 -> 7); Research Seminar 5% -> 1% research + 2 research; Hackerspace re-themed as `BUILDING_HZ_PREPRINT_SERVER` "Preprint Server" (same numbers; great-person points Great Scientist instead of Great Engineer, the subject's own); Open Encyclopedia now needs it; Open Knowledge text | OK (0 errors); 0 / 0 |
| TF | Royal Agricultural College 2s -> 1 (8 -> 6); Ammonia Synthesis Plant loses Fertilizers; IRRI +1 population -> +1 health everywhere; Holkham Hall +3 food +1 health; Ifugao Rice Terraces one-time population gate | 0 problems; 0 / 0 |
| TE | IEE 2s -> 1 (8 -> 5); Dynamo Works 10% -> 5%; Substation {0,10,5} -> {0,5,0}; Adams keeps the free Substations, its text and hint now say "five percent production" | 0 FAIL; 0 / 0 |
| TQ | Trinity House 2s -> 1 (7 -> 5); Ropewalk: no free Rope, flammability 3 as static `Properties` (the generator learned a `sprops` key); it keeps +2 production and +10% ship production, so no new bonus | 0 problems; 0 / 0 |
| TW | Stationers' Hall 2s -> 1 (7 -> 5) | 0 errors; 0 / 0 |
| TK | Factory Time Clock 15% -> 5%; Time Service Office 5% -> 1% gold (it already had +3 gold); Radio Time Signal Station 5% -> 1% research + 2 research | 0 problems; 0 / 0 |
| TR | Opal Cutters 10% -> 2% gold, gold 1 -> 3; Ultramarine Grinder 10% -> 2% culture + 3 culture | 0 / 0; validate 0 / 0 (it reported 4 warnings before the run, 0 after the regeneration) |
| TM | Lazar House -30 -> -15, Vaccination Station -30 -> -20, Isolation Hospital -40 -> -25 disease; Diagnostic Imaging Center needs MRI Lab or Healthcare Megacomplex (the MRI Lab's replacement, so a replaced lab does not lock it out) and +1 health (was +2); Ether Dome +2 health; Mansuri Bimaristan and Groote Schuur one-time population gate. `verify_tm.py` required `iPrereqPopulation` on every World Wonder: it now also accepts the population `ConstructCondition` | 0 problems; 0 / 0 |
| TA | Cloaca Maxima, Qanat of Gonabad: one-time population gate | 0 errors; 0 / 0 |
| TB | Linnean Society counts 1 + 1 -> 3 + 2 (helper `amounts` takes counts); text and hint say "several" | 0 problems; validate 0 / 1 (the same Svalbard re-home warning as before) |
| TD | nothing: finding 12 withdrawn (asteroids are JOVIAN) | unchanged |

Population gates use the TH/TB form: `ConstructCondition` Greater ATTRIBUTE_POPULATION N-1, i.e. the same size N as the
old `iPrereqPopulation` N, but only while the wonder is built.
Orbital Arbitration Court: NOT changed - `notes_TJ.md` gives the reason: space cities exist only from Nanotech, so the
author priced it in the Nanotech house style for space (4,555) although its technology is in the Information era.
Era table after the changes: Classical ordinary gold% 15 -> 3; Industrial production% 30 -> 15; Medieval disease -58
-> -43; Industrial disease -110 -> -85; Renaissance ordinary trade routes 2 -> 1.

Not done, for the coordinator:
- The guide (batch TY) is generated by `tools\gen_ty.py`, which stops today on a problem that is not from these
  changes ("BONUS_BAUXITE_ORE is listed twice": TG's re-home table has a trade row and a reveal row per bonus). So TY
  still shows the old numbers and links `BUILDING_HZ_HACKERSPACE` (hz_validate on TY: 2 errors; verify_ty: 17 failures,
  12 of them the TG bonus re-homes). It needs a gen_ty run once the duplicate-row question is settled.
- Painted art for the old id exists: `HorizonsDev\art\out\png\hz_hackerspace.png`, `art\out\big\hz_hackerspace.png`,
  and the painter script `art\icons_r7_tu.py` names it; the new row is `hz_preprint_server` (icon).
