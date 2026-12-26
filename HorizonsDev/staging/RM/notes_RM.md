# Batch RM - "the Trek" (round 11 "Grandeur"): colonisation and migration

Author `r11-rm`, 2026-11-28. Generator `_work\gen_rm.py` (ONE table), checker `_work\verify_rm.py`, fact check
`_work\factcheck_RM.md`. Scout page `content\r11\scout\trek.md`.

## 1. The list (written first; every name passed through `names_r11.py --mine RM`: all free)

Technologies (`must` rows of TECH_DRAFT_R11.tsv, batch RM; T = 6; the two `spare` rows Settler Covenants and Guest
Work are not placed by the plan):

| tech | era / column | content |
|---|---|---|
| TECH_HZ_DAUGHTER_COLONIES Daughter Colonies | Ancient, plan x34, cost_col 31 | Founder's Heroon; WW Valley of the Temples (Akragas); unit Oikistes (settler) |
| TECH_HZ_FRONTIER_SETTLEMENT Frontier Settlement | Medieval, plan x58, cost_col 49 | Tuntian Garrison Farm; WW Biertan Fortified Church |
| TECH_HZ_DIASPORAS Diasporas | Medieval (draft: Renaissance), plan x60, cost_col 49 | Diaspora Merchants' Hall; WW Portuguese Synagogue (Amsterdam); unit Julfan Merchants (trade) |
| TECH_HZ_GUEST_WORK Guest Work (the placed spare) | Atomic, plan x116, cost_col 85 | Labour Recruitment Office (written by the review); Remittance Office and capstone NW Hamburg Emigrant Halls (from the dropped Mass Emigration); Refugee Reception Centre (from the dropped Refugee Protection) |
| TECH_HZ_FOUNDER_POPULATIONS Founder Populations | Transhuman, plan x166, cost_col 122 | space: Settler Exchange, Colony Demography Institute |

REVIEW 2026-11-28 (r11-rev-t2): the FINAL plan dropped Mass Emigration and Refugee Protection (DECISIONS_R11 18) and
placed the spare Guest Work; T = 5. See `_work\review_RM.md`. The Ellis Island re-home is withdrawn.

Counts (after the review): 8 ordinary buildings (6 Earth + 2 orbital), 3 World Wonders, 1 capstone National Wonder, 2
units, no re-home. Quotas of ROUND11_GUIDE 4.1: T+1 = 7 ordinary (>= 2 space, on the latest technology), round(T/2) = 3 WW
(at most one per technology), 1 capstone, 2-3 units.

Effects in one line (the generator's summary table, `_work\items_RM.tsv`, is authoritative):
- Founder's Heroon: +1 trade route, +2 culture, +1 happy.
- Valley of the Temples: +3 happy, +3 gold, +6 culture (doubles), +1 trade route, Great Artist points, tourism; pop 5 + Founder's Heroon.
- Tuntian Garrison Farm: +2 food, +1 production, +10 percent military production.
- Biertan Fortified Church: +2 happy, +2 gold, +5 culture (doubles), +2 production, +25 percent defence, Great Engineer points; pop 6.
- Diaspora Merchants' Hall: +1 trade route, +20 percent foreign trade route yield, +2 gold, +1 culture.
- Portuguese Synagogue: +2 happy, +4 gold, +2 research, +5 culture (doubles), +25 percent foreign trade, Great Merchant points; pop 7 + Diaspora Merchants' Hall.
- Labour Recruitment Office: +4 production, +2 gold.
- Remittance Office: +5 gold, +1 happy.
- Hamburg Emigrant Halls (capstone, review-trimmed): every Founder's Heroon +1 culture, every Diaspora Merchants' Hall / Remittance Office +1 gold; own +3 gold, +2 culture, +1 happy, Great Merchant points 1, tourism 2; Tradition of the Trek; needs 2 halls + 2 remittance offices (bForceNoPrereqScaling).
- Refugee Reception Centre: growth 10 percent faster (iPopulationgrowthratepercentage -10), +3 research, +3 culture, -1 gold.
- Settler Exchange (orbital): +2 happy, +3 health, +8 gold, +10 culture.
- Colony Demography Institute (orbital): +14 research, +6 gold, +1 health, 1 Scientist slot; needs a Settler Exchange.

## Plan status (2026-11-28, last run)

`TECH_PLAN_R11.tsv` holds three RM rows: Daughter Colonies (x34, cc31), Frontier Settlement (x58, cc49) and
Diasporas (x60, cc49, now in the MEDIEVAL era). The marker `TECH_PLAN_R11.final` does not exist. Mass Emigration,
Refugee Protection and Founder Populations are PROVISIONAL (cost_col 66 / 78 / 115 = the middle cost_col of the live
technologies of their draft eras); the generator prints `PROVISIONAL: <type>` for each. Re-run
`python _work\gen_rm.py` once the plan is complete: prices, the "leads to" sentences and the verifier's unit windows
follow automatically. After the `.final` marker a technology missing from the plan stops the generator ("DROPPED") -
move its items to the nearest RM technology and delete its TECHS row; a placed RM spare stops it until it has a TECHS
row and one building. No spare is placed.

## 2. Decisions and numbers

- **No obsolescence** on any RM building (founders' shrines, merchants' halls and remittance offices stay useful; the
  capstone's prerequisites must never obsolete), so no XR fold is needed.
- **Tags** all live-used: `iTradeRoutes` (245 live), `iForeignTradeRouteModifier` (58; 20 and 25 are common values),
  `iPopulationgrowthratepercentage` (40 live, -10 is a common value; engine `CvCity::growthThreshold`: negative =
  smaller threshold = faster growth), `iMilitaryProductionModifier`, `iDefense`, `CommerceChangeDoubleTimes`,
  `GreatPeopleUnitType` (UNIT_ARTIST, UNIT_GREAT_ENGINEER, UNIT_MERCHANT - all live Types).
- **World Wonders** pass the core era median per 1,000 hammers (`verify_rm.py` prints the table, wonder_rebalance
  model): Valley of the Temples 13.0 (Ancient 12.45), Biertan 7.6 (Medieval 6.71), Portuguese Synagogue 8.0 (Medieval
  6.71, after the plan moved Diasporas into the Medieval era).
- **Capstone** Hamburg Emigrant Halls on Mass Emigration (4th of 6 technologies): needs 2 Diaspora Merchants' Halls +
  2 Remittance Offices (neither obsoletes; counts scale with map size as in round 8), value 59 against the capstone
  target 1.5 x own cost x Industrial median = 12.5. `FreePromoTypes PROMOTION_HZ_TRADITION_TREK` is switched on
  automatically (`USE_TRADITION`, set when the Type is live or staged by NA; NA has staged it).
- **Technology effects** on 2 of 6 (whitelist): Frontier Settlement `iFeatureProductionModifier:10` (settlers cleared
  forest and marsh), Diasporas `iGlobalForeignTradeModifier:5`.
- **Refugee Reception Centre** costs 2 gold: a reception centre is an expense that pays back in people.

### Space buildings (ROUND9_GUIDE 5 by hand; checked in verify_rm.py)

Both on Founder Populations (Transhuman, the thread's last technology); map categories exactly CISLUNAR +
SOLAR_SYSTEM; ratings 1/1/1/1, `iHurryCostModifier` 10000, `iConquestProb` 66, cost = rule_REG at the cost_col.
Cap line: **Transhuman ordinary building** (commerce <= 60, production <= 15, happy + health <= 5, slots <= 2, at most
one percent modifier <= 3, no food, no per-citizen effects, no trade routes).

| building | commerce | production | happy + health | slots | percent | food / per-citizen |
|---|---|---|---|---|---|---|
| Settler Exchange | 18 (8 gold, 10 culture) | 0 | 2 + 3 = 5 | 0 | none | none |
| Colony Demography Institute | 20 (6 gold, 14 research) | 0 | 0 + 1 = 1 | 1 Scientist | none | none |

A first version gave the Settler Exchange growth 3 percent faster; the validator refuses
`iPopulationgrowthratepercentage` in space (R11-SPACE R9-E8) and it was replaced by +1 health. Not duplicated
(checked `content\r9\orbital_buildings_now_r9.tsv` and staged RD): Spin Nursery (TO), Spaceborn Creche and Habitat
Gamete Bank (RD), Cislunar Germline Vault (FB12), Founder Lineage Registry (DV), Habitat Registry (OW), Registry of
Sol-Born Nations (FB10), Spaceplane Arrivals Hall (BE) - hence no nursery, gene bank, registry or arrivals hall here;
RM's two are the migration between habitats and the colony's demography. Round 3's seed ships and round 8's Voyage
own space colonisation by ship, so RM has no space settler unit.

## 3. Units (PRIMER 4.4; ENGINE_FACTS_R8_UNITS 3 and 11.1)

Deep copies of live units with an edit list; `_work\diff_RM.txt` prints every differing tag. Only mesh group 0 gets
the new art define (the settler's other groups - pack horse, dog, women and children - stay as the live settler's).

| unit | clone | tech | edits (justified) | upgrades to | window (new grid) |
|---|---|---|---|---|---|
| Oikistes | UNIT_SETTLER | Daughter Colonies (x34) | `bIgnoreTerrainCost` 1 (what the Colonist has; the founder chose the route and site), `iBaseUpkeep` 5 (Settler 4, Colonist 6), ObsoleteTech Colonialism (the target's technology, pack convention); no iCost, like its clone | UNIT_COLONIST (Colonialism x64) | 34 -> 64: about 30 columns |
| Julfan Merchants | UNIT_SUPPLY_TRAIN | Diasporas (x60) | `iTradeMultiplier` 2 (trade missions earn double in FOREIGN cities, `CvUnit::getTradeGold`: the multiplier applies a second time when the plot owner is foreign - a diaspora network), `iBaseTrade` 70, `iCost` 340 (= the column median unit cost at cc49; Supply Train 240 x48, Mule Train 330 x64), hurry Constant 290 (about 85 percent of cost, as the Supply Train 204 / 240) | UNIT_FREIGHT (Motorized Transportation x87) | 60 -> 87: about 27 columns |

**The live settler line** (read from the unit XML): Band -> Tribe -> Settler (Sedentary Lifestyle, new x19) ->
Colonist (Colonialism, new x64) -> Pioneer (Steam Power) -> Air Settler (Jet Propulsion); space settlers (Cislunar,
Lunar, Planetary, O'Neill, round 3's seed ships) have no upgrades. The Settler -> Colonist gap is the longest in the
line (45 columns on the new grid); the Oikistes sits in it. Extra founding population comes ONLY from Python
(`CvEventManager.onCityBuilt`, `mapSettlerPop`: Colonist +1, Pioneer +2, Air Settler +4) - the Oikistes founds a size-1
city like the Settler (no Python change wanted), so a settler at Mass Emigration (between Pioneer and Air Settler)
would be worse than the Pioneer and was not made; the Frontier Settlement settler of the draft (x58) would be open
for 6 columns before the Colonist (the Street thread's Locator was dropped for the same reason).
**No merge edge**: the Settler keeps its single live target (Colonist); it stays trainable beside the Oikistes until
Colonialism; the Oikistes is hidden at Colonialism by its own target (CvCity.cpp 2301). Julfan Merchants likewise:
no edge into it (the Supply Train keeps Freight and the Mule Train of MB); hidden when Freight is available. So no
live unit gains a target and nothing live can be hidden by RM. Gates (DECISIONS_R11 7.4): Settler, Oikistes and
Colonist have no resource or building gate; Julfan Merchants and Freight both need a Trading Post or Shopping District
(the clone's PrereqOrBuildings, unchanged) - the edge is the clone's live Supply Train -> Freight edge. Neither unit
is in UNITS_PLAN_R11.tsv. The AI trains UNITAI_SETTLE units (Oikistes); MERCHANT-type units (Julfan Merchants) are
human-only, as all trade units.

Art donors: ART_DEF_UNIT_SETTLER_MALE, ART_DEF_UNIT_TRADE_CARAVAN_ASIAN (live models; new Type and button only).

## 4. Sources (every historical claim; second sources and what stayed unchecked in `_work\factcheck_RM.md`)

Technologies:
- TECH_HZ_DAUGHTER_COLONIES: Thucydides VI.3-4 (Naxos, Syracuse 733 BC under Archias, the Sicels driven from Ortygia; Gela and Akragas); Herodotus IV.150-159 (Thera, Delphi, Cyrene); Pithekoussai c. 770 BC, Massalia c. 600 BC, Kition, Gadir, Carthage's traditional date 814 BC (Timaeus), Miletus' many colonies (Pliny NH V.112 says 90), Megara Hyblaea's early regular plan, Anaximander's map (Agathemerus I.1, Strabo I.1.11) - Britannica "Greek colonization", Wikipedia "Greek colonisation". Quote: Plato, Phaedo 109a-b, trans. H. N. Fowler (Loeb 1966), 109b checked at Perseus.
- TECH_HZ_FRONTIER_SETTLEMENT: Ostsiedlung, locators, Magdeburg law, Krakow's location charter 1257 (Britannica "Ostsiedlung", "Magdeburg Law"; Wikipedia "Ostsiedlung", "Krakow"); fueros and cartas pueblas (Wikipedia "Repoblacion", "Fuero"); tuntian (Wikipedia "Tuntian", fetched); Teutonic Order conquest of Prussia 1230-1283; Mudejar revolt 1264 and expulsions in Andalusia (Wikipedia "Mudejar revolt of 1264-1266"). Quote (review): Helmold of Bosau, Chronica Slavorum book I, Count Adolf II settling Wagria in 1143, in the English wording printed by en.wikipedia "Wagria" (read 2026-11-28); the Tschan wording was found nowhere.
- TECH_HZ_DIASPORAS: Alhambra Decree 1492, Portuguese forced conversion 1497, Salonica, Amsterdam (Wikipedia "Sephardic Jews"); Great Surgun 1604-1605, 250,000-300,000 Armenians, thousands died crossing the Araks (en.wikipedia "Great Surgun", factfetch 68); New Julfa network from Amsterdam to Manila (Wikipedia "New Julfa"); revocation of the Edict of Nantes 1685, emigration estimates 200,000 to 1,000,000 (en.wikipedia "Huguenots" - the text says "hundreds of thousands"); Joseph de la Vega, Confusion of Confusions 1688, "the first study written about the Amsterdam Stock Exchange" (en.wikipedia "Joseph de la Vega"). Quote: Psalm 137:1, KJV.
- TECH_HZ_GUEST_WORK (review): Bracero Program 1942-1964, 4.6-5 million contracts, field and railroad braceros, 10 percent savings deductions 1942-1948 that many field braceros never received, health inspection and DDT spraying (en.wikipedia "Bracero Program", factfetch report 68); West German agreements Italy 1955 (day disputed between en and de Wikipedia - no day stated), Spain and Greece 1960, Turkey 1961; programmes in the Netherlands, Belgium, the Nordic countries, Austria, Switzerland; unmarried, health check, two-year limit for Turks, Moroccans, Tunisians; stop of 1973; families brought in (en.wikipedia "Gastarbeiter", read 2026-11-28); kafala binds residency and employment to one employer, Arabian Peninsula (en.wikipedia "Kafala system", factfetch 68). Quote: Max Frisch, essay Ueberfremdung 1, English wording in en.wikipedia "Max Frisch" (read 2026-11-28); year 1965 from de.wikipedia "Gastarbeiter" (factfetch 68).
- TECH_HZ_FOUNDER_POPULATIONS: J. H. Moore, "Kin-based crews for interstellar multi-generational space travel" (2003, 150-180); C. M. Smith, "Estimation of a genetically viable population for multigenerational interstellar voyaging", Acta Astronautica 97 (2014; 14,000-44,000); F. Marin and C. Beluffi, "Computing the minimal crew for a multi-generational space journey towards Proxima Centauri b", JBIS 71 (2018; 98 for 6,300 years); J.-M. Salotti, Scientific Reports 10, 9700 (2020; 110 settlers, quote fetched via Europe PMC).

Buildings and wonders:
- BUILDING_HZ_FOUNDERS_HEROON: Pindar, Pythian 5.93-95 (Battus buried at the end of the agora); Thucydides V.11 (Brasidas made founder of Amphipolis 422 BC, Hagnon's memorials pulled down; Amphipolis founded 437/436 BC).
- BUILDING_HZ_VALLEY_OF_THE_TEMPLES: Akragas c. 582-580 BC from Gela (Thucydides VI.4); Concordia c. 440-430 BC, church in the 6th century AD; Olympieion probably begun after Himera 480 BC, never finished, atlantes; Carthaginian sack 406 BC; UNESCO 1997 (Wikipedia "Agrigento", "Temple of Concordia, Agrigento", "Temple of Olympian Zeus, Agrigento", "Valle dei Templi", fetched); Pindar Pythian 12.1-2 ("fairest of mortal cities").
- BUILDING_HZ_TUNTIAN_GARRISON_FARM: Wikipedia "Tuntian" (fetched): Emperor Wu, Zhao Chongguo, Cao Cao from 196, over half the harvest, oxen; Ming weisuo.
- BUILDING_HZ_BIERTAN_FORTIFIED_CHURCH: Wikipedia "Biertan fortified church" (1486-1524, bishops 1572-1867, UNESCO 1993, matrimonial prison) and "Transylvanian Saxons" (Geza II, settlers from the Low Countries, Moselle, Luxembourg; Andreanum 1224), fetched.
- BUILDING_HZ_DIASPORA_MERCHANTS_HALL: Aslanian 2011 (commenda contracts, Julfan dialect letters, the Assembly of Merchants of New Julfa); Wikipedia "New Julfa" (network reach, fetched); Sephardic and Hokkien trade diasporas (P. Curtin, Cross-Cultural Trade in World History, 1984).
- BUILDING_HZ_PORTUGUESE_SYNAGOGUE: Wikipedia "Portuguese Synagogue (Amsterdam)" (fetched): inaugurated 2 August 1675, Elias Bouman, candles and no electric light, fine sand, Ets Haim 1616, three congregations merged into Talmud Torah; the synagogue's own site portugesesynagoge.nl.
- BUILDING_HZ_LABOUR_RECRUITMENT_OFFICE (review): health check and aptitude test for Turkish, Moroccan, Tunisian recruits (en.wikipedia "Gastarbeiter"); braceros inspected, up to 40 men a room after 6 hours or more, DDT spraying (en.wikipedia "Bracero Program", factfetch 68).
- BUILDING_HZ_REMITTANCE_OFFICE: generic (emigrant letters and remittances, prepaid tickets) - Baines 1991; no dated claim.
- BUILDING_HZ_CAPSTONE_TREK: German Wikipedia "BallinStadt" (fetched): HAPAG under Albert Ballin, 1901 on the Veddel, return of rejected emigrants at the line's cost, synagogue and church for two denominations, separate kitchens 1906/07, about 30 buildings, over 5 million emigrants 1850-1939; the museum BallinStadt (2007).
- BUILDING_HZ_REFUGEE_RECEPTION_CENTRE: generic description; no dated claim.
- BUILDING_HZ_SETTLER_EXCHANGE, BUILDING_HZ_COLONY_DEMOGRAPHY_INSTITUTE: extrapolations; the "one migrant per generation" rule of conservation genetics (L. S. Mills and F. W. Allendorf, Conservation Biology 10, 1996); Salotti 2020, Marin and Beluffi 2018.

Units:
- UNIT_HZ_OIKISTES: Thucydides VI.3 (Archias, Syracuse 733 BC); Herodotus IV.150-159 (Battus, Cyrene c. 631 BC); A. J. Graham, Colony and Mother City in Ancient Greece (1964) for the founder's duties and hero cult; intermarriage with local peoples is the general scholarly view (Graham; Herodotus I.146 for Miletus).
- UNIT_HZ_JULFAN_MERCHANTS: Wikipedia "New Julfa" (fetched); Aslanian 2011; fall of Isfahan 1722 (Britannica "Safavid dynasty").

Great people (gp_names_RM.tsv): none in `names_existing_r11.tsv` (searched; Cao Cao and Harriet Tubman exist already and are not used). Dates from Britannica / Wikipedia biographies.

## 5. Re-home (rehome_RM.tsv)

None. The Ellis Island proposal (onto Mass Emigration) was WITHDRAWN by the review: the final plan dropped Mass Emigration and the coordinator withdrew the re-home.

## 6. Doubts

- RESOLVED by the review: the Helmold quotation is now the Wagria passage as printed in Wikipedia; the Plato quotation
  was completed from Perseus 109a-b ("I believe that the earth is very large and that we who dwell ...").
- Diasporas moved into the Medieval era in the plan while its subject is early modern (1492-1688); the texts stay.
- Remaining memory-only facts are listed in `_work\factcheck_RM.md` for the reviewer.
- Settler balance: the Oikistes is a Settler that ignores terrain (as the Colonist) for 1 more upkeep - modest by
  design, because the founding population comes only from Python.

## 7. For other batches

- **Immigration civics (ID / IE)** could strengthen: Assisted Passage -> Remittance Office (gold) and Hamburg Emigrant
  Halls; Points-Based Immigration -> Colony Demography Institute (research) and Refugee Reception Centre; Right of
  Asylum / any asylum civic -> Refugee Reception Centre (culture or happiness); Settler Charters -> Founder's Heroon
  and Tuntian Garrison Farm; a future space immigration civic -> Settler Exchange. (Use BuildingCommerceChanges /
  BuildingHappinessChanges; Types fixed in this batch.)
- **WN (improvements)**: the scout's Military Farm Colony (tuntian) improvement and the Homestead.
- **EA-EC (stories)**: "The Crossing" (move population by sea), "Second Generation", the Nansen passport.
- **JB (projects)**: Census of the Worlds (scout idea for Founder Populations).
- **Spares**: Settler Covenants (Mayflower Compact) and Guest Work (Bracero programme), if placed, would carry the
  scout's Colonial Assembly House and Recruitment Office.
